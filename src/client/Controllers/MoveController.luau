--!strict
-- MoveController - the rework's keys and moves on this player's own screen (design/combat-rework-prompt.md,
-- sections 3 to 6; rules in Core/ComboInput and Core/Moves, numbers in Config/CombatConfig).
--
-- It owns Space, Q and F, and sees M1 first (CombatController hands every press and release here). The key
-- rules (ComboInput) say which move the keys make; this file then does it AT ONCE on this screen: it moves
-- the body (MovementController:Jump / Fly), shows the swing, and tells the server through one remote,
-- MoveInput: every key edge, and each move as it goes off, in order. The server times the holds itself and
-- decides everything that touches anyone else.
--
-- Nothing here draws new art. Charge sparks, dash gusts and ground blasts are the effects the old dash and
-- the kits already had; block and counter borrow the retired clash's effects. All of that is PROVISIONAL
-- until the art pass. The move state (what is charging, blocking, the last block or counter) is published
-- in `State` for the placeholder display.

local CollectionService = game:GetService("CollectionService")
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local ComboInput = require(ReplicatedStorage.Shared.Core.ComboInput)
local HitRules = require(ReplicatedStorage.Shared.Core.HitRules)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local VelocityMeter = require(ReplicatedStorage.Shared.Core.VelocityMeter)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local DashPath = require(script.Parent.Parent.DashPath)

local cfg: any = CombatConfig
local inputCfg: ComboInput.Settings = CombatConfig.Input
local COMBATANT_TAG = "HT_Combatant"
local LAND_GRACE = 0.25 -- a takeoff can't count as landed this soon
local NOTE_SECONDS = 0.9
-- The flags that lock the keys (the same ones `context` reads), for the feel recorder to name which one did.
local LOCK_FLAGS =
	{ "HT_Stunned", "HT_RoundHold", "HT_Spectating", "HT_Ultimate", "HT_Frozen", "HT_Clash" }
local OPENING_NAME = "HT_FinisherOpening"

export type BloodlustLine = { target: Model, value: number, open: number }

local MoveController = Knit.CreateController({
	Name = "MoveController",
	-- For the placeholder display, written every frame. Never read back by the moves themselves.
	State = {
		charging = nil :: string?, -- the move being charged
		charge = 0, -- how far, 0 to 1
		-- Each held key's OWN progress, 0 to 1 (M1, Q, Space): adding a second key never restarts the first.
		charges = {} :: { [string]: number },
		blocking = false,
		selfAir = false, -- in the air by a jump or propulsion of your own (M1 slams)
		note = "", -- the last block, counter or miss, for a moment
		noteUntil = 0,
		bloodlust = {} :: { BloodlustLine }, -- your Bloodlust toward each fighter
		dashReadyAt = 0,
		-- The last slam landed, for the test trace: its tier, strength, closing speed, range from takeoff and allowance.
		lastSlam = nil :: any,
	},
})

