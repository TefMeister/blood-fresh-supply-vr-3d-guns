r"""Starts Blood with the cube weapons on the OpenXR Simulator, for pictures with nobody in the headset (Build PC,
2026-11-28). Tefa okayed launches for this job ("run when you need to").
    python b_simrun.py start <slot>      e.g. 3 for the shotgun; prints the process id
    python b_simrun.py stop              closes it with a window close
The simulator is chosen for this one process (XR_RUNTIME_JSON), never machine-wide. vr_weapon_debug pins the held
weapon 30 map units in front of the eye, ignoring the controller; vr_weapon_rot_yaw 90 turns it side-on, so the
picture shows the weapon from its right side. A separate config keeps these test switches out of the real one."""
import ctypes
import ctypes.wintypes as w
import os
import subprocess
import sys

RAZE = os.path.join("C:" + os.sep, "Games", "RazeXR PCVR")
SIM = os.path.join("D:" + os.sep, "claude video game stuff", "tools", "OpenXR-Simulator", "openxr_simulator.json")
PIDFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".simrun.pid")


def start(slot, extra=()):
    env = dict(os.environ, XR_RUNTIME_JSON=SIM)
    args = [os.path.join(RAZE, "raze.exe"), "-nosetup", "-portable",
            "-gamegrp", os.path.join(RAZE, "games", "blood", "BLOOD.RFF"),
            "-file", os.path.join(RAZE, "assets", "blood_cube_weapons.pk3"),
            "-config", os.path.join(RAZE, "config", "Blood cube weapons sim.ini"),
            "+set", "snd_musicvolume", "0", "+set", "developer", "3",
            "+logfile", os.path.join(RAZE, "logs", "Blood cube weapons sim.log"),
            "+set", "vr_weapon_debug", "0", "+set", "vr_weapon_rot_yaw", "0",
            "-map", "e1m2", "+wait", "1500", "+give", "weapons", "+give", "ammo", "+wait", "70", "+slot", str(slot), *extra]
    p = subprocess.Popen(args, cwd=RAZE, env=env)
    open(PIDFILE, "w").write(str(p.pid))
    print(p.pid)


def stop():
    pid = int(open(PIDFILE).read())
    u32 = ctypes.windll.user32

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def cb(h, _):
        got = w.DWORD()
        u32.GetWindowThreadProcessId(h, ctypes.byref(got))
        if got.value == pid:
            u32.PostMessageW(h, 0x0010, 0, 0)
        return True
    u32.EnumWindows(cb, 0)
    print("close sent to", pid)


if __name__ == "__main__":
    if sys.argv[1] == "start":
        start(sys.argv[2], sys.argv[3:])
    else:
        stop()
