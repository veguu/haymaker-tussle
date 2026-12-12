--!strict
-- RingOut/Common - the parts every ring-out finisher shares (design/ringout_vfx_plan.md, "The shape every finisher
-- shares"): the catch (a one-frame flash where the body crossed the out line, the real body hidden and a posed copy
-- of it left there for the scene to act on) and the class light (a Smash-style column of light: a white body with a
-- coloured edge whose top jumps for half a second, a flash at its foot, then sparkles drifting up).
--
-- Every piece is decoration on this client only: anchored, no collision, no touch, no rays. Textures come from the
-- game's library (Config/VfxLibrary), never made here.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local FxKit = require(script.Parent.Parent.FxKit)

local Common = {}

export type Palette = {
	white: Color3,
	hot: Color3,
	light: Color3,
	mid: Color3,
	deep: Color3,
	dark: Color3,
}

-- The plain light's colours: a warm white body with a gold edge (plan, "The plain finisher").
Common.PLAIN = {
	white = Color3.fromRGB(255, 255, 255),
	hot = Color3.fromRGB(255, 246, 220),
	light = Color3.fromRGB(255, 205, 110),
	mid = Color3.fromRGB(255, 190, 90),
	deep = Color3.fromRGB(200, 140, 60),
	dark = Color3.fromRGB(60, 45, 30),
} :: Palette

Common.LIGHT_ABOVE_FLOOR = 50 -- the column's top, studs above the arena floor
Common.LIGHT_SECONDS = 0.5 -- the column's flicker
Common.SPARKLE_SECONDS = 0.6

local holder: Folder? = nil

--- The folder every finisher's pieces go in.
function Common.folder(): Folder
	local current = holder
	if not current or current.Parent == nil then
		local made = Instance.new("Folder")
		made.Name = "HT_RingOutFx"
		made.Parent = workspace
		holder = made
		current = made
	end
	return current :: Folder
end

--- An invisible anchored part at `at`, for emitters, beams and lights to hang on.
function Common.host(name: string, at: CFrame, parent: Instance?): Part
	local part = FxKit.hiddenPart(name, Vector3.new(0.2, 0.2, 0.2), parent or Common.folder())
	part.CFrame = at
	return part
end

--- A particle emitter that only fires when told (Emit), already set for a library texture.
function Common.emitter(
	parent: Instance,
	texture: any,
	colour: ColorSequence,
	size: NumberSequence,
	life: NumberRange,
	speed: NumberRange
): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture.id
	if texture.cols == 2 then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
	elseif texture.cols == 4 then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	elseif texture.cols == 8 then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
	end
	if texture.cols > 1 then
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	e.Color = colour
	e.Size = size
	e.Lifetime = life
	e.Speed = speed
	e.Rate = 0
	e.Enabled = false
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Brightness = 1
	e.Rotation = NumberRange.new(0, 360)
	e.Transparency = FxKit.fade(0, 0, 0.7, 0.1, 1, 1)
	e.Parent = parent
	return e
end

