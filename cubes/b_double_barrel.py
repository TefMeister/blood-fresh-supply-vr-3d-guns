"""Blood's shotgun (Tefa's Meshy "blood double barrel"), in the cube look. A forge design on b_kit.py.
Measured (b_probe.py, squeezed width): side-by-side barrels from the breech face x 97 (over the action, z above -37) to the muzzle x 250, centre z -28,
bores at y -5.75 and 4.75; the wooden fore-end under them to x 233; twin triggers x 56-74 in a guard to z -79; the
wrist of the stock behind the guard is the grip.
- Both barrels bored through, round in the game (b_kit.bore), from the breech to the muzzle.
- A break action, as Blood's own reload (QAV SHOTL1: tiles 3161 tipping, 3162-3165 open while the shells go in,
  3166 closing): the barrels and fore-end tip down about a pin under the breech.
- On a shot (tile 2632, the first two firing frames) both muzzles flash and the triggers go back.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import bore, cut_scratches, flashes, load, park_z, set_part  # noqa: E402

NAME = "b_double_barrel"
WEAPON = "shotgun"                      # RazeXR's name for the slot (weapon.cpp vrNames)
FILE = "blood double barrel"
LENGTH_M = 0.85
BORES = [(-5.75, -28.0), (4.75, -28.0)]
BORE_R, BREECH_X, MUZZLE_X = 3.2, 97.0, 250.0
HINGE = (137.0, 0.0, -38.0)              # the front of the action, under the barrels
TRIGGER = (55, 75, -3.5, 2.5, -75, -60.5)
GRIP = (40.0, 0.0, -58.0)               # where the controller holds it (the stock's wrist)
FLASH_PARK = {"flash_a": park_z(0), "flash_b": park_z(1)}

STATES = {
    "idle": {},
    "fire": {"show": ["flash_a", "flash_b"], "move": {"trigger": (-1.0, 0, 0)}},
    "half": {"hinge": {"barrels": (-16.0, HINGE)}},
    "open": {"hinge": {"barrels": (-38.0, HINGE)}},
}
TILES = {2629: "idle", 2632: "fire", 3161: "half", 3162: "open", 3163: "open", 3164: "open", 3165: "open",
         3166: "half"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    for y, z in BORES:
        bore(m, BREECH_X, MUZZLE_X, y, z, BORE_R)
    set_part(m, lambda x, y, z: (x >= BREECH_X and z > -37.0) or x >= HINGE[0], "barrels")
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    cut_scratches(m, 61, 22, parts={"body", "barrels"})
    flashes(m, MUZZLE_X, BORES[0][1], BORES[0][0], scale=0.65, names=("flash_a",))
    flashes(m, MUZZLE_X, BORES[1][1], BORES[1][0], scale=0.65, names=("flash_b",), first=1)
    return m
