--!strict
-- M1Boxer - the Boxer's M1 effects, fifth version (2026-12-04; design/vfx/remake_all_v1.md, the first example of the
-- effect remake). A SIMPLE HIT made of SMALL FLYING PARTICLES that act as ONE GROUP. How it got here, in the owner's
-- words:
--   v1  a few glowing layers that came out as one white ball hiding the victim.
--   v2  a rich impact (burst drawings in four tones, spikes, specks, smoke): "the vfx itself isnt bad but i dont
--       really think its fitting for a simple hit vfx. you can look at our references ... like the battlegrounds game
--       or the frigid rush". It is in Git (commit b293c13) for a heavier hit.
--   v3  a star, then a flipbook of wedges: "hit vfx needs to read as a burst not just a shining lump or star", then
--       "the burst is way to clutterd so it looks like a blob. also by burst i mean like flying small particles not
--       just an expanding big texture. also why are there sparks flying sideways?"
--   v4  small flying pieces, each layer with its own speed range, lifetime, gravity and delay: "the particles are not
--       coordinated whatsoever and seem to emit/disappear on their own without consideration of the other particles
--       that are meant to all act as a group to make a clean impact", and "orange looks out of place". The centre
--       drawing was mine; the owner picked 10 from the board (9 and 4 "also good picks").
-- WHAT A SIMPLE HIT IS IN THE REFERENCES:
--   GPO Iron Fist's M1 (study/refs/combat_games/sheets/gpo_ironfist_m1_12fps.jpg): a small yellow spark burst on the
--     victim per hit and a few tiny sparks, gone in a frame or two at 12 a second.
--   Frigid Rush's rush hits (vault: 63 VFX Creation/Reference Study/VFX Ref V02, E7 and E1): thin spikes at full size
--     on the first frame and gone in two or three; three to six needle sparks on straight paths, shrinking.
-- SO: one spiky burst at the contact (a four-drawing flipbook that fills, thins and ends as dust) and round it only
-- small things in flight, needles and specks, ALL ON ONE CLOCK: born on the contact frame, thrown at one speed
-- against one drag so they travel as one front, shrinking together and gone on the same frame as the centre. Nothing
-- big expands, nothing sits and glows, nothing falls, nothing arrives late. White with a little pale yellow. Thrown
-- ALL ROUND, not along the blow: a cone along the hit flies into the victim's body and is hidden from every camera.
-- The game holds the hit's particles nearly still through the hit-stop (M1Fx.freeze), all of them alike, so the
-- group stays a group: the burst hangs at its first frame for that moment and is then let go.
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
-- The hit's one clock: every flying piece lives this long, leaves at this speed and meets this drag, so the front
-- stops about a stud and a half from the contact (speed halves every 1/DRAG seconds).
local CLOCK = { 0.16 }
local FRONT = { 7.5, 9 }
local FRONT_FAR = { 9, 10.5 } -- the finisher's extra pieces, on the same clock
local DRAG = 9

return {
	unitSwing = "palm",
	hitLift = 0.3,
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 240, 190), -- cream
		yellow = C(255, 232, 110), -- pale; the gold before it read as orange ("orange looks out of place")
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
			colour = "yellow",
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
	-- ONE CLOCK (`CLOCK`): every piece is born on the contact frame, flies at the group's speed against the group's
	-- drag, shrinks to nothing and is gone on the same frame as the others. No delays, no gravity, no piece with a
	-- life of its own.
	hit = {
		{
			-- one frame of light under the burst, small so it never reads as a lump
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.16 }, { 1, 0.24 } },
			life = { 0.04 },
			count = 1,
			colour = "hot",
			bright = 1.2,
			emit = 1,
			transp = { { 0, 0.5 }, { 1, 1 } },
			z = 1.6,
			world = true,
		},
		{
			-- the owner's pick (10 on the board): four drawings played once over the clock, a spiky burst that fills,
			-- thins to lines and ends as dust, so the centre thins out as the pieces fly and ends with them
			name = "core",
			tex = Lib.VsNeedleBurst,
			at = "torso",
			size = { { 0, 0.4 }, { 1, 0.5 } },
			life = CLOCK,
			count = 1,
			colour = "white",
			bright = 3, -- at 5 the first two drawings clipped to a white lump (seen in Studio)
			emit = 0.5,
			transp = { { 0, 0 }, { 0.8, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			world = true,
			hot = true,
		},
		{
			-- short needles carrying the burst's spikes on outward
			name = "needles",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.26 }, { 0.5, 0.2 }, { 1, 0 } },
			life = CLOCK,
			count = 8,
			colour = "white",
			bright = 5,
			emit = 0.6,
			speed = FRONT,
			drag = DRAG,
			spread = { 180, 180 },
			squash = LONG,
			z = 1.4,
			world = true,
		},
		{
			-- dots between the needles, on the same front
			name = "specks yellow",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.18 }, { 0.5, 0.14 }, { 1, 0 } },
			life = CLOCK,
			count = 8,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			speed = FRONT,
			drag = DRAG,
			spread = { 180, 180 },
			z = 1.3,
			world = true,
			hot = true,
		},
		{
			name = "specks white",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.14 }, { 0.5, 0.11 }, { 1, 0 } },
			life = CLOCK,
			count = 6,
			colour = "white",
			bright = 5,
			emit = 0.8,
			speed = FRONT,
			drag = DRAG,
			spread = { 180, 180 },
			z = 1.3,
			world = true,
		},
		-- the finisher, dash and charged punch: more of the same pieces on the same clock, a little further out
		{
			name = "more needles",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.32 }, { 0.5, 0.24 }, { 1, 0 } },
			life = CLOCK,
			count = 6,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			speed = FRONT_FAR,
			drag = DRAG,
			spread = { 180, 180 },
			squash = LONG,
			z = 1.4,
			finisher = true,
			world = true,
		},
		{
			name = "more specks",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.17 }, { 0.5, 0.14 }, { 1, 0 } },
			life = CLOCK,
			count = 8,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			speed = FRONT_FAR,
			drag = DRAG,
			spread = { 180, 180 },
			z = 1.3,
			finisher = true,
			world = true,
		},
	},
}
