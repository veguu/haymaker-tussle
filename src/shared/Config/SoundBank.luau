--!strict
-- SoundBank: every sound this game uses, by role.
--
-- Every id below is a free Roblox Creator Store asset used BY ID. Nothing was uploaded, so none of
-- this touches the audio upload quota. ProSoundEffects and APMOfficial are Roblox's licensed partner
-- catalogue; the others are community uploads picked by an earlier pass of the roblox-sfx skill.
--
-- A role has one or more TAKES, played round-robin (never the same take twice in a row). Per take:
-- `length` is Sound.TimeLength as measured in Studio. `start` skips silence before the sound, so its
-- hit lands on the frame: the ProSoundEffects punches open with about 0.22 s of nothing. `volume`
-- evens the takes out: every take of a role peaks at about the same loudness.
--
-- Measured 2026-11-09 in a Studio client (PlaybackLoudness sampled every frame at Volume 0.05):
-- onset, peak and where it fades out are in the move-2 and move-3 entries of HANDOFF.md. Edited by hand;
-- design/sfx.json only lists the original search queries.

export type Take = {
	id: number,
	length: number,
	start: number,
	volume: number,
}

-- A layer played with a role by Sfx.playLayered: another role and how to play it.
export type Layer = {
	role: string,
	options: { [string]: any }?,
	-- A BED instead of a one-shot (Sfx.bed): it fades in on the first play, is held this many seconds past
	-- every later one, then fades out. One rumble under a whole combo instead of a thump per hit.
	bed: number?,
	-- Seconds after the main sound that this layer starts (the references' low end lands 30-100 ms after the
	-- crack; vault: Anime Impact Sound Anatomy).
	delay: number?,
}

export type Entry = {
	takes: { Take },
	looped: boolean,
	name: string,
	creator: string,
	-- How this role always plays (Sfx.Options: pitch, eq, ...), under whatever the caller passes.
	play: { [string]: any }?,
	-- Other roles played with it by Sfx.playLayered, so one pick can be a whole layered sound.
	layers: { Layer }?,
}

