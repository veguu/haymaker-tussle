--!strict
-- M1Boxer - the Boxer's M1 effects, seventh version (2026-12-04), built from its references and nothing else
-- (design/vfx/remake_all_v1.md, the first example of the effect remake).
-- HOW IT GOT HERE. Five versions were each a patch on the last, answering the owner's latest note; the owner: "rather
-- than editing a created vfx, its better to start from scratch because my suggestions dont really make the whole vfx
-- better its just a bandaid ... look at references of similar vfx ... and go off of that". The sixth was built from two
-- references but three critics, each comparing its frames with the references' frames, found it did not match: a soft
-- centre blob with twelve hairlines scattered at random and dots that sat on the victim like buttons, where the
-- references are a ring of dashes that clears the body, and white on a pale floor where the references have contrast.
-- WHICH REFERENCES, in the owner's words: "use either my vfx references from youtube or battleground games but look at
-- M1S not moves"; "the best battlegrounds for vfx is probably either TSB or heroes battlegrounds, and the NEWER ones".
-- GPO and the old TSB characters are combat-flow references, not effect references.
-- WHAT THE REFERENCES SHOW, frame by frame at 60 a second (sheets and clips: study/refs/vfx_m1/):
--   Heroes Battlegrounds, five newer characters' M1s (Human Architect, Mastered Explosion Hero, Lovesick Killer, Winged
--     Assassin, Full Throttle): nothing before contact on most hits and never a trail on a bare fist; on the contact
--     frame the victim turns flat white; a frame or two later a soft white burst half to one body width for two or
--     three frames, then eight to twelve thin dashes in a ring round the victim flying out together, gone eight to
--     twelve frames after contact. The last hit holds the flash longer and launches; its extra effects are each
--     character's own theme.
--   The Strongest Battlegrounds, six newer characters: no shared burst at all (KJ's plain fists show nothing); one
--     shape per hit, within two body widths, gone in six to ten frames; nothing in the wind-up of hits one to three.
--   Frigid Rush, the rush hits (the owner's own reference): a spiky star at full size on the contact frame, a third
--     of that a frame later, gone on the fourth; then thin needles seen flying.
--   The owner's punch-swing picks (V13, V16, V20-V23) are all charged or special punches: their fastest punches show
--     almost nothing on the swing itself.
-- SO:
--   WIND-UP  nothing on hits one to three; a small glint on the cocked fist before the last hit only.
--   SWING    two hairlines behind the fist while it travels, gone when the arm is out. Nothing round, nothing radial:
--            those shapes belong to the hit, so a miss looks like a miss.
--   HIT      a POP (the centre the owner picked, 10 on the board) that peaks for one frame at about a body width and
--            collapses, on a soft haze; and a CROWN: thin dashes thrown outward in a ring that stands ACROSS the blow,
--            so from behind the attacker it circles the victim and clears both bodies. They are a couple of studs out
--            within a frame, slow together about three and a half studs out, and vanish on the same frame. Half the
--            dashes are near-black: white ones read over bodies and sky, dark ones over a pale floor (white alone
--            vanished on the lobby's cream floor, measured from the film).
--   LAST HIT the same, a notch bigger (M1Fx scales it), with more dashes, some in the kit's pale yellow.
-- No dots (they sat on the victim's chest like buttons and were invisible over the floor), no ring drawing (it read as
-- a soap bubble), no smoke, no gravity, no delays, no lifetime ranges, no orange.
-- The game holds the hit's particles nearly still through the hit-stop (M1Fx.freeze), so the pop hangs at its peak
-- with the frozen bodies and then everything lets go.
-- The hit stays where it landed (`world`) and sits above the chest so the attacker's own camera sees it over their
-- glove (`hitLift`). Swing sizes are in studs, hit sizes in the victim's torso heights. Textures: Config/VfxLibrary.
--
-- A STREAK MUST BE TURNED A QUARTER TURN (`rot = { 90 }`) to lie along its flight: Lib.LibLight's line runs across the
-- particle, so without the turn every streak slid sideways like a shard (the owner saw it on every M1; measured in
-- Studio 2026-12-04; tests/M1Fx.spec.luau holds it).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local C = Color3.fromRGB
local ALONG = { 90 } -- the quarter turn that lays a streak along its flight
local HAIR = { { 0, 2.5 }, { 1, 2 } } -- a hairline: long and thin along the flight
-- The thrown pieces (speeds in torso heights a second): into a drag of 16 they stop about a stud from the contact.
local BIT_LIFE = { 0.1 }
local BIT_SPEED = { 7, 8.5 }
local BIT_DRAG = 16

return {
	unitSwing = "palm",
	hitLift = 0.3,
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 244, 205), -- cream
		yellow = C(255, 214, 70), -- the burst's edge: a clear yellow, never orange
		ink = C(36, 30, 26), -- the dark dashes
	},

	-- From the swing's start to its strike, on the punching hand. Only before the last hit of a string.
	windup = {
		{
			name = "fist glint",
			tex = Lib.Star149,
			at = "hand",
			size = { { 0, 0.5 }, { 0.5, 0.3 }, { 1, 0 } },
			life = { 0.08 },
			count = 1,
			colour = "hot",
			bright = 5,
			emit = 0.8,
			z = 1,
			rot = { 20 },
			finisher = true,
		},
	},

	-- At the strike, in the body's space. Lines along the punch only: a miss must look like a miss.
	swing = {
		{
			-- two hairlines behind the fist, gone when the arm is out
			name = "wake",
			tex = Lib.LibLight,
			at = "wake",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.5 }, { 1, 0.4 } },
			life = { 0.07 },
			count = 2,
			colour = "white",
			bright = 5,
			emit = 0.7,
			transp = { { 0, 0.15 }, { 1, 1 } },
			speed = { 3, 4 },
			spread = { 4, 4 },
			squash = HAIR,
			z = 1,
			hot = true,
		},
		-- the last hit, dash and charged punch: one notch up
		{
			name = "more wake",
			tex = Lib.LibLight,
			at = "wake",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.6 }, { 1, 0.45 } },
			life = { 0.08 },
			count = 2,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			transp = { { 0, 0.15 }, { 1, 1 } },
			speed = { 4, 5 },
			spread = { 7, 7 },
			squash = HAIR,
			z = 1,
			finisher = true,
		},
		{
			-- a thin upright sliver just past the knuckles as the arm reaches full length, square to the punch
			name = "tip sliver",
			tex = Lib.LibLight,
			at = "fist",
			size = { { 0, 0.55 }, { 1, 0.35 } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 5,
			emit = 0.8,
			transp = { { 0, 0.1 }, { 1, 1 } },
			squash = { { 0, 1.5 }, { 1, 2.5 } },
			z = 1.2,
			finisher = true,
		},
	},

	-- At the contact. Sizes x the torso height (R6: 2 studs); speeds in torso heights a second.
	-- EIGHTH VERSION (2026-12-05). The owner: "a m1 hit needs to look like a mini explosion ... SOMETHING is bursting,
	-- exploding, there must be a visible impact rather than just an expanding mass of particles", and it "should only
	-- reach about the size of the victims torso". The clearest reference for that is The Strongest Battlegrounds' Tech
	-- Prodigy (study/refs/vfx_m1/tsb/sheets/tech60_h1_60fps.jpg): a small hot dot at the contact, then ONE burst of
	-- thick tapered spikes all coming out of that point, white-hot inside with a coloured edge, held three frames and
	-- gone, with a few sparks. Heroes Battlegrounds' Full Throttle is the same in plain white (hbg/ft_h1_60fps.jpg).
	-- THE PARTICLES, planned before any drawing was picked:
	--   1 hot spot   a small round glow at the contact for two frames. Round and soft; never a star.
	--   2 the burst  the explosion itself: one chunky, blunt, spiky blast drawn round a solid centre, at full size at
	--                once, held three frames, then gone. It must read as a blast: no crescent, no blade, no thin cross
	--                (a slash shape on a blunt hit was the owner's complaint). The owner's pick 9 from the board.
	--   3 its edge   the same burst a little larger in pale yellow behind it, so the white has a coloured rim.
	--   4 spikes     seven short pointed pieces thrown straight out of the centre, each pointing the way it flies,
	--                shrinking, stopped about a stud out.
	--   5 sparks     four small bright dots thrown a little further, gone with the spikes.
	-- Everything glows, is born on the contact frame and stays within the torso.
	hit = {
		{
			name = "hot spot",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.28 }, { 1, 0.34 } },
			life = { 0.04 },
			count = 1,
			colour = "hot",
			bright = 1.5,
			emit = 1,
			transp = { { 0, 0.3 }, { 1, 1 } },
			z = 1.6,
			world = true,
		},
		{
			name = "burst edge",
			tex = Lib.ImpactPow,
			static = true,
			at = "torso",
			size = { { 0, 0.66 }, { 0.6, 0.7 }, { 0.75, 0.3 }, { 1, 0 } },
			life = { 0.08 },
			count = 1,
			colour = "yellow",
			bright = 2.2,
			emit = 0.45,
			rot = { -180, 180 },
			z = 1.8,
			world = true,
		},
		{
			name = "burst",
			tex = Lib.ImpactPow,
			static = true,
			at = "torso",
			size = { { 0, 0.55 }, { 0.6, 0.58 }, { 0.75, 0.25 }, { 1, 0 } },
			life = { 0.08 },
			count = 1,
			colour = "white",
			bright = 2.2, -- at 5 the blast clipped to a round white glow with no outline (seen in the game)
			emit = 0.5,
			rot = { -180, 180 },
			z = 2,
			world = true,
			hot = true,
		},
		{
			name = "spikes",
			tex = Lib.VsSharpShard,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.3 }, { 0.5, 0.24 }, { 1, 0 } },
			life = BIT_LIFE,
			count = 7,
			colour = "hot",
			bright = 5,
			emit = 1,
			speed = BIT_SPEED,
			drag = BIT_DRAG,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
			world = true,
		},
		{
			name = "sparks",
			tex = Lib.MxSpeck,
			at = "torso",
			size = { { 0, 0.1 }, { 0.5, 0.08 }, { 1, 0 } },
			life = BIT_LIFE,
			count = 4,
			colour = "yellow",
			bright = 6,
			emit = 1,
			speed = { 9, 11 },
			drag = BIT_DRAG,
			spread = { 180, 180 },
			z = 1.4,
			world = true,
		},
		-- the last hit, dash and charged punch: more pieces out of the same burst (M1Fx scales the whole hit up a notch)
		{
			name = "more spikes",
			tex = Lib.VsSharpShard,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.34 }, { 0.5, 0.28 }, { 1, 0 } },
			life = BIT_LIFE,
			count = 5,
			colour = "yellow",
			bright = 5,
			emit = 1,
			speed = { 9, 11 },
			drag = BIT_DRAG,
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
			world = true,
		},
		{
			name = "more sparks",
			tex = Lib.MxSpeck,
			at = "torso",
			size = { { 0, 0.11 }, { 0.5, 0.09 }, { 1, 0 } },
			life = BIT_LIFE,
			count = 4,
			colour = "white",
			bright = 6,
			emit = 1,
			speed = { 10, 12 },
			drag = BIT_DRAG,
			spread = { 180, 180 },
			z = 1.4,
			finisher = true,
			world = true,
		},
	},
}
