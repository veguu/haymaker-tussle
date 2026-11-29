--!strict
-- LobbyFlightController - Bell Rock's two set pieces, on this client (2026-11-20; the owner: the obby leads to an
-- island behind the lobby, "make it creative").
--
-- THE HAYMAKER'S FLIGHT (LobbyFlight, to this player only): the glove threw you home. Your own client owns your
-- body, so it flies you: every frame, after the movement code has run, the body is set on the arc
-- (Core/Lobby.flightPoint: a straight line from the glove to the Champion's Perch, lifted by `apex` at its middle)
-- with the matching velocity, so nothing between the two (walls, roofs, the tree) can catch you. At the end you
-- stand on the Perch; the server then resets your momentum (BodyReset) and checks you arrived.
--
-- THE SET PIECES MOVING (LobbyFx, to everyone): "glove" throws the glove's punch (the Lobby_Glove_* meshes shoot
-- out 5 studs and spring back), "bell" swings the bell (Lobby_Bell_*) on its hanger. Each plays its sound if one
-- is set (Lobby.Sky.Bell.Sound, Lobby.Sky.Glove.Sound). Reduced Motion: the sound only.
--
-- THE PICNIC LAWN'S SEATS (owner, 2026-11-20: Bell Rock as a hangout; LobbyService puts a Seat, attribute
-- HT_LobbySeat, on every bench, cushion and stool): the game switches Roblox's own jumping off, and jumping is how
-- Roblox lets you out of a seat, so while you sit on one of these a "Stand" action is bound (Space, gamepad A or Y,
-- and an on-screen button on a touch screen, above the game's own Space binding) that stands you up.
--
-- COST: nothing runs until an event arrives; a flight binds one render step for its few seconds, a swing tweens
-- at most four parts; a seat binds one action while you sit.

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Lobby = require(ReplicatedStorage.Shared.Core.Lobby)
local Net = require(ReplicatedStorage.Shared.Net)
local HudMotion = require(script.Parent.Parent.Ui.HudMotion)

local LobbyFlightController = Knit.CreateController({ Name = "LobbyFlightController" })

local cfg: any = GameConfig.Lobby
local STEP_NAME = "HT_LobbyFlight"
local STAND_ACTION = "HT_LobbyStand"
local SEAT_ATTRIBUTE = "HT_LobbySeat"
local PUNCH_OUT = 5 -- studs the glove shoots out
local rest: { [BasePart]: CFrame } = {} -- each moving mesh's place in the model, so repeated swings never drift
local found: { [string]: { BasePart } } = {} -- the meshes per prefix, looked up once
local standRemote: RemoteEvent? = nil

-- The lobby model's meshes whose names start with `prefix` (and are not the frame or the rock of the same name).
-- Looked up once and kept; looked up again only if the model was replaced.
local function meshes(prefix: string): { BasePart }
	local cached = found[prefix]
	if cached and #cached > 0 and cached[1].Parent then
		return cached
	end
	local list: { BasePart } = {}
	found[prefix] = list
	local lobby = workspace:FindFirstChild("HT_Lobby")
	local model = lobby and lobby:FindFirstChild("Model")
	if not model then
		return list
	end
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") and string.sub(item.Name, 1, #prefix) == prefix then
			table.insert(list, item)
			rest[item] = rest[item] or item.CFrame
		end
	end
	return list
end

local function playAt(id: string?, at: Vector3, volume: number?)
	if not id or id == "" then
		return
	end
	local holder = Instance.new("Part")
	holder.Name = "HT_LobbySound"
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.one
	holder.CFrame = CFrame.new(at)
	holder.Parent = workspace
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Volume = volume or 1
	sound.RollOffMaxDistance = 600
	sound.Parent = holder
	sound:Play()
	task.delay(6, function()
		holder:Destroy()
	end)
end

local function world(x: number, back: number, up: number): Vector3
	return Vector3.new(cfg.CenterX + x, cfg.FloorY + up, cfg.ViewEdgeZ + back)
end

local function punchGlove()
	local glove = cfg.Sky.Glove
	playAt(glove.Sound, world(glove.X, glove.Back, glove.Up + 4), 1)
	if HudMotion.reduced() then
		return
	end
	local toward = Vector3.new(0, 0, if cfg.ViewEdgeZ >= 0 then -1 else 1) -- at the village
	for _, part in meshes("Lobby_Glove_") do
		local home = rest[part]
		local out = TweenService:Create(
			part,
			TweenInfo.new(0.07, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = home + toward * PUNCH_OUT }
		)
		out.Completed:Once(function()
			TweenService:Create(
				part,
				TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ CFrame = home }
			):Play()
		end)
		out:Play()
	end
end

