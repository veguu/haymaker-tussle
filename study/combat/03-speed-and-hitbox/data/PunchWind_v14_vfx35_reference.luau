--!strict
-- PunchWind v14 - the punch's SWING. v12-v14 (2026-11-24) rebuild the release the way Roblox artists do (see the
-- RELEASE section); v11 rebuilt it from the 34-row effect list in
-- data/vfx_refs/swing_v11_draft.md (see the RELEASE section); the notes below describe v10, kept for its history.
-- The CHARGE is still v10's.
--
-- PunchWind v10 - the punch's SWING: its charge and its release, on every punch (hit or miss). The HIT effect is a
-- separate piece (owner, 2026-11-24: "i want the hit vfx to be separate from the swing vfx").
--
-- v9 (builds vfx-19..21) built its ring from cloud puffs, its hoops from comet arcs and its smoke from a few puff
-- pictures. The owner, 2026-11-24: "there may have been a bit of confusion regarding exactly what i wanted to
-- imitate, the ring is made up of clouds for some reason instead of being a textured beam, and the smoke is not
-- filling the punch as it should be alongside the streaks"; smoke "shouldnt be very opaque" and "looks just like an
-- image of a puff or cotton candy"; "dont use those comet/wisp things to imitate the rings, they need to be made
-- using beams"; "a higher amount of particles ... not just one specific texture fulfilling the job of
-- smoke/rings/streaks/glints but a combination of textures for each one"; "only some particles should shine/glow,
-- whereas others should be more dull and complementary like the smoke".
--
-- So v10 imitates the construction of two reference moments, layer by layer (vault "63 VFX Creation/VFX Reference
-- Library": V22 "Unreal 5 Punch VFX" 4.43-4.93 s and V20 "Unreal VFX Portfolio06 Fighter" 7.50-8.00 s; close-ups in
-- data/vfx_refs/R_particle_punch_ingredients.jpg), in the owner's white and pale blue:
--
--   job      built from                                                              glow?
--   SMOKE    40 faint particles filling the whole punch (two billows + strands),     dull
--            then 10 darker flecks as it breaks up
--   RING     one flat BEAM ring at the fist: a wide streaked band with a bright rim; half
--            a hairline beam ring on the rim; a short haze in the middle             glow (rim, haze)
--   HOOPS    thirteen thin BEAM arches, two strands each, down the path, hairline textures (2 and 3         glow
--            strands), every one a different size, tilt and arc
--   STREAKS  a soft white-hot core beam + ten tapered streaks (two textures)         glow
--   GLINTS   a small star and core at the fist, then stars, dots and diamonds        glow
--            thrown from the fist and from the far end
--   CHARGE   a pale glow on the fist, three hairline arcs spiralling into it,
--            four sparks drawn in, a little smoke gathering
--
-- No meshes, no cloud puffs, no wisps, no comet arcs as rings. Owner rules kept: white leads with a pale blue beside
-- it, no "sun", no black lines, forward and never down, every direction, size and rotation set on purpose (no
-- random ranges: the spread comes from fixed tables and the golden angle).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Study")
local Config = require(Shared:WaitForChild("Config"))

local PunchWind = {}
PunchWind.hold = false -- tests only: freezes every playing effect in place

local WHITE = Color3.fromRGB(255, 255, 255)
-- The same pale blue, deeper, for additive layers: at LightEmission 1 the pale tint washed out to pure white
-- (vfx-17, measured from captures), so tinted layers use this at LightEmission 0.6.
local TINT = Color3.fromRGB(140, 214, 255)
local SMOKE = Color3.fromRGB(222, 231, 244) -- dull: never additive
local RELEASE_TIME = 0.85 -- the violet streak bands are the last to go (0.8 s)
-- The whole swing's size (vfx-17 at 1 was "too small", owner 2026-11-24). Config.Vfx.SwingScale overrides it.
local S: number = (Config.Vfx :: any).SwingScale or 1.6
local GOLDEN = math.rad(137.508)

local function now(): number
	return Workspace:GetServerTimeNow()
end
local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end
local function easeOut(x: number): number
	x = clamp01(x)
	return 1 - (1 - x) ^ 3
end
local function seq(points: { { number } }): NumberSequence
	local kps = {}
	for _, p in points do
		table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2]))
	end
	return NumberSequence.new(kps)
end
--- A size sequence in studs, scaled by S.
local function sizes(points: { { number } }): NumberSequence
	local kps = {}
	for _, p in points do
		table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2] * S))
	end
	return NumberSequence.new(kps)
end

local holder: Folder? = nil
local function folder(): Folder
	local f = holder
	if f and f.Parent then
		return f
	end
	local nf = Instance.new("Folder")
	nf.Name = "StudyPunchWind"
	nf.Parent = Workspace
	holder = nf
	return nf
end