local SoundBank: { [string]: Entry } = {
	-- Body bumps. Very quiet (peak 6 against a punch's 668): only a soft touch.
	["bump"] = {
		takes = { { id = 9119323910, length = 0.708, start = 0, volume = 0.4 } },
		looped = false,
		name = "Soccer Ball Kicks On Surfaces 4 (SFX)",
		creator = "ProSoundEffects",
	},
	["ground_break"] = {
		takes = { { id = 115163143171771, length = 1.122, start = 0.06, volume = 0.8 } },
		looped = false,
		name = "Ground Rocks Impact Small Slam",
		creator = "GleonoffG",
	},
	-- THE FROST KIT (2026-11-15). Ice breaking: a block of ice dropped on concrete, two takes. Used for
	-- the Glacier coming up, a freeze, and ice shattering (FxController sets the pitch for each).
	-- NOT YET MEASURED: `start` and `volume` are first guesses, not sampled like the rest of this file.
	["ice_shatter"] = {
		takes = {
			{ id = 9114855870, length = 2.1, start = 0, volume = 1.2 },
			{ id = 9114856215, length = 2.0, start = 0, volume = 1.2 },
		},
		looped = false,
		name = "Ice Block Drop To Concrete Shatter (SFX)",
		creator = "ProSoundEffects",
	},
	-- A thin, fast swish: the Frostbite's dash, over the ordinary gust.
	["ice_whoosh"] = {
		takes = {
			{ id = 9126283592, length = 0.7, start = 0, volume = 1.4 },
			{ id = 9126283272, length = 0.6, start = 0, volume = 1.4 },
		},
		looped = false,
		name = "Wood Swish Ruler Whoosh Fast Movement In Air (SFX)",
		creator = "ProSoundEffects",
	},
	-- The dash: a sharp, hissing gust of air. Each file swells from 0.1 s to its peak at about 0.45 s
	-- and is gone by 0.9 s, so it starts 0.3 s in, already more than half way up: a sharp start that
	-- peaks about 0.13 s after the press.
	["dash"] = {
		takes = {
			{ id = 9114157694, length = 2.29, start = 0.3, volume = 2.3 },
			{ id = 9114157695, length = 2.29, start = 0.3, volume = 2.3 },
			{ id = 9114157793, length = 2.25, start = 0.3, volume = 2.5 },
		},
		looped = false,
		name = "Doppler Whooshes Crackly Airy Bursts (SFX)",
		creator = "ProSoundEffects",
	},
	-- A dash being charged: the same gusts as `dash` from their quiet start, played slow (FxController
	-- sets the speed, rising with the charge), so it is a swell of air that builds for about a second.
	["dash_charge"] = {
		takes = {
			{ id = 9114157694, length = 2.29, start = 0.05, volume = 1.6 },
			{ id = 9114157695, length = 2.29, start = 0.05, volume = 1.6 },
		},
		looped = false,
		name = "Doppler Whooshes Crackly Airy Bursts (SFX)",
		creator = "ProSoundEffects",
	},
	-- The weight of a punch being thrown. 2026-12-07: the owner's pick heard blind beside the old sound and two
	-- other heavy swings (sort-swing_pick-4, "best"; the old ProSoundEffects whipping-thud whoosh "terrible"). Its
	-- peak lands 0.09 s after the press, as the punch goes active, so start = 0. Its level relative to its peak is
	-- 2.8 dB under the old take's, so `volume` is 0.88 x 1.38; not yet heard in a play test.
	["swing_heavy"] = {
		takes = { { id = 82131389361395, length = 1.96, start = 0, volume = 1.2 } },
		looped = false,
		name = "heavy woosh",
		creator = "Holtels",
	},
	-- The old dash whoosh, now a soft air tail under `dash`.
	["propel"] = {
		takes = { { id = 120777847710409, length = 0.866, start = 0.05, volume = 0.8 } },
		looped = false,
		name = "momentum dash whoosh",
		creator = "Drexiit",
	},
	["launch"] = {
		takes = { { id = 80454497832356, length = 1.522, start = 0.05, volume = 0.6 } },
		looped = false,
		name = "Whoosh_8",
		creator = "NexusN51",
	},
	-- The crack of a punch landing: the transient, on top of `punch_hit`.
	["punch_crack"] = {
		takes = {
			{ id = 9117972033, length = 1.57, start = 0.209, volume = 2.0 },
			{ id = 9117971755, length = 1.62, start = 0.211, volume = 2.56 },
			{ id = 9117972070, length = 1.78, start = 0.212, volume = 2.68 },
			{ id = 9117971499, length = 1.77, start = 0.225, volume = 3.77 },
		},
		looped = false,
		name = "Punch Some Crack And Thud (SFX)",
		creator = "ProSoundEffects",
	},
	-- The body of a punch landing.
	["punch_hit"] = {
		takes = { { id = 82235785832022, length = 1.0, start = 0, volume = 0.7 } },
		looped = false,
		name = "Heavy_punch_impact_#3-1770242809040",
		creator = "MegaBloxxy",
	},
	-- OUR OWN M1 SOUNDS (kits-7a, 2026-11-17): built from royalty-free Sonniss GDC 2026 recordings and picked by
	-- the user ("the first combo is good"). Each take is ONE complete file, its transient at sample 0 (so
	-- start = 0): a weapon swing-to-thud on a recorded body punch, dry (no gore). How each was built:
	-- sfx-lab/final/PICKS.md and sfx-lab/build_round6.sh. Uploaded to the game's group.
	["m1_hit"] = {
		takes = {
			{ id = 130927601371508, length = 0.45, start = 0, volume = 1 },
			{ id = 87488745275206, length = 0.45, start = 0, volume = 1 },
			{ id = 132785756805885, length = 0.45, start = 0, volume = 1 },
		},
		looped = false,
		name = "HT M1 Hit 1-3",
		creator = "Haymaker Tussle (Sonniss GDC 2026 sources)",
	},
	-- The launching hit (hit 4 of a string, and kit hits that launch; FxController adds the launch whoosh).
	-- 2026-12-07: the owner's pick heard blind beside the old finisher and four other heavy hits (sort-hit1_pick-1,
	-- "best"; the old HT M1 Finish, id 72542289493940, "dont like this sound ngl"). Its level relative to its peak
	-- is 6.2 dB above the old finisher's, so `volume` starts at 0.5; not yet heard in a play test.
	["m1_finish"] = {
		takes = { { id = 96359585058783, length = 1.27, start = 0, volume = 0.5 } },
		looped = false,
		name = "victim impact punch hit sfx attack",
		creator = "Roblox audio library",
	},
	-- The Bruiser's uppercut landing: ONE sound in place of m1_finish + launch (design/kits/
	-- bruiser_uppercut_fx_plan_v1.md, "Sound"). The owner's pick, round brzup1 (2026-12-11, on headphones): "best"
	-- of 12. Its audible part is about 0.66 s. `volume` starts at m1_finish's 0.5; not yet heard in a play test.
	["bruiser_up_hit"] = {
		takes = { { id = 100623874053653, length = 1.62, start = 0, volume = 0.5 } },
		looped = false,
		name = "uppercut_hit",
		creator = "Thunderclad In (Roblox audio library)",
	},
	-- The ultimate meter filling (Ui/UltimateNotice plays it up to 2.6 s, nothing under it): a big beefy impact
	-- with a glowing tonal tail. Its hit is 0.07 s in.
	["ult_ready"] = {
		takes = { { id = 9116385056, length = 1.83, start = 0.07, volume = 1.1 } },
		looped = false,
		name = "Magic Burst 3 (SFX)",
		creator = "ProSoundEffects",
	},
	-- HAYMAKER RUSH, the user's picks (2026-11-16, kits-6d, from the sound picker). One complete sound per
	-- event (the user: never a punch stacked from layers). Community uploads of anime audio, chosen because they
	-- match the user's references: they could be taken down.
	-- The haymaker = OUR heavy hit (kits-7a, 2026-11-17, the user's pick "K1" over two others): built on the
	-- measured anime big-hit anatomy from Sonniss GDC 2026 recordings: dry snap + thud, a real explosion as the
	-- wide roar (top swept 9 kHz -> 700 Hz), a mono trailer-boom sub held ~1 s, a sinking bass downer, ice debris.
	-- Transient at sample 0. Replaces "Star Platinum Punch 1" (a community upload). sfx-lab/build_round7.sh.
	["ult_haymaker"] = {
		takes = { { id = 120198385193140, length = 2.6, start = 0, volume = 1.4 } },
		looped = false,
		name = "HT Heavy Hit",
		creator = "Haymaker Tussle (Sonniss GDC 2026 sources)",
	},
	-- The rumble under the scene (swells in at the charge, builds in the wind-up, cut in the silence).
	["ult_bed"] = {
		takes = { { id = 9112795571, length = 76.77, start = 20, volume = 1 } },
		looped = false,
		name = "Hollow Rumble 2 (SFX), deep steady drone",
		creator = "ProSoundEffects",
	},
	-- The light swing: punches 1 to 3 of the string and the air punch (one swing per swing; `swing_heavy` is the
	-- other). The owner's pick 2026-12-11 from two blind rounds in a four-punch string at the game's pace, then a
	-- pitch round: "best" at pitch 1 (was "Punch Swing Special" 132239386768492, marked bad blind).
	["punch_swing"] = {
		takes = { { id = 71073404989645, length = 0.5, start = 0, volume = 0.5 } },
		looped = false,
		name = "Whoosh_low2",
		creator = "GleonoffG",
	},
	-- Weight under heavy hits and the dash's push-off: short, deep, fast attack.
	["boom_low"] = {
		takes = { { id = 1837830213, length = 3.29, start = 0.01, volume = 0.67 } },
		looped = false,
		name = "BOOM-Deep Boom 06",
		creator = "APMOfficial",
	},
	-- The ground slam's weight: instant, with a long rumble.
	["boom_mid"] = {
		takes = { { id = 1837830667, length = 3.14, start = 0.045, volume = 0.8 } },
		looped = false,
		name = "BOOM-Mid Boom 07",
		creator = "APMOfficial",
	},
	-- THE EIGHT SOUNDS OF TOUCHING THE INTERFACE ARE THE "PUNCHY" SET SINCE 2026-11-18 (the owner: "louder and less
	-- soft ... really feel like you're interacting", heard on the mockup page first): ui_press, ui_hover, ui_open,
	-- ui_close, ui_page, ui_equip, ui_buy, ui_deny. Each is a noise click, a low body and its notes
	-- (make_ui_sounds.py, PUNCHY). `volume` is their mockup peak x 2.2, NOT the soft set's x 4.3: at x 4.3 a
	-- press (1.03) would be as loud as a punch landing. A press is now about 3.5 times its old level. The SOFT ids they replaced, to go back: ui_press
	-- 97006914075932 (0.09 s, 0.15), ui_open 140346518500681 (0.37, 0.28), ui_close 140631035788633 (0.14, 0.17),
	-- ui_page 91442953128650 (0.11, 0.25), ui_equip 94748514757177 (0.32, 0.25), ui_buy 86516525084890 (0.33, 0.2),
	-- ui_deny 92136914494187 (0.21, 0.25), ui_hover 119602077656645 (0.1, 0.1).
	-- THE FIGHT-POSTER UI'S SOFT SOUNDS (ui-8b, 2026-11-17): the mockup's own `sfx()` recipes rendered by
	-- design/ui/make_ui_sounds.py and uploaded to the game's group. Played flat (2D) by client Ui/UiSound. Every
	-- file peaks at -6 dBFS; `volume` follows the mockup's own peak (x 4.3), so the last_* are about 3 x the
	-- others, as there. `length` is the file's; each starts at sample 0.
	-- pop: pointer down on any button
	["ui_press"] = {
		takes = { { id = 91500867807243, length = 0.1, start = 0, volume = 0.53 } },
		looped = false,
		name = "HT ui_press",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- whoosh: the window opens
	["ui_open"] = {
		takes = { { id = 73226715728690, length = 0.32, start = 0, volume = 0.54 } },
		looped = false,
		name = "HT ui_open",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- the window closes
	["ui_close"] = {
		takes = { { id = 112607708993860, length = 0.17, start = 0, volume = 0.42 } },
		looped = false,
		name = "HT ui_close",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- snap: page change, tile pick
	["ui_page"] = {
		takes = { { id = 118179764499470, length = 0.1, start = 0, volume = 0.41 } },
		looped = false,
		name = "HT ui_page",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- a class equipped
	["ui_equip"] = {
		takes = { { id = 102801942993328, length = 0.33, start = 0, volume = 0.53 } },
		looped = false,
		name = "HT ui_equip",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- coin: a class bought
	["ui_buy"] = {
		takes = { { id = 94696095664151, length = 0.38, start = 0, volume = 0.53 } },
		looped = false,
		name = "HT ui_buy",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- nope: Q or R refused
	["ui_deny"] = {
		takes = { { id = 101128195701132, length = 0.23, start = 0, volume = 0.37 } },
		looped = false,
		name = "HT ui_deny",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- Q or R off cooldown
	["skill_ready"] = {
		takes = { { id = 103068845287243, length = 0.33, start = 0, volume = 0.22 } },
		looped = false,
		name = "HT skill_ready",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- ko: the KO hit, for everyone, on a hit the server predicts will carry a fighter off (Net KoHit, Core/KoPredict,
	-- RingOutSoundController, flat; the owner chose "Predict at the hit" 2026-12-11).
	-- The owner's pick, 2026-12-11, round ringout3 (design/sound_ringout_plan.md): "crit_hit" marked good,
	-- after asking for "a SHINE sound with impact, like super smash". Its louder twin "critical-hit-sounds-
	-- effect-Loud" (135698842254153) was also good but "good for a gun game, not sounds for a battle".
	["ring_out"] = {
		takes = { { id = 109324530741350, length = 0.93, start = 0, volume = 0.5 } },
		looped = false,
		name = "crit_hit",
		creator = "f0Iys",
	},
	-- the last-players popup, 5
	["last_5"] = {
		takes = { { id = 139031912478680, length = 0.55, start = 0, volume = 0.68 } },
		looped = false,
		name = "HT last_5",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- the last-players popup, 4
	["last_4"] = {
		takes = { { id = 134917813764725, length = 0.55, start = 0, volume = 0.68 } },
		looped = false,
		name = "HT last_4",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- the last-players popup, 3
	["last_3"] = {
		takes = { { id = 124007641238329, length = 0.55, start = 0, volume = 0.73 } },
		looped = false,
		name = "HT last_3",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- the last-players popup, FINAL TWO
	["last_2"] = {
		takes = { { id = 101304163027883, length = 0.82, start = 0, volume = 0.69 } },
		looped = false,
		name = "HT last_2",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- THE ROUND-START COUNTDOWN (ui-16a): the mockup's 'cd' and 'go' through the punchy master
	-- (make_ui_sounds.py, COUNTDOWN). A click and a low thump under one note, a step higher each beat (392, 440,
	-- 523 Hz); then a rising rush, a bigger thump and a three-note chord. `volume` is the mockup peak x 2.2.
	["cd_3"] = {
		takes = { { id = 94564587273247, length = 0.33, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT cd_3",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	["cd_2"] = {
		takes = { { id = 75392261806381, length = 0.33, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT cd_2",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	["cd_1"] = {
		takes = { { id = 124811278249045, length = 0.33, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT cd_1",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- TUSSLE!
	["round_go"] = {
		takes = { { id = 130821106950645, length = 0.68, start = 0, volume = 0.8 } },
		looped = false,
		name = "HT round_go",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- FOOTSTEPS BY SURFACE (2026-12-01, design/footsteps/PLAN.md), played by FootstepController. Free Creator Store
	-- takes, no game rips. `volume` evens each take to a peak PlaybackLoudness of about 30 (measured in a play
	-- client at Volume 0.5; a punch peaks ~700, a bump ~6). `length` is generous: it only times the clean-up.
	["step_grass"] = {
		takes = {
			{ id = 129956418693357, length = 0.36, start = 0, volume = 0.29 },
			{ id = 78534941650081, length = 0.43, start = 0, volume = 0.68 },
			{ id = 110522236020035, length = 0.4, start = 0, volume = 0.63 },
			{ id = 135037154891351, length = 0.38, start = 0, volume = 0.52 },
		},
		looped = false,
		name = "footstep grass 1-4",
		creator = "Robloxmastermanyay",
	},
	["step_snow"] = {
		takes = {
			{ id = 96692894596329, length = 0.48, start = 0, volume = 0.23 },
			{ id = 128551000876862, length = 0.51, start = 0, volume = 0.17 },
			{ id = 104023118530628, length = 0.57, start = 0, volume = 0.26 },
			{ id = 75297687214064, length = 0.63, start = 0, volume = 0.26 },
			{ id = 123155171379155, length = 0.59, start = 0, volume = 0.33 },
		},
		looped = false,
		name = "Snow Footstep 1-5 (foley made with clothes)",
		creator = "prodaikawa",
	},
	["step_stone"] = {
		takes = {
			{ id = 98375658066754, length = 0.48, start = 0, volume = 0.1 },
			{ id = 76283126098927, length = 0.53, start = 0, volume = 0.28 },
			{ id = 82357128779870, length = 0.62, start = 0, volume = 0.066 },
			{ id = 85098154840446, length = 0.6, start = 0.04, volume = 0.19 },
		},
		looped = false,
		name = "Dirt_step_03 / Dirt_step_08 / Dirt_step_run_06 / debris_step_08",
		creator = "Dima63945, ra1nsl1_4, StarWithABlox",
	},
	["step_sand"] = {
		takes = {
			{ id = 98912102275037, length = 0.7, start = 0.07, volume = 0.79 },
			{ id = 98375658066754, length = 0.48, start = 0, volume = 0.07 },
			{ id = 76283126098927, length = 0.53, start = 0, volume = 0.2 },
		},
		looped = false,
		name = "Sand Footstep + soft dirt steps",
		creator = "Alexander366352wewq, Dima63945",
		play = { pitch = 1.12, eq = { low = -2, mid = 0, high = 2 } },
	},
	["step_wood"] = {
		takes = {
			{ id = 116028889166618, length = 0.4, start = 0, volume = 0.2 },
			{ id = 92705710431057, length = 0.4, start = 0, volume = 0.16 },
			{ id = 76286399907074, length = 0.4, start = 0, volume = 0.18 },
		},
		looped = false,
		name = "footstep wood 1, 3, 4",
		creator = "Robloxmastermanyay",
	},
	["step_plain"] = {
		takes = { { id = 128143538980943, length = 0.45, start = 0.04, volume = 0.085 } },
		looped = false,
		name = "FootstepConcrete",
		creator = "Shakencarrot510",
	},
	-- The pointer comes onto a button. NOT in the mockup (the owner asked for it, 2026-11-17): a soft sine that
	-- lifts a little where the press falls, at about half the press's level.
	["ui_hover"] = {
		takes = { { id = 97267587317411, length = 0.07, start = 0, volume = 0.12 } },
		looped = false,
		name = "HT ui_hover",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
	},
	-- THE REMADE ELEMENTAL KITS' SOUNDS (2026-12-02): generated in Adobe Firefly by the owner's rule, picked by
	-- measurement (sfx-lab/firefly/PICKS.md), trimmed to start within 45 ms of the hit and evened to -14 LUFS, then
	-- uploaded to the game's group. One complete sound per event, played by client Fx/Kits/KitFx. `volume` is lower on
	-- the steady loud ones (howl, roar) and higher on the quiet, thin ones (ice, shimmer), by their measured RMS.
	-- 2026-12-06: the Firefly burst (marked "ok (a little low)") swapped for Fire Fury's FireHit, marked "good" when
	-- heard blind FOR this role (design/sound_verdicts.json sort-game_kits-4). Its recording is as loud as the old one.
	-- 2026-12-06, later: the owner's pick between the three marked good, heard blind side by side (sort-fire_pick-3):
	-- Fire Fury Explosion3, "probably the best" (FireHit good, FireBurst2 "more like a throw than a hit", the old Firefly
	-- burst bad). Recorded at the same Sound volume as FireHit and 1.4 dB quieter, so `volume` is 0.8 x 1.17.
	["fire_blast"] = {
		takes = { { id = 262562442, length = 2.28, start = 0, volume = 0.94 } },
		looped = false,
		name = "Fire Fury Explosion3 (Inferno fireball burst)",
		creator = "Roblox Fire Fury kit",
	},
	["fire_launch"] = {
		takes = { { id = 123086694309096, length = 1.6, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT fire_launch (Inferno Blastoff)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["ice_wall"] = {
		takes = { { id = 127191550772731, length = 1.45, start = 0, volume = 1 } },
		looped = false,
		name = "HT ice_wall (Frost Glacier spikes)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	-- The Frostbite's dash: one soft swoosh, 93% of it under 2 kHz. (The Firefly ice crackle it had, 80% of it over
	-- 2 kHz, "sounds like nails scratching chalkboard": the owner, 2026-12-02.)
	["ice_freeze"] = {
		takes = { { id = 9113069900, length = 2.43, start = 0.92, volume = 1.1 } },
		looped = false,
		name = "Air Fingers Short Swooshing Bursts Sucking 2 (SFX)",
		creator = "ProSoundEffects",
	},
	["wind_twister"] = {
		takes = { { id = 106574388024345, length = 1.6, start = 0, volume = 0.6 } },
		looped = false,
		name = "HT wind_twister (Tempest cyclone howl)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	-- Tempest's Gale Step. 2026-12-07: the owner's pick heard blind beside the old sound and three leaps
	-- (sort-gale_pick-3, "best one, not perfect but has more impact/oomf than the other ones which all feel plain";
	-- the old Firefly wind_pop, id 129968853746317, "weird sound"). Level matched to the old sound by its loudness
	-- relative to its peak (0.6 dB louder, so 0.75 x 0.93); not yet heard in a play test.
	["wind_pop"] = {
		takes = { { id = 79833203443837, length = 1.25, start = 0, volume = 0.7 } },
		looped = false,
		name = "speed woosh compressed cloth sfx dash",
		creator = "Axellatic",
	},
	-- The Trickster's Roll bombs going off: ONE sound for all three, started by the first bomb, in 3D (the owner: never
	-- match a sound to the combat timings), and ONE recording that itself holds the run of blasts (the owner: "a multi
	-- explosion sound so its not layed"), in the exaggerated anime style ("like jojo killer queen or like mha bakugo").
	-- "killer queen explosion" (DreamHac), the only yes of three blind rounds (trick_bomb_multi3 E, 2026-12-11,
	-- headphones): four blasts at about 0.06, 0.45, 1.04 and 1.79 s. A community upload of an anime sound, so it can be
	-- taken down. Not fire_blast or its family (the Inferno's). The volume is a starting value, not heard in play.
	["trick_bomb"] = {
		takes = { { id = 2686077452, length = 2.79, start = 0, volume = 0.7 } },
		looped = false,
		name = "killer queen explosion (Trickster Roll bombs, one run for all three)",
		creator = "DreamHac",
	},
	-- 2026-12-06: the Firefly whoosh (marked "bad") swapped for combat_weapon_whoosh4, marked "good" when heard blind FOR
	-- this role (sort-game_kits-22). Its recording is about 8 dB louder than the old one, hence the lower volume.
	["trick_whoosh"] = {
		takes = { { id = 132679887057202, length = 0.46, start = 0, volume = 0.45 } },
		looped = false,
		name = "combat_weapon_whoosh4 (Trickster Feint evade)",
		creator = "BWMixezz",
	},
	-- Beast's Maul: four claw rakes 0.13 s apart. 2026-12-07: the owner's one good from a blind barrage round
	-- (sort-claw2-2), after every single-strike claw sound was marked bad for it ("all are single strikes? no
	-- barrages"; the old Firefly sound, id 77158742323702, bad). A dense flurry, loud for 0.8 s; KitFx plays it ONCE
	-- at the first rake. Its level relative to its peak is 3.1 dB above the old sound's, so `volume` is 0.75 x 0.70;
	-- not yet heard in a play test.
	-- Boxer's Barrage: ONE recording of a run of punches, played once at the barrage's first hit and left to ring
	-- (the owner, 2026-12-11: "dont combine sfx but get a audio that just has a sequence of hits"). Picked blind as
	-- the best of nine (boxer_barrage C, "yes(best)", headphones). Loud from its first moment; about 1.6 s. The
	-- volume is a starting value, not yet heard in a play test.
	["boxer_barrage"] = {
		takes = { { id = 108575892208319, length = 1.70, start = 0, volume = 0.7 } },
		looped = false,
		name = "punch barrage sfx",
		creator = "Axellatic",
	},
	["beast_rake"] = {
		takes = { { id = 116815008338657, length = 2.03, start = 0, volume = 0.53 } },
		looped = false,
		name = "Jedah - Flurry SFX",
		creator = "Roblox audio library",
	},
	["dragon_roar"] = {
		takes = { { id = 135089079835301, length = 1.6, start = 0, volume = 0.6 } },
		looped = false,
		name = "HT dragon_roar (Dragon Breath)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["dragon_wing"] = {
		takes = { { id = 92782163511878, length = 1.05, start = 0, volume = 0.8 } },
		looped = false,
		name = "HT dragon_wing (Dragon Wingbeat)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["bruiser_quake"] = {
		takes = { { id = 122658126672698, length = 1.4, start = 0, volume = 0.85 } },
		looped = false,
		name = "HT bruiser_quake (Bruiser Quake)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["bruiser_tackle"] = {
		takes = { { id = 133068136364809, length = 1.2, start = 0, volume = 0.8 } },
		looped = false,
		name = "HT bruiser_tackle (Bruiser charge)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
}

-- The roles still being chosen (Config/SoundCandidates, the ultimates' sounds): option A of each until the
-- user picks with the Studio sound picker.
local SoundCandidates = require(script.Parent.SoundCandidates)
for role, options in SoundCandidates.OPTIONS do
	if not SoundBank[role] and options[1] then
		local first = options[1]
		SoundBank[role] = {
			takes = first.takes,
			looped = false,
			name = first.name,
			creator = first.creator,
			play = first.play,
			layers = first.layers,
		}
	end
end

return SoundBank
