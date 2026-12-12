--!strict
-- CinematicController - the round's end on every screen (design/combat-cinematics-plan.md, M4 light version + M5).
--
-- When HT_RoundState goes to RoundOver with a winner, every client plays the same short film:
--   1. the last blow (only when the round ended on a credited ring-out; the server puts where it crossed the line in
--      HT_RoundState's EndOutAt): over the winner's shoulder, looking out at the edge the last fighter went over;
--   2. the winner: low on the legs, the rise to the face, the wide of the winner alone in the ring. The sting comes in
--      after half a second of silence, and "<NAME> WINS" sits under the wide.
-- The camera is never shaped here: the shots are keyed in Blender (animations/camera/round_end_camera.py) and baked
-- into Config/CameraTracksEclipse. This only anchors them on the winner (held still by the server's HT_RoundHold),
-- plays them, and hands the camera back. With the "cinematics" setting off, only the sting and the words play.
-- Everything here is cosmetic: a failure leaves the round untouched.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CameraTracks = require(ReplicatedStorage.Shared.Config.CameraTracksEclipse) :: any
local Cfg = require(ReplicatedStorage.Shared.Config.RoundEndCinematic)
local CameraTrack = require(ReplicatedStorage.Shared.Core.CameraTrack)
local Typography = require(ReplicatedStorage.Shared.Typography)

local WINNER_TAG = "HT_RoundWinner"
local BIND = "HT_RoundEndCamera"

local CinematicController = Knit.CreateController({ Name = "CinematicController" })

local playing = 0 -- bumped for every film; a film whose number is old stops

local function rootOf(model: Instance?): BasePart?
	if not model or not model:IsA("Model") then
		return nil
	end
	local root = model:FindFirstChild("HumanoidRootPart") or model.PrimaryPart
	return if root and root:IsA("BasePart") then root else nil
end

local function settingOn(id: string): boolean
	local ok, on = pcall(function()
		return Knit.GetController("MenuController"):GetSetting(id)
	end)
	return not ok or on ~= false
end

-- The map's music (MapSounds' HT_MapMusic_<name>) drops out, leaving silence for the sting.
local function musicOut()
	for _, sound in SoundService:GetChildren() do
		if sound:IsA("Sound") and string.sub(sound.Name, 1, 12) == "HT_MapMusic_" then
			TweenService:Create(sound, TweenInfo.new(Cfg.musicOutSeconds), { Volume = 0 }):Play()
		end
	end
end

local function sting()
	local sound = Instance.new("Sound")
	sound.Name = "HT_WinnerSting"
	sound.SoundId = `rbxassetid://{Cfg.sting.id}`
	sound.Volume = Cfg.sting.volume
	sound.Parent = SoundService
	sound:Play()
	task.delay(8, function()
		sound:Destroy()
	end)
end

-- The screen layer: letterbox bars and the winner's words, on top of everything.
local function makeScreen(): (ScreenGui, Frame, Frame, TextLabel)
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_RoundEnd"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 1000
	local function bar(name: string, top: boolean): Frame
		local frame = Instance.new("Frame")
		frame.Name = name
		frame.BackgroundColor3 = Color3.new(0, 0, 0)
		frame.BorderSizePixel = 0
		frame.AnchorPoint = Vector2.new(0, if top then 1 else 0)
		frame.Position = UDim2.fromScale(0, if top then 0 else 1)
		frame.Size = UDim2.fromScale(1, Cfg.barShare)
		frame.Parent = gui
		return frame
	end
	local top = bar("Top", true)
	local bottom = bar("Bottom", false)
	local words = Instance.new("TextLabel")
	words.Name = "Words"
	words.BackgroundTransparency = 1
	words.AnchorPoint = Vector2.new(0.5, 0.5)
	words.Position = UDim2.fromScale(0.5, 0.8)
	words.Size = UDim2.fromScale(0.8, 0.1)
	words.FontFace = Typography.face(Enum.FontWeight.Heavy)
	words.TextScaled = true
	words.TextColor3 = Color3.new(1, 1, 1)
	words.TextStrokeColor3 = Color3.new(0, 0, 0)
	words.TextStrokeTransparency = 0.2
	words.TextTransparency = 1
	words.TextStrokeTransparency = 1
	words.Parent = gui
	local size = Instance.new("UITextSizeConstraint")
	size.MaxTextSize = 72
	size.Parent = words
	return gui, top, bottom, words
end

local function slideBars(top: Frame, bottom: Frame, open: boolean)
	local info = TweenInfo.new(Cfg.barSlide, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	local share = Cfg.barShare
	TweenService:Create(top, info, { Position = UDim2.fromScale(0, if open then share else 0) })
		:Play()
	TweenService
		:Create(bottom, info, { Position = UDim2.fromScale(0, if open then 1 - share else 1) })
		:Play()
end

-- Hides the player's other screens for the film ("letterbox only"), and gives a function that shows them again.
local function hideHud(gui: ScreenGui): () -> ()
	local hidden: { ScreenGui } = {}
	local playerGui = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if playerGui then
		for _, other in playerGui:GetChildren() do
			if other:IsA("ScreenGui") and other ~= gui and other.Enabled then
				other.Enabled = false
				table.insert(hidden, other)
			end
		end
	end
	return function()
		for _, other in hidden do
			if other.Parent then
				other.Enabled = true
			end
		end
	end
end

-- Plays one baked track on `anchor` until it ends or the film is stopped. Returns false when stopped.
local function playTrack(film: number, name: string, anchor: CFrame): boolean
	local track = CameraTracks[name]
	local camera = workspace.CurrentCamera
	if not track or not camera then
		return true
	end
	local started = os.clock()
	local length = track.to - track.from
	local done = false
	RunService:BindToRenderStep(BIND, Enum.RenderPriority.Camera.Value + 5, function()
		if playing ~= film then
			return
		end
		local t = os.clock() - started
		if t >= length then
			done = true
		end
		local s = CameraTrack.sample(track.frames, track.from + math.min(t, length))
		local from = anchor:PointToWorldSpace(Vector3.new(s[1], s[2], s[3]))
		local toward = anchor:PointToWorldSpace(Vector3.new(s[4], s[5], s[6]))
		-- the film owns the camera every frame (anything that resets its type would hand it back mid-shot)
		if camera.CameraType ~= Enum.CameraType.Scriptable then
			camera.CameraType = Enum.CameraType.Scriptable
		end
		camera.CFrame = CFrame.lookAt(from, toward) * CFrame.Angles(0, 0, math.rad(s[8]))
		camera.FieldOfView = s[7]
	end)
	while not done and playing == film do
		task.wait()
	end
	RunService:UnbindFromRenderStep(BIND)
	return playing == film
end

local function film(number: number, state: Instance)
	local winnerName = state:GetAttribute("Winner")
	if typeof(winnerName) ~= "string" or winnerName == "" then
		return -- nobody won: no film (the plan's edge case)
	end
	local winner: Instance? = nil
	local waited = 0
	while not winner and waited < 1 and playing == number do
		winner = CollectionService:GetTagged(WINNER_TAG)[1]
		if not winner then
			waited += task.wait()
		end
	end
	local root = rootOf(winner)
	local outAt = state:GetAttribute("EndOutAt")
	local cinematic = settingOn("cinematics") and root ~= nil
	musicOut()

	local gui, top, bottom, words = makeScreen()
	words.Text = `{string.upper(winnerName)} WINS`
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local showHud = hideHud(gui)
	local camera = workspace.CurrentCamera
	local fovBefore = if camera then camera.FieldOfView else 70
	if cinematic then
		slideBars(top, bottom, true)
	else
		top.Visible, bottom.Visible = false, false
	end

	local function showWords()
		task.delay(Cfg.wordsAt, function()
			if playing ~= number then
				return
			end
			local info = TweenInfo.new(Cfg.wordsFade)
			TweenService:Create(words, info, { TextTransparency = 0, TextStrokeTransparency = 0.2 })
				:Play()
		end)
	end

	local still = true
	if cinematic and root then
		-- 1. the last blow: anchored on the winner, -Z level toward where the last fighter crossed the line
		if typeof(outAt) == "Vector3" then
			local from = root.Position
			local flat = Vector3.new(outAt.X, from.Y, outAt.Z)
			if (flat - from).Magnitude > 0.5 then
				still = playTrack(number, Cfg.lastBlowTrack, CFrame.lookAt(from, flat))
			end
		end
		-- 2. the winner: anchored on their root, -Z the way they face
		if still and root.Parent then
			local look = root.CFrame.LookVector
			local flat = Vector3.new(look.X, 0, look.Z)
			if flat.Magnitude < 1e-3 then
				flat = Vector3.new(0, 0, -1)
			end
			local anchor = CFrame.lookAt(root.Position, root.Position + flat.Unit)
			task.delay(Cfg.stingDelay, function()
				if playing == number then
					sting()
				end
			end)
			showWords()
			still = playTrack(number, Cfg.winnerTrack, anchor)
		end
	else
		task.delay(Cfg.stingDelay, sting)
		showWords()
		task.wait(Cfg.wordsAt)
	end

	-- hand the camera back, then let the words sit a moment and fade
	if camera and cinematic then
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = fovBefore
	end
	slideBars(top, bottom, false)
	showHud()
	if still then
		task.wait(Cfg.wordsHold)
	end
	local info = TweenInfo.new(Cfg.wordsFade)
	TweenService:Create(words, info, { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	task.wait(Cfg.wordsFade)
	gui:Destroy()
end

function CinematicController:KnitStart()
	task.spawn(function()
		local state = ReplicatedStorage:WaitForChild("HT_RoundState", 30)
		if not state then
			return
		end
		state:GetAttributeChangedSignal("Phase"):Connect(function()
			playing += 1 -- any phase change stops a film still running
			if state:GetAttribute("Phase") ~= "RoundOver" then
				return
			end
			local number = playing
			task.spawn(function()
				local ok, problem = pcall(film, number, state)
				if not ok then
					warn("round-end film failed: " .. tostring(problem))
					RunService:UnbindFromRenderStep(BIND)
					local camera = workspace.CurrentCamera
					if camera then
						camera.CameraType = Enum.CameraType.Custom
					end
				end
			end)
		end)
	end)
end

return CinematicController
