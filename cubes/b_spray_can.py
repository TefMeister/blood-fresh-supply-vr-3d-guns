"""Blood's spray can (Tefa's Meshy "blood spray can"), in the cube look. A forge design on b_kit.py.
Meshy built it standing, as it is held. Measured (b_probe.py): the can x 0-21 (7 cm across), z -26..-76; the cap and
its nozzle on top, z -17..-25.
- Held round its middle, upright, the nozzle forward.
- Blood's spray (CANFIRE, tile 3208): the button goes down and the flame comes out of the nozzle.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import cut_scratches, flashes, load, park_z, set_part  # noqa: E402

NAME = "b_spray_can"
WEAPON = "spraycan"
FILE = "blood spray can"
LENGTH_M = 0.0717
GRIP = (10.5, 0.0, -50.0)
NOZZLE = (10.5, 0.0, -21.5)
FLASH_PARK = {"flash_a": park_z(0)}

STATES = {
    "idle": {},
    "fire": {"show": ["flash_a"], "move": {"button": (0, 0, -1.0)}},
}
TILES = {3207: "idle", 3182: "idle", 3208: "fire"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    set_part(m, lambda x, y, z: z > -25.5, "button")
    cut_scratches(m, 121, 14, parts={"body"}, sides=("+y", "-y", "+x", "-x"), length=(3.0, 8.0))
    flashes(m, 21.5, NOZZLE[2], NOZZLE[1], scale=0.6, names=("flash_a",))
    return m
