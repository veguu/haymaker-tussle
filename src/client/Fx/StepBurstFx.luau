--!strict
-- StepBurstFx - the burst on the floor under a hard step, a dash off the ground, a jump or a landing,
-- after the floor rings in Venomec's "Mumen Rider Combo" (YouTube 3R5WsLDp2f4; the launch at frames
-- 196-211, the landing at 258-292, the second launch at 327-343). All particles, white and grey only:
-- in the style (Fx/FxKit) a colourless shape on the floor means movement, never a hit.
--
-- THE BURST, frame by frame (1 f = 1/60 s), with the reference's measures (H = one character height):
--   0 f   a toothed white burst flat on the floor: 0.85 H wide, then 1.7, 2.5, 2.6, 2.7: very fast for
--         two frames, then a hard stop, fading from the third. With it a soft flash, 1.4 to 2.1 H.
--   1 f   a thin bright circle inside it, 0.7 to 1.2 H
--   3 f   a ticked ring that keeps spreading at a steady 0.2 H a frame while it fades (to 14 f)
--   6 f   three thin crescents lying inside the ring, the slowest thing here (to about 25 f)
--   5 f   a ring of smoke puffs, gone by half a second
-- Three speeds: the flash (2 frames), the ring (11) and the crescents (20).
--
-- vfx-11 (the user, 2026-11-14: the toothed burst and the ticked ring looked like "a drawing of the
-- sun"): both are plain thin circles now, and the extra inner circle is gone. What is left is two
-- rings at two speeds, three crescents and the smoke.
--
-- vfx-10: rebuilt on FxKit. The old one was drawn twice the reference's size (a particle is drawn
-- twice its Size across), turned its arcs at 420 degrees a second, and kept its smoke 0.75 s.
--
-- 2026-12-05, the remake of every effect: the same reference and nothing else, matched side by side
-- (study/refs/vfx_move/compare_floorburst_ref_left_ours_right.jpg), and built from library textures
-- instead of the self-drawn FxKit ones. What the reference's landing shows, zoomed: one thin white ring
-- that opens very fast and fades by 0.2 s, and inside it several thin bright crescents lying on the
-- floor that turn and widen slowly and are the last thing to go (about 0.45 s).
-- NOT BUILT, said plainly: the reference's faint smoke puffs round the rim. On this game's pale floor
-- the library's wisps were either invisible or read as grey scraps, so they were left out rather than
-- bolted on. A particle is drawn twice its Size across: the ring ends 2.6 character heights wide.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local FxKit = require(script.Parent.FxKit)

local StepBurstFx = {}

local Tex = {
	Ring = Lib.LibRing.id, -- one thin circle
	Crescent = Lib.VsGroundWind.id, -- a thin broken circle of tapered crescents
	Streak = Lib.PfStreak.id, -- one thin streak
	Wisp = Lib.WispTornGrey.id, -- flipbook, 4 x 4: a torn wisp of fog
}
local fade, keys, curve = FxKit.fade, FxKit.keys, FxKit.curve

local WIDTH = 9 -- of the part the heavy landing's pieces rise from, at scale 1
local LIFT = 0.6 -- the part sits this far above the floor
local FLOOR_REACH = 7 -- how far under the point a floor is looked for
local CRESCENTS = 4

