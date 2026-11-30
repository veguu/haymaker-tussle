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
local UserInputService = game:GetService("UserInputService")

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
}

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
	play.GutPunch = function(character, root, cfg, token)
		anim:PlaySwing(character, "Gut", cfg.Startup + 0.12)
		afterStartup(token, cfg.Startup, function()
			local dir = facing(root)
			local distance = clip(root.Position, dir, cfg.Speed * cfg.MaxSeconds)
			if distance < 1 then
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
				stopWhen = function(): boolean
					return foeAhead(root, dir, cfg.Contact)
				end,
				onEnd = function(reason: string)
					if reason == "contact" and character.Parent then
						anim:PlaySwing(character, "Right", 0.04)
					end
				end,
			})
		end)
		return nil
	end

	play.Slash = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "Right", cfg.Startup)
		return flatAim(root)
	end

	play.BlinkCut = function(character, root, cfg, token)
		movement:HeavyKickStarted(cfg.Startup)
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
							anim:PlaySwing(character, "Uppercut", 0.04)
						end
					end,
				})
			else
				anim:PlaySwing(character, "Uppercut", 0.04)
			end
		end)
		return nil
	end

	play.PowerArrow = function(character, root, cfg)
		movement:HeavyKickStarted(cfg.Startup)
		anim:PlaySwing(character, "Right", cfg.Startup)
		-- Aimed at what the cursor is on: a fighter in the air is shot at where they are; the floor only
		-- gives the direction, and the arrow flies level that way. It never aims DOWN from a standing
		-- archer. (Until rework-13 it flew along the camera's own look, and an ordinary third-person
		-- camera looks down a little: measured 2026-11-29, the arrow went into the floor 12 studs out and
		-- never reached a fighter standing 60 studs straight ahead.)
		local camera = workspace.CurrentCamera
		if not camera then
			return nil
		end
		local from = root.Position + Vector3.new(0, 1.5, 0)
		local cursor = UserInputService:GetMouseLocation()
		local ray = camera:ViewportPointToRay(cursor.X, cursor.Y)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { character }
		params.IgnoreWater = true
		local hit = workspace:Raycast(ray.Origin, ray.Direction * 600, params)
		local spot = if hit then hit.Position else ray.Origin + ray.Direction * 600
		local to = spot - from
		local level = Vector3.new(to.X, 0, to.Z)
		if level.Magnitude < 1 then
			return facing(root)
		end
		if to.Y <= 0 then
			return level.Unit
		end
		return to.Unit
	end

	play.ArrowRain = function(character, root, cfg, token)
		afterStartup(token, cfg.Startup, function()
			-- One push up, then gravity. It records no takeoff: this vault grants no slam.
			local dir = facing(root)
			movement:Launch(Vector3.new(dir.X * cfg.Drift, cfg.Up, dir.Z * cfg.Drift))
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
		anim:PlaySwing(character, "Right", cfg.Startup)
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
		ended.OnClientEvent:Connect(function(character: any, skillId: any, why: any)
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
			anim:PlaySwing(
				character,
				if skillId == "ArrowRain" then "Rain" else "Right",
				cfg.Startup
			)
			if skillId == "GutPunch" or skillId == "BlinkCut" or skillId == "Spin" then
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
