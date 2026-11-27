"""Blood's archives and Build voxels (KVX), read and written (Build PC, 2026-11-28).
    python kvx.py list <BLOOD.RFF>                 every voxel in the archive with its size
    python kvx.py dump <BLOOD.RFF> <NAME.KVX>      one voxel's size, pivot and filled extent
RFF reading follows RazeXR-PCVR's tools/build-vrweapons.ps1 (GPL-2.0, GameOrDie007); KVX is Ken Silverman's format as
Raze's R_LoadKVX (source/common/models/voxels.cpp) reads it: up to 5 mip levels, each
    int numbytes; int xsiz, ysiz, zsiz; int xpivot, ypivot, zpivot (x256);
    int xoffset[xsiz+1]; short xyoffset[xsiz][ysiz+1]; slabs (ztop byte, zleng byte, backface-cull byte, colours)
then a 256-colour palette of 6-bit RGB at the very end. Build's z runs DOWN; ztop and zleng are bytes, so zsiz <= 255.
"""
import struct
import sys


def read_rff(path):
    d = open(path, "rb").read()
    out = {}
    dir_ofs, n = struct.unpack_from("<II", d, 8)
    raw = bytearray(d[dir_ofs:dir_ofs + n * 48])
    p = dir_ofs & 0xFF
    for i in range(len(raw)):
        raw[i] ^= (p + (i >> 1)) & 0xFF
    for i in range(n):
        e = i * 48
        ofs, size = struct.unpack_from("<II", raw, e + 16)
        flags = raw[e + 32]
        ext = raw[e + 33:e + 36].split(b"\0")[0].decode("ascii", "replace")
        name = raw[e + 36:e + 44].split(b"\0")[0].decode("ascii", "replace").strip()
        b = bytearray(d[ofs:ofs + size])
        if flags & 0x10:
            for k in range(min(size, 256)):
                b[k] ^= (k >> 1) & 0xFF
        out[("%s.%s" % (name, ext)).upper()] = bytes(b)
    return out


def read_kvx(b):
    """The first mip of a KVX: dict with size, pivot, voxels {(x, y, z): colour index}, palette [(r, g, b) 0-255]."""
    numbytes, xs, ys, zs, px, py, pz = struct.unpack_from("<7i", b, 0)
    base = 4 + 24
    xoff = struct.unpack_from("<%di" % (xs + 1), b, base)
    xyo = struct.unpack_from("<%dh" % (xs * (ys + 1)), b, base + (xs + 1) * 4)
    data0 = base + (xs + 1) * 4 + xs * (ys + 1) * 2
    first = xoff[0]
    vox = {}
    for x in range(xs):
        for y in range(ys):
            a = data0 + xoff[x] - first + xyo[x * (ys + 1) + y]
            e = data0 + xoff[x] - first + xyo[x * (ys + 1) + y + 1]
            while a < e:
                ztop, zleng, _cull = b[a], b[a + 1], b[a + 2]
                for k in range(zleng):
                    vox[(x, y, ztop + k)] = b[a + 3 + k]
                a += 3 + zleng
    pal = [tuple(min(255, c * 4 + c // 16) for c in b[len(b) - 768 + 3 * i:len(b) - 768 + 3 * i + 3]) for i in range(256)]
    return dict(size=(xs, ys, zs), pivot=(px / 256.0, py / 256.0, pz / 256.0), voxels=vox, palette=pal)


def write_kvx(path, size, pivot, voxels, palette):
    """One mip (Raze builds the rest itself). voxels {(x, y, z): colour index 0-254} (255 is see-through in Build);
    z runs down, 0..zsiz-1 <= 254. Only voxels with an open face are stored, each slab carrying its open-face bits."""
    xs, ys, zs = size
    assert zs <= 255, "KVX z is a byte: %d is too tall" % zs
    filled = set(voxels)
    cols = [[bytearray() for _y in range(ys)] for _x in range(xs)]
    per = {}                                    # (x, y) -> the filled z of that column
    for (x, y, z) in filled:
        per.setdefault((x, y), []).append(z)
    for (x, y), zl in per.items():
        zl.sort()
        out = bytearray()
        run = []

        def flush(run):
            if not run:
                return
            # face bits: 1 -x, 2 +x, 4 -y, 8 +y, 16 -z (top), 32 +z (bottom); one byte for the whole slab
            bits = 0
            for z in run:
                if (x - 1, y, z) not in filled:
                    bits |= 1
                if (x + 1, y, z) not in filled:
                    bits |= 2
                if (x, y - 1, z) not in filled:
                    bits |= 4
                if (x, y + 1, z) not in filled:
                    bits |= 8
            if (x, y, run[0] - 1) not in filled:
                bits |= 16
            if (x, y, run[-1] + 1) not in filled:
                bits |= 32
            out.extend((run[0], len(run), bits))
            out.extend(voxels[(x, y, z)] for z in run)

        for z in zl:
            visible = any(n not in filled for n in ((x - 1, y, z), (x + 1, y, z), (x, y - 1, z), (x, y + 1, z),
                                                   (x, y, z - 1), (x, y, z + 1)))
            if visible and run and z == run[-1] + 1 and len(run) < 255:
                run.append(z)
            elif visible:
                flush(run)
                run = [z]
            else:
                flush(run)
                run = []
        flush(run)
        cols[x][y] = out
    body = bytearray()
    xoffset = []
    xyoffset = []
    offsetsize = (xs + 1) * 4 + xs * (ys + 1) * 2
    for x in range(xs):
        xoffset.append(offsetsize + len(body))
        start = len(body)
        for y in range(ys):
            xyoffset.append(len(body) - start)
            body.extend(cols[x][y])
        xyoffset.append(len(body) - start)
        assert len(body) - start < 32768, "x slice %d holds %d bytes; KVX slices stop at 32767" % (x, len(body) - start)
    xoffset.append(offsetsize + len(body))
    mip = struct.pack("<6i", xs, ys, zs, int(pivot[0] * 256), int(pivot[1] * 256), int(pivot[2] * 256))
    mip += struct.pack("<%di" % (xs + 1), *xoffset) + struct.pack("<%dh" % len(xyoffset), *xyoffset) + bytes(body)
    pal = bytearray()
    for i in range(256):
        r, g, b = palette[i] if i < len(palette) else (0, 0, 0)
        pal.extend((r >> 2, g >> 2, b >> 2))
    with open(path, "wb") as f:
        f.write(struct.pack("<i", len(mip)) + mip + bytes(pal))


if __name__ == "__main__":
    cmd, rff = sys.argv[1], sys.argv[2]
    lumps = read_rff(rff)
    if cmd == "list":
        for k in sorted(lumps):
            if k.endswith(".KVX"):
                v = read_kvx(lumps[k])
                print("%-14s size %-16s pivot %s  %d voxels" % (k, v["size"], tuple(round(p, 1) for p in v["pivot"]),
                                                             len(v["voxels"])))
    elif cmd == "dump":
        v = read_kvx(lumps[sys.argv[3].upper()])
        xs = [p[0] for p in v["voxels"]]
        ys = [p[1] for p in v["voxels"]]
        zs = [p[2] for p in v["voxels"]]
        print(sys.argv[3], "size", v["size"], "pivot", v["pivot"])
        print("filled x %d-%d  y %d-%d  z %d-%d" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
