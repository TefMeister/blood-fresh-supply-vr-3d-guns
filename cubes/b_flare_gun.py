"""Blood's flare gun (Tefa's Meshy "blood flare gun", a Hebel-style flare pistol), in the cube look. A forge design
on b_kit.py. Measured (b_probe.py): barrel x 43-100, centre z -24, outside r 5; hammer spur on top at x 23-27; grip
x 2-16 down to z -64.
- The barrel bored through (a 26.5 mm flare bore), round in the game.
- Blood's firing frames (QAV FLARFIR2, tiles 3173 and 3174): a flash at the muzzle and the hammer falls forward.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import bore, cut_scratches, flashes, load, park_z, set_part  # noqa: E402

NAME = "b_flare_gun"
WEAPON = "flaregun"
FILE = "blood flare gun"
LENGTH_M = 0.34
BORE = (0.0, -24.0)
BORE_R, BREECH_X, MUZZLE_X = 3.6, 44.0, 100.0
HAMMER = (19, 31, -5, 5, -23.0, -16)     # the spur above the frame
HAMMER_PIN = (27.0, 0.0, -26.0)
GRIP = (9.0, 0.0, -50.0)
FLASH_PARK = {"flash_a": park_z(0)}

STATES = {
    "idle": {},
    "fire": {"show": ["flash_a"], "hinge": {"hammer": (-30.0, HAMMER_PIN)}},
}
TILES = {3171: "idle", 3173: "fire", 3174: "fire", 3175: "idle"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    bore(m, BREECH_X, MUZZLE_X, BORE[0], BORE[1], BORE_R)
    a0, a1, b0, b1, c0, c1 = HAMMER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "hammer")
    cut_scratches(m, 71, 12, parts={"body"}, length=(3.0, 9.0))
    flashes(m, MUZZLE_X, BORE[1], BORE[0], scale=0.8, names=("flash_a",))
    return m
