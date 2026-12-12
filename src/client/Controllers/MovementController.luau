--!strict
-- MovementController - runs the local character's momentum.
--
-- THE MODEL. This client owns and simulates its own character so movement is
-- instant. Core/Momentum decides speed and heading; the Humanoid is then told
-- exactly that with WalkSpeed and Move, so it keeps doing floor contact, gravity
-- and collisions and has nothing to fight. This is the only place that writes
-- WalkSpeed. The server will measure real speed itself and never asks for it.
--
-- Input comes from the stock PlayerModule (keyboard, thumbstick and gamepad),
-- layered on top rather than forked: its ControlModule hands every move to a
-- `moveFunction` field, so we replace that one field to receive the input
-- instead of moving the character. This controller is then the only Move caller.
-- That field is not a documented API, so a missing one warns loudly at startup.
--
-- Also here, because they all shape this one body's movement: Q's short, hard-to-steer burst
-- (Core/Momentum), the recovery lift on a punch thrown while falling off the edge (Core/AirRecovery),
-- and the steering of a launched body (Core/DiveKick). A knock ends a burst and any recovery lift.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local StarterPlayer = game:GetService("StarterPlayer")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Signal = require(ReplicatedStorage.Packages.Signal)
local Trove = require(ReplicatedStorage.Packages.Trove)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Pond = require(ReplicatedStorage.Shared.Core.Pond)
local AirPunch = require(ReplicatedStorage.Shared.Core.AirPunch)
local AirRecovery = require(ReplicatedStorage.Shared.Core.AirRecovery)
local Clash = require(ReplicatedStorage.Shared.Core.Clash)
local BumpPredict = require(ReplicatedStorage.Shared.BumpPredict)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local DiveKick = require(ReplicatedStorage.Shared.Core.DiveKick)
local AimAssist = require(ReplicatedStorage.Shared.Core.AimAssist)
local Jump = require(ReplicatedStorage.Shared.Core.Jump)
local Momentum = require(ReplicatedStorage.Shared.Core.Momentum)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local QShape = require(ReplicatedStorage.Shared.Core.QShape)
local SkillMove = require(ReplicatedStorage.Shared.Core.SkillMove)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)

local STEP_NAME = "HaymakerMovement"
local STEP_PRIORITY = Enum.RenderPriority.Input.Value + 1
local INPUT_STALE_SECONDS = 0.25
local MIN_LIFT = 1 -- below this a knock isn't a lift, just the floor's own tiny motion
local LAND_CHECK_SECONDS = 0.25 -- a jump can't count as landed this soon
local PUSH_GRACE_SECONDS = 0.05 -- a body gets this long to catch up with its own push
local COYOTE_SECONDS = 0.1 -- a jump pressed this soon after running off an edge still goes
local SKILL_MOVE_WAIT = 0.15 -- a kit move the step can't start within this long is dropped
local UNDO_SECONDS = 1 -- a refused punch's push is taken back only if the answer comes this soon

-- The rework's numbers (Config/CombatConfig) win over the generated GameConfig.Movement.
local cfg = CombatConfig.movementSettings(GameConfig.Movement :: any)
local kickCfg = GameConfig.Kick
local airCfg = GameConfig.AirRecovery
local jumpCfg = GameConfig.Jump
local punchCfg = GameConfig.Punch
-- How near a puncher throwing a chain may come to whoever is in front: about a fist's reach, so the fist
-- lands ON them. (At the stock LockMinDistance of 2.4 the jab and the straight, which reach 3.3 to 3.9
-- studs, went through the target's body: seen in a side recording, 2026-11-29.)
local stringRoomCfg: any = table.clone(GameConfig.Punch :: any)
stringRoomCfg.LockMinDistance = CombatConfig.Punch.StepStop
local GLIDE_LAND_SECONDS = 0.05 -- an air punch's glide can't count as landed this soon
local LUNGE_STALE_SECONDS = 0.25 -- an air punch's push not stepped for this long is dropped, not resumed
local LUNGE_FACE_SECONDS = 0.05 -- the body keeps facing its aim this long past the strike
-- A dive that has met the floor counts as landed after this long even if FloorMaterial never says so.
local DIVE_TOUCH_SECONDS = 0.2

local MovementController = Knit.CreateController({
	Name = "MovementController",
	-- Fires when the local player starts a propel.
	Propelled = Signal.new(),
	-- A propel press that the rules turned down (still cooling down, stunned, held). The HUD shows it
	-- without touching the cooldown it's already drawing.
	PropelBlocked = Signal.new(),
	-- The body really left the floor in a jump of its own: its flat speed and its upward speed.
	Jumped = Signal.new(),
	-- A hit's knockback reached this body (never a punch's own recoil).
	Knocked = Signal.new(),
	-- What the HUD reads, written once per movement step from the real state. Never read back by
	-- movement itself. Times are os.clock().
	Hud = {
		mode = "run", -- what is moving the body this step, for the feel recorder: run, air, jump, knock, launch, flight, dive, glide, lunge, drag, held, clash
		speed = 0, -- real flat speed, studs/s, from the root's velocity
		propelLeft = 0, -- seconds of propel cooldown left
		jumpReadyAt = 0, -- when Space can jump again
		coyote = false, -- just off an edge: a jump pressed now still goes (COYOTE_SECONDS)
		-- THE KNOCK LOCK: seconds until a hit's knock has faded enough to dash or jump again (Moves.knockWait);
		-- 0 when free. MoveController reads it.
		knockWait = 0,
	},
})

type Input = { move: Vector3, cameraRelative: boolean, at: number }

-- AN AIR PUNCH'S PUSH (Core/AirPunch, design/air-punch-plan.md): one push worked out like a throw, added to what
-- the body is already doing. `goal`, `strikeAt` and `launched` are set at the click; the push itself is worked
-- out at the next movement step, from the body as it is then. `x`, `z` are what it adds to the flat velocity
-- now, `up` the vertical speed it has given so far, `given` how many seconds' worth of the full push the body
-- has really had. `shed` is the share of a launch being given up as the push comes in.
type Lunge = {
	goal: Vector3,
	strikeAt: number,
	whole: number, -- the punch's whole windup
	launched: boolean,
	face: Vector3?,
	thrown: boolean,
	at: number,
	lastAt: number,
	given: number,
	share: number,
	pushX: number,
	pushY: number,
	pushZ: number,
	shedX: number,
	shedY: number,
	shedZ: number,
	up: number,
	x: number,
	z: number,
	hit: boolean,
	done: boolean, -- no longer held: it only fades from here (the strike has passed, it hit, or a wall)
}

-- A FLIGHT: the body is carried along one line at one speed (the rework's dashes, the aimed propulsion,
-- the slam's dive; MoveController starts them). Nothing steers it while it lasts.
export type Flight = {
	dir: Vector3, -- unit; may point up or down
	speed: number, -- studs/s
	distance: number, -- it ends after this far ...
	seconds: number, -- ... or this long
	ground: boolean, -- a ground dash: it runs along the floor, and the body's own rise and fall are left alone
	landEnds: boolean?, -- an air dive: over the moment it touches the floor
	ramp: number?, -- seconds to build up to `speed` (none: at full speed from the first step)
	hover: boolean?, -- it holds the body where it is for `seconds` (a float): standing still is not "blocked"
	exitSpeed: number, -- the running speed kept along it afterwards
	contactSpeed: number?, -- ... and when `stopWhen` ended it, if that is less
	-- With a taper the speed is a curve (Moves.dashSpeedAt): most of the push at the start, easing down to
	-- exitSpeed, covering the same distance in the same time. Without one it is `speed` throughout.
	taper: number?,
	-- A plain dash: a kit skill may cut what is left of it (CutDash, Input.DashEndCancels), and `cut` asks for that.
	cuttable: boolean?,
	cut: boolean?,
	behind: number?, -- never closer than this to a fighter ahead: it follows them instead of running through
	-- With `behind`: waiting a step behind that fighter is not "blocked" (a carry the server starts late, the Claw
	-- Drag); the flight goes on until its distance or its seconds are used up.
	follows: boolean?,
	-- A blink: it ends at exactly `distance`. (At this speed one long frame is several studs: measured 2026-12-02, a
	-- 22-stud step went anywhere from 12 to 30.)
	exact: boolean?,
	-- A kit's Q move (Core/QShape, design/kits/ringout_q_feel_plan_v1.md): its speed follows the shape over time
	-- instead of `speed`, `ramp` and `taper`; a glide's shape also sets the rise and fall (the run's own height, from
	-- the floor or the air).
	shape: QShape.Shape?,
	steer: number?, -- radians a second the movement keys may turn it while it lasts (none: it holds its line)
	stopWhen: (() -> boolean)?, -- checked every step: true ends it ("contact")
	-- Why it ended: "arrived", "landed", "contact", "blocked" (something solid), "stunned" or "knocked".
	onEnd: ((reason: string) -> ())?,
}

local function worldInput(input: Input): (number, number)
	-- A stale input means the stock controls stopped reporting (disabled, or a
	-- menu): treat that as no input rather than running on forever.
	if os.clock() - input.at > INPUT_STALE_SECONDS then
		return 0, 0
	end
	local move = input.move
	if move.Magnitude < 0.001 then
		return 0, 0
	end
	if not input.cameraRelative then
		return move.X, move.Z
	end
	local camera = workspace.CurrentCamera
	if not camera then
		return 0, 0
	end
	local look = camera.CFrame.LookVector
	local forward = Vector3.new(look.X, 0, look.Z)
	if forward.Magnitude < 0.001 then
		-- Camera pointing straight down or up: fall back to its up vector.
		local up = camera.CFrame.UpVector
		forward = Vector3.new(up.X, 0, up.Z)
	end
	forward = forward.Unit
	local right = Vector3.new(-forward.Z, 0, forward.X)
	-- Camera-relative input is -Z forward, +X right.
	local world = forward * -move.Z + right * move.X
	return world.X, world.Z
end

-- Works out W, S or A/D from the world direction, relative to where the camera
-- looks. Also returns how much of it points right (-1 left to +1 right).
local function driveOf(x: number, z: number): (Momentum.Drive, number)
	local camera = workspace.CurrentCamera
	local length = math.sqrt(x * x + z * z)
	if not camera or length < 0.001 then
		return "side", 0
	end
	local look = camera.CFrame.LookVector
	local flat = math.sqrt(look.X * look.X + look.Z * look.Z)
	if flat < 0.001 then
		return "forward", 0
	end
	local forwardX, forwardZ = look.X / flat, look.Z / flat
	local share = (x * forwardX + z * forwardZ) / length
	local side = (x * -forwardZ + z * forwardX) / length
	if share > cfg.ForwardInputThreshold then
		return "forward", side
	elseif share < -cfg.ForwardInputThreshold then
		return "back", side
	end
	return "side", side
end

-- Current Studio keeps the stock module directly under StarterPlayer; older places
-- copy it into PlayerScripts. Use whichever exists, and never make a second copy.
local function findPlayerModule(player: Player): any
	local playerScripts = player:WaitForChild("PlayerScripts")
	while true do
		local found = playerScripts:FindFirstChild("PlayerModule")
			or StarterPlayer:FindFirstChild("PlayerModule")
		if found then
			return found
		end
		task.wait(0.1)
	end
end

local function makeReadout(): TextLabel?
	-- The rework's readout (speed, what the meter allows, the meter) shows in Studio only: play-test aid.
	local studioReadout = CombatConfig.Debug.MoveReadout and RunService:IsStudio()
	if not (GameConfig.Debug.MoveReadout or studioReadout) then
		return nil
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_MoveReadout"
	gui.ResetOnSpawn = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local label = Instance.new("TextLabel")
	-- Above the developer readouts over the speed bar (bar bottom at 0.92 of the height, 12 px tall, readouts up to
	-- 48 px over it): the top centre belongs to the round HUD's fighters' row (design/hud-area1-plan.md section 7).
	-- FeelLogController's toast takes this same slot for its short life.
	label.AnchorPoint = Vector2.new(0.5, 1)
	label.Position = UDim2.new(0.5, 0, 0.92, -66)
	label.Size = UDim2.fromOffset(340, 28)
	label.BackgroundTransparency = 0.4
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.TextSize = 16
	label.Parent = gui
	return label
end

local function hookInput(player: Player): Input
	local input: Input = { move = Vector3.zero, cameraRelative = false, at = 0 }
	local playerModule = findPlayerModule(player)
	local controlScript = playerModule:WaitForChild("ControlModule")
	local control: any = require(controlScript)
	if control.moveFunction == nil then
		warn("[Haymaker Tussle] ControlModule has no moveFunction; movement input will not work")
		return input
	end
	control.moveFunction = function(_player: Player, move: Vector3, cameraRelative: boolean?)
		input.move = move
		input.cameraRelative = cameraRelative == true
		input.at = os.clock()
	end
	return input
