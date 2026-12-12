# Trickster bombs: what the Studio visit starts from (the blast's drawings, the sound shortlist)

For `design/kits/plans_v2/trickster_bombs_plan_v1.md` section 4. Searched 2026-12-11 by eye on the VFX Studio catalogue
sheets (vault: `63 VFX Creation/VFX Studio Texture Catalogue - All 4805 Pictures.md`): all fifteen animated sheets
(numbers 1 to 1533) and the still sheet 40 (the "scorch" names). The sheets show ONE middle frame of each flipbook, so
every pick still has to be played whole in Studio before it is used. "Used" was checked by script: the asset id searched
in `src/` and `gold/` (VfxLibrary, the effect code, the pack recipes, the atlas). Nothing below is used by another piece
unless it says so.

The reference: Heroes Battlegrounds, Explosion Hero, `ZwobFglymJM` 18.80 to 20.40 s (agreed by the owner 2026-12-11).
Its anatomy, from the plan: a one-frame solid white-yellow ball; lumpy yellow and orange fire lobes with a white-hot
inside, mostly upward; black smoke that grows past the fire and outlasts it; dark-red brush arcs swirling round it;
embers thrown out; a faint floor ring; grey haze last.

## Per layer, best first

**Fire lobes (the key layer).**
- 1253 `82201938834946`, 4x4, "fire_push_out_explode": yellow-orange lumpy lobes pushing outward, the closest shape
  to the reference's peak. First choice.
- 983 `16924518099`, 2x2, "explosionfire": a realistic orange-yellow fire burst on black (LightEmission 1). Fewer
  frames; good as the white-hot inside under 1253.
- 872 `15194500627`, 8x8, "Explosion 3": a small realistic explosion with its own smoke. Could carry fire and smoke
  in one, but check that it is not too small and too photographic beside the game's look.
- 813 `14475651883` 2x2 "PhoenixFlipbook" and 616 `13470068974` 4x4 "Itachifiremove": orange fire bursts, spare.
- 470 `127250521820000` 4x4: orange fire lobes on black, cartoonier; spare.

**Black smoke that outgrows the fire.**
- 1144 `73401369007395`, 4x4: a dark realistic smoke cloud. First choice.
- 335 `11989899750`, 4x4, "realistic smoke that tears apart" (the plan's first candidate; unused).
- 1415 `92045720541673` 8x8 and 1309 `85451186075873` 8x8: smoke on black, softer; for the grey haze.
- Not: 412 (`124269383519639`, "explosion", already in VfxLibrary), 873 (in the atlas), any cartoon puff (the owner's
  "clouds realistic, not cartoon").

**Dark-red arcs swirling round it.**
- 3331 `15149886056`, still: a brush arc, black with white hairs (the vault's good finds); tinted dark red (120, 20, 15).
  First choice: it is a brush stroke like the reference's, not a slash.
- 269 `11669833150` 4x4: a dark orange-brown fire swirl; second.
- 747 `14028720860` and 766 `14083067299` (Hino slashes): read as slashes; only if the brush arc fails.

**Embers.**
- 992 `16924803990` 4x4 "fireexplosion" and 1244 `81341549421996` 4x4: scattered red-orange dots (check the whole
  flipbook: 992's name says it may be a whole explosion).
- 134 `10762641231` 8x8 "hitx": an orange spark burst on black; spare.

**The flash ball.** A soft white-yellow ball for one frame: the shared soft glow (`Flare134New`) is allowed (a soft glow
may be shared, a burst may not); 154 `108578337745422` (a solid white ball flipbook, unused) if a harder edge is wanted.

**The floor ring.** `VsRingShock`, white, as every shockwave in the game.

**The scorch.** Nothing found yet: the "scorch" stills (4128, 4129) are small star bursts, and 1106 (a crack) is
already used. Next to try: the scorch layer of the `flame_spell_os` original itself, with its drawing swapped for 348
(ink splat that grows and dries, in the vault's good finds) tinted near-black.

## Not checked

The other 30 still sheets, except sheet 40. Whether each flipbook reads well whole (Studio). Brightness on this game's
pale and dark floors (Studio, by eye).

## Sounds: the local search (no Studio), 2026-12-11

Ranked with the ear (`study/masterclass/tools/pick.py`, Blender's python) on the plan's words: "small bomb explosion",
"bomb explosion", "cartoon bomb explosion", "grenade explosion", "small explosion". The top of every list was the
Roblox "Fire Fury" family (FireHit, FireBurst2, Grenade_explode_4, Explosion, Explosion4, Burst): that is the Inferno's
`fire_blast` family, left out by the plan. The ElevenLabs takes (`b_fire*`, `b_thud*`) came next; that source has been
right 3 % of the time here, so they are last resorts. What is left for the owner's round, as recorded (no pitching):

- Sonniss (ESM): "EXPLDsgn Explosion Small Blast Enemy Death Crunchy Boom Cartoon Noisy Crash Impact Delay 03", 0 to
  1.03 s. Its name is the closest to the brief; it needs an upload once picked.
- Pro Sound Effects (Roblox's free library, no upload): `pse/boom_9120314645` and `pse/boom_9113220677`.
- Sonniss "DeepExplosion02" (2.86 s): probably too big and too long for 0.15 s spacing; kept as the heavy end.

Too few for a round: the local library holds 788 sounds and only these few are bombs, and no fuse sound at all. So the
Studio visit also searches Roblox's library (`AssetService:SearchAudio`, the vault's "Choosing Sounds With an AI Ear"
note) for "bomb explosion", "small explosion", "cartoon explosion", "grenade" and "fuse", records the results with
`video_capture`, and ranks them with the ear. The round then plays the best six or so to the owner as the game will:
three in a row 0.15 s apart, each cutting the last one's tail, sorted blind.
