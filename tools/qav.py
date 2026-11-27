"""Blood's weapon animations (QAV), read from BLOOD.RFF (Build PC, 2026-11-28).
    python qav.py <BLOOD.RFF> SHOTF1 SHOTL1 ...     every frame's tiles, layer by layer
    python qav.py <BLOOD.RFF> --weapon shotgun       every QAV of that weapon
Layout as Raze's getQAV (source/games/blood/src/qav.cpp): 8 bytes, nFrames, ticksPerFrame, duration, x, y, nSprite,
4 bytes; then per frame callback, sound (4 + 4 bytes), 8 tile layers of (picnum, x, y, z, stat, shade, pal, angle).
RazeXR shows the voxel mapped to the LAST mapped tile the weapon draws in a frame (vr_weapons.cpp NoteDrawnTile)."""
import struct
import sys

from kvx import read_rff

# qav.h's names by weapon (the RFF holds them under these names)
WEAPON_QAVS = {
    "pitchfork": "FORKUP FORKIDLE PFORK FORKDOWN".split(),
    "flaregun": "FLARUP FLARIDLE FLARFIR2 FLARDOWN".split(),
    "shotgun": "SHOTUP SHOTI3 SHOTI2 SHOTI1 SHOTF1 SHOTF2 SHOTF3 SHOTL1 SHOTDOWN".split(),
    "tommygun": "TOMUP TOMIDLE TOMFIRE TOMSPRED TOMDOWN".split(),
    "napalm": "NAPUP NAPIDLE NAPFIRE NAPDOWN".split(),
    "spraycan": "LITEOPEN LITEFLAM LITEIDLE LITECLO2 CANPREF CANIDLE CANFIRE CANDOWN CANFIRE2 CANDROP CANTHRO".split(),
    "tesla": "SGUNUP SGUNIDL1 SGUNIDL2 SGUNFIR1 SGUNFIR4 SGUNPRE SGUNPOST SGUNDOWN".split(),
    "voodoo": "VDUP VDIDLE1 VDIDLE2 VDFIRE1 VDFIRE2 VDFIRE3 VDFIRE4 VDFIRE5 VDFIRE6 VDDOWN VDSPEL1".split(),
}


def read_qav(b):
    n, tpf, dur, x, y, _ns = struct.unpack_from("<6i", b, 8)
    frames = []
    p = 36
    for _ in range(n):
        cb, snd = struct.unpack_from("<ii", b, p)
        p += 12
        layers = []
        for _j in range(8):
            pic, tx, ty, tz, stat = struct.unpack_from("<5i", b, p)
            shade, pal = struct.unpack_from("<bB", b, p + 20)
            layers.append(dict(pic=pic, x=tx, y=ty, z=tz, stat=stat, shade=shade, pal=pal))
            p += 24
        frames.append(dict(callback=cb, sound=snd, layers=layers))
    return dict(frames=frames, ticks=tpf, duration=dur)


def show(lumps, name):
    b = lumps.get(name.upper() + ".QAV")
    if b is None:
        print(name, "not in the archive")
        return
    q = read_qav(b)
    print("%s: %d frames, %d ticks each" % (name, len(q["frames"]), q["ticks"]))
    for i, f in enumerate(q["frames"]):
        pics = ["%d@%d,%d" % (l["pic"], l["x"], l["y"]) for l in f["layers"] if l["pic"] > 0]
        extra = (" cb%d" % f["callback"]) if f["callback"] >= 0 else ""
        print("  %2d: %s%s" % (i, "  ".join(pics), extra))


if __name__ == "__main__":
    lumps = read_rff(sys.argv[1])
    names = sys.argv[2:]
    if names and names[0] == "--weapon":
        names = WEAPON_QAVS[names[1]]
    for n in names:
        show(lumps, n)
