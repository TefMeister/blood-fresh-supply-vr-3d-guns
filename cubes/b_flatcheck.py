r"""Flat load check of the Blood cube weapons (Build PC, 2026-11-28). Ask Tefa before running it: it starts the game.
    python b_flatcheck.py
Starts RazeXR PCVR flat and windowed (-novr, 1280x720) with the launcher's own arguments, waits in the first level,
prints RazeXR's weapon table (console `vrweapons`: each Blood weapon's tile, "model yes/no", "placement yes/no"),
takes a picture, quits through the console, and lists the log lines that look like problems. RazeXR draws held
weapons only in VR (VRWeapons_Active), so this proves the pack LOADS; seeing them needs the headset or the simulator.
Everything goes to _work/flatcheck/."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "github-backups", "ashes-2063-weapons", "tools"))
import b_vox  # noqa: E402

RAZE = os.path.join("C:" + os.sep, "Games", "RazeXR PCVR")
OUT = os.path.join(b_vox.OUT, "flatcheck")
BAD = ("error", "unable", "not found", "invalid", "couldn't", "could not", "missing", "warning", "not drawn")


def main():
    os.makedirs(OUT, exist_ok=True)
    log = os.path.join(OUT, "console.log")
    args = [os.path.join(RAZE, "raze.exe"), "-nosetup", "-portable", "-novr",
            "-gamegrp", os.path.join(RAZE, "games", "blood", "BLOOD.RFF"),
            "-file", os.path.join(RAZE, "assets", "blood_cube_weapons.pk3"),
            "-config", os.path.join(RAZE, "config", "Blood cube weapons flat.ini"),
            "+set", "snd_musicvolume", "0", "+set", "vid_fullscreen", "0", "+set", "win_w", "1280",
            "+set", "win_h", "720", "+set", "developer", "3", "+logfile", log,
            "-map", "e1m1", "+wait", "250", "+give", "weapons", "+give", "ammo",
            "+wait", "350", "+vrweapons", "+wait", "70", "+screenshot", "+wait", "70", "+quit"]
    p = subprocess.Popen(args, cwd=RAZE)
    try:
        p.wait(timeout=180)
    except subprocess.TimeoutExpired:
        p.kill()
        print("the game did not quit by itself in 3 minutes; stopped")
    text = open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(log) else []
    table = [ln for ln in text if ln.strip().startswith("slot")]
    print("weapon table (%d rows):" % len(table))
    for ln in table:
        print("  ", ln.strip())
    hits = [ln for ln in text if any(b in ln.lower() for b in BAD)]
    print(len(text), "log lines,", len(hits), "look like problems")
    for ln in hits[:60]:
        print("  ", ln)


if __name__ == "__main__":
    main()
