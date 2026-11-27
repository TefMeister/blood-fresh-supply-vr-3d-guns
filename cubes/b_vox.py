"""Turns a built Blood cube weapon into RazeXR voxels, one per animation state, plus side-view pictures (Build PC,
2026-11-28). Plain Python (numpy, Pillow); reads _work/cells/<NAME>.json.gz that b_kit.load wrote in Blender.
    python b_vox.py <design short name> [...]       e.g. double_barrel
Writes _work/vox/<weapon>_<state>.kvx and _work/pictures/<NAME>_<state>.png.

One voxel per quarter cube. The gun goes into the KVX file lying on its side, the way the game needs it:
    KVX x = the gun's height (up = +x), KVX y = its length (butt 0, muzzle up), KVX z = its (squeezed) width, left = +z
because Raze stretches a voxel's z by 1.25 (b_kit.py) and caps it at 255. Blood's own weapon voxels stand upright
with the muzzle to +y; ours lie on the gun's right side and the weapon's placement turns them back with roll +90
(vr_weapon_offsets.def; rotmat.rotate(Roll, 0, 0, 1) in hw_sprites.cpp turns GL +X, our up, into GL +Y).
Pivot: the grip (KVX x and y); Raze centres z itself (CSTAT_SPRITE_YCENTER), so z is padded to sit the gun's
middle (y = 0) there.
States (the design's STATES): "hinge" {part: (deg, (x, y, z) main cubes)} turns a part about the y axis
(+deg lifts the muzzle), "move" {part: (dx, dy, dz) main cubes}, "show" [parts]: flash parts are hidden unless
shown, and a shown flash is brought down from where it was built (sharp_kit parks each above the muzzle)."""
import gzip
import importlib
import json
import math
import os
import struct
import sys
import types

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join("D:" + os.sep, "blood fresh supply 3d guns and stuff", "_work")
FINE = 4
SHADE_UP, SHADE_DOWN, SHADE_SIDE, SHADE_END = 1.10, 0.62, 0.90, 0.80    # baked light: the game draws held voxels flat
NOISE = 0.06                    # forge.NOISE: the cube-to-cube brightness wobble, by cube id
QUARTER_M = 0.0034 / FINE
UNITS_PER_M = 41.0              # hw_vrmodes.cpp vr_hunits_per_meter: Blood
DEF_SCALE = QUARTER_M * UNITS_PER_M / 0.8    # x and y of a voxel are drawn at 0.8 * scale map units


def _stub():
    class Stub(types.ModuleType):
        def __getattr__(self, name):
            return Stub(name)

        def __call__(self, *a, **k):
            return Stub("call")
    for name in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"):
        sys.modules.setdefault(name, Stub(name))


def design(short):
    _stub()
    sys.path.insert(0, HERE)
    return importlib.import_module("b_" + short)


sys.path.insert(0, os.path.join(os.path.expanduser("~"), "github-backups", "blender-cubekit"))
from forge import hash01  # noqa: E402  (plain Python: the same cube wobble as the Blender pictures)


def load_cells(name):
    d = json.load(gzip.open(os.path.join(OUT, "cells", name + ".json.gz"), "rt"))
    parts, entries = [], [(0, 0, 0, 0, -1)]
    pidx = {}
    full, quarter = [], []

    def entry(r, g, b, cid, part):
        if part not in pidx:
            pidx[part] = len(parts)
            parts.append(part)
        entries.append((r, g, b, cid, pidx[part]))
        return len(entries) - 1
    for x, y, z, r, g, b, cid, part in d["full"]:
        full.append((x, y, z, entry(r, g, b, cid, part)))
    for x, y, z, i, j, k, r, g, b, cid, part in d["quarter"]:
        quarter.append((x * FINE + i, y * FINE + j, z * FINE + k, entry(r, g, b, cid, part)))
    return parts, np.array(entries, dtype=np.float64), full, quarter


def grid(full, quarter, pad=90):
    pts = [(x * FINE, y * FINE, z * FINE) for x, y, z, _ in full] + [(a, b, c) for a, b, c, _ in quarter]
    lo = np.min(pts, axis=0) - pad
    hi = np.max(pts, axis=0) + FINE + pad
    G = np.zeros(tuple(int(v) for v in hi - lo), dtype=np.uint32)
    for x, y, z, k in full:
        a, b, c = x * FINE - lo[0], y * FINE - lo[1], z * FINE - lo[2]
        G[a:a + FINE, b:b + FINE, c:c + FINE] = k
    for a, b, c, k in quarter:
        G[a - lo[0], b - lo[1], c - lo[2]] = k
    return G, lo


