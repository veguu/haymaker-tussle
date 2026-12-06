--!strict
-- ClashFx - two small effects of a clash, BASIC and PLAIN, in the style (Fx/FxKit). All particles,
-- white only. Decoration on this client only: nothing here can collide, block a ray or affect gameplay.
--
-- vfx-12 (the user, 2026-11-14: basic effects, nothing green, "just make it plain ... this goes for
-- everything"): no colour and no black here either.
--
-- PULSE: one of the barrage's punches meeting in the middle. A small white-hot spot with six short
-- spikes round it, then a small thin ring opening from it. Small and quick: it is thrown many times
-- a second.
--
-- REPEL: a third fighter's punch bouncing off a clash. A cross flare for one frame (a long thin line
-- across and a shorter upright one, after xander22's "Projectiles", YouTube qbF1YPQFcEg, frames 377
-- and 1701), then a ring that widens and thins while an upright four-point star shrinks inside it
-- (after Hazaze's "Frigid Rush", YouTube 2fwT64lFtao, frames 164-179), white lines thrown back the
-- way the punch came from, and a few sparkles that sit and shrink.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local FxKit = require(script.Parent.FxKit)

local ClashFx = {}

-- 2026-12-05, the remake of every effect: the same two effects from library textures instead of the
-- self-drawn FxKit ones. Today PULSE is also what a landed counter shows (MoveController, DefenceResult);
-- a blocked hit has its own effect, BLOCK.
local Tex = {
	Arc = Lib.VsGroundWind.id, -- a thin broken circle of tapered crescents
	Glow = Lib.MxGlow.id, -- a soft round glow
	Streak = Lib.PfStreak.id, -- one thin streak
	Star = Lib.PfSparkle.id, -- a small four-point star
	Shock = Lib.MxBurstC.id, -- one soft blurred fan of strokes round an empty middle
	GlowRing = Lib.RingGlowWhite.id, -- one thick glowing ring
	FiveStar = Lib.VsStarFive.id, -- one solid five-point star, the cartoon kind
}
local fade, keys, curve = FxKit.fade, FxKit.keys, FxKit.curve

-- The pulse's spikes: angle (degrees), how far out the middle sits (studs), Size. Each is 2.55 times
-- its Size long, and its middle sits half that out, so its tail starts at the spot.
local PULSE_SPIKES = {
	{ 20, 1.2, 0.94 },
	{ 80, 0.7, 0.55 },
	{ 140, 1.4, 1.1 },
	{ 200, 0.8, 0.63 },
	{ 260, 1.1, 0.86 },
	{ 320, 0.75, 0.59 },
}

local pulses = FxKit.pool("HT_ClashPulseFx", 6, function(parent, add)
	local center = FxKit.hiddenPart("HT_ClashPulse", Vector3.new(0.2, 0.2, 0.2), parent)
	local at = FxKit.attach(center)

	-- 0 f. The white-hot spot.
	local core = add(at, "Core", Tex.Glow, 1, 0, keys(0, 1.1, 0.3, 1.5, 1, 0.7))
	core.Lifetime = NumberRange.new(0.06)
	core.Brightness = 3
	core.ZOffset = 1
	core.Transparency = fade(0, 0, 0.5, 0.15, 1, 1)

	-- 0 f. Six short spikes round it: full length at once, then shrinking away from the spot.
	local spikes =
		FxKit.placed(add, center, "Spike", PULSE_SPIKES, 0, -0.35, NumberRange.new(0.07, 0.12))
	for _, spike in spikes do
		spike.emitter.Texture = Tex.Streak
	end

	-- 1 f. The small thin ring, opening from the middle. A plain circle.
	local ring = add(at, "Ring", Tex.Arc, 1, 1, keys(0, 1.2, 0.5, 2.6, 1, 3.2))
	ring.Lifetime = NumberRange.new(0.1)
	ring.Rotation = NumberRange.new(0, 360)
	ring.Brightness = 1.5
	ring.Transparency = fade(0, 0.1, 0.5, 0.4, 1, 1)

	return { center = center, spikes = spikes }
end)

local repels = FxKit.pool("HT_ClashRepelFx", 3, function(parent, add)
	local center = FxKit.hiddenPart("HT_ClashRepel", Vector3.new(0.2, 0.2, 0.2), parent)
	local at = FxKit.attach(center)
	-- The thrown-back lines leave the whole of this part's front face.
	local lines = FxKit.hiddenPart("HT_ClashRepelLines", Vector3.new(1.6, 2.2, 0.2), parent)

	-- 0 f. The cue: a cross flare, one long thin line across and a shorter upright one.
	local across = add(at, "FlareAcross", Tex.Streak, 1, 0, keys(0, 2.6, 1, 2.2))
	across.Lifetime = NumberRange.new(0.07)
	across.Rotation = NumberRange.new(0)
	across.Squash = NumberSequence.new(-1.5) -- about 15 studs long
	across.Brightness = 3
	across.ZOffset = 1.5
	across.Transparency = fade(0, 0, 0.5, 0.1, 1, 1)
	local upright = add(at, "FlareUp", Tex.Streak, 1, 0, keys(0, 1.6, 1, 1.3))
	upright.Lifetime = NumberRange.new(0.07)
	upright.Rotation = NumberRange.new(90)
	upright.Squash = NumberSequence.new(-1.5) -- about 9 studs tall
	upright.Brightness = 2.5
	upright.ZOffset = 1.5
	upright.Transparency = fade(0, 0.1, 0.5, 0.25, 1, 1)

	-- 1 f. The ring: widens and thins while it fades. Kept small enough not to dip under the floor.
	local ring = add(at, "Ring", Tex.Arc, 1, 1, keys(0, 2.2, 0.4, 3.6, 1, 4.6))
	ring.Lifetime = NumberRange.new(0.27)
	ring.Rotation = NumberRange.new(0, 360)
	ring.Brightness = 2
	ring.Transparency = fade(0, 0.05, 0.5, 0.4, 1, 1)

	-- 1 f. The four-point star inside it, upright, shrinking as the ring grows.
	local star = add(at, "Star", Tex.Star, 1, 1, keys(0, 3, 0.3, 2.2, 1, 0))
	star.Lifetime = NumberRange.new(0.2)
	star.Rotation = NumberRange.new(0)
	star.Brightness = 3
	star.ZOffset = 1
	star.Transparency = fade(0, 0, 0.8, 0.1, 1, 1)

	-- 1 f. White lines thrown back the way the punch came from (about 8 studs long).
	local back = add(
		lines,
		"Back",
		Tex.Streak,
		6,
		1,
		curve(0, 1.4, 0.4, 0.25, 1.7, 0.5, 1, 1.2, 0.4),
		{ speed = NumberRange.new(20, 50) }
	)
	back.Orientation = Enum.ParticleOrientation.VelocityParallel
	back.EmissionDirection = Enum.NormalId.Front
	back.Lifetime = NumberRange.new(0.1, 0.15)
	back.Drag = 5
	back.Brightness = 2.2
	back.Squash = NumberSequence.new(-1.26)
	back.Transparency = fade(0, 0, 0.6, 0.1, 1, 1)

	-- 3 f. A few upright sparkles that sit where they are and shrink.
	local sparkles = add(
		at,
		"Sparkles",
		Tex.Star,
		4,
		3,
		curve(0, 0.5, 0.2, 0.2, 0.7, 0.25, 1, 0, 0),
		{ speed = NumberRange.new(6, 16) }
	)
	sparkles.SpreadAngle = Vector2.new(180, 180)
	sparkles.Drag = 12
	sparkles.Lifetime = NumberRange.new(0.2, 0.32)
	sparkles.Rotation = NumberRange.new(0)
	sparkles.Brightness = 3
	sparkles.ZOffset = 1.2
	sparkles.Transparency = fade(0, 0, 0.7, 0.1, 1, 1)

	return { center = center, lines = lines }
end)

-- BLOCK: a hit landing on a guard. From ONE reference, picked by the owner on 2026-12-05 ("C looks good
-- for the block"): the block in Jujutsu Shenanigans (PhonyCide's "[JJS FUNDAMENTALS] Blocking", YouTube
-- RpJWFrhU63g, 0:44; study/refs/vfx_block/C_zoom.jpg).
-- THE FIRST BUILD WAS WRONG: a fan of thirteen bright thin dashes. The owner: "the block fx looks nothing
-- like the reference, supposed to be faded and shouldnt be like sparks but rather a shockwave". What the
-- reference is: ONE soft, see-through puff of air shaped like a fan of blurred strokes round an empty
-- middle, a torso wide, that swells a little and fades in a quarter of a second. So this is one drawing
-- of exactly that (the library's soft radial burst), faded, and nothing else.
local blocks = FxKit.pool("HT_BlockFx", 4, function(parent, add)
	local center = FxKit.hiddenPart("HT_Block", Vector3.new(0.2, 0.2, 0.2), parent)
	local at = FxKit.attach(center)
	local wave = add(at, "Wave", Tex.Shock, 1, 0, keys(0, 1.4, 0.2, 2.1, 1, 2.5))
	wave.Lifetime = NumberRange.new(0.24)
	wave.Rotation = NumberRange.new(0, 360)
	wave.Color = ColorSequence.new(FxKit.SMOKE_GREY)
	wave.LightEmission = 0.3
	wave.Brightness = 2
	wave.Transparency = fade(0, 0.1, 0.4, 0.3, 1, 1)
	return { center = center }
end)

-- GUARD BREAK: a guard forced open. From ONE reference, sent by the owner on 2026-12-05 (rozie's "how to
-- get guardbreaks off | TYPE://SOUL", YouTube AlFtuHVxtQE, 13.9 to 15.3 s; the frames are
-- study/refs/vfx_block/gb_owner_moment_frames.jpg, gb_rings_zoom.jpg and gb_dizzy_zoom.jpg). The owner:
-- "the gb part is like red, with a dizzy circle above the head"; "the rings r on the torso not the head
-- btw, the dizzy circle is on the head".
-- Frame by frame: the whole body blooms soft pink for about a third of a second; as that fades two thin
-- glowing pink-red rings show round the TORSO, one inside the other, and close in a little as they go. Those two
-- pieces are here. The pink tint itself (a Highlight) and the yellow dizzy circle that rides on the head
-- for as long as the stun lasts are made by FxController, because they follow the body.
local breaks = FxKit.pool("HT_GuardBreakFx", 3, function(parent, add)
	local center = FxKit.hiddenPart("HT_GuardBreak", Vector3.new(0.2, 0.2, 0.2), parent)
	local chest = FxKit.attach(center)
	local glow = add(chest, "Bloom", Tex.Glow, 1, 0, keys(0, 2.6, 1, 3.2))
	glow.Lifetime = NumberRange.new(0.3)
	glow.Color = ColorSequence.new(Color3.fromRGB(255, 170, 190))
	glow.LightEmission = 0.8
	glow.Brightness = 1.6
	glow.ZOffset = 1
	glow.Transparency = fade(0, 0.35, 0.5, 0.55, 1, 1)
	-- The rings. The first build used a hairline circle that did not glow (the owner: "the rings are way
	-- to thin and dont glow"): these are the library's thick glowing ring, fully additive and bright.
	for index, wide in { 3.6, 2.4 } do
		local ring = add(chest, "Ring" .. index, Tex.GlowRing, 1, 8, keys(0, wide, 1, wide * 0.84))
		ring.Lifetime = NumberRange.new(0.25)
		ring.Color = ColorSequence.new(Color3.fromRGB(255, 50, 80))
		ring.LightEmission = 1
		ring.Brightness = 5
		ring.ZOffset = 1.5
		ring.Transparency = fade(0, 0.1, 0.6, 0, 1, 1)
	end
	return { center = center }
end)

-- DIZZY: what rides on the head of a fighter whose guard is broken, for as long as the stun lasts. From the
-- owner's Tom and Jerry picture (2026-12-05): yellow five-point stars going round the head on two thin pale
-- yellow circles, wider than the head. The owner, in order: "the yellow ring is supposed to not be a solid ring
-- but like the dizzy thing thats in cartoons like tom n jerry"; of the lines, "well yellow actually"; "stars a
-- little too big and the ring looks too flat. needs to wobble like the ref"; then "the rings shouldnt be
-- alligned, look at the ref the wobble is different for the two rings. and also the rings are too faint and
-- the stars are too dark yellow".
-- So there are TWO orbits, each its own: its own size, its own tip, its own wobble (the way it tips goes round
-- at its own speed, the second one the other way), with its own stars riding on it. They cross each other as
-- they go, like the two ellipses in the picture. Each circle is drawn on a thin unseen plate that is put on
-- its orbit every frame (a particle lying flat keeps the lie it was born with, so it cannot tip).
local DIZZY_ORBITS = {
	-- radius (studs), tilt (degrees), wobbles a second (negative = the other way), where the tip starts (degrees),
	-- turns a second of its stars, how many stars
	-- Both the same size and tipped nearly alike, a few degrees apart (the owner, of 22 and 15 degrees and two
	-- sizes: "the rings should both be the same size, and the different tilts shouldnt be THAT different.
	-- should be mostly horizontall aligned"; then, of 10 and 7 degrees, "dont make it TOO level ... make it like
	-- the ref u can see its not that different").
	{ radius = 1.45, tilt = 15, wobbles = 0.5, phase = 0, turns = 1.1, stars = 3 },
	{ radius = 1.45, tilt = 11, wobbles = -0.36, phase = 150, turns = -0.9, stars = 2 },
}
local DIZZY_RING_SHARE = 0.56 -- how much of the ring picture's width the ring itself spans
local DIZZY_YELLOW = Color3.fromRGB(255, 236, 80) -- the stars: a light, bright yellow ("too dark yellow" before)
local DIZZY_LINE = Color3.fromRGB(255, 228, 90)

--- The dizzy stars over `head` for `seconds`, riding on the head itself so they follow the body. They
--- remove themselves.
function ClashFx.dizzy(head: BasePart, seconds: number)
	local old = head:FindFirstChild("HT_Dizzy")
	if old then
		old:Destroy()
	end
	local life = math.clamp(seconds, 0.2, 6)
	local height = head.Size.Y / 2 + 0.45
	local holder = Instance.new("Attachment")
	holder.Name = "HT_Dizzy"
	holder.Position = Vector3.new(0, height, 0)
	holder.Parent = head

	local pieces: { ParticleEmitter } = {}
	local circles: { ImageLabel } = {}
	local seats: { Attachment } = {}
	local plates: { Part } = {}
	for index, orbit in DIZZY_ORBITS do
		-- the circle: the library's thick glowing ring, so it is plain to see ("too faint" as a hairline)
		local wide = orbit.radius * 2 / DIZZY_RING_SHARE
		local plate = Instance.new("Part")
		plate.Name = "HT_DizzyRing"
		plate.Anchored = true
		plate.CanCollide = false
		plate.CanQuery = false
		plate.CanTouch = false
		plate.CastShadow = false
		plate.Transparency = 1
		plate.Size = Vector3.new(wide, 0.05, wide)
		plate.CFrame = head.CFrame * CFrame.new(0, height, 0)
		for _, face in { Enum.NormalId.Top, Enum.NormalId.Bottom } do
			local sheet = Instance.new("SurfaceGui")
			sheet.Face = face
			sheet.CanvasSize = Vector2.new(256, 256)
			sheet.LightInfluence = 0
			sheet.Brightness = 2.2
			sheet.Parent = plate
			local circle = Instance.new("ImageLabel")
			circle.BackgroundTransparency = 1
			circle.Size = UDim2.fromScale(1, 1)
			circle.Image = Tex.GlowRing
			circle.ImageColor3 = DIZZY_LINE
			circle.ImageTransparency = 1
			circle.Parent = sheet
			table.insert(circles, circle)
		end
		plate.Parent = workspace
		plates[index] = plate

		local seat = Instance.new("Attachment")
		seat.Parent = holder
		seats[index] = seat
		for star = 1, orbit.stars do
			local angle = star / orbit.stars * math.pi * 2
			local spot = Instance.new("Attachment")
			spot.Position =
				Vector3.new(math.cos(angle) * orbit.radius, 0, math.sin(angle) * orbit.radius)
			spot.Parent = seat
			local made = Instance.new("ParticleEmitter")
			made.Name = "Star"
			made.Texture = Tex.FiveStar
			made.Rate = 0
			made.Speed = NumberRange.new(0)
			made.LockedToPart = true
			made.Lifetime = NumberRange.new(life)
			local big = 0.36 + ((star + index) % 2) * 0.1
			made.Size = fade(0, 0, 0.08, big, 0.85, big, 1, 0)
			made.Rotation = NumberRange.new(-20, 20)
			made.RotSpeed = NumberRange.new(70)
			made.Color = ColorSequence.new(DIZZY_YELLOW)
			made.LightEmission = 0.3
			made.LightInfluence = 0
			made.Brightness = 1.7
			made.Parent = spot
			table.insert(pieces, made)
		end
	end

	-- Thrown a moment after they are made: an emitter asked to emit in the frame it was created can show
	-- nothing (seen in play, 2026-12-05).
	task.defer(function()
		for _, piece in pieces do
			if piece.Parent then
				piece:Emit(1)
			end
		end
	end)

	-- The stars are locked to their spots, so turning a seat carries its stars round. Each orbit is tipped
	-- over, and the way it tips goes round at its own speed: that is its wobble.
	local started = os.clock()
	local turning: RBXScriptConnection
	turning = RunService.Heartbeat:Connect(function()
		local age = os.clock() - started
		if age > life + 0.3 or holder.Parent == nil or head.Parent == nil then
			turning:Disconnect()
			holder:Destroy()
			for _, plate in plates do
				plate:Destroy()
			end
			return
		end
		for index, orbit in DIZZY_ORBITS do
			local tip = math.rad(orbit.phase) + age * math.pi * 2 * orbit.wobbles
			local lie = CFrame.Angles(0, tip, 0) * CFrame.Angles(math.rad(orbit.tilt), 0, 0)
			seats[index].CFrame = lie * CFrame.Angles(0, age * math.pi * 2 * orbit.turns - tip, 0)
			plates[index].CFrame = head.CFrame * CFrame.new(0, height, 0) * lie
		end
		-- the circles come in over the first tenth of a second and go over the last half second
		local shown = math.clamp(age / 0.1, 0, 1) * math.clamp((life - age) / 0.5, 0, 1)
		for _, circle in circles do
			circle.ImageTransparency = 1 - shown
		end
	end)
end

--- A guard forced open, on a body whose chest is at `position`.
function ClashFx.guardBreak(position: Vector3)
	local rig = breaks.take()
	local center = rig.parts.center :: Part
	center.CFrame = CFrame.new(position)
	FxKit.fire(rig, 1)
end

--- A hit landing on a guard at `position`. `scale` and `show` are 1 if nil.
function ClashFx.block(position: Vector3, scale: number?, show: number?)
	local rig = blocks.take()
	local center = rig.parts.center :: Part
	center.CFrame = CFrame.new(position)
	FxKit.fire(rig, scale or 1, nil, nil, nil, show)
end

--- Two of a clash's punches meeting at `position`.
function ClashFx.pulse(position: Vector3)
	local rig = pulses.take()
	local center = rig.parts.center :: Part
	-- The spot's part is turned to the camera, so its spikes are laid out as the camera sees them,
	-- turned differently each time.
	center.CFrame = FxKit.screenAt(position)
	FxKit.arrange(rig.parts.spikes, 1, math.random() * 360, 1)
	FxKit.fire(rig, 1)
end

--- A punch bouncing off a clash at `position`, thrown back along `back` (toward whoever threw it).
function ClashFx.repel(position: Vector3, back: Vector3)
	local rig = repels.take()
	local way = FxKit.flat(back)
	local center = rig.parts.center :: Part
	local lines = rig.parts.lines :: Part
	center.CFrame = CFrame.lookAt(position, position + way)
	-- The lines are about 8 studs long, so their source sits half a line along.
	local from = position + way * 4
	lines.CFrame = CFrame.lookAt(from, from + way)
	FxKit.fire(rig, 1)
end

--- Builds every rig ahead of the first use, so the textures are loaded by then.
function ClashFx.preload()
	pulses.preload()
	repels.preload()
	blocks.preload()
	breaks.preload()
	-- The dizzy stars are made on the head when they are needed, so their textures are loaded here.
	task.spawn(function()
		pcall(function()
			ContentProvider:PreloadAsync({ Tex.GlowRing, Tex.FiveStar })
		end)
	end)
end

return ClashFx
