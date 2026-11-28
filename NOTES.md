# Blood: Fresh Supply VR — notes

## 2026-11-28 — the route, and the cube weapons

Tefa: *"do the same with Blood : fresh supply - not even sure how to get it running in VR, but if you do, please find
a way to make the meshy weapons for this game blocky like you did with ashes with blender cube kit, and let's see if
we can play Blood Fresh supply in VR with 3d weapons as well."* Meshy files: `D:\blood fresh supply 3d guns and stuff`
(double barrel, flare gun, tommy gun, napalm launcher, tesla cannon, pitchfork, spray can, voodoo doll, ice pick,
left and right hands).

### The VR route `[inferred-static]`
- Someone else's VR port already plays Blood: **RazeXR PCVR** v1.3.1 (GameOrDie007, github, GPL-2.0, Oct 2026), Team
  Beef's RazeXR moved to PC OpenXR. Found already on this PC as a "PCVR Mods Installer Hub" entry (not installed).
  Building on top of it is the allowed shape (as the Ashes weapons on Ashes 2063 VR). Thanked (starred, followed).
- Fresh Supply's folder holds the classic data (`BLOOD.RFF`, `tiles*.art`, `SOUNDS.RFF`, Cryptic Passage under
  `addons`), which Raze plays. The hub's readme says Fresh Supply "is not supported by this route"; the files are the
  classic ones byte for byte in size (BLOOD.RFF 9,570,681 both here and in the Quest RazeXR copy).
- Installed by hand to `C:\Games\RazeXR PCVR` (the release zip; the data copied to `games\blood`). Its SETUP was NOT
  run: it starts the engine for a moment and may close and edit Steam. Its `build-vrweapons.ps1` was refused by the
  auto-mode guard (an execution-policy bypass on a downloaded script); `cubes/b_pack.py` does the same job in Python.

### How RazeXR holds a weapon `[inferred-static]` (source read, `source/core/vr_weapons.cpp`, `hw_sprites.cpp`)
- One Build voxel (KVX) per weapon tile, chosen per frame from the Blood sprite tile the weapon's QAV would have
  drawn (`vr_weapon_animations.def`: `frame <sprite tile> <voxel tile>`; the LAST mapped tile drawn in a frame wins;
  with a voxel in hand the QAV is not drawn at all, hands included).
- Files: `filter/blood/engine/vr_weapons.def` (voxel -> tile 30000 + slot*10 + frame, `scale`),
  `vr_weapon_animations.def`, `vr_weapon_offsets.def` (yaw / pitch / roll; Blood's are all 0, `up -60` unused).
  The weapon name comes from the file name `vr_<name><frame>.kvx`. Blood's slot names: pitchfork flaregun shotgun
  tommygun napalm dynamite spraycan tesla lifeleech voodoo proximity remote.
- Size: x and y of a voxel are drawn 0.8 * scale map units, z 1.0 * scale; Blood is 41 map units per metre. So a
  voxel is drawn 1.25 times taller than wide, and KVX z is a byte (<= 255).
- Drawn with shade -32 and no light: all shading has to be baked into the colours.
- Not drawn without an OpenXR session (VRWeapons_Active), so a flat run can only prove loading (console `vrweapons`
  prints the table, "model yes"); seeing them needs the headset or the OpenXR Simulator.

### The cube weapons (`cubes/`)
- Same kit as the Ashes Meshy set (mixed cubes, 3.4 mm main cube, continuous one-quarter-deep scratches, round bores
  darkened by depth), built in Blender, then **one voxel per quarter cube** (0.85 mm).
- The gun goes into the KVX lying on its right side (height on KVX x, length on y, width on z) and its placement
  turns it upright with roll +90; its width is squeezed to 0.8 before cubing so the game's 1.25 stretch gives the
  true width back. Seen from the side the cubes are square; from above a quarter deeper than long. The roll's sign
  is worked out from the code `[inferred-static]`: if the guns show upside down, it is -90.
- Baked light: top 1.10, sides 0.90, ends 0.80, underside 0.62, and the kit's cube-to-cube wobble.
- Moving parts follow Blood's own animation pictures (read with `tools/qav.py`, looked at with `tools/art.py`):
  shotgun break-open (SHOTL1 3161-3166) and flash + triggers (2632); flare gun flash + hammer (3173/3174); tommy gun
  flash and cocking knob alternating (3177/3178, 3179-3181); napalm pilot flame flicker (2351-2355) and burst (2343,
  3532-3539); tesla front drum turning 18 degrees a step (3228-3232), flash (3235-3237); pitchfork stab forward in two
  steps (3223/3224); spray can button down + flame (3208); voodoo doll pin in the chest (2439).
- Dynamite, proximity, remote and life leech have no Meshy file: they keep Blood's own voxels. The ice pick has no
  Blood slot (built, not in the game). The hands are not used (weapons are built without hands).
- About 0.5 million visible voxels per gun state (2 MB KVX each). If the headset frame rate drops, the next step is
  half-cube voxels.

### Checks, 2026-11-28 night (Tefa: "run when you need to")
- Flat load check (`cubes/b_flatcheck.py`): RazeXR's table lists all 12 Blood weapons with "model yes, placement yes"
  (50 animation frames); the only log complaints are RazeXR's own script warnings. `[verified-live 2026-11-28, n=1]`
- OpenXR Simulator (`cubes/b_simrun.py`): the level renders in VR and our cube pitchfork is drawn in the right hand,
  tines flat and the lit side of the shaft up, at about 90 FPS. The right way up `[reported by the picture, n=1]`;
  the roll +90 stands until the headset says otherwise.
- Starting: `-map e1m2` works (about a minute to load with this pack); `e1m1` tries Fresh Supply's opening film as
  `cs1.smk` (it is `.ogv`) and does not start. `+give weapons` at start-up runs before the level exists, so the
  launcher cannot hand out every weapon yet (next job). Typing into the game under the simulator is unreliable: the
  simulator's window is in the same process and takes the keys too (it moved the simulated head).
- Size: napalm launcher and tesla cannon are about 1 million visible voxels a state (3.5 MB each), the shotgun and
  tommy gun about 0.5 million. Frame rate with those in hand is for the headset test.

### Tefa in the headset, 2026-11-28
- *"Blood works well! awesome."* `[verified-live 2026-11-28, n=1, Tefa's word]`. No detail yet on size, which way up,
  the moving parts or the frame rate per weapon; those stay asked.

### Tefa's decision, 2026-11-28: the off-hand items
Tefa: *"the ice pick is to be used with the voodoo doll, zippo with the spray can."* So the voodoo doll is stabbed
with the ice pick (not a pin), and the spray can is lit with a zippo, as Blood's own pictures do with the off hand.
- The zippo came in the same night as two Meshy files, "zippo closed" and "zippo open" (lid shut / open): the lid is its
  moving part.
- To find out next: RazeXR draws one voxel, in the weapon hand. The ice pick and the zippo belong in the OTHER hand,
  so either RazeXR can show an off-hand model (not seen in vr_weapons.cpp so far `[inferred-static]`), or our own
  RazeXR build adds one (its source is GPL-2.0). Not started; Tefa: continue tomorrow.