def pose(G, lo, entries, parts, state, rig):
    """A copy of the label grid with the state's parts moved, turned, shown or hidden."""
    P = G.copy()
    part_of = entries[:, 4].astype(int)
    lab_part = part_of[P]
    shown = set(state.get("show", []))
    for pi, name in enumerate(parts):
        if (name.startswith("flash") or name in rig.get("hidden", ())) and name not in shown:
            P[lab_part == pi] = 0
    for name, (deg, (yc, zc)) in state.get("spin", {}).items():
        P = _spin(P, lo, part_of, parts, name, deg, yc, zc)
    moves = dict(state.get("move", {}))
    for name in shown:
        if name in rig.get("flash_park", {}):
            d = moves.get(name, (0, 0, 0))
            moves[name] = (d[0], d[1], d[2] - rig["flash_park"][name])
    for name, (dx, dy, dz) in moves.items():
        if name not in parts:
            continue
        pi = parts.index(name)
        sel = (part_of[P] == pi)
        idx = np.nonzero(sel)
        labs = P[idx]
        P[idx] = 0
        tgt = [np.clip(idx[a] + int(round(v * FINE)), 0, P.shape[a] - 1) for a, v in enumerate((dx, dy, dz))]
        P[tuple(tgt)] = labs
    for name, (deg, hinge) in state.get("hinge", {}).items():
        if name not in parts:
            continue
        pi = parts.index(name)
        sel = (part_of[P] == pi)
        idx = np.array(np.nonzero(sel))
        if not idx.size:
            continue
        src = P.copy()
        P[tuple(idx)] = 0
        hq = np.array(hinge, dtype=float) * FINE - lo          # hinge in grid cells
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        # forward: the part's cell centres turned, for the bounding box
        X = idx[0] + 0.5 - hq[0]
        Z = idx[2] + 0.5 - hq[2]
        fx, fz = X * c - Z * s + hq[0], X * s + Z * c + hq[2]
        x0, x1 = int(max(0, np.floor(fx.min()) - 1)), int(min(P.shape[0], np.ceil(fx.max()) + 2))
        z0, z1 = int(max(0, np.floor(fz.min()) - 1)), int(min(P.shape[2], np.ceil(fz.max()) + 2))
        y0, y1 = int(idx[1].min()), int(idx[1].max()) + 1
        gx, gz = np.meshgrid(np.arange(x0, x1) + 0.5 - hq[0], np.arange(z0, z1) + 0.5 - hq[2], indexing="ij")
        sx = np.floor(gx * c + gz * s + hq[0]).astype(int)            # the inverse turn: where each cell came from
        sz = np.floor(-gx * s + gz * c + hq[2]).astype(int)
        ok = (sx >= 0) & (sx < P.shape[0]) & (sz >= 0) & (sz < P.shape[2])
        for y in range(y0, y1):
            lab = np.zeros(sx.shape, dtype=np.uint32)
            lab[ok] = src[sx[ok], y, sz[ok]]
            mine = ok & (part_of[lab] == pi)
            tx, tz = np.nonzero(mine)
            P[tx + x0, y, tz + z0] = lab[mine]
    return P


def _spin(P, lo, part_of, parts, name, deg, yc, zc, squash=0.8):
    """Turn a part about a line along x through (yc, zc) (main cubes, y as built, i.e. squeezed): done in true width
    (y / squash) so a round drum stays round."""
    if name not in parts:
        return P
    pi = parts.index(name)
    idx = np.array(np.nonzero(part_of[P] == pi))
    if not idx.size:
        return P
    src = P.copy()
    P[tuple(idx)] = 0
    cy, cz = yc * FINE - lo[1], zc * FINE - lo[2]
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    y0, y1 = int(idx[1].min()) - 2, int(idx[1].max()) + 3
    z0, z1 = int(idx[2].min()) - 2, int(idx[2].max()) + 3
    gy, gz = np.meshgrid(np.arange(y0, y1) + 0.5 - cy, np.arange(z0, z1) + 0.5 - cz, indexing="ij")
    ty = gy / squash
    sy = np.floor((ty * c + gz * s) * squash + cy).astype(int)
    sz = np.floor(-ty * s + gz * c + cz).astype(int)
    ok = (sy >= 0) & (sy < P.shape[1]) & (sz >= 0) & (sz < P.shape[2])
    for x in range(int(idx[0].min()), int(idx[0].max()) + 1):
        lab = np.zeros(sy.shape, dtype=np.uint32)
        lab[ok] = src[x, sy[ok], sz[ok]]
        mine = ok & (part_of[lab] == pi)
        ty_, tz_ = np.nonzero(mine)
        P[x, ty_ + y0, tz_ + z0] = lab[mine]
    return P


