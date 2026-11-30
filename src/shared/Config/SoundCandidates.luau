--!strict
-- SoundCandidates - sounds to choose between, by role, until the user picks (2026-11-15). The Studio sound
-- picker (Ui/SoundPicker, the admin panel's Sound picker button in a Studio play test) plays each and swaps it in live;
-- SoundBank starts with option A of every role here. Once the user picks, the chosen take moves into SoundBank
-- and the role leaves this file.
--
-- ONE COMPLETE SOUND PER EVENT (kits-6c, the user: "you shouldnt combine a bunch of different sounds to mimick
-- a punch sound but instead just have an audio that matches what we actually want ... layer sounds but they
-- should all be distinct ... find the complex sound so it actually sounds like a punch and not like a musical
-- instrumental"). So no option here is built from layers: each is one already-designed file. Distinct events
-- may still overlap (the rumble under the scene, then the hit).
--
-- The punch and haymaker options are the closest the Creator Store has to the user's own references (Itadori,
-- Garou, the JJS punch ids they sent, Saitama's Serious Punch). They are COMMUNITY uploads, several of anime or
-- game audio: the user asked for sounds like those references, so they lead here (the old "licensed first"
-- rule gives way to it), but each could be taken down. Loaded in Studio 2026-11-16; `start` puts each file's
-- measured peak (PlaybackLoudness, sampled every frame) on the moment it plays; `volume` evens the peaks out.

local SoundCandidates = {}

export type Option = {
	label: string,
	name: string,
	creator: string,
	takes: { { id: number, length: number, start: number, volume: number } },
	-- how the role always plays with this pick (Sfx.Options), and other roles layered with it
	play: { [string]: any }?,
	layers: { { role: string, options: { [string]: any }?, bed: number?, delay: number? } }?,
}

-- EMPTY NOW (2026-11-16, kits-6f): the user picked ult_rush A, ult_bed B and, last, ult_haymaker B (Star Platinum
-- Punch 1), all SoundBank entries. The picker hides itself while there is nothing to choose. Add a role here
-- (ORDER, ABOUT, OPTIONS, and AUDITION if it plays as a rhythm) to offer choices again.

-- What each role is for, in the order the picker shows them.
SoundCandidates.ORDER = { "ult_barrage", "ult_release" } :: { string }

SoundCandidates.ABOUT = {
	ult_barrage = "Haymaker Rush's flurry: ONE rapid-punches sound over the whole 1.9 s barrage (kits-7d)",
	ult_release = "Haymaker Rush's release: a bass swelling through the slow sink, booming as the target is thrown (kits-8t)",
} :: { [string]: string }

-- How the picker plays each role, so it sounds the way the game plays it: `options` as Sfx.play takes them,
-- `beats` (seconds) to play it as a rhythm, and `with` another role layered under it the way the game does.
-- Roles not listed play 2.5 s of the file as it is.
SoundCandidates.AUDITION = {} :: {
	[string]: {
		options: { [string]: any },
		beats: { number }?,
		with: { role: string, options: { [string]: any } }?,
	},
}

-- ult_barrage (kits-7d, 2026-11-17, the user: a barrage needs "one complete rapid punches sound", picked by ear):
-- community uploads that loaded in Studio on 2026-11-17, shortest first. Played from the start of the file on
-- the flurry's first punch (1.5 s); the uppercut's sound cuts off whatever is left. Volumes not yet evened out.
local function barrage(
	label: string,
	id: number,
	length: number,
	name: string,
	creator: string
): Option
	return {
		label = label,
		name = name,
		creator = `{creator} (community)`,
		takes = { { id = id, length = length, start = 0, volume = 1 } },
	}
end
-- ult_release (kits-8r, 2026-11-19, the owner: "having the punch sound twice isnt good, instead i want something bassy",
-- references: Kakyoin's death 2.5 s and Benimaru's Crimson Moon). Round 8 (sfx-lab/build_round8.ps1, aimed at the Kakyoin
-- hit; 80095578441457, 84880153310920, 97481582534056) was rejected: "none really sound like the references", the
-- favourite is Benimaru. Round 9 (sfx-lab/build_round9.ps1) is shaped like it: a swell, the boom 1.6 s in, a drone held
-- 2 s; from Sonniss GDC 2016/2019/2020 recordings; uploaded to the game's group 2026-11-20. It starts 1.6 s before the
-- release (Core/Ultimates RELEASE_RISE), so the boom lands on it (design/cutscene-study/18-barrage-release-bass.md).
local function bass(label: string, id: number, name: string): Option
	return {
		label = label,
		name = name,
		creator = "Haymaker Tussle (Sonniss GDC 2016-2020 sources)",
		takes = { { id = id, length = 4, start = 0, volume = 1.2 } },
	}
end
SoundCandidates.OPTIONS = {
	-- kits-8g, the owner: "the barrage sound doesnt play until the end of the animation". The flurry's punches run 1.875 s
	-- (1.70 to 3.575) and the default, the first option, was 1.02 s long: the last 0.85 s of punches had no sound. Only
	-- files that cover the whole flurry are offered now, the first (the default) ending just as the uppercut cuts it.
	-- Dropped as too short: "dio punching barrage sfx 1 second" (117958044865545, 1.02 s), "Dragon Ball Rapid Punches
	-- SFX" (87361464437966, 1.65 s), "punch barrage sfx" (108575892208319, 1.70 s).
	ult_barrage = {
		barrage("A", 114289646726161, 2.12, "Rapid punches sfx", "isiahjen8"),
		barrage("B", 102850005066154, 3.51, "Multi Punch / Barrage", "Kaaizarr"),
		barrage("C", 95801559782723, 1.83, "one punch man barrage hit sfx", "Axellatic"),
	},
	ult_release = {
		bass("D", 84261478851012, "HT release bass D: cinematic hit"),
		bass("E", 112351575931357, "HT release bass E: riser into planet"),
		bass("F", 127775643599037, "HT release bass F: braam swell"),
	},
} :: { [string]: { Option } }
return SoundCandidates
