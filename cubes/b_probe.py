"""Measure a Blood Meshy weapon before designing it, in the design's own (squeezed) axes (Build PC, 2026-11-28):
    blender -b --factory-startup --python b_probe.py -- <glb name> <length m> <tilt deg> <turn axis:deg|-> side|x:<x>,...
side: the outline seen from the side, x along, z down the rows ('#' inside at any y), every 2nd main cube.
x:..: cross-sections, y from the gun's right on the left."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_kit  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
turn = None if a[3] == "-" else (a[3].split(":")[0], float(a[3].split(":")[1]))
g = b_kit.BMeshy(b_kit.glb(a[0]), float(a[1]), tilt_deg=float(a[2]), turn=turn)
lo, hi = g.lo, g.hi
print("PROBE bounds lo", tuple(round(v, 1) for v in lo), "hi", tuple(round(v, 1) for v in hi))
if a[4] == "side":
    step = 2
    for z in range(int(hi.z) + 1, int(lo.z) - 1, -step):
        row = ""
        for x in range(int(lo.x) - 1, int(hi.x) + 2, step):
            row += "#" if any(g.inside(x + .5, y + .5, z + .5) for y in range(int(lo.y), int(hi.y) + 1, 2)) else "."
        print("PROBE z=%4d %s" % (z, row))
    print("PROBE        x from %d, every %d" % (int(lo.x) - 1, step))
else:
    for x in (float(v) for v in a[4].split(":")[1].split(",")):
        print("PROBE x=%g  (y %d .. %d)" % (x, int(lo.y) - 1, int(hi.y) + 1))
        for z in range(int(hi.z) + 1, int(lo.z) - 1, -1):
            print("PROBE  z=%4d %s" % (z, "".join("#" if g.inside(x + .5, y + .5, z + .5) else "."
                                                 for y in range(int(lo.y) - 1, int(hi.y) + 2))))
