--!strict
-- PunchWind v16 - the punch's SWING. v16 (2026-11-24) is look C's wind cone, a Blender mesh with a flipbook; v15 was the
-- first fresh, simple try; v12-v14 rebuild the release the way Roblox artists do (see the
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
-- Owner, 2026-11-24 (vfx-41): "remove all the other vfx besides the cone for now ... from now on itll be better if we
-- add things one by one". True: no windup charge, flash or sparks, only the wind cone. Add layers back one at a time.
local SHOW_ONLY_CONE = true
-- The windup cone is off: "the windup streaks shouldnt be a cone, i just want it to be a few beams and maybe a trail"
-- (vfx-48). The windup is still tracked so a cancelled one gets no release.
local SHOW_WINDUP_CONE = false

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
	local arm =
		model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm") :: BasePart?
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
	if SHOW_ONLY_CONE then
		-- Only the windup streaks (the fist's trail as it launches, PunchWind.windupCone); a cancel or the release
		-- removes them, and a cancelled windup gets no release.
		local stop = if SHOW_WINDUP_CONE
			then PunchWind.windupCone(model, duration, timeScale)
			else PunchWind.windupBezier(model, duration)
		charging[model] = function()
			stop()
			charging[model] = nil
		end
		return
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

-- v16 RELEASE (2026-11-24): look C's wind, simple. Owner: "something that reads like a shockwave"; picked V13's wind
-- (board data/vfx_refs/Y_simple_shockwave_options.jpg); then, on Blender previews: a white cone round the whole punch
-- with a point at the fist, rounded, wide (~2.8 character heights), mostly big misshapen oval gaps ("a gust of wind
-- rather than wind pressure"), and ANIMATED like the reference read as a sequence (data/vfx_refs/
-- Z_lookC_wind_sequence.md): bloom (white, small holes) -> break-up (the gaps grow) -> dissipate (thin see-through
-- grey bands), ~0.45 s, while it pushes forward a little and swells. The cone is a real mesh made in Blender
-- (ReplicatedStorage.StudyVfxModels.WindCone) with a texture flipbook made in Blender (Config.Vfx.WindConeFrames).
-- v17 (owner on vfx-39): turned to face forward; pure white (Neon, white texture); the flipbook redone as bands of
-- wind whose gaps grow inside them (build-up from a few streaks, never full, quick thinning, slow fade); the cone grows
-- from thin and short to thick and long over its life.
-- v18 (owner on vfx-40): smooth-shaded mesh (the flat facets showed as ridges), glowing white through a SurfaceAppearance
-- emissive mask, a little see-through and more so as it fades, pitched down to sit round the body.
-- Kept from v15: the one-frame white flash and a few small sparks with strong drag.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage2 = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local K = S / 1.6
local LIGHT_GREY = Color3.fromRGB(214, 216, 222)
-- v24 (owner on vfx-46): "the cone is rounded, and the back lines are very slightly facing inwards"; "the edge should
-- be sharper"; "the thickness of the gust should be wider ... not enough to envelope the body but ... considerably wide than
-- the arm". WindConeV24: profile r = 2.6 * sin(t/0.72 * pi/2)^0.85 to its widest, then curving in 12% to the back.
-- v23 (owner on vfx-45): a low rounded front again (WindConeV23: dome height 1 over a ring of radius 1.5, straight sides
-- to the back, radius 3.5, length 8.5), still round the whole fist; slow growth; frames timed to the reference.
-- v22 (owner on vfx-44): a TRUNCATED cone like a traffic cone (WindConeV22: open front ring radius 1.3, back 3.5,
-- straight sides to the back, length 7.5), its front ring round the fist; it grows wider AND longer as it fades.
-- v21 (owner on vfx-43): the mesh (WindConeV21) is a cone with a blunt tip (profile r = R * s^0.72), not a dome ("a pill");
-- the shape change is big enough to see: "initially is SUPER long, but only thick enough to wrap around the arm ... as it
-- becomes thicker/wider, the tail will catch up to the fist"; the frames are separate wobbling streaks (see Config).
-- v20 cone (owner on vfx-42): a regular punch's wind, not a heavy hit's. The mesh (WindConeV20, Blender
-- art/punch_wind/wind_sheet_v17.blend object WindConeV20) has a rounded, blunt nose ("a more round edge fitting for a
-- blunt impact"), radius 3.5 and length 7.5; its nose is 3.75 ahead of its centre. It is CENTRED ON THE FIST, not the
-- body ("the cone is enveloping the fist and not the body"): its axis runs through the fist, its nose 1.5 ahead.
-- It starts long and thin and thickens a little as it fades ("at the beginning of the reference the cone is a bit long
-- and thin"; "the size increase from the fade away should be less").
local CONE_TIP = Vector3.new(0, 0, -1.3) -- v23: the rounded front's apex; the ring behind it sits round the fist
local CONE_NOSE = 4.25 -- the apex's distance ahead of the mesh's centre, at full size (WindConeV24, length 8.5)
local CONE_PUSH = 1.0
local HIDDEN = 0.999
-- v26 (owner on vfx-47): two halves. "the streaks should be a seperate texture than forms during the windup, and then the
-- full cone is at the moment of impact, and then it becomes larger and fades after the punch is released"; "the
-- initial streaks should be attached to the fist, since they are supposed to essentially be the fists trail as it
-- launches". WINDUP: strands (WindConeV26Windup, 6 frames: 1 -> 11 strands gathering into a cone) welded to the arm at
-- the fist, laid along the arm, over the windup. RELEASE: WindConeV26Release (12 frames: full x3, then a few big oval
-- gaps open and grow, fade) on the body at the fist, aimed along the punch; wider and LONGER ("it needs to be longer").
-- Both on the v24 mesh (rounded, bulging, back curving in; peak radius 2.6, length 8.5).
type ConeSpec = {
	frames: string,
	life: number,
	thick: { number },
	long: { number },
	see: { number },
	grow: number,
	push: number,
}
local WINDUP_CONE: ConeSpec = {
	frames = "WindConeV26Windup",
	life = 0.16, -- replaced by the real windup length when it plays
	thick = { 0.45, 0.8 },
	long = { 1.4, 1.15 },
	see = { 0.45, 0.55 },
	grow = 1,
	push = 0,
}
-- v27 (owner on vfx-48, after the 3D library and tutorials): the shockwave is B1's cone (Yuberuti anime shockwave,
-- vault library seventh batch; data/vfx_refs/Z10_3d_translation.md): streaks of one stretched noise running ALONG the
-- cone and flowing back, a soft gradient fade at both ends, and a thin band travelling from the point to the back
-- (WindConeV27B1, material v27_b1_wind in wind_sheet_v17.blend, 12 frames). Thinner than v26 ("a thinner, wind-like
-- cone"): peak radius 1.6 -> 2.1. The streak particles along its outside come next, then the windup beams/trail.
-- v29 (owner on vfx-50: "is the band on the same texture as the cone? ... we should have an additional separate one
-- like the ref"): the cone's frames no longer carry the band (WindConeV29Cone); the band is its OWN layer
-- (WindConeV29Band: a ring with a torn edge travelling from the point to the back, thinning and fading, a stronger
-- glow) on a copy of the cone 6% bigger, so it rides just outside the streaks, like B1's separate "ink" band.
local RELEASE_CONE: ConeSpec = {
	frames = "WindConeV29Cone",
	life = 0.5,
	thick = { 0.6, 0.8 },
	long = { 1.2, 1.6 },
	see = { 0.5, 0.9 },
	grow = 1.6,
	push = CONE_PUSH,
}
-- v32 (owner on vfx-53: "revert it to how it originally was, as the flipbook beam that moves and thins out; only
-- difference is that the flipbook should NOT contain any movement, and the movement should be done via tweening.
-- additionally, the ring should fade as it reaches the end of its movement"): the band is drawn on a copy of the cone
-- mesh again (the v29 look: a torn band on the cone's slope), but in its frames it stays FIXED at one place (36% of the
-- mesh's length, radius 1.95) and only thins and tears (WindBandConeFrames, v32_band_f00-07.png). The travel is done by
-- tweening: every frame the copy is resized so that band lands at share `at` of the real cone, just outside it, so it
-- slides smoothly and widens with the cone. It fades out fully as it reaches the end of its travel.
local BAND_LIFE = 0.5
local BAND_FROM, BAND_TO = 0.12, 0.92 -- share of the cone's length, point to back
local BAND_OUTSIDE = { 1.15, 1.3 } -- vfx-56: bigger, to match the cone (owner on vfx-55)
local BAND_T0, BAND_R0 = 0.364, 1.951 -- where the band sits on the mesh (axial share, radius at full size)
local BAND_SEE = 0.3 -- transparency while travelling; fades to 1 over the last part of the travel
-- vfx-54 drew the band ~3x too wide: the copy stretches up to 3.9x along the cone, so the frames (v33_band) bake in
-- the inverse: each frame's band width, edge wobble and softness are set for that moment's stretch. vfx-56 (owner:
-- "why is it not as thick as it was before?"): v29's thickness again, ~1.8 studs wide thinning to ~0.8 (v34_band).local playCone: (hub: BasePart, spec: ConeSpec, ts: number) -> ()

local preloaded = false
local function preload()
	if preloaded then
		return
	end
	preloaded = true
	task.spawn(function()
		local items = {}
		for _, id in (Config.Vfx :: any).WindConeFrames do
			local d = Instance.new("Decal")
			d.Texture = id
			table.insert(items, d)
		end
		-- The SurfaceAppearance frames too: until a frame's maps load it draws as a plain grey sheet (vfx-41).
		local store = ReplicatedStorage2:FindFirstChild("StudyVfxModels")
		for _, name in { RELEASE_CONE.frames, "WindBandConeFrames" } do
			local frames = store and store:FindFirstChild(name)
			if frames then
				for _, d in frames:GetDescendants() do
					table.insert(items, d)
				end
			end
		end
		ContentProvider:PreloadAsync(items)
	end)
end

--- The cone mesh's radius at share `t` of its length from the point, at full size (WindConeV24: r = 2.6 *
--- sin(t / 0.72 * pi/2)^0.85 to its widest, then curving in 12% to the back).
local function coneRadius(t: number): number
	if t <= 0.72 then
		return 2.6 * math.sin(t / 0.72 * math.pi / 2) ^ 0.85
	end
	return 2.6 * (1 - 0.12 * ((t - 0.72) / 0.28) ^ 1.6)
end

--- Tweens the band along the release cone on `hub` (same size and growth as RELEASE_CONE): its frames thin it in
--- place, and every frame the cone copy it is drawn on is resized so the band sits at share `at` of the real cone.
local function playBand(hub: BasePart, ts: number)
	local template = ReplicatedStorage2:FindFirstChild("StudyVfxModels")
	local source = template and template:FindFirstChild("WindBandConeFrames")
	if not source then
		return
	end
	local parts: { MeshPart } = {}
	local welds: { Weld } = {}
	for i = 1, #source:GetChildren() do
		local src = source:FindFirstChild(string.format("F%02d", i))
		if not (src and src:IsA("MeshPart")) then
			break
		end
		local p = src:Clone()
		p.Transparency = HIDDEN
		local w = Instance.new("Weld")
		w.Part0 = hub
		w.Part1 = p
		w.Parent = p
		table.insert(parts, p)
		table.insert(welds, w)
	end
	if #parts == 0 then
		return
	end
	local base = parts[1].Size * K
	local TURN = CFrame.Angles(0, math.pi, 0)
	local spec = RELEASE_CONE
	local shown = 0
	local function step(k: number)
		local e = k ^ spec.grow
		local thick = spec.thick[1] + (spec.thick[2] - spec.thick[1]) * e
		local long = spec.long[1] + (spec.long[2] - spec.long[1]) * e
		local at = BAND_FROM + (BAND_TO - BAND_FROM) * (1 - (1 - k) ^ 1.3)
		local outside = BAND_OUTSIDE[1] + (BAND_OUTSIDE[2] - BAND_OUTSIDE[1]) * k
		local sz = at * long / BAND_T0
		local sxy = coneRadius(at) * thick * outside / BAND_R0
		local size = Vector3.new(base.X * sxy, base.Y * sxy, base.Z * sz)
		local tipZ = (CONE_TIP.Z - spec.push * e) * K
		local c0 = CFrame.new(0, 0, tipZ) * CFrame.new(0, 0, CONE_NOSE * sz * K) * TURN
		for j, p in parts do
			p.Size = size
			welds[j].C0 = c0
		end
		local i = math.clamp(math.floor(k * #parts) + 1, 1, #parts)
		if shown ~= i and parts[shown] then
			parts[shown].Transparency = HIDDEN
		end
		shown = i
		local fade = math.clamp((k - 0.45) / 0.55, 0, 1) ^ 1.3
		parts[i].Transparency = if k >= 1 then 1 else BAND_SEE + (1 - BAND_SEE) * fade
	end
	step(0)
	for _, p in parts do
		p.CFrame = hub.CFrame * welds[1].C0
		p.Parent = hub
	end
	local v = Instance.new("NumberValue")
	v.Parent = hub
	v.Changed:Connect(step)
	local tween = TweenService:Create(
		v,
		TweenInfo.new(BAND_LIFE / ts, Enum.EasingStyle.Linear),
		{ Value = 1 }
	)
	tween.Completed:Connect(function()
		for _, p in parts do
			p:Destroy()
		end
	end)
	tween:Play()
end
--- Plays a wind-cone flipbook on `hub` over `spec.life` seconds: one smooth-shaded cone per frame from the template
--- folder `spec.frames` (a SurfaceAppearance each: ColorMap + EmissiveMask = the frame, AlphaMode Transparency; Neon and
--- lit SmoothPlastic read grey in daylight, vfx-39/40), only the current frame shown. The cone's apex sits at CONE_TIP
--- ahead of the hub (the fist) and its size eases from (thick, long)[1] to [2] while its transparency goes see[1] -> [2].
function playCone(hub: BasePart, spec: ConeSpec, ts: number)
	local template = ReplicatedStorage2:FindFirstChild("StudyVfxModels")
	local source = template and template:FindFirstChild(spec.frames)
	if not source then
		return
	end
	local cones: { MeshPart } = {}
	local welds: { Weld } = {}
	for i = 1, #source:GetChildren() do
		local src = source:FindFirstChild(string.format("F%02d", i))
		if not (src and src:IsA("MeshPart")) then
			break
		end
		local c = src:Clone()
		-- 0.999, not 1: a part hidden at 1 gets its SurfaceAppearance only when first shown, so that frame draws as a
		-- plain grey sheet (vfx-41).
		c.Transparency = HIDDEN
		local w = Instance.new("Weld")
		w.Part0 = hub
		w.Part1 = c
		w.Parent = c
		table.insert(cones, c)
		table.insert(welds, w)
	end
	if #cones == 0 then
		return
	end
	local base = cones[1].Size * K
	-- The mesh came in with its point at local +Z, so it is turned round (vfx-39 faced the wrong way).
	local TURN = CFrame.Angles(0, math.pi, 0)
	local function place(k: number): (Vector3, CFrame)
		local e = k ^ spec.grow
		local thick = spec.thick[1] + (spec.thick[2] - spec.thick[1]) * e
		local long = spec.long[1] + (spec.long[2] - spec.long[1]) * e
		local size = Vector3.new(base.X * thick, base.Y * thick, base.Z * long)
		local tip = (CONE_TIP + Vector3.new(0, 0, -spec.push * e)) * K
		return size, CFrame.new(tip) * CFrame.new(Vector3.new(0, 0, CONE_NOSE * long) * K) * TURN
	end
	local shown = 0
	local function step(k: number)
		local size, c0 = place(k)
		local i = math.clamp(math.floor(k * #cones) + 1, 1, #cones)
		for j, c in cones do
			c.Size = size
			welds[j].C0 = c0
		end
		if shown ~= i and cones[shown] then
			cones[shown].Transparency = HIDDEN
		end
		shown = i
		cones[i].Transparency = spec.see[1] + (spec.see[2] - spec.see[1]) * k ^ 1.3
	end
	local _, c0 = place(0)
	for _, c in cones do
		c.CFrame = hub.CFrame * c0
		c.Parent = hub
	end
	step(0)
	local v = Instance.new("NumberValue")
	v.Parent = hub
	v.Changed:Connect(step)
	TweenService:Create(v, TweenInfo.new(spec.life / ts, Enum.EasingStyle.Linear), { Value = 1 })
		:Play()
end

-- v35 WINDUP TRAIL (owner on vfx-48: "the windup streaks shouldnt be a cone, i just want it to be a few beams and
-- maybe a trail"; "the initial streaks should be attached to the fist, since they are supposed to essentially be the
-- fists trail as it launches"). V14's windup (vault library) is just a thin bright ribbon following the fist; B2 builds
-- wind lines as thin tapered strips. One white ribbon Trail across the fist (its width = the distance between its two
-- attachments, ~0.9 studs) and two thin streak trails 0.7 studs off the arm either side, all on the right arm so they
-- draw the fist's path. They draw from the windup's start (a trail started at the throw never shows: the fist has
-- already struck, field notes) and stop drawing at the release; what they drew fades over their lifetime.
local TRAIL_LIFE = 0.2
local STREAK_TRAIL_LIFE = 0.26

--- Starts the windup trail on `model`'s right arm. Returns a function that stops it drawing (the drawn trail then fades
--- out) and cleans it up.
function PunchWind.windupTrail(model: Model): () -> ()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local arm =
		model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm") :: BasePart?
	if not arm then
		return function() end
	end
	local made: { Instance } = {}
	local trails: { Trail } = {}
	local function trail(a: Vector3, b: Vector3, life: number, alpha: number, width: { number })
		local a0 = Instance.new("Attachment")
		a0.Position = a
		a0.Parent = arm
		local a1 = Instance.new("Attachment")
		a1.Position = b
		a1.Parent = arm
		local t = Instance.new("Trail")
		t.Attachment0 = a0
		t.Attachment1 = a1
		t.Lifetime = life
		t.MinLength = 0.05
		t.FaceCamera = true
		t.LightEmission = 1
		t.LightInfluence = 0
		t.Brightness = 2
		t.Color = ColorSequence.new(WHITE)
		t.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, alpha),
			NumberSequenceKeypoint.new(0.5, alpha + (1 - alpha) * 0.4),
			NumberSequenceKeypoint.new(1, 1),
		})
		t.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0, width[1]),
			NumberSequenceKeypoint.new(1, width[2]),
		})
		t.Parent = arm
		table.insert(made, a0)
		table.insert(made, a1)
		table.insert(made, t)
		table.insert(trails, t)
	end
	-- Arm space: -Y runs to the hand (the fist is at Y -1); Z is across the arm's front/back.
	trail(Vector3.new(0, -0.9, -0.45), Vector3.new(0, -0.9, 0.45), TRAIL_LIFE, 0.15, { 1, 0.2 })
	trail(
		Vector3.new(0.7, -0.7, -0.05),
		Vector3.new(0.7, -0.7, 0.05),
		STREAK_TRAIL_LIFE,
		0.1,
		{ 1, 0.1 }
	)
	trail(
		Vector3.new(-0.7, -0.8, -0.05),
		Vector3.new(-0.7, -0.8, 0.05),
		STREAK_TRAIL_LIFE,
		0.1,
		{ 1, 0.1 }
	)
	local stopped = false
	return function()
		if stopped then
			return
		end
		stopped = true
		for _, t in trails do
			t.Enabled = false
		end
		task.delay(STREAK_TRAIL_LIFE + 0.05, function()
			for _, inst in made do
				inst:Destroy()
			end
		end)
	end
end

-- v38 WINDUP BEZIER TRAILS (owner on v37: "the path is a bit wonky" + X Shiro "This Is Why You Should Learn Bezier
-- Curves" IiCaetHjdx4; "the points should NOT be locked onto the fist; instead arrange the points so that the path will
-- naturally go around the fist as it winds"). Small invisible parts carrying Trails fly preset QUADRATIC Bezier paths:
-- smooth single-bend arcs like Shiro's (start, ONE control point pulled off to the side, end), easing out. The paths
-- are laid out once at the windup's start in the CHARACTER's space (a hub welded to the root, so running carries them
-- but the fist does not): each runs from just behind where the fist starts to just past where it will be at the
-- throw, its control point pulled 1.8 studs off that line at its own angle round it, so the three arcs bow round the
-- fist's path as it winds forward. Staggered a little; at the release they stop and what they drew fades.
-- v39 (owner: "the path needs to be longer since its kinda clumped up, i want the streaks to look like a long tail just
-- like the original 2d ref"): each path starts 8 studs behind the fist's end point, back past the body, and the
-- trails last 0.3 s, so each reads as one long tail sweeping into the fist.
local BEZIER_PATHS = {
	-- (angle round the fist's line deg, PEAK height of the arc off the line in studs, start delay share of the windup)
	-- v41 (owner: "raise the peak of the curve, its looking too angular and not round"): higher peaks, cubic arcs.
	-- (v43: the delay is now in SECONDS from the windup's start)
	{ 70, 2.9, 0 }, -- lowered a little (owner on v42: "lower the peak a little its a bit too thick now")
	{ 200, 2.6, 0.015 },
	{ 315, 2.8, 0.03 },
}
-- v46 (owner: "i want the thing itself to run its course faster so its a bit distinct from the actual release blow"):
-- the whole streak (draw out, hold, run out) is done ~0.24 s after the windup starts, about when the punch releases.
-- v50 (owner on vfx-74: "something in the middle would be good, same thing with the lifespan"): halfway between
-- v48 (0.1 / 0.04 / 0.07) and v49 (0.36 / 0.1 / 0.2), with the 0.30 s windup.
-- v52 (owner on vfx-76: "go back again to when the curve was smooth and just make the windup long enough to
-- accomodate it"; picked v45/v49 timing, the draw-out done by the release): v49 timing again with a 0.45 s windup.
-- v54 = v46 again (owner on vfx-78: "lets just revert to v46 for now"): the quick streak with the 0.22 s windup.
-- Tried and set aside: v49/v52 0.36 / 0.1 / 0.2 (with 0.30 and 0.45 s windups), v50 0.23 / 0.07 / 0.14, v51 0.23 /
-- 0.03 / 0.07, v53 0.36 / 0.06 / 0.12 with a deeper coil (ClipPlayer WIND_DEEPER, now off).
local BEZIER_FLIGHT = 0.1 -- seconds to fly the path, its own clock
-- v45 (owner: "make the trails last even longer so you can see it as a full line for a little bit before it runs out"):
-- the head draws the whole path while the tail stays at the fist, the full line HOLDS, then the tail runs out along it.
local BEZIER_HOLD = 0.04 -- seconds the full line stays after the head arrives
local BEZIER_RUN_OUT = 0.07 -- seconds for the tail to run out along the line
local BEZIER_LENGTH = 1.5 -- v41: the path is 1.5x the cone's length (owner: "the path should actually be even longer")
local FIST_AT_THROW = Vector3.new(0.9, 0.5, -2.6) -- root space: where the fist ends up when the punch is thrown

local function bezier3(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return p0 * (u * u * u) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t * t * t)
end

--- Starts the windup Bezier trails for `model` for about `duration` seconds. Returns a function that stops them (what
--- they drew fades) and cleans up.
function PunchWind.windupBezier(model: Model, _duration: number): () -> ()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local arm =
		model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm") :: BasePart?
	if not (root and arm) then
		return function() end
	end
	local hub = Instance.new("Part")
	hub.Name = "WindupBezierHub"
	hub.Anchored = false
	hub.Massless = true
	hub.CanCollide = false
	hub.CanQuery = false
	hub.CanTouch = false
	hub.CastShadow = false
	hub.Transparency = 1
	hub.Size = Vector3.new(0.2, 0.2, 0.2)
	hub.CFrame = root.CFrame
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = hub
	weld.Part1 = root
	weld.Parent = hub
	hub.Parent = folder()
	-- Where the fist will be at the throw, in root space.
	local fistEnd = FIST_AT_THROW * K
	-- v40 (owner: "i also want the path to be just as long as the cone"): from the cone's point to its back end, as the
	-- release cone is when it appears.
	local apex = fistEnd + CONE_TIP * K
	local span = 8.5 * RELEASE_CONE.long[1] * K * BEZIER_LENGTH
	-- Level with the cone (owner on vfx-62: "its angled a bit too high, it should more or less be level with the cone"): the
	-- paths run along the cone's axis, straight back from where the fist ends up at the throw, not along the slanted line
	-- from the cocked fist.
	local along = Vector3.new(0, 0, -1)
	local side = along:Cross(Vector3.yAxis)
	side = if side.Magnitude > 1e-3 then side.Unit else Vector3.xAxis
	local up = side:Cross(along).Unit
	-- v42 (owner: "Yes, true curves"): each streak is a BEAM drawn along the exact piece of its Bezier path between the
	-- streak's tail and head. A Beam is itself a cubic Bezier (Attachment0 + CurveSize0 along its X, Attachment1 -
	-- CurveSize1 along its X), so the piece is cut out of the path exactly (de Casteljau) and stays round at any frame
	-- rate; a Trail only adds a point per rendered frame and drew the arcs as a few straight pieces at 15 fps (vfx-65).
	type Flyer = { beam: Beam, a0: Attachment, a1: Attachment, path: { Vector3 }, delay: number }
	local flyers: { Flyer } = {}
	for _, spec in BEZIER_PATHS do
		local ang = math.rad(spec[1])
		local radial = side * math.cos(ang) + up * math.sin(ang)
		-- v42: the streak STARTS at the fist and runs back (owner: "i wanted the trail to START at the fist not to end at
		-- the fist"). Two control points pulled out equally make a ROUND hump (a cubic's peak is 3/4 of the pull).
		local pull = radial * spec[2] / 0.75 * K
		local path = {
			apex + radial * 0.15 * K, -- the cone's point, just ahead of the fist at the throw
			apex - along * span * 0.3 + pull,
			apex - along * span * 0.68 + pull,
			apex - along * span + radial * 0.7 * K, -- far behind the cone's back end
		}
		local a0 = Instance.new("Attachment")
		a0.Parent = hub
		local a1 = Instance.new("Attachment")
		a1.Parent = hub
		local b = Instance.new("Beam")
		b.Attachment0 = a0
		b.Attachment1 = a1
		b.FaceCamera = true
		b.Segments = 24
		b.LightEmission = 1
		b.LightInfluence = 0
		b.Brightness = 6
		b.Color = ColorSequence.new(WHITE)
		-- v43: thick and bright at the fist end (Attachment0, the streak's back toward the fist), thin and fading at the far
		-- end (owner: "i want it to be thick at the fist and thin at the end")
		b.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.6, 0.3),
			NumberSequenceKeypoint.new(1, 1),
		})
		b.Width0 = 0.3 * K -- v44: thicker at the fist (owner: "it should be thicker at the fist even more")
		b.Width1 = 0
		b.Enabled = false
		b.Parent = hub
		table.insert(flyers, { beam = b, a0 = a0, a1 = a1, path = path, delay = spec[3] })
	end
	-- The piece of cubic p0..p3 between u = a and u = b, as four control points.
	local function lerp(p: Vector3, q: Vector3, u: number): Vector3
		return p + (q - p) * u
	end
	local function split(p: { Vector3 }, u: number): ({ Vector3 }, { Vector3 })
		local p01, p12, p23 = lerp(p[1], p[2], u), lerp(p[2], p[3], u), lerp(p[3], p[4], u)
		local p012, p123 = lerp(p01, p12, u), lerp(p12, p23, u)
		local m = lerp(p012, p123, u)
		return { p[1], p01, p012, m }, { m, p123, p23, p[4] }
	end
	local function piece(p: { Vector3 }, a: number, b: number): { Vector3 }
		local left = split(p, b)
		if b <= 1e-4 then
			return { p[1], p[1], p[1], p[1] }
		end
		local _, right = split(left, a / b)
		return right
	end
	-- Puts a beam on control points q (hub space): each end's X axis points at its inner control point.
	local function place(f: Flyer, q: { Vector3 })
		local function frame(at: Vector3, toward: Vector3): (CFrame, number)
			local d = toward - at
			local len = d.Magnitude
			local x = if len > 1e-4 then d / len else -along
			local y = x:Cross(Vector3.yAxis)
			y = if y.Magnitude > 1e-3 then y.Unit else Vector3.xAxis
			return CFrame.fromMatrix(at, x, y), len
		end
		local c0, l0 = frame(q[1], q[2])
		local c1, l1 = frame(q[4], q[3])
		f.a0.CFrame = c0
		f.a1.CFrame = c1
		f.beam.CurveSize0 = l0
		f.beam.CurveSize1 = -l1 -- Attachment1's handle sits at P1 - CurveSize1 * X1; X1 points back along the curve
	end
	local start = os.clock()
	local function progress(x: number): number
		return 1 - (1 - math.clamp(x, 0, 1)) ^ 2 -- ease out, like Shiro's
	end
	local function fly()
		local now = os.clock()
		local k = now - start
		for _, f in flyers do
			local x = (k - f.delay) / BEZIER_FLIGHT
			local xTail = (k - f.delay - BEZIER_FLIGHT - BEZIER_HOLD) / BEZIER_RUN_OUT
			if x <= 0 or xTail >= 1 then
				f.beam.Enabled = false
			else
				local head = progress(x)
				local u = math.clamp(xTail, 0, 1)
				local tail = u * u * (3 - 2 * u) -- the run-out eases in and out
				if head - tail < 1e-3 then
					f.beam.Enabled = false
				else
					place(f, piece(f.path, tail, head))
					f.beam.Enabled = true
				end
			end
		end
	end
	fly()
	local conn = RunService.RenderStepped:Connect(fly)
	local stopped = false
	return function()
		if stopped then
			return
		end
		stopped = true
		-- the streaks fly on past the release on their own clock; clean up once the last one has run out
		local last = 0
		for _, f in flyers do
			last = math.max(last, f.delay)
		end
		local left = start + last + BEZIER_FLIGHT + BEZIER_HOLD + BEZIER_RUN_OUT + 0.02 - os.clock()
		task.delay(math.max(left, 0), function()
			conn:Disconnect()
			hub:Destroy()
		end)
	end
end -- v36 WINDUP ARCS (unused since v37; owner on vfx-58: "make the trail attached to a point and curve it around the fist so that it shows
-- even though the fist doesnt move much"): Bezier beams (our setArc: a beam between two points on a circle with
-- CurveSize handles bends round it; T06 / T15 in the vault) on a hub welded at the fist. Three tapered white arcs, each
-- on its own circle round the fist's forward line, a little behind the fist and tilted differently, spin round the
-- fist through the windup while their sweep grows (40 -> 200 degrees) and they brighten; at the release they fade out
-- in 0.1 s. The plain trails (windupTrail) are kept but unused.
local WINDUP_ARCS = {
	-- (distance behind the fist along the arm, radius, plane tilt about X deg, about Y deg, start angle deg, spin sign)
	{ 0.15, 0.85, 0, 0, 90, 1 },
	{ 0.5, 1.05, 22, 0, 210, 1 },
	{ 0.85, 1.25, -18, 15, 330, 1 },
}

--- Starts the windup arcs on `model`'s fist for about `duration` seconds. Returns a function that fades them out and
--- cleans up.
function PunchWind.windupArcs(model: Model, duration: number): () -> ()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local arm =
		model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm") :: BasePart?
	if not arm then
		return function() end
	end
	local hub = Instance.new("Part")
	hub.Name = "WindupArcHub"
	hub.Anchored = false
	hub.Massless = true
	hub.CanCollide = false
	hub.CanQuery = false
	hub.CanTouch = false
	hub.CastShadow = false
	hub.Transparency = 1
	hub.Size = Vector3.new(0.2, 0.2, 0.2)
	-- The arm's -Y runs toward the hand; turn the hub so its forward (-Z) does too, at the fist.
	hub.CFrame = arm.CFrame * CFrame.new(0, -1, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = hub
	weld.Part1 = arm
	weld.Parent = hub
	hub.Parent = folder()
	local arcs: { Arc } = {}
	for _ in WINDUP_ARCS do
		local a = beam(hub, "", WHITE, 1)
		a.beam.Segments = 24
		a.beam.Brightness = 2
		table.insert(arcs, a)
	end
	local t0 = os.clock()
	local life = math.max(duration, 0.1)
	local fadeFrom: number? = nil
	local function draw()
		local k = math.clamp((os.clock() - t0) / life, 0, 1)
		local fade = if fadeFrom then math.clamp((os.clock() - fadeFrom) / 0.1, 0, 1) else 0
		for i, spec in WINDUP_ARCS do
			local plane = CFrame.new(0, 0, spec[1] * K)
				* CFrame.Angles(math.rad(spec[3]), math.rad(spec[4]), 0)
			local lead = math.rad(spec[5]) + spec[6] * k * math.pi * 1.6
			local sweep = math.rad(40 + 160 * k)
			local head = 0.15 + 0.55 * (1 - k) + 0.85 * fade
			setArc(arcs[i], plane, lead, sweep, spec[2] * K, 0)
			local b = arcs[i].beam
			b.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.5, math.min(1, head + 0.3)),
				NumberSequenceKeypoint.new(1, math.min(1, head)),
			})
			b.Width0 = 0.04 * K
			b.Width1 = (0.18 + 0.17 * k) * K
		end
	end
	draw()
	local conn = RunService.RenderStepped:Connect(draw)
	local stopped = false
	return function()
		if stopped then
			return
		end
		stopped = true
		fadeFrom = os.clock()
		task.delay(0.12, function()
			conn:Disconnect()
			hub:Destroy()
		end)
	end
end

--- The windup streaks on `model` for `duration` seconds: the fist's trail as it launches. A hub welded to the right arm
--- at the fist, its forward laid along the arm toward the hand, so the streaks stream back along the arm and move with
--- the fist. Returns a function that removes them.
function PunchWind.windupCone(model: Model, duration: number, timeScale: number?): () -> ()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local arm = (
		model:FindFirstChild((model:GetAttribute("PunchArm") :: string?) or "Right Arm")
		or model:FindFirstChild("HumanoidRootPart")
	) :: BasePart?
	if not arm then
		return function() end
	end
	preload()
	local ts = timeScale or 1
	local hub = Instance.new("Part")
	hub.Name = "WindupHub"
	hub.Anchored = false
	hub.Massless = true
	hub.CanCollide = false
	hub.CanQuery = false
	hub.CanTouch = false
	hub.CastShadow = false
	hub.Transparency = 1
	hub.Size = Vector3.new(0.2, 0.2, 0.2)
	-- The arm's -Y runs toward the hand; turn the hub so its forward (-Z) does too.
	local isArm = arm.Name == "Right Arm" or arm.Name == "Left Arm"
	hub.CFrame = if isArm
		then arm.CFrame * CFrame.new(0, -1, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
		else arm.CFrame * CFrame.new(1.5, 0.5, -1.2)
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = hub
	weld.Part1 = arm
	weld.Parent = hub
	hub.Parent = folder()
	local spec = table.clone(WINDUP_CONE)
	spec.life = math.max(duration, 0.05)
	playCone(hub, spec, ts)
	return function()
		hub:Destroy()
	end
end

--- The release on `model`: a flash, the wind cone (flipbook, push, swell, fade) and a few sparks, on a hub welded to
--- the puncher. `freezeAt` and `timeScale` are for tests.
function PunchWind.release(model: Model, freezeAt: number?, timeScale: number?): { Instance }
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return {}
	end
	PunchWind.stopCharge(model)
	preload()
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
	local fwd = Vector3.new(0, 0, -1)
	local emitters: { ParticleEmitter } = {}
	local function burst(
		at: Vector3,
		dir: Vector3,
		count: number,
		delay: number,
		props: { [string]: any }
	)
		local up = if math.abs(dir.Unit.Y) > 0.98 then Vector3.zAxis else Vector3.yAxis
		local e = emitter(attach(hub, CFrame.lookAt(at, at + dir, up)), props)
		e.TimeScale = ts
		table.insert(emitters, e)
		task.delay(delay / ts, function()
			if e.Parent then
				e:Emit(count)
			end
		end)
	end
	local function sz(points: { { number } }): NumberSequence
		local kps = {}
		for _, p in points do
			table.insert(kps, NumberSequenceKeypoint.new(p[1], p[2] * K, (p[3] or 0) * K))
		end
		return NumberSequence.new(kps)
	end

	-- 1. WHITE FLASH at the fist, one frame (off while SHOW_ONLY_CONE).
	if not SHOW_ONLY_CONE then
		burst(Vector3.new(0, 0, -0.4 * K), fwd, 1, 0, {
			Texture = V.LibGlow,
			Size = sz({ { 0, 3.6 }, { 1, 4.2 } }),
			Transparency = seq({ { 0, 0 }, { 0.5, 0.3 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.05),
			Brightness = 4,
			ZOffset = 3,
		})
	end

	-- 2. THE WIND CONE (v18). The flipbook does the look: a few streaks sweep in and build the cone, the bands thin
	-- quickly, then thin and fade slowly (the last frame is empty). The mesh does the shape: it starts thin and short,
	-- barely round the puncher, and grows thicker and longer while it thins, its point kept at the fist and pushed
	-- forward a little. Each frame is its own smooth-shaded cone with a SurfaceAppearance (ColorMap + EmissiveMask =
	-- the frame, AlphaMode Transparency, EmissiveStrength 1.5) in ReplicatedStorage.StudyVfxModels (now WindConeV26Release, see playCone):
	-- Neon and lit SmoothPlastic both read grey in daylight (vfx-39, vfx-40), the emissive mask reads white. Only the
	-- current frame is shown; the wind is a little see-through and gets more so as it fades (owner, vfx-40).
	-- v26 (owner on vfx-47): this is the RELEASE half: full at the moment of impact, then it grows (wider and longer) and
	-- a few big oval gaps open at its biggest and grow while it fades. The streaks are the windup half (PunchWind.charge).
	-- The shockwave is NOT attached to anything ("compared to the cone of wind that is the actual shockwave, which would
	-- not be attached to anything"): it stays in the world where the fist was at impact.
	local shock = Instance.new("Part")
	shock.Name = "ShockHub"
	shock.Anchored = true
	shock.CanCollide = false
	shock.CanQuery = false
	shock.CanTouch = false
	shock.CastShadow = false
	shock.Transparency = 1
	shock.Size = Vector3.new(0.2, 0.2, 0.2)
	shock.CFrame = hub.CFrame
	shock.Parent = folder()
	playCone(shock, RELEASE_CONE, ts)
	playBand(shock, ts)
	-- v28 OUTSIDE STREAKS (owner: "a thinner, wind-like cone of wind that is sopported by other steak-like partices that
	-- run accross the outside sides of the cone making it look more windy and powerful"; V23 / V14 / B2 in the vault
	-- library). Long thin white lines (VelocityParallel, stretched) start round the cone just behind its point, on
	-- every side, and run back along its outside, a little outward with the cone's slope, fast with drag, in three
	-- staggered waves so they keep running while the cone flows. Fast and sharp (0.2-0.3 s) against the softer cone.
	local STREAK_SIDES = 12
	local rng = Random.new()
	for i = 1, STREAK_SIDES do
		local th = (i - 1) / STREAK_SIDES * math.pi * 2 + rng:NextNumber(-0.18, 0.18)
		local radial = Vector3.new(math.cos(th), math.sin(th), 0)
		local start = Vector3.new(0, 0, CONE_TIP.Z + 1.2) * K
			+ radial * rng:NextNumber(1.0, 1.35) * K
		local dir = (Vector3.new(0, 0, 1) + radial * 0.2).Unit
		local e = emitter(attach(shock, CFrame.lookAt(start, start + dir)), {
			Texture = V.LibLensLine,
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			LockedToPart = false,
			Speed = NumberRange.new(38, 58),
			Drag = 6,
			Lifetime = NumberRange.new(0.22, 0.32),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1.4 * K),
				NumberSequenceKeypoint.new(0.3, 2.2 * K),
				NumberSequenceKeypoint.new(1, 1.0 * K),
			}),
			Squash = NumberSequence.new(-0.6),
			Transparency = seq({ { 0, 0.15 }, { 0.6, 0.4 }, { 1, 1 } }),
			Color = ColorSequence.new(WHITE),
			Brightness = 2,
			ZOffset = 1,
		})
		e.TimeScale = ts
		for w, delay in { 0, 0.05, 0.11 } do
			if w == 1 or rng:NextNumber() < 0.7 then
				task.delay(delay / ts, function()
					if e.Parent then
						e:Emit(1)
					end
				end)
			end
		end
	end
	task.delay(RELEASE_CONE.life / ts + 0.1, function()
		shock:Destroy()
	end)

	-- 3. A FEW SMALL SPARKS with strong drag, forward and out (off while SHOW_ONLY_CONE).
	if not SHOW_ONLY_CONE then
		burst(Vector3.new(0, 0, -0.5 * K), fwd, 10, 0.04, {
			Texture = V.LibSpark,
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Rotation = NumberRange.new(-90),
			SpreadAngle = Vector2.new(35, 35),
			Speed = NumberRange.new(40, 70),
			Drag = 10,
			LockedToPart = false,
			Size = sz({ { 0, 0.4, 0.15 }, { 1, 0 } }),
			Squash = seq({ { 0, -0.8 }, { 1, -1.4 } }),
			Transparency = seq({ { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } }),
			Lifetime = NumberRange.new(0.25, 0.4),
			Color = ColorSequence.new(WHITE, LIGHT_GREY),
			Brightness = 3,
		})
	end

	if freezeAt then
		task.delay(freezeAt / ts, function()
			for _, e in emitters do
				e.TimeScale = 0
			end
		end)
	else
		task.delay(RELEASE_TIME / ts, function()
			hub:Destroy()
		end)
	end
	return { hub }
end

--- Listens for every punch: the charge from the windup's start, the release at the server's activeAt, and a
--- cancelled windup drops its charge.
-- 2026-11-25: the swing is being rebuilt from the library (PunchSwing, look C from "slash blue", mono). While it is,
-- this file's charge and release are switched OFF (owner rule: build layer by layer, others switched off) and the new
-- swing plays at the release moment instead. Set false to get the old wind-cone swing back.
local USE_LIBRARY_SWING = true
local PunchSwing = require(script.Parent:WaitForChild("PunchSwing"))

function PunchWind.init(punchEvent: RemoteEvent)
	preload()
	PunchSwing.preload()
	-- Per model: the punch whose release is still due (a cancel clears it).
	local due: { [Model]: number } = {}
	local cancelTrail: { [Model]: () -> () } = {}
	local serial = 0
	punchEvent.OnClientEvent:Connect(function(kind: string, model: Model, _punchId: any, ...)
		if typeof(model) ~= "Instance" then
			return
		end
		if kind == "cancel" then
			due[model] = nil
			local stopTrail = cancelTrail[model]
			if stopTrail then
				cancelTrail[model] = nil
				stopTrail()
			end
			PunchWind.stopCharge(model)
			return
		end
		if kind ~= "start" then
			return
		end
		local startAt, activeAt, _activeEnd, _seq, _buffered, moveKind = ...
		if typeof(startAt) ~= "number" or typeof(activeAt) ~= "number" then
			return
		end
		-- kickfx-2 (owner: "i think the punch vfx appears when you kick"): the air kick has its own VFX (KickFx).
		if moveKind == "kick" then
			return
		end
		if USE_LIBRARY_SWING then
			serial += 1
			local mine = serial
			due[model] = mine
			-- The fist trail: from the windup's start to the strike (PunchSwing.trail), stopped early on a cancel.
			task.delay(math.max(startAt - now(), 0), function()
				if model.Parent and due[model] == mine then
					cancelTrail[model] = PunchSwing.trail(model, math.max(activeAt - now(), 0))
				end
			end)
			task.delay(math.max(activeAt - now(), 0), function()
				if model.Parent and due[model] == mine then
					due[model] = nil
					PunchSwing.play(model)
				end
			end)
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
