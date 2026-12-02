--!strict
-- PunchSwing v1 - the punch's SWING, rebuilt from the library (2026-11-25; the old wind-cone swing in PunchWind is
-- switched off while this is built, one layer at a time, each approved in play: owner rule).
--
-- The owner picked look C from a board of six recorded swing moments: the slash in the open-source "slash blue"
-- place (vault: 63 VFX Creation/Pro Slash Ability Dissected - Slash Blue Place, Every Piece Measured), at 0.52 s: a
-- horizontal white-hot streak with a starburst at its front. Palette: their pick "6, mono", so every source colour
-- is turned into its grey (luminance), as the board's mono row did. Values were read out of that place's
-- ReplicatedStorage.VFX.slash (2026-11-25).
--
-- How the source is built: one Part at the puncher's root, turned to face back along the swing; ~10 slash
-- textures on one attachment, each ONE particle with Speed 0, Orientation VelocityPerpendicular and emission
-- straight up, so they lie FLAT, parallel to the floor, at body height, each at its own set rotation, glow and
-- depth (dark ones behind). Sizes are scaled from the PUNCHER's torso (owner rule for the hit: sizes relative to the
-- torso), chosen so the streak reaches about from the body to a target in front (~5-6 studs), not the source's
-- 45-stud sweep.
--
-- Layer 1, the SLASH STACK (the streak itself): Slash31, Slash18, Shaded Slash 33/43 (x2, dark), Smokey Slash 1,
-- Slash18 x5 (dark, behind), slash glow (0.05 s flash), Slash9 x5 (fades in late), Water Slash 31 (dark), Slash28 x3.

local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local PaleTints = require(script.Parent.PaleTints)

local PunchSwing = {}

