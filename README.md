# Blood: Fresh Supply VR — cube weapons

Tefa's Meshy remakes of Blood's weapons, given the blocky cube-kit look of the Ashes 2063 Meshy set, held in the
hand in **RazeXR PCVR** (GameOrDie007's PC VR port of Team Beef's RazeXR; Blood runs on its Raze engine from the
classic data that Fresh Supply also ships).

Fresh Supply itself (Nightdive's KEX engine) has no VR route; RazeXR PCVR already plays Blood in stereo VR with
roomscale motion controls and holds a **voxel** (Build KVX) weapon at the controller. This project replaces those
voxels with ours. Nothing of RazeXR is changed; our pack is loaded in place of its own weapons pack.

| folder | what |
| --- | --- |
| `cubes/` | the cube kit for Blood (`b_kit.py`), one design per weapon (`b_<weapon>.py`), the voxel converter (`b_vox.py`), the pack (`b_pack.py`), the launcher (`b_launch.py`), the measuring probe (`b_probe.py`) |
| `tools/` | readers for Blood's archive and voxels (`kvx.py`), weapon animations (`qav.py`), pictures (`art.py`), a first look at the Meshy files (`glb_look.py`) |
| `NOTES.md` | what was found and decided, dated |

Built on: [RazeXR PCVR](https://github.com/GameOrDie007/RazeXR-PCVR) (GPL-2.0) by GameOrDie007, Team Beef's RazeXR,
Raze (the ZDoom team's Build engine port), and the forge cube kit (`blender-cubekit`) and Ashes 2063 Meshy-set kit
of our own. If you should be credited here and are not, please open an issue.

No game data is stored here: Blood's voxels, pictures and animations are read from the player's own `BLOOD.RFF`.
