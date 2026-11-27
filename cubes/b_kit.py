"""Blood: Fresh Supply's Meshy weapons in the cube look, for RazeXR PCVR's voxel weapons (Build PC, 2026-11-28).
Runs in Blender inside a forge design (blender-cubekit forge_make.py), on top of the Ashes Meshy set's kit
(ashes-2063-weapons/sprite3d m2_kit.py, meshy_kit.py): the same mixed cubes, continuous scratches and bored barrels.

Tefa, 2026-11-28: "please find a way to make the meshy weapons for this game blocky like you did with ashes with
blender cube kit, and let's see if we can play Blood Fresh supply in VR with 3d weapons as well".

What is different from Ashes:
- THE GAME DRAWS VOXELS, NOT MODELS. RazeXR holds a Build voxel (KVX) at the controller, one per animation picture
  (vr_weapon_animations.def maps the weapon's own sprite tiles to voxel tiles). b_vox.py turns the finished cube model
  into those voxels, one quarter cube per voxel, after this design is built.
- RAZE DRAWS A VOXEL 1.25 TIMES TALLER THAN WIDE (hw_sprites.cpp ProcessVoxel: x and y get spr.scale * 0.8, z gets
  spr.scale). KVX's z is also a byte (at most 255 voxels). So the gun's WIDTH goes on the voxel's z, and the gun is
  squeezed to SQUASH of its width before it is cubed: the game's stretch gives it its true width back. Seen from the
  side (length by height) the cubes stay square; only seen from above are they a quarter deeper than long.
- Axes as every forge gun: x to the muzzle (0 at the butt), y to the gun's left, z up, in main cubes (3.4 mm).
"""
import atexit
import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASHES = os.path.join(os.path.expanduser("~"), "github-backups", "ashes-2063-weapons", "sprite3d")
CUBEKIT = os.path.join(os.path.expanduser("~"), "github-backups", "blender-cubekit")
for p in (ASHES, CUBEKIT):
    if p not in sys.path:
        sys.path.insert(0, p)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import meshy_kit  # noqa: E402
from forge import FINE  # noqa: E402
from m2_kit import BORE_DARK, BORE_FADE, BORE_LIP, cells_in, cut_scratches, set_part  # noqa: E402,F401
from forge import mul  # noqa: E402
from sharp_kit import flashes  # noqa: E402,F401
from sharp_settings import CUBE_M, park_z  # noqa: E402,F401

MESHY_DIR = os.path.join("D:" + os.sep, "blood fresh supply 3d guns and stuff")
OUT = os.path.join(MESHY_DIR, "_work")
SQUASH = 0.8                        # the width kept before cubing; Raze's 1.25 vertical voxel stretch undoes it


class BMeshy(meshy_kit.Meshy):
    """meshy_kit.Meshy with two more turns: `squash` of the width (y) and `spin_deg` about the length axis, for files
    Meshy built standing up (the spray can, the doll) or leaning (the pitchfork)."""

    def __init__(self, glb, length_m, top_m=meshy_kit.TOP_M, tilt_deg=0.0, squash=SQUASH, turn=None):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=glb)
        ob = [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        if turn:                                   # (axis, degrees) before anything else: lie a standing file down
            bm.transform(Matrix.Rotation(math.radians(turn[1]), 4, turn[0]))
        if tilt_deg:
            bm.transform(Matrix.Rotation(math.radians(-tilt_deg), 4, 'Y'))
        bmesh.ops.triangulate(bm, faces=bm.faces)
        xs = [v.co.x for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        k = length_m / (max(xs) - min(xs)) / CUBE_M
        x_butt, z_top = max(xs), max(zs)
        for v in bm.verts:
            x, y, z = v.co
            v.co = Vector(((x_butt - x) * k, -y * k * squash, (z - z_top) * k + top_m / CUBE_M))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=meshy_kit.WELD)
        bm.normal_update()
        uv = bm.loops.layers.uv.active
        nt = ob.data.materials[0].node_tree
        bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        small = bsdf.inputs[0].links[0].from_node.image.copy()
        small.scale(meshy_kit.TEX_SIDE, meshy_kit.TEX_SIDE)
        px = list(small.pixels)
        self.tex = [(px[i], px[i + 1], px[i + 2]) for i in range(0, len(px), 4)]
        bm.faces.ensure_lookup_table()
        self.tris = [(tuple(lp.vert.co.copy() for lp in f.loops), tuple(lp[uv].uv.copy() for lp in f.loops))
                     for f in bm.faces]
        self.bvh = BVHTree.FromBMesh(bm)
        self.lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
        self.hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
        bpy.data.objects.remove(ob)
        self.inside = meshy_kit.Solid(self.bvh, self.lo, self.hi)


def glb(name):
    return os.path.join(MESHY_DIR, name + ".glb")


def load(name, file, length_m, tilt_deg=0.0, turn=None, tint=None):
    """The Meshy file in the kit's mixed cubes; returns (meshy, model). The finished model's cells are written to
    _work/cells/<name>.json.gz when Blender is done with the design (b_vox.py reads them)."""
    g = BMeshy(glb(file), length_m, tilt_deg=tilt_deg, turn=turn)
    if tint:
        g.tint = tint
    m = g.model(name)
    atexit.register(_dump, m)
    return g, m


def _dump(m):
    full = [[c[0], c[1], c[2], *[int(round(t)) for t in v[0]], v[1], v[2]] for c, v in m.full.items()]
    fine = [[c[0], c[1], c[2], i, j, k, *[int(round(t)) for t in w[0]], w[1], w[2]]
            for c, s in m.fine.items() for (i, j, k), w in s.items()]
    os.makedirs(os.path.join(OUT, "cells"), exist_ok=True)
    with gzip.open(os.path.join(OUT, "cells", m.name + ".json.gz"), "wt") as f:
        json.dump(dict(name=m.name, fine=FINE, full=full, quarter=fine, squash=SQUASH, cube_m=CUBE_M), f)


def bore(m, x0, x1, yc, zc, r, axis_dir=1):
    """m2_kit.bore for a squeezed gun: the hole is r across in true size, so only SQUASH of it across the squeezed
    width (y), and the game's stretch makes it round again. Lining darkened by depth, as in Ashes."""
    ry = r * SQUASH
    lo, hi = (x0, x1 + 3) if axis_dir > 0 else (x0 - 3, x1)

    def inside(x, y, z):
        return lo <= x <= hi and ((y - yc) / ry) ** 2 + ((z - zc) / r) ** 2 <= 1.0
    m.fill(inside, (lo, hi, yc - ry - 1, yc + ry + 1, zc - r - 1, zc + r + 1), None, size=0.25, carve=True)
    muzzle = x1 if axis_dir > 0 else x0
    for c, v in cells_in(m, (x0 - 1, x1 + 1, yc - ry - 1.5, yc + ry + 1.5, zc - r - 1.5, zc + r + 1.5)):
        d = math.hypot((c[1] - yc) / SQUASH, c[2] - zc)
        if d > r + 0.55:
            continue
        t = min(1.0, abs(muzzle - c[0]) / BORE_FADE)
        v[0] = mul(v[0], BORE_LIP + (BORE_DARK - BORE_LIP) * t)