def colours(P, entries):
    """Visible voxels and their colour: the cube's colour, its id's wobble, and baked light by the open faces."""
    F = P > 0
    nb = {}
    for ax in range(3):
        for sgn in (1, -1):
            sh = np.zeros_like(F)
            if sgn > 0:
                sh[tuple(slice(0, -1) if a == ax else slice(None) for a in range(3))] = \
                    F[tuple(slice(1, None) if a == ax else slice(None) for a in range(3))]
            else:
                sh[tuple(slice(1, None) if a == ax else slice(None) for a in range(3))] = \
                    F[tuple(slice(0, -1) if a == ax else slice(None) for a in range(3))]
            nb[(ax, sgn)] = F & ~sh                  # open on that side
    vis = np.zeros_like(F)
    for v in nb.values():
        vis |= v
    idx = np.nonzero(vis)
    shade_sum = np.zeros(len(idx[0]))
    count = np.zeros(len(idx[0]))
    light = {(2, 1): SHADE_UP, (2, -1): SHADE_DOWN, (1, 1): SHADE_SIDE, (1, -1): SHADE_SIDE,
             (0, 1): SHADE_END, (0, -1): SHADE_END}
    for key, open_ in nb.items():
        o = open_[idx]
        shade_sum += o * light[key]
        count += o
    shade = shade_sum / np.maximum(count, 1)
    labs = P[idx]
    wob = np.array([1.0 + NOISE * (hash01(int(cid), 3) - 0.5) * 2.0 for cid in entries[:, 3]])
    rgb = entries[labs, 0:3] * (wob[labs] * shade)[:, None]
    return F, idx, np.clip(rgb, 0, 255).astype(np.uint8)


def palette(rgb):
    """255 colours for the file (index 255 left unused: Build reads it as see-through)."""
    im = Image.fromarray(rgb.reshape(1, -1, 3), "RGB")
    q = im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()[:255 * 3]
    return np.array(q).reshape(-1), [tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]