end

function MovementController:_bind(
	character: Model,
	input: Input,
	readout: TextLabel?,
	propelRemote: RemoteEvent?
)
	local trove = Trove.new()
	trove:AttachToInstance(character)

	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart

	humanoid.AutoRotate = false
	if not cfg.JumpEnabled then
		humanoid.UseJumpPower = true
		humanoid.JumpPower = 0
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	end

	-- Body facing follows the heading, so a turn is seen as a turn.
	local attachment = trove:Add(Instance.new("Attachment"))
	attachment.Name = "HT_Facing"
	attachment.Parent = root
	local align = trove:Add(Instance.new("AlignOrientation"))
	align.Name = "HT_Facing"
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment
	align.Attachment0 = attachment
	align.MaxTorque = math.huge
	align.MaxAngularVelocity = math.huge
	align.Responsiveness = cfg.FacingResponsiveness
	align.Parent = root

	-- Lean is on the root joint for now, which only this client sees. The
	-- LeanLeft and LeanRight clips make it visible to everyone in the animation step.
	local rootJoint = root:FindFirstChild("RootJoint") :: Motor6D?
	local baseC0 = if rootJoint then rootJoint.C0 else CFrame.identity
	if rootJoint then
		trove:Add(function()
			rootJoint.C0 = baseC0
		end)
	end

	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.001 then flat.Unit else Vector3.new(0, 0, -1)
	local state = Momentum.new(flat.X, flat.Z)
	local lean = 0
	-- The dash goes on the press, always a plain one: there is no charging it (user, 2026-11-12).
	local propelRequested = false
	-- A kit's mobility skill, or an attack skill's lunge, waiting for the next step (Core/SkillMove).
	-- `id` is the skill to show and tell the server about; a lunge has none.
	local skillMove: { id: string?, cfg: any, at: number }? = nil
	local knockGraceUntil = 0
	local knockLocks = false -- a hit's knock is on this body and has not yet faded to Knock.FreeSpeed
	local thrownAt = -math.huge -- when a knockback last reached this body (a drag gives way to it)
	-- The M1 lock holding this body: who, how far in front of them (fixed when it began), and when it was
	-- last seen, so a string's next punch carries on the same lock rather than starting a new one.
	local lockBy: Model? = nil
	local lockAhead = 0
	local lockSeenAt = -math.huge
	-- The last ground punch's press: for Punch.MoveSeconds after it you run no faster than Punch.MoveSpeed
	-- (Combat.stringSpeed). M1s don't stop you or step you any more (2026-11-16, kits-5b).
	local punchPressedAt: number? = nil
	local lastFrame = 1 / 60 -- seconds the last drawn frame took
	local stepUntil = 0 -- a chain punch's step-in walks the puncher toward whoever is in front until then
	-- A dash pressed while a punch's stun held you: it goes off as the stun ends (Combat.dashBuffered).
	local dashPressedInStun: number? = nil
	-- A jump asked for (MoveController owns Space): `up` is its upward speed, or nil for the running jump's own.
	local jumpRequest: { up: number? }? = nil
	-- The flight carrying this body, and where and when it began.
	local flight: (Flight & { t: number, from: Vector3, steps: number })? = nil
	-- THE JUMP (Space): up, and forward in an arc that grows with speed (Core/Jump), flown as an air run.
	-- THE AIR PUNCH (2026-11-15): a punch thrown in the air glides the body
	-- straight toward what the cursor is on, up to Punch.AirReach studs, over Punch.AirGlideSeconds, and
	-- the punch lands as it arrives (CombatService gives it the longer AirWindup). A plain hitbox: no slam.
	local jumping = false
	local jumpReadyAt = 0
	local glide: { dir: Vector3, speed: number, t: number, rise: number? }? = nil -- `rise`: thrown in a launch
	-- THE AIR PUNCH'S ARC (2026-12-06, CombatConfig.AirPunch.Arc): in place of that glide, one push and a real arc.
	local lunge: Lunge? = nil
	-- A facing held whatever way the body travels (the Trickster Roll: backward it keeps its eyes on the enemy, forward
	-- it turns over the startup; roll_plan.md 9.1 items 1 to 3), until `untilAt` (os.clock()).
	local faceHold: { dir: Vector3, untilAt: number }? = nil
	self._holdFacing = function(dir: Vector3?, seconds: number)
		faceHold = if dir and dir.Magnitude > 0.01
			then { dir = Vector3.new(dir.X, 0, dir.Z).Unit, untilAt = os.clock() + seconds }
			else nil
	end
	local launchPunched = false -- this launch has had its one softening air punch
	local leftFloorAt = 0 -- flat speed the body left the floor with
	local steerX, steerZ = 0, 0 -- a launched body's own steering, on top of its push
	local speedShare = 1 -- how much of running speed stagger leaves
	local pondShare = 1 -- how much of it wading in a pond leaves (Core/Pond), eased on its own
	-- A jump's flight: ordinary movement, but in the air.
	local airRun: { t: number, gravityScale: number, keep: number? }? = nil
	local wasSideSteering = false
	local airSeconds = 0 -- how long since the floor
	local pushX, pushZ = 0, 0 -- what punches thrown in the air are still pushing with
	local pushGraceUntil = 0
	-- THE WALL PUSH-OFF: how many this push dash has left (Dash.WallPushes). THE WALL STICK: held in a wall until
	-- `untilAt`, where it hit. A HARD LANDING reads the last step's falling speed (a landing step has already lost it).
	local pushOffsLeft = 0
	local stuck: { untilAt: number, at: CFrame }? = nil
	local prevFall = 0
	local wasInAir = false
	local wallStuckRemote = Net.client("WallStuckRequest")
	local lift = 0 -- a punch's small lift, waiting for this step's velocity
	local punchRequested = false
	local punchIsUppercut = false -- only an uppercut gives the falling lift
	local rootedUntil = 0 -- a heavy kick's windup holds you still until then
	local lastPush: { x: number, z: number, up: number, at: number, lifted: boolean? }? = nil
	local slammed = false -- driven down by a kick, so its fall isn't lightened
	-- The falling lift: how many this fall, and until when its lighter gravity lasts.
	local lifts = AirRecovery.newLifts()
	local liftUntil = 0
	local liftSet = false -- this step sets the vertical speed to the lift's
	local floorParams = RaycastParams.new()
	floorParams.FilterType = Enum.RaycastFilterType.Exclude
	floorParams.FilterDescendantsInstances = { character }
	local fx = Knit.GetController("FxController")

	-- Who you're locked onto, where their body is, if they're close enough for the aim assist to help.
	local function assistTarget(): BasePart?
		local target = Knit.GetController("LockOnController"):GetTarget()
		local targetRoot = target and target:FindFirstChild("HumanoidRootPart")
		if not targetRoot or not targetRoot:IsA("BasePart") then
			return nil
		end
		if (targetRoot.Position - root.Position).Magnitude > GameConfig.LockOn.AssistRange then
			return nil
		end
		return targetRoot
	end

	-- A SLAM'S DIVE (MoveController starts it): see the step below. `any` because it is one small record
	-- used in two places.
	local dive: any = nil
	local function endDive()
		local ended = dive
		dive = nil
		if ended and ended.onCancel then
			task.spawn(ended.onCancel)
		end
	end

	local function endFlight(reason: string)
		local ended = flight
		flight = nil
		-- Why the last flight ended and how long it had flown, for play tests to read (on this client only).
		if ended then
			character:SetAttribute(
				"HT_LastFlightEnd",
				`{reason} t={math.floor(ended.t * 100 + 0.5) / 100} steps={ended.steps}`
			)
		end
		if ended and ended.onEnd then
			task.spawn(ended.onEnd, reason)
		end
	end

	local function endJump()
		airRun = nil
		jumping = false
		glide = nil
		lunge = nil
		endFlight("knocked")
		endDive()
	end
	trove:Add(endJump)

	-- Only solid parts count as being in the way; fighters never do.
	local function solidParams(): RaycastParams
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = CollectionService:GetTagged("HT_Combatant")
		params.RespectCanCollide = true
		params.IgnoreWater = true
		return params
	end

	-- Where an air punch is aimed: the spot the cursor is on (the floor, or anything solid). Without a
	-- mouse, a little ahead of where the camera looks.
	local function aimSpot(): Vector3
		local camera = workspace.CurrentCamera
		local from = root.Position
		if not camera then
			return from - Vector3.yAxis * 10
		end
		if UserInputService.MouseEnabled then
			local mouse = UserInputService:GetMouseLocation()
			local ray = camera:ViewportPointToRay(mouse.X, mouse.Y)
			local hit = workspace:Raycast(ray.Origin, ray.Direction * 1000, solidParams())
			if hit then
				return hit.Position
			end
			if ray.Direction.Y < -0.01 then
				local reach = (GameConfig.Arena.CenterY - ray.Origin.Y) / ray.Direction.Y
				if reach > 0 then
					return ray.Origin + ray.Direction * reach
				end
			end
		end
		local viewing = camera.CFrame.LookVector
		local level = Vector3.new(viewing.X, 0, viewing.Z)
		local ahead = if level.Magnitude > 0.01 then level.Unit else Vector3.zero
		return from + ahead * punchCfg.AirReach - Vector3.yAxis * 4
	end

	-- The server decides knockback, and this client applies it because it owns the body.
	-- `selfRecoil` is what a punch costs the one who threw it. In the air that's no slowdown and nothing
	-- ended: a whiff costs nothing at all, and a hit a share of its recoil. The vertical speed is left alone.
	self._applyKnock = function(
		velocity: Vector3,
		airUp: number,
		speedKeep: number?,
		selfRecoil: boolean?
	)
		if selfRecoil and humanoid.FloorMaterial == Enum.Material.Air then
			if velocity.X ~= 0 or velocity.Z ~= 0 then
				state = Momentum.addPush(
					state,
					cfg,
					velocity.X * airCfg.HitRecoilShare,
					velocity.Z * airCfg.HitRecoilShare
				)
				pushGraceUntil = os.clock() + PUSH_GRACE_SECONDS
			end
			return
		end
		-- On the floor, what your own punch costs you is speed, and nothing else: it is not a hit, so it can't end a dash
		-- or a jump you have since started, or stop a combo's hold on you.
		if selfRecoil then
			state = Momentum.applyKnock(state, cfg, velocity.X, velocity.Z, speedKeep or 1)
			pushGraceUntil = os.clock() + PUSH_GRACE_SECONDS
			return
		end
		endJump()
		launchPunched = false
		self.Knocked:Fire()
		-- A hit's own lift and fall take over from any recovery lift still running.
		liftUntil, liftSet = 0, false
		state = Momentum.applyKnock(state, cfg, velocity.X, velocity.Z, speedKeep)
		knockGraceUntil = os.clock() + cfg.KnockbackGraceSeconds
		thrownAt = os.clock()
		knockLocks = true -- (a hit, not what your own punch costs you: that path returned above)
		local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
		local current = root.AssemblyLinearVelocity
		-- Never adds lift to someone already rising, so repeated hits can't fly them upward.
		-- A negative air lift is a slam: it drives them down rather than adding to their rise. None at
		-- all leaves the fall exactly as it was, so a hit never holds anyone up.
		local rise = if grounded
			then math.max(current.Y, velocity.Y)
			elseif airUp < 0 then airUp
			elseif airUp == 0 then current.Y
			else math.max(current.Y, airUp)
		if airUp < 0 and not grounded then
			slammed = true
		elseif airUp > 0 then
			slammed = false
		end
		pushX, pushZ = 0, 0
		local vx, vz = Momentum.velocity(state, speedShare * pondShare)
		-- A grounded Humanoid holds itself to the floor, which would cancel the lift.
		if rise > MIN_LIFT then
			humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
		end
		root.AssemblyLinearVelocity = Vector3.new(vx, rise, vz)
		if FeelTap.on then
			FeelTap.note("knock", { vx = vx, vy = rise, vz = vz, air = not grounded })
		end
	end

	-- The server has moved this body somewhere else. Nothing it was doing carries over, or the speed of
	-- a big launch would throw it straight off wherever it was put.
	self._bodyReset = function(face: Vector3?)
		endJump()
		slammed = false
		steerX, steerZ, pushX, pushZ, lift = 0, 0, 0, 0, 0
		punchRequested, propelRequested = false, false
		jumpRequest = nil
		skillMove = nil
		punchPressedAt, dashPressedInStun = nil, nil
		lastPush = nil
		lifts, liftUntil, liftSet = AirRecovery.newLifts(), 0, false
		state = if face and face.Magnitude > 0.01
			then Momentum.new(face.X, face.Z)
			else Momentum.stopped(state)
		root.AssemblyLinearVelocity = Vector3.zero
		knockGraceUntil = 0
	end

	-- An accepted punch, from CombatController. The push is worked out at the next step, from the keys
	-- at that moment. This is the only place one starts, so there's one per punch thrown.
	self._heavyKick = function(seconds: number)
		rootedUntil = os.clock() + seconds
	end

	-- Where an air punch glides to: a fighter you're locked onto or pointing at (stopping just short of
	-- them), else the spot the cursor is on. Never further than Punch.AirReach.
	local function airPunchGoal(): Vector3
		local from = root.Position
		local locked = assistTarget()
		if locked and (locked.Position - from).Magnitude <= punchCfg.AirReach + 3 then
			return locked.Position
		end
		local camera = workspace.CurrentCamera
		if camera and UserInputService.MouseEnabled then
			local mouse = UserInputService:GetMouseLocation()
			local ray = camera:ViewportPointToRay(mouse.X, mouse.Y)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { character }
			params.IgnoreWater = true
			local hit = workspace:Raycast(ray.Origin, ray.Direction * 1000, params)
			local model = hit and hit.Instance:FindFirstAncestorOfClass("Model")
			if model and CollectionService:HasTag(model, "HT_Combatant") then
				-- lihfolk-ignore: findfirstchild-chain (checked on the next line)
				local theirRoot = model:FindFirstChild("HumanoidRootPart") :: BasePart?
				if theirRoot then
					return theirRoot.Position
				end
			end
		end
		return aimSpot()
	end

	self._punchThrown = function(
		swing: string?,
		keepSpeed: boolean?,
		noGlide: boolean?,
		windup: number?
	)
		-- In the air, the punch is the air punch: thrown toward the aim, and nothing else.
		if humanoid.FloorMaterial == Enum.Material.Air then
			local offset = airPunchGoal() - root.Position
			local distance = offset.Magnitude
			local arc: any = (CombatConfig :: any).AirPunch
			if AirPunch.on(arc) then
				-- One push, then physics (Core/AirPunch). Only the aim and the moment of the strike are fixed here:
				-- the push is worked out at the next movement step, from the body as it is then.
				local thrownIn = AirRecovery.isLaunched(airCfg, state.knockX, state.knockZ)
				if thrownIn and launchPunched then
					return -- this launch has been softened once: the punch is thrown out of it with no push
				end
				if AirPunch.travel(arc, distance, punchCfg.AirReach) > 0.5 and not noGlide then
					local level = Vector3.new(offset.X, 0, offset.Z)
					local clock = os.clock()
					lunge = {
						goal = root.Position + offset,
						strikeAt = clock + (windup or punchCfg.AirWindup),
						whole = windup or punchCfg.AirWindup,
						launched = thrownIn,
						face = if level.Magnitude > 0.05 then level.Unit else nil,
						thrown = false,
						at = clock,
						lastAt = clock,
						given = 0,
						share = 0,
						pushX = 0,
						pushY = 0,
						pushZ = 0,
						shedX = 0,
						shedY = 0,
						shedZ = 0,
						up = 0,
						x = 0,
						z = 0,
						hit = false,
						done = false,
					}
					launchPunched = launchPunched or thrownIn
					airRun = nil
					glide = nil
				end
				return
			end
			-- The old glide (AirPunch.Arc = 0).
			-- Stop a little short of whatever it is, so the fist meets them instead of the body.
			local travel = math.clamp(distance - 2.5, 0, punchCfg.AirReach)
			local launched = AirRecovery.isLaunched(airCfg, state.knockX, state.knockZ)
			if launched and launchPunched then
				return -- this launch has been softened once: it carries on, and the punch is thrown out of it
			end
			if travel > 0.5 and not noGlide then
				glide = {
					dir = offset.Unit,
					speed = travel / punchCfg.AirGlideSeconds,
					t = 0,
					rise = if launched then root.AssemblyLinearVelocity.Y else nil,
				}
				launchPunched = launchPunched or launched
				airRun = nil
			end
			return
		end
		punchRequested = true
		punchIsUppercut = swing == "Uppercut"
		-- Locked on and close, roughly in front: the punch turns you to face them.
		local targetRoot = assistTarget()
		if targetRoot then
			local to = targetRoot.Position - root.Position
			local faceX, faceZ = AimAssist.punchFacing(
				GameConfig.LockOn :: any,
				state.headingX,
				state.headingZ,
				to.X,
				to.Z
			)
			if faceX and faceZ then
				local turned = table.clone(state)
				turned.headingX, turned.headingZ = faceX, faceZ
				state = turned
				local facing = Vector3.new(faceX, 0, faceZ)
				align.CFrame = CFrame.lookAt(Vector3.zero, facing)
				root.CFrame = CFrame.lookAt(root.Position, root.Position + facing)
			end
		end
		-- On the ground an M1 keeps you running (the user, 2026-11-16: "you are mobile while doing them ... run
		-- while punching"), held to Punch.MoveSpeed for Punch.MoveSeconds (Combat.stringSpeed), so you keep up
		-- with the target your punches knock on, but can't drag anyone across the map.
		-- A momentum or charged punch (`keepSpeed`) is never held back: the puncher keeps their speed.
		punchPressedAt = if keepSpeed then nil else os.clock()
		-- The way the body really faces (after any turn to the locked-on target above), which is where the
		-- swing goes; the heading follows it so nothing turns the body back mid-string.
		local bodyLook = root.CFrame.LookVector
		local faceX, faceZ = Momentum.facing(state)
		if Vector3.new(bodyLook.X, 0, bodyLook.Z).Magnitude > 0.01 then
			local flatLook = Vector3.new(bodyLook.X, 0, bodyLook.Z).Unit
			faceX, faceZ = flatLook.X, flatLook.Z
			local turned = table.clone(state)
			turned.headingX, turned.headingZ = faceX, faceZ
			state = turned
		end
		-- THE STEP-IN (rework-13). Each chain hit knocks its target about Push studs ahead of the puncher
		-- (the dribble), which is just past a standing punch's reach: measured 2026-11-29, a player
		-- standing still landed hit 1 and whiffed 2 to 4. So a chain punch thrown with someone in front
		-- steps toward them at Punch.StepSpeed and walks on at them for Punch.MoveSeconds (see `stepUntil`),
		-- so the next fist actually reaches. With nobody in front there is no step.
		local step = CombatConfig.Punch.StepSpeed
		if not keepSpeed then
			local someoneAhead = false
			local room = math.huge
			for _, other in CollectionService:GetTagged("HT_Combatant") do
				local otherRoot = other ~= character and other:FindFirstChild("HumanoidRootPart")
				if otherRoot and otherRoot:IsA("BasePart") then
					local offset = otherRoot.Position - root.Position
					local along = offset.X * faceX + offset.Z * faceZ
					local across = math.abs(offset.X * faceZ - offset.Z * faceX)
					if
						along > punchCfg.LockMinDistance
						and along <= CombatConfig.Punch.StepRange
						and across < 2 * punchCfg.LockBodyRadius
						and math.abs(offset.Y) < 6
					then
						someoneAhead = true
						room = math.min(room, along - CombatConfig.Punch.StepStop)
					end
				end
			end
			if someoneAhead then
				stepUntil = os.clock() + punchCfg.MoveSeconds
			end
			-- Never more than the room left before the next frame: at 8 to 15 frames a second the full push went
			-- into the target and out the other side (filmed 2026-12-03).
			step = math.min(step, math.max(room, 0) / lastFrame)
			if someoneAhead and state.speed < step then
				state = Momentum.moving(state, faceX, faceZ, step)
				-- One push on the body itself: the wall check below reads a speed the body doesn't have
				-- yet as "blocked" and takes it away again (measured: 18 asked, 6 for one frame, then 0).
				local falling = root.AssemblyLinearVelocity.Y
				root.AssemblyLinearVelocity = Vector3.new(faceX * step, falling, faceZ * step)
			end
		end
	end
	-- The server refused that punch, so it never happened: its push goes back too.
	self._punchLanded = function()
		local l = lunge
		if not l or l.hit or not l.thrown then
			return
		end
		local keep = (CombatConfig :: any).AirPunch.HitKeep
		l.hit, l.done = true, true
		l.x, l.z = l.x * keep, l.z * keep
		local slowed = table.clone(state)
		slowed.speed = state.speed * keep
		state = slowed
		if FeelTap.on then
			FeelTap.note("lunge", { hit = true, keep = keep })
		end
	end

	self._punchRefused = function()
		punchRequested = false
		if lunge then
			lunge.done = true -- the push it already had can't be taken back; it stops being held and fades
		end
		local pushed = lastPush
		lastPush = nil
		if pushed and os.clock() - pushed.at <= UNDO_SECONDS then
			pushX -= pushed.x
			pushZ -= pushed.z
			lift -= pushed.up
			if pushed.lifted then
				-- The rise it already gave can't be taken back, but its lighter gravity stops, and it
				-- doesn't count against the fall's allowance.
				liftUntil, liftSet = 0, false
				lifts = {
					count = math.max(lifts.count - 1, 0),
					lastAt = -math.huge,
				}
			end
		end
	end

	-- The Dash skill (the Base kit's mobility, Q / B). AbilityController owns the key and calls
	-- RequestDash; the dash goes on the next step.
	self._requestDash = function()
		if self.Hud.knockWait > 0 then
			return -- the knock lock: no dash out of a slide
		end
		propelRequested = true
	end
	trove:Add(function()
		self._requestDash = nil
	end)

	-- A kit's mobility skill (Jet, Slide, Pounce, Ascend) or an attack skill's lunge: it goes on the
	-- next step, where the keys and the body's travel are known. A request the step can't get to within
	-- a moment (stunned, mid-kick) is dropped, not saved up.
	self._requestSkillMove = function(id: string?, move: any)
		skillMove = { id = id, cfg = move, at = os.clock() }
	end
	trove:Add(function()
		self._requestSkillMove = nil
	end)

	-- The nearest other fighter within `range` studs, for a move aimed at one: who, the flat offset to
	-- them, and how far.
	local function nearestFoe(range: number): (Model?, number?, number?, number?)
		local found: { Model } = {}
		local offsets: { { x: number, z: number } } = {}
		for _, other in CollectionService:GetTagged("HT_Combatant") do
			if other == character or not other:IsA("Model") then
				continue
			end
			local otherRoot = other:FindFirstChild("HumanoidRootPart")
			local otherHumanoid = other:FindFirstChildOfClass("Humanoid")
			if
				not otherRoot
				or not otherRoot:IsA("BasePart")
				or not otherHumanoid
				or otherHumanoid.Health <= 0
				or other:GetAttribute("HT_Spectating") ~= nil
			then
				continue
			end
			local offset = otherRoot.Position - root.Position
			table.insert(found, other)
			table.insert(offsets, { x = offset.X, z = offset.Z })
		end
		local index, distance = SkillMove.nearest(range, offsets)
		if index then
			return found[index], offsets[index].x, offsets[index].z, distance
		end
		return nil, nil, nil, nil
	end

	-- THE REWORK'S HOOKS (MoveController owns Space, Q and F and decides the move; this only moves the body).
	self._jump = function(up: number?)
		jumpRequest = { up = up }
	end
	self._fly = function(spec: Flight)
		endFlight("knocked")
		glide = nil
		lunge = nil
		airRun = nil
		local started = table.clone(spec) :: any
		started.t = 0
		started.steps = 0
		started.from = root.Position
		flight = started
		if not spec.ground then
			-- A grounded Humanoid holds itself to the floor: let go of it first.
			humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
		end
	end
	self._flying = function(): boolean
		return flight ~= nil
	end
	self._cutDash = function()
		if flight and flight.cuttable then
			flight.cut = true
		end
		state = Momentum.endPush(state) -- a push dash too: back to the running speed
	end
	-- THE PUSH DASH (design/push-dash-plan.md): speed added along `dir`, then carried by the ordinary step, where
	-- the keys steer and brake it and its drag takes it back to the run. It replaces any flight already running.
	self._push = function(dir: Vector3, spec: Momentum.Push)
		endFlight("knocked")
		glide = nil
		lunge = nil
		state = Momentum.push(state, dir.X, dir.Z, spec)
		pushOffsLeft = (CombatConfig :: any).Dash.WallPushes
		-- the body needs a moment to catch up with the push going in: that is not a wall
		pushGraceUntil = os.clock() + (CombatConfig :: any).Dash.PushOnset + PUSH_GRACE_SECONDS
	end
	self._shaped = function(): boolean
		return flight ~= nil and flight.shape ~= nil
	end
	-- ONE push: the body takes this velocity now, and from here it is an ordinary flight under gravity,
	-- steered like any jump (the aimed propulsion). Nothing writes its speed again.
	self._launch = function(velocity: Vector3)
		endFlight("knocked")
		endDive()
		glide = nil
		lunge = nil
		local level = Vector3.new(velocity.X, 0, velocity.Z)
		state = if level.Magnitude > 0.5
			then Momentum.moving(state, level.X, level.Z, level.Magnitude)
			else Momentum.stopped(state)
		airRun = { t = 0, gravityScale = jumpCfg.GravityScale, keep = level.Magnitude }
		jumping = true
		slammed = false
		liftUntil, liftSet = 0, false
		humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
		root.AssemblyLinearVelocity = velocity
	end
	-- A slam's dive toward `target` (a point on the floor it may land on). The velocity the body has now
	-- is kept: the dive only adds downward pull and bounded steering from here.
	self._dive = function(spec: any)
		endFlight("knocked")
		endDive()
		glide = nil
		lunge = nil
		airRun = nil
		local now3 = root.AssemblyLinearVelocity
		local started = table.clone(spec)
		started.t, started.steps = 0, 0
		started.vx, started.vy, started.vz = now3.X, now3.Y, now3.Z
		-- The steering corrects the arc; it is not a new push. It never asks for more flat speed than the
		-- body had at the click (or `minSpeed`, so a standing hop can still lean a little toward its aim).
		local entry = math.sqrt(now3.X * now3.X + now3.Z * now3.Z)
		started.maxSpeed = math.min(spec.maxSpeed, math.max(entry, spec.minSpeed or 0))
		dive = started
	end
	self._diving = function(): boolean
		return dive ~= nil
	end
	self._aimSpot = aimSpot
	self._facing = function(): Vector3
		local x, z = Momentum.facing(state)
		return Vector3.new(x, 0, z)
	end
	self._keysAim = function(): Vector3?
		local x, z = worldInput(input)
		if x == 0 and z == 0 then
			return nil
		end
		return Vector3.new(x, 0, z)
	end
	trove:Add(function()
		self._keysAim = nil
		self._jump, self._fly, self._flying, self._aimSpot, self._facing = nil, nil, nil, nil, nil
		self._shaped = nil
		self._launch, self._dive, self._diving, self._cutDash = nil, nil, nil, nil
		self._push = nil
	end)

	-- BUMPS, the instant they happen (BumpPredict): in a round, this client watches its own body against
	-- every other fighter with the server's own contact rule (Combat.stepBumpPair, swept so a fast pass
	-- can't skip it), and on contact knocks itself back along the line of the collision at once, by the
	-- server's rule for how hard (Combat.bumpOutcome). Their reaction and the impact show here at the same
	-- moment. The server sees the collision too, for stagger, credit and bots, but leaves this body alone.
	local bumpCfg = GameConfig.Knockback
	local bumpPairs: { [Model]: Combat.BumpPair } = setmetatable({}, { __mode = "k" }) :: any
	local bumpedAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
	self._bumpedAt = bumpedAt
	local function checkBumps(now: number)
		local mine = root.AssemblyLinearVelocity
		for _, other in CollectionService:GetTagged("HT_Combatant") do
			if other == character or not other:IsA("Model") then
				continue
			end
			local otherRoot = other:FindFirstChild("HumanoidRootPart")
			if not otherRoot or not otherRoot:IsA("BasePart") then
				bumpPairs[other] = nil
				continue
			end
			local offset = otherRoot.Position - root.Position
			local theirs = otherRoot.AssemblyLinearVelocity
			local pair = bumpPairs[other] or Combat.newBumpPair()
			local nextPair, closing = Combat.stepBumpPair(
				bumpCfg,
				pair,
				offset.X,
				offset.Z,
				mine.X - theirs.X,
				mine.Z - theirs.Z,
				now
			)
			bumpPairs[other] = nextPair
			if
				not closing
				or math.abs(offset.Y) > bumpCfg.BumpVerticalLimit
				or not BumpPredict.predicted(character, other)
			then
				continue
			end
			local outcome = Combat.bumpOutcome(
				bumpCfg,
				GameConfig.Stagger,
				cfg.PropelSpeed,
				closing,
				mine.X,
				mine.Z,
				theirs.X,
				theirs.Z
			)
			local lineX, lineZ = Combat.bumpDirection(
				root.Position.X,
				root.Position.Z,
				mine.X,
				mine.Z,
				otherRoot.Position.X,
				otherRoot.Position.Z,
				theirs.X,
				theirs.Z
			)
			bumpedAt[other] = now
			self._applyKnock(
				Vector3.new(-lineX * outcome.knockA, 0, -lineZ * outcome.knockA),
				0,
				outcome.keepA
			)
			fx:BumpPuff(character, other, math.max(outcome.knockA, outcome.knockB))
			local anim = Knit.GetController("AnimController")
			anim:HitLanded(nil, character, outcome.knockA)
			anim:HitLanded(nil, other, outcome.knockB)
		end
	end

	trove:BindToRenderStep(STEP_NAME, STEP_PRIORITY, function(dt: number)
		lastFrame = math.clamp(dt, 1 / 240, 0.25)
		-- Off (user, 2026-11-11): running or dashing into someone does nothing at all.
		if bumpCfg.BumpsEnabled then
			checkBumps(os.clock())
		end
		local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
		local hud = self.Hud
		local fallNow = -root.AssemblyLinearVelocity.Y
		local fellAt = math.max(prevFall, fallNow)
		prevFall = fallNow
		-- A HARD LANDING, however the body came to be falling (a jump, a ledge, a launch): a beat in a crouch, half
		-- the running speed gone (Moves.landingKeep). (It sat in the jump's own landing first, and a fall off a ledge
		-- kept all its speed: found in play, 2026-12-07.)
		if grounded and wasInAir then
			local keep = Moves.landingKeep(CombatConfig.Movement, fellAt)
			if keep < 1 then
				local crouched = table.clone(state)
				crouched.speed = state.speed * keep
				crouched.push = nil
				state = crouched
			end
		end
		wasInAir = not grounded
		-- Stuck in a wall by a knock: held where it hit, then it drops (CombatConfig.Knock.WallStick*).
		if stuck then
			if os.clock() < stuck.untilAt and humanoid.Health > 0 then
				root.AssemblyLinearVelocity = Vector3.zero
				root.CFrame = stuck.at
				return
			end
			stuck = nil
		end
		local flatVelocity = root.AssemblyLinearVelocity
		hud.speed = Vector3.new(flatVelocity.X, 0, flatVelocity.Z).Magnitude
		if Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true then
			state.propelCooldownLeft = 0 -- free practice on the training grounds: no dash cooldown
		end
		hud.propelLeft =
			math.max(state.propelCooldownLeft or 0, (self._dashReadyAt or 0) - os.clock(), 0)
		hud.jumpReadyAt = jumpReadyAt
		if knockLocks then
			local knockX, knockZ = state.knockX or 0, state.knockZ or 0
			hud.knockWait = Moves.knockWait(
				(CombatConfig :: any).Knock,
				math.sqrt(knockX * knockX + knockZ * knockZ),
				cfg.KnockbackDecay,
				os.clock() - thrownAt
			)
			knockLocks = hud.knockWait > 0
		else
			hud.knockWait = 0
		end
		-- (The gear shift's meter went 2026-12-06: the keys build up to one running speed, cfg.RunSpeed, and Shift is the
		-- dash. design/run-and-keys-plan.md.)
		local inputX, inputZ = worldInput(input)
		-- Winding up a heavy kick: rooted to the spot, the keys do nothing.
		local rooted = os.clock() < rootedUntil
		if rooted then
			inputX, inputZ = 0, 0
		elseif inputX == 0 and inputZ == 0 and os.clock() < stepUntil then
			-- The step-in: with no key held, a chain punch walks on at whoever it was thrown at, exactly
			-- as if forward were held (so it is capped at Punch.MoveSpeed and stops short of them).
			inputX, inputZ = Momentum.facing(state)
		end
		local drive, side = driveOf(inputX, inputZ)
		-- Locked on: the keys lean a little toward them, when they already point roughly their way.
		do
			local targetRoot = (inputX ~= 0 or inputZ ~= 0) and assistTarget()
			if targetRoot then
				local to = targetRoot.Position - root.Position
				inputX, inputZ =
					AimAssist.bendInput(GameConfig.LockOn :: any, inputX, inputZ, to.X, to.Z)
			end
		end

		local now = os.clock()
		local air = character:GetAttribute("HT_Air")
		airSeconds = if grounded then 0 else airSeconds + dt
		if grounded then
			leftFloorAt = hud.speed
			launchPunched = false
			slammed = false
			lifts, liftUntil, liftSet = AirRecovery.newLifts(), 0, false
		end

		-- In a clash: walks to the spot the server gave, and holds there looking at the other fighter.
		-- A knock takes over at once, because the finishing punch is one.
		local clashAt = character:GetAttribute("HT_ClashAt") :: Vector3?
		if clashAt and now >= knockGraceUntil then
			propelRequested, punchRequested = false, false
			jumpRequest = nil
			pushX, pushZ, lift = 0, 0, 0
			local face = character:GetAttribute("HT_ClashFace") :: Vector3?
			if face then
				state = Momentum.new(face.X, face.Z)
				align.CFrame = CFrame.lookAt(Vector3.zero, face)
			else
				state = Momentum.stopped(state)
			end
			local offset = Vector3.new(clashAt.X - root.Position.X, 0, clashAt.Z - root.Position.Z)
			local walk = Clash.alignSpeed(GameConfig.Clash, offset.Magnitude)
			humanoid.WalkSpeed = walk
			humanoid:Move(if walk > 0 then offset.Unit else Vector3.zero, false)
			if readout then
				readout.Text = `Clash   Stagger {character:GetAttribute("HT_Stagger") or 0}`
			end
			hud.mode = "clash"
			return
		end

		local floating = air == "float"
		-- Eased, so speed follows stagger smoothly, both when it's added and as it recovers.
		local wantShare =
			Combat.staggerSpeedShare(GameConfig.Stagger, character:GetAttribute("HT_Stagger") or 0)
		speedShare += (wantShare - speedShare) * math.min(GameConfig.Stagger.SpeedShareEase * dt, 1)
		-- Wading: worked out from where the body is every frame, so it can't stack, and a death or respawn
		-- (away from the water) clears it at once. It multiplies with stagger and every other speed rule.
		do
			local pondCfg: any = GameConfig.Pond
			local live = ActiveArena.get()
			local wantPond = 1
			if pondCfg.Enabled and live.Pond then
				local at = root.Position
				wantPond = Pond.speedShare(
					live.Pond,
					pondCfg.SpeedMultiplier,
					pondCfg.MaxRootAboveFloor,
					at.X - live.CenterX,
					at.Z - live.CenterZ,
					at.Y - live.CenterY
				)
			end
			pondShare += (wantPond - pondShare) * math.min(pondCfg.Ease * dt, 1)
			character:SetAttribute("HT_Wading", if wantPond < 1 then true else nil)
		end
		-- A round's countdown holds you on your spawn the same way a stun does, without the stun's look.
		local stunned = character:GetAttribute("HT_Stunned") ~= nil
			or character:GetAttribute("HT_RoundHold") ~= nil
			-- Watching a fighter's view: your own body stays where it is (SpectateController).
			or character:GetAttribute("HT_Spectating") ~= nil
		if stunned then
			-- A dash pressed in a punch's stun waits for it to end (Combat.dashBuffered), so a string can be
			-- escaped the moment it lets go (the user, 2026-11-16).
			if propelRequested and character:GetAttribute("HT_Stunned") ~= nil then
				dashPressedInStun = now
			end
			propelRequested, punchRequested = false, false
			jumpRequest = nil
			inputX, inputZ = 0, 0
			drive, side = "side", 0
		elseif dashPressedInStun then
			propelRequested = propelRequested
				or Combat.dashBuffered(punchCfg, dashPressedInStun, now)
			dashPressedInStun = nil
		end
		-- Anything that locks the body ends a flight at once.
		if
			flight
			and (
				stunned
				or character:GetAttribute("HT_Frozen") ~= nil
				or character:GetAttribute("HT_Ultimate") ~= nil
			)
		then
			endFlight("stunned")
		end
		if
			dive
			and (
				stunned
				or character:GetAttribute("HT_Frozen") ~= nil
				or character:GetAttribute("HT_Ultimate") ~= nil
			)
		then
			endDive()
		end
		-- A stun ends a jump's hold on its speed: it used to be given back when the stun let go, and shot the body off.
		if stunned and airRun then
			airRun.keep = nil
		end
		-- Frozen in ice (the Frost kit's Frostbite; StatusService): held where they are. Nothing they
		-- were doing carries on: no travel, no push, no steering. They still fall.
		if character:GetAttribute("HT_Frozen") ~= nil then
			endJump()
			state = Momentum.stopped(state)
			pushX, pushZ, steerX, steerZ = 0, 0, 0, 0
			skillMove = nil
		end
		-- In an ultimate (either side of it): UltimateController sets this body to the timeline. Nothing of
		-- ours moves it, and nothing carries over afterwards.
		if character:GetAttribute("HT_Ultimate") ~= nil then
			state = Momentum.stopped(state)
			pushX, pushZ, steerX, steerZ = 0, 0, 0, 0
			skillMove = nil
			endJump()
			humanoid.WalkSpeed = 0
			humanoid:Move(Vector3.zero, false)
			hud.mode = "held"
			return
		end
		-- Stunned by a punch of someone's M1 string (StatusService): LOCKED in front of them, facing them,
		-- for as long as the stun lasts. Nothing of your own moves you. The user, 2026-11-15: the old lock
		-- "drag[ged] the person to you and teleport[ed] them"; now it keeps the distance you were at when it
		-- began (Combat.lockDistance) and FOLLOWS the spot smoothly, carried at their speed so their punch's
		-- step moves you both together (Combat.lockFollow), never jumping.
		do
			local locked = character:FindFirstChild("HT_DraggedBy")
			local by = if locked and locked:IsA("ObjectValue") then locked.Value else nil
			local byRoot = if by and by:IsA("Model")
				then by:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
				else nil
			if character:GetAttribute("HT_Stunned") ~= nil and byRoot and now - thrownAt > 0.35 then
				local byLook = byRoot.CFrame.LookVector
				local moving = byRoot.AssemblyLinearVelocity
				local from = byRoot.Position
				if by ~= lockBy or now - lockSeenAt > 0.4 then
					local gap = Vector3.new(root.Position.X - from.X, 0, root.Position.Z - from.Z)
					lockBy = by :: Model
					lockAhead = Combat.lockDistance(punchCfg, gap.Magnitude)
				end
				lockSeenAt = now
				-- The spot the server picked for this punch (StatusService HT_LockSpot: in front of them, a step
				-- on) holds still between punches, so it's glided to with nothing to carry. Without one, the
				-- old way: in front of their body as it's seen here.
				local held = character:GetAttribute("HT_LockSpot") :: Vector3?
				local x, z
				if held then
					x, z = held.X, held.Z
					moving = Vector3.zero
				else
					x, z = Combat.lockSpot(punchCfg, from.X, from.Z, byLook.X, byLook.Z, lockAhead)
				end
				-- Never through a wall: it stops at the first solid thing between the puncher and the spot.
				local start = byRoot.Position
				local toward = Vector3.new(x - start.X, 0, z - start.Z)
				if not held and toward.Magnitude > 0.01 then
					local hit = workspace:Raycast(
						start,
						toward.Unit * (toward.Magnitude + punchCfg.LockBodyRadius),
						solidParams()
					)
					x, z = Combat.clipLock(
						punchCfg,
						start.X,
						start.Z,
						x,
						z,
						if hit then hit.Distance else nil
					)
				end
				local nx, nz = Combat.lockFollow(
					punchCfg,
					root.Position.X,
					root.Position.Z,
					x,
					z,
					moving.X,
					moving.Z,
					dt
				)
				local spot = Vector3.new(nx, root.Position.Y, nz)
				state = Momentum.stopped(state)
				pushX, pushZ, steerX, steerZ = 0, 0, 0, 0
				skillMove = nil
				endJump()
				humanoid.WalkSpeed = 0
				humanoid:Move(Vector3.zero, false)
				local facing = Vector3.new(from.X - spot.X, 0, from.Z - spot.Z)
				local stepped = Vector3.new(nx - root.Position.X, 0, nz - root.Position.Z)
				root.CFrame = if facing.Magnitude > 0.05
					then CFrame.lookAt(spot, spot + facing)
					else CFrame.new(spot) * root.CFrame.Rotation
				if facing.Magnitude > 0.05 then
					align.CFrame = CFrame.lookAt(Vector3.zero, facing)
				end
				-- The velocity it really moved at, so everyone else's copy of this body glides too.
				local carried = if dt > 0 then stepped / dt else Vector3.zero
				root.AssemblyLinearVelocity =
					Vector3.new(carried.X, root.AssemblyLinearVelocity.Y, carried.Z)
				hud.mode = "drag"
				return
			end
		end
		-- Anywhere in the air without something else moving the body, the keys steer it.
		local freeAir = not grounded and not floating and not airRun and not stunned
		-- Steering still going on landing carries on along the floor too, and fades there, instead of stopping dead.
		if grounded and not stunned and (steerX ~= 0 or steerZ ~= 0) then
			state = Momentum.addPush(state, cfg, steerX, steerZ)
		end
		if not floating and not freeAir then
			steerX, steerZ = 0, 0
		end
		-- A push still going on landing carries on along the floor, and fades the way knockback does there.
		if grounded and (pushX ~= 0 or pushZ ~= 0) then
			state = Momentum.addPush(state, cfg, pushX, pushZ)
			pushX, pushZ = 0, 0
		end

		-- COYOTE TIME: a jump pressed just after running off an edge still goes. Never out of a jump, a dash or a launch.
		-- (a press at its very end is still waiting here a frame or two later)
		local coyote = not grounded
			and airSeconds <= COYOTE_SECONDS + 0.05
			and not airRun
			and not jumping
			and not glide
			and not lunge
			and not flight
			and not dive
			and now - thrownAt > airSeconds + 0.1
		hud.coyote = coyote and airSeconds <= COYOTE_SECONDS
		local pressed = jumpRequest
		jumpRequest = nil
		if
			pressed
			and not flight
			and (grounded or coyote)
			and not floating
			and not stunned
			and not rooted
			and not jumping
			and now >= jumpReadyAt
			and not Knit.GetController("EndlagController"):IsBusyFor("Jump") -- a landed punch lets it through, as on the server
		then
			-- An ordinary jump: up, and forward with the speed you had. Not while still
			-- recovering from another move (Core/Endlag).
			local moving = root.AssemblyLinearVelocity
			local level = Vector3.new(moving.X, 0, moving.Z)
			local up, forward = Jump.launch(jumpCfg, level.Magnitude)
			-- A standing jump brings its own upward speed (its charge, Core/Moves).
			if pressed.up then
				up = pressed.up
			end
			-- NO JUMP COOLDOWN IN THE LOBBY (the owner, 2026-11-18): it is a fight's rule, and in
			-- the lobby, its practice end too, you may jump again as soon as you land. In a
			-- round (the server marks you HT_InRound) the cooldown stands as before.
			local inRound = Players.LocalPlayer:GetAttribute("HT_InRound") == true
			jumpReadyAt = if inRound then now + jumpCfg.Cooldown else now
			jumping = true
			if forward then
				state = Momentum.moving(state, level.X, level.Z, forward)
			end
			airRun = { t = 0, gravityScale = jumpCfg.GravityScale, keep = forward }
			humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
			local vx, vz = Momentum.velocity(state)
			root.AssemblyLinearVelocity = Vector3.new(vx, up, vz)
			self.Jumped:Fire(level.Magnitude, up)
		end

		if airRun then
			airRun.t += dt
			if grounded and airRun.t >= LAND_CHECK_SECONDS then
				if airRun.keep then
					state = Momentum.landed(state, cfg)
					-- Traction: a landing faster than running speed is taken down to near it.
					local most = cfg.RunSpeed * CombatConfig.Movement.LandingCarry
					if state.speed > most then
						local held = table.clone(state)
						held.speed = most
						state = held
					end
				end
				airRun = nil
				jumping = false
			end
		end

		-- A jump that lost its air run some other way is over once it's back on the floor.
		if jumping and not glide and not airRun and grounded then
			jumping = false
		end

		if glide then
			hud.mode = "glide"
			glide.t += dt
			propelRequested, punchRequested = false, false
			pushX, pushZ, lift = 0, 0, 0
			steerX, steerZ = 0, 0
			local level = Vector3.new(glide.dir.X, 0, glide.dir.Z)
			local done = (grounded and glide.t >= GLIDE_LAND_SECONDS)
				or stunned
				or glide.t >= punchCfg.AirGlideSeconds
			if done and glide.rise then
				-- Out of a launch: most of it carries on from here (AirRecovery.isLaunched).
				state = Momentum.scaleKnock(state, airCfg.LaunchKeep)
				local vx, vz = Momentum.velocity(state, speedShare * pondShare)
				root.AssemblyLinearVelocity = Vector3.new(
					vx,
					AirRecovery.afterGlide(
						airCfg,
						glide.rise :: number,
						workspace.Gravity,
						punchCfg.AirGlideSeconds
					),
					vz
				)
				knockGraceUntil = now + cfg.KnockbackGraceSeconds
				glide = nil
			elseif done then
				-- Arrived: it carries on with a little of the glide's speed, as an ordinary fall.
				state = if level.Magnitude > 0.05
					then Momentum.moving(
						state,
						level.Unit.X,
						level.Unit.Z,
						level.Magnitude * glide.speed * 0.25
					)
					else state
				root.AssemblyLinearVelocity = glide.dir * glide.speed * 0.15
				glide = nil
			else
				humanoid.WalkSpeed = 0
				humanoid:Move(Vector3.zero, false)
				root.AssemblyLinearVelocity = glide.dir * glide.speed
				if level.Magnitude > 0.05 then
					align.CFrame = CFrame.lookAt(Vector3.zero, level)
				end
				if rootJoint then
					rootJoint.C0 = baseC0
				end
				return
			end
		end

		-- A SLAM'S DIVE. The velocity it began with is kept. Extra downward pull blends in over `blend`
		-- seconds (gravity itself stays physics's own), so a rising body rolls over into the dive and a falling
		-- one steepens. The flat velocity is steered toward the landing point by a limited acceleration
		-- (Moves.diveSteer), easing off in time not to overshoot. The first floor it meets ends it, once,
		-- with the speed it was closing at just before contact.
		if dive then
			hud.mode = "dive"
			local d = dive
			d.t += dt
			local moving = root.AssemblyLinearVelocity
			-- The body met the floor a frame or more before FloorMaterial says so: the fall it was asked for
			-- has stopped. From then the dive keeps the speeds it had just BEFORE contact (they pick the
			-- impact's tier and what carries along the floor) and stops driving the body down.
			local touchedFloor = d.touchedAt ~= nil or (d.vy < -20 and moving.Y > d.vy * 0.5)
			if touchedFloor and not d.touchedAt then
				d.touchedAt = d.t
			end
			if
				(grounded and d.t >= GLIDE_LAND_SECONDS)
				or (d.touchedAt and d.t - d.touchedAt >= DIVE_TOUCH_SECONDS)
			then
				dive = nil
				local flatSpeed = math.sqrt(d.vx * d.vx + d.vz * d.vz)
				-- What is left of the flat speed carries along the floor, and traction takes over. The floor
				-- takes the share of the motion that was going INTO it: a steep dive plants, a shallow one
				-- skids on (rework-13; before it the landing kept all of it or, most runs, none: see below).
				local into = math.max(-d.vy, 0)
				local carried = if flatSpeed > 0.01
					then flatSpeed * flatSpeed / math.sqrt(flatSpeed * flatSpeed + into * into)
					else 0
				state = if carried > 1
					then Momentum.moving(state, d.vx, d.vz, math.min(carried, cfg.RunSpeed))
					else Momentum.stopped(state)
				task.spawn(d.onLand, math.max(-d.vy, 0), root.Position)
			else
				-- Something solid took the flat travel (a wall): the dive carries on from what is left of it,
				-- still falling. It never pushes on into the wall.
				-- The FLOOR also takes the flat travel, a frame before FloorMaterial says "landed" (a Humanoid
				-- at WalkSpeed 0 brakes on touch). That is told apart by the fall having stopped too, and it
				-- must not count as a wall, or the landing has no speed left to carry (measured 2026-11-29:
				-- 52 studs/s to 0.1 in one frame on most landings).
				local asked = math.sqrt(d.vx * d.vx + d.vz * d.vz)
				if touchedFloor then
					propelRequested, punchRequested = false, false
					pushX, pushZ, lift, steerX, steerZ = 0, 0, 0, 0, 0
					humanoid.WalkSpeed = 0
					humanoid:Move(Vector3.zero, false)
					return
				end
				if
					d.steps > 2
					and Vector3.new(moving.X, 0, moving.Z).Magnitude < asked * 0.5 - 2
				then
					d.vx, d.vz = moving.X, moving.Z
				end
				d.steps += 1
				local pull = d.gravity * math.min(d.t / math.max(d.blend, 0.001), 1)
				local vy = moving.Y - pull * dt
				local height = math.max(root.Position.Y - d.floorY, 0)
				local timeLeft = Moves.fallTime(height, vy, workspace.Gravity + pull)
				d.vx, d.vz = Moves.diveSteer(
					d.vx,
					d.vz,
					d.target.X - root.Position.X,
					d.target.Z - root.Position.Z,
					timeLeft,
					d.steer,
					d.maxSpeed,
					dt
				)
				d.vy = vy
				propelRequested, punchRequested = false, false
				pushX, pushZ, lift, steerX, steerZ = 0, 0, 0, 0, 0
				humanoid.WalkSpeed = 0
				humanoid:Move(Vector3.zero, false)
				root.AssemblyLinearVelocity = Vector3.new(d.vx, vy, d.vz)
				local heading = Vector3.new(d.vx, 0, d.vz)
				if heading.Magnitude > 2 then
					align.CFrame = CFrame.lookAt(Vector3.zero, heading)
				end
				if rootJoint then
					rootJoint.C0 = baseC0
				end
				return
			end
		end

		if flight then
			hud.mode = "flight"
			local f = flight
			-- Its clock starts with the first step that moves it. (Measured 2026-11-29 at 9 frames a second: counting
			-- the frame BEFORE it moved, a 0.14 s dash was called "blocked" and ended without ever moving.)
			if f.steps > 0 then
				f.t += dt
				-- A shape's own clock stops while it waits a step behind a fighter it carries (the Claw Drag waiting
				-- for the server's carry): its surges are not used up standing still.
				if f.shape and not (f :: any).heldBehind then
					(f :: any).shapeT = ((f :: any).shapeT or 0) + dt
				end
			end
			f.steps += 1
			propelRequested, punchRequested = false, false
			pushX, pushZ, lift = 0, 0, 0
			steerX, steerZ = 0, 0
			if f.steer and f.steer > 0 and (inputX ~= 0 or inputZ ~= 0) then
				local sx, sz = QShape.steer(f.dir.X, f.dir.Z, inputX, inputZ, f.steer * dt)
				f.dir = Vector3.new(sx, 0, sz)
			end
			local level = Vector3.new(f.dir.X, 0, f.dir.Z)
			local along = if level.Magnitude > 0.05 then level.Unit else nil
			-- a steered run's path bends, so its length is counted step by step, not as a straight line from the start
			local here = root.Position
			local open: any = f
			if f.steer then
				local stepped = if open.lastAt
					then (here - open.lastAt) * Vector3.new(1, 0, 1)
					else Vector3.zero
				open.walked = (open.walked or 0) + stepped.Magnitude
				open.lastAt = here
			end
			local travelled = if f.steer then open.walked else (here - f.from).Magnitude
			local shapeT: number = open.shapeT or 0
			local rising = if f.shape then QShape.rise(f.shape, shapeT, workspace.Gravity) else nil
			local reason: string? = nil
			-- an air dive touching down, or a glide that has come back down to the floor
			local comesDown = f.landEnds or (rising ~= nil and rising < 0)
			if f.cut then
				reason = "cut" -- a kit skill took over the rest of a dash: it ends here, at its exit speed
			elseif comesDown and grounded and f.t >= GLIDE_LAND_SECONDS then
				reason = "landed"
			elseif travelled >= f.distance - 0.5 or f.t >= f.seconds then
				reason = "arrived"
			elseif f.stopWhen and f.stopWhen() then
				reason = "contact"
			elseif
				f.steps > 3
				and f.t > 0.1
				and not f.hover
				and not (f.follows and (f :: any).heldBehind)
				and hud.speed < ((f :: any).lastPace or f.speed) * 0.2
				and travelled < f.distance * 0.9
			then
				-- Something solid: the body is no longer moving at anything like the flight's speed.
				reason = "blocked"
			end
			if reason then
				if f.exact and along and reason == "arrived" then
					root.CFrame += along * (f.distance - travelled)
				end
				local keep = if reason == "contact" and f.contactSpeed
					then math.min(f.exitSpeed, f.contactSpeed)
					else f.exitSpeed
				state = if along
					then Momentum.moving(state, along.X, along.Z, keep)
					else Momentum.stopped(state)
				local now3 = root.AssemblyLinearVelocity
				root.AssemblyLinearVelocity = if along
					then Vector3.new(
						along.X * keep,
						if f.ground then now3.Y else math.min(now3.Y, 0) * 0.2,
						along.Z * keep
					)
					else Vector3.new(0, math.min(now3.Y, 0) * 0.2, 0)
				endFlight(reason)
			else
				-- Never further in one step than what is left of it: a near-instant dash on a slow frame
				-- would otherwise overshoot the stretch that was checked for walls.
				local length = f.distance / math.max(f.speed, 0.001)
				local asked = if f.shape
					then QShape.pace(f.shape, shapeT)
					elseif not f.taper then f.speed
					elseif (CombatConfig :: any).Dash.OnTheClock >= 0.5 then Moves.dashPace(
						f.speed,
						f.exitSpeed,
						f.taper,
						length,
						f.distance,
						f.t,
						travelled,
						dt
					)
					else Moves.dashSpeedAt(
						f.speed,
						f.exitSpeed,
						f.taper,
						f.t / math.max(length, 0.001)
					)
				-- A run that builds up (`ramp` seconds to its full speed) rather than starting at it: the gut
				-- punch's first steps and the spin's wind-in. It starts at a quarter so the first frame moves.
				if f.ramp and f.ramp > 0 and not f.shape then
					asked *= math.clamp(0.25 + 0.75 * f.t / f.ramp, 0.25, 1)
				end
				-- ... but never slower than the speed it leaves with: the last step used to crawl in at whatever
				-- was left, then jump back up to the exit speed (measured 2026-11-29: 838, 19, then 44 studs/s).
				local pace = math.min(
					asked,
					math.max((f.distance - travelled) / math.max(dt, 1 / 240), f.exitSpeed or 0)
				)
				if f.behind and along then
					(f :: any).heldBehind = false
					for _, other in CollectionService:GetTagged("HT_Combatant") do
						local otherRoot = other ~= character
							and other:FindFirstChild("HumanoidRootPart")
						if otherRoot and otherRoot:IsA("BasePart") then
							local offset = otherRoot.Position - root.Position
							local ahead = offset:Dot(along)
							local across = (offset - along * ahead) * Vector3.new(1, 0, 1)
							if ahead > 0 and across.Magnitude < 3 and math.abs(offset.Y) < 6 then
								local held = math.max(ahead - f.behind, 0) / math.max(dt, 1 / 240)
								if held < pace then
									pace = held;
									(f :: any).heldBehind = true
								end
							end
						end
					end
				end
				(f :: any).lastPace = pace
				if f.ground and along then
					humanoid.WalkSpeed = pace
					humanoid:Move(along, false)
					root.AssemblyLinearVelocity =
						Vector3.new(along.X * pace, root.AssemblyLinearVelocity.Y, along.Z * pace)
				else
					humanoid.WalkSpeed = 0
					humanoid:Move(Vector3.zero, false)
					-- A float holds its height: gravity pulls for the whole step after this is written, so
					-- zero would sink (measured 2026-11-30: 2.9 studs lost over a 0.35 s float at 12 frames a
					-- second). Half a step of gravity upward cancels the fall over the step that follows.
					-- A glide (the Wingbeat) writes its own rise and fall, with the same half step of gravity added back.
					root.AssemblyLinearVelocity = if f.hover
						then Vector3.new(0, workspace.Gravity * dt / 2, 0)
						elseif rising and along then Vector3.new(
							along.X * pace,
							rising + workspace.Gravity * dt / 2,
							along.Z * pace
						)
						else f.dir * pace
				end
				if along then
					align.CFrame = CFrame.lookAt(Vector3.zero, along)
				end
				if rootJoint then
					rootJoint.C0 = baseC0
				end
				return
			end
		end

		-- A punch in the air gives one push, added to whatever the body is already doing.
		if punchRequested then
			punchRequested = false
			lastPush = nil
			if airSeconds >= airCfg.MinAirSeconds then
				local airMoving = root.AssemblyLinearVelocity
				local faceX, faceZ = Momentum.facing(state)
				local dirX, dirZ =
					AirRecovery.direction(inputX, inputZ, faceX, faceZ, cfg.InputDeadzone)
				-- Distance from the feet down to anything solid, or nil with none in reach.
				local feet = root.Position.Y - (root.Size.Y / 2 + humanoid.HipHeight)
				local hit = workspace:Raycast(
					root.Position,
					Vector3.new(0, -(root.Position.Y - feet + airCfg.LiftFloorCheck), 0),
					floorParams
				)
				local floorBelow = if hit then math.max(feet - hit.Position.Y, 0) else nil
				local lifted = punchIsUppercut
					and (floating or freeAir or airRun ~= nil)
					and AirRecovery.canLift(airCfg, lifts, airMoving.Y, floorBelow, slammed, now)
				local addX, addZ = AirRecovery.push(
					airCfg,
					airMoving.X,
					airMoving.Z,
					dirX,
					dirZ,
					if lifted then airCfg.LiftForwardSpeed else nil
				)
				local up = if slammed or lifted then 0 else AirRecovery.lift(airCfg, airMoving.Y)
				if lifted then
					lifts = AirRecovery.usedLift(lifts, now)
					liftUntil = now + airCfg.LiftSeconds
					liftSet = true
				end
				pushX += addX
				pushZ += addZ
				lift += up
				pushGraceUntil = now + PUSH_GRACE_SECONDS
				lastPush = { x = addX, z = addZ, up = up, at = now, lifted = lifted }
				fx:AirPunchGust(character, Vector3.new(dirX, 0, dirZ))
			end
		end

		-- A kit's mobility skill or an attack skill's lunge (Core/SkillMove). A burst is a dash with its
		-- own length, speed and steering; a leap is a jump with its own speeds, flown as an air run.
		if skillMove then
			local request = skillMove
			skillMove = nil
			local move = request.cfg
			if now - request.at <= SKILL_MOVE_WAIT then
				local moving = root.AssemblyLinearVelocity
				local faceX, faceZ = Momentum.facing(state)
				local foe: Model? = nil
				local foeX: number?, foeZ: number?, foeDistance: number? = nil, nil, nil
				if move.Aim == "foe" or move.Aim == "away" then
					foe, foeX, foeZ, foeDistance = nearestFoe(move.Range or 0)
				end
				local dirX, dirZ = SkillMove.direction(
					move.Aim,
					inputX,
					inputZ,
					cfg.InputDeadzone,
					moving.X,
					moving.Z,
					jumpCfg.MoveMinSpeed,
					faceX,
					faceZ,
					foeX,
					foeZ
				)
				if dirX and dirZ then
					if move.Kind == "leap" then
						local up, forward = SkillMove.leap(move, workspace.Gravity, foeDistance)
						state = Momentum.moving(state, dirX, dirZ, forward)
						airRun = { t = 0, gravityScale = jumpCfg.GravityScale, keep = forward }
						jumping = true
						slammed = false
						liftUntil, liftSet = 0, false
						humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
						local vx, vz = Momentum.velocity(state)
						root.AssemblyLinearVelocity = Vector3.new(vx, up, vz)
					else
						state = SkillMove.burst(
							state :: any,
							dirX,
							dirZ,
							move.Speed,
							move.Seconds or 0.2,
							move.Turn
						) :: any
					end
					if request.id then
						fx:KitMove(character, request.id, Vector3.new(dirX, 0, dirZ), foe)
						local remote = self._kitMoveRemote
						if remote then
							remote:FireServer()
						end
					end
				end
			end
		end

		if propelRequested then
			propelRequested = false
			-- A burst the way you're already going; from a standstill, the way the keys point. Always a
			-- plain one (power 0): the dash can't be charged.
			local propelled = Momentum.tryPropel(state, cfg, inputX, inputZ, drive, 0)
			if not propelled then
				self.PropelBlocked:Fire()
			else
				state = propelled
				self.Propelled:Fire()
				fx:PropelGust(character, state.dashSeconds, 0)
				fx:DashZoom(state.dashSeconds or cfg.PropelSeconds, 0)
				if propelRemote then
					propelRemote:FireServer(0)
				end
			end
		end
		if floating then
			-- The push fades at the same rate as on the floor, so an uppercut carries as far as any
			-- other hit of that strength. Steering sits on top and doesn't cancel it, and the more
			-- staggered they are, the less of it they have.
			-- A propel out of it is allowed, and steers the way a propel normally does.
			local propelling = (state.propelLeft or 0) > 0
			state = Momentum.step(
				state,
				cfg,
				if propelling then inputX else 0,
				if propelling then inputZ else 0,
				true,
				dt,
				drive,
				side
			)
			local share = DiveKick.launchSteerShare(
				kickCfg,
				character:GetAttribute("HT_Stagger") or 0,
				GameConfig.Stagger.Max
			)
			steerX, steerZ = DiveKick.airSteer(
				steerX,
				steerZ,
				inputX,
				inputZ,
				kickCfg.LaunchSteerSpeed * share,
				kickCfg.LaunchSteerAcceleration * share,
				dt
			)
		else
			-- Letting go of A or D only keeps the coast if you're still heading the way the camera looks.
			-- It's checked at that one moment, so looking around during a forward coast can't end it.
			local nothingHeld = inputX == 0 and inputZ == 0
			if nothingHeld and wasSideSteering and not airRun and (state.propelLeft or 0) <= 0 then
				local viewing = workspace.CurrentCamera
					and workspace.CurrentCamera.CFrame.LookVector
				local viewFlat = viewing and Vector3.new(viewing.X, 0, viewing.Z)
				if viewFlat and viewFlat.Magnitude > 0.001 then
					local forward = viewFlat.Unit
					state = Momentum.endSidewaysCoast(state, cfg, forward.X, forward.Z)
				end
			end
			wasSideSteering = not nothingHeld and drive == "side"
			-- In the air nothing pushes off the floor: a jump keeps the speed it left with (airKeep below)
			-- and the keys only get Movement.AirControl of the floor's turning, braking and speeding up. So
			-- a small correction answers, and neither a hard turn nor S can reverse a flight (rework-13;
			-- before it an air run steered, braked and sped up exactly as on the floor).
			state =
				Momentum.step(state, cfg, inputX, inputZ, grounded, dt, drive, side, cfg.RunSpeed)
			if rooted then
				state = Momentum.rootSlow(state, cfg, dt)
			end
			-- Throwing M1s: running, but no faster than Punch.MoveSpeed (a dash still goes at its own speed).
			if grounded and (state.propelLeft or 0) <= 0 then
				local capped = Combat.stringSpeed(punchCfg, state.speed, punchPressedAt, now)
				-- and never through the one you're punching: no nearer than LockMinDistance to anyone ahead
				-- (Combat.frontRoom), so you chase them like a dribbled ball instead of running past
				if punchPressedAt and now - punchPressedAt <= punchCfg.MoveSeconds and dt > 0 then
					local faceX, faceZ = Momentum.facing(state)
					local others: { { x: number, z: number } } = {}
					for _, other in CollectionService:GetTagged("HT_Combatant") do
						local otherRoot = other ~= character
							and other:FindFirstChild("HumanoidRootPart")
						if otherRoot and otherRoot:IsA("BasePart") then
							local offset = otherRoot.Position - root.Position
							if offset.Magnitude < 12 then
								table.insert(others, { x = offset.X, z = offset.Z })
							end
						end
					end
					capped =
						math.min(capped, Combat.frontRoom(stringRoomCfg, faceX, faceZ, others) / dt)
				end
				if capped < state.speed then
					local slowed = table.clone(state)
					slowed.speed = capped
					state = slowed
				end
			end
			if airRun and airRun.keep then
				state, airRun.keep = Momentum.airKeep(state, airRun.keep, inputX, inputZ)
			end
			if freeAir then
				local share = DiveKick.launchSteerShare(
					kickCfg,
					character:GetAttribute("HT_Stagger") or 0,
					GameConfig.Stagger.Max
				)
				steerX, steerZ = DiveKick.airSteer(
					steerX,
					steerZ,
					inputX,
					inputZ,
					kickCfg.LaunchSteerSpeed * share,
					kickCfg.LaunchSteerAcceleration * share,
					dt
				)
				-- Simply off an edge, not launched: steering bends the fall, it never speeds it up.
				if
					not AirRecovery.isLaunched(airCfg, state.knockX, state.knockZ)
					and now - thrownAt > airSeconds
				then
					local baseX, baseZ = Momentum.velocity(state, speedShare * pondShare)
					steerX, steerZ = AirRecovery.capSteer(
						baseX,
						baseZ,
						steerX,
						steerZ,
						math.max(leftFloorAt, airCfg.LedgeSteerSpeed)
					)
				end
			end
		end

		-- Walls and other obstacles really stop you: momentum can't run on
		-- further than the character is actually moving. It's the whole velocity that counts, so
		-- steering or punching against a launch isn't taken for a wall.
		local velocity = root.AssemblyLinearVelocity
		-- The falling lift sets the vertical speed once, then lightens gravity for a moment.
		local function liftedFall(fall: number): number
			if liftSet then
				return airCfg.LiftSpeed
			elseif now < liftUntil then
				return AirRecovery.liftVelocity(airCfg, workspace.Gravity, velocity.Y, dt)
			end
			return fall
		end
		local realSpeed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
		-- Stagger doesn't shorten a rebound: where it lands was worked out at full speed.
		-- Charging an attack skill (R held, AbilityController): you move at SkillHold.MoveShare.
		local chargeShare = if character:GetAttribute("HT_Charging") ~= nil
			then GameConfig.SkillHold.MoveShare
			else 1
		-- Blocking (F held): slow. MoveController says so the moment it starts and ends, and follows the server when
		-- that opens or drops the guard itself.
		local blockShare = if self._blocking then CombatConfig.Block.MoveShare else 1
		local travelShare = if airRun and airRun.keep
			then 1
			else speedShare * pondShare * chargeShare * blockShare
		local wantX, wantZ = Momentum.velocity(state, travelShare)
		pushX, pushZ = AirRecovery.fade(airCfg, pushX, pushZ, dt)
		pushX, pushZ = AirRecovery.limit(airCfg, pushX, pushZ, wantX + steerX, wantZ + steerZ)
		-- THE AIR PUNCH'S ARC. One push on top of everything above, and gravity left alone: until the strike the
		-- push is held (coming in over its short build), after it the flat part fades. Nothing here writes where
		-- the body is, and its own travel carries on underneath.
		local lungeX, lungeZ = 0, 0
		if lunge and (stunned or now - lunge.lastAt > LUNGE_STALE_SECONDS) then
			lunge = nil
		end
		if lunge then
			local l: Lunge = lunge
			local arc: any = (CombatConfig :: any).AirPunch
			if not l.thrown then
				l.thrown = true
				l.at, l.lastAt = now, now
				local ownY = velocity.Y
				if l.launched then
					-- Thrown by a launch: it keeps LaunchKeep of it (the owner, 2026-12-03: an air punch softens a
					-- launch). The rest is shed over the push's build, so the path bends instead of jumping.
					local keep = airCfg.LaunchKeep
					l.shedX = (state.knockX or 0) * (1 - keep)
					l.shedZ = (state.knockZ or 0) * (1 - keep)
					state = Momentum.scaleKnock(state, keep)
					wantX, wantZ = Momentum.velocity(state, travelShare)
					if ownY > 0 then
						l.shedY = ownY * (1 - keep)
						ownY -= l.shedY
					end
					knockGraceUntil = now + cfg.KnockbackGraceSeconds
				end
				local offset = l.goal - root.Position
				local travel = AirPunch.travel(arc, offset.Magnitude, punchCfg.AirReach)
				local to = if offset.Magnitude > 0.001 then offset.Unit * travel else Vector3.zero
				local seconds = l.strikeAt - now
				-- A launched body rises on lighter gravity (DiveKick.AirGravityScale): count it for as much of the
				-- throw as the body will still be rising.
				local pull = workspace.Gravity
				if floating and ownY > 0 and seconds > 0 then
					local rising =
						math.clamp(ownY / (pull * kickCfg.AirGravityScale * seconds), 0, 1)
					pull *= 1 - (1 - kickCfg.AirGravityScale) * rising
				end
				-- How far the body can fall before a floor stops it (nil with none in reach): an aim down there
				-- needs no lift.
				local standing = root.Size.Y / 2 + humanoid.HipHeight
				local under = workspace:Raycast(
					root.Position,
					Vector3.new(0, -(standing + punchCfg.AirReach + 4), 0),
					floorParams
				)
				local floorDrop = if under
					then math.max(root.Position.Y - standing - under.Position.Y, 0)
					else nil
				local short
				l.pushX, l.pushY, l.pushZ, short = AirPunch.push(
					arc,
					to.X,
					to.Y,
					to.Z,
					wantX + steerX + pushX,
					ownY,
					wantZ + steerZ + pushZ,
					l.shedX,
					l.shedY,
					l.shedZ,
					pull,
					seconds,
					l.whole,
					floorDrop,
					l.launched and ownY > 0 -- a launch's rise is not fought: it is softened, not cancelled
				)
				l.up = l.shedY -- the body still has all of what it is shedding
				l.x, l.z = l.shedX, l.shedZ
				if FeelTap.on then
					FeelTap.note("lunge", {
						travel = travel,
						seconds = seconds,
						push = Vector3.new(l.pushX, l.pushY, l.pushZ).Magnitude,
						up = l.pushY,
						short = short,
						launched = l.launched,
						floor = floorDrop,
					})
				end
			end
			if not l.done and now >= l.strikeAt then
				l.done = true
			end
			if l.done then
				l.x, l.z = AirPunch.fade(arc, l.x, l.z, dt)
				if l.x == 0 and l.z == 0 then
					lunge = nil
				end
			else
				-- What it has really had so far, then the share to hold for the coming step: on the clock, so a
				-- slow screen flies the same arc.
				l.given += l.share * (now - l.lastAt)
				l.share = AirPunch.share(arc, now - l.at, dt, l.given)
				l.x = AirPunch.carried(l.pushX, l.shedX, l.share)
				l.z = AirPunch.carried(l.pushZ, l.shedZ, l.share)
				local up = AirPunch.carried(l.pushY, l.shedY, l.share)
				lift += up - l.up
				l.up = up
				if now - l.at < arc.BuildSeconds + dt then
					-- still coming in: the body can't have caught up with it yet, so it isn't a wall
					pushGraceUntil = now + PUSH_GRACE_SECONDS
				end
			end
			l.lastAt = now
			lungeX, lungeZ = l.x, l.z
		end
		-- THE WALL PUSH-OFF (Core/Moves.wallPushOff): a push dash still fast that meets a wall, with the keys
		-- pointing away from it, is pushed off it that way.
		-- (It looks where the body is really going: turning the keys away steers the heading off the wall before the
		-- body gets there, and holding them brakes the push's own speed. Found in play, 2026-12-07.)
		local dashCfg = (CombatConfig :: any).Dash
		local pushing = state.push
		local realFlat = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local goingSpeed = math.max(state.speed, realFlat.Magnitude)
		if
			pushing
			and pushing.carried
			and pushOffsLeft > 0
			and (dashCfg.WallPushOn or 0) >= 0.5
			and goingSpeed >= pushing.run * dashCfg.PushFastShare
		then
			local going = if realFlat.Magnitude > 1
				then realFlat.Unit
				else Vector3.new(state.headingX, 0, state.headingZ)
			local ahead = going * (dashCfg.WallPushReach + goingSpeed * dt)
			local hit = workspace:Raycast(root.Position, ahead, solidParams())
			if hit and math.abs(hit.Normal.Y) < 0.5 then
				local dx, dz, speed = Moves.wallPushOff(
					dashCfg,
					goingSpeed,
					pushing.to,
					hit.Normal.X,
					hit.Normal.Z,
					inputX,
					inputZ
				)
				if dx and dz and speed then
					pushOffsLeft -= 1
					state = Momentum.push(state, dx, dz, {
						to = speed,
						rate = speed / math.max(dashCfg.PushOnset, 1 / 240),
						run = pushing.run,
						drag = pushing.drag,
						perSpeed = pushing.perSpeed,
					})
					pushGraceUntil = now + dashCfg.PushOnset + PUSH_GRACE_SECONDS
					fx:WallPushOff(hit.Position, hit.Normal, Vector3.new(dx, 0, dz), goingSpeed)
					wantX, wantZ = Momentum.velocity(state, travelShare)
				end
			end
		end
		-- THE WALL STICK (Core/Moves.wallSticks): a knock fast and head-on into a wall holds the body in it.
		do
			local knockCfg = (CombatConfig :: any).Knock
			local kx, kz = state.knockX or 0, state.knockZ or 0
			local ks = math.sqrt(kx * kx + kz * kz)
			if ks >= knockCfg.WallStickSpeed then
				local hit = workspace:Raycast(
					root.Position,
					Vector3.new(kx, 0, kz) / ks * (knockCfg.WallStickReach + ks * dt),
					solidParams()
				)
				if
					hit
					and math.abs(hit.Normal.Y) < 0.5
					and Moves.wallSticks(knockCfg, kx, kz, hit.Normal.X, hit.Normal.Z)
				then
					state = Momentum.stopped(state)
					-- pressed against the wall's face, not held where the ray first saw it (4 studs short: found in play)
					local flatHit = Vector3.new(hit.Position.X, root.Position.Y, hit.Position.Z)
					stuck = {
						untilAt = now + knockCfg.WallStickSeconds,
						at = root.CFrame.Rotation + flatHit + hit.Normal * knockCfg.WallStickGap,
					}
					fx:WallStick(character, hit.Position, hit.Normal, ks)
					if wallStuckRemote then
						wallStuckRemote:FireServer()
					end
					wantX, wantZ = 0, 0
					steerX, steerZ, pushX, pushZ, lungeX, lungeZ = 0, 0, 0, 0, 0, 0
				end
			end
		end
		local totalX, totalZ = wantX + steerX + pushX + lungeX, wantZ + steerZ + pushZ + lungeZ
		local wanted = math.sqrt(totalX * totalX + totalZ * totalZ)
		if
			wanted > realSpeed + cfg.WallSpeedMargin
			and not Momentum.isPropelBuilding(state, cfg)
			and now >= knockGraceUntil
			and now >= pushGraceUntil
		then
			local share = (realSpeed + cfg.WallSpeedMargin) / wanted
			local clamped = table.clone(state)
			clamped.speed = state.speed * share
			clamped.knockX = if state.knockX then state.knockX * share else nil
			clamped.knockZ = if state.knockZ then state.knockZ * share else nil
			state = clamped
			steerX, steerZ = steerX * share, steerZ * share
			pushX, pushZ = pushX * share, pushZ * share
			if lunge then
				-- A wall stops an air punch's push too, and it isn't built back up.
				lunge.x, lunge.z = lunge.x * share, lunge.z * share
				lunge.done = true
				lungeX, lungeZ = lunge.x, lunge.z
			end
			wantX, wantZ = Momentum.velocity(state, travelShare)
			totalX, totalZ = wantX + steerX + pushX + lungeX, wantZ + steerZ + pushZ + lungeZ
			wanted = math.sqrt(totalX * totalX + totalZ * totalZ)
		end

		if floating then
			-- Rises on the launch's own lighter gravity, falls on the general rule, and the flat speed is
			-- exactly what the knock says.
			local fall = AirRecovery.fallVelocity(
				airCfg,
				workspace.Gravity,
				kickCfg.AirGravityScale,
				velocity.Y,
				dt
			)
			root.AssemblyLinearVelocity = Vector3.new(totalX, liftedFall(fall) + lift, totalZ)
		elseif airRun then
			-- The Humanoid barely moves itself in the air, so the speed is set exactly. Up on its own
			-- gravity, down on the general falling rule like every other body in the air.
			local fall = AirRecovery.fallVelocity(
				airCfg,
				workspace.Gravity,
				airRun.gravityScale,
				velocity.Y,
				dt
			)
			root.AssemblyLinearVelocity = Vector3.new(totalX, liftedFall(fall) + lift, totalZ)
		elseif freeAir then
			-- A slam keeps all its gravity, so a kick still drives them down as hard as it meant to.
			local fall = if slammed
				then velocity.Y
				else AirRecovery.fallVelocity(airCfg, workspace.Gravity, 1, velocity.Y, dt)
			root.AssemblyLinearVelocity = Vector3.new(totalX, liftedFall(fall) + lift, totalZ)
		end
		hud.mode = if airRun
			then "jump"
			elseif state.knockX ~= nil or state.knockZ ~= nil then (if grounded
				then "knock"
				else "launch")
			elseif grounded then "run"
			else "air"
		if lunge and not grounded then
			hud.mode = "lunge"
		end
		lift = 0
		liftSet = false

		local faceX, faceZ = Momentum.facing(state)
		local heading = Vector3.new(faceX, 0, faceZ)
		humanoid.WalkSpeed = wanted
		humanoid:Move(
			if wanted > 0.01 then Vector3.new(totalX, 0, totalZ) / wanted else Vector3.zero,
			false
		)
		align.CFrame = CFrame.lookAt(Vector3.zero, heading)
		-- An air punch faces what it was thrown at until it has struck, whatever way the body is travelling.
		if lunge and lunge.face and now < lunge.strikeAt + LUNGE_FACE_SECONDS then
			align.CFrame = CFrame.lookAt(Vector3.zero, lunge.face)
		end
		if faceHold then
			if now < faceHold.untilAt then
				align.CFrame = CFrame.lookAt(Vector3.zero, faceHold.dir)
			else
				faceHold = nil
			end
		end

		if rootJoint then
			local leanShare = math.clamp(state.speed / cfg.MaxSpeed, 0, 1)
			local targetLean = state.turn * leanShare * cfg.LeanMaxDegrees
			lean += (targetLean - lean) * math.min(cfg.LeanResponsiveness * dt, 1)
			-- Positive turn is a right turn; a negative angle about the root's Z tips the head right.
			rootJoint.C0 = CFrame.Angles(0, 0, math.rad(-lean)) * baseC0
		end

		if readout then
			local wait = state.propelCooldownLeft or 0
			local propelText = if wait > 0
				then string.format("Propel %.1f", wait)
				else "Propel ready"
			readout.Text =
				`Speed {math.floor(realSpeed + 0.5)} / {math.floor(cfg.RunSpeed + 0.5)}   {propelText}   Stagger {character:GetAttribute(
					"HT_Stagger"
				) or 0}`
		end
	end)
end

--- A punch has just been thrown. In the air it pushes the body, once. `swing` is Left, Right or
--- Uppercut; only an uppercut can give the falling lift.
--- A jump on the next movement step, if the body can (on the floor, not held, the jump's short wait
--- over). `up` is its upward speed; left out it is the running jump, sized by speed. `Jumped` fires if it goes.
function MovementController:Jump(up: number?)
	if self._jump then
		self._jump(up)
	end
end

--- Carries the body along a line (a rework dash, the propulsion, the slam's dive). It replaces any flight
--- or glide already running. False when there is no body.
function MovementController:Fly(spec: Flight): boolean
	if FeelTap.on then
		FeelTap.note("fly", {
			speed = spec.speed,
			distance = spec.distance,
			seconds = spec.seconds,
			ground = spec.ground,
			exact = spec.exact,
			exit = spec.exitSpeed,
		})
	end
	if self._fly then
		self._fly(spec)
		return true
	end
	return false
end

function MovementController:IsFlying(): boolean
	return self._flying ~= nil and self._flying()
end

--- A kit skill has taken over the end of a plain dash (design/flow-plan.md rule C3): what is left of the dash's flight
--- ends on the next step, at its exit speed, as an arrival would. Any other flight (a slam, a skill's own) is untouched.
function MovementController:CutDash()
	if self._cutDash then
		self._cutDash()
	end
end

--- A push dash along `dir` (flat): Momentum.push. False when there is no body.
function MovementController:Push(dir: Vector3, spec: Momentum.Push): boolean
	if FeelTap.on then
		FeelTap.note("push", { to = spec.to, run = spec.run })
	end
	if self._push then
		self._push(dir, spec)
		return true
	end
	return false
end

--- Is the body in a kit's Q move (a flight with its own shape, Core/QShape)? Its view follows its own speed, not the
--- Shift dash's narrowing.
function MovementController:IsShapedFlight(): boolean
	return self._shaped ~= nil and self._shaped()
end

--- ONE push (the aimed propulsion): the body takes this velocity now and flies on under gravity, steered
--- like any jump. False when there is no body.
function MovementController:Launch(velocity: Vector3): boolean
	if self._launch then
		self._launch(velocity)
		return true
	end
	return false
end

--- A slam's dive. `spec`: target (the landing point), floorY (the floor's height there), gravity (extra
--- downward pull at full blend), blend (seconds for it to come in), steer (most sideways acceleration),
--- maxSpeed (most flat speed asked for), onLand(closingSpeed, position) and onCancel(). The body's
--- velocity at this moment is kept. False when there is no body.
function MovementController:Dive(spec: { [string]: any }): boolean
	if self._dive then
		self._dive(spec)
		return true
	end
	return false
end

function MovementController:IsDiving(): boolean
	return self._diving ~= nil and self._diving()
end

--- Where the cursor points in the world (the floor, or anything solid); nil with no body.
function MovementController:AimSpot(): Vector3?
	return if self._aimSpot then self._aimSpot() else nil
end

--- The flat way the body is heading; nil with no body.
function MovementController:Facing(): Vector3?
	return if self._facing then self._facing() else nil
end

--- Holds the body's facing at `dir` (flat) for `seconds`, whatever way it travels; nil lets go at once.
function MovementController:HoldFacing(dir: Vector3?, seconds: number)
	if self._holdFacing then
		self._holdFacing(dir, seconds)
	end
end

--- The flat way the movement keys point in the world (camera-relative, not unit); nil when no key is held or
--- there is no body. The kits' mobility moves are aimed by it (design/kits/ringout_rework_plan_v1.md).
function MovementController:KeysAim(): Vector3?
	return if self._keysAim then self._keysAim() else nil
end

--- Blocking slows the body from this frame on, without waiting for the server's mark.
function MovementController:SetBlocking(on: boolean)
	self._blocking = on
end

--- When the rework's dash is ready again (os.clock()), for the dash cooldown the HUD already draws.
function MovementController:SetDashReadyAt(at: number)
	self._dashReadyAt = at
end

--- The Dash skill: asks for a dash on the next movement step. False when there's no body to dash with.
function MovementController:RequestDash(): boolean
	local request = self._requestDash
	if request then
		request()
		return true
	end
	return false
end

--- A kit's mobility skill (`id`: Jet, Slide, Pounce, Ascend, with its numbers from
--- Config/Abilities.KitMoves), or with no id an attack skill's lunge: asks for it on the next
--- movement step. False when there's no body to move.
function MovementController:SkillMove(id: string?, move: any): boolean
	local request = self._requestSkillMove
	if request then
		request(id, move)
		return true
	end
	return false
end

--- `windup`: seconds until this punch strikes (an air punch is thrown to arrive then).
function MovementController:PunchThrown(
	swing: string?,
	keepSpeed: boolean?,
	noGlide: boolean?,
	windup: number?
)
	if self._punchThrown then
		self._punchThrown(swing, keepSpeed, noGlide, windup)
	end
end

--- Your punch connected. An air punch's body hit something: its forward speed drops to AirPunch.HitKeep at
--- once (the one honest reason for a speed to change in no time) and the rest fades.
function MovementController:PunchLanded()
	if self._punchLanded then
		self._punchLanded()
	end
end

--- An attack skill that roots started: rooted for `seconds`, through its strike.
function MovementController:HeavyKickStarted(seconds: number)
	if self._heavyKick then
		self._heavyKick(seconds)
	end
end

--- Did this client already show its own bump with `other` just now (BumpPredict)? The server's word on
--- the same collision arrives later and is then only for everyone else.
function MovementController:RecentlyBumped(other: Model): boolean
	local at = self._bumpedAt and self._bumpedAt[other]
	return at ~= nil and os.clock() - at < 0.75
end

--- The server refused the last punch, so its push is taken back.
function MovementController:PunchRefused()
	if self._punchRefused then
		self._punchRefused()
	end
end

function MovementController:KnitStart()
	local player = Players.LocalPlayer
	if not RunService:IsClient() or not player then
		return
	end
	local knockRemote = Net.client("Knockback")
	if knockRemote then
		knockRemote.OnClientEvent:Connect(
			function(velocity: Vector3, airUp: number, speedKeep: number?, selfRecoil: boolean?)
				if self._applyKnock then
					self._applyKnock(velocity, airUp, speedKeep, selfRecoil)
				end
			end
		)
	else
		warn("[Haymaker Tussle] knockback remote missing")
	end
	local propelRemote = Net.client("PropelRequest")
	self._kitMoveRemote = Net.client("KitMoveRequest")
	local bodyReset = Net.client("BodyReset")
	if bodyReset then
		bodyReset.OnClientEvent:Connect(function(face: Vector3?)
			if self._bodyReset then
				self._bodyReset(face)
			end
		end)
	end
	local propelStarted = Net.client("PropelStarted")
	if propelStarted then
		propelStarted.OnClientEvent:Connect(function(other: Player, power: number?)
			if other and other.Character then
				Knit.GetController("FxController")
					:PropelGust(other.Character, cfg.PropelSeconds, power)
			end
		end)
	end
	local input = hookInput(player)
	local readout = makeReadout()

	local function onCharacter(character: Model)
		self:_bind(character, input, readout, propelRemote)
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		onCharacter(player.Character)
	end
end

return MovementController
