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

local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
	Ring = Lib.LibRing.id, -- one thin circle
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
-- pink-red rings show round the TORSO, one inside the other, and close in a little as they go. Those two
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
	for index, wide in { 1.7, 1.15 } do
		local ring = add(chest, "Ring" .. index, Tex.Ring, 1, 8, keys(0, wide, 1, wide * 0.8))
		ring.Lifetime = NumberRange.new(0.22)
		ring.Color = ColorSequence.new(Color3.fromRGB(255, 80, 115))
		ring.LightEmission = 0.5
		ring.Brightness = 2.5
		ring.ZOffset = 1.5
		ring.Transparency = fade(0, 0.3, 0.5, 0.1, 1, 1)
	end
	return { center = center }
end)

--- The dizzy circle of a broken guard: a thin pale-yellow ring lying flat just over `head`, with a few
--- small twinkles round it, riding on the head for `seconds` and then gone. Made on the head itself, so
--- it follows the body; it removes itself.
function ClashFx.dizzy(head: BasePart, seconds: number)
	local old = head:FindFirstChild("HT_Dizzy")
	if old then
		old:Destroy()
	end
	local life = math.clamp(seconds, 0.2, 6)
	local seat = Instance.new("Attachment")
	seat.Name = "HT_Dizzy"
	seat.Position = Vector3.new(0, head.Size.Y / 2 + 0.35, 0)
	seat.Parent = head
	local halo = Instance.new("ParticleEmitter")
	halo.Name = "Halo"
	halo.Texture = Tex.Ring
	halo.Rate = 0
	halo.Speed = NumberRange.new(0.01)
	halo.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	halo.EmissionDirection = Enum.NormalId.Top
	halo.LockedToPart = true
	halo.Lifetime = NumberRange.new(life)
	halo.Size = NumberSequence.new(0.8)
	halo.Color = ColorSequence.new(Color3.fromRGB(255, 208, 50))
	halo.LightEmission = 0.2
	halo.LightInfluence = 0
	halo.Brightness = 2.5
	halo.Transparency = fade(0, 1, 0.08, 0.1, 0.85, 0.1, 1, 1)
	halo.Parent = seat
	halo:Emit(1)
	for index = 1, 4 do
		local angle = index * math.pi / 2
		local spot = Instance.new("Attachment")
		spot.Position = Vector3.new(math.cos(angle) * 0.8, 0, math.sin(angle) * 0.8)
		spot.Parent = seat
		local twinkle = Instance.new("ParticleEmitter")
		twinkle.Name = "Twinkle"
		twinkle.Texture = Tex.Star
		twinkle.Rate = 3
		twinkle.Speed = NumberRange.new(0, 0.6)
		twinkle.SpreadAngle = Vector2.new(180, 180)
		twinkle.LockedToPart = true
		twinkle.Lifetime = NumberRange.new(0.25, 0.4)
		twinkle.Size = fade(0, 0, 0.3, 0.22, 1, 0)
		twinkle.Color = ColorSequence.new(Color3.fromRGB(255, 244, 190))
		twinkle.LightEmission = 1
		twinkle.LightInfluence = 0
		twinkle.Brightness = 3
		twinkle.Parent = spot
		task.delay(math.max(life - 0.3, 0), function()
			twinkle.Enabled = false
		end)
	end
	task.delay(life + 0.5, function()
		seat:Destroy()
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
end

return ClashFx
