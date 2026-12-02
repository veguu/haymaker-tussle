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
local Dash = require(script.Parent:WaitForChild("Dash"))
local Air = require(script.Parent:WaitForChild("Air"))
local Config = require(script.Parent:WaitForChild("Config"))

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
	-- piece 4
	dash: Dash.State,
	jump: Air.State,
	fall: VectorForce,
	groundAt: number,
	onGround: boolean,
	landed: ((vx: number, vz: number, airSeconds: number) -> ())?,
	squatUntil: number?, -- the crouch before a jump ends (os.clock); nil when not crouching
	onTakeoff: ((result: string) -> ())?,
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
	-- Piece 4: the jump's extra fall, a world-space force on while a jump is falling (physics, not a velocity write).
	local fall = Instance.new("VectorForce")
	fall.Name = "StudyJumpFall"
	fall.Attachment0 = attachment
	fall.RelativeTo = Enum.ActuatorRelativeTo.World
	fall.ApplyAtCenterOfMass = true
	fall.Force = Vector3.zero
	fall.Parent = root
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
		dash = Dash.new(),
		jump = Air.new(),
		fall = fall,
		groundAt = -math.huge,
		onGround = true,
		landed = nil,
		squatUntil = nil,
		onTakeoff = nil,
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

-- Piece 4: the jump's take-off at the end of the crouch (defined with tapJump, below; step calls it).
local takeoff: (self: Drive, t: number) -> string

--- Piece 4: the jump's ground and air bookkeeping, every frame, knocked or not. Sets self.onGround.
local function airFrame(self: Drive, t: number)
	local sensor = self.sensor
	local onGround = if sensor then sensor.SensedPart ~= nil else true
	self.onGround = onGround
	if onGround then
		self.groundAt = t
	end
	local v = self.root.AssemblyLinearVelocity
	local j = self.jump
	if j.airborne and onGround and v.Y <= 2 and Air.canLand(Config.Jump :: any, j, t) then
		local airSeconds = t - j.takeoffAt
		Air.land(j, t)
		-- Touchdown: one impulse takes away the fall, so the GroundController isn't left catching a 60 studs/s drop
		-- (build move-2 measured: the body sank 0.85 studs under standing height and lost 69 -> 49 studs/s to the
		-- floor contact for a frame).
		if v.Y < 0 then
			self.root:ApplyImpulse(Vector3.new(0, -v.Y, 0) * self.root.AssemblyMass)
		end
		if not self.released then
			-- Hand back to running at the body's real flat speed: no seam, no dead stop (piece 2's rule).
			Momentum.moving(Config.Run :: any, self.state, v.X, v.Z)
		end
		if self.landed then
			self.landed(v.X, v.Z, airSeconds)
		end
	end
	-- The extra fall: a world force while a jump is falling in the air (off on the ground, so it never presses a
	-- slide into the floor).
	local extra = if j.airborne and not onGround then Air.extraFall(Config.Jump :: any, v.Y) else 0
	self.fall.Force = Vector3.new(0, extra * self.root.AssemblyMass, 0)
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
	local t = os.clock()
	airFrame(self, t)
	if self.squatUntil then
		if self.released then
			self.squatUntil = nil -- knocked mid-crouch: no jump
		elseif t >= self.squatUntil then
			takeoff(self, t)
		end
	end
	if self.released then
		return
	end
	local s = self.state
	if self.jump.airborne and self.mode == "controller" then
		-- In the air (owner, second try: "you should be able to control the direction mid air"): the heading turns toward
		-- the keys at AirTurnRate, and the AirController pushes the flat velocity round to it with a capped force
		-- (AirSteerAccel), keeping its speed. No keys: the arc carries on. The model's own run doesn't step.
		local jcfg = Config.Jump :: any
		local cm = self.cm :: ControllerManager
		local air = self.air :: AirController
		local v = self.root.AssemblyLinearVelocity
		local flatSpeed = Vector3.new(v.X, 0, v.Z).Magnitude
		s.hx, s.hz = Air.steer(jcfg, s.hx, s.hz, ix, iz, dt)
		cm.ActiveController = air
		air.MoveMaxForce = (jcfg.AirSteerAccel or 0) * self.root.AssemblyMass
		cm.BaseMoveSpeed = flatSpeed
		cm.MovingDirection = Vector3.new(s.hx, 0, s.hz)
		cm.FacingDirection = Vector3.new(s.hx, 0, s.hz)
		return
	end
	local dcfg = Config.Dash :: any
	local hx0, hz0 = s.hx, s.hz
	s = Momentum.step(runCfg, s, ix, iz, dt, boosting, Dash.turnScale(dcfg, self.dash, t))
	if Dash.active(dcfg, self.dash, t) then
		-- First try (owner): turning against a dash has "a LOT of friction" but is never locked.
		local angle = math.atan2(hx0 * s.hz - hz0 * s.hx, hx0 * s.hx + hz0 * s.hz)
		Dash.turned(dcfg, self.dash, angle, s.hx, s.hz)
	end
	local vx, vz = Momentum.velocity(s)
	-- Piece 4: the dash burst rides on top of the run (same target speed, so the controller holds it, then the fade
	-- hands back to the run with no seam).
	local bx, bz = Dash.burst(dcfg, self.dash, t)
	vx += bx
	vz += bz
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
		-- Air control is for jumps only: a ring-out or a knock still falls with none.
		local airCtl = self.air :: AirController
		airCtl.MoveMaxForce = 0
		cm.ActiveController = if self.onGround then ground else self.air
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