local function ringBell()
	local bell = cfg.Sky.Bell
	playAt(bell.Sound, world(bell.X, bell.Back, bell.Up + 6), bell.Volume)
	if HudMotion.reduced() then
		return
	end
	local parts = meshes("Lobby_Bell_")
	if #parts == 0 then
		return
	end
	-- it swings about its hanger, under the frame's beam
	local pivot = CFrame.new(world(bell.X, bell.Back, bell.Up + 8.6))
	local offsets: { [BasePart]: CFrame } = {}
	for _, part in parts do
		offsets[part] = pivot:ToObjectSpace(rest[part])
	end
	local angle = Instance.new("NumberValue")
	angle.Changed:Connect(function(value: number)
		local turn = pivot * CFrame.Angles(value, 0, 0)
		for part, offset in offsets do
			part.CFrame = turn * offset
		end
	end)
	local swings = { 0.42, -0.3, 0.18, -0.08, 0 }
	local index = 0
	local function nextSwing()
		index += 1
		if index > #swings then
			angle:Destroy()
			return
		end
		local tween = TweenService:Create(
			angle,
			TweenInfo.new(0.22, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
			{ Value = swings[index] }
		)
		tween.Completed:Once(nextSwing)
		tween:Play()
	end
	nextSwing()
end

-- Stops a flight under way (the server cancelled it: a round took you, or you were moved).
local function stopFlying()
	pcall(function()
		RunService:UnbindFromRenderStep(STEP_NAME)
	end)
end

local function fly(from: Vector3, to: Vector3, apex: number, seconds: number)
	local player = Players.LocalPlayer
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local started = os.clock()
	local arena = Vector3.new(0, 0, if cfg.ViewEdgeZ >= 0 then -1 else 1)
	pcall(function()
		RunService:UnbindFromRenderStep(STEP_NAME)
	end)
	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Last.Value, function()
		if not root.Parent then
			RunService:UnbindFromRenderStep(STEP_NAME)
			return
		end
		local t = (os.clock() - started) / seconds
		local x, y, z, vx, vy, vz =
			Lobby.flightPoint(from.X, from.Y, from.Z, to.X, to.Y, to.Z, apex, seconds, t)
		local at = Vector3.new(x, y, z)
		if t >= 1 then
			RunService:UnbindFromRenderStep(STEP_NAME)
			root.AssemblyLinearVelocity = Vector3.zero
			root.CFrame = CFrame.lookAt(at, at + arena)
			return
		end
		local flat = Vector3.new(vx, 0, vz)
		root.CFrame = CFrame.lookAt(at, at + (if flat.Magnitude > 0.01 then flat.Unit else arena))
		root.AssemblyLinearVelocity = Vector3.new(vx, vy, vz)
	end)
end

-- While this humanoid sits on a lobby seat, a Stand action is bound; it is unbound the moment they get up.
local function watchSeats(humanoid: Humanoid)
	humanoid.Seated:Connect(function(active: boolean, seat: BasePart?)
		ContextActionService:UnbindAction(STAND_ACTION)
		if not active or not seat or seat:GetAttribute(SEAT_ATTRIBUTE) ~= true then
			return
		end
		ContextActionService:BindActionAtPriority(
			STAND_ACTION,
			function(_name: string, state: Enum.UserInputState)
				if state ~= Enum.UserInputState.Begin then
					return Enum.ContextActionResult.Pass
				end
				-- the server breaks the seat's weld (the game's jump is off, so this is the way out); the button
				-- goes away when the humanoid reports it is up (Seated false), not before
				humanoid.Sit = false
				if standRemote then
					standRemote:FireServer()
				end
				return Enum.ContextActionResult.Sink
			end,
			true,
			Enum.ContextActionPriority.High.Value + 10,
			Enum.KeyCode.Space,
			Enum.KeyCode.ButtonA,
			Enum.KeyCode.ButtonY
		)
		ContextActionService:SetTitle(STAND_ACTION, "Stand")
	end)
	humanoid.Destroying:Connect(function()
		ContextActionService:UnbindAction(STAND_ACTION)
	end)
	local character = humanoid.Parent
	local player = Players.LocalPlayer
	local removing
	removing = player.CharacterRemoving:Connect(function(old: Model)
		if old == character then
			ContextActionService:UnbindAction(STAND_ACTION)
			removing:Disconnect()
		end
	end)
end

function LobbyFlightController:KnitStart()
	if not cfg.Enabled or not cfg.Sky or not cfg.Sky.Enabled then
		return
	end
	local player = Players.LocalPlayer
	local function onCharacter(character: Model)
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid and humanoid:IsA("Humanoid") then
			watchSeats(humanoid)
		end
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
	task.spawn(function()
		local flight = Net.client("LobbyFlight")
		if flight then
			flight.OnClientEvent:Connect(
				function(from: Vector3?, to: Vector3?, apex: number?, seconds: number?)
					if from and to and apex and seconds then
						fly(from, to, apex, seconds)
					else
						stopFlying()
					end
				end
			)
		end
	end)
	task.spawn(function()
		standRemote = Net.client("LobbyStand")
		-- any move the server makes of your body (a round's spawn, a catch, the lobby's spawn) ends a flight
		local reset = Net.client("BodyReset")
		if reset then
			reset.OnClientEvent:Connect(function()
				stopFlying()
			end)
		end
	end)
	task.spawn(function()
		local fx = Net.client("LobbyFx")
		if fx then
			fx.OnClientEvent:Connect(function(kind: string)
				if kind == "glove" then
					punchGlove()
				elseif kind == "bell" then
					ringBell()
				elseif kind == "stand" then
					-- the server stood us up off a lobby seat (a round is about to move us): stand here too
					local character = Players.LocalPlayer.Character
					local humanoid = character and character:FindFirstChildOfClass("Humanoid")
					if humanoid then
						humanoid.Sit = false
					end
				end
			end)
		end
	end)
end

return LobbyFlightController
