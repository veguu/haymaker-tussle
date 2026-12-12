--!strict
-- SpecialController - the four kits' R and T specials on this player's own screen
-- (design/combat-physics-four-kits-prompt.txt, section 7; numbers in Config/CombatConfig.Specials; the
-- rules and every hit are the server's, Server/Services/SpecialService).
--
-- AbilityController owns the R and T keys and calls Use(skillId). This then does, AT ONCE, the part that
-- belongs to this body: it plants or moves the player (it owns its own body), plays a swing, starts the
-- recovery and the cooldown, and tells the server "I pressed attack" or "mobility" with an aim. It never
-- says which skill: the server knows the kit.
--
-- PROVISIONAL presentation. No kit has its own animations, weapon or effects yet: every special borrows a
-- punch swing and, where it travels, the dash gust. The moves' timing and reach are real.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local KitThrow = require(ReplicatedStorage.Shared.Core.KitThrow)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local QShape = require(ReplicatedStorage.Shared.Core.QShape)
local QClip = require(ReplicatedStorage.Shared.Core.QClip)
local Net = require(ReplicatedStorage.Shared.Net)

local specials: any = CombatConfig.Specials
local COMBATANT_TAG = "HT_Combatant"
-- Which key each special is on, for the request (the server works out the skill from the kit).
local SLOT: { [string]: string } = {
	Barrage = "attack",
	Slash = "attack",
	PowerArrow = "attack",
	Chop = "attack",
	GutPunch = "mobility",
	BlinkCut = "mobility",
	ArrowRain = "mobility",
	Spin = "mobility",
	-- the remade elemental kits (design/kits/elemental_kits_blueprint_v1.md)
	Fireball = "attack",
	IceWall = "attack",
	Twister = "attack",
	Feint = "attack",
	Maul = "attack",
	DragonBreath = "attack",
	Quake = "attack",
	Combust = "mobility",
	FrostDash = "mobility",
	GaleStep = "mobility",
	FlipTrap = "mobility",
	BeastLeap = "mobility",
	Wingbeat = "mobility",
	Tackle = "mobility",
}
-- The remade kits' specials (their swings are "KitR", "KitRTell", "KitT"; their effects Fx/Kits/KitFx).
local KIT_SPECIALS: { [string]: boolean } = {
	Fireball = true,
	IceWall = true,
	Twister = true,
	Feint = true,
	Maul = true,
	DragonBreath = true,
	Quake = true,
	Combust = true,
	FrostDash = true,
	GaleStep = true,
	FlipTrap = true,
	BeastLeap = true,
	Wingbeat = true,
	Tackle = true,
}
-- The remade kits' moves as the shared skill-move runner flies them (MovementController:SkillMove, Core/SkillMove):
-- a leap or a burst, aimed by the keys, the travel, away from or onto the nearest fighter. Given no id, so none of
-- the archived kits' effects or remotes run.
local function moveOf(skillId: string, cfg: any): any?
	-- (Combust, FlipTrap, BeastLeap and Wingbeat were leaps here until the ring-out rework of 2026-12-06; they are
	-- runs now, see `runT` below.)
	if skillId == "FrostDash" then
		return {
			Kind = "burst",
			Aim = "keys",
			Speed = cfg.Speed,
			Seconds = cfg.Seconds,
			Turn = cfg.Turn,
		}
	elseif skillId == "Tackle" then
		return {
			Kind = "burst",
			Aim = "keys",
			Speed = cfg.Speed,
			Seconds = cfg.Seconds,
			Turn = cfg.Turn,
		}
	elseif skillId == "Maul" then
		return {
			Kind = "burst",
			Aim = "travel",
			Speed = cfg.LungeSpeed,
			Seconds = cfg.LungeSeconds,
			Turn = 0.2,
		}
	end
	return nil
end

local DashPath = require(script.Parent.Parent.DashPath)

local SpecialController = Knit.CreateController({
	Name = "SpecialController",
})

function SpecialController:KnitStart()
	local player = Players.LocalPlayer
	local request = Net.client("SpecialRequest")
	local started = Net.client("SpecialStarted")
	local ended = Net.client("SpecialEnded")
	local movement = Knit.GetController("MovementController")
	local anim = Knit.GetController("AnimController")
	local fx = Knit.GetController("FxController")
	local endlag = Knit.GetController("EndlagController")

	local lastUse: { [string]: number } = {}
	local undo: { id: string, lastUse: number? }? = nil -- what the last press changed, should the server refuse it
	local casting: string? = nil -- the special running on this body, by this client's own clock
	local castToken = 0

	local function body(): (Model?, BasePart?)
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if character and root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
			return character, root
		end
		return nil, nil
	end

	local function canAct(character: Model): boolean
		return character:GetAttribute("HT_Stunned") == nil
			and character:GetAttribute("HT_RoundHold") == nil
			and character:GetAttribute("HT_Spectating") == nil
			and character:GetAttribute("HT_Ultimate") == nil
			and character:GetAttribute("HT_Frozen") == nil
			and not Knit.GetController("MoveController").State.blocking
	end

	-- A travelling special's length once walls are counted (DashPath).
	local function clip(from: Vector3, dir: Vector3, distance: number): number
		local margin = CombatConfig.Dash.WallMargin
		return Moves.clipDash(distance, DashPath.wall(from, dir, distance + margin), margin)
	end

	local function facing(root: BasePart): Vector3
		local look = movement:Facing() or root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		return if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
	end

	-- Is the body standing on something? (A mobility run on the floor keeps to the floor; in the air it runs flat.)
	local function onFloor(root: BasePart): boolean
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
		params.RespectCanCollide = true
		return workspace:Raycast(root.Position, Vector3.new(0, -4, 0), params) ~= nil
	end

	-- The way a kit's mobility move goes (the ring-out rework: "Keys may aim them"): the movement keys, else the
	-- facing, or straight back from it for the Trickster's roll (Core/KitThrow.aim).
	local function aimed(root: BasePart, backWithNoKeys: boolean?): Vector3
		local keys = movement:KeysAim()
		local face = facing(root)
		local x, z = KitThrow.aim(
			if keys then keys.X else 0,
			if keys then keys.Z else 0,
			face.X,
			face.Z,
			backWithNoKeys
		)
		return Vector3.new(x, 0, z)
	end

	-- The flat way to where the cursor points; with none, the way the body faces.
	local function flatAim(root: BasePart): Vector3
		local spot = movement:AimSpot()
		if spot then
			local to = Vector3.new(spot.X - root.Position.X, 0, spot.Z - root.Position.Z)
			if to.Magnitude > 1 then
				return to.Unit
			end
		end
		return facing(root)
	end

	local function foeAhead(root: BasePart, dir: Vector3, reach: number): boolean
		for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
			if other == root.Parent or not other:IsA("Model") then
				continue
			end
			local theirs = other:FindFirstChild("HumanoidRootPart")
			if theirs and theirs:IsA("BasePart") and other:GetAttribute("HT_Spectating") == nil then
				local offset = theirs.Position - root.Position
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if flat.Magnitude <= reach and math.abs(offset.Y) <= 6 and flat:Dot(dir) > 0 then
					return true
				end
			end
		end
		return false
	end

	-- Runs `after` once this special's startup has passed, unless the cast was ended first.
	local function afterStartup(token: number, seconds: number, after: () -> ())
		task.delay(seconds, function()
			local character = body()
			if castToken == token and casting and character and canAct(character) then
				after()
			end
		end)
	end

	-- Each special's own part on this body. `token` identifies this cast.
	local play: { [string]: (character: Model, root: BasePart, cfg: any, token: number) -> Vector3? } =
		{}

	play.Barrage = function(character, _root, cfg, token)
		local active = cfg.Beats * cfg.BeatSeconds
		movement:HeavyKickStarted(cfg.Startup + active) -- planted for the whole of it
		-- One swing per strike beat, alternating shoulders.
		for beat = 1, cfg.Beats do
			task.delay(cfg.Startup + (beat - 1) * cfg.BeatSeconds - 0.05, function()
				if castToken == token and casting == "Barrage" and character.Parent then
					anim:PlaySwing(character, if beat % 2 == 1 then "Left" else "Right", 0.05)
				end
			end)
		end
		return nil
	end

	-- How long a special's RUN takes to reach its speed (rework-13: both used to jump from rest to full speed
	-- in one frame, 0 to 75 studs/s).
	local RUN_RAMP = 0.14
	-- A run that carries whoever it catches (the Claw Drag) keeps a step behind them and waits there for the server
	-- to start the carry, then follows it (measured in play 2026-12-07: the carry seen 0.45 s after the touch; with 0.5
	-- here the run ran out of time at 20 of its 25 studs).
	local CARRY_WAIT = 0.7
	local CARRY_BEHIND = 3
	local GUT_WINDUP = 4 / 60 -- from reaching someone to the fist in the belly
	-- The run-in plays as it is; the punch at the end of it goes when he gets there (onEnd below).
	play.GutPunch = function(character, root, cfg, token)
		anim:HoldSwing(character, "Gut")
		afterStartup(token, cfg.Startup, function()
			local dir = aimed(root)
			local distance = clip(root.Position, dir, cfg.Speed * cfg.MaxSeconds)
			if distance < 1 then
				anim:PlaySwing(character, "Gut", GUT_WINDUP)
				return
			end
			fx:PropelGust(character, distance / cfg.Speed, 0)
			movement:Fly({
				dir = dir,
				speed = cfg.Speed,
				distance = distance,
				seconds = distance / cfg.Speed + 0.05 + RUN_RAMP * 0.4,
				ramp = RUN_RAMP, -- the first steps build up to the run
				ground = onFloor(root),
				exitSpeed = 12, -- a skid on a miss
				behind = 3.5, -- never through the one he is punching
				stopWhen = function(): boolean
					return foeAhead(root, dir, cfg.Contact)
				end,
				onEnd = function(reason: string)
					if reason ~= "stunned" and reason ~= "knocked" and character.Parent then
						anim:PlaySwing(character, "Gut", GUT_WINDUP) -- on a miss it swings at nothing
					end
				end,
			})
		end)
		return nil
	end

	play.Slash = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "Slash", cfg.Startup) -- the kit's broad cut, where it has one
		return flatAim(root)
	end

	play.BlinkCut = function(character, root, cfg, token)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "BlinkTell", cfg.Startup) -- the coiled tell, where the kit has one
		afterStartup(token, cfg.Startup, function()
			local dir = facing(root)
			local distance = clip(root.Position, dir, cfg.Distance)
			local speed = cfg.Distance / cfg.Seconds
			fx:PropelGust(character, cfg.Seconds, 0.5)
			if distance >= 1 then
				movement:Fly({
					dir = dir,
					speed = speed,
					distance = distance,
					seconds = distance / speed + 0.05,
					ground = true,
					exitSpeed = 0,
					onEnd = function(reason: string)
						if reason ~= "stunned" and reason ~= "knocked" and character.Parent then
							anim:PlaySwing(character, "BlinkCut", 0.04)
						end
					end,
				})
			else
				anim:PlaySwing(character, "BlinkCut", 0.04)
			end
		end)
		return nil
	end

	play.PowerArrow = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "Power", cfg.Startup) -- the kit's planted full draw, where it has one
		-- Sniper arrows are not aimable (the owner, 2026-11-30): it flies straight the way the body faces. The
		-- server takes the body's facing at the release itself; this is only what the others are told.
		return facing(root)
	end

	play.ArrowRain = function(character, root, cfg, token)
		afterStartup(token, cfg.Startup, function()
			-- One push up, then gravity. It records no takeoff: this vault grants no slam.
			local dir = facing(root)
			movement:Launch(Vector3.new(dir.X * cfg.Drift, cfg.Up, dir.Z * cfg.Drift))
			-- From the first arrow the archer stays up, stopped dead, for the whole volley, then falls
			-- (the owner, 2026-11-30: "you should stay in the air while the move lasts").
			task.delay(cfg.FirstBeat, function()
				if castToken == token and character.Parent and canAct(character) then
					movement:Fly({
						dir = Vector3.new(0, 1, 0),
						speed = 0.01,
						distance = 5,
						seconds = cfg.Beats * cfg.BeatSeconds + 0.1,
						ground = false,
						hover = true,
						exitSpeed = 0,
					})
				end
			end)
			for beat = 1, cfg.Beats do
				task.delay(cfg.FirstBeat + (beat - 1) * cfg.BeatSeconds - 0.04, function()
					if castToken == token and casting == "ArrowRain" and character.Parent then
						anim:PlaySwing(character, "Rain", 0.04) -- the kit's downward shot, where it has one
					end
				end)
			end
		end)
		return nil
	end

	play.Chop = function(character, _root, cfg)
		movement:HeavyKickStarted(cfg.Startup + cfg.Active + 0.1)
		anim:PlaySwing(character, "Chop", cfg.Startup) -- the kit's overhead chop, where it has one
		return nil
	end

	play.Spin = function(character, root, cfg, token)
		anim:PlaySwing(character, "Left", cfg.Startup)
		afterStartup(token, cfg.Startup, function()
			local dir = facing(root)
			local distance = clip(root.Position, dir, cfg.Speed * cfg.Seconds)
			if distance >= 1 then
				fx:PropelGust(character, cfg.Seconds, 0)
				movement:Fly({
					dir = dir,
					speed = cfg.Speed,
					distance = distance,
					seconds = distance / cfg.Speed + 0.05 + RUN_RAMP * 0.4,
					ramp = RUN_RAMP, -- the spin winds in to its travel speed
					ground = true,
					exitSpeed = 10,
				})
			end
			-- A swing each third of the spin stands in for the turning axe.
			for turn = 0, 2 do
				task.delay(turn * cfg.Seconds / 3, function()
					if castToken == token and casting == "Spin" and character.Parent then
						anim:PlaySwing(character, if turn % 2 == 0 then "Right" else "Left", 0.05)
					end
				end)
			end
		end)
		return nil
	end

	-- ---- THE REMADE ELEMENTAL KITS -----------------------------------------------------------------------------
	-- Each press plays the kit's own swing (AnimController maps "KitR", "KitRTell", "KitT" to the wearer's clip, or
	-- a shared one until that clip exists) and its effects (Fx/Kits/KitFx, the same call every other client makes
	-- on SpecialStarted). The hits are the server's.

	-- A planted special: rooted for its startup (and active time), its swing stretched over the startup.
	local function planted(
		character: Model,
		root: BasePart,
		skillId: string,
		cfg: any,
		extra: number
	)
		movement:HeavyKickStarted(cfg.Startup + extra)
		anim:PlaySwing(character, "KitR", cfg.Startup)
		fx:KitSpecial(character, skillId, facing(root))
	end

	play.Fireball = function(character, root, cfg)
		planted(character, root, "Fireball", cfg, 0)
		return facing(root)
	end
	play.IceWall = function(character, root, cfg)
		planted(character, root, "IceWall", cfg, 0.1)
		return facing(root)
	end
	play.Twister = function(character, root, cfg)
		planted(character, root, "Twister", cfg, 0)
		return facing(root)
	end
	play.DragonBreath = function(character, root, cfg)
		planted(character, root, "DragonBreath", cfg, cfg.Seconds)
		return facing(root)
	end
	play.Quake = function(character, root, cfg)
		planted(character, root, "Quake", cfg, cfg.Spread)
		return facing(root)
	end
	-- TRICKSTER R, the Afterimage strike: the taunting stance plays where the afterimage will stay; the server picks
	-- the target and says "evaded" with it, and the handler below blinks this body past them.
	play.Feint = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup + cfg.Window + cfg.Punish)
		anim:PlaySwing(character, "KitRTell", cfg.Startup)
		fx:KitSpecial(character, "Feint", facing(root))
		return nil
	end

	-- A special that moves the body through the skill-move runner, after its startup.
	local function moving(
		character: Model,
		root: BasePart,
		skillId: string,
		cfg: any,
		token: number,
		side: string
	)
		anim:PlaySwing(character, side, cfg.Startup)
		fx:KitSpecial(character, skillId, facing(root))
		local move = moveOf(skillId, cfg)
		afterStartup(token, cfg.Startup, function()
			if not move then
				return
			end
			if move.Kind == "burst" then
				-- A run along the floor: the rework's own dash path (Fly). (The skill-move runner's burst writes the
				-- old game's dash state, which the rework's movement no longer runs: measured 2026-12-02, a 110
				-- studs/s skate went 7 studs.) "travel" keeps the way the body is already going.
				local dir = if move.Aim == "keys" then aimed(root) else facing(root)
				if move.Aim == "travel" then
					local v = root.AssemblyLinearVelocity
					local level = Vector3.new(v.X, 0, v.Z)
					if level.Magnitude > 8 then
						dir = level.Unit
					end
				end
				local distance = clip(root.Position, dir, move.Speed * move.Seconds)
				if distance >= 1 then
					movement:Fly({
						dir = dir,
						speed = move.Speed,
						distance = distance,
						seconds = distance / move.Speed + 0.05 + RUN_RAMP * 0.4,
						ramp = RUN_RAMP,
						ground = onFloor(root),
						behind = cfg.Behind,
						exitSpeed = 12,
					})
				end
			else
				movement:SkillMove(nil, move)
			end
		end)
	end
	-- THE RING-OUT REWORK'S RUNS (2026-12-06): the kits' mobility moves travel the way the keys aim, each in its own
	-- shape (Core/QShape, design/kits/ringout_q_feel_plan_v1.md, 2026-12-07: they had felt "the exact same as the
	-- shift dash"). Until each has its own clip and effects it borrows a clip (`side`). It no longer shows the Shift
	-- dash's gust, only a dust puff where it sets off, and the camera widens with the speed the shape builds.
	local function runT(
		character: Model,
		root: BasePart,
		skillId: string,
		cfg: any,
		token: number,
		side: string,
		backWithNoKeys: boolean?,
		extra: { [string]: any }?
	)
		anim:PlaySwing(character, side, cfg.Startup)
		fx:KitSpecial(character, skillId, facing(root))
		-- a way read at the press (the Trickster Roll) is kept; otherwise it is read at the set-off
		local pressDir: Vector3? = if extra then extra.pressDir else nil
		afterStartup(token, cfg.Startup, function()
			local dir = pressDir or aimed(root, backWithNoKeys)
			local seconds = QShape.seconds(cfg)
			local distance = clip(root.Position, dir, QShape.distance(cfg))
			if distance < 1 then
				return
			end
			local glides = QShape.rise(cfg, 0, workspace.Gravity) ~= nil
			fx:DashPuff(character)
			fx:MoveFov(seconds, function(t: number): number
				return QShape.pace(cfg, t)
			end, cfg.FovPerSpeed or 0)
			local spec: any = {
				dir = dir,
				speed = distance / math.max(seconds, 0.01), -- the average: the shape sets the pace
				distance = distance,
				seconds = seconds + QClip.FlightExtra,
				shape = cfg,
				steer = if cfg.SteerDegrees then math.rad(cfg.SteerDegrees) else nil,
				ground = onFloor(root) and not glides,
				exitSpeed = if cfg.ExitRun
					then CombatConfig.Movement.RunSpeed * cfg.ExitRun
					else math.min(QShape.pace(cfg, seconds), 25),
			}
			if side == "KitT" then
				-- the move's own clip, keyed to this shape: a run cut short jumps it to its arrival (Core/QClip). A
				-- run clipped by a wall before it set off "arrives" early: it is reported as "short" (the Wingbeat's
				-- wall stop, the Jet Dash's fade; wingbeat_plan.md section 9 item 11).
				local short = distance < QShape.distance(cfg) - 0.5
				spec.onEnd = function(reason: string)
					anim:QRunEnded(
						character,
						if short and reason == "arrived" then "short" else reason
					)
				end
			end
			for key, value in extra or {} do
				if key ~= "pressDir" then
					spec[key] = value
				end
			end
			if spec.carries then
				spec.carries = nil
				spec.behind = CARRY_BEHIND
				spec.follows = true
				spec.seconds += CARRY_WAIT
			end
			movement:Fly(spec)
		end)
	end

	-- INFERNO T, the Jet Dash: its own clip (InfT, keyed in Blender to the build, design/kits/ringout_mobility_anims_v1.md).
	play.Combust = function(character, root, cfg, token)
		runT(character, root, "Combust", cfg, token, "KitT")
		return nil
	end
	play.FrostDash = function(character, root, cfg, token)
		moving(character, root, "FrostDash", cfg, token, "KitT")
		return nil
	end
	-- TRICKSTER T, the low roll (its own clips, keyed in Blender: roll_plan.md, animations/hand/q/trk/INTEGRATION.md);
	-- with no key held it goes straight back. The way is read once, at the press (9.1 item 1): aimed backward it
	-- plays TrkTBack and keeps its eyes on the enemy; forward, the facing turns over the startup about the planted
	-- left sole (Core/QClip.pivot), so the foot does not skate. The way is the special's aim, so other screens pick
	-- the same clip (item 5).
	play.FlipTrap = function(character, root, cfg, token)
		local face = facing(root)
		local dir = aimed(root, true)
		local back = QClip.rollBack(dir.X, dir.Z, face.X, face.Z)
		anim:SetRollBack(character, back)
		if back then
			movement:HoldFacing(face, QClip.Roll.BackFaceSeconds)
		else
			local turn = QClip.turnTo(face.X, face.Z, dir.X, dir.Z)
			if math.abs(turn) > 0.01 then
				local sole = root.CFrame:VectorToWorldSpace(Vector3.new(-0.5, 0, 0))
				local start = root.Position
				local began = os.clock()
				local step: RBXScriptConnection? = nil
				step = RunService.Heartbeat:Connect(function()
					local frame = (os.clock() - began) * 60
					if castToken ~= token or not character.Parent then
						(step :: RBXScriptConnection):Disconnect()
						return
					end
					local done, dx, dz = QClip.pivot(turn, frame, sole.X, sole.Z)
					local c, s = math.cos(done), math.sin(done)
					movement:HoldFacing(
						Vector3.new(face.X * c - face.Z * s, 0, face.X * s + face.Z * c),
						0.1
					)
					if frame < QClip.Roll.PivotFrames + 1 then
						root.CFrame = CFrame.new(start.X + dx, root.Position.Y, start.Z + dz)
							* root.CFrame.Rotation
					else
						(step :: RBXScriptConnection):Disconnect()
					end
				end)
			end
		end
		runT(character, root, "FlipTrap", cfg, token, "KitT", true, { pressDir = dir })
		return dir
	end
	-- BEAST T, the Claw Drag: its own clips (BstT and its carry, throw and stop, keyed in Blender: claw_drag_plan.md;
	-- Core/QClip.claw swaps them by what the bodies show). Whoever it meets is carried to the end of the
	-- drag with the Beast (design/kits/ringout_rework_plan_v1.md): it keeps a step behind them while the server
	-- carries them, and waits there if the carry shows up late. (Running into them instead, the body stopped against
	-- theirs and the run ended as "blocked": measured in play 2026-12-07, the Beast went 15 studs, its catch 23.)
	play.BeastLeap = function(character, root, cfg, token)
		runT(character, root, "BeastLeap", cfg, token, "KitT", false, { carries = true })
		return nil
	end
	-- DRAGON T, the forward wingbeat (stand-in clip: the old upward beat).
	play.Wingbeat = function(character, root, cfg, token)
		runT(character, root, "Wingbeat", cfg, token, "KitT")
		return nil
	end
	play.Tackle = function(character, root, cfg, token)
		moving(character, root, "Tackle", cfg, token, "KitT")
		return nil
	end
	play.Maul = function(character, root, cfg, token)
		moving(character, root, "Maul", cfg, token, "KitR")
		-- one rake each beat after the first (the first is the press's own swing)
		for rake = 2, cfg.Rakes do
			task.delay(cfg.Startup + (rake - 1) * cfg.RakeSeconds - 0.04, function()
				if castToken == token and casting == "Maul" and character.Parent then
					anim:PlaySwing(character, if rake % 2 == 0 then "Left" else "Right", 0.04)
				end
			end)
		end
		return nil
	end

	-- TEMPEST T: the blink (like the Blink Cut's), shortened at walls.
	play.GaleStep = function(character, root, cfg, token)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "KitT", cfg.Startup)
		fx:KitSpecial(character, "GaleStep", facing(root))
		afterStartup(token, cfg.Startup, function()
			local dir = aimed(root)
			local distance = clip(root.Position, dir, cfg.Distance)
			if distance >= 1 then
				local speed = cfg.Distance / cfg.Seconds
				movement:Fly({
					dir = dir,
					speed = speed,
					distance = distance,
					seconds = distance / speed + 0.05,
					ground = onFloor(root),
					exact = true,
					exitSpeed = 0,
				})
			end
		end)
		return nil
	end

	-- The press. False when it was turned down.
	self._use = function(skillId: string): boolean
		local cfg = specials[skillId]
		local slot = SLOT[skillId]
		local character, root = body()
		if not cfg or not slot or not play[skillId] or not character or not root or not request then
			return false
		end
		local now = os.clock()
		-- R again during a barrage stops it between beats (the server decides whether it may).
		if casting == "Barrage" and skillId == "Barrage" then
			request:FireServer(slot)
			return true
		end
		if
			casting ~= nil
			or not canAct(character)
			or endlag:IsBusy()
			or movement:IsFlying()
			or movement:IsDiving()
			or (
				player:GetAttribute("HT_NoCooldowns") ~= true
				and now - (lastUse[skillId] or -math.huge) < cfg.Cooldown
			)
		then
			return false
		end
		undo = { id = skillId, lastUse = lastUse[skillId] }
		lastUse[skillId] = now
		castToken += 1
		local token = castToken
		casting = skillId
		local lead = CombatConfig.specialLead(skillId)
		endlag:Start(skillId, lead)
		local aim = play[skillId](character, root, cfg, token)
		request:FireServer(slot, aim)
		-- This client's own view of the cast ends with its active time, if the server says nothing sooner.
		task.delay(lead + 0.05, function()
			if castToken == token then
				casting = nil
			end
		end)
		return true
	end

	self._timing = function(skillId: string): (number, number, boolean)
		local cfg = specials[skillId]
		local character = body()
		if not cfg then
			return 0, 1, false
		end
		local wait = if player:GetAttribute("HT_NoCooldowns") == true then 0 else cfg.Cooldown
		return (lastUse[skillId] or -math.huge) + wait,
			cfg.Cooldown,
			character ~= nil and canAct(character)
	end

	-- The server ended this body's cast early (a counter, a hit, or stopping the barrage): whatever was
	-- still to come of it here is dropped.
	if ended then
		ended.OnClientEvent:Connect(function(character: any, skillId: any, why: any, other: any)
			-- A counter put out the Trickster's laid bombs: the ones still to go fizzle out on every screen.
			if why == "defused" and typeof(character) == "Instance" and character:IsA("Model") then
				fx:KitSpecial(character, "FlipTrapDefused", Vector3.zero)
				return
			end
			-- The Trickster's Afterimage strike found its target ("evaded", a name kept from the old counter): everyone
			-- sees the afterimage pop where it stood and the backfist; its own client moves the body past the target.
			if why == "evaded" and typeof(character) == "Instance" and character:IsA("Model") then
				local foe = if typeof(other) == "Instance" and other:IsA("Model")
					then other
					else nil
				local foeRoot = foe and foe:FindFirstChild("HumanoidRootPart")
				local cfg = specials.Feint
				if foeRoot and foeRoot:IsA("BasePart") then
					fx:KitSpecial(character, "FeintEvade", foeRoot.Position)
					anim:PlaySwing(character, "KitR", cfg.Punish)
					if character == player.Character then
						-- The Afterimage strike: past the target as seen from where the Trickster stood, facing back at
						-- them (the backfist then throws them back through the afterimage).
						local root = character:FindFirstChild("HumanoidRootPart")
						if root and root:IsA("BasePart") then
							local x, z = KitThrow.away(
								root.Position.X,
								root.Position.Z,
								foeRoot.Position.X,
								foeRoot.Position.Z,
								root.CFrame.LookVector.X,
								root.CFrame.LookVector.Z
							)
							local past = Vector3.new(x, 0, z)
							local behind = foeRoot.Position + past * cfg.Behind
							root.AssemblyLinearVelocity = Vector3.zero
							root.CFrame = CFrame.lookAt(behind, behind - past)
						end
					end
				end
				return
			end
			if
				skillId == "GutPunch"
				and character ~= player.Character
				and typeof(character) == "Instance"
				and character:IsA("Model")
			then
				-- Someone else's run-in is over: he reached someone (or missed), or was stopped.
				if why == "done" then
					anim:PlaySwing(character, "Gut", GUT_WINDUP)
				else
					anim:CancelSwing(character)
				end
				return
			end
			if character ~= player.Character or type(skillId) ~= "string" then
				return
			end
			-- The server turned the press down (a hit got there first): it never happened, so its cooldown and its
			-- recovery come back.
			if why == "refused" and undo and undo.id == skillId then
				lastUse[skillId] = undo.lastUse :: any
				undo = nil
				endlag:Undo(skillId)
			end
			if casting == skillId then
				casting = nil
				castToken += 1
				if why ~= "done" then
					anim:CancelSwing(character)
				end
			end
		end)
	end

	-- Other fighters' specials. PROVISIONAL: a swing, and the dash gust for the ones that travel.
	if started then
		started.OnClientEvent:Connect(function(character: any, skillId: any, aim: any)
			if
				typeof(character) ~= "Instance"
				or not character:IsA("Model")
				or character == player.Character
				or type(skillId) ~= "string"
				or not specials[skillId]
				or not character.Parent
			then
				return
			end
			local cfg = specials[skillId]
			-- A remade kit's special: its own swing and the same effects its thrower sees.
			if KIT_SPECIALS[skillId] then
				local root = character:FindFirstChild("HumanoidRootPart")
				if root and root:IsA("BasePart") then
					local side = if skillId == "Feint"
						then "KitRTell"
						elseif SLOT[skillId] == "mobility" and skillId ~= "Maul" then "KitT"
						else "KitR"
					-- the Trickster Roll's way, from its aim against the body's facing (Core/QClip.rollBack)
					if skillId == "FlipTrap" and typeof(aim) == "Vector3" then
						local look = root.CFrame.LookVector
						anim:SetRollBack(character, QClip.rollBack(aim.X, aim.Z, look.X, look.Z))
					end
					anim:PlaySwing(character, side, cfg.Startup)
					if cfg.Distance and cfg.Speed and SLOT[skillId] == "mobility" then
						-- the ring-out rework's runs: the dash gust as their stand-in effect
						task.delay(cfg.Startup, function()
							if character.Parent then
								fx:PropelGust(character, cfg.Distance / cfg.Speed, 0)
							end
						end)
					end
					local look = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
					fx:KitSpecial(
						character,
						skillId,
						if look.Magnitude > 0.01 then look.Unit else Vector3.new(0, 0, -1)
					)
				end
				return
			end
			if skillId == "GutPunch" then
				anim:HoldSwing(character, "Gut")
				task.delay(cfg.Startup, function()
					if character.Parent then
						fx:PropelGust(character, 0.3, 0)
					end
				end)
				return
			end
			anim:PlaySwing(
				character,
				if skillId == "ArrowRain"
					then "Rain"
					elseif skillId == "Chop" then "Chop"
					elseif skillId == "Slash" then "Slash"
					elseif skillId == "BlinkCut" then "BlinkTell"
					elseif skillId == "PowerArrow" or skillId == "AirShot" then "Power"
					else "Right",
				cfg.Startup
			)
			if skillId == "BlinkCut" or skillId == "Spin" then
				task.delay(cfg.Startup, function()
					if character.Parent then
						fx:PropelGust(character, 0.3, 0)
					end
				end)
			end
		end)
	end

	player.CharacterAdded:Connect(function()
		casting = nil
		castToken += 1
	end)
end

--- Presses a special (AbilityController calls this for the kit's R or T). False when it was turned down.
function SpecialController:Use(skillId: string): boolean
	return self._use ~= nil and self._use(skillId)
end

--- A special's timing for the HUD: when it is ready (os.clock()), its whole cooldown, and whether the
--- body could use it now.
function SpecialController:Timing(skillId: string): (number, number, boolean)
	if self._timing then
		return self._timing(skillId)
	end
	return 0, 1, true
end

return SpecialController
