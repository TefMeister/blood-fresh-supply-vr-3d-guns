r"""Packs the cube weapons for RazeXR PCVR's Blood (Build PC, 2026-11-28):
    python b_pack.py <design short name> [...]
Writes _work/pk3/blood_cube_weapons.pk3 and copies it to the RazeXR folder's assets\. It holds EVERY Blood hand weapon,
so the launcher loads it in place of RazeXR's own vrweapons.pk3:
- ours: _work/vox/<weapon>_<state>.kvx (b_vox.py) as models/weapons/blood/vr_<weapon><n>.kvx, n in the design's
  STATES order (0 = at rest), on the weapon's own tile decade (30000 + slot * 10, as RazeXR numbers them);
- the rest: Blood's own pickup voxels out of the player's BLOOD.RFF, as RazeXR's build-vrweapons.ps1 picks them
  (nothing of Blood's is stored in this repo or shipped).
Definitions: RazeXR's three .def files out of its raze.pk3 (vrweapons/filter/blood/engine/), with our weapons' lines
replaced: their voxels (b_vox.DEF_SCALE), their animation frames (the design's TILES: Blood's own sprite tile -> state)
and their placement (roll +90: ours lie on their side in the file, b_vox.py)."""
import os
import re
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b_vox  # noqa: E402
from kvx import read_rff  # noqa: E402

RAZE = os.path.join("C:" + os.sep, "Games", "RazeXR PCVR")
RFF = os.path.join(RAZE, "games", "blood", "BLOOD.RFF")
OUT = os.path.join(b_vox.OUT, "pk3", "blood_cube_weapons.pk3")
# build-vrweapons.ps1's $SOURCEMAP for Blood: model path -> the pickup voxel it is
ORIGINAL = {"flaregun": "FLAREGUN.KVX", "shotgun": "SHOTGUN.KVX", "tommygun": "TOMMYGUN.KVX",
            "dynamite": "TNTBUNDL.KVX", "spraycan": "SPRAYCAN.KVX", "tesla": "SPEARGUN.KVX",
            "lifeleech": "HELLSTAF.KVX", "voodoo": "VOODOO.KVX", "proximity": "TNTPROX.KVX", "remote": "REMOTE.KVX",
            "napalm0": "DARKGUN.KVX"}
ROLL = 90


def their_defs():
    z = zipfile.ZipFile(os.path.join(RAZE, "raze.pk3"))
    base = "vrweapons/filter/blood/engine/"
    return {n: z.read(base + n).decode("utf-8") for n in ("vr_weapons.def", "vr_weapon_animations.def",
                                                           "vr_weapon_offsets.def")}


def bundled():
    z = zipfile.ZipFile(os.path.join(RAZE, "assets", "vrweapons_models.pk3"))
    return {n: z.read(n) for n in z.namelist() if n.startswith("models/weapons/blood/")}


def strip_block(text, name):
    """Takes the 'weapon <name> { ... }' block out of a .def."""
    return re.sub(r"(?ms)^weapon\s+%s\s*\{.*?^\}\s*" % re.escape(name), "", text)


def main(shorts):
    designs = [b_vox.design(s) for s in shorts]
    ours = {d.WEAPON: d for d in designs}
    defs = their_defs()
    rff = read_rff(RFF)
    extra = bundled()
    files = {}
    # their voxel lines, minus ours
    keep, decade = [], {}
    for line in defs["vr_weapons.def"].splitlines():
        m = re.match(r'\s*voxel\s+"models/weapons/blood/vr_([a-z]+?)(\d?)\.kvx"\s*\{\s*tile\s+(\d+)', line)
        if m:
            decade.setdefault(m.group(1), int(m.group(3)) // 10 * 10)
            if m.group(1) in ours:
                continue
        keep.append(line)
    weapons_def = "\n".join(keep).rstrip() + "\n\n// Tefa's Meshy weapons in the cube look (blood-fresh-supply-vr, b_vox.py)\n"
    anim_def = defs["vr_weapon_animations.def"]
    off_def = defs["vr_weapon_offsets.def"]
    for w, d in ours.items():
        base = decade[w]
        for n, st in enumerate(d.STATES):
            path = "models/weapons/blood/vr_%s%d.kvx" % (w, n)
            files[path] = open(os.path.join(b_vox.OUT, "vox", "%s_%s.kvx" % (w, st)), "rb").read()
            weapons_def += 'voxel "%s" { tile %d  scale %.5f }\n' % (path, base + n, b_vox.DEF_SCALE)
        anim_def = strip_block(anim_def, w)
        states = list(d.STATES)
        anim_def += "\nweapon %s\n{\n" % w + "".join("    frame  %d  %d\n" % (t, base + states.index(s))
                                                   for t, s in sorted(d.TILES.items())) + "}\n"
        block = re.search(r"(?ms)^weapon\s+%s\s*\{.*?^\}" % w, off_def)
        new = re.sub(r"(?m)^(\s*roll\s+)\S+", r"\g<1>%d" % ROLL, block.group(0))
        off_def = off_def.replace(block.group(0), new)
    # everyone else: Blood's own voxels, RazeXR's bundled frames where they exist
    for line in weapons_def.splitlines():
        m = re.match(r'\s*voxel\s+"(models/weapons/blood/vr_([a-z]+\d?)\.kvx)"', line)
        if not m or m.group(1) in files:
            continue
        if m.group(1) in extra:
            files[m.group(1)] = extra[m.group(1)]
        elif m.group(2) in ORIGINAL and ORIGINAL[m.group(2)] in rff:
            files[m.group(1)] = rff[ORIGINAL[m.group(2)]]
        else:
            print("no model for", m.group(1), "- that weapon keeps its flat picture")
    eng = "filter/blood/engine/"
    files[eng + "vr_weapons.def"] = weapons_def.encode()
    files[eng + "vr_weapon_animations.def"] = anim_def.encode()
    files[eng + "vr_weapon_offsets.def"] = off_def.encode()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(files):
            z.writestr(k, files[k])
    shutil.copy2(OUT, os.path.join(RAZE, "assets", "blood_cube_weapons.pk3"))
    print(OUT, len(files), "files,", os.path.getsize(OUT) // 1024, "KB; ours:", ", ".join(sorted(ours)))


if __name__ == "__main__":
    main(sys.argv[1:])
