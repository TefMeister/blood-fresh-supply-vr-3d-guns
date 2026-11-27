"""Blood's napalm launcher (Tefa's Meshy "napalm launcher"), in the cube look. A forge design on b_kit.py.
Measured (b_probe.py): the launch tube x 15-235, centre z -36, outside r 16.5; the nozzle at its front x 222-235, a
ring round (y -1, z -38.5); the tank under it x 64-180; the grip x 2-24 down to z -104.
- The nozzle and the front of the tube bored out, round in the game.
- A pilot flame flickers at the nozzle while it is held (Blood's tiles 2351-2355, five sizes in turn), and on a shot
  (2343, the glowing launcher, and the sparks 3532-3539) a big burst.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_kit import bore, cut_scratches, flashes, load, park_z  # noqa: E402

NAME = "b_napalm"
WEAPON = "napalm"
FILE = "napalm launcher"
LENGTH_M = 0.80
BORE = (-1.0, -38.5)
BORE_R, BREECH_X, MUZZLE_X = 5.5, 180.0, 235.0
GRIP = (14.0, 0.0, -80.0)
PILOT = ("flash_pa", "flash_pb", "flash_pc")
FLASH_PARK = {"flash_pa": park_z(0), "flash_pb": park_z(1), "flash_pc": park_z(2), "flash_fa": park_z(3)}

STATES = {
    "idle": {"show": ["flash_pc"]},
    "pilot1": {"show": ["flash_pb"]},
    "pilot2": {"show": ["flash_pa"]},
    "pilot3": {"show": ["flash_pb", "flash_pc"]},
    "pilot4": {"show": ["flash_pa", "flash_pc"]},
    "pilot5": {"show": ["flash_pb"]},
    "fire": {"show": ["flash_fa"]},
}
TILES = {2350: "idle", 2351: "pilot1", 2352: "pilot2", 2353: "pilot3", 2354: "pilot4", 2355: "pilot5",
         2343: "fire", 3532: "fire", 3533: "fire", 3534: "fire", 3535: "fire", 3536: "fire", 3537: "fire",
         3538: "fire", 3539: "fire"}


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    bore(m, BREECH_X, MUZZLE_X, BORE[0], BORE[1], BORE_R)
    cut_scratches(m, 91, 26, parts={"body"})
    flashes(m, MUZZLE_X, BORE[1], BORE[0], scale=0.35, names=PILOT)
    flashes(m, MUZZLE_X, BORE[1], BORE[0], scale=1.4, names=("flash_fa",), first=3)
    return m
