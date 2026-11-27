"""Blood's tommy gun (Tefa's Meshy "blood tommy gun Blood"), in the cube look. A forge design on b_kit.py.
Measured (b_probe.py): receiver x 63-175 z -24..-42; barrel x 175-250, centre z -29.5, outside r 3.5; cocking knob on
top at x 121-123; pistol grip x 95-115 down to z -78; stick magazine x 131-145 down to z -88.
- The barrel bored through (.45), round in the game.
- Blood's firing frames alternate two pictures (tiles 3177 / 3178, and 3179-3181 for the spray): a big flash with the
  knob forward, then a smaller one with the knob back, so the knob runs back and forth while it fires.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import bore, cut_scratches, flashes, load, park_z, set_part  # noqa: E402

NAME = "b_tommy_gun"
WEAPON = "tommygun"
FILE = "blood tommy gun Blood"
LENGTH_M = 0.85
BORE = (0.0, -29.5)
BORE_R, BREECH_X, MUZZLE_X = 1.8, 176.0, 250.0
KNOB = (116, 130, -6, 6, -23.5, -16)
GRIP = (104.0, 0.0, -60.0)
FLASH_PARK = {"flash_a": park_z(0), "flash_b": park_z(1)}

STATES = {
    "idle": {},
    "fire_a": {"show": ["flash_a"]},
    "fire_b": {"show": ["flash_b"], "move": {"knob": (-5.0, 0, 0)}},
}
TILES = {3176: "idle", 3177: "fire_a", 3178: "fire_b", 3179: "fire_b", 3180: "fire_a", 3181: "fire_b"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    bore(m, BREECH_X, MUZZLE_X, BORE[0], BORE[1], BORE_R)
    a0, a1, b0, b1, c0, c1 = KNOB
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "knob")
    cut_scratches(m, 81, 24, parts={"body"})
    flashes(m, MUZZLE_X, BORE[1], BORE[0], scale=0.8, names=("flash_a", "flash_b"))
    return m
