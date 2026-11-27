"""Blood's voodoo doll (Tefa's Meshy "blood voodoo doll"), in the cube look. A forge design on b_kit.py.
Meshy built it standing, facing -y; turned a quarter about z so its face looks back at the player (-x) while it is
held up in front.
- Held round its body.
- Blood's stab (VDFIRE, tile 2439): a pin goes into the doll's chest.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import cut_scratches, load  # noqa: E402

NAME = "b_voodoo"
WEAPON = "voodoo"
FILE = "blood voodoo doll"
LENGTH_M = 0.060
TURN = ("Z", 90.0)
GRIP = (8.8, 0.0, -62.0)                # round its body, below the chest (the doll is z -17 to -90)
HIDDEN = ["pin"]
PIN_STEEL, PIN_HEAD = (190, 192, 196), (170, 24, 24)

STATES = {
    "idle": {},
    "stab": {"show": ["pin"]},
}
TILES = {2438: "idle", 2439: "stab"}


def build():
    g, m = load(NAME, FILE, LENGTH_M, turn=TURN)
    cut_scratches(m, 131, 10, parts={"body"}, sides=("-x", "+y", "-y"), length=(3.0, 7.0))
    # the pin: a needle into the chest from the front (-x), its red round head sticking out
    lo, hi = m._qbounds()
    zq = int(lo[2] + (hi[2] - lo[2]) * 0.62)
    q = m.surface_q("-x", 0, zq)
    if q is not None:
        fx = q[0]
        for k in range(-24, 10):
            m.put_q(fx + k, 0, zq, PIN_STEEL, part="pin")
        for a in range(-3, 1):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    m.put_q(fx - 24 + a, b, zq + c, PIN_HEAD, part="pin")
    return m
