"""Tefa's Meshy "blood ice pick", in the cube look. A forge design on b_kit.py. Blood has no ice pick weapon slot, so
it is built but not packed until Tefa says where it goes. Measured (b_probe.py): the wooden handle x 0-38, the spike
x 38-73.5 along z -22.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import cut_scratches, load  # noqa: E402

NAME = "b_ice_pick"
WEAPON = "icepick"
FILE = "blood ice pick"
LENGTH_M = 0.25
GRIP = (19.0, 0.0, -23.0)

STATES = {"idle": {}}
TILES = {}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    cut_scratches(m, 141, 8, parts={"body"}, sides=("+y", "-y", "+z", "-z"), length=(3.0, 8.0))
    return m
