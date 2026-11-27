"""Blood's pitchfork (Tefa's Meshy "blood pitchfork"), in the cube look. A forge design on b_kit.py.
Meshy built it leaning; straightened by 30 degrees (tilt). Measured (b_probe.py): the shaft from the butt x 0, the
tines spread across y +-27 (squeezed) and curve up at their tips, x 200-294.
- Held a little behind the middle of the shaft.
- Blood's stab (QAV PFORK: tiles 3223 then 3224 and back): the fork thrusts forward in two steps and returns.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import cut_scratches, load  # noqa: E402

NAME = "b_pitchfork"
WEAPON = "pitchfork"
FILE = "blood pitchfork"
LENGTH_M = 1.0
TILT = -30.0
GRIP = (110.0, 0.0, -26.0)

STATES = {
    "idle": {},
    "stab1": {"move": {"body": (8.0, 0, 0)}},
    "stab2": {"move": {"body": (16.0, 0, 0)}},
}
TILES = {3222: "idle", 3223: "stab1", 3224: "stab2"}


def build():
    g, m = load(NAME, FILE, LENGTH_M, tilt_deg=TILT)
    cut_scratches(m, 111, 30, parts={"body"}, sides=("+y", "-y", "+z", "-z"))
    return m
