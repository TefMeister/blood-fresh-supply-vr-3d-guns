"""First look at Tefa's Blood Meshy files (Build PC, 2026-11-28): size along each axis and three plain views each.
    blender -b --factory-startup --python glb_look.py -- <folder> <out folder>
Pictures: <name>_<view>.png, looking down -Y (front), -X (side), -Z (top), lit flat, the Meshy texture as is."""
import glob
import math
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
sc.render.resolution_x = sc.render.resolution_y = 512
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.8, 0.8, 0.8)
if sc.render.engine == "BLENDER_WORKBENCH":
    sc.display.shading.light = 'FLAT'
    sc.display.shading.color_type = 'TEXTURE'

for path in sorted(glob.glob(os.path.join(src, "*.glb"))):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    name = os.path.splitext(os.path.basename(path))[0]
    size = hi - lo
    print("LOOK %-28s size x %.3f y %.3f z %.3f  centre %s" % (name, size.x, size.y, size.z,
                                                                tuple(round(c, 3) for c in (lo + hi) / 2)))
    cam_data = bpy.data.cameras.new("c")
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(size) * 1.15
    cam = bpy.data.objects.new("c", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN'))
    sc.collection.objects.link(sun)
    c = (lo + hi) / 2
    d = max(size) * 3
    for view, off, rot in (("front", (0, -d, 0), (math.pi / 2, 0, 0)), ("side", (d, 0, 0), (math.pi / 2, 0, math.pi / 2)),
                           ("top", (0, 0, d), (0, 0, 0))):
        cam.location = c + Vector(off)
        cam.rotation_euler = rot
        sun.rotation_euler = rot
        sc.render.filepath = os.path.join(out, "%s_%s.png" % (name, view))
        bpy.ops.render.render(write_still=True)
