--!strict
-- M1Boxer - the Boxer's M1 effects, third version (2026-12-04; design/vfx/remake_all_v1.md, the first example of the
-- effect remake). A SIMPLE HIT, as the owner asked for after two tries:
--   v1  a few glowing layers that came out as one white ball hiding the victim;
--   v2  a rich impact (a set of burst drawings in four tones, spikes, specks, smoke): "the vfx itself isnt bad but i
--       dont really think its fitting for a simple hit vfx. you can look at our references ... like the battlegrounds
--       game or the frigid rush". It is in Git (commit b293c13) for a heavier hit.
-- WHAT A SIMPLE HIT IS IN THOSE REFERENCES:
--   GPO Iron Fist's M1 (study/refs/combat_games/sheets/gpo_ironfist_m1_12fps.jpg): one small pale-yellow spark star on
--     the victim per hit and a few tiny sparks, gone in a frame or two at 12 a second.
--   Frigid Rush's rush hits (vault: 63 VFX Creation/Reference Study/VFX Ref V02, E7 and E1): a spiky star of ten or
--     twelve thin uneven spikes, at full size on its first frame and gone in two or three; three to six thin needle
--     sparks on straight paths, shrinking; a few tiny four-point sparkles a frame or two later that twinkle and drift.
-- So here: a small white star as the heart, wedges flying out (a flipbook), rays, specks and sparkles. No stacked
-- drawings, no black, no smoke; it reads as a BURST, not a star (see the hit). The swing is as light: a glint, a
-- short streak along the punch and a faint ring.
-- The hit stays where it landed (`world`) and sits above the chest so the attacker's own camera sees it over their
-- glove (`hitLift`). Swing sizes are in studs, hit sizes in the victim's torso heights; a particle draws about twice
-- its Size across. Textures: Config/VfxLibrary only.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local C = Color3.fromRGB
local DROP = { { 0, 0 }, { 0.8, 0 }, { 1, 1 } } -- solid, then gone: a spark does not fade slowly

