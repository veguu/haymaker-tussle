--!strict
-- M1Boxer - the Boxer's M1 effects, fourth version (2026-12-04; design/vfx/remake_all_v1.md, the first example of the
-- effect remake). A SIMPLE HIT made of SMALL FLYING PARTICLES. How it got here, in the owner's words:
--   v1  a few glowing layers that came out as one white ball hiding the victim.
--   v2  a rich impact (burst drawings in four tones, spikes, specks, smoke): "the vfx itself isnt bad but i dont
--       really think its fitting for a simple hit vfx. you can look at our references ... like the battlegrounds game
--       or the frigid rush". It is in Git (commit b293c13) for a heavier hit.
--   v3  a star, then a flipbook of wedges: "hit vfx needs to read as a burst not just a shining lump or star", then
--       "the burst is way to clutterd so it looks like a blob. also by burst i mean like flying small particles not
--       just an expanding big texture. also why are there sparks flying sideways?"
-- WHAT A SIMPLE HIT IS IN THE REFERENCES:
--   GPO Iron Fist's M1 (study/refs/combat_games/sheets/gpo_ironfist_m1_12fps.jpg): a small yellow spark burst on the
--     victim per hit and a few tiny sparks, gone in a frame or two at 12 a second.
--   Frigid Rush's rush hits (vault: 63 VFX Creation/Reference Study/VFX Ref V02, E7 and E1): thin spikes at full size
--     on the first frame and gone in two or three; three to six needle sparks on straight paths, shrinking; a few tiny
--     four-point sparkles a frame or two later.
-- SO: one small burst of sharp shards at the contact, gone in four frames, and round it only small things in flight:
-- short streaks that point the way they fly, gold and white specks thrown all round and stopped within a stud or two
-- by drag ("the flying particles go too far" at twice that), two
-- sparkles after. Nothing big expands, nothing sits and glows, no black, no smoke. Thrown ALL ROUND, not along the
-- blow: a cone along the hit flies into the victim's body and is hidden from every camera (seen in Studio).
-- The swing is as light: a glint, a short streak along the punch and a faint ring.
-- The hit stays where it landed (`world`) and sits above the chest so the attacker's own camera sees it over their
-- glove (`hitLift`). Swing sizes are in studs, hit sizes in the victim's torso heights; a particle draws about twice
-- its Size across. Textures: Config/VfxLibrary only.
--
-- A STREAK MUST BE TURNED A QUARTER TURN (`rot = { 90 }`) to lie along its flight: Lib.LibLight's line runs across the
-- particle, so without the turn every streak slid sideways like a shard (the owner saw it on every M1; measured in
-- Studio 2026-12-04; tests/M1Fx.spec.luau holds it).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local C = Color3.fromRGB
local ALONG = { 90 } -- the quarter turn that lays a streak along its flight
local LONG = { { 0, 2.5 }, { 1, 1.5 } } -- stretched along the flight (positive, with the turn above)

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
			rot = ALONG,
			size = { { 0, 0.4 }, { 1, 0.08 } },
			life = { 0.07, 0.1 },
			count = 2,
			colour = "white",
			bright = 4,
			emit = 0.6,
			speed = { 6, 10 },
			drag = 10,
			spread = { 5, 5 },
			squash = LONG,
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
			rot = ALONG,
			size = { { 0, 0.45 }, { 1, 0.08 } },
			life = { 0.08, 0.12 },
			count = 2,
			colour = "gold",
			bright = 5,
			emit = 0.8,
			speed = { 8, 13 },
			drag = 10,
			spread = { 12, 12 },
			squash = LONG,
			z = 1,
			finisher = true,
			hot = true,
		},
	},

	-- At the contact. Sizes x the torso height (R6: 2 studs); speeds in torso heights a second.
	hit = {
		{
			-- barely there: one frame of light under the star, small so it never reads as a lump
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.18 }, { 1, 0.3 } },
			life = { 0.04 },
			count = 1,
			colour = "hot",
			bright = 2,
			emit = 1,
			transp = { { 0, 0.5 }, { 1, 1 } },
			z = 1.6,
			world = true,
		},
		{
			-- the contact itself: snaps open and is gone in four frames, before the pieces have stopped
			name = "core",
			tex = Lib.VsShardStar,
			at = "torso",
			size = { { 0, 0.24 }, { 0.25, 0.5 }, { 1, 0.12 } },
			life = { 0.07 },
			count = 1,
			colour = "white",
			bright = 5,
			emit = 0.5,
			rot = { -180, 180 },
			z = 2,
			world = true,
			hot = true,
		},
		{
			-- short streaks pointing the way they fly, each its own length
			name = "streaks",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.28, 0.08 }, { 1, 0.04 } },
			life = { 0.08, 0.13 },
			count = 10,
			colour = "white",
			bright = 5,
			emit = 0.6,
			speed = { 5, 11 },
			drag = 9,
			spread = { 130, 130 },
			squash = LONG,
			z = 1.4,
			world = true,
		},
		{
			-- thrown all round, stopped by drag, falling a little as they go out
			name = "specks gold",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.2, 0.05 }, { 0.6, 0.16, 0.05 }, { 1, 0 } },
			life = { 0.14, 0.26 },
			count = 12,
			colour = "gold",
			bright = 6,
			emit = 0.8,
			speed = { 5, 13 },
			drag = 12,
			spread = { 180, 180 },
			accel = Vector3.new(0, -3, 0),
			z = 1.3,
			world = true,
			hot = true,
		},
		{
			name = "specks white",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.16, 0.04 }, { 0.6, 0.12, 0.04 }, { 1, 0 } },
			life = { 0.12, 0.22 },
			count = 8,
			colour = "white",
			bright = 6,
			emit = 0.8,
			speed = { 6, 14 },
			drag = 12,
			spread = { 180, 180 },
			accel = Vector3.new(0, -3, 0),
			z = 1.3,
			world = true,
		},
		{
			-- a moment after: they swell, dim, swell again and go (a twinkle)
			name = "sparkles",
			tex = Lib.Star149,
			at = "torso",
			size = { { 0, 0 }, { 0.15, 0.16 }, { 0.5, 0.08 }, { 0.7, 0.14 }, { 1, 0 } },
			life = { 0.2, 0.3 },
			count = 2,
			colour = "hot",
			bright = 4,
			emit = 0.8,
			speed = { 1.5, 4 },
			drag = 5,
			spread = { 180, 180 },
			delay = 0.05,
			z = 1.5,
			world = true,
		},
		-- the finisher, dash and charged punch: more of the same things, thrown harder
		{
			name = "more streaks",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.34, 0.1 }, { 1, 0.05 } },
			life = { 0.1, 0.17 },
			count = 6,
			colour = "gold",
			bright = 5,
			emit = 0.8,
			speed = { 7, 15 },
			drag = 9,
			spread = { 130, 130 },
			squash = LONG,
			z = 1.4,
			finisher = true,
			world = true,
		},
		{
			name = "more specks",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.22, 0.06 }, { 0.6, 0.18, 0.06 }, { 1, 0 } },
			life = { 0.18, 0.34 },
			count = 8,
			colour = "gold",
			bright = 6,
			emit = 0.8,
			speed = { 7, 17 },
			drag = 12,
			spread = { 180, 180 },
			accel = Vector3.new(0, -3, 0),
			z = 1.3,
			finisher = true,
			world = true,
		},
	},
}
