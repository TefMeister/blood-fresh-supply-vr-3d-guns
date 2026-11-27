r"""Types console lines into the running Blood (RazeXR) window, found by the sim run's process id (Build PC,
2026-11-28). The window is brought forward for the typing only.
    python b_type.py "map e1m1" "give weapons" ...       (the console must already be open; `--toggle` opens it first)
"""
import ctypes
import ctypes.wintypes as w
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "github-backups", "ashes-2063-weapons", "tools"))
import gzdrive as g  # noqa: E402

PIDFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".simrun.pid")


def window(pid):
    """The game's own window. Not just any window of the process: the OpenXR Simulator opens its window inside the
    game's process too, and keys sent there move the simulated head (2026-11-28)."""
    for h, t in g.all_windows():
        got = w.DWORD()
        g.u32.GetWindowThreadProcessId(h, ctypes.byref(got))
        if got.value == pid and "BLOOD" in t.upper() and not t.startswith("OpenXR Simulator"):
            return h
    return None


def _ours_in_front(pid):
    """gzdrive's guard, for this game: keys go out only while the window in front is this very process (a key typed
    into the wrong window once crashed Claude Code, gzdrive.game_in_front)."""
    def check():
        got = w.DWORD()
        g.u32.GetWindowThreadProcessId(g.u32.GetForegroundWindow(), ctypes.byref(got))
        return got.value == pid
    return check


if __name__ == "__main__":
    pid = int(open(PIDFILE).read())
    g.game_in_front = _ours_in_front(pid)
    h = window(pid)
    if not h:
        raise SystemExit("no game window")
    g.fg(h)
    lines = sys.argv[1:]
    if lines and lines[0] == "--toggle":
        g.key("tilde")
        time.sleep(0.5)
        lines = lines[1:]
    for ln in lines:
        g.typestr(ln)
        g.key("enter")
        time.sleep(1.5)
    print("typed", len(lines), "lines")