def write_kvx(path, F, idx, cidx, pal, lo, grip):
    """KVX from the posed grid: kx = gun z (up +), ky = gun x, kz = gun y (left +), z padded to centre y = 0."""
    gx, gy, gz = idx
    zq = gz
    yq = gy
    # the file's extent: tight in x and z (gun), y symmetric about the gun's y = 0
    zmin, zmax = int(zq.min()), int(zq.max())
    xmin, xmax = int(gx.min()), int(gx.max())
    y0 = int(round(-lo[1]))                         # grid index of gun y = 0
    half = max(y0 - int(yq.min()), int(yq.max()) + 1 - y0)
    ysz = 2 * half
    assert ysz <= 255, "too wide for a KVX: %d" % ysz
    KX, KY, KZ = zmax - zmin + 1, xmax - xmin + 1, ysz
    kx = gz - zmin
    ky = gx - xmin
    kz = gy - (y0 - half)
    filled = F
    cols = {}
    order = np.lexsort((kz, ky, kx))
    for n in order:
        cols.setdefault((int(kx[n]), int(ky[n])), []).append((int(kz[n]), int(cidx[n]), n))
    body = bytearray()
    xoffset, xyoffset = [], []
    offsetsize = (KX + 1) * 4 + KX * (KY + 1) * 2

    def open_bits(n):
        a, b, c = int(gx[n]), int(gy[n]), int(gz[n])
        bits = 0
        # face bits in KVX axes: 1 -kx, 2 +kx, 4 -ky, 8 +ky (16 / 32 for the slab's two ends, set per slab)
        if not filled[a, b, c - 1]:
            bits |= 1
        if not filled[a, b, c + 1]:
            bits |= 2
        if not filled[a - 1, b, c]:
            bits |= 4
        if not filled[a + 1, b, c]:
            bits |= 8
        return bits
    for x in range(KX):
        xoffset.append(offsetsize + len(body))
        start = len(body)
        for y in range(KY):
            xyoffset.append(len(body) - start)
            run = []
            for z, ci, n in cols.get((x, y), []):
                if run and z == run[-1][0] + 1 and len(run) < 255:
                    run.append((z, ci, n))
                    continue
                if run:
                    body.extend(_slab(run, filled, gx, gy, gz, open_bits))
                run = [(z, ci, n)]
            if run:
                body.extend(_slab(run, filled, gx, gy, gz, open_bits))
        xyoffset.append(len(body) - start)
        assert len(body) - start < 32768, "slice %d too full for a KVX" % x
    xoffset.append(offsetsize + len(body))
    piv = ((grip[2] * FINE - lo[2]) - zmin, (grip[0] * FINE - lo[0]) - xmin, KZ / 2.0)
    mip = struct.pack("<6i", KX, KY, KZ, int(piv[0] * 256), int(piv[1] * 256), int(piv[2] * 256))
    mip += struct.pack("<%di" % (KX + 1), *xoffset) + struct.pack("<%dh" % len(xyoffset), *xyoffset) + bytes(body)
    raw = bytearray()
    for i in range(256):
        r, g, b = pal[i] if i < len(pal) else (0, 0, 0)
        raw.extend((r >> 2, g >> 2, b >> 2))
    with open(path, "wb") as f:
        f.write(struct.pack("<i", len(mip)) + mip + bytes(raw))
    return (KX, KY, KZ), piv


def _slab(run, filled, gx, gy, gz, open_bits):
    bits = 0
    for _z, _ci, n in run:
        bits |= open_bits(n)
    n0, n1 = run[0][2], run[-1][2]
    if not filled[int(gx[n0]), int(gy[n0]) - 1, int(gz[n0])]:
        bits |= 16
    if not filled[int(gx[n1]), int(gy[n1]) + 1, int(gz[n1])]:
        bits |= 32
    return bytes((run[0][0], len(run), bits)) + bytes(ci for _z, ci, _n in run)


def picture(path, F, idx, rgb, scale=2):
    """Seen from the gun's right side (-y), the nearest voxel per pixel."""
    gx, gy, gz = idx
    W, H = F.shape[0], F.shape[2]
    img = np.full((H, W, 3), 48, dtype=np.uint8)
    depth = np.full((H, W), 1 << 30)
    order = np.argsort(-gy)                        # far (left, +y) first, near last overwrites
    for n in order:
        img[H - 1 - gz[n], gx[n]] = rgb[n]
    ys, xs = np.nonzero(img.sum(axis=2) != 144)
    img = img[max(0, ys.min() - 8):ys.max() + 8, max(0, xs.min() - 8):xs.max() + 8]
    Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST).save(path)
    del depth


def make(short):
    d = design(short)
    parts, entries, full, quarter = load_cells(d.NAME)
    G, lo = grid(full, quarter)
    os.makedirs(os.path.join(OUT, "vox"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "pictures"), exist_ok=True)
    rig = dict(flash_park=getattr(d, "FLASH_PARK", {}), hidden=getattr(d, "HIDDEN", ()))
    info = {}
    for st, spec in d.STATES.items():
        P = pose(G, lo, entries, parts, spec, rig)
        F, idx, rgb = colours(P, entries)
        cidx, pal = palette(rgb)
        path = os.path.join(OUT, "vox", "%s_%s.kvx" % (d.WEAPON, st))
        size, piv = write_kvx(path, F, idx, cidx, pal, lo, d.GRIP)
        picture(os.path.join(OUT, "pictures", "%s_%s.png" % (d.NAME, st)), F, idx, rgb)
        info[st] = dict(file=path, size=size, voxels=int(len(cidx)), bytes=os.path.getsize(path))
        print(d.NAME, st, size, len(cidx), "voxels", os.path.getsize(path) // 1024, "KB")
    json.dump(info, open(os.path.join(OUT, "vox", d.WEAPON + ".json"), "w"), indent=1)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        make(s)
