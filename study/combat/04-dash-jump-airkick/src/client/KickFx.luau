--!strict
-- KickFx - piece 4: the air kick's VFX, built ONE LAYER AT A TIME (owner rule: each layer approved alone in Play).
-- References: vault VFX Reference Library "Kick VFX: swing arc, hit burst, slam ring" (owner 2026-11-28: 5 videos and
-- 4 pictures as "add ons" to V01 and V02's kicks; "dont make it too big tho"). Game repo data/kick_refs/.
--
-- Layer 1, SWING ARC (owner picks "Swing arc (Recommended)" and texture "I Euphoric proj. trail"). History:
--   kickfx-1 a plain Trail on the right foot, ankle to shin, pale blue-white, Brightness 3, 0.14 s life
--   kickfx-2 wider, brighter (6), 0.2 s: "looks like a bouncing ball ... too bright"
--   kickfx-3..6 drawn relative to the body (PunchSwing.limbRibbon), longer, past the foot, from the press:
--            "too small", "looks more like some leg attachment", "way too short", "no longer attached to the foot"
--   kickfx-7 (this) owner: "ok honextly i think it was best the way it originally was", then "kickfx-1, the very
--            first": back to kickfx-1 exactly. (The punch VFX stays off for kicks: PunchWind and the PunchHit skip.)

local Workspace = game:GetService("Workspace")

local KickFx = {}

-- Which layers show. A new layer is judged ALONE (owner rule), then they all go on together.
-- kickfx-8: the swing arc approved on kickfx-7 ("Looks good"); off while the hit burst is judged.
local SHOW = { swing = false, hit = true }

-- Layer 2, HIT BURST. History (data/owner_verdicts.md): kickfx-8..16 invented bursts; kickfx-17..22 a loose copy of
-- c9ez's light hit from the 480p video, then tweaked ("still too hard to see, looks like a mess of random stuff bound
-- by a circle. i think we need to focus more on copying the references"). kickfx-23: an EXACT replica of c9ez's light
-- hit, measured from the 1080p / 60 fps video (data/kick_refs/c9ez_light_measured.md, vault "VFX Replica Workflow"):
--   0-0.03 s     glow core 0.5 H, shrinking, white-hot -> yellow                    -> CORE
--   0-0.05 s     thin needle rays all round, uneven, tips out to 0.6 H              -> RAYS (lines through the centre)
--   0-0.05 s     a small dark spiky smoke behind the burst                          -> SOOT
--   0.03-0.08 s  thin rings, 1 then 2, tilted, 0.75 -> 0.9 H                         -> RINGS
--   0.03-0.15 s  a dark tapered streak out the BACK of the target, along the kick   -> STREAK
--   0.05-0.12 s  a small jagged spiky star, 0.3 H                                    -> JAG
-- (the reference's salmon puffs and dark smoke ring are left out: the owner removed the smoke on kickfx-18.)
-- H = 5 studs (the R6 body). A particle is drawn about twice its Size across, so Size = diameter / 2.
-- Colours stay our pale tints (owner, kickfx-17); the reference is warm white / yellow / gold, so the tints lean warm.
local H = 5
local CORE_TEXTURE = "rbxassetid://4509687978" -- Yona Glow: soft bright round glow
local SOOT_TEXTURE = "rbxassetid://105652371201474" -- wisp_tiny_dark_8x8_55f: small dark wisp
local RING_TEXTURE = "rbxassetid://133262637356604" -- ring_glow_white: clean thin ring
local STREAK_TEXTURE = "rbxassetid://13802469635" -- Ampro Shards1: thin 4-point spike, here dark
local FRONT_OFFSET = 1.2 -- studs from the target's centre toward the kicker (so the body doesn't hide it)
local HOT = Color3.fromRGB(255, 250, 238) -- white-hot, faintly warm
local WARM = Color3.fromRGB(255, 240, 190) -- the reference's yellow, as a pale warm tint
local PALE_GOLD = Color3.fromRGB(255, 232, 170) -- the reference's gold rings, as a pale tint
local SOOT = Color3.fromRGB(30, 26, 24)
-- Photographing aid (VFX Replica Workflow step 8): KickFx.slow = 10 plays the hit 10x slower.
KickFx.slow = 1
-- kickfx-24, after the first side-by-side (art/out/kick_compare/v23_*.jpg vs data/kick_refs/c9ez_light_hd_*): rays were
-- too thick and white -> thinner (Squash +) and warmer, lasting to 0.07 s; the glow bigger; the rings drew at half the
-- reference size (the ring texture has a wide margin) -> x1.6; the jagged star too small and late -> bigger, brighter,
-- from 0.03 s; the dark streak hid behind the body -> starts past the body; the dark wisp was invisible -> dropped.
local RING_MARGIN = 1.6
-- kickfx-25, second side-by-side (art/out/kick_compare/v24_*): Squash 1.6 flattened the rays to nothing -> 0.5; the
-- glow drew half hidden behind the target's arm -> core and rays drawn well in front (ZOffset 4); the jagged star's
-- shapes are small inside each cell -> drawn much bigger (then replaced in kickfx-26).
-- kickfx-26, third side-by-side (art/out/kick_compare/v25_*): the rays were short thick spikes merging into the glow
-- (the reference's are long hair-thin lines) -> the thinner Euphoric needle line, stretched; the jagged-outline
-- texture read as a scribble -> the reference's compact spiky star is built from 4 crossed thin spikes; the rings
-- outlived the reference's (gone by 0.083 s) -> 0.035 s each; the streak smeared on the floor -> level, at contact
-- height.
local NEEDLE_TEXTURE = "rbxassetid://8985611391" -- Euphoric Line1: thin vertical line, needle tips
local SPIKE_TEXTURE = "rbxassetid://13802469635" -- Ampro Shards1: thin 4-point spike
-- kickfx-27, fourth side-by-side (art/out/kick_compare/v26_*): the needle rays did not show at all (a soft, pure-glow
-- needle adds almost nothing over a light floor) -> drawn mostly opaque; the spiky star half the reference's size ->
-- x2; the streak read as a blob -> longer and thinner.

local TEXTURE = "rbxassetid://9035707329" -- Euphoric pack projectile trail: a white band with soft edges
local LEG = "Right Leg"
local FOOT_Y = -0.95 -- studs from the leg's centre: the ankle end of the band
local SHIN_Y = -0.35 -- the other end: the band is the lower ~0.6 stud of the leg
local LIFETIME = 0.14 -- s each bit of the arc lasts: a short arc, not a full ring
local ON_FROM = 5 / 60 -- s after the kick starts: the chamber (KickAir f6)
local ON_UNTIL = 24 / 60 -- s: the over-spin (KickAir f24)
local BRIGHTNESS = 3
local TINT = Color3.fromRGB(225, 238, 255) -- white with a pale blue tint

local trailOf: { [Model]: Trail } = setmetatable({}, { __mode = "k" }) :: any
local tokenOf: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

local function trail(model: Model): Trail?
	local existing = trailOf[model]
	if existing and existing.Parent then
		return existing
	end
	local leg = model:FindFirstChild(LEG)
	if not leg or not leg:IsA("BasePart") then
		return nil
	end
	local a0 = Instance.new("Attachment")
	a0.Name = "KickArcFoot"
	a0.Position = Vector3.new(0, FOOT_Y, 0)
	a0.Parent = leg
	local a1 = Instance.new("Attachment")
	a1.Name = "KickArcShin"
	a1.Position = Vector3.new(0, SHIN_Y, 0)
	a1.Parent = leg
	local t = Instance.new("Trail")
	t.Name = "KickArc"
	t.Attachment0 = a0
	t.Attachment1 = a1
	t.Texture = TEXTURE
	t.TextureMode = Enum.TextureMode.Stretch
	t.Lifetime = LIFETIME
	t.MinLength = 0.05
	t.FaceCamera = false -- the swept surface of the leg, so it reads as an arc round the kick
	t.LightEmission = 1
	t.Brightness = BRIGHTNESS
	t.Color = ColorSequence.new(TINT)
	t.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.5, 0.45),
		NumberSequenceKeypoint.new(1, 1),
	})
	t.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(1, 0.2),
	})
	t.Enabled = false
	t.Parent = leg
	trailOf[model] = t
	return t