local function anchor(): BasePart
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.Parent = folder()
	return p
end

local function attach(parent: BasePart, cf: CFrame?): Attachment
	local a = Instance.new("Attachment")
	if cf then
		a.CFrame = cf
	end
	a.Parent = parent
	return a
end

local function emitter(parent: Attachment, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = 0
	e.EmissionDirection = Enum.NormalId.Front
	e.SpreadAngle = Vector2.zero
	e.Speed = NumberRange.new(0)
	e.Rotation = NumberRange.new(0)
	e.RotSpeed = NumberRange.new(0)
	e.LightEmission = 1
	e.LightInfluence = 0
	e.LockedToPart = true
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	return e
end

type Arc = { beam: Beam, a0: Attachment, a1: Attachment }

local function beam(hub: BasePart, texture: string, colour: Color3, emission: number): Arc
	local a0 = attach(hub)
	local a1 = attach(hub)
	local b = Instance.new("Beam")
	b.Attachment0 = a0
	b.Attachment1 = a1
	b.Texture = texture
	b.TextureMode = Enum.TextureMode.Stretch
	b.TextureLength = 1
	b.FaceCamera = true
	b.Segments = 10
	b.LightEmission = emission
	b.LightInfluence = 0
	b.Color = ColorSequence.new(colour)
	b.Transparency = NumberSequence.new(1)
	b.Parent = hub
	return { beam = b, a0 = a0, a1 = a1 }
end

--- Puts `a` on a circle of radius `rad` at angle `ang` in `plane`'s XY plane, its X axis along the circle, so a beam
--- between two such points bends round the circle (CurveSize = arcHandle). `flat` turns the attachment so a beam
--- that does NOT face the camera lies flat in the circle's plane, a flat band (measured in Studio, 2026-11-24: Y
--- along the circle's axis gives a cylinder wall, Y along the radius gives the flat band).
local function arcPoint(a: Attachment, plane: CFrame, ang: number, rad: number, flat: boolean?)
	local radial = Vector3.new(math.cos(ang), math.sin(ang), 0)
	local tangent = Vector3.new(-math.sin(ang), math.cos(ang), 0)
	a.CFrame = plane
		* CFrame.fromMatrix(radial * rad, tangent, if flat then radial else Vector3.new(0, 0, 1))
end
local function arcHandle(sweep: number, rad: number): number
	return 4 / 3 * math.tan(sweep / 4) * rad
end

--- One curved beam along a circle from `lead - sweep` to `lead`.
local function setArc(
	arc: Arc,
	plane: CFrame,
	lead: number,
	sweep: number,
	rad: number,
	alpha: number,
	flat: boolean?
)
	arcPoint(arc.a0, plane, lead - sweep, rad, flat)
	arcPoint(arc.a1, plane, lead, rad, flat)
	arc.beam.CurveSize0 = arcHandle(sweep, rad)
	arc.beam.CurveSize1 = arcHandle(sweep, rad)
	arc.beam.Transparency = NumberSequence.new(alpha)
end

--- A particle that leaves `at` along its look direction and brakes to a stop `dist` away as it dies.
--- Call the returned function once the attachment is placed (the brake is set in world space at that moment).
local function braked(
	at: Attachment,
	dist: number,
	life: number,
	props: { [string]: any }
): () -> ()
	local v0 = 2 * dist / life
	props.Lifetime = NumberRange.new(life)
	props.Speed = NumberRange.new(v0)
	props.LockedToPart = false
	local e = emitter(at, props)
	return function()
		e.Acceleration = -at.WorldCFrame.LookVector * (v0 / life)
		e:Emit(1)
	end
end

--- Where the punching fist is and which way the punch goes: -Z of the result is the punch line.
local function fistFrame(model: Model, root: BasePart): CFrame
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local arm = model:FindFirstChild("Right Arm") :: BasePart?
	local pos = if arm
		then (arm.CFrame * CFrame.new(0, -1, 0)).Position
		else (root.CFrame * CFrame.new(1.5, 0.5, -1.2)).Position
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
	return CFrame.lookAt(pos, pos + flat)
end

--- Runs `frame(t)` every rendered frame for `duration` seconds, then destroys `made`. Returns a stop function.
local function run(
	duration: number,
	made: { Instance },
	frame: (number) -> (),
	timeScale: number?
): () -> ()
	local conn: RBXScriptConnection? = nil
	local function stop()
		if conn then
			conn:Disconnect()
			conn = nil
		end
		for _, x in made do
			x:Destroy()
		end
	end
	local clock0 = os.clock()
	conn = RunService.RenderStepped:Connect(function()
		if PunchWind.hold then
			return
		end
		local t = (os.clock() - clock0) * (timeScale or 1)
		if t > duration then
			stop()
			return
		end
		frame(t)
	end)
	frame(0)
	return stop
end

local function onceAt(
	fired: { [string]: boolean },
	name: string,
	t: number,
	at: number,
	fn: () -> ()
)
	if not fired[name] and t >= at then
		fired[name] = true
		fn()
	end
end

--- The dull smoke look shared by every smoke particle: never additive, mostly see-through.
--- `thin` is how see-through it is at its densest (0.7 = 70% see-through).
local function smokeProps(
	texture: string,
	size: number,
	turn: number,
	spin: number,
	thin: number
): { [string]: any }
	return {
		Texture = texture,
		Rotation = NumberRange.new(turn),
		RotSpeed = NumberRange.new(spin),
		Size = sizes({ { 0, 0.7 * size }, { 0.3, 1.0 * size }, { 1, 1.4 * size } }),
		Transparency = seq({
			{ 0, math.min(thin + 0.1, 0.97) },
			{ 0.2, thin },
			{ 0.6, math.min(thin + 0.12, 0.98) },
			{ 1, 1 },
		}),
		Color = ColorSequence.new(SMOKE),
		LightEmission = 0,
		LightInfluence = 0.3,
		ZOffset = -1, -- behind the bright layers, so they read through it
	}
end

-- CHARGE: hairline arcs spiralling into the fist: (start angle deg, radius share, plane tilt about X, about Y).
local CHARGE_ARCS = { { 20, 1.0, 0, 0 }, { 150, 0.85, 28, 0 }, { 265, 0.7, 0, -30 } }
-- Sparks drawn in to the fist: (direction they come FROM: yaw deg, pitch deg), moment as a share of the windup.
local CHARGE_SPARKS = { { 40, 25, 0.05 }, { -60, 10, 0.3 }, { 150, 40, 0.5 }, { -140, -5, 0.7 } }

local charging: { [Model]: () -> () } = {}

--- The charge on `model`'s fist for `duration` seconds (the windup). A cancel or the release stops it.
function PunchWind.charge(model: Model, duration: number, timeScale: number?)
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local old = charging[model]
	if old then
		old()
	end
	local V = Config.Vfx
	local made: { Instance } = {}
	local hub = anchor()
	table.insert(made, hub)

	-- The glow, re-lit every 0.04 s so it stays on the moving fist.
	local glow = emitter(attach(hub), {
		Texture = V.Core,
		Size = sizes({ { 0, 1.3 }, { 1, 1.9 } }),
		Lifetime = NumberRange.new(0.12),
		Transparency = seq({ { 0, 0.3 }, { 0.5, 0.5 }, { 1, 1 } }),
		Color = ColorSequence.new(TINT),
		LightEmission = 0.6,
	})
	-- A little dull smoke gathering on the fist.
	local gather = emitter(attach(hub), smokeProps(V.SmokeA, 0.9, 40, 60, 0.72))
	gather.Lifetime = NumberRange.new(0.2)
	-- The hairline arcs.
	local arcs = {}
	for i, c in CHARGE_ARCS do
		local arc = beam(hub, if i == 2 then V.Hair3 else V.Hair2, WHITE, 0.8)
		arc.beam.Width0 = 0.1 * S
		arc.beam.Width1 = 0.3 * S
		table.insert(arcs, {
			arc = arc,
			start = math.rad(c[1]),
			r = c[2],
			plane = CFrame.Angles(math.rad(c[3]), math.rad(c[4]), 0),
		})
	end
	local ARC_SWEEP = math.rad(125)
	-- Sparks: each starts 1.5 studs out and is drawn in, stopping on the fist.
	local sparks = {}
	for _, s in CHARGE_SPARKS do
		local out = CFrame.Angles(0, math.rad(s[1]), 0) * CFrame.Angles(math.rad(s[2]), 0, 0)
		-- The attachment sits out on that direction, looking back at the fist.
		local a = attach(hub, out * CFrame.new(0, 0, -1.5 * S) * CFrame.Angles(0, math.pi, 0))
		local fire = braked(a, 1.5 * S, 0.1, {
			Texture = V.Star,
			Size = sizes({ { 0, 0.5 }, { 1, 0.15 } }),
			Transparency = seq({ { 0, 0.1 }, { 0.8, 0 }, { 1, 1 } }),
			Color = ColorSequence.new(WHITE),
			ZOffset = 0.6,
		})
		table.insert(sparks, { at = s[3], fire = fire })
	end

	local fired: { [string]: boolean } = {}
	local stop: () -> ()
	stop = run(duration, made, function(t: number)
		if not root.Parent then
			return
		end
		local k = clamp01(t / math.max(duration, 1e-3))
		hub.CFrame = fistFrame(model, root)
		for i = 0, math.floor(duration / 0.04) do
			onceAt(fired, "glow" .. i, t, i * 0.04, function()
				glow:Emit(1)
				gather:Emit(1)
			end)
		end
		for i, s in sparks do
			onceAt(fired, "spark" .. i, t, s.at * duration, s.fire)
		end
		-- Each arc turns 220 degrees while its circle closes from 1.7 to 0.5 studs: a spiral INTO the fist.
		for _, c in arcs do
			local rad = c.r * (1.7 - 1.2 * easeOut(k)) * S
			setArc(c.arc, c.plane, c.start + math.rad(220) * k, ARC_SWEEP, rad, 0.05 + 0.2 * k)
		end
	end, timeScale)
	charging[model] = function()
		stop()
		charging[model] = nil
	end
end

function PunchWind.stopCharge(model: Model)
	local stop = charging[model]
	if stop then
		stop()
	end
end

-- v14 RELEASE (2026-11-24). Built the way the Roblox tutorials build effects (vault "63 VFX Creation/How Roblox VFX
-- Is Built - From 18 Tutorials"): one emitter or beam per job, library textures (study only), emitted once on the
-- strike. Main model: V20 (the orange reference). Monochrome: mostly WHITE and GREY, black only as thin highlight
-- streaks. v13 notes (owner, 2026-11-24): the centre beam "sorta like a laser", symmetrical and thinner; keep the
-- white flash AND the streak lines; rings grow slowly while fading, beams and streaks lengthen, thin and fade; rings
-- faint (an envelope, not the main read), smallest at the ends and biggest in the middle, symmetrical; sparks smaller,
-- thinner, more drag; "<" funnels of streaks with their point on the axis and their opening round the beam, at the
-- fist and along the beam.
local TweenService = game:GetService("TweenService")
local PATH = 4.4 -- studs before S: how far ahead of the fist the swing reaches
local HOOPS = 5
local HOOP_R = 1.3 -- studs before S: the middle hoop's radius
local K = S / 1.6 -- particle sizes in the table are studs at the default swing scale
local GREY = Color3.fromRGB(178, 182, 190)
local LIGHT_GREY = Color3.fromRGB(214, 216, 222)
local BLACK = Color3.fromRGB(16, 16, 20)

--- A size curve from { time, studs, envelope? } points, scaled by K.
local function sizeK(points: { { number } }): NumberSequence
	local kps = {}
	for _, p in points do
		table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2] * K, (p[3] or 0) * K))
	end
	return NumberSequence.new(kps)
