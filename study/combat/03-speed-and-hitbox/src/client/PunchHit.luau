--!strict
-- PunchHit v1 - the punch's HIT: what shows when a punch lands (the swing is PunchWind, a separate piece: owner,
-- 2026-11-24, "i want the hit vfx to be separate from the swing vfx").
--
-- 2026-11-25 rebuild with library textures. The owner picked look D from a board of nine recorded hits: the
-- explosion in the open-source "slash blue" place (vault: 63 VFX Creation/Pro Slash Ability Dissected - Slash Blue
-- Place, Every Piece Measured), recoloured MONO (white, grey, black: their pick "6" over five hue shifts). Its 28
-- layers were read straight out of that place; each layer below names the one it copies, with its texture id and
-- settings, scaled down from the 60-stud explosion to a punch (SCALE) and recoloured white.
--
-- Built one layer at a time, each approved in play before the next (owner rule). Layer 1 is the WHITE CORE:
--   Flare134New        one 50-stud flare for 0.05 s (a single-frame white-out at the hit)
--   flower             one 20-stud petal flash for 0.05 s
--   Impact216          one impact burst growing 0 -> 50 studs over 0.2 s, fading out
--   Unique Fire Expl.  ten 4x4-flipbook fire bursts thrown out at 100-200 studs/s, braked hard (drag 7),
--                      growing 5 -> 20 studs, 0.2-0.5 s
-- (owner, 2026-11-25: "Good, next layer")
--
-- Layer 2, the RAYS: D's radiating wedges ("light ray", 20 in the source, 40 -> 30 studs, thinned to nothing by a
-- Squash 0 -> 1 ramp, 0.05-0.3 s). Mono per the owner: 14 white and 6 BLACK copies between them (the v12 rule:
-- black highlights mixed into bright layers). The source turns them at random; here every ray has its angle, spin
-- and life from a table, chosen so they radiate evenly and spin both ways (owner, 2026-11-25: random is fine if it
-- is "randomized but with intention to portray some effect"; a table is one way to do that).
-- (layer 2 approved 2026-11-25 once the hit was sized from the victim's torso: "Good, next layer")
--
-- Layer 3, the CRESCENTS: D's "Shaded Slash 17" and "Shaded Slash 50" (two each in the source: 4x4 flipbooks,
-- 0 -> 35 studs with an ease-out, solid until 66% of life then fading, 0.2-0.5 s). White, plus one black copy of
-- each just behind. They lie in the plane SQUARE TO THE PUNCH (a disc round the punch line; owner rule from v12:
-- rings square to the punch, no lean), turned at any angle round that line so the arcs scatter round the hole.
-- v2 (owner on v1: "cant reall ssee it"): at 1x they were barely wider than the torso, edge-on from most cameras and
-- drawn inside the body. Now twice the size (a burst may go bigger than the torso, owner), FACING THE CAMERA at any
-- turn, and drawn well in front (ZOffset 4).
-- v3 (owner on v2: "now they are too big, maybe the error was the Z-index that stopped them from being seen thru the
-- torso originally"): back to 1x size; kept facing the camera and drawn in front.
-- v4 (owner: "the crescents are facing the camera, instead they should just be forwaard emitting from the torso"):
-- square to the punch again (flat across the punch line, facing along the hit, the emit direction), no push, still
-- drawn in front (ZOffset 4).

local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

local PaleTints = require(script.Parent.PaleTints)

local PunchHit = {}

local WHITE = Color3.new(1, 1, 1)
local BLACK = Color3.new(0, 0, 0)
-- The explosion is 60 studs across; a punch hit around a 5-stud character wants roughly a third of that (the
-- owner's rule: a shockwave is WIDE, its parts reach well past the body). Tune here.
-- SIZE IS SET BY THE VICTIM'S TORSO (owner, 2026-11-25: "the impact effect should be relative to the victim's torso,
-- its fine if it bursts bigger but i still want the sizes to be relative"). Earlier fixed scales: 0.35 "a bit too big
-- overall", 0.22 "still too big". A particle draws about twice its Size across, so with PER_TORSO = 0.025 an R6
-- torso (2 studs tall) gives scale 0.05: the 50-Size core flare draws ~5 studs (2.5 torsos), the rays ~4 studs
-- long, the fire puffs 0.5 -> 2 studs, thrown 5-10 studs/s and braked. Everything follows a bigger or smaller torso.
local PER_TORSO = 0.025
local DEFAULT_TORSO = 2
local SCALE = PER_TORSO * DEFAULT_TORSO -- the current hit's scale; set from the torso in play()
-- ALL TOGETHER (owner, 2026-11-25, as for the swing: "all the particles should dissappear together"): every hit
-- particle's lifetime is capped at HIT_END (the sparkles and smoke had lived 1-2 s). Each keeps its own fade curve.
local HIT_END = 0.5
local LIFE = 0.8 -- cleanup: HIT_END plus the circles' delay and a margin

type Layer = {
	name: string,
	tex: string,
	count: number,
	life: { number },
	speed: { number }?,
	spread: number?,
	rot: { number }?,
	drag: number?,
	orient: Enum.ParticleOrientation?,
	rotspd: { number }?, -- spin range, degrees per second
	light: number,
	bright: number,
	z: number?,
	flip: number?, -- frames per side of a square flipbook (4 = 4x4), nil = none
	fps: number?,
	size: { { number } }, -- { time, size, envelope }, in the source's studs (scaled here)
	fade: { { number } }, -- { time, transparency }
	color: Color3?, -- default white
	tint: Color3?, -- pale tint multiplied over the colour (PaleTints, handed out in turn; black stays black)
	squash: { { number } }?, -- { time, squash }
	-- One particle per entry, each with its own { rotation, spin per second, lifetime }, instead of `count` and
	-- random ranges.
	set: { { number } }?,
	-- Lie flat in the plane square to the punch (VelocityPerpendicular on an attachment whose up is the hit
	-- direction) instead of facing the camera.
	square: boolean?,
	grow: number?, -- extra size multiplier for this layer only (1 = the source's size at the torso scale)
	burst: number?, -- extra SPEED multiplier for this layer only: throws it further than the torso scale would
	delay: number?, -- seconds after contact before this layer emits
}

-- Layer 1, the white core. Values from slash blue's ReplicatedStorage.VFX.explosion, 2026-11-25.
local CORE: { Layer } = {
	{
		name = "Flare134New",
		tex = "rbxassetid://90246218106752",
		count = 1,
		life = { 0.05, 0.05 },
		light = 1,
		bright = 10,
		size = { { 0, 50 }, { 1, 50 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "flower",
		tex = "rbxassetid://134161291597289",
		count = 1,
		life = { 0.05, 0.05 },
		light = 1,
		bright = 1,
		size = { { 0, 20 }, { 1, 20 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "Impact216",
		tex = "rbxassetid://15846281508",
		count = 1,
		life = { 0.2, 0.2 },
		light = 1,
		bright = 10,
		size = { { 0, 0 }, { 0.16, 8.5 }, { 0.36, 27.2 }, { 0.55, 40.7 }, { 0.8, 48.5 }, { 1, 50 } },
		fade = { { 0, 0 }, { 1, 1 } },
	},
	{
		name = "Unique Fire Explosion",
		tex = "rbxassetid://86644934246125",
		count = 10,
		life = { 0.2, 0.5 },
		speed = { 100, 200 },
		spread = 360,
		rot = { 0, 360 },
		drag = 7,
		light = 1,
		bright = 10,
		flip = 4,
		fps = 16,
		size = {
			{ 0, 5, 3 },
			{ 0.09, 12.2, 3 },
			{ 0.23, 15.6, 3 },
			{ 0.49, 18.4, 3 },
			{ 1, 20, 3 },
		},
		fade = { { 0, 0 }, { 1, 0 } },
	},
}

-- Layer 2, the rays. Angles step by the golden angle (137.5 degrees) so no two sit together; the black ones fall
-- between white ones. Spin alternates direction and lives are spread across the source's 0.05-0.3 s.
local RAY_SIZE = { { 0, 40 }, { 0.3, 34 }, { 1, 30 } }
local RAY_SQUASH = { { 0, 0 }, { 0.3, 0.64 }, { 0.6, 0.89 }, { 1, 1 } }
local RAY_FADE = { { 0, 0 }, { 1, 1 } }
local RAYS: { Layer } = {
	{
		name = "light ray",
		tex = "rbxassetid://87617291266023",
		count = 0,
		life = { 0.05, 0.3 },
		light = 1,
		bright = 10,
		size = RAY_SIZE,
		squash = RAY_SQUASH,
		fade = RAY_FADE,
		set = {
			{ 0, 500, 0.3 },
			{ 137.5, -420, 0.18 },
			{ 275, 650, 0.26 },
			{ 52.5, -300, 0.12 },
			{ 190, 560, 0.22 },
			{ 327.5, -700, 0.08 },
			{ 105, 380, 0.28 },
			{ 242.5, -480, 0.15 },
			{ 20, 620, 0.2 },
			{ 157.5, -350, 0.1 },
			{ 295, 450, 0.24 },
			{ 72.5, -600, 0.06 },
			{ 210, 330, 0.16 },
			{ 347.5, -520, 0.27 },
		},
	},
	{
		name = "light ray dark",
		tex = "rbxassetid://87617291266023",
		count = 0,
		life = { 0.05, 0.3 },
		color = BLACK,
		light = 0,
		bright = 1,
		z = 1.5, -- just behind the white rays
		size = RAY_SIZE,
		squash = RAY_SQUASH,
		fade = RAY_FADE,
		set = {
			{ 68.75, -460, 0.22 },
			{ 128, 540, 0.14 },
			{ 206.25, -380, 0.25 },
			{ 258, 610, 0.1 },
			{ 312, -500, 0.19 },
			{ 31, 400, 0.12 },
		},
	},
}

-- Layer 3, the BURSTS (replaced the crescents, 2026-11-25: "i want it to look more like an explosion. it might be a
-- good idea to replace the cescent circle vfx with a flipbook that looks like a burst"). From a board of 12 library
-- flipbooks (study/vfx_places/hit_burst_board/burst_board.jpg) the owner said "combine a, c, d":
--   A  Euphoric pack Anime.Punch-01 "Hit1" (4x4): a starburst that opens into a ragged ring, square to the punch
--      (the source: VelocityPerpendicular, 0.5 s, 0.44 -> 3.3, fading in then out)
--   C  Euphoric pack Anime.Punch-03 "Hit1" (2x2): jagged lightning-like star slashes, square to the punch, a quick
--      0.2 s snap (1.6 -> 3.4, fading out)
--   D  Yona pack Combat-VFX.Hit-01 "Hit" (4x4): a small spiky star impact, 3 stacked facing the camera, very bright,
--      drawn in front (0.45 s, size 4)
-- OneShot flipbooks (all frames over the life), any turn round the punch line. The packs work in real studs at R6
-- size; here sizes are written in the hit's source units (x SCALE, 0.05 at an R6 torso), so x20 of the pack's value
-- is the pack's own size; each is set to open to about 2 torso widths (a burst may go past the torso, owner).
local NEAR_ZERO = { 1, 1 } -- 0.05 studs/s at R6 scale, invisible: only gives VelocityPerpendicular a direction
local BURSTS: { Layer } = {
	{
		name = "Burst A starburst ring",
		tex = "rbxassetid://16937107174",
		count = 1,
		life = { 0.45, 0.45 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 4,
		flip = 4,
		square = true,
		speed = NEAR_ZERO,
		size = { { 0, 9 }, { 1, 45 } }, -- pack 0.44 -> 3.3, about two thirds of it
		fade = { { 0, 1 }, { 0.11, 0 }, { 0.3, 0 }, { 1, 1 } },
	},
	{
		name = "Burst C jagged star",
		tex = "rbxassetid://16937115673",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 4,
		flip = 2,
		square = true,
		speed = NEAR_ZERO,
		size = { { 0, 30 }, { 1, 45 } }, -- pack 1.6 -> 3.4
		fade = { { 0, 0 }, { 1, 1 } },
	},
	{
		name = "Burst D spiky impact",
		tex = "rbxassetid://15442057794",
		count = 3,
		life = { 0.4, 0.4 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 4,
		flip = 4,
		size = { { 0, 35 }, { 1, 38 } }, -- pack 4: a little under half
		fade = { { 0, 1 }, { 0.03, 0 }, { 0.9, 0 }, { 1, 1 } },
	},
}

-- Layer 4, the SPARKLES: D's specks, streak sparks and twinkling stars, sprayed every way and braked hard (drag 7)
-- so they hang round the hit; the specks drift and spin for 1-2 s. Values from slash blue's explosion, in white,
-- plus 8 BLACK streak sparks mixed in (the v12 rule). The source sprays them in every direction at random speeds:
-- kept, since the point is an even spray (owner: random is fine with intent).
local SPARKLES: { Layer } = {
	{
		name = "Spec38", -- streak sparks: thin, stretched along their flight, snapping out then shrinking
		tex = "rbxassetid://16879836402",
		count = 30,
		life = { 0.2, 0.5 },
		speed = { 150, 250 },
		spread = 180,
		drag = 7,
		rot = { 90, 90 },
		orient = Enum.ParticleOrientation.VelocityParallel,
		light = 1,
		bright = 10,
		squash = { { 0, 2 }, { 1, 0.19 } },
		size = { { 0, 0 }, { 0.2, 7.37, 2.38 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "Spec38 dark",
		tex = "rbxassetid://16879836402",
		count = 8,
		life = { 0.2, 0.5 },
		speed = { 150, 250 },
		spread = 180,
		drag = 7,
		rot = { 90, 90 },
		orient = Enum.ParticleOrientation.VelocityParallel,
		color = BLACK,
		light = 0,
		bright = 1,
		z = 3.5,
		squash = { { 0, 2 }, { 1, 0.19 } },
		size = { { 0, 0 }, { 0.2, 7.37, 2.38 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "OffCentered Spec 17", -- small specks that spin off-centre and drift
		tex = "rbxassetid://13887114225",
		count = 50,
		life = { 1, 2 },
		speed = { 100, 250 },
		spread = 180,
		drag = 7,
		rot = { 0, 360 },
		rotspd = { 200, 600 },
		light = 1,
		bright = 10,
		size = { { 0, 0 }, { 0.15, 1, 1 }, { 0.6, 1.39, 0.5 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "Spec7", -- 8x8 flipbook specks
		tex = "rbxassetid://16879578139",
		count = 15,
		life = { 1, 2 },
		speed = { 100, 250 },
		spread = 180,
		drag = 7,
		rot = { 0, 360 },
		rotspd = { -300, 300 },
		light = 1,
		bright = 5,
		flip = 8,
		fps = 64,
		size = { { 0, 1.5, 1.5 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
	},
	{
		name = "Bright Chromatic 7 Prong Star", -- stars that twinkle: size pulses 10 -> 0 -> 9.6 -> 0 -> 5.8 -> 0 -> 4
		tex = "rbxassetid://118962778719886",
		count = 10,
		life = { 0.5, 1 },
		speed = { 50, 150 },
		spread = 180,
		drag = 5,
		light = 1,
		bright = 10,
		size = {
			{ 0, 0 },
			{ 0.1, 10 },
			{ 0.27, 0 },
			{ 0.41, 9.62 },
			{ 0.54, 0 },
			{ 0.66, 5.81 },
			{ 0.75, 0 },
			{ 0.84, 4.06 },
			{ 1, 0 },
		},
		fade = { { 0, 0 }, { 1, 0 } },
	},
}

-- Layer 5, the SMOKE (layer 4 approved 2026-11-25: "Good, next layer"). D's four smoke emitters, recoloured to greys
-- (mono): dull, not glowing (LightEmission 0-0.5, Brightness 1), so it sits behind the bright layers (ZOffset 1-1.5).
--   Low res gray smoke         20 puffs flung out and braked, stretched along their flight, fading out (0.3-0.7 s)
--   Fading Smoke Hole          20 faint puffs growing 5 -> 20 that open holes as they go (0.3-1.5 s)
--   Low Res Chromatic Smoke 2  15 faint puffs growing 5 -> 30 (0.5-2 s), white here
--   smoke-like swirl           5 big dark swirls growing to 60, half see-through, turning slowly (0.3-1 s)
local DARK_GREY = Color3.fromRGB(40, 40, 40)
local MID_GREY = Color3.fromRGB(120, 120, 120)
local LIGHT_GREY = Color3.fromRGB(200, 200, 200)
local SMOKE: { Layer } = {
	{
		name = "Low res gray smoke",
		tex = "rbxassetid://12356442287",
		count = 20,
		life = { 0.3, 0.7 },
		speed = { 0, 250 },
		spread = 180,
		drag = 7,
		rot = { -90, -90 },
		orient = Enum.ParticleOrientation.VelocityParallel,
		color = MID_GREY,
		light = 0.5,
		bright = 1,
		z = 1.5,
		flip = 4,
		fps = 16,
		size = { { 0, 10 }, { 1, 10 } },
		fade = { { 0, 0 }, { 1, 1 } },
	},
	{
		name = "Fading Smoke Hole",
		tex = "rbxassetid://18326864825",
		count = 20,
		life = { 0.3, 1.5 },
		speed = { 0, 250 },
		spread = 180,
		drag = 7,
		rot = { -90, -90 },
		color = LIGHT_GREY,
		light = 0,
		bright = 1,
		z = 1.5,
		flip = 4,
		fps = 16,
		size = {
			{ 0, 5, 2 },
			{ 0.09, 12.2, 2 },
			{ 0.23, 15.6, 2 },
			{ 0.49, 18.4, 2 },
			{ 1, 20, 2 },
		},
		fade = { { 0, 1 }, { 0.25, 0.74 }, { 1, 1 } },
	},
	{
		name = "Low Res Chromatic Smoke 2",
		tex = "rbxassetid://80300446146363",
		count = 15,
		life = { 0.5, 2 },
		speed = { 100, 200 },
		spread = 180,
		drag = 7,
		rot = { 0, 360 },
		rotspd = { -20, 20 },
		light = 1,
		bright = 1,
		z = 1.5,
		size = {
			{ 0, 5, 5 },
			{ 0.14, 13, 5 },
			{ 0.32, 20, 5 },
			{ 0.54, 25.5, 5 },
			{ 0.8, 28.9, 5 },
			{ 1, 30, 5 },
		},
		fade = { { 0, 1 }, { 0.13, 0.73 }, { 1, 1 } },
	},
	{
		name = "smoke-like swirl",
		tex = "rbxassetid://14475273913",
		count = 5,
		life = { 0.3, 1 },
		rot = { 0, 360 },
		rotspd = { -100, 0 },
		color = DARK_GREY,
		light = 0,
		bright = 1,
		z = 1,
		size = {
			{ 0, 0, 10 },
			{ 0.05, 23.5, 10 },
			{ 0.18, 38.4, 10 },
			{ 0.36, 48.8, 10 },
			{ 0.63, 56.6, 10 },
			{ 1, 60, 10 },
		},
		fade = { { 0, 0.51 }, { 1, 1 } },
	},
}

-- BURST (owner, 2026-11-25, on layers 4+5: "the smoke and the sparkles should be more of a burst, right now they kinda
-- jusst sit there on the torso like an aura or something. i want it to be like an explosive impact"). Scaled to the
-- torso their speeds were 5-12 studs/s, and with drag 7 they barely left the body. Now the sparkles fly 6x and the
-- smoke 4x faster (R6: sparkles 30-75 studs/s, smoke 20-50), still braked by drag so they shoot out a few torsos
-- and hang there; smoke that started at speed 0 now starts at 80 so none of it sits on the body.
-- CONFINED (owner, next: "i want the explosion to be confined to the torso, the vfx as a whole should be relative to
-- the torso"). Same fast start, but drag 20 instead of 7 stops them quickly: a particle travels about speed / drag,
-- so at R6 the sparks stop 1.5-3.8 studs out and the smoke 1-2.5 (about 1-2 torsos), and that distance still scales
-- with the torso.
-- WITHIN THE TORSO (owner, next: "its still too big, it reaches past the entire body instead of the torso"). Throws
-- cut so nothing travels past the torso's edge: at R6 the sparks stop 0.75-1.25 studs out (burst 2) and the smoke
-- 0.3-0.9 (burst 1.5); the smoke puffs, which drew 1-6 studs wide on their own, are halved (grow 0.5).
local CONFINE_DRAG = 20
for _, l in SPARKLES do
	l.burst = 2
	l.drag = CONFINE_DRAG
end
for _, l in SMOKE do
	l.burst = 1.5
	l.grow = 0.5
	l.drag = CONFINE_DRAG
	local sp = l.speed
	if sp and sp[1] == 0 then
		l.speed = { 80, sp[2] }
	end
end

-- Layer 6, the SHOCKWAVE CIRCLES (owner picked "Shockwave circles" over flares and butterflies, 2026-11-25). Only
-- two, white, no dark copies (owner rules: no nested two-colour rings, "cheap"; no ring rows, "lazer"); facing the
-- camera and drawn in front; sized to open to about the torso's width (grow), not D's 60-stud blast:
--   Wavy Chromatic Circle Smoke 4x4  a smoky wavy ring, 0.5 s, fading out; opens to ~2.4 studs across
--   Flower Shockwave                 a petal-edged ring, 0.3 s, solid; opens to ~2.4 studs across
-- v2 (owner: "cant see them"): at 2.4 studs they sat inside the ~5-stud core flash playing at the same moment. Now
-- they start 0.06 s after contact (as the flash dies), open to ~4 studs (just past the torso, around the burst),
-- draw on top of everything (ZOffset 5) and glow less (Brightness 3) so they read as shapes, not white-out.
local CIRCLES: { Layer } = {
	{
		name = "Wavy Chromatic Circle Smoke 4x4",
		tex = "rbxassetid://77629463247168",
		count = 1,
		life = { 0.5, 0.5 },
		light = 1,
		bright = 3,
		z = 5,
		delay = 0.06,
		flip = 4,
		fps = 16,
		grow = 0.65,
		size = {
			{ 0, 0 },
			{ 0.05, 10.6 },
			{ 0.16, 25.4 },
			{ 0.3, 38.2 },
			{ 0.53, 51 },
			{ 0.79, 58 },
			{ 1, 60 },
		},
		fade = { { 0, 0 }, { 1, 1 } },
	},
	-- "Flower Shockwave" (79338909305152) removed: owner, once it showed, "lets remove the petal".
}

-- Layer 3b, the BURSTING PARTICLES (owner, 2026-11-25, with the bursts: "alongside adding some bursting particles").
-- From a board of 16 library particles that fly out of their source explosions
-- (study/vfx_places/hit_burst_board/particle_board.jpg) the owner picked "1, 3 and 11":
--   1  Yona Hit-01 "Sparks" (4x4 four-point star sparks; the source pops them in place): here thrown out every way
--      and braked, so star sparks twinkle out round the hit
--   3  cyncxx FinalExplosion fast streak (jagged lightning-like streak, VelocityParallel, 845 studs/s, 0.03-0.12 s,
--      shrinking 33.8 -> 0 while it thins, Squash 1.77 -> 3): kept, a short violent spray of jagged streaks
--   11 cyncxx FinalExplosion flying puff (4x4 smoke clouds that burst and break apart, 130-300 studs/s, spinning,
--      growing 5 -> 60): here white (the source is a faint black at 0.1 TimeScale), smaller, braked, plus 2 dark
--      ones mixed in (the v12 black-highlight rule)
-- All thrown in every direction (an explosion), braked hard so they stop about a torso or two out, all inside
-- HIT_END. Sizes in the hit's source units (x SCALE).
local BURST_BITS: { Layer } = {
	{
		name = "Bits 1 star sparks",
		tex = "rbxassetid://10198439352",
		count = 12,
		life = { 0.2, 0.35 },
		speed = { 150, 300 },
		spread = 180,
		drag = 8,
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 3,
		flip = 4,
		size = { { 0, 5 }, { 0.38, 14 }, { 1, 10 } },
		fade = { { 0, 1 }, { 0.15, 0 }, { 0.75, 0 }, { 1, 1 } },
	},
	{
		name = "Bits 3 jagged streaks",
		tex = "rbxassetid://18244480012",
		count = 10,
		life = { 0.08, 0.18 },
		speed = { 500, 800 },
		spread = 180,
		drag = 10,
		rot = { 90, 90 },
		orient = Enum.ParticleOrientation.VelocityParallel,
		light = 1,
		bright = 10,
		z = 3,
		squash = { { 0, 1.77 }, { 1, 3 } },
		size = { { 0, 30, 6 }, { 0.28, 13, 5 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 1 } },
	},
	{
		name = "Bits 11 flying puffs",
		tex = "rbxassetid://18875476200",
		count = 8,
		life = { 0.32, 0.5 },
		speed = { 130, 300 },
		spread = 180,
		drag = 6,
		rot = { -180, 180 },
		rotspd = { -65, 65 },
		light = 1,
		bright = 3,
		z = 2,
		flip = 4,
		size = { { 0, 2 }, { 1, 24, 8 } },
		fade = { { 0, 0.15 }, { 0.6, 0.35 }, { 1, 1 } },
	},
	{
		name = "Bits 11 flying puffs dark",
		tex = "rbxassetid://18875476200",
		count = 2,
		life = { 0.32, 0.5 },
		speed = { 130, 300 },
		spread = 180,
		drag = 6,
		rot = { -180, 180 },
		rotspd = { -65, 65 },
		color = BLACK,
		light = 0,
		bright = 1,
		z = 1.5,
		flip = 4,
		size = { { 0, 2 }, { 1, 24, 8 } },
		fade = { { 0, 0.3 }, { 0.6, 0.5 }, { 1, 1 } },
	},
}

local LAYERS: { { Layer } } = { CORE, RAYS, BURSTS, BURST_BITS, SPARKLES, SMOKE, CIRCLES }
PaleTints.forLayers(LAYERS, 3) -- starts on a different tint from the swing

local function numberSeq(points: { { number } }, scale: number): NumberSequence
	local keys = {}
	for _, p in points do
		table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2] * scale, (p[3] or 0) * scale))
	end
	return NumberSequence.new(keys)
end

local function makeEmitter(at: Attachment, l: Layer): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = l.name
	e.Texture = l.tex
	e.Enabled = false
	e.Rate = 0
	local colour = l.color or WHITE
	e.Color = ColorSequence.new(if l.tint then PaleTints.apply(colour, l.tint) else colour)
	if l.squash then
		e.Squash = numberSeq(l.squash, 1)
	end
	e.LightEmission = l.light
	e.Brightness = l.bright
	-- Capped at 2.5 (still in front of the torso): a bigger ZOffset can push a particle past a nearby camera.
	e.ZOffset = math.min(l.z or 2, 2.5)
	e.Lifetime = NumberRange.new(math.min(l.life[1], HIT_END), math.min(l.life[2], HIT_END))
	local sp = l.speed or { 0, 0 }
	local burst = l.burst or 1
	e.Speed = NumberRange.new(sp[1] * SCALE * burst, sp[2] * SCALE * burst)
	local spread = l.spread or 0
	e.SpreadAngle = Vector2.new(spread, spread)
	local rot = l.rot or { 0, 0 }
	e.Rotation = NumberRange.new(rot[1], rot[2])
	local spin = l.rotspd or { 0, 0 }
	e.RotSpeed = NumberRange.new(spin[1], spin[2])
	e.Drag = l.drag or 0
	e.Orientation = l.orient
		or if l.square
			then Enum.ParticleOrientation.VelocityPerpendicular
			else Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = Enum.NormalId.Top
	e.Size = numberSeq(l.size, SCALE * (l.grow or 1))
	e.Transparency = numberSeq(l.fade, 1)
	if l.flip then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom
		e.FlipbookSizeX = l.flip
		e.FlipbookSizeY = l.flip
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		e.FlipbookFramerate = NumberRange.new(l.fps or 16)
	end
	e.Parent = at
	return e
end

local holder: Folder? = nil
local function folder(): Folder
	local f = holder
	if f and f.Parent then
		return f
	end
	local made = Instance.new("Folder")
	made.Name = "StudyPunchHit"
	made.Parent = Workspace
	holder = made
	return made
end

--- A landed punch at `position`, the target sent along `direction` (flat). `torsoHeight` is the victim's torso
--- height in studs (R6: 2); every size and speed scales with it. Plays every layer once.
---
--- `follow` (the victim's torso): the whole effect rides on it (owner, 2026-11-25: "the entire vfx should be welded
--- to the victim's torso, so that it follows him when he gets knocked back"). The emitters sit on attachments in
--- the torso, turned along the hit as it was at contact, with LockedToPart so their particles move with the body.
--- Without `follow` it plays at a fixed spot in the world.
function PunchHit.play(
	position: Vector3,
	direction: Vector3,
	torsoHeight: number?,
	follow: BasePart?
)
	SCALE = PER_TORSO * (torsoHeight or DEFAULT_TORSO)
	local way = Vector3.new(direction.X, 0, direction.Z)
	if way.Magnitude < 1e-3 then
		way = Vector3.new(0, 0, -1)
	end
	local facing = CFrame.lookAt(position, position + way.Unit)
	local host: BasePart
	local cleanup: Instance
	local base: CFrame
	if follow and follow.Parent then
		host = follow
		base = follow.CFrame:ToObjectSpace(facing)
	else
		local part = Instance.new("Part")
		part.Name = "Hit"
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Transparency = 1
		part.Size = Vector3.new(0.2, 0.2, 0.2)
		part.CFrame = facing
		part.Parent = folder()
		host = part
		base = CFrame.identity
	end
	local at = Instance.new("Attachment")
	at.Name = "PunchHit"
	at.CFrame = base
	-- Its up points along the hit (the attachment looks along it): square layers lie flat across the punch line.
	local across = Instance.new("Attachment")
	across.Name = "PunchHitAcross"
	across.CFrame = base * CFrame.Angles(-math.pi / 2, 0, 0)
	local emitters = {}
	for _, layer in LAYERS do
		for _, l in layer do
			local e = makeEmitter(if l.square then across else at, l)
			e.LockedToPart = follow ~= nil
			table.insert(emitters, { e = e, l = l })
		end
	end
	at.Parent = host
	across.Parent = host
	cleanup = if host == follow then at else host
	if host == follow then
		Debris:AddItem(across, LIFE + 0.2)
	end
	for _, pair in emitters do
		local e, l = pair.e, pair.l
		local set = l.set
		if set then
			for _, one in set do
				e.Rotation = NumberRange.new(one[1])
				e.RotSpeed = NumberRange.new(one[2])
				e.Lifetime = NumberRange.new(one[3])
				e:Emit(1)
			end
		elseif l.delay then
			local count = l.count
			task.delay(l.delay, function()
				if e.Parent then
					e:Emit(count)
				end
			end)
		else
			e:Emit(l.count)
		end
	end
	Debris:AddItem(cleanup, LIFE + 0.2)
end

--- Loads every texture ahead of the first hit.
function PunchHit.preload()
	local ids = {}
	for _, layer in LAYERS do
		for _, l in layer do
			table.insert(ids, l.tex)
		end
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, ids)
	end)
end

return PunchHit