local pool = FxKit.pool("HT_StepBurstFx", 6, function(parent, add)
	local floor = FxKit.hiddenPart("HT_StepBurst", Vector3.new(WIDTH, 0.2, WIDTH), parent)
	local ground = FxKit.attach(floor, Vector3.new(0, 0.15 - LIFT, 0))

	-- The ring: born wide, out very fast, gone in a fifth of a second.
	local ring =
		add(ground, "Ring", Tex.Ring, 1, 0, keys(0, 2.1, 0.15, 4.9, 1, 6.6), { flat = true })
	ring.Lifetime = NumberRange.new(0.2)
	ring.LockedToPart = true
	ring.LightEmission = 0.8
	ring.Brightness = 2
	ring.Transparency = fade(0, 0.1, 0.4, 0.35, 1, 1)

	-- The crescents inside it: each a little wider and a little longer-lived than the last, all turning
	-- the same way, so they read as one swirl that outlasts the ring.
	for index = 1, CRESCENTS do
		local arc = add(
			ground,
			"Crescent" .. index,
			Tex.Crescent,
			1,
			0,
			keys(0, 1.2 + index * 0.35, 0.15, 2 + index * 0.55, 1, 2.6 + index * 0.75),
			{ flat = true }
		)
		arc.Rotation = NumberRange.new(index * 115)
		arc.RotSpeed = NumberRange.new(150)
		arc.Lifetime = NumberRange.new(0.33 + index * 0.03)
		arc.LockedToPart = true
		arc.LightEmission = 0.8
		arc.Brightness = 2
		arc.Transparency = fade(0, 0.05, 0.5, 0.3, 1, 1)
	end

	-- A HEAVY LANDING ONLY (a body slammed into the floor): the same burst, plus thin white lines
	-- thrown up off the floor at once, and a few faint wisps of fog rising after them.
	local upLines = add(
		floor,
		"UpLines",
		Tex.Streak,
		7,
		0,
		curve(0, 0.9, 0.3, 0.25, 1.1, 0.35, 1, 0.8, 0.25),
		{ speed = NumberRange.new(25, 55), flag = "heavy" }
	)
	upLines.Orientation = Enum.ParticleOrientation.VelocityParallel
	upLines.EmissionDirection = Enum.NormalId.Top
	upLines.SpreadAngle = Vector2.new(28, 28)
	upLines.Lifetime = NumberRange.new(0.2, 0.3)
	upLines.Drag = 25
	upLines.Brightness = 2.2
	upLines.Transparency = fade(0, 0, 0.6, 0.1, 1, 1)
	local rising = add(
		floor,
		"RisingWisps",
		Tex.Wisp,
		5,
		0,
		curve(0, 1.4, 0.4, 0.15, 2.4, 0.7, 1, 3, 0.8),
		{ speed = NumberRange.new(10, 18), flag = "heavy" }
	)
	rising.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	rising.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	rising.EmissionDirection = Enum.NormalId.Top
	rising.SpreadAngle = Vector2.new(35, 35)
	rising.Color = ColorSequence.new(FxKit.SMOKE_GREY)
	rising.LightEmission = 0
	rising.Lifetime = NumberRange.new(0.4, 0.55)
	rising.Rotation = NumberRange.new(0, 360)
	rising.RotSpeed = NumberRange.new(-30, 30)
	rising.Drag = 8
	rising.Transparency = fade(0, 0.6, 0.6, 0.75, 1, 1)

	return { floor = floor }
end)

--- A burst on the floor under `position` (nothing if there's no floor within reach). `scale` is its
--- size against the reference's (1 = 2.7 character heights wide at its widest). heavy is a body
--- slammed into the floor: lines thrown up and a few faint wisps. `show` (0 to 1, 1 if nil) is how visible
--- it is: a slow or weak movement gets a smaller, fainter burst (Core/MoveFxScale).
function StepBurstFx.play(position: Vector3, scale: number, heavy: boolean?, show: number?)
	local at = FxKit.floorUnder(position, FLOOR_REACH)
	if not at then
		return
	end
	local rig = pool.take()
	local floor = rig.parts.floor :: Part
	floor.CFrame = CFrame.new(at + Vector3.new(0, LIFT, 0))
	floor.Size = Vector3.new(WIDTH * scale, 0.2, WIDTH * scale)
	FxKit.fire(rig, scale, nil, { heavy = heavy == true }, nil, show)
end

--- Builds every rig ahead of the first burst, so the textures are loaded by then.
function StepBurstFx.preload()
	pool.preload()
end

return StepBurstFx
