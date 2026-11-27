"""Blood's tesla cannon (Tefa's Meshy "tesla cannon"), in the cube look. A forge design on b_kit.py.
Measured (b_probe.py): body x 0-212 z -48..-112, carry handle on top x 60-130; the front drum a hollow ring at
x 208 round (y -6, z -71.5), outside r 18.5, inside r 13; pistol grip x 2-20 down to z -112.
- The drum's mouth bored deeper, round in the game.
- Blood's tesla turns its barrel cluster while it fires (tiles 3228-3232, five steps): the front drum turns 18 degrees
  a step about its own axis. After a burst (3235-3237, the smoke) a flash at the mouth.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import SQUASH, bore, cut_scratches, flashes, load, park_z, set_part  # noqa: E402

NAME = "b_tesla"
WEAPON = "tesla"
FILE = "tesla cannon"
LENGTH_M = 0.72
AXIS = (-6.0, -71.5)
DRUM_X, DRUM_R = 150.0, 19.5
MUZZLE_X = 212.0
GRIP = (10.0, 0.0, -88.0)
FLASH_PARK = {"flash_a": park_z(0)}
STEP = 18.0

STATES = {"idle": {}}
STATES.update({"turn%d" % k: {"spin": {"drum": (STEP * k, AXIS)}} for k in range(1, 5)})
STATES["fire"] = {"show": ["flash_a"]}
TILES = {3227: "idle", 3228: "idle", 3229: "turn1", 3230: "turn2", 3231: "turn3", 3232: "turn4",
         3235: "fire", 3236: "fire", 3237: "fire"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    bore(m, MUZZLE_X - 26, MUZZLE_X, AXIS[0], AXIS[1], 12.0)
    set_part(m, lambda x, y, z: x >= DRUM_X and math.hypot((y - AXIS[0]) / SQUASH, z - AXIS[1]) <= DRUM_R, "drum")
    cut_scratches(m, 101, 30, parts={"body", "drum"})
    flashes(m, MUZZLE_X, AXIS[1], AXIS[0], scale=1.2, names=("flash_a",))
    return m
