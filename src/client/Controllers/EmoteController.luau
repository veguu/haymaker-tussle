--!strict
-- EmoteController - the emote wheel on T and playing emotes (design/ui-style-plan-round2.md section 7, the owner's
-- picks: emotes are bought in the Shop, opened with a key, allowed in rounds too).
--
-- THE KEY goes through the Input Action System (an InputContext made here with one InputAction "Emote", bound to
-- T and the gamepad's DPadDown), which Roblox recommends over InputBegan for gameplay actions.
-- THE WHEEL: up to 8 equipped emotes in a ring round the middle of the screen; click (or tap) one to play it. With
-- none equipped, T opens the Shop on its Emotes tab instead (the HUD controller's OpenShop).
-- PLAYING: this client asks the server (EmotePlay); when the server says "shown" (EmoteShown to everyone) the
-- emoter's own client plays the clip on its body (a body's own animation replicates to everyone) and EVERY client
-- plays the emote's music, if it has any, from that body (AudioPlayer -> AudioEmitter, the Audio API). Moving,
-- punching or losing health stops it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local AnimAssetIds = require(ReplicatedStorage.Shared.Config.AnimAssetIds)
local Emotes = require(ReplicatedStorage.Shared.Core.Emotes)
local Net = require(ReplicatedStorage.Shared.Net)
local ShopConfig = require(ReplicatedStorage.Shared.Config.Shop)
local Candy = require(script.Parent.Parent.Ui.Candy)

local cfg: any = ShopConfig
local RING = 170 -- the wheel's radius, units
local SLOT = Vector2.new(120, 52)

local EmoteController = Knit.CreateController({ Name = "EmoteController" })

-- the wheel and the shop both read this (ShopState): owned and equipped emote ids
EmoteController.Saved = { owned = {}, equipped = {} } :: Emotes.Saved

function EmoteController:KnitStart()
	local player = Players.LocalPlayer
	local play = Net.client("EmotePlay")
	local shown = Net.client("EmoteShown")
	local shopState = Net.client("ShopState")

	-- the listener for Audio API sound, once, on the camera (the game's other sounds are Sound objects and do not
	-- need it)
	local listener: AudioListener? = nil
	local function ensureListener()
		if listener then
			return
		end
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local made = Instance.new("AudioListener")
		made.Name = "HT_EmoteListener"
		made.Parent = camera
		local out = Instance.new("AudioDeviceOutput")
		out.Parent = made
		local wire = Instance.new("Wire")
		wire.SourceInstance = made
		wire.TargetInstance = out
		wire.Parent = made
		listener = made
	end

	-- MUSIC on any body, heard by everyone near it
	local music: { [Player]: Instance } = {}
	local function stopMusic(who: Player)
		local holder = music[who]
		if holder then
			holder:Destroy()
			music[who] = nil
		end
	end
	local function startMusic(who: Player, def: any)
		stopMusic(who)
		local root = who.Character and who.Character:FindFirstChild("HumanoidRootPart")
		if not def.music or not root then
			return
		end
		ensureListener()
		local holder = Instance.new("Folder")
		holder.Name = "HT_EmoteMusic"
		local source = Instance.new("AudioPlayer")
		source.Asset = `rbxassetid://{def.music}`
		source.Looping = true
		source.Volume = 0.6
		source.Parent = holder
		-- the emitter must sit on the body (it sounds from its parent's position); the holder keeps the rest
		local emitter = Instance.new("AudioEmitter")
		emitter.Name = "HT_EmoteEmitter"
		emitter.Parent = root
		local wire = Instance.new("Wire")
		wire.SourceInstance = source
		wire.TargetInstance = emitter
		wire.Parent = holder
		holder.Parent = root
		music[who] = holder
		holder.Destroying:Connect(function()
			emitter:Destroy()
		end)
		source:Play()
	end

	-- THE CLIP on my own body
	local track: AnimationTrack? = nil
	local current: string? = nil
	local function stopMine(tell: boolean)
		if track then
			track:Stop(0.2)
			track = nil
		end
		if current and tell and play then
			play:FireServer(nil)
		end
		current = nil
	end
	local function startMine(def: any)
		stopMine(false)
		current = def.id
		local id = (AnimAssetIds :: any)[def.clip]
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
		if not id or not animator then
			return -- not uploaded yet (design/emotes.md): the music still plays
		end
		local animation = Instance.new("Animation")
		animation.AnimationId = `rbxassetid://{id}`
		local loaded = animator:LoadAnimation(animation)
		loaded.Priority = Enum.AnimationPriority.Action
		loaded.Looped = true
		loaded:Play(0.2)
		track = loaded
	end

	if shown then
		shown.OnClientEvent:Connect(function(who: any, id: any)
			if typeof(who) ~= "Instance" or not who:IsA("Player") then
				return
			end
			local def = Emotes.find(cfg, id)
			if def then
				startMusic(who, def)
				if who == player then
					startMine(def)
				end
			else
				stopMusic(who)
				if who == player then
					stopMine(false)
				end
			end
		end)
	end
	Players.PlayerRemoving:Connect(stopMusic)

	-- STOPPING: moving, punching or losing health
	local lastHealth = math.huge
	RunService.Heartbeat:Connect(function()
		if not current then
			return
		end
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not humanoid or not root then
			stopMine(true)
			return
		end
		local flat = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		if
			flat.Magnitude > cfg.StopSpeed
			or humanoid.Health < lastHealth
			or humanoid.Health <= 0
		then
			stopMine(true)
		end
		lastHealth = humanoid.Health
	end)
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if current and not processed and input.UserInputType == Enum.UserInputType.MouseButton1 then
			stopMine(true) -- a punch
		end
	end)

	-- THE WHEEL
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_EmoteWheel"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 8
	gui.Enabled = false
	gui.Parent = player:WaitForChild("PlayerGui")
	local ring = Instance.new("Frame")
	ring.Name = "Ring"
	ring.BackgroundTransparency = 1
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = UDim2.fromScale(0.5, 0.5)
	ring.Size = UDim2.fromOffset(RING * 2 + SLOT.X, RING * 2 + SLOT.Y)
	ring.Parent = gui
	local middle = Candy.words(ring, "Middle", 22)
	middle.AnchorPoint = Vector2.new(0.5, 0.5)
	middle.Position = UDim2.fromScale(0.5, 0.5)
	middle.Size = UDim2.fromOffset(200, 40)
	middle.Text = "EMOTES"

	local function close()
		gui.Enabled = false
	end
	local function draw()
		for _, child in ring:GetChildren() do
			if child.Name == "Slot" then
				child:Destroy()
			end
		end
		local list = EmoteController.Saved.equipped
		for index, id in list do
			local def = Emotes.find(cfg, id)
			if def then
				local angle = math.rad(-90 + (index - 1) * 360 / math.max(#list, 1))
				local slot =
					Candy.slab(ring, "Slot", SLOT, if def.music then "money" else "menu", true)
				slot.gui.AnchorPoint = Vector2.new(0.5, 0.5)
				slot.gui.Position =
					UDim2.new(0.5, math.cos(angle) * RING, 0.5, math.sin(angle) * RING)
				local word = Candy.words(slot.face, "Word", 18)
				word.Text = string.upper(def.name)
				word.Size = UDim2.fromScale(1, 1)
				word.ZIndex = 5
				slot.gui.Activated:Connect(function()
					close()
					if play then
						play:FireServer(def.id)
					end
				end)
			end
		end
	end

	if shopState then
		shopState.OnClientEvent:Connect(function(view: any)
			if typeof(view) == "table" then
				EmoteController.Saved = Emotes.sanitize(cfg, view)
				if gui.Enabled then
					draw()
				end
			end
		end)
	end

	local function toggle(): ()
		if gui.Enabled then
			close()
			return
		end
		if #EmoteController.Saved.equipped == 0 then
			local hud = Knit.GetController("InterimHudController") :: any
			if hud.OpenShop then
				hud:OpenShop("emotes")
			end
			return
		end
		draw()
		gui.Enabled = true
	end

	-- the key, through the Input Action System
	local context = Instance.new("InputContext")
	context.Name = "HT_EmoteContext"
	local action = Instance.new("InputAction")
	action.Name = "Emote"
	action.Parent = context
	for _, key in { Enum.KeyCode[cfg.EmoteKey], Enum.KeyCode.DPadDown } do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = key
		binding.Parent = action
	end
	context.Parent = player:WaitForChild("PlayerScripts")
	self.Toggle = function()
		toggle()
	end
	action.Pressed:Connect(function()
		if UserInputService:GetFocusedTextBox() then
			return -- typing a code or in chat
		end
		toggle()
	end)
	UserInputService.InputBegan:Connect(function(input: InputObject)
		if input.KeyCode == Enum.KeyCode.Escape and gui.Enabled then
			close()
		end
	end)
end

--- Opens the wheel or the shop, for a touch button (phones have no T). Set in KnitStart.
EmoteController.Toggle = function(_self: any) end

return EmoteController