end

type Layer = {
	name: string,
	at: Vector3, -- studs before S, in the fist's frame (-Z = the punch)
	dir: Vector3, -- emission direction in the same frame
	count: number,
	delay: number?,
	props: { [string]: any },
}

local function layers(): { Layer }
	local V = Config.Vfx :: any
	local mid = Vector3.new(0, 0, -PATH / 2)
	local fwd = Vector3.new(0, 0, -1)
	local list: { Layer } = {}
	local function add(l: Layer)
		table.insert(list, l)
	end
	local flat = Enum.ParticleOrientation.VelocityPerpendicular
	local along = Enum.ParticleOrientation.VelocityParallel
	local flip = Enum.ParticleFlipbookLayout.Grid4x4
	local once = Enum.ParticleFlipbookMode.OneShot

	-- A. WHITE FLASH (kept: "please dont drop the white flash"): a bloom at the fist and a flash line down the punch.
	add({
		name = "Bloom",
		at = Vector3.new(0, 0, -0.5),
		dir = fwd,
		count = 1,
		props = {
			Texture = V.LibGlow,
			Size = sizeK({ { 0, 2.4 }, { 0.4, 2.9 }, { 1, 3.0 } }),
			Transparency = seq({ { 0, 0 }, { 0.5, 0.3 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.05),
			Brightness = 4,
			ZOffset = 3,
		},
	})
	add({
		name = "FlashLine",
		at = mid,
		dir = fwd,
		count = 1,
		props = {
			Texture = V.LibLight,
			Orientation = along,
			Rotation = NumberRange.new(90),
			Speed = NumberRange.new(0.01),
			Size = sizeK({ { 0, 8.5 }, { 1, 9.5 } }),
			Transparency = seq({ { 0, 0 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.05),
			Brightness = 4,
			ZOffset = 2,
		},
	})
	add({
		name = "Core",
		at = Vector3.zero,
		dir = fwd,
		count = 1,
		props = {
			Texture = V.LibGlowHot,
			Size = sizeK({ { 0, 1.2 }, { 0.4, 1.0 }, { 1, 0.5 } }),
			Transparency = seq({ { 0, 0 }, { 0.6, 0.3 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.12),
			Brightness = 4,
			ZOffset = 4,
		},
	})

	-- B. SPARKS: smaller, thinner, more drag. A small starburst of needles at the core (V20 at 0.07 s), one dark.
	for i = 1, 8 do
		local y = 1 - 2 * (i - 0.5) / 8
		local r = math.sqrt(1 - y * y)
		local a = i * GOLDEN
		local dark = i == 6
		add({
			name = "Needles" .. i,
			at = Vector3.zero,
			dir = Vector3.new(math.cos(a) * r, y, math.sin(a) * r),
			count = 2,
			delay = 0.02,
			props = {
				Texture = V.LibLensLine,
				Orientation = along,
				SpreadAngle = Vector2.new(10, 10),
				Speed = NumberRange.new(24, 34),
				Drag = 20,
				LockedToPart = false,
				Size = sizeK({ { 0, 0.9, 0.3 }, { 1, 0 } }),
				Transparency = seq({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.12),
				Color = ColorSequence.new(if dark then BLACK else WHITE),
				Brightness = if dark then 0 else 3,
				LightEmission = if dark then 0 else 0.7,
				ZOffset = 3,
			},
		})
	end
	add({
		name = "Dashes",
		at = Vector3.new(0, 0.3, -0.4),
		dir = Vector3.new(0.25, 0.8, -0.55),
		count = 10,
		delay = 0.06,
		props = {
			Texture = V.LibSpark,
			Orientation = along,
			Rotation = NumberRange.new(-90),
			SpreadAngle = Vector2.new(14, 14),
			Speed = NumberRange.new(35, 55),
			Drag = 9,
			Acceleration = Vector3.new(0, -12, 0),
			LockedToPart = false,
			Size = sizeK({ { 0, 0.35, 0.15 }, { 1, 0 } }),
			Squash = seq({ { 0, -0.6 }, { 1, -1.2 } }),
			Transparency = seq({ { 0, 1 }, { 0.1, 0 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.3, 0.45),
			Color = ColorSequence.new(WHITE, GREY),
			Brightness = 3,
			ZOffset = 2,
		},
	})
	add({
		name = "DarkChips",
		at = Vector3.new(0, 0, -0.3),
		dir = Vector3.new(0, 0.5, -1),
		count = 3,
		delay = 0.05,
		props = {
			Texture = V.LibDot,
			SpreadAngle = Vector2.new(45, 45),
			Speed = NumberRange.new(25, 35),
			Drag = 6,
			Acceleration = Vector3.new(0, -40, 0),
			LockedToPart = false,
			Size = sizeK({ { 0, 0.25 }, { 1, 0.2 } }),
			Transparency = seq({ { 0, 0 }, { 0.8, 0 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.45),
			Color = ColorSequence.new(BLACK),
			Brightness = 0,
			LightEmission = 0,
		},
	})

	-- C. RING AT THE FIST: faint, growing slowly while fading; the faded bigger ring kept ("a nice touch").
	add({
		name = "RingWall",
		at = Vector3.zero,
		dir = fwd,
		count = 1,
		delay = 0.03,
		props = {
			Texture = V.LibWindTorn,
			Orientation = flat,
			Speed = NumberRange.new(0.001),
			Size = sizeK({ { 0, 3.8 }, { 1, 4.4 } }),
			Transparency = seq({ { 0, 0.65 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.4),
			Color = ColorSequence.new(LIGHT_GREY),
			Brightness = 1.5,
			LightEmission = 0.2,
			ZOffset = 1,
		},
	})
	add({
		name = "RingEdge",
		at = Vector3.zero,
		dir = fwd,
		count = 1,
		delay = 0.03,
		props = {
			Texture = V.LibRing,
			Orientation = flat,
			Speed = NumberRange.new(0.001),
			Size = sizeK({ { 0, 3.6 }, { 1, 4.4 } }),
			Transparency = seq({ { 0, 0.25 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.35),
			Brightness = 4,
			LightEmission = 0,
			ZOffset = 1.5,
		},
	})
	add({
		name = "BigRing",
		at = Vector3.new(0, 0, 0.3),
		dir = fwd,
		count = 1,
		delay = 0.03,
		props = {
			Texture = V.LibShockFlip,
			FlipbookLayout = flip,
			FlipbookMode = once,
			Orientation = flat,
			Speed = NumberRange.new(0.001),
			Size = sizeK({ { 0, 3.4 }, { 1, 4.4 } }), -- 5.4 was a milky disc from 3/4 (vfx-34)
			Transparency = seq({ { 0, 0.72 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.2),
			Color = ColorSequence.new(LIGHT_GREY),
			Brightness = 1.5,
		},
	})

	-- D. GRAIN along the floor side of the beam; specks off the hoops; the smoke line inside them.
	add({
		name = "Grain",
		at = Vector3.new(0, -0.35, -0.4),
		dir = fwd,
		count = 16,
		delay = 0.03,
		props = {
			Texture = V.LibDot,
			SpreadAngle = Vector2.new(6, 6),
			Speed = NumberRange.new(20, 40),
			Drag = 6,
			LockedToPart = false,
			Size = sizeK({ { 0, 0.12 }, { 1, 0.06 } }),
			Transparency = seq({ { 0, 0 }, { 0.7, 0.2 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.25),
			Color = ColorSequence.new(LIGHT_GREY),
			Brightness = 3,
		},
	})
	for i = 1, HOOPS do
		local at = Vector3.new(0, 0, -(0.8 + (i - 1) * 0.85))
		add({
			name = "Smoke" .. i,
			at = at,
			dir = Vector3.new(0, 0.3, -1),
			count = 2,
			props = {
				Texture = V.LibSmokeFlip,
				FlipbookLayout = flip,
				FlipbookMode = once,
				SpreadAngle = Vector2.new(90, 90),
				Speed = NumberRange.new(1, 2),
				Drag = 2,
				LockedToPart = false,
				Rotation = NumberRange.new(i * 47),
				Size = sizeK({ { 0, 1.1 }, { 1, 1.5 } }),
				Transparency = seq({ { 0, 0.3 }, { 0.4, 0.4 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.5),
				Color = ColorSequence.new(LIGHT_GREY),
				Brightness = 0.8,
				LightEmission = 0,
				ZOffset = -1,
			},
		})
	end

	-- E. EXTRAS: two glass shards, rising embers.
	for i, s in { { Vector3.new(0.4, 1.2, -1.7), 10 }, { Vector3.new(-0.5, -0.1, -1.6), 60 } } do
		add({
			name = "Shard" .. i,
			at = s[1],
			dir = fwd,
			count = 1,
			delay = 0.1,
			props = {
				Texture = V.LibSpike,
				Rotation = NumberRange.new(s[2]),
				Size = sizeK({ { 0, 1.4 }, { 1, 1.4 } }), -- 2.4 stood up like a blade (vfx-34)
				Transparency = seq({ { 0, 0.4 }, { 0.6, 0.5 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.3),
				Brightness = 2,
				ZOffset = 2,
			},
		})
	end
	add({
		name = "Embers",
		at = mid + Vector3.new(0, 0.6, 0),
		dir = Vector3.new(0, 1, 0.01),
		count = 6,
		delay = 0.2,
		props = {
			Texture = V.LibDot,
			SpreadAngle = Vector2.new(40, 40),
			Speed = NumberRange.new(3, 6),
			Drag = 3,
			LockedToPart = false,
			RotSpeed = NumberRange.new(200),
			Size = sizeK({ { 0, 0.25 }, { 1, 0.15 } }),
			Transparency = seq({ { 0, 0 }, { 0.7, 0.2 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.4),
			Brightness = 4,
		},
	})
	return list
end

-- Beam looks: (texture, colour, LightEmission, Brightness). Black stays black (LightEmission 0).
type Look = { tex: string, colour: Color3, emission: number, bright: number }
local W, G, B = 1, 2, 3 -- white, grey, black look indices

--- LASER strands round the core, each bowed the SAME at both ends so the bundle is symmetric about its middle:
--- (angle deg, bow, width, look). Mostly white and grey; one thin black highlight.
local LASER = {
	{ 0, 0.32, 0.1, W },
	{ 60, 0.3, 0.09, G },
	{ 120, 0.32, 0.1, W },
	{ 180, 0.3, 0.09, G },
	{ 240, 0.32, 0.1, W },
	{ 300, 0.3, 0.05, B },
}
--- STREAK LINES (kept: "please dont drop ... the streak lines"): straight lines along the punch round the laser:
--- (angle deg, radius, width, look).
local STREAKS = {
	{ 30, 0.36, 0.11, W },
	{ 90, 0.42, 0.08, G },
	{ 150, 0.36, 0.11, W },
	{ 210, 0.42, 0.08, G },
	{ 270, 0.38, 0.11, W },
	{ 330, 0.4, 0.035, B },
}
--- "<" FUNNELS: streaks whose point is on the axis and whose opening is round the beam, at the fist and along the beam,
--- each a little later than the one before so they grow along it: (start ahead of the fist, length, half-angle deg,
--- count, delay, width at the open end).
local FUNNELS = {
	{ 0.15, 2.4, 16, 12, 0, 0.16 }, -- 0.09 did not read (vfx-34)
	{ 1.4, 1.6, 13, 8, 0.04, 0.12 },
	{ 2.6, 1.5, 12, 8, 0.08, 0.12 },
	{ 3.8, 1.3, 11, 8, 0.12, 0.1 },
}
--- HOOP strands (faint envelope): (radius share, tilt deg about X for depth, width, look, transparency at the start).
local HOOP_STRANDS =
	{ { 1.0, 0, 0.32, W, 0.55 }, { 1.06, 5, 0.22, G, 0.65 }, { 0.95, -5, 0.06, B, 0.6 } }

--- The release on `model`: every particle layer emitted once at the strike, on a hub welded to the puncher; every beam
--- set once and then driven by ONE tween each (of a NumberValue: lengthen, thin and fade for beams and streaks; grow
--- slowly and fade for the hoops). `freezeAt` (tests only) stops the particles; `timeScale` (tests only) slows it all.
function PunchWind.release(model: Model, freezeAt: number?, timeScale: number?): { Instance }
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return {}
	end
	PunchWind.stopCharge(model)
	local V = Config.Vfx :: any
	local ts = timeScale or 1
	local hub = Instance.new("Part")
	hub.Name = "SwingHub"
	hub.Anchored = false
	hub.Massless = true
	hub.CanCollide = false
	hub.CanQuery = false
	hub.CanTouch = false
	hub.CastShadow = false
	hub.Transparency = 1
	hub.Size = Vector3.new(0.2, 0.2, 0.2)
	hub.CFrame = fistFrame(model, root)
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = hub
	weld.Part1 = root
	weld.Parent = hub
	hub.Parent = folder()

	-- Particles.
	local emitters: { ParticleEmitter } = {}
	for _, l in layers() do
		local p = l.at * S
		local up = if math.abs(l.dir.Unit.Y) > 0.98 then Vector3.zAxis else Vector3.yAxis
		local a = attach(hub, CFrame.lookAt(p, p + l.dir, up))
		a.Name = l.name
		local e = emitter(a, l.props)
		e.Name = l.name
		e:SetAttribute("EmitCount", l.count)
		e:SetAttribute("EmitDelay", l.delay or 0)
		e.TimeScale = ts
		table.insert(emitters, e)
	end
	for _, e in emitters do
		local delay = (e:GetAttribute("EmitDelay") :: number) / ts
		local function fire()
			if e.Parent then
				e:Emit(e:GetAttribute("EmitCount") :: number)
			end
		end
		if delay > 0 then
			task.delay(delay, fire)
		else
			fire()
		end
	end

	-- Beams.
	local looks: { Look } = {
		{ tex = V.LibBeamWisp, colour = WHITE, emission = 0.85, bright = 3 }, -- 0.6 / 1.5 barely showed (vfx-34)
		{ tex = V.LibBeamTorn, colour = LIGHT_GREY, emission = 0.45, bright = 1.6 },
		{ tex = V.LibBeamWisp, colour = BLACK, emission = 0, bright = 0 },
	}
	local function styled(look: Look, w0: number, w1: number): Arc
		local b = beam(hub, look.tex, look.colour, look.emission)
		b.beam.Brightness = look.bright
		b.beam.TextureSpeed = 3
		b.beam.Segments = 16
		b.beam.Width0 = w0 * S
		b.beam.Width1 = w1 * S
		b.beam.Transparency = NumberSequence.new(1)
		return b
	end
	--- Runs `update(k)` for k from 0 to 1: shown at k = 0 after `delay`, then one tween of a NumberValue over `life`
	--- after a `hold`.
	local function drive(delay: number, hold: number, life: number, update: (number) -> ())
		local v = Instance.new("NumberValue")
		v.Parent = hub
		v.Changed:Connect(function(k: number)
			update(k)
		end)
		task.delay(delay / ts, function()
			if not hub.Parent then
				return
			end
			update(0)
			local info = TweenInfo.new(
				life / ts,
				Enum.EasingStyle.Quad,
				Enum.EasingDirection.Out,
				0,
				false,
				hold / ts
			)
			TweenService:Create(v, info, { Value = 1 }):Play()
		end)
	end
	--- Lengthen by `grow` studs, thin to `thin` of the width, fade from `alpha` (fade speeds up toward the end).
	local function streakFade(
		b: Arc,
		p1: Vector3,
		dir: Vector3,
		grow: number,
		w0: number,
		w1: number,
		alpha: number,
		thin: number
	)
		return function(k: number)
			b.a1.Position = p1 + dir * grow * k
			local w = 1 - (1 - thin) * k
			b.beam.Width0 = w0 * w * S
			b.beam.Width1 = w1 * w * S
			b.beam.Transparency = NumberSequence.new(alpha + (1 - alpha) * k ^ 1.5)
		end
	end

	local fwd = Vector3.new(0, 0, -1)
	local p0 = Vector3.new(0, 0, -0.2) * S
	local p1 = Vector3.new(0, 0, -(PATH + 0.4)) * S
	-- LASER: a white core and six bowed strands, symmetric about the middle; it lengthens, thins and fades.
	local core = styled(looks[W], 0.34, 0.34)
	core.a0.Position = p0
	drive(0, 0.05, 0.36, streakFade(core, p1, fwd, 1.4 * S, 0.34, 0.34, 0, 0.3))
	for _, l in LASER do
		local ang = math.rad(l[1])
		local radial = Vector3.new(math.cos(ang), math.sin(ang), 0)
		local b = styled(looks[l[4]], l[3], l[3])
		b.a0.CFrame = CFrame.fromMatrix(p0, radial, fwd)
		b.beam.CurveSize0 = l[2] * S
		b.beam.CurveSize1 = l[2] * S
		local fade = streakFade(b, p1, fwd, 1.2 * S, l[3], l[3], 0.1, 0.3)
		drive(0, 0.06, 0.34, function(k: number)
			fade(k)
			b.a1.CFrame = CFrame.fromMatrix(p1 + fwd * 1.2 * S * k, -radial, fwd)
		end)
	end
	-- STREAK LINES: straight, round the laser; they lengthen, thin and fade a little behind it.
	for _, s in STREAKS do
		local ang = math.rad(s[1])
		local off = Vector3.new(math.cos(ang), math.sin(ang), 0) * s[2] * S
		local b = styled(looks[s[4]], s[3], s[3] * 0.6)
		b.a0.Position = Vector3.new(0, 0, -0.6) * S + off
		local e1 = Vector3.new(0, 0, -PATH) * S + off
		drive(0.02, 0.04, 0.32, streakFade(b, e1, fwd, 1.6 * S, s[3], s[3] * 0.6, 0.05, 0.25))
	end
	-- "<" FUNNELS: point on the axis, opening round the beam; each lengthens along its own line, thins and fades.
	for _, f in FUNNELS do
		local count = f[4]
		for n = 1, count do
			local ang = (n - 1) / count * math.pi * 2 + f[1]
			local radial = Vector3.new(math.cos(ang), math.sin(ang), 0)
			local half = math.rad(f[3])
			local dir = (fwd * math.cos(half) + radial * math.sin(half)).Unit
			local look = if n == 1 then B elseif n % 3 == 0 then G else W
			local w = f[6] * (if look == B then 0.5 else 1)
			local b = styled(looks[look], 0.012, w)
			local start = Vector3.new(0, 0, -f[1]) * S + radial * 0.05 * S
			b.a0.Position = start
			drive(
				f[5],
				0.03,
				0.28,
				streakFade(b, start + dir * f[2] * S, dir, f[2] * 0.5 * S, 0.012, w, 0.05, 0.35)
			)
		end
	end
	-- HOOPS (the envelope): faint, biggest in the middle and smallest at the ends, square to the punch; each grows
	-- slowly while it fades.
	local HALF = math.rad(120)
	for i = 1, HOOPS do
		local size = 0.62 + 0.38 * math.sin(math.pi * (i - 0.5) / HOOPS)
		for _, h in HOOP_STRANDS do
			if h[4] == B and i % 2 == 1 then
				continue -- the black strand is a highlight on every other hoop only
			end
			local plane = CFrame.new(0, 0, -(0.8 + (i - 1) * 0.85) * S)
				* CFrame.Angles(math.rad(h[2]), 0, 0)
			local rad = HOOP_R * size * h[1] * S
			for n = 1, 2 do
				local b = styled(looks[h[4]], h[3], h[3])
				b.beam.Segments = 12
				local lead = math.rad(90) + (n - 1) * HALF
				drive(0, 0, 0.5, function(k: number)
					setArc(b, plane, lead, HALF, rad * (1 + 0.2 * k), h[5] + (1 - h[5]) * k ^ 1.3)
				end)
			end
		end
	end

	if freezeAt then
		task.delay(freezeAt / ts, function()
			for _, e in emitters do
				e.TimeScale = 0
			end
		end)
	else
		-- Destroying the hub removes its particles and beams; it outlasts the longest of them.
		task.delay(RELEASE_TIME / ts, function()
			hub:Destroy()
		end)
	end
	return { hub }
end

--- Listens for every punch: the charge from the windup's start, the release at the server's activeAt, and a
--- cancelled windup drops its charge.
function PunchWind.init(punchEvent: RemoteEvent)
	punchEvent.OnClientEvent:Connect(function(kind: string, model: Model, _punchId: any, ...)
		if typeof(model) ~= "Instance" then
			return
		end
		if kind == "cancel" then
			PunchWind.stopCharge(model)
			return
		end
		if kind ~= "start" then
			return
		end
		local startAt, activeAt = ...
		if typeof(startAt) ~= "number" or typeof(activeAt) ~= "number" then
			return
		end
		task.delay(math.max(startAt - now(), 0), function()
			if model.Parent then
				PunchWind.charge(model, math.max(activeAt - now(), 0.03))
			end
		end)
		task.delay(math.max(activeAt - now(), 0), function()
			-- A cancelled windup has no charge left: no release for it.
			if model.Parent and charging[model] then
				PunchWind.release(model)
			end
		end)
	end)
end

return PunchWind
