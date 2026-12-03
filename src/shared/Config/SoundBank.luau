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

-- The sub thump's takes (ProSoundEffects "Boom Impact, Deep Distant Thumping Hit"), shared by punch_thump, m1_hit and
-- m1_finish: see punch_thump below.
local THUMP_TAKES: { Take } = {
	{ id = 9125402735, length = 2.9, start = 0.01, volume = 0.9 },
	{ id = 9125401226, length = 2.9, start = 0.01, volume = 1.12 },
	{ id = 9125401225, length = 2.9, start = 0.01, volume = 1.0 },
	{ id = 9125402967, length = 2.9, start = 0.06, volume = 1.0 },
	{ id = 9125401391, length = 2.9, start = 0.01, volume = 1.08 },
	{ id = 9125401393, length = 2.9, start = 0.01, volume = 0.97 },
	{ id = 9125403415, length = 2.9, start = 0.04, volume = 1.0 },
	{ id = 9125403433, length = 3.0, start = 0.06, volume = 1.0 },
	{ id = 9125401975, length = 2.9, start = 0.01, volume = 1.04 },
	{ id = 9125402512, length = 3.0, start = 0.02, volume = 0.82 },
	{ id = 9125404320, length = 3.0, start = 0.05, volume = 1.0 },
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
	-- The weight of a punch being thrown: a whoosh with a whipping thud in it (it was the dash in
	-- move-2). Each take starts so its peak lands about 0.08 s after the press, as the punch goes active.
	["swing_heavy"] = {
		takes = {
			{ id = 9126229267, length = 0.6, start = 0.1, volume = 0.88 },
			{ id = 9126229715, length = 0.91, start = 0.07, volume = 0.81 },
			{ id = 9126229710, length = 0.86, start = 0.12, volume = 0.87 },
		},
		looped = false,
		name = "Whoosh By Fast Airy Swooshing Whipping Thuds (SFX)",
		creator = "ProSoundEffects",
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
	-- A punch's WEIGHT (the user, 2026-11-16: "the punches are weak sounding and feel likes taps ... dont make
	-- the punches sound like high pitched smacks either, i want them to sound like actual heavy blows", with
	-- JoJo's "MUDA" rush as the reference, whose punches are nearly all under ~350 Hz). Gloves hitting a heavy
	-- bag hard: whump and thud. Onsets and peaks measured in a play test 2026-11-16; volumes even out the peaks
	-- (200, 75, 96, 177, 114). A fifth take (9113576289) was near silent and left out.
	["punch_body"] = {
		takes = {
			{ id = 9113570289, length = 0.48, start = 0.02, volume = 0.75 },
			{ id = 9113565281, length = 0.67, start = 0.07, volume = 2.0 },
			{ id = 9113565276, length = 0.5, start = 0.07, volume = 1.55 },
			{ id = 9113570179, length = 0.71, start = 0, volume = 0.85 },
			{ id = 9113569029, length = 0.58, start = 0.02, volume = 1.3 },
		},
		looped = false,
		name = "Boxing Hits, With Gloves, Hit Punching Bag Hard (SFX)",
		creator = "ProSoundEffects",
	},
	-- THE PUNCH'S LAYERS, round 3 (kits-5e, 2026-11-16). The user's references (JJS hit sounds the closest; also
	-- OPM, JoJo, Gojo): "every hit is mostly a huge, deep sub-bass thump (the loudest part), with a sharp crack on
	-- top that reaches the very highest frequencies, and a crunchy meaty layer in the middle". Measured in the
	-- JJS hits: all bands jump together on the hit, the sub becomes the loudest (~6 dB over the mids) from ~40 ms
	-- and decays by ~0.35 s, its pitch sweeping DOWN; mids and highs are gone after ~0.12 s.
	--
	-- The sub: ProSoundEffects "Boom Impact, Deep Distant Thumping Hit" (Stings), 11 takes. Measured in Studio:
	-- instant attack with its own mid transient (50 ms), the loudest low frequency falling from ~300 to ~70 Hz in
	-- 0.1-0.15 s (the reference's sub drop), and a long low tail (cut short for an M1, left for a finisher).
	-- `start` is each onset less 0.01 s; volumes even out RMS peaks (0.25-0.34).
	["punch_thump"] = {
		takes = THUMP_TAKES,
		looped = false,
		name = "Boom Impact Deep Distant Thumping Hits (SFX)",
		creator = "ProSoundEffects",
	},
	-- The meaty middle: ProSoundEffects "Punch Kit, Whappy Chin Sock, Beefy Hit" 1-8 (Fight - Hits). Most of its
	-- energy is 1.2-4.7 kHz, gone in 0.2-0.3 s (measured 2026-11-16).
	["punch_smack"] = {
		takes = {
			{ id = 9117969584, length = 0.49, start = 0.015, volume = 0.62 },
			{ id = 9117969687, length = 0.62, start = 0.01, volume = 0.63 },
			{ id = 9117969717, length = 0.9, start = 0.02, volume = 0.5 },
			{ id = 9117969878, length = 0.58, start = 0.005, volume = 0.57 },
			{ id = 9117969892, length = 0.66, start = 0.02, volume = 0.51 },
			{ id = 9117969990, length = 0.57, start = 0.005, volume = 0.46 },
			{ id = 9117970193, length = 0.92, start = 0.005, volume = 0.44 },
			{ id = 9117970227, length = 0.49, start = 0.01, volume = 0.52 },
		},
		looped = false,
		name = "Punch Kit Beefy Hit (SFX)",
		creator = "ProSoundEffects",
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
	-- The launching hit (hit 4 of a string, and kit hits that launch; FxController adds the launch whoosh): one
	-- heavy swing-thud recording pitched down 8 % (the user: "could be a 4th m1 with knockback").
	["m1_finish"] = {
		takes = { { id = 72542289493940, length = 0.45, start = 0, volume = 1 } },
		looped = false,
		name = "HT M1 Finish",
		creator = "Haymaker Tussle (Sonniss GDC 2026 sources)",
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
	-- Every blow of the ultimate (Fx/UltimateFx; each cuts off the last). Peak measured 0.13 s in.
	["ult_rush"] = {
		takes = { { id = 78880770029647, length = 0.97, start = 0.05, volume = 2 } },
		looped = false,
		name = "Itadori's punch JJK",
		creator = "Terrelluniverse2005 (community)",
	},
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
	-- The light air of a swing, under `swing_heavy`.
	["punch_swing"] = {
		takes = { { id = 132239386768492, length = 0.416, start = 0.05, volume = 0.5 } },
		looped = false,
		name = "Punch Swing Special",
		creator = "FooledPulse",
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
	-- ko: the standing count falls
	["ring_out"] = {
		takes = { { id = 117168801692223, length = 0.18, start = 0, volume = 0.22 } },
		looped = false,
		name = "HT ring_out",
		creator = "Haymaker Tussle (synthesised, make_ui_sounds.py)",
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
	["fire_blast"] = {
		takes = { { id = 119526604373648, length = 1.4, start = 0, volume = 0.8 } },
		looped = false,
		name = "HT fire_blast (Inferno fireball burst)",
		creator = "Haymaker Tussle (Adobe Firefly)",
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
	["wind_pop"] = {
		takes = { { id = 129968853746317, length = 1.1, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT wind_pop (Tempest Gale Step arrival)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["trick_pops"] = {
		takes = { { id = 114395402804492, length = 1.8, start = 0, volume = 0.85 } },
		looped = false,
		name = "HT trick_pops (Trickster Flip firecrackers)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["trick_whoosh"] = {
		takes = { { id = 113757506202963, length = 0.7, start = 0, volume = 1 } },
		looped = false,
		name = "HT trick_whoosh (Trickster Feint evade)",
		creator = "Haymaker Tussle (Adobe Firefly)",
	},
	["beast_rake"] = {
		takes = { { id = 77158742323702, length = 1.1, start = 0, volume = 0.75 } },
		looped = false,
		name = "HT beast_rake (Beast Frenzy claw)",
		creator = "Haymaker Tussle (Adobe Firefly)",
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