--- Throws `count` particles, fewer on a phone (FxKit's share, as every effect does).
function Common.emit(e: ParticleEmitter, count: number)
	e:Emit(math.max(1, math.floor(count * FxKit.QUALITY + 0.5)))
end

--- One flash frame at `at`: the catch, the moment the body crosses the out line.
function Common.flash(at: Vector3, size: number, colour: Color3)
	local host = Common.host("HT_RingOutFlash", CFrame.new(at))
	local glow = Common.emitter(
		host,
		Lib.MxGlow,
		ColorSequence.new(colour),
		FxKit.fade(0, size, 1, size * 1.2),
		NumberRange.new(0.06),
		NumberRange.new(0)
	)
	glow.Transparency = FxKit.fade(0, 0, 1, 1)
	glow.Brightness = 2
	local star = Common.emitter(
		host,
		Lib.VsRayStar,
		ColorSequence.new(colour),
		FxKit.fade(0, size * 0.6, 1, size * 1.4),
		NumberRange.new(0.1),
		NumberRange.new(0)
	)
	glow:Emit(1)
	star:Emit(1)
	task.delay(0.5, function()
		host:Destroy()
	end)
end

-- Parts and decals of a body, for hiding it.
local function seen(model: Model): { Instance }
	local found = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			table.insert(found, d)
		end
	end
	return found
end

--- Hides the real body on this screen for `seconds` (it carries on falling, unseen). LocalTransparencyModifier is set
--- every frame: the camera scripts reset it on the local player's own body.
function Common.hideBody(model: Model, seconds: number)
	local parts = seen(model)
	local untilAt = os.clock() + seconds
	local connection: RBXScriptConnection? = nil
	connection = RunService.RenderStepped:Connect(function()
		local done = os.clock() > untilAt or model.Parent == nil
		for _, p in parts do
			if p.Parent then
				(p :: any).LocalTransparencyModifier = if done then 0 else 1
			end
		end
		if done and connection then
			connection:Disconnect()
		end
	end)
end

local STRIP = {
	"Script",
	"LocalScript",
	"ModuleScript",
	"Sound",
	"BillboardGui",
	"ForceField",
	"Constraint",
	"BodyMover",
}

--- A posed copy of the body, anchored and inert, hidden below the world until it is placed. nil if it can't be made
--- (a body this screen hasn't streamed in, or one that won't clone).
function Common.copyOf(model: Model): Model?
	local was = model.Archivable
	model.Archivable = true
	local ok, made = pcall(function()
		return model:Clone()
	end)
	model.Archivable = was
	if not ok or not made then
		return nil
	end
	local copy = made :: Model
	for _, d in copy:GetDescendants() do
		for _, kind in STRIP do
			if d:IsA(kind) then
				d:Destroy()
				break
			end
		end
	end
	for _, d in copy:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = false
		elseif d:IsA("Humanoid") then
			d.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			d.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
			d.EvaluateStateMachine = false
		end
	end
	copy.Name = "HT_RingOutCopy"
	copy:PivotTo(CFrame.new(0, -1000, 0))
	copy.Parent = Common.folder()
	return copy
end

--- Sets a copy's see-through amount (0 seen, 1 gone), keeping the root and any already-hidden part hidden.
function Common.fadeCopy(copy: Model, amount: number)
	for _, d in copy:GetDescendants() do
		if (d:IsA("BasePart") and d.Name ~= "HumanoidRootPart") or d:IsA("Decal") then
			(d :: any).LocalTransparencyModifier = amount
		end
	end
end

--- A frame at `at` whose +Y is `up` (any unit vector, straight up included).
function Common.alongUp(at: Vector3, up: Vector3): CFrame
	local side = up:Cross(Vector3.zAxis)
	if side.Magnitude < 0.01 then
		side = up:Cross(Vector3.xAxis)
	end
	return CFrame.fromMatrix(at, side.Unit, up.Unit)
end

-- A beam between two attachments on `base` and `top`, soft-edged (the soft glow stretched along it).
local function columnBeam(a0: Attachment, a1: Attachment, colour: Color3, width: number): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	beam.Texture = Lib.MxGlow.id
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength = 1
	beam.FaceCamera = true
	beam.LightEmission = 1
	beam.LightInfluence = 0
	beam.Brightness = 2
	beam.Color = ColorSequence.new(colour)
	beam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(0.75, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	beam.Width0 = width
	beam.Width1 = width * 1.3
	beam.Segments = 1
	beam.Parent = a0.Parent
	return beam
end

--- The class light: a column standing on `at` along `up` (a unit vector) to `height` studs, white with the palette's
--- edge, its top jumping for LIGHT_SECONDS, a flash at its foot, a PointLight on the rim, then sparkles.
--- Returns when it has started; its pieces remove themselves.
function Common.light(at: Vector3, up: Vector3, height: number, palette: Palette)
	local base = Common.host("HT_RingOutLight", Common.alongUp(at, up))
	-- base's +Y runs along `up`: attachments sit along it
	local foot = Instance.new("Attachment")
	foot.Parent = base
	local top = Instance.new("Attachment")
	top.Position = Vector3.new(0, height, 0)
	top.Parent = base
	local edge = columnBeam(foot, top, palette.light, 12)
	local body = columnBeam(foot, top, palette.white, 5)

	local lamp = Instance.new("PointLight")
	lamp.Color = palette.hot
	lamp.Range = 40
	lamp.Brightness = 4
	lamp.Shadows = false
	lamp.Parent = base
	TweenService:Create(
		lamp,
		TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Brightness = 0 }
	):Play()

	Common.flash(at, 14, palette.white)
	local lines = Common.emitter(
		base,
		Lib.LibLensLine,
		ColorSequence.new(palette.white, palette.light),
		FxKit.fade(0, 3, 1, 1),
		NumberRange.new(0.15, 0.3),
		NumberRange.new(60, 110)
	)
	lines.EmissionDirection = Enum.NormalId.Top
	lines.SpreadAngle = Vector2.new(6, 6)
	lines.Rotation = NumberRange.new(0)
	Common.emit(lines, 6)

	-- The flicker: the top jumps between 60 and 110 % of full height, each step 0.08 to 0.2 s, as Smash's does.
	local started = os.clock()
	local nextJump = 0
	local connection: RBXScriptConnection? = nil
	connection = RunService.Heartbeat:Connect(function()
		local t = os.clock() - started
		if t >= Common.LIGHT_SECONDS then
			if connection then
				connection:Disconnect()
			end
			edge:Destroy()
			body:Destroy()
			return
		end
		if t >= nextJump then
			nextJump = t + 0.08 + math.random() * 0.12
			local share = 0.6 + math.random() * 0.5
			top.Position = Vector3.new(0, height * share, 0)
			local thin = 1 - 0.6 * (t / Common.LIGHT_SECONDS)
			edge.Width0, edge.Width1 = 12 * thin, 15 * thin
			body.Width0, body.Width1 = 5 * thin, 6.5 * thin
		end
	end)

	-- Then sparkles drifting up the column's line.
	task.delay(Common.LIGHT_SECONDS * 0.6, function()
		local sparkles = Common.emitter(
			base,
			Lib.SparkleThin,
			ColorSequence.new(palette.white, palette.light),
			FxKit.fade(0, 1.4, 1, 0),
			NumberRange.new(0.4, Common.SPARKLE_SECONDS),
			NumberRange.new(8, 18)
		)
		sparkles.EmissionDirection = Enum.NormalId.Top
		sparkles.SpreadAngle = Vector2.new(20, 20)
		sparkles.Shape = Enum.ParticleEmitterShape.Cylinder
		sparkles.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		local box = FxKit.hiddenPart("HT_RingOutSparkles", Vector3.new(6, height * 0.8, 6), base)
		box.CFrame = base.CFrame * CFrame.new(0, height * 0.4, 0)
		sparkles.Parent = box
		Common.emit(sparkles, 14)
	end)
	task.delay(Common.LIGHT_SECONDS + Common.SPARKLE_SECONDS + 0.5, function()
		base:Destroy()
	end)
end

--- Where the column stands for a place: on the crossing, reaching LIGHT_ABOVE_FLOOR above the floor along its lean.
function Common.lightFor(place: any, floorY: number): (Vector3, Vector3, number)
	local at = Vector3.new(place.x, place.y, place.z)
	local up = Vector3.new(place.upX, place.upY, place.upZ)
	local rise = math.max(10, floorY + Common.LIGHT_ABOVE_FLOOR - place.y)
	return at, up, rise / math.max(up.Y, 0.2)
end

return Common
