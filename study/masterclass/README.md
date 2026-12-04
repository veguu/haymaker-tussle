# Motion and effects, read from the artists' own data

Built 2026-12-02 from the owner's downloaded Studio files. Not part of the game. What it taught is in the vault:
`08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md` and
`63 VFX Creation/Pro VFX Curves and Construction - Read From the Artists' Own Nodes.md` and
`63 VFX Creation/Staged Skill Effects - Gather, Collapse, Erupt, Aftermath.md`,
`63 VFX Creation/Whole Performances - Body, Camera, Colour and Effects on One Timeline.md`, and
`63 VFX Creation/Giant Shapes From Beams - Petals, Outlines and a Flower That Opens.md`.

Run everything from this folder with Blender's Python. Outputs go to `out/` and stay on the PC, like the downloads.

| Tool | What it does |
|---|---|
| `tools/flowcheck.py <clip.rbxm>` | Does a clip move like the pros' clips? **Run it on every new animation** |
| `tools/flow.py`, `tools/combo.py` | Make a clip from poses with the measured stroke. `combo.py` is the example |
| `tools/rebuild.py <clip>` | Rebuild a pro clip from its key poses |
| `tools/unbake.py <clip>` | Recover the real keys and easings from a clip baked on every frame |
| `tools/rhythm.py`, `tools/fields.py` | A clip's beats, and where the hips, fists and feet are at each |
| `tools/score.py <file> [path]` | An effect as a score: every layer in time order with its real curves |
| `tools/fx.py`, `tools/fx_slash.py`, `tools/fx_impact.py`, `tools/fx_pillar.py` | Author an effect in the same terms. The last three are examples |
| `tools/timeline.py <file>` | The artists' own timeline: camera, colour, blur and when each effect fires |
| `tools/shots.py` | How a camera stands and moves against the body |
| `tools/layers.py <file> <path>` | One effect as a table of layers with drawing ids |
| `tools/scenes.py` | Build `Favourites.rbxl`: the owner's three favourites as whole performances, and my versions (`fx_ink.py`, `fx_prism.py`, `fx_cube.py`) |
| `tools/fx_bloom.py`, `tools/bloom_act.py`, `show/Flower.luau` | **Bloom**, an original skill: the effects and camera, the two bodies, and the flower |
| `tools/bloom_sound.py`, `tools/bloomfilm.sh` | Bloom's sound, and its film |
| `tools/cues.py <wav>` | How busy a soundtrack is, and whether its sounds can be told apart |
| `tools/act.py`, `tools/stage.py` | Every skill since Star Crusher: the two bodies, the camera with cuts, the sound mix, and reusing layers of a download |
| `tools/fx_cosmo.py`, `fx_cross`, `fx_thunder`, `fx_tidal`, `fx_inkrise`, `fx_dawn`, `fx_claw` | The seven skills built from the owner's downloads, one file each |
| `tools/sounds.py`, `tools/mixcheck.sh <skill> <seconds>` | Their sounds, and a check of how busy and loud each one is |
| `tools/sheet.sh <recording> <start> <frames> <columns>` | Stills of a recording at chosen frames of the scene |
| `tools/scenefilm.sh` | A film: real speed with sound, then slow |
| `tools/parts.py <file>` | What an effect file contains |
| `tools/pick.py "words"` | Which sound fits a moment: ranks the downloads' sounds, our takes and the library with the AI ear |
| `tools/heard.py <mix>` | What a finished soundtrack sounds like, event by event |
| `tools/sounds_in.py`, `cut_refs.py`, `cut_pse.py` | List the sounds inside the downloads; cut Studio recordings into files |
| `tools/crisp.py`, `crisprank.py`, `crispmix.py` | How crisp a sound is, how close it is to the owner's references, and the stereo mix |
| `tools/hear.py <wav>` | What a sound is made of: bands, notes, how soft it starts |
| `tools/rbx.py`, `tools/rbxw.py` | Read and write Studio files with every property kept |
| `tools/anims.py` then `tools/unbake_all.py` | Rebuild `out/clips.json` and `out/unbaked.json` after new downloads |
| `tools/make_show.py` | Build `Practice.rbxl`: originals beside practice pieces. Press 1 to 8 for the stations, 0 to walk, F for slow motion |