-- A particle draws about twice its Size. v1 used 0.065 per stud of torso height and centred the stack on the
-- puncher's root: frozen in play it was a small faint arc mostly INSIDE the body (the hit crescents' lesson again).
-- v2: 0.1 per stud (R6: 0.2), the stack moved AHEAD of the body toward the fist (AHEAD torso heights) and drawn in
-- front (DEPTH added to every layer's ZOffset).
-- v3, SIZED FROM THE PALM (owner, 2026-11-25: "the vfx needs to be scaled down as it looks more like a magical spell
-- or something rather than a punch. the vfx needs to be relative to the palm of the roblox arm"). The whole swing
-- now plays AT THE PUNCHING HAND (the bottom end of the Right Arm, at the release) and every size is PER_PALM x the
-- arm's width (R6: 1 stud), so at R6 it is about a third of v2 (0.07 against 0.2): the winds ~1-3.4 studs drawn, the
-- tip starburst 1.3-2.5. DEPTH keeps it drawn in front of the arm.
local PER_PALM = 0.09 -- was 0.07; "maybe we should make the other vfx a little bigger too?" (with a thinner trail)
local RETRACT = 0.15 -- studs the fist must come back from its furthest reach before the swing lets go of it
local DEPTH = 1 -- was 7: ZOffset pushes a particle that many studs TOWARD the camera; at 7 (+ up to 10 per layer)
-- it went PAST a camera in front of the puncher (fist ~6-9 studs away) and nothing showed ("when i look at it in
-- front then i see almost no vfx"). Every swing particle is now capped at Z_MAX.
local Z_MAX = 3
-- Behind the puncher (see play()): below a camera "facing" of BEHIND_FROM (cosine between camera direction and the
-- punch; -0.35 is about 110 degrees round from the front) the lift fades out over BEHIND_BLEND, down to BEHIND_Z.
local BEHIND_FROM = -0.35
local BEHIND_BLEND = 0.35
local BEHIND_Z = -2
-- The front starburst (layer 4): this far ahead of the palm (x arm width: 0.5 stud at R6), sizes x TIP_GROW.
local TIP = 0.5
-- 1.7 restores the starburst's pre-palm size (0.2 x 0.6 = 0.12 of the source, here 0.07 x 1.7): the owner, on the
-- palm-sized swing, "the ring, sparkles, and smoke are good but the burst at the end is too small, the horizontal
-- shine thing" (was 0.6, i.e. 0.042).
-- Then 1.1 (owner: "maybe you should also thin out the startburst too, i think the previous thinness was good, it
-- was just too long"): back to the source's thinness (TIP_SQUASH 1) and about two thirds of the 1.7 length.
local TIP_GROW = 1.1
-- The starburst's squash ramps (flares and rays run -1 -> +2 in the source, ending as thin lines) are scaled by
-- TIP_SQUASH: owner, "it should be less flattened, or like it shouldnt thin out as much".
local TIP_SQUASH = 1 -- was 0.4 for one round ("less flattened"), then back to 1 (see TIP_GROW)
local DEFAULT_PALM = 1
local SCALE = PER_PALM * DEFAULT_PALM
-- ALL TOGETHER (owner, 2026-11-25: "all the particles should dissappear together, like some of the sparks and glows
-- dissappear after the main vfx making it look kinda sloppy"): every swing particle's lifetime is capped here, so
-- the lingering specks, smoke and winds (up to 2 s in the source) end with the burst. Each keeps its own fade curve.
local SWING_END = 0.5
local LIFE = 0.9

type Layer = {
	name: string,
	tex: string,
	count: number,
	life: { number },
	rot: { number },
	rotspd: { number }?,
	light: number,
	bright: number,
	z: number,
	face: Enum.NormalId?, -- emission direction (Top = flat facing up, Bottom = flat facing down)
	spread: number?, -- degrees the flat plane may tilt off level (the winds: 15)
	-- SPRAY layers (sparkles, smoke): emitted from the swing's flat box (the part, sized from the source's
	-- 22.5 x 4.5 x 22.5 part) instead of its centre, flying at `speed` (source studs/s, scaled) and braked by `drag`.
	spray: boolean?,
	speed: { number }?,
	drag: number?,
	orient: Enum.ParticleOrientation?,
	spreadXY: { number }?,
	-- TIP layers (the front starburst): on an attachment at the streak's front tip, sized by TIP_GROW on top of the
	-- swing's scale, with a Squash curve ({ time, squash }) instead of one value.
	tip: boolean?,
	squashKeys: { { number } }?,
	grow: number?, -- extra size multiplier for this layer only
	onFist: boolean?, -- emitted from an attachment on the hand itself: stays on the fist even after the swing lets go
	-- RING layers: one particle from each of `ring` points spaced evenly round the punch line at `radius` x the palm
	-- width, all aimed exactly forward (spread 0), so the streaks run PARALLEL like a tube of wind.
	ring: number?,
	radius: number?,
	ringZ: number?, -- how far ahead of the palm the ring sits, x the palm width (default TIP)
	splay: number?, -- degrees each ring point's aim leans OUT from the punch line (0 = parallel)
	flip: number?,
	fps: number?,
	squash: number?,
	size: { { number } }, -- { time, size, envelope }, source studs
	fade: { { number } },
	colour: { { any } }, -- { time, hex } from the source; turned grey here
	tint: Color3?, -- pale tint multiplied over the grey (PaleTints, handed out in turn)
}

-- Source colour -> its grey (Rec. 601 luminance), as the board's mono row did.
local function grey(hex: string): Color3
	local c = Color3.fromHex(hex)
	local y = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
	return Color3.new(y, y, y)
end

local SLASHES: { Layer } = {
	{
		name = "Slash31",
		tex = "rbxassetid://91842381194398",
		count = 1,
		life = { 0.3, 0.3 },
		rot = { 45, 45 },
		light = 1,
		bright = 10,
		z = 10,
		flip = 4,
		squash = -0.06,
		size = { { 0, 13.5 }, { 1, 13.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "b879ff" }, { 1, "b879ff" } },
	},
	{
		name = "Slash18",
		tex = "rbxassetid://17069553571",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { -45, -45 },
		rotspd = { -200, -200 },
		light = 1,
		bright = 5,
		z = 5,
		flip = 4,
		squash = -0.06,
		size = { { 0, 13.5 }, { 1, 13.5 } },
		fade = { { 0, 0 }, { 0.46, 0 }, { 1, 1 } },
		colour = { { 0, "937dff" }, { 1, "937dff" } },
	},
	{
		name = "Shaded Slash 43",
		tex = "rbxassetid://136470222168949",
		count = 2, -- the source has two identical ones
		life = { 0.3, 0.3 },
		rot = { -85, -85 },
		light = 0,
		bright = 2.5,
		z = 5,
		flip = 4,
		squash = 0.06,
		size = { { 0, 15 }, { 1, 15 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "000000" }, { 0.55, "28007d" }, { 1, "5500ff" } },
	},
	{
		name = "Shaded Slash 33",
		tex = "rbxassetid://95407544631692",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 45, 45 },
		rotspd = { -200, -200 },
		light = 1,
		bright = 5,
		z = 5,
		flip = 4,
		squash = -0.06,
		size = { { 0, 15 }, { 1, 15 } },
		fade = { { 0, 0 }, { 0.46, 0 }, { 1, 1 } },
		colour = { { 0, "628cff" }, { 1, "628cff" } },
	},
	{
		name = "Smokey Slash 1",
		tex = "rbxassetid://115519129367487",
		count = 1,
		life = { 0.3, 0.3 },
		rot = { 140, 140 },
		rotspd = { -360, -360 },
		light = 1,
		bright = 10,
		z = 5,
		flip = 4,
		squash = 0.3,
		size = { { 0, 22.5 }, { 1, 22.5 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "5d2cff" }, { 1, "5d2cff" } },
	},
	{
		name = "Slash18 dark",
		tex = "rbxassetid://17069553571",
		count = 5,
		life = { 0.2, 0.3 },
		rot = { -150, -60 },
		light = 0,
		bright = 1,
		z = -2,
		flip = 4,
		squash = 0.06,
		size = {
			{ 0, 7.5, 1.5 },
			{ 0.2, 9.18, 1.5 },
			{ 0.49, 10.93, 1.5 },
			{ 0.73, 11.68, 1.5 },
			{ 1, 12, 1.5 },
		},
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "1f3f55" }, { 1, "321355" } },
	},
	{
		name = "slash glow",
		tex = "rbxassetid://135532382482100",
		count = 1,
		life = { 0.05, 0.05 },
		rot = { -95, -95 },
		light = 1,
		bright = 10,
		z = 5,
		size = { { 0, 13.5 }, { 1, 13.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "ff33d3" }, { 1, "ff33d3" } },
	},
	{
		name = "Slash9",
		tex = "rbxassetid://17069519875",
		count = 5,
		life = { 0.4, 0.4 },
		rot = { -170, -130 },
		rotspd = { 280, 280 },
		light = 0.5,
		bright = 3,
		z = 0,
		face = Enum.NormalId.Bottom,
		flip = 4,
		squash = 0.06,
		size = { { 0, 13.5 }, { 1, 13.5 } },
		fade = { { 0, 1 }, { 0.28, 1 }, { 0.47, 0.39 }, { 1, 1 } }, -- appears late, then fades
		colour = { { 0, "2530ff" }, { 1, "2530ff" } },
	},
	{
		name = "Water Slash 31",
		tex = "rbxassetid://15999331354",
		count = 1,
		life = { 0.3, 0.3 },
		rot = { -85, -85 },
		light = 0,
		bright = 0.5,
		z = -2,
		face = Enum.NormalId.Bottom,
		flip = 4,
		squash = 0.06,
		size = { { 0, 13.5 }, { 1, 13.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "6596ff" }, { 1, "b172ff" } },
	},
	{
		name = "Slash28",
		tex = "rbxassetid://99925185052573",
		count = 3,
		life = { 0.2, 0.4 },
		rot = { 145, 145 },
		light = 1,
		bright = 1,
		z = 5,
		flip = 4,
		squash = 0.06,
		size = {
			{ 0, 12, 1.5 },
			{ 0.2, 13.12, 1.5 },
			{ 0.49, 14.29, 1.5 },
			{ 0.73, 14.79, 1.5 },
			{ 1, 15, 1.5 },
		},
		fade = { { 0, 0 }, { 0.49, 0 }, { 1, 1 } },
		colour = { { 0, "1a3088" }, { 1, "9335ff" } },
	},
}

-- Layer 2, the WINDS (layer 1 approved 2026-11-25: "Good, next layer"). C's six wind emitters: flat like the
-- slashes, tilting up to 15 degrees, spinning fast and growing; mostly see-through (they start 77-100% clear or
-- fade to 84% within a fifth of their life), so they read as air round the streak, not shapes.
local WINDS: { Layer } = {
	{
		name = "Wind56",
		tex = "rbxassetid://90956254243960",
		count = 5,
		life = { 0.2, 0.8 },
		rot = { 160, 200 },
		rotspd = { -270, -270 },
		spread = 15,
		light = 1,
		bright = 1,
		z = 5,
		size = {
			{ 0, 5, 5 },
			{ 0.12, 12.51, 5 },
			{ 0.28, 15.22, 5 },
			{ 0.48, 16.88, 5 },
			{ 0.7, 17.71, 5 },
			{ 1, 18, 5 },
		},
		fade = { { 0, 0 }, { 0.18, 0.84, 0.12 }, { 1, 1 } },
		colour = { { 0, "3d67ff" }, { 1, "3d67ff" } },
	},
	{
		name = "Wind5",
		tex = "rbxassetid://102374151967894",
		count = 5,
		life = { 0.2, 0.8 },
		rot = { 180, 180 },
		rotspd = { -270, -150 },
		light = 1,
		bright = 1,
		z = 5,
		size = {
			{ 0, 5, 3 },
			{ 0.12, 10.78, 3 },
			{ 0.28, 12.86, 3 },
			{ 0.48, 14.14, 3 },
			{ 0.7, 14.78, 3 },
			{ 1, 15, 3 },
		},
		fade = { { 0, 0 }, { 0.18, 0.84, 0.12 }, { 1, 1 } },
		colour = { { 0, "9429ff" }, { 0.2, "4fea1f" }, { 0.37, "3f68db" }, { 1, "93a3ff" } },
	},
	{
		name = "Wind9",
		tex = "rbxassetid://82431051811025",
		count = 3,
		life = { 0.1, 0.3 },
		rot = { 0, 360 },
		rotspd = { -700, -700 },
		spread = 15,
		light = 1,
		bright = 5,
		z = 1,
		size = {
			{ 0, 10.5, 4.5 },
			{ 0.05, 12.97, 4.5 },
			{ 0.14, 14.69, 4.5 },
			{ 0.32, 15.84, 4.5 },
			{ 0.54, 16.3, 4.5 },
			{ 1, 16.5, 4.5 },
		},
		fade = { { 0, 0.78 }, { 1, 1 } },
		colour = { { 0, "7d3cff" }, { 1, "7d3cff" } },
	},
	{
		name = "Wind7",
		tex = "rbxassetid://115178122155246",
		count = 3,
		life = { 0.2, 0.6 },
		rot = { 0, 360 },
		rotspd = { -300, -200 },
		spread = 15,
		light = 1,
		bright = 1,
		z = 1,
		size = { { 0, 10.5, 4.5 }, { 1, 24, 4.5 } },
		fade = { { 0, 1 }, { 0.13, 0.93 }, { 1, 1 } },
		colour = { { 0, "66fff5" }, { 0.48, "f05efa" }, { 1, "7513ff" } },
	},
	{
		name = "Chromatic Water Energy Lens Flare",
		tex = "rbxassetid://88577791598503",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 0, 360 },
		light = 0,
		bright = 1,
		z = 1,
		size = {
			{ 0, 10.5 },
			{ 0.18, 17.45 },
			{ 0.33, 20.1 },
			{ 0.52, 22.1 },
			{ 0.72, 23.39 },
			{ 1, 24 },
		},
		fade = { { 0, 0 }, { 0.23, 0.77 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	{
		name = "Wind2",
		tex = "rbxassetid://82525068951507",
		count = 5,
		life = { 0.2, 0.6 },
		rot = { 0, 360 },
		rotspd = { -500, -200 },
		spread = 15,
		light = 0.5,
		bright = 1,
		z = 0,
		size = {
			{ 0, 0, 7.5 },
			{ 0.16, 5.53, 7.5 },
			{ 0.32, 7.49, 7.5 },
			{ 0.51, 8.9, 7.5 },
			{ 0.72, 9.85, 7.5 },
			{ 1, 10.5, 7.5 },
		},
		fade = { { 0, 0.77, 0.23 }, { 1, 1 } },
		colour = { { 0, "898fff" }, { 1, "898fff" } },
	},
}

-- MORE VISIBLE WINDS (owner, 2026-11-25: "i think the wind should be more visible"). C's winds were dark blues and
-- violets (grey ~0.4 here), Brightness 1, and 77-93% see-through most of their life: they vanished next to the white
-- layers. Now white (each still gets its pale tint), at least WIND_BRIGHT, and every see-through value before the
-- final fade cut to WIND_CLEAR of itself.
local WIND_BRIGHT = 3
local WIND_CLEAR = 0.5
for _, l in WINDS do
	l.colour = { { 0, "ffffff" }, { 1, "ffffff" } }
	l.light = 1
	l.bright = math.max(l.bright, WIND_BRIGHT)
	for _, key in l.fade do
		if key[1] < 1 then
			key[2] *= WIND_CLEAR
		end
	end
end

-- Layer 3, SPARKLES AND SMOKE (layer 2 approved 2026-11-25: "Good, next layer"). C's specks, streak sparks and
-- faint smoke, sprayed out of the swing's flat box through its Front face (the source's direction) in a 30 x 120
-- degree fan, braked (drag 5): at R6 they fly 3-22 studs/s and stop within ~4 studs. C's "butterfly" sprites are
-- left out (as on the hit). Greys/white from the source's violet.
local SPRAY: { Layer } = {
	{
		name = "Spec7",
		tex = "rbxassetid://16879578139",
		count = 15,
		life = { 0.5, 1.5 },
		rot = { 0, 360 },
		rotspd = { -300, 300 },
		light = 1,
		bright = 5,
		z = 5,
		flip = 8,
		fps = 64,
		spray = true,
		speed = { 15, 112.5 },
		drag = 5,
		orient = Enum.ParticleOrientation.FacingCamera,
		face = Enum.NormalId.Front,
		spreadXY = { 30, 120 },
		size = { { 0, 0.56, 0.56 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "866eff" }, { 1, "866eff" } },
	},
	{
		name = "OffCentered Spec 17",
		tex = "rbxassetid://13887114225",
		count = 30,
		life = { 0.2, 2 },
		rot = { 0, 360 },
		rotspd = { -300, 300 },
		light = 1,
		bright = 5,
		z = 5,
		spray = true,
		speed = { 15, 112.5 },
		drag = 5,
		orient = Enum.ParticleOrientation.FacingCamera,
		face = Enum.NormalId.Front,
		spreadXY = { 30, 120 },
		size = { { 0, 0 }, { 0.18, 1.12, 1.12 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "866eff" }, { 1, "866eff" } },
	},
	{
		name = "Spec38",
		tex = "rbxassetid://16879836402",
		count = 15,
		life = { 0.2, 1 },
		rot = { 90, 90 },
		light = 1,
		bright = 5,
		z = 5,
		spray = true,
		speed = { 15, 112.5 },
		drag = 5,
		orient = Enum.ParticleOrientation.VelocityParallel,
		face = Enum.NormalId.Front,
		spreadXY = { 30, 120 },
		size = { { 0, 0 }, { 0.15, 1.5, 1.5 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "866eff" }, { 1, "866eff" } },
	},
	{
		name = "Low Res Chromatic Smoke 2",
		tex = "rbxassetid://80300446146363",
		count = 15,
		life = { 0.2, 1.5 },
		rot = { 0, 360 },
		rotspd = { -50, 50 },
		light = 1,
		bright = 1,
		z = 0,
		spray = true,
		speed = { 15, 45 },
		drag = 5,
		orient = Enum.ParticleOrientation.FacingCamera,
		face = Enum.NormalId.Front,
		spreadXY = { 30, 120 },
		size = {
			{ 0, 7.5, 3 },
			{ 0.16, 11.45, 3 },
			{ 0.32, 12.85, 3 },
			{ 0.51, 13.86, 3 },
			{ 0.72, 14.53, 3 },
			{ 1, 15, 3 },
		},
		fade = { { 0, 1 }, { 0.18, 0.89, 0.11 }, { 1, 1 } },
		colour = { { 0, "866eff" }, { 1, "866eff" } },
	},
}
-- (Spec38's source Squash runs 2 -> 0 over its life; this engine takes one Squash value, so it is left at 0 here.)

-- Layer 4, the FRONT STARBURST (owner picked "Front starburst" over butterflies, 2026-11-25). From slash blue's
-- separate `impact` piece (ReplicatedStorage.VFX.impact, 27 emitters; the source fires it 15 studs ahead): its
-- burst shapes only, its specks and butterflies left out (the swing has its sparkles). On the Tip attachment, sized
-- x TIP_GROW. Flat flashes lie sideways (VelocityParallel/Perpendicular on Left/Right/Top), the rest face the camera.
local L, R, T = Enum.NormalId.Left, Enum.NormalId.Right, Enum.NormalId.Top
local VPAR, VPERP, CAM =
	Enum.ParticleOrientation.VelocityParallel,
	Enum.ParticleOrientation.VelocityPerpendicular,
	Enum.ParticleOrientation.FacingCamera
local GROW15 =
	{ { 0, 0 }, { 0.08, 5.52 }, { 0.27, 9.77 }, { 0.52, 12.65 }, { 0.79, 14.38 }, { 1, 15 } }
local FLIP_SQ =
	{ { 0, -1 }, { 0.08, 0.1 }, { 0.27, 0.95 }, { 0.52, 1.53 }, { 0.79, 1.88 }, { 1, 2 } }
local RAY_SQ = {
	{ 0, -1, 0.2 },
	{ 0.07, -0.44, 0.2 },
	{ 0.27, -0.01, 0.2 },
	{ 0.51, 0.27, 0.2 },
	{ 1, 0.5, 0.2 },
}
local function tipLayer(t: Layer): Layer
	t.tip = true
	return t
end
local BURST: { Layer } = {
	tipLayer({
		name = "Unique Chromatic Star Shine",
		tex = "rbxassetid://99620467780509",
		count = 2,
		life = { 0.1, 0.1 },
		rot = { 0, 0 },
		light = 1,
		bright = 5,
		z = 5,
		orient = VPAR,
		face = L,
		size = { { 0, 20 }, { 0.26, 13.78 }, { 0.57, 8.36 }, { 1, 5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "be73ff" }, { 1, "be73ff" } },
	}),
	tipLayer({
		name = "Fire18",
		tex = "rbxassetid://16846986401",
		count = 2,
		life = { 0.2, 0.5 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 5,
		orient = VPAR,
		face = L,
		flip = 4,
		squashKeys = { { 0, 0 }, { 0.15, 0.27 }, { 0.51, 0.43 }, { 1, 0.5 } },
		size = {
			{ 0, 0, 2 },
			{ 0.06, 5.7, 2 },
			{ 0.25, 10.13, 2 },
			{ 0.51, 12.91, 2 },
			{ 1, 15, 2 },
		},
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "ff4a4a" }, { 0.31, "822eff" }, { 1, "822eff" } },
	}),
	tipLayer({
		name = "Flare134New",
		tex = "rbxassetid://90246218106752",
		count = 2,
		life = { 0.1, 0.1 },
		rot = { 90, 90 },
		light = 1,
		bright = 10,
		z = 10,
		orient = VPAR,
		face = L,
		squashKeys = { { 0, -1 }, { 1, 1 } },
		size = { { 0, 7.5 }, { 0.06, 13.29 }, { 0.24, 17.94 }, { 0.5, 20.85 }, { 1, 22.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "4e57ff" }, { 1, "4e57ff" } },
	}),
	tipLayer({
		name = "Impact76",
		tex = "rbxassetid://15056677063",
		count = 3,
		life = { 0.1, 0.2 },
		rot = { 90, 90 },
		light = 1,
		bright = 1,
		z = 0,
		orient = VPERP,
		face = T,
		spread = 180,
		squash = 0.3,
		size = {
			{ 0, 0, 4.5 },
			{ 0.06, 5.79, 4.5 },
			{ 0.24, 10.44, 4.5 },
			{ 0.5, 13.35, 4.5 },
			{ 1, 15, 4.5 },
		},
		fade = { { 0, 0.44 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	}),
	tipLayer({
		name = "Upwards Shard Impact",
		tex = "rbxassetid://75685094993236",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { -90, -90 },
		light = 0,
		bright = 10,
		z = 0,
		orient = VPAR,
		face = L,
		flip = 2,
		fps = 4,
		squashKeys = {
			{ 0, -2 },
			{ 0.14, -0.73 },
			{ 0.32, 0.4 },
			{ 0.54, 1.28 },
			{ 0.8, 1.83 },
			{ 1, 2 },
		},
		size = GROW15,
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "6d3fad" }, { 1, "6d3fad" } },
	}),
	tipLayer({
		name = "Impact34",
		tex = "rbxassetid://16892294888",
		count = 2,
		life = { 0.2, 0.2 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 10,
		orient = VPAR,
		face = L,
		size = { { 0, 15 }, { 0.26, 8.78 }, { 0.57, 3.36 }, { 0.93, 0.09 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "4e57ff" }, { 1, "4e57ff" } },
	}),
	tipLayer({
		name = "Simple Vignette Lens Circle",
		tex = "rbxassetid://122583135220918",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 0, 360 },
		light = 1,
		bright = 5.8,
		z = 5,
		orient = CAM,
		face = T,
		size = { { 0, 22.5 }, { 1, 22.5 } },
		fade = { { 0, 0.45 }, { 0.33, 0.71 }, { 1, 1 } },
		colour = { { 0, "ff3c80" }, { 1, "4596ff" } },
	}),
	tipLayer({
		name = "light ray R",
		tex = "rbxassetid://87617291266023",
		count = 2,
		life = { 0.1, 0.1 },
		rot = { 90, 90 },
		light = 1,
		bright = 1,
		z = 5,
		orient = VPAR,
		face = R,
		squashKeys = RAY_SQ,
		size = { { 0, 22.5 }, { 1, 22.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "4e57ff" }, { 1, "4e57ff" } },
	}),
	tipLayer({
		name = "Simple Vignette Lens Circle flat",
		tex = "rbxassetid://122583135220918",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 90, 90 },
		light = 1,
		bright = 5.8,
		z = 10,
		orient = VPAR,
		face = L,
		squashKeys = { { 0, 0.5 }, { 0.26, 1.12 }, { 0.57, 1.66 }, { 1, 2 } },
		size = { { 0, 15 }, { 1, 15 } },
		fade = { { 0, 0.45 }, { 0.33, 0.71 }, { 1, 1 } },
		colour = { { 0, "ff3c80" }, { 1, "4596ff" } },
	}),
	tipLayer({
		name = "Strange Overlay Shards",
		tex = "rbxassetid://16015157826",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { -90, -90 },
		light = 0,
		bright = 1,
		z = 2,
		orient = VPAR,
		face = L,
		flip = 4,
		squashKeys = FLIP_SQ,
		size = GROW15,
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "1a0a34" }, { 1, "1a0a34" } },
	}),
	tipLayer({
		name = "light ray L",
		tex = "rbxassetid://87617291266023",
		count = 2,
		life = { 0.1, 0.1 },
		rot = { 90, 90 },
		light = 1,
		bright = 1,
		z = 5,
		orient = VPAR,
		face = L,
		squashKeys = RAY_SQ,
		size = { { 0, 22.5 }, { 1, 22.5 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "4e57ff" }, { 1, "4e57ff" } },
	}),
	tipLayer({
		name = "Impact346",
		tex = "rbxassetid://15264848485",
		count = 2,
		life = { 0.1, 0.1 },
		rot = { 0, 360 },
		light = 1,
		bright = 1,
		z = 5,
		orient = CAM,
		face = T,
		size = {
			{ 0, 0, 3 },
			{ 0.06, 11.58, 3 },
			{ 0.24, 20.87, 3 },
			{ 0.5, 26.69, 3 },
			{ 1, 30, 3 },
		},
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "8d30ff" }, { 1, "8d30ff" } },
	}),
	tipLayer({
		name = "Noise Shard Impact",
		tex = "rbxassetid://127261152401550",
		count = 1,
		life = { 0.5, 0.5 },
		rot = { 90, 90 },
		light = 1,
		bright = 20,
		z = 5,
		orient = VPAR,
		face = L,
		flip = 4,
		size = GROW15,
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "ff0000" }, { 0.48, "6b26ff" }, { 1, "be73ff" } },
	}),
	tipLayer({
		name = "Impact542",
		tex = "rbxassetid://13051695094",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 0, 0 },
		light = 1,
		bright = 3,
		z = 5,
		orient = VPAR,
		face = L,
		squash = -1,
		size = {
			{ 0, 0 },
			{ 0.07, 5.57 },
			{ 0.27, 9.86 },
			{ 0.51, 12.71 },
			{ 0.79, 14.39 },
			{ 1, 15 },
		},
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "a95eff" }, { 1, "a95eff" } },
	}),
	tipLayer({
		name = "Noise Shard Impact 2",
		tex = "rbxassetid://127261152401550",
		count = 1,
		life = { 0.5, 0.5 },
		rot = { 90, 90 },
		light = 1,
		bright = 20,
		z = 5,
		orient = VPAR,
		face = L,
		flip = 4,
		squashKeys = {
			{ 0, -1 },
			{ 0.14, -0.05 },
			{ 0.32, 0.8 },
			{ 0.54, 1.46 },
			{ 0.8, 1.87 },
			{ 1, 2 },
		},
		size = GROW15,
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "ff0000" }, { 0.48, "6b26ff" }, { 1, "be73ff" } },
	}),
	tipLayer({
		name = "Chromatic Heat Haze Lens Flare",
		tex = "rbxassetid://81904109714928",
		count = 2,
		life = { 0.05, 0.05 },
		rot = { 0, 360 },
		light = 0.5,
		bright = 1,
		z = 10,
		orient = CAM,
		face = T,
		size = { { 0, 12 }, { 1, 12 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	}),
	tipLayer({
		name = "Blurry Impact",
		tex = "rbxassetid://112363783718281",
		count = 2,
		life = { 0.25, 0.25 },
		rot = { 0, 360 },
		light = 0.5,
		bright = 1,
		z = 10,
		orient = CAM,
		face = T,
		flip = 4,
		size = {
			{ 0, 7.5, 3 },
			{ 0.24, 14.17, 3 },
			{ 0.38, 17.2, 3 },
			{ 0.55, 19.7, 3 },
			{ 0.73, 21.43, 3 },
			{ 1, 22.5, 3 },
		},
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "704cff" }, { 1, "704cff" } },
	}),
}