end

--- The air kick started on this character: the swing arc draws from the chamber to the over-spin.
function KickFx.swing(model: Model)
	if not SHOW.swing then
		return
	end
	local t = trail(model)
	if not t then
		return
	end
	local token = (tokenOf[model] or 0) + 1
	tokenOf[model] = token
	task.delay(ON_FROM, function()
		if tokenOf[model] ~= token or not t.Parent then
			return
		end
		t:Clear()
		t.Enabled = true
	end)
	task.delay(ON_UNTIL, function()
		if tokenOf[model] == token and t.Parent then
			t.Enabled = false
		end
	end)
end

local function emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	return e
end

--- A kick landed: the c9ez light-hit replica at `at`, its streak out the back along `direction` (kicker -> target).
function KickFx.hit(at: Vector3, direction: Vector3)
	if not SHOW.hit then
		return
	end
	local slow = math.max(KickFx.slow, 1)
	local dir = if direction.Magnitude > 1e-3 then direction.Unit else Vector3.new(0, -1, 0)
	local front = at - dir * FRONT_OFFSET
	local holder = Instance.new("Attachment")
	holder.Name = "KickHit"
	holder.WorldCFrame = CFrame.lookAt(front, front + dir)
	holder.Parent = Workspace.Terrain
	-- The streak sits behind the target, pointing on along the kick.
	local back = Instance.new("Attachment")
	back.Name = "KickHitBack"
	local level = Vector3.new(dir.X, 0, dir.Z)
	level = if level.Magnitude > 1e-3 then level.Unit else dir
	back.WorldCFrame = CFrame.lookAt(at + level * 1.8, at + level * 3)
	back.Parent = Workspace.Terrain

	local function d(
		heights: number
	): number -- body heights across -> Size (half the drawn diameter)
		return heights * H / 2
	end

	-- CORE: white-hot glow 0.5 H, shrinking to 0.35 H by 0.03 s and gone by 0.06 s, turning yellow.
	local core = emitter(holder, {
		Texture = CORE_TEXTURE,
		Speed = NumberRange.new(0),
		Lifetime = NumberRange.new(0.07),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, d(0.65)),
			NumberSequenceKeypoint.new(0.45, d(0.45)),
			NumberSequenceKeypoint.new(1, d(0.15)),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.7, 0.1),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Color = ColorSequence.new(HOT, WARM),
		LightEmission = 1,
		Brightness = 5,
		ZOffset = 4,
	})
	-- RAYS: thin lines through the centre at random angles (each gives two tips), uneven, tips to 0.6 H.
	local rays = emitter(holder, {
		Texture = NEEDLE_TEXTURE,
		Speed = NumberRange.new(0),
		Lifetime = NumberRange.new(0.05, 0.07),
		Rotation = NumberRange.new(0, 360),
		Squash = NumberSequence.new(-0.6), -- the needle is vertical: - squash makes it longer and thinner
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, d(0.9), d(0.3)),
			NumberSequenceKeypoint.new(0.4, d(1.1), d(0.3)),
			NumberSequenceKeypoint.new(1, d(0.8), d(0.3)),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.6, 0),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Color = ColorSequence.new(WARM),
		LightEmission = 0.25, -- mostly opaque: pure glow vanished over the light floor
		Brightness = 3,
		ZOffset = 3.9,
	})
	-- SOOT: a small dark spiky smoke behind the burst, on the upper side.
	local soot = emitter(holder, {
		Texture = SOOT_TEXTURE,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		EmissionDirection = Enum.NormalId.Top,
		Speed = NumberRange.new(1, 2),
		Lifetime = NumberRange.new(0.12 * 64 / 55),
		Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new(d(0.3)),
		Color = ColorSequence.new(SOOT),
		LightEmission = 0,
		ZOffset = -0.5,
	})
	-- RINGS: thin gold rings, tilted (each lies square to a random direction), 0.75 -> 0.9 H, gone by 0.08 s.
	local rings = emitter(holder, {
		Texture = RING_TEXTURE,
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(70, 70),
		Speed = NumberRange.new(0.01),
		Lifetime = NumberRange.new(0.035),
		Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, d(0.75) * RING_MARGIN),
			NumberSequenceKeypoint.new(1, d(0.9) * RING_MARGIN),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.6, 0.2),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Color = ColorSequence.new(PALE_GOLD),
		LightEmission = 1,
		Brightness = 3,
		ZOffset = 1.7,
	})
	-- STREAK: a dark tapered streak out the back of the target, along the kick, 0.8 H long.
	local streak = emitter(back, {
		Texture = STREAK_TEXTURE,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(6, 6),
		Speed = NumberRange.new(6, 8),
		Drag = 8,
		Lifetime = NumberRange.new(0.12),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, d(1.0)),
			NumberSequenceKeypoint.new(0.3, d(1.3)),
			NumberSequenceKeypoint.new(1, d(1.2)),
		}),
		Squash = NumberSequence.new(-3),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Color = ColorSequence.new(SOOT),
		LightEmission = 0,
		ZOffset = 0.5,
	})
	-- JAG: a small jagged spiky star in the core as it shrinks, 0.3 H.
	local jag = emitter(holder, {
		Texture = SPIKE_TEXTURE,
		Speed = NumberRange.new(0),
		Lifetime = NumberRange.new(0.06, 0.08),
		Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, d(0.7)),
			NumberSequenceKeypoint.new(1, d(0.4)),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.7, 0),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Color = ColorSequence.new(WARM),
		LightEmission = 1,
		Brightness = 6,
		ZOffset = 4.1,
	})

	for _, e in { core, rays, soot, rings, streak, jag } do
		e.TimeScale = 1 / slow
	end
	local function later(seconds: number, fn: () -> ())
		task.delay(seconds * slow, fn)
	end
	core:Emit(1)
	rays:Emit(9)
	later(0.03, function()
		rings:Emit(1)
		streak:Emit(1)
		jag:Emit(4)
	end)
	later(0.05, function()
		rings:Emit(1)
	end)
	later(0.5, function()
		holder:Destroy()
		back:Destroy()
	end)
end

return KickFx
