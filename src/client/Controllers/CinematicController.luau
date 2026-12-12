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
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CameraTracks = require(ReplicatedStorage.Shared.Config.CameraTracksEclipse) :: any
local Cfg = require(ReplicatedStorage.Shared.Config.RoundEndCinematic)
local CameraTrack = require(ReplicatedStorage.Shared.Core.CameraTrack)
local RoundCinema = require(ReplicatedStorage.Shared.Core.RoundCinema)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Typography = require(ReplicatedStorage.Shared.Typography)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Net = require(ReplicatedStorage.Shared.Net)

local WINNER_TAG = "HT_RoundWinner"
local FIGHTER_TAG = "HT_Fighter" -- RoundService's: on every body in the round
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

-- Plays one baked track on `anchor` until it ends or the film is stopped. Returns false when stopped. `skip` skips
-- that many seconds in (a late joiner picks the opening up where the server's clock is).
local function playTrack(film: number, name: string, anchor: CFrame, skip: number?): boolean
	local track = CameraTracks[name]
	local camera = workspace.CurrentCamera
	if not track or not camera then
		return true
	end
	local started = os.clock() - (skip or 0)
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

-- The world muffled (plan M3, P5's sound bracket): an EqualizerSoundEffect on every sound playing now or starting
-- while it lasts. Returns the function that takes it off again.
local function muffleWorld(worldOnly: boolean?): () -> ()
	local added: { Instance } = {}
	local function muffle(sound: Instance)
		if sound:IsA("Sound") and not sound:FindFirstChild("HT_Muffle") then
			local eq = Instance.new("EqualizerSoundEffect")
			eq.Name = "HT_Muffle"
			eq.HighGain = Cfg.muffle.high
			eq.MidGain = Cfg.muffle.mid
			eq.LowGain = Cfg.muffle.low
			eq.Parent = sound
			table.insert(added, eq)
		end
	end
	-- worldOnly (the finisher): sounds in the world and the music, not the flat sounds of the screen's own cutscene
	local function muffleThis(sound: Instance)
		if
			not worldOnly
			or sound:IsDescendantOf(workspace)
			or string.sub(sound.Name, 1, 12) == "HT_MapMusic_"
		then
			muffle(sound)
		end
	end
	for _, root in { workspace, SoundService } do
		for _, d in root:GetDescendants() do
			muffleThis(d)
		end
	end
	local watches = {
		workspace.DescendantAdded:Connect(muffleThis),
		SoundService.DescendantAdded:Connect(muffleThis),
	}
	return function()
		for _, watch in watches do
			watch:Disconnect()
		end
		for _, eq in added do
			eq:Destroy()
		end
	end
end

-- The picture drained toward grey; returns the function that brings the colour back.
local function drainColour(): () -> ()
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "HT_RingOutDrain"
	grade.Parent = Lighting
	local info = TweenInfo.new(Cfg.drainSeconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	TweenService:Create(grade, info, { Saturation = Cfg.drainSaturation }):Play()
	return function()
		TweenService:Create(grade, info, { Saturation = 0 }):Play()
		task.delay(Cfg.drainSeconds, function()
			grade:Destroy()
		end)
	end
end

-- M1, the round's opening, while Starting holds everyone still: the arena from high outside its edge (everyone), then a
-- cut to your own fighter, low and close, and one move round behind your shoulder that settles on the play view before
-- FIGHT (fighters only; anyone else goes back to their own camera after the arena). Both tracks are keyed in Blender
-- (animations/camera/opening_camera.py). Late: it starts where the server's countdown is, or not at all near the end.
local function openingFilm(number: number, state: Instance)
	local o = Cfg.opening
	local endsAt = state:GetAttribute("CountdownEnd")
	local camera = workspace.CurrentCamera
	if typeof(endsAt) ~= "number" or not camera or not settingOn("cinematics") then
		return
	end
	local total = GameConfig.Round.StartingSeconds
	local elapsed = math.max(total - (endsAt - workspace:GetServerTimeNow()), 0)
	if total - elapsed < o.skipUnder then
		return
	end
	local fovBefore = camera.FieldOfView
	local arena = ActiveArena.get()
	local bearing = math.rad(o.bearings[ActiveArena.mapId() or ""] or o.bearings.default)
	local at = Vector3.new(arena.CenterX, arena.CenterY + Cfg.standHeight, arena.CenterZ)
	local facing = Vector3.new(-math.sin(bearing), 0, -math.cos(bearing))
	local ok = true
	if elapsed < o.arenaSeconds then
		ok = playTrack(number, o.arenaTrack, CFrame.lookAt(at, at + facing), elapsed)
	end
	local character = Players.LocalPlayer.Character
	local root = rootOf(character)
	if
		ok
		and playing == number
		and root
		and character
		and CollectionService:HasTag(character, FIGHTER_TAG)
	then
		local look = root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
		local anchor = CFrame.lookAt(root.Position, root.Position + flat)
		playTrack(number, o.fighterTrack, anchor, math.max(elapsed - o.arenaSeconds, 0))
	end
	-- the stock camera carries on from the track's last pose (it reads the camera back), so there is no jump here
	if playing == number then
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = fovBefore
	end
end

-- M3 on the victim's screen: the camera left behind at the edge where you went out, looking back up into the ring.
local function ringOutFilm(number: number, outPos: Vector3, knockerPos: Vector3?)
	local arena = ActiveArena.get()
	local ex, ez = RoundCinema.edgePoint(arena, outPos.X, outPos.Z)
	local ox, oz = RoundCinema.outward(
		arena,
		ex,
		ez,
		if knockerPos then knockerPos.X else nil,
		if knockerPos then knockerPos.Z else nil
	)
	local at = Vector3.new(ex, arena.CenterY + Cfg.standHeight, ez)
	local anchor = CFrame.lookAt(at, at + Vector3.new(ox, 0, oz))
	local camera = workspace.CurrentCamera
	local fovBefore = if camera then camera.FieldOfView else 70
	local unmuffle = muffleWorld()
	local undrain = drainColour()
	local ok, problem = pcall(playTrack, number, Cfg.ringOutTrack, anchor)
	unmuffle()
	undrain()
	if playing == number and camera then -- a newer film (the round's end) keeps the camera
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = fovBefore
	end
	if not ok then
		warn("ring-out film failed: " .. tostring(problem))
	end
end

-- A short word (the knocker's RING OUT, FINAL TWO): small, above the middle, in the HUD's type with no kit colour. Never takes the camera.
local function popWord(text: string, seconds: number)
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_RingOutWord"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 900
	local word = Instance.new("TextLabel")
	word.BackgroundTransparency = 1
	word.AnchorPoint = Vector2.new(0.5, 0.5)
	word.Position = UDim2.fromScale(0.5, 0.3)
	word.Size = UDim2.fromScale(0.3, 0.06)
	word.FontFace = Typography.face(Enum.FontWeight.Heavy)
	word.TextScaled = true
	word.Text = text
	word.TextColor3 = Color3.new(1, 1, 1)
	word.TextStrokeColor3 = Color3.new(0, 0, 0)
	word.TextStrokeTransparency = 0.2
	word.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Scale = 1.35
	scale.Parent = word
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	TweenService:Create(
		scale,
		TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = 1 }
	):Play()
	task.delay(seconds, function()
		local fade = TweenInfo.new(0.2)
		TweenService:Create(word, fade, { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
		task.wait(0.2)
		gui:Destroy()
	end)
end

local function onRingOut(
	_victim: any,
	_credited: any,
	cause: any,
	victimId: any,
	outPos: any,
	knockerPos: any,
	knockerId: any
)
	local me = Players.LocalPlayer.UserId
	if knockerId == me and victimId ~= me then
		task.spawn(popWord, "RING OUT", Cfg.ringOutWordSeconds)
	end
	if
		victimId ~= me
		or cause == "left"
		or typeof(outPos) ~= "Vector3"
		or not settingOn("cinematics")
	then
		return
	end
	playing += 1
	local number = playing
	task.spawn(
		ringOutFilm,
		number,
		outPos,
		if typeof(knockerPos) == "Vector3" then knockerPos else nil
	)
end

-- M2, the final two. Every screen: the word, a one-frame wash (with Flashes on), the final-two call, the duel's
-- warm light and the duel track. Spectators (anyone not one of the two) also get a 2 s keyed two-shot.
local finalTwoUndo: (() -> ())? = nil

local function endFinalTwo()
	local undo = finalTwoUndo
	finalTwoUndo = nil
	if undo then
		undo()
	end
end

local function startDuelMusic(): () -> ()
	local m = Cfg.finalTwo.duel
	local fade = TweenInfo.new(m.crossfade, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, sound in SoundService:GetChildren() do
		if sound:IsA("Sound") and string.sub(sound.Name, 1, 12) == "HT_MapMusic_" then
			TweenService:Create(sound, fade, { Volume = 0 }):Play() -- the map's theme crossfades out
		end
	end
	local duel = Instance.new("Sound")
	duel.Name = "HT_MapMusic_Duel" -- named like map music, so the round end's music drop takes it too
	duel.SoundId = `rbxassetid://{m.id}`
	duel.Looped = true
	duel.PlaybackRegionsEnabled = true
	duel.LoopRegion = NumberRange.new(0, m.loopEnd)
	duel.Volume = 0
	duel.Parent = SoundService
	duel:Play()
	TweenService:Create(duel, fade, { Volume = m.volume }):Play()
	return function()
		TweenService:Create(duel, TweenInfo.new(1), { Volume = 0 }):Play()
		task.delay(1, function()
			duel:Destroy()
		end)
	end
end

local function duelGrade(): () -> ()
	local cfg = Cfg.finalTwo
	local look = cfg.grades[ActiveArena.mapId() or ""] or cfg.grades.default
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "HT_FinalTwoGrade"
	grade.Parent = Lighting
	TweenService:Create(grade, TweenInfo.new(cfg.gradeIn, Enum.EasingStyle.Sine), {
		TintColor = look.tint,
		Contrast = look.contrast,
		Saturation = look.saturation,
	}):Play()
	return function()
		local out = TweenInfo.new(cfg.gradeOut)
		TweenService
			:Create(grade, out, { TintColor = Color3.new(1, 1, 1), Contrast = 0, Saturation = 0 })
			:Play()
		task.delay(cfg.gradeOut, function()
			grade:Destroy()
		end)
	end
end

local function wash()
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_Wash"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 950
	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundColor3 = Color3.new(1, 1, 1)
	frame.BackgroundTransparency = Cfg.finalTwo.washTransparency
	frame.BorderSizePixel = 0
	frame.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	RunService.RenderStepped:Wait() -- one frame
	RunService.RenderStepped:Wait()
	gui:Destroy()
end

-- The spectators' two-shot: anchored midway between the two, X along the line between them, the camera's side the
-- one facing out of the arena (the ring behind them).
local function twoShot(number: number, a: BasePart, b: BasePart)
	local cfg = Cfg.finalTwo
	local flat = Vector3.new(b.Position.X - a.Position.X, 0, b.Position.Z - a.Position.Z)
	local apart = flat.Magnitude
	if apart > cfg.farUpTo or apart < 1e-3 then
		return
	end
	local mid = (a.Position + b.Position) / 2
	local facing = Vector3.new(0, 1, 0):Cross(flat.Unit)
	local arena = ActiveArena.get()
	local outward = Vector3.new(mid.X - arena.CenterX, 0, mid.Z - arena.CenterZ)
	if outward.Magnitude > 1e-3 and facing:Dot(outward) < 0 then
		facing = -facing
	end
	local camera = workspace.CurrentCamera
	local fovBefore = if camera then camera.FieldOfView else 70
	local track = if apart <= cfg.nearUpTo then cfg.nearTrack else cfg.farTrack
	playTrack(number, track, CFrame.lookAt(mid, mid + facing))
	if playing == number and camera then
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = fovBefore
	end
end

local function finalTwo()
	endFinalTwo()
	local undoMusic = startDuelMusic()
	local undoGrade = if settingOn("cinematics") then duelGrade() else nil
	finalTwoUndo = function()
		undoMusic()
		if undoGrade then
			undoGrade()
		end
	end
	popWord("FINAL TWO", Cfg.finalTwo.wordSeconds)
	pcall(Sfx.play, Cfg.finalTwo.sound, nil, 0)
	if settingOn("flash") then
		task.spawn(wash)
	end
	local roots: { BasePart } = {}
	local mine = false
	for _, model in CollectionService:GetTagged("HT_Fighter") do
		local root = rootOf(model)
		if root then
			table.insert(roots, root)
			mine = mine or model == Players.LocalPlayer.Character
		end
	end
	if not mine and #roots == 2 and settingOn("cinematics") then
		playing += 1
		local number = playing
		local ok, problem = pcall(twoShot, number, roots[1], roots[2])
		if not ok then
			warn("final-two shot failed: " .. tostring(problem))
			RunService:UnbindFromRenderStep(BIND)
			local camera = workspace.CurrentCamera
			if camera then
				camera.CameraType = Enum.CameraType.Custom
			end
		end
	end
end

-- M9's duck: when your own fighter is launched (knocked back at AirRecovery.LaunchMinSpeed or faster),
-- the music dips about 3.5 dB and comes back over half a second, so the hit and the flight stay readable. It is an
-- EqualizerSoundEffect on each music track, so it never fights MapSounds' own fades of the Volume.
local function duckMusic()
	local d = Cfg.duck
	for _, sound in SoundService:GetChildren() do
		if sound:IsA("Sound") and string.sub(sound.Name, 1, 12) == "HT_MapMusic_" then
			local eq = sound:FindFirstChild("HT_Duck") :: EqualizerSoundEffect?
			if not eq then
				local made = Instance.new("EqualizerSoundEffect")
				made.Name = "HT_Duck"
				made.HighGain, made.MidGain, made.LowGain = 0, 0, 0
				made.Parent = sound
				eq = made
			end
			local down = TweenInfo.new(d.downSeconds)
			local all = { HighGain = d.db, MidGain = d.db, LowGain = d.db }
			TweenService:Create(eq :: EqualizerSoundEffect, down, all):Play()
			task.delay(d.downSeconds + d.holdSeconds, function()
				if eq and eq.Parent then
					local up =
						TweenInfo.new(d.upSeconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
					TweenService:Create(eq, up, { HighGain = 0, MidGain = 0, LowGain = 0 }):Play()
				end
			end)
		end
	end
end

-- M8a, the launched state: speed streaks while your own fighter flies. Each streak is its own thin needle (VFX
-- Studio no. 1921, one solid sharp spindle) born at a random angle in the screen's outer band, pointing at the centre, shooting outward and
-- fading within a quarter second; more of them the faster you fly. The middle of the screen stays clear.
-- (The first version stamped one ring texture over the screen; the owner: "it looks so cheaply made".)
type Streak = {
	label: ImageLabel,
	born: number,
	life: number,
	angle: number,
	r0: number,
	size: number,
	peak: number,
}
local streakGui: ScreenGui? = nil
local streakPool: { ImageLabel } = {}
local streaksLive: { Streak } = {}
local streakStrength = 0 -- 0..1, eased toward the target each frame
local streakOwed = 0 -- fractional streaks carried between frames
local streakRandom = Random.new()

local function streakScreen(): ScreenGui
	if streakGui and streakGui.Parent then
		return streakGui
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_LaunchStreaks"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 940
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	streakGui = gui
	streakPool = {}
	streaksLive = {}
	return gui
end

local function between(range: { number }): number
	return range[1] + (range[2] - range[1]) * streakRandom:NextNumber()
end

local function spawnStreak(gui: ScreenGui, now: number)
	local s = Cfg.streaks
	local label = table.remove(streakPool)
	if not label then
		local made = Instance.new("ImageLabel")
		made.BackgroundTransparency = 1
		made.AnchorPoint = Vector2.new(0.5, 0.5)
		made.Image = s.image
		made.ImageColor3 = Color3.new(1, 1, 1)
		made.Parent = gui
		label = made
	end
	local streak = label :: ImageLabel
	streak.Visible = true
	table.insert(streaksLive, {
		label = streak,
		born = now,
		life = between(s.life),
		angle = streakRandom:NextNumber() * 2 * math.pi,
		r0 = between(s.spawnRadius),
		size = between(s.length),
		peak = between(s.opacity) * streakStrength,
	})
end

local function stepStreaks(dt: number, target: number)
	local s = Cfg.streaks
	if target > streakStrength then
		streakStrength = math.min(target, streakStrength + dt / s.fadeIn)
	else
		streakStrength = math.max(target, streakStrength - dt / s.fadeOut)
	end
	if streakStrength <= 0 and #streaksLive == 0 then
		if streakGui then
			streakGui.Enabled = false
		end
		return
	end
	local gui = streakScreen()
	gui.Enabled = true
	local now = os.clock()
	if streakStrength > 0 then
		streakOwed += dt * (s.rate[1] + (s.rate[2] - s.rate[1]) * streakStrength)
		while streakOwed >= 1 and #streaksLive < s.most do
			streakOwed -= 1
			spawnStreak(gui, now)
		end
		streakOwed = math.min(streakOwed, 1)
	end
	local screen = gui.AbsoluteSize
	local half = Vector2.new(screen.X, screen.Y) / 2
	local reach = math.max(half.X, half.Y)
	for i = #streaksLive, 1, -1 do
		local streak = streaksLive[i]
		local age = (now - streak.born) / streak.life
		if age >= 1 then
			streak.label.Visible = false
			table.insert(streakPool, streak.label)
			table.remove(streaksLive, i)
		else
			-- out along its ray, fast then slowing (ease out); bright at once, then fading
			local out = 1 - (1 - age) * (1 - age)
			local r = streak.r0 + s.travel * out
			local dir = Vector2.new(math.cos(streak.angle), math.sin(streak.angle))
			local at = half + Vector2.new(dir.X * half.X, dir.Y * half.Y) * r
			local length = streak.size * reach * (1 + s.stretch * out)
			streak.label.Size = UDim2.fromOffset(length * s.thin, length) -- squeezed sideways: a crisper, thinner needle
			streak.label.Position = UDim2.fromOffset(at.X, at.Y)
			-- the needle is drawn upright: turn it to lie along the ray
			streak.label.Rotation = math.deg(math.atan2(dir.Y * half.Y, dir.X * half.X)) + 90
			local fade = if age < s.flash
				then age / s.flash
				else 1 - (age - s.flash) / (1 - s.flash)
			streak.label.ImageTransparency = 1 - streak.peak * fade
		end
	end
end

local function watchLaunches()
	-- the needle's image is fetched now, so the first launch of the session is not blank while it downloads (filmed)
	task.spawn(function()
		local probe = Instance.new("ImageLabel")
		probe.Image = Cfg.streaks.image
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ probe })
		end)
		probe:Destroy()
	end)
	local launchSpeed = GameConfig.AirRecovery.LaunchMinSpeed
	local wasLaunched = false
	-- the Music setting: the maps' themes all play through SoundService.HT_Music (MapSounds), silenced here
	local function applyMusic()
		local group = SoundService:FindFirstChild("HT_Music")
		if group and group:IsA("SoundGroup") then
			group.Volume = if settingOn("music") then 1 else 0
		end
	end
	task.spawn(function()
		pcall(function()
			Knit.GetController("MenuController").SettingChanged:Connect(applyMusic)
		end)
		SoundService.ChildAdded:Connect(applyMusic)
		applyMusic()
	end)
	-- the launch wind (M8a): one whole air-rush that starts with the launch, louder the harder it was, faded out on landing
	local wind: Sound? = nil
	local function windOff()
		local s = wind
		wind = nil
		if s then
			TweenService:Create(s, TweenInfo.new(Cfg.wind.fadeOut), { Volume = 0 }):Play()
			Debris:AddItem(s, Cfg.wind.fadeOut + 0.1)
		end
	end
	-- Launched = a knockback reached this body hard enough (AirRecovery.isLaunched's speed) and the body is still
	-- moving that fast. Knockback here is mostly an upright slide along the floor, so being airborne is not the test.
	local knocked = false
	local knockedAt = 0
	task.spawn(function()
		local remote = Net.client("Knockback")
		if remote then
			remote.OnClientEvent:Connect(function(velocity: Vector3)
				if
					typeof(velocity) == "Vector3"
					and Vector3.new(velocity.X, 0, velocity.Z).Magnitude >= launchSpeed
				then
					knocked = true
					knockedAt = os.clock()
				end
			end)
		end
	end)
	RunService.Heartbeat:Connect(function(dt: number)
		local character = Players.LocalPlayer.Character
		local root = rootOf(character)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local launched = false
		local flat = 0
		if root and humanoid and knocked then
			local v = root.AssemblyLinearVelocity
			flat = math.sqrt(v.X * v.X + v.Z * v.Z)
			-- a short grace for the push to reach the body; after it, the launch ends once it slows under the speed
			if flat < launchSpeed and os.clock() - knockedAt > Cfg.streaks.grace then
				knocked = false
			end
			launched = knocked
		end
		if launched and not wasLaunched then
			duckMusic()
			windOff()
			local w = Cfg.wind
			local share = math.clamp(
				(math.max(flat, launchSpeed) / launchSpeed - 1) / (Cfg.streaks.fullAt - 1),
				0,
				1
			)
			local s = Instance.new("Sound")
			s.Name = "HT_LaunchWind"
			s.SoundId = "rbxassetid://" .. tostring(w.id)
			s.Volume = w.volume[1] + (w.volume[2] - w.volume[1]) * share
			s.Parent = SoundService
			s:Play()
			Debris:AddItem(s, w.most)
			wind = s
		elseif wasLaunched and not launched then
			windOff()
		end
		wasLaunched = launched
		-- the streaks: weakest at the launch speed, full at Cfg.streaks.fullAt times it
		local s = Cfg.streaks
		local target = 0
		if launched and settingOn("effects") then
			local share =
				math.clamp((math.max(flat, launchSpeed) / launchSpeed - 1) / (s.fullAt - 1), 0, 1)
			target = (s.strength.min + (s.strength.max - s.strength.min) * share) / s.strength.max
		end
		local ok, problem = pcall(stepStreaks, dt, target)
		if not ok then
			warn("launch streaks failed: " .. tostring(problem))
		end
	end)
end

--- The world muffled for another cutscene (the finisher, plan M7a): returns the function that lifts it.
function CinematicController:MuffleWorld(): () -> ()
	return muffleWorld(true)
end

function CinematicController:KnitStart()
	watchLaunches()
	task.spawn(function()
		local state = ReplicatedStorage:WaitForChild("HT_RoundState", 30)
		if not state then
			return
		end
		local remote = state:WaitForChild("RingOut", 10)
		if remote and remote:IsA("RemoteEvent") then
			remote.OnClientEvent:Connect(onRingOut)
		end
		local lastAlive = state:GetAttribute("Alive")
		state:GetAttributeChangedSignal("Alive"):Connect(function()
			local alive = state:GetAttribute("Alive")
			local was = lastAlive
			lastAlive = alive
			if
				state:GetAttribute("Phase") == "Fighting"
				and alive == 2
				and typeof(was) == "number"
				and was > 2
				and not finalTwoUndo
			then
				task.spawn(finalTwo)
			end
		end)
		local function startOpening(at: Instance)
			local number = playing
			task.spawn(function()
				local ok, problem = pcall(openingFilm, number, at)
				if not ok then
					warn("opening film failed: " .. tostring(problem))
					RunService:UnbindFromRenderStep(BIND)
					local camera = workspace.CurrentCamera
					if camera then
						camera.CameraType = Enum.CameraType.Custom
					end
				end
			end)
		end
		if state:GetAttribute("Phase") == "Starting" then
			playing += 1
			startOpening(state) -- joined mid-opening
		end
		state:GetAttributeChangedSignal("Phase"):Connect(function()
			playing += 1 -- any phase change stops a film still running
			endFinalTwo() -- and the duel's light and music end with the fight
			if state:GetAttribute("Phase") == "Starting" then
				startOpening(state)
			end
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