-- RESHAPED ALONG THE ARM (owner, 2026-11-25, after four approved layers: "this is good for practice but this
-- current thing reads more like a slash than a punch"; picked "Reshape along the arm"). Look C is a sword sweep:
-- flat crescents lying in the floor plane round the body. For a punch the same textures and settings are turned to
-- the punch line: the slashes stand along it and point forward from the fist (VelocityParallel on the forward
-- face: a jet), the winds become rings square to the punch round the arm (VelocityPerpendicular on the forward
-- face; the hit's approved crescents face the same way), the sparkles spray forward in a narrower cone. The
-- turned part's Back face is the puncher's forward.
local FORWARD = Enum.NormalId.Back
local THRUST_ROT = 90 -- turns each slash texture so its long side runs along the punch (checked frozen in play)
for _, l in SLASHES do
	l.orient = VPAR
	l.face = FORWARD
	l.rot = { THRUST_ROT, THRUST_ROT }
	l.rotspd = nil
	l.spread = 0
end
for _, l in WINDS do
	l.orient = VPERP
	l.face = FORWARD
end
for _, l in SPRAY do
	l.face = FORWARD
	l.spreadXY = { 25, 25 }
end

-- The slash stack is OFF (owner, 2026-11-25: asked about "the black and white crescent things", then picked "The
-- swing's slashes"). Kept above in case it comes back.
-- Layer 5, the FIST BURST (owner, 2026-11-25: "the vfx is hard to see and can only be seen at like a 3/4 angle ...
-- the center burst on the fist needs to be more, its a little dim right now ... combine a few particles that will be
-- either bursting in random directions, or more camera facing bursts to add onto the ones that can only be seen in
-- specific angles"). The other layers are flat shapes aimed along the punch and go edge-on from the side or behind;
-- these FACE THE CAMERA or fly every way, so they read from any angle. Textures and curves from the hit's core
-- (slash blue's explosion), white, bright, on the fist (the part's centre), sized by `grow` on the palm scale.
local FIST_BURST: { Layer } = {
	{
		name = "Flare134New", -- one-frame white-out flash on the fist
		tex = "rbxassetid://90246218106752",
		count = 1,
		life = { 0.06, 0.06 },
		rot = { 0, 0 },
		light = 1,
		bright = 10,
		z = 6,
		orient = CAM,
		grow = 0.55, -- was 0.35: "i want more of a core burst on the fist"
		size = { { 0, 50 }, { 1, 50 } },
		fade = { { 0, 0 }, { 1, 0.3 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	{
		name = "Impact216", -- an impact burst growing out and fading
		tex = "rbxassetid://15846281508",
		count = 1,
		life = { 0.2, 0.2 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 5,
		orient = CAM,
		grow = 0.55, -- was 0.35
		size = { { 0, 0 }, { 0.16, 8.5 }, { 0.36, 27.2 }, { 0.55, 40.7 }, { 0.8, 48.5 }, { 1, 50 } },
		fade = { { 0, 0 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	{
		name = "Unique Fire Explosion", -- flipbook bursts thrown in every direction and braked
		tex = "rbxassetid://86644934246125",
		count = 10, -- was 6
		life = { 0.2, 0.4 },
		rot = { 0, 360 },
		light = 1,
		bright = 10,
		z = 5,
		orient = CAM,
		spread = 180,
		speed = { 100, 200 },
		drag = 7,
		flip = 4,
		fps = 16,
		grow = 0.45, -- was 0.35
		size = {
			{ 0, 5, 3 },
			{ 0.09, 12.2, 3 },
			{ 0.23, 15.6, 3 },
			{ 0.49, 18.4, 3 },
			{ 1, 20, 3 },
		},
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	{
		name = "Spec38", -- streak sparks flying out every way, stretched along their flight
		tex = "rbxassetid://16879836402",
		count = 20, -- was 12
		life = { 0.15, 0.35 },
		rot = { 90, 90 },
		light = 1,
		bright = 10,
		z = 6,
		orient = VPAR,
		spread = 180,
		speed = { 150, 250 },
		drag = 7,
		squashKeys = { { 0, 2 }, { 1, 0.19 } },
		size = { { 0, 0 }, { 0.2, 7.37, 2.38 }, { 1, 0 } },
		fade = { { 0, 0 }, { 1, 0 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
}

-- Layer 6, the FIST GLOW (owner, 2026-11-25: "i also want like a core than doesnt burst, just like a shinign light
-- at the fist that glows as the vfx bursts"). No motion: a soft round glow that swells a little and holds, and a slow
-- four-point glint in it, both camera-facing and drawn on top, on an attachment ON THE HAND (onFist) so they stay on
-- the fist even after the rest of the swing lets go. The game's own textures (FxKit.Tex.Glow and Tex.Star). At the
-- palm scale (0.09) the glow draws ~2 palm widths, the glint up to ~2.5.
local FIST_GLOW: { Layer } = {
	{
		name = "Fist glow",
		tex = "rbxassetid://119052464621710",
		count = 1,
		life = { 0.45, 0.45 },
		rot = { 0, 0 },
		-- v2 (owner: "the center spark/star is a bit too bright; it looks like a floating circle instead of a glint"):
		-- the round glow was the "circle": now a faint, smaller haze behind the glint (Brightness 4 -> 1.2, 55-65%
		-- see-through, ~60% of the size), so the star's points read instead of a disc.
		light = 1,
		bright = 1.2,
		z = 8,
		orient = CAM,
		-- on the swing (not the hand): released with it at the impact (owner: "it follows the fist back")
		size = { { 0, 2 }, { 0.15, 2.9 }, { 0.6, 2.6 }, { 1, 2.1 } }, -- was 3.2-4.8 ("the glow is wayy to big" at 40%)
		fade = { { 0, 0.55 }, { 0.6, 0.65 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	-- v2 TWINKLE (owner: "it should also spin/rotate to look more like a twinkle instead of just floating and being
	-- stationary"): the glint spins fast (was 40 deg/s) and its size pulses (big-small-big-small) instead of easing
	-- down; a second, smaller star counter-spins half a beat out of step at 45 degrees, so the points flicker between
	-- a + and an x. Brightness 6 -> 4.
	{
		name = "Fist glint",
		tex = "rbxassetid://124927142938107",
		count = 1,
		life = { 0.45, 0.45 },
		rot = { 0, 30 },
		rotspd = { 420, 420 },
		light = 1,
		bright = 4,
		z = 9,
		orient = CAM,
		-- on the swing, released with it at the impact
		size = {
			{ 0, 0 },
			{ 0.1, 5.6 },
			{ 0.25, 2.6 },
			{ 0.42, 5 },
			{ 0.6, 2.2 },
			{ 0.8, 3.8 },
			{ 1, 0 },
		},
		fade = { { 0, 0 }, { 0.7, 0.15 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
	{
		name = "Fist glint cross",
		tex = "rbxassetid://124927142938107",
		count = 1,
		life = { 0.45, 0.45 },
		rot = { 45, 45 },
		rotspd = { -540, -540 },
		light = 1,
		bright = 3,
		z = 9,
		orient = CAM,
		size = {
			{ 0, 0 },
			{ 0.18, 2 },
			{ 0.33, 3.6 },
			{ 0.5, 1.6 },
			{ 0.7, 3 },
			{ 0.88, 1.2 },
			{ 1, 0 },
		},
		fade = { { 0, 0 }, { 0.7, 0.2 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
}

-- Layer 7, the WIND BLAST (owner, 2026-11-25: "a bit of extended shockwave/wind blast around and in front of the
-- palm would be nice"). From the Tip attachment (just ahead of the palm), aimed forward (the turned part's Back face):
--   air front        smoke discs square to the punch that pop out wide and barely travel: a blunt wall of air
--   Low Res Chromatic Smoke 2  faint puffs bunched wide at the front
--   Wavy Chromatic Circle Smoke 4x4  one smoky ring opening square to the punch in front of the fist
-- White; sizes through `grow` on the tip scale (TIP_GROW); all inside SWING_END.
local BLAST: { Layer } = {
	tipLayer({
		-- v3 (owner on v2, a ring of 6 forward gusts: "looks kinda like a funnel ... should be more blunt like a
		-- shockwave or impact from a punch. looks kinda like a flamethrower"; vault library row "Punch / wind
		-- shockwave": forward along the punch, BLUNT, not a point, no radiating shafts, see-through wind): no streaks
		-- at all. An AIR FRONT: smoke discs square to the punch (VPERP) that pop out wide just ahead of the fist and
		-- only drift forward a little, a flat wall of air.
		name = "Blast air front",
		tex = "rbxassetid://80300446146363",
		count = 3,
		life = { 0.22, 0.3 },
		rot = { 0, 360 },
		rotspd = { -40, 40 },
		light = 1,
		bright = 2.5,
		z = 2,
		orient = VPERP,
		face = Enum.NormalId.Back,
		spread = 0,
		speed = { 40, 70 },
		drag = 10,
		grow = 1, -- disc opens to Size ~1.8: ~3.6 studs across
		size = { { 0, 5 }, { 0.3, 15 }, { 1, 18 } },
		fade = { { 0, 0.35 }, { 0.4, 0.5 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	}),
	tipLayer({
		-- v3: travel cut (was speed 100-180, drag 6, spread 35: a plume ahead of the fist, half the "flamethrower")
		-- and spread widened, so the puffs bunch into a wide blunt cloud at the front instead of a cone.
		name = "Blast wind puff",
		tex = "rbxassetid://80300446146363",
		count = 8,
		life = { 0.25, 0.4 },
		rot = { 0, 360 },
		rotspd = { -60, 60 },
		light = 1,
		bright = 2,
		z = 1,
		orient = CAM,
		face = Enum.NormalId.Back,
		spread = 70,
		speed = { 50, 90 },
		drag = 12,
		grow = 0.7, -- puffs up to ~2 studs
		size = { { 0, 7.5 }, { 0.3, 12.5 }, { 1, 15 } },
		fade = { { 0, 0.5 }, { 0.2, 0.55 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	}),
	tipLayer({
		name = "Blast shockwave ring",
		tex = "rbxassetid://77629463247168",
		count = 1,
		life = { 0.35, 0.35 },
		rot = { 0, 360 },
		light = 1,
		bright = 3,
		z = 2,
		orient = VPERP,
		face = Enum.NormalId.Back,
		flip = 4,
		fps = 16,
		-- v4 (owner: "the wind ring should be smaller, shouldnt become too much bigger than the palm"): 0.4 opened to
		-- ~2.6 studs after the miss cut (MISS_SIZE); 0.24 x 0.55 opens to ~1.6 studs, about 1.5 palm widths.
		grow = 0.24,
		size = { { 0, 6 }, { 0.16, 25.4 }, { 0.3, 38.2 }, { 0.53, 51 }, { 1, 60 } },
		fade = { { 0, 0 }, { 0.6, 0.4 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	}),
}

-- PALM SPARKS (owner, 2026-11-25: "tiny sparks that emit from the palm in an outward burst, like a trapezoid/chopped
-- off cone, with the point being the palm and then the sparks will burst slightly outwards while going diagonoally
-- outwards like a burst. should be small though"). A CHOPPED-OFF CONE: 8 points on a small ring round the punch line
-- right at the palm (ringZ 0, radius 0.2 palm), each aimed forward but leaning SPLAY degrees out, with a little
-- spread, so the sparks open diagonally from a palm-sized flat top. The hit's streak-spark texture (Spec38),
-- stretched along its flight, thinning as it goes; small (~0.5 stud) and braked so the cone stays near the fist.
local PALM_SPARKS: { Layer } = {
	{
		name = "Palm sparks",
		tex = "rbxassetid://16879836402",
		-- v2 (owner: "the point of the cone (the fist) [should] be wider, so it looks like the burst originates from
		-- the whole palm instead of just the center. also, i dont think it should travel that far, just enough to
		-- give the swing some 3D sense"): ring out to the palm's edge (radius 0.2 -> 0.5 palm), 12 points (was 8),
		-- and about a third of the travel (speed 90-170 -> 45-80, drag 7 -> 10: they stop ~0.4-0.7 stud out).
		count = 1,
		ring = 12,
		radius = 0.5,
		ringZ = 0,
		splay = 35,
		-- v3 (owner: "they should travel even slower so that you can see them move, right now they kinda just spawn
		-- and despawn"): a slow steady glide over about the same distance instead of a flick that stops at once:
		-- living 0.3-0.45 s (was 0.12-0.25), 1.5-2.5 studs/s (was 4-7) and light drag (2, was 10).
		life = { 0.3, 0.45 },
		rot = { 90, 90 },
		light = 1,
		bright = 8,
		z = 1,
		orient = Enum.ParticleOrientation.VelocityParallel,
		face = Enum.NormalId.Back,
		spread = 10,
		-- v4 (owner: "a little faster but make them less long"): 2.2-3.6 studs/s, and shorter streaks (peak size 3 -> 2).
		speed = { 25, 40 }, -- x0.09 at R6: 2.2-3.6 studs/s
		drag = 2,
		squashKeys = { { 0, 2 }, { 1, 0.5 } },
		size = { { 0, 0 }, { 0.2, 2, 0.5 }, { 1, 0 } }, -- peak Size ~0.18: ~0.35 stud
		fade = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } },
		colour = { { 0, "ffffff" }, { 1, "ffffff" } },
	},
}

-- A MISS MUST LOOK DIFFERENT FROM A HIT (owner, 2026-11-25: "u cant really tell much of a difference between
-- missing and hitting someone ... a missed swing [should] not have like an explosion or outward burst, or at least
-- not a big one"; picked "drop 1, shrink 2-4"): the swing plays on every punch, hit or miss, so it carries no
-- explosion. FIST_BURST (flare, fire puffs, sparks every way: the hit's core recipe) is left out, and the front
-- starburst, the wind blast and the spray are cut to MISS_SIZE of their size and MISS_COUNT of their particles.
-- The explosion belongs to PunchHit only. Wind lines, the trail with glints and the fist glow are unchanged.
local MISS_SIZE = 0.55
local MISS_COUNT = 0.5
for _, group in { BURST, BLAST, SPRAY } do
	for _, l in group do
		l.grow = (l.grow or 1) * MISS_SIZE
		l.count = math.max(1, math.round(l.count * MISS_COUNT))
	end
end
-- The FRONT STARBURST back up a little after the miss cut (owner, 2026-11-25: "i want the forward burst to be a little
-- bigger and brighter, just a little"): x1.2 size (so 0.66 of the original, not 0.55) and x1.3 brightness.
local STARBURST_SIZE = 1.2
local STARBURST_BRIGHT = 1.3
for _, l in BURST do
	l.grow = (l.grow or 1) * STARBURST_SIZE
	l.bright *= STARBURST_BRIGHT
end
local LAYERS: { { Layer } } = { WINDS, SPRAY, BURST, FIST_GLOW, BLAST, PALM_SPARKS }
local _ = FIST_BURST -- kept for reference (approved layer, 2026-11-25); not played since the miss rule
PaleTints.forLayers(LAYERS)
local TINT_COUNT = 0
for _, group in LAYERS do
	TINT_COUNT += #group
end

local function numberSeq(points: { { number } }, scale: number): NumberSequence
	local keys = {}
	for _, p in points do
		table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2] * scale, (p[3] or 0) * scale))
	end
	return NumberSequence.new(keys)
end

local function greySeq(points: { { any } }, tint: Color3?): ColorSequence
	local keys = {}
	for _, p in points do
		local c = grey(p[2])
		table.insert(
			keys,
			ColorSequenceKeypoint.new(p[1], if tint then PaleTints.apply(c, tint) else c)
		)
	end
	return ColorSequence.new(keys)
end

local function makeEmitter(at: Instance, l: Layer): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = l.name
	e.Texture = l.tex
	e.Enabled = false
	e.Rate = 0
	e.Color = greySeq(l.colour, l.tint)
	e.LightEmission = l.light
	e.Brightness = l.bright
	e.ZOffset = math.clamp(l.z + DEPTH, -2, Z_MAX)
	-- Every particle ends by SWING_END so nothing lingers after the main burst.
	e.Lifetime = NumberRange.new(math.min(l.life[1], SWING_END), math.min(l.life[2], SWING_END))
	-- Near zero (invisible), not zero: VelocityPerpendicular needs a direction to lie flat across. Spray layers fly.
	local sp = l.speed or { 0.01, 0.01 }
	e.Speed = NumberRange.new(
		sp[1] * (if l.speed then SCALE else 1),
		sp[2] * (if l.speed then SCALE else 1)
	)
	e.Drag = l.drag or 0
	e.Rotation = NumberRange.new(l.rot[1], l.rot[2])
	local spin = l.rotspd or { 0, 0 }
	e.RotSpeed = NumberRange.new(spin[1], spin[2])
	e.Orientation = l.orient or Enum.ParticleOrientation.VelocityPerpendicular
	e.EmissionDirection = l.face or Enum.NormalId.Top
	local xy = l.spreadXY
	local spread = l.spread or 0
	e.SpreadAngle = if xy then Vector2.new(xy[1], xy[2]) else Vector2.new(spread, spread)
	e.Size = numberSeq(l.size, SCALE * (if l.tip then TIP_GROW else 1) * (l.grow or 1))
	e.Transparency = numberSeq(l.fade, 1)
	local squashScale = if l.tip then TIP_SQUASH else 1
	e.Squash = if l.squashKeys
		then numberSeq(l.squashKeys, squashScale)
		else NumberSequence.new((l.squash or 0) * squashScale)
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
	made.Name = "StudyPunchSwing"
	made.Parent = Workspace
	holder = made
	return made
end

--- The swing of `model`'s punch, played at its root, facing where the root faces. Sizes from its torso.
function PunchSwing.play(model: Model)
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	-- The punching hand: the bottom end of the Right Arm (its -Y runs to the hand). Falls back to the root.
	local arm = model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm")
	local palm = if arm and arm:IsA("BasePart") then arm.Size.X else DEFAULT_PALM
	local fist = if arm and arm:IsA("BasePart")
		then (arm.CFrame * CFrame.new(0, -arm.Size.Y / 2, 0)).Position
		else root.Position + root.CFrame.LookVector * 2
	SCALE = PER_PALM * palm
	local part = Instance.new("Part")
	part.Name = "Swing"
	-- WELDED TO THE FIST (owner, 2026-11-25: "the vfx itself needs to be welded to the fist, looks kinda off"): not
	-- anchored where the fist was at the release, but welded to the Right Arm, massless, with every particle locked
	-- to it, so the whole swing moves with the fist.
	local welded = arm ~= nil and arm:IsA("BasePart")
	part.Anchored = not welded
	part.Massless = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	-- Sized like the source's part (22.5 x 4.5 x 22.5) at this scale: the box spray layers emit from.
	part.Size = Vector3.new(22.5, 4.5, 22.5) * SCALE
	-- The source turns its part to face back along the swing (root CFrame turned 180 degrees about Y); here it sits
	-- at the fist, facing back along the punch (so its +Z / Back face is the puncher's forward).
	local look = root.CFrame.LookVector
	part.CFrame = CFrame.lookAt(fist, fist - look)
	local at = Instance.new("Attachment")
	at.Parent = part
	-- The turned part's +Z is the puncher's forward: the tip sits further along it.
	local tipAt = Instance.new("Attachment")
	tipAt.Name = "Tip"
	tipAt.Position = Vector3.new(0, 0, TIP * palm)
	tipAt.Parent = part
	-- The fist glow's attachment lives on the hand itself (not the swing part), so it stays on the fist.
	local fistAt: Attachment? = nil
	if arm and arm:IsA("BasePart") then
		local made = Instance.new("Attachment")
		made.Name = "SwingFistGlow"
		made.Position = Vector3.new(0, -arm.Size.Y / 2, 0)
		made.Parent = arm
		Debris:AddItem(made, LIFE + 0.2)
		fistAt = made
	end
	local list = {}
	for _, layer in LAYERS do
		for _, l in layer do
			local ringCount = l.ring
			if ringCount then
				-- One emitter per point on a ring round the punch line (the part's Z axis), at the tip's distance.
				local r = (l.radius or 0.5) * palm
				for i = 1, ringCount do
					local angle = (i - 1) / ringCount * math.pi * 2
					local point = Instance.new("Attachment")
					point.Name = "Ring"
					local out = Vector3.new(math.cos(angle), math.sin(angle), 0)
					local pos = out * r + Vector3.new(0, 0, (l.ringZ or TIP) * palm)
					-- Splay: lean this point's forward (+Z, the Back face) out toward `out`, turning about Z x out.
					local lean = math.rad(l.splay or 0)
					point.CFrame = CFrame.new(pos)
						* CFrame.fromAxisAngle(Vector3.new(0, 0, 1):Cross(out), lean)
					point.Parent = part
					local e = makeEmitter(point, l)
					e.LockedToPart = welded
					table.insert(list, { e = e, n = l.count })
				end
				continue
			end
			local host: Instance = if l.onFist and fistAt
				then fistAt
				elseif l.spray then part
				elseif l.tip then tipAt
				else at
			local e = makeEmitter(host, l)
			e.LockedToPart = welded or (l.onFist == true and fistAt ~= nil)
			table.insert(list, { e = e, n = l.count })
		end
	end
	if welded and arm and arm:IsA("BasePart") then
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = arm
		weld.Part1 = part
		weld.Parent = part
		part.Parent = arm
		-- LET GO WHEN THE FIST PULLS BACK (owner: "it should only be welded until the moment of impact, or where the
		-- punch is fully drawn, it shouldnt be welded when the fist is pulling back"). Every frame, how far forward the
		-- fist is along the punch; once it falls RETRACT studs behind its furthest point, the swing lets go of the fist.
		-- 2026-11-26 (owner: "when we run the vfx and trail gets left behind the punch"): it was pinned in the WORLD,
		-- so at 55 studs/s the runner left it ~10 studs behind. Now it's welded to the ROOT where it is: it stops
		-- following the fist but travels with the body. Standing still, that's the same as before.
		local rootPart = root
		local furthest = -math.huge
		local watch: RBXScriptConnection
		watch = RunService.Heartbeat:Connect(function()
			if not part.Parent or not arm.Parent then
				watch:Disconnect()
				return
			end
			local hand = (arm.CFrame * CFrame.new(0, -arm.Size.Y / 2, 0)).Position
			local forward = (hand - rootPart.Position):Dot(look)
			furthest = math.max(furthest, forward)
			if forward < furthest - RETRACT then
				watch:Disconnect()
				weld:Destroy()
				local onBody = Instance.new("WeldConstraint")
				onBody.Part0 = rootPart :: BasePart
				onBody.Part1 = part
				onBody.Parent = part
				part.Parent = rootPart
			end
		end)
	else
		part.Parent = folder()
	end
	for _, item in list do
		item.e:Emit(item.n)
	end
	Debris:AddItem(part, LIFE + 0.2)
	-- HIDDEN FROM BEHIND (owner, 2026-11-25: "the vfx shouldnt be visible from a behind view, you can see it through
	-- the back of the arm right now"). The ZOffset that lifts the swing over the arm for a front camera (DEPTH) also
	-- drew it THROUGH the arm for a camera behind the puncher. So every frame each emitter's ZOffset follows where the
	-- camera is: full lift with the camera in front or to the side, sinking to BEHIND_Z (pushed away from the camera,
	-- so the arm and body cover it) as the camera swings round behind.
	local base = {}
	for _, item in list do
		base[item.e] = item.e.ZOffset
	end
	local camWatch: RBXScriptConnection
	camWatch = RunService.RenderStepped:Connect(function()
		local camera = Workspace.CurrentCamera
		if not part.Parent or not camera then
			camWatch:Disconnect()
			return
		end
		local toCamera = camera.CFrame.Position - part.Position
		local facing = if toCamera.Magnitude > 0 then toCamera.Unit:Dot(look) else 1
		-- facing 1 = camera straight ahead of the punch, -1 = straight behind the puncher.
		local k = math.clamp((facing - BEHIND_FROM) / BEHIND_BLEND, 0, 1)
		for e, z in base do
			e.ZOffset = z * k + BEHIND_Z * (1 - k)
		end
	end)
end

-- THE FIST TRAIL (owner, 2026-11-25: "i think having a trail ... would be nice").
--   v1 Trail on the hand: "hard to see", then "super angular" (a Trail adds one point a frame; the study runs at
--      ~15 fps, so a fast jab got 2-3 points = straight pieces with corners).
--   v2-v3 a Beam from the start (later a chasing tail) to the fist: "all at once", then "too small", then "it
--      flattens way too fast, maybe going back to trails is better ... normally games use trails for this".
--   v4 (this): a Trail again, the usual way games do it, with the corners smoothed out: the trail rides on a small
--      invisible PROXY that eases toward the hand every frame (TRAIL_SMOOTH seconds) instead of jumping with it,
--      so even at a low frame rate its points lie on a rounded path. It keeps its full length while it fades
--      (Lifetime), unlike the beam that shrank. Camera-facing, glowing, white; width TRAIL_WIDTH x the arm's width
--      (palm rule); texture and taper from slash blue's wind trail ("BeamFull wind 2", 14050906710).
local TRAIL_TEX = "rbxassetid://14050906710"
local TRAIL_WIDTH = 1.5 -- 3 "still too thick and blocks", even with the particles drawn over it (DEPTH)
local TRAIL_LIFE = 0.35 -- how long each bit of the trail lasts
-- "the trail should be more vibrant, it looks kinda dull compared with the other vfx" (2026-11-25): brightness up
-- from 6, more solid along its length, and a thin solid white-hot CORE trail (TRAIL_CORE x the width) down its middle.
local TRAIL_BRIGHT = 10
local TRAIL_CORE = 0.3
local GLINT_TEX = "rbxassetid://124927142938107" -- the fist glint's four-point star
local GLINT_RATE = 70 -- per second while the trail draws (a jab draws ~0.15 s: ~10 glints)
local GLINT_BOX = 2.5 -- the box they appear in, x the arm's width: a little wider than the trail
local GLINT_SIZE = 0.15 -- peak Size x the arm's width (draws ~0.3 arm widths); 0.35 "too big"
local TRAIL_AFTER = 0 -- was 0.15: the trail stops AT the strike ("the trail extends past the fist so it blocks the vfx")
local TRAIL_SMOOTH = 0.03 -- the proxy's easing time toward the hand: rounds corners, lags the fist ~2 frames

-- v5 (2026-11-26, owner: "when we run the vfx and trail gets left behind the punch"): a Roblox Trail keeps its points
--    where they were drawn in the WORLD, so at 55 studs/s it stretched ~19 studs behind the runner. Now the trail is
--    drawn in the BODY's space: the smoothed hand path is recorded relative to the HumanoidRootPart and drawn as a
--    curved Beam (a cubic through the path) on a part welded to the root, with the same texture, colours,
--    brightness, life, widths and fades as the Trail it replaces (the Trail's WidthScale and Transparency, sampled by
--    age along the beam). The core is a second, shorter-lived beam. The glints are pinned to the body too (a pool of
--    attachments, LockedToPart), still left where they appear. Standing still it draws the same path as before.

-- Value of a NumberSequence at `x` (0..1), linear between keypoints.
local function sample(s: NumberSequence, x: number): number
	local kps = s.Keypoints
	if x <= kps[1].Time then
		return kps[1].Value
	end
	for i = 2, #kps do
		local a, b = kps[i - 1], kps[i]
		if x <= b.Time then
			local k = (x - a.Time) / math.max(b.Time - a.Time, 1e-6)
			return a.Value + (b.Value - a.Value) * k
		end
	end
	return kps[#kps].Value
end

-- v6 (2026-11-26, owner: "cant see the trail while running"): drawn purely in the body's space, a running jab's trail
-- was 0.4-0.7 studs long, 3-9 px on screen, seen end-on from the chase camera and hidden behind the body (the swing VFX
-- are kept from showing through the body from behind). Each bit of trail now drifts BACK as it ages, at first as fast
-- as the body was moving when it was drawn (like a real Trail, so it clears the body while still bright), easing off
-- so it never goes more than TRAIL_DRIFT_MAX studs behind: offset = MAX x (1 - e^(-speed x age / MAX)). A streak
-- behind the fist that travels with the runner. Standing: no drift, the same trail as before. (0.3 x speed first:
-- measured still 6-12 px, faded by the time it cleared the body.)
local TRAIL_DRIFT_MAX = 5 -- studs: about the character's height

local function drift(v: Vector3, age: number): Vector3
	local speed = v.Magnitude
	if speed < 0.5 then
		return Vector3.zero
	end
	return -v.Unit * TRAIL_DRIFT_MAX * (1 - math.exp(-speed * age / TRAIL_DRIFT_MAX))
end

-- `p` and `v` are in the root's space: the hand's place, and the body's velocity when it was drawn.
type Point = { t: number, p: Vector3, v: Vector3 }

-- Position on the recorded path at time `t` (the path is newest first).
local function pathAt(points: { Point }, t: number): Vector3
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if t >= b.t then
			local k = (t - b.t) / math.max(a.t - b.t, 1e-6)
			return b.p:Lerp(a.p, k)
		end
	end
	return points[#points].p
end

-- Points an attachment's X (right) axis along `dir` (a Beam's handle direction) at `pos`.
local function orientRight(a: Attachment, pos: Vector3, dir: Vector3)
	local x = if dir.Magnitude > 1e-4 then dir.Unit else Vector3.xAxis
	local up = if math.abs(x.Y) > 0.95 then Vector3.zAxis else Vector3.yAxis
	local z = x:Cross(up).Unit
	a.CFrame = CFrame.fromMatrix(pos, x, z:Cross(x).Unit, z)
end

type Ribbon = {
	beam: Beam,
	a0: Attachment,
	a1: Attachment,
	life: number,
	width: number,
	widthScale: NumberSequence,
	transparency: NumberSequence,
}

local function makeRibbon(
	ribbonHolder: BasePart,
	life: number,
	width: number,
	widthScale: NumberSequence,
	transparency: NumberSequence,
	props: { [string]: any }
): Ribbon
	local a0 = Instance.new("Attachment")
	a0.Parent = ribbonHolder
	local a1 = Instance.new("Attachment")
	a1.Parent = ribbonHolder
	local b = Instance.new("Beam")
	b.FaceCamera = true
	b.Segments = 24
	b.TextureMode = Enum.TextureMode.Stretch
	b.TextureLength = 1
	b.Enabled = false
	for k, v in props do
		(b :: any)[k] = v
	end
	b.Attachment0 = a0 -- the head (newest), where a Trail starts
	b.Attachment1 = a1 -- the tail (oldest)
	b.Parent = ribbonHolder
	return {
		beam = b,
		a0 = a0,
		a1 = a1,
		life = life,
		width = width,
		widthScale = widthScale,
		transparency = transparency,
	}
end

-- Draws a ribbon through the recorded path: head at the newest point, tail where the path is `life` old (or the
-- oldest point), a cubic fitted through the path at a third and two thirds of the way.
local function drawRibbon(r: Ribbon, points: { Point }, clock: number)
	local head = points[1]
	local oldest = points[#points]
	local headAge = clock - head.t
	local tailT = math.max(oldest.t, clock - r.life)
	if headAge >= r.life or head.t - tailT < 1e-3 then
		r.beam.Enabled = false
		return
	end
	local p0 = head.p
	local p3 = pathAt(points, tailT)
	local s1 = pathAt(points, head.t + (tailT - head.t) / 3)
	local s2 = pathAt(points, head.t + (tailT - head.t) * 2 / 3)
	-- Bezier through s1 (t = 1/3) and s2 (t = 2/3).
	local A = s1 * 27 - p0 * 8 - p3
	local B = s2 * 27 - p0 - p3 * 8
	local p1 = (A * 2 - B) / 18
	local p2 = (B * 2 - A) / 18
	orientRight(r.a0, p0, p1 - p0)
	orientRight(r.a1, p3, p3 - p2)
	r.beam.CurveSize0 = (p1 - p0).Magnitude
	r.beam.CurveSize1 = (p3 - p2).Magnitude
	-- Widths and fade by age, as the Trail did (age 0 = newest, 1 = a full lifetime).
	local tailAge = clock - tailT
	r.beam.Width0 = r.width * sample(r.widthScale, headAge / r.life)
	r.beam.Width1 = r.width * sample(r.widthScale, tailAge / r.life)
	local kps = {}
	for i = 0, 4 do
		local x = i / 4
		local age = headAge + (tailAge - headAge) * x
		table.insert(
			kps,
			NumberSequenceKeypoint.new(x, math.clamp(sample(r.transparency, age / r.life), 0, 1))
		)
	end
	r.beam.Transparency = NumberSequence.new(kps)
	r.beam.Enabled = true
end

local GLINT_POOL = 28 -- > GLINT_RATE x the glints' longest life, so a slot is free again before it's reused

--- Starts the fist trail on `model`'s punching hand; it draws for `drawFor` seconds (to the strike) plus
--- TRAIL_AFTER, then fades and cleans itself up. Returns a function that ends it early (a cancelled punch).
function PunchSwing.trail(model: Model, drawFor: number): () -> ()
	local arm = model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm")
	local root = model:FindFirstChild("HumanoidRootPart")
	if not arm or not arm:IsA("BasePart") or not root or not root:IsA("BasePart") then
		return function() end
	end
	-- The trail ends a little UP THE ARM from the fist (0.7 stud), so it never covers what happens at the fist.
	local handOffset = CFrame.new(0, -arm.Size.Y / 2 + 0.7, 0)
	local half = arm.Size.X * TRAIL_WIDTH / 2
	local ribbonHolder = Instance.new("Part")
	ribbonHolder.Name = "SwingTrailHolder"
	ribbonHolder.Anchored = false
	ribbonHolder.Massless = true
	ribbonHolder.CanCollide = false
	ribbonHolder.CanQuery = false
	ribbonHolder.CanTouch = false
	ribbonHolder.Transparency = 1
	ribbonHolder.Size = Vector3.new(0.1, 0.1, 0.1)
	ribbonHolder.CFrame = root.CFrame
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = root
	weld.Part1 = ribbonHolder
	weld.Parent = ribbonHolder
	local main = makeRibbon(
		ribbonHolder,
		TRAIL_LIFE,
		half * 2,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.55, 0.82),
			NumberSequenceKeypoint.new(1, 0),
		}),
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.7, 0.2),
			NumberSequenceKeypoint.new(1, 1),
		}),
		{
			Name = "SwingTrail",
			Texture = TRAIL_TEX,
			LightEmission = 1,
			LightInfluence = 0,
			Brightness = TRAIL_BRIGHT,
			Color = ColorSequence.new(PaleTints.at(TINT_COUNT)), -- the wind trail, core and glints take the next tints
		}
	)
	-- The white-hot CORE: a thin solid strip down the middle of the wind trail, shorter-lived so it tapers into the
	-- softer trail behind it.
	local core = makeRibbon(
		ribbonHolder,
		TRAIL_LIFE * 0.6,
		half * TRAIL_CORE * 2,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(1, 0),
		}),
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		}),
		{
			Name = "SwingTrailCore",
			LightEmission = 1,
			LightInfluence = 0,
			Brightness = TRAIL_BRIGHT,
			Color = ColorSequence.new(Color3.new(1, 1, 1)), -- the core stays pure white-hot
		}
	)
	-- GLINTS round the trail ("for extra stuff there should be some glint particles surrounding the trail",
	-- 2026-11-25): small four-point stars (the fist glint's texture) dropped in a box round the moving hand while the
	-- trail draws; they stay where they were dropped ON THE BODY (locked), drift a little and twinkle.
	local g = arm.Size.X * GLINT_SIZE
	local g1, g2, g3 =
		PaleTints.at(TINT_COUNT + 1), PaleTints.at(TINT_COUNT + 3), PaleTints.at(TINT_COUNT + 5)
	local slots: { { at: Attachment, e: ParticleEmitter } } = {}
	for i = 1, GLINT_POOL do
		local at = Instance.new("Attachment")
		at.Name = "Glint" .. i
		at.Parent = ribbonHolder
		local glints = Instance.new("ParticleEmitter")
		glints.Name = "SwingTrailGlints"
		glints.Texture = GLINT_TEX
		glints.Enabled = false
		glints.LockedToPart = true
		glints.Lifetime = NumberRange.new(0.15, 0.3)
		glints.Speed = NumberRange.new(0.5, 2)
		glints.SpreadAngle = Vector2.new(180, 180)
		glints.Drag = 6
		glints.Rotation = NumberRange.new(0, 45)
		glints.LightEmission = 1
		glints.LightInfluence = 0
		glints.Brightness = TRAIL_BRIGHT
		glints.ZOffset = 1
		glints.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.2, g, g * 0.4),
			NumberSequenceKeypoint.new(1, 0),
		})
		glints.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.7, 0.1),
			NumberSequenceKeypoint.new(1, 1),
		})
		-- Glints run through the tints over their life, so a cloud of them twinkles in several pale colours.
		glints.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, g1),
			ColorSequenceKeypoint.new(0.5, g2),
			ColorSequenceKeypoint.new(1, g3),
		})
		glints.Parent = at
		slots[i] = { at = at, e = glints }
	end
	ribbonHolder.Parent = root

	local box = arm.Size.X * GLINT_BOX
	local rng = Random.new()
	local nextSlot, owed = 1, 0
	local function handLocal(): Vector3
		return root.CFrame:PointToObjectSpace((arm.CFrame * handOffset).Position)
	end
	local function bodyVelocity(): Vector3
		return root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
	end
	local smoothed = handLocal()
	local points: { Point } = { { t = os.clock(), p = smoothed, v = bodyVelocity() } }
	local drawing = true
	local life = math.max(main.life, core.life)
	local finishedAt = math.huge
	local step: RBXScriptConnection
	step = RunService.RenderStepped:Connect(function(dt: number)
		local clock = os.clock()
		if not ribbonHolder.Parent or not arm.Parent or clock > finishedAt + life then
			step:Disconnect()
			ribbonHolder:Destroy()
			return
		end
		if drawing then
			local k = 1 - math.exp(-dt / TRAIL_SMOOTH)
			smoothed = smoothed:Lerp(handLocal(), k)
			if (smoothed - points[1].p).Magnitude >= 0.02 then -- the Trail's MinLength
				table.insert(points, 1, { t = clock, p = smoothed, v = bodyVelocity() })
			else
				points[1] = { t = clock, p = points[1].p, v = bodyVelocity() }
			end
			owed += GLINT_RATE * dt
			while owed >= 1 do
				owed -= 1
				local slot = slots[nextSlot]
				nextSlot = nextSlot % GLINT_POOL + 1
				slot.at.Position = smoothed
					+ Vector3.new(
							rng:NextNumber(-0.5, 0.5),
							rng:NextNumber(-0.5, 0.5),
							rng:NextNumber(-0.5, 0.5)
						)
						* box
				slot.e:Emit(1)
			end
		end
		-- Forget points older than the longest life.
		while #points > 2 and clock - points[#points - 1].t > life do
			table.remove(points)
		end
		-- Where each point is drawn now: drifted back by its age (drift).
		local drawn: { Point } = table.create(#points)
		for i, point in points do
			drawn[i] = {
				t = point.t,
				p = point.p + drift(point.v, clock - point.t),
				v = point.v,
			}
		end
		drawRibbon(main, drawn, clock)
		drawRibbon(core, drawn, clock)
	end)
	local done = false
	local function stop()
		if done then
			return
		end
		done = true
		drawing = false
		finishedAt = os.clock()
	end
	task.delay(drawFor + TRAIL_AFTER, stop)
	return stop
end

export type LimbRibbonLook = {
	texture: string,
	width: number, -- studs across at the head
	life: number, -- seconds each bit lasts
	brightness: number,
	color: Color3,
	widthScale: NumberSequence?,
	transparency: NumberSequence?,
}

--- Piece 4 (kickfx-3, owner on the kick's Trail: "its not really an arc, looks like a bouncing ball"): the punch
--- trail's body-space ribbon for any limb. The point `offset` on `limbName` is recorded relative to the
--- HumanoidRootPart from `delay` s for `drawFor` s and drawn as one curved Beam on a part welded to the root, WITHOUT
--- the world drift, so only the limb's own sweep shows (the body's jump and lunge don't smear it).
function PunchSwing.limbRibbon(
	model: Model,
	limbName: string,
	offset: CFrame,
	delay: number,
	drawFor: number,
	look: LimbRibbonLook
)
	local limb = model:FindFirstChild(limbName)
	local root = model:FindFirstChild("HumanoidRootPart")
	if not limb or not limb:IsA("BasePart") or not root or not root:IsA("BasePart") then
		return
	end
	task.delay(delay, function()
		if not limb.Parent or not root.Parent then
			return
		end
		local ribbonPart = Instance.new("Part")
		ribbonPart.Name = "LimbRibbonHolder"
		ribbonPart.Massless = true
		ribbonPart.CanCollide = false
		ribbonPart.CanQuery = false
		ribbonPart.CanTouch = false
		ribbonPart.Transparency = 1
		ribbonPart.Size = Vector3.new(0.1, 0.1, 0.1)
		ribbonPart.CFrame = root.CFrame
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = root
		weld.Part1 = ribbonPart
		weld.Parent = ribbonPart
		local ribbon =
			makeRibbon(ribbonPart, look.life, look.width, look.widthScale or NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(1, 0.15),
			}), look.transparency or NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.1),
				NumberSequenceKeypoint.new(0.6, 0.4),
				NumberSequenceKeypoint.new(1, 1),
			}), {
				Name = "LimbRibbon",
				Texture = look.texture,
				LightEmission = 1,
				LightInfluence = 0,
				Brightness = look.brightness,
				Color = ColorSequence.new(look.color),
			})
		ribbonPart.Parent = root
		local function local_(): Vector3
			return root.CFrame:PointToObjectSpace((limb.CFrame * offset).Position)
		end
		local smoothed = local_()
		local points: { Point } = { { t = os.clock(), p = smoothed, v = Vector3.zero } }
		local stopAt = os.clock() + drawFor
		local step: RBXScriptConnection
		step = RunService.RenderStepped:Connect(function(dt: number)
			local clock = os.clock()
			if not ribbonPart.Parent or not limb.Parent or clock > stopAt + look.life then
				step:Disconnect()
				ribbonPart:Destroy()
				return
			end
			if clock <= stopAt then
				smoothed = smoothed:Lerp(local_(), 1 - math.exp(-dt / TRAIL_SMOOTH))
				if (smoothed - points[1].p).Magnitude >= 0.02 then
					table.insert(points, 1, { t = clock, p = smoothed, v = Vector3.zero })
				else
					points[1] = { t = clock, p = points[1].p, v = Vector3.zero }
				end
			end
			while #points > 2 and clock - points[#points - 1].t > look.life do
				table.remove(points)
			end
			drawRibbon(ribbon, points, clock)
		end)
	end)
end

--- Loads every texture ahead of the first swing.
function PunchSwing.preload()
	local ids = { TRAIL_TEX }
	for _, layer in LAYERS do
		for _, l in layer do
			table.insert(ids, l.tex)
		end
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, ids)
	end)
end

return PunchSwing