function MoveController:KnitStart()
	local player = Players.LocalPlayer
	local input = Net.client("MoveInput")
	local startedRemote = Net.client("MoveStarted")
	local defenceRemote = Net.client("DefenceResult")
	local bloodlustRemote = Net.client("BloodlustState")
	local movement = Knit.GetController("MovementController")
	local combat = Knit.GetController("CombatController")
	local anim = Knit.GetController("AnimController")
	local fx = Knit.GetController("FxController")
	local endlag = Knit.GetController("EndlagController")
	local state = self.State

	local machine = ComboInput.new()
	-- THIS FLIGHT, from a jump or propulsion of the player's own: where it took off, how strong the takeoff
	-- was (real speed, or earned charge; 0 to 1) and whether its one slam is spent. Nil on the floor, and
	-- after an enemy's hit takes the flight over.
	local takeoff: { origin: Vector3, strength: number, slammed: boolean }? = nil
	local selfAir = false
	local selfAirAt = 0
	local pendingStrength = 0 -- the takeoff strength of the jump just asked for
	local spaceAt: number? = nil -- Space pressed in the air, kept a moment in case the floor is about to be there
	local dashReadyAt = 0
	local uppercutReadyAt = 0 -- when the uppercut's own cooldown is over (Config/CombatConfig.Uppercut.Cooldown)
	local dashUntil = 0 -- a dash is flying until then (for the camera)
	local chargeFxOn = false
	local viewOffset = 0

	local function send(kind: string, a: any, b: any?)
		if input then
			input:FireServer(kind, a, b)
		end
		if FeelTap.on then
			FeelTap.note("send", { remote = "MoveInput", kind = kind, what = tostring(a) })
		end
	end

	local function note(text: string)
		state.note = text
		state.noteUntil = os.clock() + NOTE_SECONDS
	end

	local function body(): (Model?, Humanoid?, BasePart?)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if character and humanoid and root and root:IsA("BasePart") and humanoid.Health > 0 then
			return character, humanoid, root
		end
		return nil, nil, nil
	end

	local function context(): ComboInput.Context
		local character, humanoid = body()
		local canAct = character ~= nil
			and character:GetAttribute("HT_Stunned") == nil
			and character:GetAttribute("HT_RoundHold") == nil
			and character:GetAttribute("HT_Spectating") == nil
			and character:GetAttribute("HT_Ultimate") == nil
			and character:GetAttribute("HT_Frozen") == nil
			and character:GetAttribute("HT_Clash") == nil
			and not combat:IsCharging()
		return {
			grounded = humanoid ~= nil and humanoid.FloorMaterial ~= Enum.Material.Air,
			moving = movement.Hud.speed >= inputCfg.MoveSpeed,
			selfAir = selfAir,
			noSlam = Moves.class(cfg.Classes, player:GetAttribute("HT_Class")).AirShot == true,
			canAct = canAct,
		}
	end

	local function profile(): any
		return Moves.class(cfg.Classes, player:GetAttribute("HT_Class"))
	end

	local function topSpeed(): number
		return VelocityMeter.topSpeed(cfg.Meter, movement.Hud.gear)
	end

	-- Solid things only: fighters are looked past.
	local function solidParams(): RaycastParams
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
		params.RespectCanCollide = true
		params.IgnoreWater = true
		return params
	end

	-- A dash's length once walls are counted (DashPath).
	local function clip(from: Vector3, dir: Vector3, distance: number): number
		local margin = cfg.Dash.WallMargin
		return Moves.clipDash(distance, DashPath.wall(from, dir, distance + margin), margin)
	end

	-- The floor's height under a flat point, looking down from well above it; nil over the void.
	local function floorAt(x: number, z: number, fromY: number): number?
		local hit =
			workspace:Raycast(Vector3.new(x, fromY + 6, z), Vector3.new(0, -400, 0), solidParams())
		return if hit then hit.Position.Y else nil
	end

	-- The flat way to where the cursor points; with none, the way the body faces.
	local function flatAim(root: BasePart): (Vector3, Vector3?)
		local spot = movement:AimSpot()
		if spot then
			local to = Vector3.new(spot.X - root.Position.X, 0, spot.Z - root.Position.Z)
			if to.Magnitude > 1 then
				return to.Unit, spot
			end
		end
		return movement:Facing() or Vector3.new(0, 0, -1), nil
	end

	-- A dash's speed and seconds: the running burst at speed, the charged dash from rest (and its charge).
	local function dashSpec(ctx: ComboInput.Context, held: number): (number, number, number)
		if ctx.moving then
			return Moves.burstSpeed(cfg.Dash, movement.Hud.speed), cfg.Dash.BurstSeconds, 0
		end
		local charge = Moves.charge(cfg.Dash.TapSeconds, cfg.Dash.ChargeSeconds, held)
		local distance, seconds = Moves.chargedDash(cfg.Dash, charge)
		return distance / seconds, seconds, charge
	end

	-- A PUNCH HOLDS BACK A JUMP AND A BLOCK (the owner, 2026-12-05): seconds until this player's punch stops
	-- locking them; 0 when none does, or with the rule switched off (Input.PunchHoldsJumpBlock).
	local function punchHolds(now: number): number
		if (cfg.Input.PunchHoldsJumpBlock or 0) < 0.5 then
			return 0
		end
		return math.max(endlag:PunchBusyUntil() - now, 0)
	end
	local blockWaiting = false -- F went down inside a punch: the guard comes up when the punch is over, if F is still held
	local guardRetryAt = 0 -- when a held F is next tried again (the retry in the step below)

	local function dashReady(now: number): boolean
		return (player:GetAttribute("HT_TrainingFree") == true or now >= dashReadyAt)
			and not endlag:IsBusy()
			and not movement:IsFlying()
			and movement.Hud.knockWait <= 0 -- the knock lock: no dash out of a slide (Moves.knockWait)
	end
	-- Why a dash was not ready, in a word, for the feel recorder (shared/FeelTap). Only asked while it records.
	local function dashWhy(ctx: ComboInput.Context?, now: number): string
		if ctx and not ctx.grounded then
			return "in the air"
		elseif movement.Hud.knockWait > 0 then
			return `knocked {string.format("%.2f", movement.Hud.knockWait)}`
		elseif endlag:IsBusy() then
			return `recovering {string.format("%.2f", endlag:BusyUntil() - now)}`
		elseif movement:IsFlying() then
			return "already dashing"
		elseif now < dashReadyAt and player:GetAttribute("HT_TrainingFree") ~= true then
			return `cooldown {string.format("%.2f", dashReadyAt - now)}`
		end
		return "no body"
	end

	local function dashStarted(character: Model, now: number, seconds: number, charge: number)
		dashReadyAt = now + cfg.Dash.Cooldown
		dashUntil = now + seconds
		state.dashReadyAt = dashReadyAt
		movement:SetDashReadyAt(dashReadyAt)
		movement.Propelled:Fire()
		endlag:Start("Dash")
		fx:PropelGust(character, seconds, charge)
		if charge >= cfg.Dash.BoomCharge then
			fx:CameraKick(0.8) -- PROVISIONAL sonic boom: the strongest dash gust and a camera kick
		end
	end

	-- Is anyone within reach just ahead of a dash punch?
	local function foeAhead(root: BasePart, dir: Vector3): boolean
		for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
			if other == root.Parent or not other:IsA("Model") then
				continue
			end
			local theirs = other:FindFirstChild("HumanoidRootPart")
			if theirs and theirs:IsA("BasePart") and other:GetAttribute("HT_Spectating") == nil then
				local offset = theirs.Position - root.Position
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if
					flat.Magnitude <= cfg.DashPunch.ContactRange
					and math.abs(offset.Y) <= cfg.Dash.BodyTall
					and flat:Dot(dir) > 0
				then
					return true
				end
			end
		end
		return false
	end

	local run: { [string]: (action: ComboInput.Action, ctx: ComboInput.Context, now: number) -> () } =
		{}

	run.jump = function(action, ctx)
		-- The knock lock: no jump out of a slide (Moves.knockWait).
		if movement.Hud.knockWait > 0 then
			if FeelTap.on then
				FeelTap.note("refuse", {
					move = "jump",
					why = `knocked {string.format("%.2f", movement.Hud.knockWait)}`,
				})
			end
			return
		end
		-- ... and none out of a punch: it waits for the punch to finish, as a dash does.
		local held = punchHolds(os.clock())
		if held > 0 then
			if FeelTap.on then
				FeelTap.note(
					"refuse",
					{ move = "jump", why = `punching {string.format("%.2f", held)}` }
				)
			end
			return
		end
		local running = ctx.moving
		local charge = if running
			then 0
			else Moves.charge(cfg.Jump.TapSeconds, cfg.Jump.ChargeSeconds, action.holds.Space)
		pendingStrength =
			Moves.takeoffStrength(running, movement.Hud.speed, cfg.Movement.MaxSpeed, charge)
		movement:Jump(if running then nil else Moves.standingJump(cfg.Jump, charge))
		send("move", "jump")
	end

	-- Q on the ground: a burst along the travel (the way you face, from rest). Most of its push comes at
	-- the start and it eases into its exit speed (Moves.dashSpeedAt). In the air Q alone does nothing: the
	-- air move is Q + Space.
	run.dash = function(action, ctx, now)
		local character, _, root = body()
		if not character or not root or not ctx.grounded or not dashReady(now) then
			if FeelTap.on then
				FeelTap.note("refuse", { move = "dash", why = dashWhy(ctx, now) })
			end
			movement.PropelBlocked:Fire()
			return
		end
		local speed, seconds, charge = dashSpec(ctx, action.holds.Q or 0)
		local moving = root.AssemblyLinearVelocity
		local flat = Vector3.new(moving.X, 0, moving.Z)
		local dir = if ctx.moving and flat.Magnitude > 1
			then flat.Unit
			else (movement:Facing() or Vector3.new(0, 0, -1))
		local distance = clip(root.Position, dir, speed * seconds)
		if distance < 1 then
			if FeelTap.on then
				FeelTap.note("refuse", { move = "dash", why = "no room" })
			end
			movement.PropelBlocked:Fire()
			return
		end
		movement:Fly({
			dir = dir,
			speed = speed,
			distance = distance,
			seconds = distance / speed + 0.08,
			ground = true,
			taper = cfg.Dash.Taper,
			exitSpeed = math.min(
				math.max(movement.Hud.speed, speed * cfg.Dash.ExitSpeedShare),
				topSpeed()
			),
		})
		dashStarted(character, now, distance / speed, charge)
		send("move", "dash", dir)
	end

	-- Q + Space: ONE push along the aim (up too), then gravity has the body. It is voluntary airtime, so it
	-- may end in the flight's one slam. Taken in the air during a jump of your own it is the SAME flight:
	-- the takeoff point and its slam budget stand, and only the takeoff's strength can rise.
	run.propulsion = function(action, ctx, now)
		local character, _, root = body()
		local camera = workspace.CurrentCamera
		if not character or not root or not camera or not dashReady(now) then
			if FeelTap.on then
				FeelTap.note("refuse", { move = "propulsion", why = dashWhy(nil, now) })
			end
			movement.PropelBlocked:Fire()
			return
		end
		local look = camera.CFrame.LookVector
		local x, y, z = Moves.aim(look.X, look.Y, look.Z, ctx.grounded, cfg.Propulsion.MinUp)
		if not x or not y or not z then
			return
		end
		local dir = Vector3.new(x, y, z)
		local charge = Moves.charge(
			cfg.Propulsion.TapSeconds,
			cfg.Propulsion.ChargeSeconds,
			math.min(action.holds.Q or 0, action.holds.Space or 0)
		)
		local speed, strength = Moves.propulsion(cfg.Propulsion, charge)
		if takeoff and not ctx.grounded then
			takeoff.strength = math.max(takeoff.strength, strength)
		else
			takeoff = { origin = root.Position, strength = strength, slammed = false }
		end
		selfAir, selfAirAt = not (takeoff :: any).slammed, now
		movement:Launch(dir * speed)
		dashStarted(character, now, 0.25, charge)
		send("move", "propulsion", dir)
	end

	-- M1 in a flight of your own: THE SLAM, once per flight. The landing point is the aim, held inside this
	-- flight's allowance measured from its TAKEOFF (Moves.slamTarget), on real floor. The dive keeps the
	-- velocity it has, adds downward pull and bounded steering (MovementController:Dive), and the first floor
	-- it meets resolves it, once. Over the void there is no rescue: a miss at the edge falls.
	run.slam = function()
		local character, _, root = body()
		local flight = takeoff
		if not character or not root or not flight or flight.slammed then
			return
		end
		local at = root.Position
		local spot = movement:AimSpot() or (at + (movement:Facing() or Vector3.new(0, 0, -1)) * 40)
		local allowance = Moves.slamAllowance(cfg.Slam, flight.strength)
		local tx, tz = Moves.slamTarget(
			flight.origin.X,
			flight.origin.Z,
			at.X,
			at.Z,
			spot.X,
			spot.Z,
			allowance,
			cfg.Slam.LocalDive
		)
		-- Real floor at the landing point; with none there, the farthest floor back along the line toward
		-- the body; with none at all the dive simply goes.
		local floorY = floorAt(tx, tz, at.Y)
		if not floorY then
			for step = 1, 6 do
				local share = 1 - step / 6
				local bx, bz = at.X + (tx - at.X) * share, at.Z + (tz - at.Z) * share
				local found = floorAt(bx, bz, at.Y)
				if found then
					tx, tz, floorY = bx, bz, found
					break
				end
			end
		end
		local strength = flight.strength
		flight.slammed = true
		selfAir = false
		movement:Dive({
			target = Vector3.new(tx, floorY or (at.Y - 200), tz),
			floorY = floorY or (at.Y - 200),
			gravity = cfg.Slam.DiveGravity,
			blend = cfg.Slam.DiveBlend,
			steer = cfg.Slam.SteerAccel,
			maxSpeed = cfg.Slam.MaxSteerSpeed,
			minSpeed = cfg.Slam.MinSteerSpeed,
			onLand = function(closingSpeed: number, landed: Vector3)
				-- One strength picks the reaction, the area, the sound, the camera and the effect.
				local impact = Moves.slamImpact(cfg.Slam, strength, closingSpeed)
				send("move", "slamLand")
				endlag:Start(if impact.tier == "heavy" then "DiveSlamHeavy" else "DiveSlam")
				state.lastSlam = {
					tier = impact.tier,
					strength = impact.strength,
					closing = closingSpeed,
					range = (Vector3.new(landed.X, 0, landed.Z) - Vector3.new(
						flight.origin.X,
						0,
						flight.origin.Z
					)).Magnitude,
					allowance = allowance,
				}
				note(`SLAM {string.upper(impact.tier)}`)
				-- PROVISIONAL presentation by tier: a light landing has no floor effect at all, a medium one
				-- a small camera response, and only a heavy one the kits' ground blast.
				if impact.tier == "heavy" then
					fx:GroundBlast(character, landed, 0.6 + impact.strength)
					fx:CameraKick(0.5 + 0.4 * impact.strength)
				elseif impact.tier == "medium" then
					fx:CameraKick(0.25)
				end
			end,
		})
		anim:Slam(character)
		send("move", "slam", Vector3.new(tx, floorY or at.Y, tz))
	end

	run.uppercut = function()
		-- Its own cooldown (Config/CombatConfig.Uppercut.Cooldown; free practice has none, as for a dash).
		local now = os.clock()
		if now < uppercutReadyAt and player:GetAttribute("HT_TrainingFree") ~= true then
			if FeelTap.on then
				FeelTap.note("refuse", {
					move = "uppercut",
					why = `cooldown {string.format("%.2f", uppercutReadyAt - now)}`,
				})
			end
			return
		end
		local windup = cfg.Uppercut.Windup * profile().Windup
		if not combat:MoveSwing("Uppercut", windup) then
			return
		end
		uppercutReadyAt = now + cfg.Uppercut.Cooldown
		send("move", "uppercut")
	end

	local function dashAttack(
		kind: string,
		action: ComboInput.Action,
		ctx: ComboInput.Context,
		now: number
	)
		local character, _, root = body()
		if
			not character
			or not root
			or not ctx.grounded
			or not dashReady(now)
			or not combat:CanSwing()
		then
			if FeelTap.on then
				FeelTap.note("refuse", {
					move = "dashPunch",
					why = if combat:CanSwing() then dashWhy(ctx, now) else "cannot swing",
				})
			end
			movement.PropelBlocked:Fire()
			return
		end
		local speed, seconds, charge = dashSpec(ctx, action.holds.Q or 0)
		local dir, spot = flatAim(root)
		local distance = speed * seconds
		if kind == "dashPunch" and spot then
			-- It dashes AT the aim point: no further than that, and never a dash of nothing.
			local reach =
				Vector3.new(spot.X - root.Position.X, 0, spot.Z - root.Position.Z).Magnitude
			distance = math.clamp(reach, math.min(6, distance), distance)
		end
		distance = math.max(clip(root.Position, dir, distance), 0.5)
		combat:DropHold()
		if kind == "dashPunch" then
			anim:DashLean(character)
		end
		movement:Fly({
			dir = dir,
			speed = speed,
			distance = distance,
			seconds = distance / speed + 0.08,
			ground = true,
			taper = cfg.Dash.Taper,
			exitSpeed = math.min(speed * cfg.Dash.ExitSpeedShare, topSpeed()),
			-- a dash punch stops AT whoever it meets: it used to glide on through them
			behind = if kind == "dashPunch" then cfg.DashPunch.Behind else nil,
			contactSpeed = if kind == "dashPunch" then cfg.DashPunch.ContactSpeed else nil,
			stopWhen = if kind == "dashPunch"
				then function(): boolean
					return foeAhead(root, dir)
				end
				else nil,
			onEnd = function(reason: string)
				if reason == "stunned" or reason == "knocked" then
					anim:DropDashLean(character)
					return
				end
				-- The dash punch strikes the moment it arrives or meets someone; the delayed strike's
				-- swing is the beat before its impacts land.
				if kind == "dashPunch" then
					send("move", "dashEnd")
					if not combat:MoveSwing("DashPunch", cfg.DashPunch.Windup, true) then
						anim:DropDashLean(character)
					end
				else
					combat:MoveSwing("Left", cfg.DelayedStrike.Delay * 0.6, true)
				end
			end,
		})
		dashStarted(character, now, distance / speed, charge)
		send("move", kind, dir)
	end
	run.dashPunch = function(action, ctx, now)
		dashAttack("dashPunch", action, ctx, now)
	end
	run.delayedStrike = function(action, ctx, now)
		dashAttack("delayedStrike", action, ctx, now)
	end

	run.counter = function()
		local character = body()
		if character then
			anim:Counter(character)
		end
		send("move", "counter")
	end

	run.blockStart = function()
		combat:DropHold()
		movement:SetBlocking(true)
		state.blocking = true
	end

	run.blockEnd = function()
		movement:SetBlocking(false)
		state.blocking = false
	end

	-- THE QUEUE: a dash, propulsion or uppercut asked for inside the last moment of a recovery (or of the dash's own
	-- wait) is remembered and goes the first frame it can, like an M1. The server needs its keys still down when the
	-- move arrives, so their releases wait with it.
	local QUEUED = { dash = true, propulsion = true, uppercut = true, jump = true }
	local queued: { action: ComboInput.Action, at: number }? = nil
	local heldUps: { string } = {}

	local function waitFor(move: string, now: number): number
		if move == "uppercut" then
			local own = if player:GetAttribute("HT_TrainingFree") == true
				then 0
				else uppercutReadyAt - now
			return math.max(combat:ReadyAt() - now, own)
		elseif move == "jump" then
			-- (a jump has no wait of its own: only a punch's lock and a knock's hold it)
			return math.max(punchHolds(now), movement.Hud.knockWait)
		end
		local ready = if player:GetAttribute("HT_TrainingFree") == true then now else dashReadyAt
		-- (a dash asked for in the last moment of a knock's lock waits for it, as it does for a recovery)
		return math.max(math.max(ready, endlag:BusyUntil()) - now, movement.Hud.knockWait)
	end

	local function perform(
		action: ComboInput.Action,
		ctx: ComboInput.Context,
		now: number,
		last: boolean? -- it has waited already: now or never
	)
		local handler = run[action.move]
		if not handler then
			return
		end
		if QUEUED[action.move] and not last then
			local wait = waitFor(action.move, now)
			if wait > 0 and wait <= cfg.Timing.QueueSeconds then
				queued = { action = action, at = now + wait }
				if FeelTap.on then
					FeelTap.note("queue", { move = action.move, wait = wait })
				end
				return
			end
		end
		if FeelTap.on then
			FeelTap.note("do", { move = action.move, late = last or nil })
		end
		handler(action, ctx, now)
	end

	-- The queued move is done with, gone off or not: the key releases that waited for it go now.
	local function endQueue()
		queued = nil
		for _, name in heldUps do
			send("up", name)
		end
		table.clear(heldUps)
	end

	-- For the feel recorder (shared/FeelTap): what the key rules made of one key edge, and if the body was locked,
	-- by what. Only called while it records.
	local function tapKey(
		name: string,
		down: boolean,
		ctx: ComboInput.Context,
		action: ComboInput.Action?,
		wasUsed: boolean?
	)
		local why: string? = nil
		if not ctx.canAct then
			local character = player.Character
			why = "no body"
			for _, flag in LOCK_FLAGS do
				if character and character:GetAttribute(flag) ~= nil then
					why = flag
					break
				end
			end
			if why == "no body" and character and combat:IsCharging() then
				why = "charging"
			end
		end
		FeelTap.note("rule", {
			key = name,
			down = down,
			made = if action then action.move else nil,
			locked = why,
			floor = ctx.grounded,
			moving = ctx.moving,
			spent = if down then machine.used[name] else wasUsed, -- this press was used up: its release makes nothing
			combo = machine.combo,
		})
	end

	-- One key edge. The key's move (if it made one) is told to the server BEFORE the edge that ends its
	-- hold, so the server still has the hold's start when the move arrives.
	local function key(name: ComboInput.Key, down: boolean): ComboInput.Action?
		local now = os.clock()
		local ctx = context()
		if down and name == "F" then
			local held = punchHolds(now)
			if held > 0 then
				-- The guard waits for the punch. The key is physically down, so the held-F retry below raises it the
				-- moment the punch is over; the server is told nothing until then.
				if not blockWaiting and FeelTap.on then
					FeelTap.note(
						"refuse",
						{ move = "block", why = `punching {string.format("%.2f", held)}` }
					)
				end
				blockWaiting = true
				guardRetryAt = now + math.min(held, 0.05)
				return nil
			end
			blockWaiting = false
		elseif not down and name == "F" and blockWaiting then
			blockWaiting = false
			if machine.down.F == nil then
				return nil -- let go before the guard ever came up: nothing to end, nothing to tell the server
			end
		end
		if down then
			if queued then
				endQueue() -- a new press: what was waiting is off
			end
			send("down", name)
			local inAir = not ctx.grounded
			if name == "Space" and movement.Hud.coyote then
				ctx.grounded = true -- just off an edge: the jump still goes
			end
			local action = ComboInput.press(machine, inputCfg, name, now, ctx)
			if FeelTap.on then
				tapKey(name, true, ctx, action)
			end
			if action then
				perform(action, ctx, now)
			elseif name == "Space" then
				spaceAt = if inAir
						and ctx.canAct
						and machine.used.Space
						and not machine.combo
					then now
					else nil
			end
			return action
		end
		local wasUsed = machine.used[name]
		local action = ComboInput.release(machine, inputCfg, name, now, ctx)
		if FeelTap.on then
			tapKey(name, false, ctx, action, wasUsed)
		end
		if action and action.move ~= "punch" then
			perform(action, ctx, now)
		end
		if queued and (name == "Q" or name == "Space") then
			table.insert(heldUps, name)
		else
			send("up", name)
		end
		return action
	end

	-- M1, from CombatController. A press: true when the key rules used it (a counter, a slam, part of a
	-- combined move, or a press that can make nothing), so it is NOT the plain punch's hold. A release:
	-- true when the plain punch should be thrown now.
	self._key = function(name: string, down: boolean): boolean
		if name ~= "M1" then
			return false
		end
		local action = key("M1", down)
		if down then
			return action ~= nil or machine.used.M1 == true or machine.combo ~= nil
		end
		return action ~= nil and action.move == "punch"
	end

	-- Which keys are physically down right now, whatever the key rules have done with them since.
	local physical: { [string]: boolean } = {}
	local function bind(actionName: string, name: ComboInput.Key, title: string, ...: Enum.KeyCode)
		ContextActionService:BindActionAtPriority(
			actionName,
			function(_name: string, inputState: Enum.UserInputState)
				if inputState == Enum.UserInputState.Begin then
					physical[name] = true
					key(name, true)
				elseif
					inputState == Enum.UserInputState.End
					or inputState == Enum.UserInputState.Cancel
				then
					physical[name] = false
					key(name, false)
				end
				return Enum.ContextActionResult.Sink
			end,
			true,
			Enum.ContextActionPriority.High.Value,
			...
		)
		ContextActionService:SetTitle(actionName, title)
	end
	bind("HaymakerJump", "Space", "Jump", Enum.KeyCode.Space, Enum.KeyCode.ButtonY)
	bind("HaymakerDash", "Q", "Dash", Enum.KeyCode.Q, Enum.KeyCode.ButtonX)
	bind("HaymakerBlock", "F", "Block", Enum.KeyCode.F, Enum.KeyCode.ButtonR1)

	-- The body really left the floor in a jump of its own: this flight is recorded from here (where it took
	-- off and how strong), and M1 is its one slam until it lands.
	movement.Jumped:Connect(function()
		local _, _, root = body()
		if root then
			takeoff = { origin = root.Position, strength = pendingStrength, slammed = false }
			selfAir, selfAirAt = true, os.clock()
		end
	end)
	-- Hit: whatever airtime this was, it is not yours any more, and its slam is gone with it.
	movement.Knocked:Connect(function()
		spaceAt = nil
		takeoff = nil
		selfAir = false
	end)
	-- A HIT CANCELS EVERY HELD CHARGE (the owner, 2026-11-30: "making any hold (regardless of weapon or key)
	-- risky"). Whatever charge key is down when a stun lands is spent: letting it go afterwards makes nothing,
	-- even if the stun has ended by then. The block (F) is not a charge and is left alone. The server already
	-- drops its own copy of each hold on a hit (MoveService, CombatService).
	local wasStunned = false
	RunService.Heartbeat:Connect(function()
		local character = player.Character
		local stunned = character ~= nil and character:GetAttribute("HT_Stunned") ~= nil
		if stunned and not wasStunned then
			for name in machine.down do
				if name ~= "F" then
					machine.used[name] = true
				end
			end
		end
		wasStunned = stunned
	end)

	local function reset()
		endQueue()
		ComboInput.clear(machine)
		takeoff, selfAir = nil, false
		dashReadyAt, dashUntil = 0, 0
		movement:SetBlocking(false)
		movement:SetDashReadyAt(0)
		state.blocking = false
		if chargeFxOn then
			chargeFxOn = false
			fx:PropelCharge(player.Character :: any, nil)
		end
	end
	player.CharacterAdded:Connect(reset)
	-- The server owns the guard (HT_Blocking on the body). When it opens or drops it without a key event
	-- here (a held F after a stun or a missed counter; a guard break), this side follows.
	local function followGuard(character: Model)
		character:GetAttributeChangedSignal("HT_Blocking"):Connect(function()
			local on = character:GetAttribute("HT_Blocking") ~= nil
			if on and not physical.F then
				return -- a quick tap: the guard is down again here, and the server's is on its way down
			end
			if on ~= state.blocking and character == player.Character then
				if on then
					combat:DropHold()
				end
				movement:SetBlocking(on)
				state.blocking = on
			end
		end)
	end
	player.CharacterAdded:Connect(followGuard)
	if player.Character then
		followGuard(player.Character)
	end
	UserInputService.WindowFocusReleased:Connect(function()
		-- The releases would never arrive: let go of everything, here and on the server.
		table.clear(physical)
		for _, name in { "M1", "Space", "Q", "F" } do
			if machine.down[name] ~= nil then
				send("up", name)
			end
		end
		local wasBlocking = machine.blocking
		ComboInput.clear(machine)
		combat:DropHold()
		if wasBlocking then
			run.blockEnd({ move = "blockEnd", holds = {} }, context(), os.clock())
		end
	end)

	-- How charged the move being held is, 0 to 1, for what the player sees.
	local function chargeOf(move: string, held: number, ctx: ComboInput.Context): number
		if move == "punch" then
			return HitRules.charge(cfg.Punch, held)
		elseif move == "jump" then
			return Moves.charge(cfg.Jump.TapSeconds, cfg.Jump.ChargeSeconds, held)
		elseif move == "uppercut" then
			return Moves.charge(cfg.Uppercut.TapSeconds, cfg.Uppercut.ChargeSeconds, held)
		elseif move == "propulsion" then
			return Moves.charge(cfg.Propulsion.TapSeconds, cfg.Propulsion.ChargeSeconds, held)
		elseif ctx.moving then
			return 0 -- a dash only charges at rest
		end
		return Moves.charge(cfg.Dash.TapSeconds, cfg.Dash.ChargeSeconds, held)
	end

	RunService.RenderStepped:Connect(function(dt: number)
		local now = os.clock()
		local ctx = context()
		local character = body()

		-- Pressed just before landing: the jump goes as the feet touch down.
		if spaceAt then
			if now - spaceAt > cfg.Timing.QueueSeconds or not ctx.canAct or machine.blocking then
				spaceAt = nil
			elseif ctx.grounded and not movement:IsFlying() and not movement:IsDiving() then
				spaceAt = nil
				perform({ move = "jump", holds = { Space = 0 } }, ctx, now)
			end
		end
		if queued and (not ctx.canAct or machine.blocking) then
			endQueue()
		elseif queued and now >= queued.at then
			perform(queued.action, ctx, now, true)
			endQueue()
		end

		-- A hold that ran to its longest goes off by itself; a lock throws away whatever was pending.
		local action = ComboInput.tick(machine, inputCfg, now, ctx)
		if action then
			if action.move == "punch" then
				combat:ReleaseHold()
			else
				perform(action, ctx, now)
				if action.move == "blockEnd" then
					send("up", "F")
				end
			end
		end

		-- A HELD F comes back up as soon as it legally can (rework-13). A stun ends the block and throws the
		-- key away (ComboInput.tick), and until now the guard stayed down with F still held: the fighter
		-- had to let go and press again. Now the hold is pressed again for them once they can act.
		if physical.F and not machine.blocking and ctx.canAct and now >= guardRetryAt then
			guardRetryAt = now + 0.1
			machine.down.F = nil
			key("F", true)
		end

		-- A flight of your own ends when you land (a slam's dive ends it itself).
		if
			takeoff
			and ctx.grounded
			and now - selfAirAt > LAND_GRACE
			and not movement:IsFlying()
			and not movement:IsDiving()
		then
			takeoff = nil
			selfAir = false
		end

		-- What is charging, for the placeholder display and the dash's own charge effect.
		local move, held = ComboInput.charging(machine, now)
		local charge = if move and ctx.canAct then chargeOf(move, held, ctx) else 0
		state.charging = if ctx.canAct then move else nil
		state.charge = charge
		-- Each key's own progress: M1 by the punch's charge, Q by the dash's (only at rest: on the run a
		-- dash is a burst and has none), Space by whichever move it is part of.
		local charges = state.charges
		table.clear(charges)
		if ctx.canAct then
			for _, name in { "M1", "Q", "Space" } do
				local downAt = machine.down[name]
				if downAt and not machine.used[name] then
					local time = now - downAt
					charges[name] = if name == "M1"
						then HitRules.charge(cfg.Punch, time)
						elseif name == "Q" then (if move == "propulsion"
							then Moves.charge(
								cfg.Propulsion.TapSeconds,
								cfg.Propulsion.ChargeSeconds,
								time
							)
							elseif ctx.moving then 0
							else Moves.charge(
								cfg.Dash.TapSeconds,
								cfg.Dash.ChargeSeconds,
								time
							))
						elseif move == "uppercut" then Moves.charge(
							cfg.Uppercut.TapSeconds,
							cfg.Uppercut.ChargeSeconds,
							time
						)
						elseif move == "propulsion" then Moves.charge(
							cfg.Propulsion.TapSeconds,
							cfg.Propulsion.ChargeSeconds,
							time
						)
						else Moves.charge(cfg.Jump.TapSeconds, cfg.Jump.ChargeSeconds, time)
				end
			end
		end
		state.selfAir = selfAir
		if now > state.noteUntil then
			state.note = ""
		end
		local dashCharging = (
			move == "dash"
			or move == "dashPunch"
			or move == "delayedStrike"
			or move == "propulsion"
		) and charge > 0
		if character then
			if dashCharging then
				chargeFxOn = true
				fx:PropelCharge(character, charge)
			elseif chargeFxOn then
				chargeFxOn = false
				fx:PropelCharge(character, nil)
			end
		end

		-- THE VIEW: wider with real speed, narrower while a dash is charged or flying, as ONE eased number
		-- (FxController adds it to its own kick and zoom), so sprint and dash never fight over the camera.
		local view = cfg.Camera
		local want
		if now < dashUntil or movement:IsFlying() then
			want = -view.DashFov
		elseif dashCharging then
			want = -view.ChargeFovMax * charge
		else
			local share = math.clamp(
				(movement.Hud.speed - view.SpeedFovStart) / (view.SpeedFovFull - view.SpeedFovStart),
				0,
				1
			)
			want = view.SpeedFovMax * share
		end
		viewOffset += (want - viewOffset) * math.min(view.Ease * dt, 1)
		fx:SetViewOffset(viewOffset)
	end)

	-- Other fighters' moves, as the server tells them. This player's own were shown the moment they began.
	if startedRemote then
		startedRemote.OnClientEvent:Connect(
			function(character: any, move: any, amount: any, point: any)
				if
					typeof(character) ~= "Instance"
					or not character:IsA("Model")
					or type(move) ~= "string"
					or character == player.Character
					or not character.Parent
				then
					return
				end
				local size = if type(amount) == "number" then amount else 0
				if
					move == "dash"
					or move == "propulsion"
					or move == "dashPunch"
					or move == "delayedStrike"
				then
					fx:PropelGust(character, cfg.Dash.BurstSeconds, math.clamp(size, 0, 1))
					if move == "dashPunch" then
						anim:DashLean(character)
					end
				elseif move == "slam" then
					anim:Slam(character)
				elseif
					move == "slamLand"
					and typeof(point) == "Vector3"
					and size >= cfg.Slam.HeavyAt
				then
					-- (`size` is the landing's strength: only a heavy one has a floor effect at all)
					fx:GroundBlast(character, point, 0.6 + size)
				end
			end
		)
	end

	-- A block, a counter, or a counter that met nothing: three different answers.
	-- PROVISIONAL feedback, borrowed from the retired clash: a block is the "bounced off" burst, a counter the
	-- clash pulse and a camera kick; a miss has only its line on the placeholder display.
	if defenceRemote then
		defenceRemote.OnClientEvent:Connect(
			function(defender: any, attacker: any, result: any, stun: any)
				if
					typeof(defender) ~= "Instance"
					or not defender:IsA("Model")
					or not defender.Parent
				then
					return
				end
				local mine = defender == player.Character
				local theirs = typeof(attacker) == "Instance"
					and attacker:IsA("Model")
					and attacker.Parent ~= nil
				if result == "block" then
					-- The guard rocks under the blow (design/kits/block_rock_blueprint_v1.md), seen by everyone.
					anim:BlockRock(defender)
					if theirs then
						fx:BlockHit(defender, attacker)
					end
					if mine then
						note("BLOCKED")
					elseif attacker == player.Character then
						note("THEY BLOCKED")
					end
				elseif result == "counter" then
					anim:CounterEnd(defender, true, mine)
					if theirs then
						fx:ClashPulse(defender, attacker)
					end
					if mine then
						note("COUNTER!")
						fx:CameraKick(0.6)
					elseif attacker == player.Character then
						note("COUNTERED!")
						fx:CameraKick(0.9)
					end
				elseif result == "counterMiss" and mine then
					-- The server dropped the block: the counter met nothing.
					anim:CounterEnd(defender, false, true)
					note("COUNTER MISSED")
					movement:SetBlocking(false)
					state.blocking = false
					-- A held F may not come back up before the server's lock is over (Block.MissLock).
					guardRetryAt = os.clock() + cfg.Block.MissLock + 0.05
				elseif result == "break" then
					-- A guard-breaking hit forced the block open: the same lock, and the stance is down. Everyone sees the
					-- guard blown apart for the stun's length (design/kits/guard_break_blueprint_v1.md).
					anim:GuardBreak(defender, if type(stun) == "number" then stun else nil)
					fx:GuardBreak(defender, if type(stun) == "number" then stun else nil)
					if mine then
						note("GUARD BROKEN")
						movement:SetBlocking(false)
						state.blocking = false
						guardRetryAt = os.clock() + cfg.Block.MissLock + 0.05
					elseif attacker == player.Character then
						note("GUARD BREAK!")
					end
				end
			end
		)
	end

	-- Bloodlust toward each fighter, for the placeholder display. An open finisher is also shown IN THE
	-- WORLD: the fighter you can finish is outlined for as long as G will take them.
	if bloodlustRemote then
		bloodlustRemote.OnClientEvent:Connect(function(list: any)
			if type(list) ~= "table" then
				return
			end
			local lines: { BloodlustLine } = {}
			for _, line in list do
				if
					type(line) == "table"
					and typeof(line.target) == "Instance"
					and line.target:IsA("Model")
					and type(line.value) == "number"
				then
					local open = if type(line.open) == "number" then line.open else 0
					table.insert(lines, { target = line.target, value = line.value, open = open })
					if open > 0 and not line.target:FindFirstChild(OPENING_NAME) then
						-- PROVISIONAL world cue for "G is open on this fighter".
						local mark = Instance.new("Highlight")
						mark.Name = OPENING_NAME
						mark.FillTransparency = 1
						mark.OutlineColor = Color3.fromRGB(255, 60, 60)
						mark.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
						mark.Adornee = line.target
						mark.Parent = line.target
						task.delay(open, function()
							mark:Destroy()
						end)
					end
				end
			end
			state.bloodlust = lines
		end)
	end

	local _ = GameConfig
end

--- A key the rework shares with another controller (M1, from CombatController). For a press: true when
--- the key rules used it, so it is not a plain punch's hold. For a release: true when the plain punch
--- should be thrown now.
function MoveController:Key(name: string, down: boolean): boolean
	if self._key == nil then
		return not down -- not started: every M1 is the plain punch
	end
	return self._key(name, down)
end

return MoveController
