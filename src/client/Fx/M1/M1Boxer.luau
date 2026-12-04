--!strict
-- M1Boxer - the Boxer's M1 effects. The HIT is the sixth version (2026-12-04), built from nothing but its references
-- (design/vfx/remake_all_v1.md, the first example of the effect remake). Five versions before it were each a patch on
-- the last one, answering the owner's latest note; the owner: "rather than editing a created vfx, its better to start
-- from scratch because my suggestions dont really make the whole vfx better its just a bandaid ... look at references
-- of similar vfx ... and go off of that". Which references, in the owner's words: "use either my vfx references from
-- youtube or battleground games but look at M1S not moves"; "the best battlegrounds for vfx is probably either TSB or
-- heroes battlegrounds, and the NEWER ones". GPO and the old TSB characters are combat-flow references, not effect
-- references.
-- WHAT THE REFERENCES SHOW, frame by frame at 60 a second:
--   Frigid Rush, the rush hits (the owner's V02, `2fwT64lFtao` 5.15-5.77 s): a spiky white-hot star as big as the
--     body, at FULL SIZE on the contact frame, half the size a frame later, gone on the third; then three to six thin
--     needle sparks on straight paths and a tiny chip or two.
--   Heroes Battlegrounds, Human Architect's M1s (`z4n436s3MvQ` 12.6-16.6 s, a newer character): the victim flashes
--     white for four frames; a soft white haze at the contact for two or three; then ten or so SHORT THIN WHITE DASHES
--     standing in a ring round the victim, a body-width out, flying outward together and gone by the twelfth frame; a
--     few small glowing dots in the character's colour that drift and fade over a quarter of a second.
-- SO, in three beats that each act as one group:
--   1 the POP: one spiky burst (the centre the owner picked, 10 on the board; its four drawings go from full to thin
--     to dust), body-sized, full size at once, over in four frames, on a soft haze of one or two frames;
--   2 the DASHES: a dozen thin white dashes thrown hard against a heavy drag, so they are a stud or two out within
--     three frames, slow together, shrink together and vanish on the same frame;
--   3 the DOTS: six small pale-yellow dots that drift a little and fade together.
-- No ring (tried: a thin ring read as a soap bubble from the side and a target on the chest from behind), no smoke,
-- no gravity, no delays, no lifetime ranges, no orange. The game holds the hit's particles nearly still through the
-- hit-stop (M1Fx.freeze), so the pop hangs at its first drawing with the frozen bodies and then everything lets go.
-- The swing is light: a glint, a short streak along the punch and a faint ring of air.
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
-- The dashes' flight: thrown hard into a heavy drag (speed halves every 1/DRAG seconds), so they stand out from the
-- contact within three frames and then slow together, a stud and a half to two studs out.
local DASH_LIFE = { 0.15 }
local DASH_SPEED = { 20, 23 }
local DASH_SPEED_FAR = { 24, 27 } -- the finisher's extra dashes
local DASH_DRAG = 20
local DOT_LIFE = { 0.28 }

return {
	unitSwing = "palm",
	hitLift = 0.3,
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 244, 205), -- cream
		yellow = C(255, 232, 110), -- pale; never gold or orange ("orange looks out of place")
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

	-- At the contact. Sizes x the torso height (R6: 2 studs); speeds in torso heights a second. Every layer is born on
	-- the contact frame and has ONE lifetime, so its pieces vanish together.
	hit = {
		{
			-- beat 1: the soft haze under the pop, one or two frames (Heroes Battlegrounds)
			name = "haze flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.6 }, { 1, 0.8 } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 1.5,
			emit = 1,
			transp = { { 0, 0.55 }, { 1, 1 } },
			z = 1.2,
			world = true,
		},
		{
			-- beat 1: the pop. Body-sized and at full size at once (Frigid Rush); its four drawings play once
			name = "pop",
			tex = Lib.VsNeedleBurst,
			at = "torso",
			size = { { 0, 1 }, { 1, 0.8 } },
			life = { 0.07 },
			count = 1,
			colour = "white",
			bright = 3, -- at 5 the first drawings clipped to a white lump (seen in Studio)
			emit = 0.6,
			transp = { { 0, 0 }, { 0.75, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			world = true,
		},
		{
			-- beat 2: thin white dashes in a ring round the contact, flying out together (Heroes Battlegrounds)
			name = "dashes",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.19 }, { 0.6, 0.16 }, { 1, 0 } },
			life = DASH_LIFE,
			count = 12,
			colour = "white",
			bright = 5,
			emit = 0.7,
			speed = DASH_SPEED,
			drag = DASH_DRAG,
			spread = { 180, 180 },
			squash = LONG,
			z = 1.4,
			world = true,
			hot = true,
		},
		{
			-- beat 3: a few small glowing dots in the kit's colour, drifting and fading together
			name = "dots",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.13 }, { 0.5, 0.11 }, { 1, 0 } },
			life = DOT_LIFE,
			count = 6,
			colour = "yellow",
			bright = 5,
			emit = 0.9,
			speed = { 6, 9 },
			drag = 9,
			spread = { 180, 180 },
			z = 1.3,
			world = true,
		},
		-- the finisher, dash and charged punch: more of beats 2 and 3, thrown a little further
		{
			name = "more dashes",
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.24 }, { 0.6, 0.2 }, { 1, 0 } },
			life = DASH_LIFE,
			count = 8,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			speed = DASH_SPEED_FAR,
			drag = DASH_DRAG,
			spread = { 180, 180 },
			squash = LONG,
			z = 1.4,
			finisher = true,
			world = true,
		},
		{
			name = "more dots",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.16 }, { 0.5, 0.13 }, { 1, 0 } },
			life = DOT_LIFE,
			count = 6,
			colour = "yellow",
			bright = 5,
			emit = 0.9,
			speed = { 8, 11 },
			drag = 9,
			spread = { 180, 180 },
			z = 1.3,
			finisher = true,
			world = true,
		},
	},
}
