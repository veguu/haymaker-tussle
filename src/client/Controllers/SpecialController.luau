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

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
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
	if skillId == "Combust" then
		return { Kind = "leap", Aim = "keys", Up = cfg.Up, Speed = cfg.Speed }
	elseif skillId == "FrostDash" then
		return {
			Kind = "burst",
			Aim = "keys",
			Speed = cfg.Speed,
			Seconds = cfg.Seconds,
			Turn = cfg.Turn,
		}
	elseif skillId == "FlipTrap" then
		return { Kind = "leap", Aim = "away", Up = cfg.Up, Speed = cfg.Speed, Range = cfg.Range }
	elseif skillId == "BeastLeap" then
		return {
			Kind = "leap",
			Aim = "foe",
			Up = cfg.Up,
			Speed = cfg.Speed,
			Range = cfg.Range,
			Short = 0,
			MaxSpeed = cfg.MaxSpeed,
			Hang = cfg.Hang,
		}
	elseif skillId == "Wingbeat" then
		return { Kind = "leap", Aim = "keys", Up = cfg.Up, Speed = cfg.Drift }
	elseif skillId == "Tackle" then
		return {
			Kind = "burst",
			Aim = "travel",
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
			and character:GetAttribute("HT_Blocking") == nil
	end

	local function solidParams(): RaycastParams
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
		params.RespectCanCollide = true
		params.IgnoreWater = true
		return params
	end

	-- A travelling special's length once walls are counted: its whole path is swept with the body's width
	-- before the body moves, so a fast blink stops at a thin wall.
	local function clip(from: Vector3, dir: Vector3, distance: number): number
		local params = solidParams()
		local reach = distance + CombatConfig.Dash.WallMargin
		local wall: number? = nil
		local swept = workspace:Spherecast(from, 1.4, dir * reach, params)
		if swept then
			wall = swept.Distance
		end
		local line = workspace:Raycast(from, dir * reach, params)
		if line and (wall == nil or line.Distance < wall) then
			wall = line.Distance
		end
		return Moves.clipDash(distance, wall, CombatConfig.Dash.WallMargin)
	end

	local function facing(root: BasePart): Vector3
		local look = movement:Facing() or root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		return if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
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
	local GUT_WINDUP = 4 / 60 -- from reaching someone to the fist in the belly
	-- The run-in plays as it is; the punch at the end of it goes when he gets there (onEnd below).
	play.GutPunch = function(character, root, cfg, token)
		anim:HoldSwing(character, "Gut")
		afterStartup(token, cfg.Startup, function()
			local dir = facing(root)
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
				ground = true,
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
	play.Feint = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup + cfg.Window)
		-- the stance is up after the startup, and the waving plays through the window (stretched over both it only crawled)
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
				local dir = facing(root)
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
						ground = true,
						behind = cfg.Behind,
						exitSpeed = 12,
					})
				end
			else
				movement:SkillMove(nil, move)
			end
		end)
	end
	play.Combust = function(character, root, cfg, token)
		moving(character, root, "Combust", cfg, token, "KitT")
		return nil
	end
	play.FrostDash = function(character, root, cfg, token)
		moving(character, root, "FrostDash", cfg, token, "KitT")
		return nil
	end
	play.FlipTrap = function(character, root, cfg, token)
		moving(character, root, "FlipTrap", cfg, token, "KitT")
		return nil
	end
	-- BEAST T: one push up and across, aimed to come down on the nearest fighter, then gravity (the rework's Launch).
	-- (Through the skill-move runner its 46 studs/s lift never left the floor: measured 2026-12-02, it rose 0.6 studs.)
	play.BeastLeap = function(character, root, cfg, token)
		anim:PlaySwing(character, "KitT", cfg.Startup)
		fx:KitSpecial(character, "BeastLeap", facing(root))
		afterStartup(token, cfg.Startup, function()
			local up = cfg.Up * 1.3
			local air = 2 * up / workspace.Gravity
			local dir, distance = facing(root), nil
			for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
				local theirs = other ~= character and other:FindFirstChild("HumanoidRootPart")
				if
					theirs
					and theirs:IsA("BasePart")
					and other:GetAttribute("HT_Spectating") == nil
				then
					local offset = theirs.Position - root.Position
					local flat = Vector3.new(offset.X, 0, offset.Z)
					if
						flat.Magnitude > 0.5
						and flat.Magnitude <= cfg.Range
						and (not distance or flat.Magnitude < distance)
					then
						dir, distance = flat.Unit, flat.Magnitude
					end
				end
			end
			local flatSpeed = if distance then math.min(distance / air, cfg.MaxSpeed) else cfg.Speed
			movement:Launch(Vector3.new(dir.X * flatSpeed, up, dir.Z * flatSpeed))
		end)
		return nil
	end
	play.Wingbeat = function(character, root, cfg, token)
		moving(character, root, "Wingbeat", cfg, token, "KitT")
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
			local dir = facing(root)
			local distance = clip(root.Position, dir, cfg.Distance)
			if distance >= 1 then
				local speed = cfg.Distance / cfg.Seconds
				movement:Fly({
					dir = dir,
					speed = speed,
					distance = distance,
					seconds = distance / speed + 0.05,
					ground = true,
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
				player:GetAttribute("HT_TrainingFree") ~= true
				and now - (lastUse[skillId] or -math.huge) < cfg.Cooldown
			)
		then
			return false
		end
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
		local wait = if player:GetAttribute("HT_TrainingFree") == true then 0 else cfg.Cooldown
		return (lastUse[skillId] or -math.huge) + wait,
			cfg.Cooldown,
			character ~= nil and canAct(character)
	end

	-- The server ended this body's cast early (a counter, a hit, or stopping the barrage): whatever was
	-- still to come of it here is dropped.
	if ended then
		ended.OnClientEvent:Connect(function(character: any, skillId: any, why: any, other: any)
			-- The Trickster's Feint evaded a hit: everyone sees the afterimage pop and the backfist; its own client
			-- moves the body behind the attacker, facing them.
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
						local root = character:FindFirstChild("HumanoidRootPart")
						local look =
							Vector3.new(foeRoot.CFrame.LookVector.X, 0, foeRoot.CFrame.LookVector.Z)
						look = if look.Magnitude > 0.01 then look.Unit else Vector3.new(0, 0, -1)
						local behind = foeRoot.Position - look * cfg.Behind
						if root and root:IsA("BasePart") then
							root.AssemblyLinearVelocity = Vector3.zero
							root.CFrame = CFrame.lookAt(behind, behind + look)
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
		started.OnClientEvent:Connect(function(character: any, skillId: any)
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
					anim:PlaySwing(character, side, cfg.Startup)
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
