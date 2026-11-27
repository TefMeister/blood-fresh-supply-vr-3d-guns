r"""Writes the Blood cube-weapons test launcher into the RazeXR PCVR folder and a shortcut to it on the desktop, in
"doom and ashes stuff\blood tests" (as every Ashes test launcher has one in "ashes tests") (Build PC, 2026-11-28).
    python b_launch.py
The launcher starts RazeXR PCVR on the Blood data copied out of Fresh Supply (games\blood), with
blood_cube_weapons.pk3 in place of RazeXR's own vrweapons.pk3 (b_pack.py: every Blood hand weapon, ours where Tefa
made one), music off, straight into the first level with every weapon and plenty of ammunition (testing only)."""
import os
import subprocess

RAZE = os.path.join("C:" + os.sep, "Games", "RazeXR PCVR")
TESTS = os.path.join(os.path.expanduser("~"), "Desktop", "doom and ashes stuff", "blood tests")
NAME = "Play Blood VR (cube weapons)"

BAT = "\r\n".join([
    "@echo off",
    "rem Blood (Fresh Supply's data) in RazeXR PCVR, with Tefa's Meshy weapons in the cube look.",
    "rem Start Virtual Desktop and connect the headset before running this.",
    "setlocal",
    'set "ROOT=%~dp0"',
    'set "ROOT=%ROOT:~0,-1%"',
    'cd /d "%ROOT%"',
    'if not exist "%ROOT%\\logs" md "%ROOT%\\logs"',
    'if not exist "%ROOT%\\config" md "%ROOT%\\config"',
    'if not exist "%ROOT%\\assets\\blood_cube_weapons.pk3" (echo  *** the cube weapons pack is missing & pause & exit /b 1)',
    '"%ROOT%\\raze.exe" -nosetup -portable -gamegrp "%ROOT%\\games\\blood\\BLOOD.RFF" '
    '-file "%ROOT%\\assets\\blood_cube_weapons.pk3" +set mus_extendedlookup 1 +set snd_musicvolume 0 '
    '-config "%ROOT%\\config\\Blood cube weapons.ini" +logfile "%ROOT%\\logs\\Blood cube weapons.log" '
    '-map e1m2 +wait 250 +give weapons +give ammo %*',
    "endlocal", ""])


def main():
    bat = os.path.join(RAZE, NAME + ".bat")
    with open(bat, "w", newline="") as f:
        f.write(BAT)
    os.makedirs(TESTS, exist_ok=True)
    lnk = os.path.join(TESTS, NAME + ".lnk")
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s'); $s.TargetPath='%s'; $s.WorkingDirectory='%s';"
          " $s.IconLocation='%s,0'; $s.Save()" % (lnk, bat, RAZE, os.path.join(RAZE, "raze.exe")))
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    print(bat, "->", lnk)


if __name__ == "__main__":
    main()
