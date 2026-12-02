--!strict
-- Drive - turns the Momentum model into PHYSICS for one body (User rule: movement is driven by physics; never
-- write the root's CFrame or velocity every frame, no LinearVelocity, tweens or curves for player movement).
-- Runs where the body is simulated: the owning client for a player, the server for the bot.
--
-- Two approaches, switched live by Config.Drive.Mode (the "Drive" page):
--   "humanoid":   Humanoid:Move(direction) with WalkSpeed set to the model's speed each frame. The Humanoid's
--                 own controller pushes the body. AutoRotate is off; an AlignOrientation faces the heading.
--   "controller": a ControllerManager with a GroundController (and an AirController for falling), the
--                 Humanoid's state machine off. BaseMoveSpeed + MovingDirection + FacingDirection each frame.
-- Knockback takes over with `release()` and hands back with `regain(vx, vz)` (KnockBody calls both).
-- Not in the Lune specs (Instances); Momentum, which holds every rule, is.

local Momentum = require(script.Parent:WaitForChild("Momentum"))

local Drive = {}
Drive.__index = Drive

export type Settings = {
	Mode: string,
	AccelerationTime: number,
	DecelerationTime: number,
	GroundOffset: number,
	Friction: number,
	FacingResponsiveness: number,
	[string]: any,
}

export type Drive = {
	humanoid: Humanoid,
	root: BasePart,
	state: Momentum.State,
	mode: string,
	released: boolean,
	align: AlignOrientation,
	cm: ControllerManager?,
	ground: GroundController?,
	air: AirController?,
	sensor: ControllerPartSensor?,
	-- measuring
	lastVX: number,
	lastVZ: number,
}

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

function Drive.new(humanoid: Humanoid, root: BasePart): Drive
	local look = flat(root.CFrame.LookVector)
	local state = if look.Magnitude > 1e-3
		then Momentum.new(look.Unit.X, look.Unit.Z)
		else Momentum.new()
	local attachment = Instance.new("Attachment")
	attachment.Name = "StudyDriveAttachment"
	attachment.Parent = root
	local align = Instance.new("AlignOrientation")
	align.Name = "StudyDriveFacing"
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment
	align.Attachment0 = attachment
	align.MaxTorque = 1e7
	align.Enabled = false
	align.Parent = root
	local self = setmetatable({
		humanoid = humanoid,
		root = root,
		state = state,
		mode = "",
		released = false,
		align = align,
		cm = nil,
		ground = nil,
		air = nil,
		sensor = nil,
		lastVX = 0,
		lastVZ = 0,
	}, Drive)
	return (self :: any) :: Drive
end

local function buildController(self: Drive, cfg: Settings)
	if self.cm then
		return
	end
	local sensor = Instance.new("ControllerPartSensor")
	sensor.Name = "StudyGroundSensor"
	sensor.SensorMode = Enum.SensorMode.Floor
	sensor.SearchDistance = cfg.GroundOffset + 1.5
	sensor.Parent = self.root
	local cm = Instance.new("ControllerManager")
	cm.Name = "StudyControllerManager"
	cm.RootPart = self.root
	cm.GroundSensor = sensor
	cm.BaseTurnSpeed = 30 -- the model already limits turning; this only has to keep up
	local ground = Instance.new("GroundController")
	ground.GroundOffset = cfg.GroundOffset
	ground.AccelerationTime = cfg.AccelerationTime
	ground.DecelerationTime = cfg.DecelerationTime
	ground.Friction = cfg.Friction
	ground.FrictionWeight = 10
	ground.Parent = cm
	local air = Instance.new("AirController")
	air.MoveMaxForce = 0 -- no air control: a ring-out falls
	air.Parent = cm
	cm.Parent = self.humanoid.Parent
	self.cm, self.ground, self.air, self.sensor = cm, ground, air, sensor
end

local function setMode(self: Drive, cfg: Settings)
	if self.mode == cfg.Mode then
		return
	end
	self.mode = cfg.Mode
	if cfg.Mode == "controller" then
		buildController(self, cfg)
		self.align.Enabled = false
		self.humanoid:Move(Vector3.zero)
		self.humanoid.EvaluateStateMachine = false
		self.humanoid.AutoRotate = false
		local cm = self.cm :: ControllerManager
		cm.ActiveController = if self.released then nil else self.ground
	else
		if self.cm then
			self.cm.ActiveController = nil
		end
		self.humanoid.EvaluateStateMachine = true
		self.humanoid.AutoRotate = false
		self.align.Enabled = not self.released
	end
end

--- One frame: step the model with world input (ix, iz) and hand the result to physics.
function Drive.step(
	self: Drive,
	runCfg: Momentum.Settings,
	cfg: Settings,
	ix: number,
	iz: number,
	dt: number,
	boosting: boolean?
)
	setMode(self, cfg)
	if self.released then
		return
	end
	local s = Momentum.step(runCfg, self.state, ix, iz, dt, boosting)
	local vx, vz = Momentum.velocity(s)
	self.lastVX, self.lastVZ = vx, vz
	local speed = math.sqrt(vx * vx + vz * vz)
	local dir = if speed > 1e-3 then Vector3.new(vx / speed, 0, vz / speed) else Vector3.zero
	local facing = CFrame.lookAt(Vector3.zero, Vector3.new(s.hx, 0, s.hz))
	if self.mode == "controller" then
		local cm = self.cm :: ControllerManager
		if cfg.KeepAwake then
			self.root:ApplyImpulse(Vector3.new(0, 1e-3, 0) * self.root.AssemblyMass)
		end
		local ground = self.ground :: GroundController
		ground.AccelerationTime = cfg.AccelerationTime
		ground.DecelerationTime = cfg.DecelerationTime
		-- Ground or air: the sensor finds a floor within reach.
		local sensor = self.sensor :: ControllerPartSensor
		local onGround = sensor.SensedPart ~= nil
		cm.ActiveController = if onGround then ground else self.air
		cm.BaseMoveSpeed = speed
		cm.MovingDirection = dir
		cm.FacingDirection = facing.LookVector
	else
		self.align.Responsiveness = cfg.FacingResponsiveness
		self.align.CFrame = facing
		self.align.Enabled = true
		self.humanoid.WalkSpeed = speed
		self.humanoid:Move(dir, false)
	end
end

--- Knockback takes the body: stop driving it.
function Drive.release(self: Drive)
	self.released = true
	self.align.Enabled = false
	if self.cm then
		self.cm.ActiveController = nil
	end
	self.humanoid:Move(Vector3.zero)
end

--- Knockback hands the body back, travelling at (vx, vz): running carries on from there.
function Drive.regain(self: Drive, runCfg: Momentum.Settings, vx: number, vz: number)
	self.released = false
	Momentum.moving(runCfg, self.state, vx, vz)
	-- Force setMode to re-apply the controllers on the next step.
	self.mode = ""
end

--- The puncher's recoil (stage B).
function Drive.recoil(
	self: Drive,
	dx: number,
	dz: number,
	push: number,
	amount: number,
	seconds: number,
	curve: Momentum.Curve
)
	Momentum.recoil(self.state, dx, dz, push, amount, seconds, curve)
end

function Drive.destroy(self: Drive)
	if self.cm then
		self.cm:Destroy()
	end
	if self.sensor then
		self.sensor:Destroy()
	end
	self.align:Destroy()
end

return Drive