--- Piece 4: Q tapped. Returns Dash.try's result; on "started" one impulse makes it sudden, and `step` holds the burst.
function Drive.tapDash(self: Drive): string
	local t = os.clock()
	local s = self.state
	local r = Dash.try(
		Config.Dash :: any,
		self.dash,
		t,
		s.speed,
		s.hx,
		s.hz,
		self.released or self.jump.airborne
	)
	if r == "started" then
		local d = self.dash
		self.root:ApplyImpulse(Vector3.new(d.dx, 0, d.dz) * d.strength * self.root.AssemblyMass)
	end
	return r
end

--- Piece 4: Space pressed. Returns Air.tryJump's result; on "started" one impulse (up + forward along the heading,
--- scaled by speed) and the air controller takes over.
takeoff = function(self: Drive, t: number): string
	local jcfg = Config.Jump
	self.squatUntil = nil
	local r =
		Air.tryJump(jcfg :: any, self.jump, t, true, self.released or self.mode ~= "controller")
	if r ~= "started" then
		if self.onTakeoff then
			self.onTakeoff(r)
		end
		return r
	end
	local s = self.state
	local fx, up, fz = Air.launch(jcfg :: any, s.speed, s.hx, s.hz)
	local v = self.root.AssemblyLinearVelocity
	if self.cm then
		self.cm.ActiveController = self.air
	end
	self.root:ApplyImpulse(Vector3.new(fx, up - v.Y, fz) * self.root.AssemblyMass)
	if self.onTakeoff then
		self.onTakeoff(r)
	end
	return r
end

--- Space pressed. The owner (2026-11-27): "the legs and torso should sink down in like a crouch-like pose, and then
--- spring up". So the press starts a crouch of Jump.SquatSeconds on the ground (returns "squat"; the clip plays it)
--- and the impulse fires when it ends (onTakeoff). 0 seconds = the old instant jump ("started"). The ground, the
--- cooldown and a knock are checked on the press; a knock during the crouch cancels it.
function Drive.tapJump(self: Drive): string
	local t = os.clock()
	local jcfg = Config.Jump
	if self.squatUntil then
		return "squatting"
	end
	if self.released or self.mode ~= "controller" then
		return "blocked"
	end
	if self.jump.airborne or not (self.onGround or t - self.groundAt <= jcfg.Coyote) then
		return "air"
	end
	if t < self.jump.readyAt then
		return "cooldown"
	end
	local squat = jcfg.SquatSeconds or 0
	if squat <= 0 then
		return takeoff(self, t)
	end
	self.squatUntil = t + squat
	return "squat"
end

--- Piece 4: the air kick's lunge, a velocity change (studs/s) along the kick's line.
function Drive.lunge(self: Drive, dv: Vector3)
	if dv.Magnitude > 0 then
		self.root:ApplyImpulse(dv * self.root.AssemblyMass)
	end
end

--- Piece 4: a dash in flight ends when something else takes the body (a knock, a wall bounce).
function Drive.endDash(self: Drive)
	self.dash.strength = 0
end

--- Knockback takes the body: stop driving it.
function Drive.release(self: Drive)
	self.released = true
	self.dash.strength = 0
	if self.air then
		self.air.MoveMaxForce = 0
	end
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
	self.fall:Destroy()
end

return Drive