return {
	unitSwing = "palm",
	hitLift = 0.3,
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 240, 190), -- cream
		gold = C(255, 190, 30),
	},

	-- From the swing's start to its strike, on the punching hand.
	windup = {
		{
			name = "fist glint",
			tex = Lib.Star149,
			at = "hand",
			size = { { 0, 0.2 }, { 0.6, 0.34 }, { 1, 0 } },
			life = { 0.12 },
			count = 1,
			colour = "hot",
			bright = 4,
			emit = 0.8,
			z = 1,
			rot = { 20 },
			spin = { 120 },
		},
	},

	-- At the strike, in the body's space where the fist reached. Never a burst: a miss must look like a miss.
	swing = {
		{
			name = "strike glint",
			tex = Lib.Star149,
			at = "fist",
			size = { { 0, 0.5 }, { 1, 0 } },
			life = { 0.08 },
			count = 1,
			colour = "white",
			bright = 5,
			emit = 0.8,
			z = 1.6,
			hot = true,
		},
		{
			name = "punch streak",
			tex = Lib.LibLight,
			at = "fist",
			orient = "along",
			size = { { 0, 0.5 }, { 1, 0.1 } },
			life = { 0.07, 0.1 },
			count = 2,
			colour = "white",
			bright = 4,
			emit = 0.6,
			speed = { 6, 10 },
			drag = 10,
			spread = { 5, 5 },
			squash = { { 0, 2.5 }, { 1, 1.5 } },
			z = 1,
		},
		{
			name = "air ring",
			tex = Lib.LibRing,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.25 }, { 0.3, 0.6 }, { 1, 0.75 } },
			life = { 0.14 },
			count = 1,
			colour = "white",
			bright = 2,
			emit = 0.5,
			transp = { { 0, 0.3 }, { 1, 1 } },
			z = 0.8,
		},
		-- the finisher, dash and charged punch: one notch up
		{
			name = "second ring",
			tex = Lib.LibRing,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.35 }, { 0.3, 0.9 }, { 1, 1.1 } },
			life = { 0.18 },
			count = 1,
			colour = "hot",
			bright = 2,
			emit = 0.5,
			transp = { { 0, 0.35 }, { 1, 1 } },
			delay = 0.03,
			z = 0.7,
			finisher = true,
		},
		{
			name = "more streaks",
			tex = Lib.LibLight,
			at = "fist",
			orient = "along",
			size = { { 0, 0.55 }, { 1, 0.1 } },
			life = { 0.08, 0.12 },
			count = 2,
			colour = "gold",
			bright = 5,
			emit = 0.8,
			speed = { 8, 13 },
			drag = 10,
			spread = { 12, 12 },
			squash = { { 0, 2.5 }, { 1, 1.5 } },
			z = 1,
			finisher = true,
			hot = true,
		},
	},

	-- At the contact, turned along the hit. Sizes x the torso height (R6: 2 studs).
	-- IT MUST READ AS A BURST (the owner, 2026-12-04: "hit vfx needs to read as a burst not just a shining lump or
	-- star"): what the eye follows is pieces going OUTWARD. The star is only a small heart that is gone first; the
	-- body is a flipbook of wedges flying out and breaking up, and rays and specks thrown fast and stopped by drag.
	hit = {
		{
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.25 }, { 1, 0.4 } },
			life = { 0.04 },
			count = 1,
			colour = "hot",
			bright = 2,
			emit = 1,
			transp = { { 0, 0.45 }, { 1, 1 } },
			z = 1.6,
			world = true,
		},
		{
			-- a small white heart: it snaps open and is gone before the pieces have stopped
			name = "core",
			tex = Lib.VsPureBlast,
			at = "torso",
			size = { { 0, 0.2 }, { 0.2, 0.5 }, { 1, 0.12 } },
			life = { 0.08 },
			count = 1,
			colour = "white",
			bright = 6,
			emit = 0.5,
			rot = { -40, 40 },
			transp = DROP,
			z = 2,
			world = true,
			hot = true,
		},
		{
			-- the burst itself: wedges that fly outward frame by frame and break up, white over gold
			name = "wedges",
			tex = Lib.VsHitWedges,
			at = "torso",
			size = { { 0, 0.42 }, { 0.2, 0.75 }, { 1, 0.85 } },
			life = { 0.16 },
			count = 1,
			colour = "white",
			bright = 2.5,
			emit = 0.5,
			rot = { -180, 180 },
			z = 1.9,
			world = true,
		},
		{
			name = "wedges gold",
			tex = Lib.VsHitWedges,
			at = "torso",
			size = { { 0, 0.47 }, { 0.2, 0.83 }, { 1, 0.94 } },
			life = { 0.18 },
			count = 1,
			colour = "gold",
			bright = 2.5,
			emit = 0.8,
			rot = { -180, 180 },
			z = 1.7,
			world = true,
		},
		{
			-- thrown out fast and stopped, each its own length
			name = "rays",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			size = { { 0, 0.24, 0.08 }, { 1, 0.04 } },
			life = { 0.1, 0.2 },
			count = 9,
			colour = "white",
			bright = 5,
			emit = 0.6,
			speed = { 16, 34 },
			drag = 8,
			spread = { 85, 85 },
			squash = { { 0, 2.4 }, { 1, 1 } },
			z = 1.4,
			world = true,
		},
		{
			name = "rays gold",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			size = { { 0, 0.3, 0.1 }, { 1, 0.05 } },
			life = { 0.12, 0.22 },
			count = 5,
			colour = "gold",
			bright = 5,
			emit = 1,
			speed = { 10, 26 },
			drag = 8,
			spread = { 110, 110 },
			squash = { { 0, 2 }, { 1, 1 } },
			z = 1.3,
			world = true,
		},
		{
			name = "specks",
			tex = Lib.MxSpeck,
			at = "torso",
			size = { { 0, 0.14, 0.04 }, { 1, 0 } },
			life = { 0.2, 0.36 },
			count = 8,
			colour = "gold",
			bright = 8,
			emit = 1,
			speed = { 6, 18 },
			drag = 9,
			spread = { 100, 100 },
			z = 1.3,
			world = true,
		},
		{
			-- a moment after: they swell, dim, swell again and go (a twinkle), drifting up a little
			name = "sparkles",
			tex = Lib.Star149,
			at = "torso",
			size = { { 0, 0 }, { 0.15, 0.2 }, { 0.5, 0.1 }, { 0.7, 0.18 }, { 1, 0 } },
			life = { 0.22, 0.34 },
			count = 3,
			colour = "hot",
			bright = 4,
			emit = 0.8,
			speed = { 2, 6 },
			drag = 5,
			spread = { 180, 180 },
			accel = Vector3.new(0, 1, 0),
			delay = 0.05,
			z = 1.5,
			world = true,
		},
		-- the finisher, dash and charged punch
		{
			name = "ring",
			tex = Lib.LibRing,
			at = "torso",
			size = { { 0, 0.3 }, { 0.3, 0.9 }, { 1, 1.1 } },
			life = { 0.2 },
			count = 1,
			colour = "white",
			bright = 3,
			emit = 0.6,
			transp = { { 0, 0 }, { 0.5, 0.3 }, { 1, 1 } },
			z = 1.2,
			finisher = true,
			world = true,
		},
		{
			name = "more rays",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			size = { { 0, 0.3, 0.1 }, { 1, 0.05 } },
			life = { 0.14, 0.24 },
			count = 6,
			colour = "gold",
			bright = 5,
			emit = 0.8,
			speed = { 18, 38 },
			drag = 8,
			spread = { 100, 100 },
			squash = { { 0, 2.4 }, { 1, 1 } },
			z = 1.4,
			finisher = true,
			world = true,
		},
	},
}
