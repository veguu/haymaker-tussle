--!strict
-- PunchClient - input, the predicted windup, playing everyone's punches, the HUD and the feel switch.
--
-- On a press the client runs the same Timeline rules locally. If they allow it, the windup plays AT ONCE and the
-- press goes to the server. The server's answer decides: a refusal rolls the windup back quietly; its "start"
-- re-bases the local timeline on the server's times. Everything else (hits, trades, cancels, knockback) only
-- happens when the server says so.
--
-- Keys (Studio): 1/2/3 startup 0.12/0.16/0.22 · 4/5 trade grace 0.05/0.10 · 6/7/8 slide steering · T slide trail · [ ] bot offset -/+0.02 ·
-- 0 bot on/off · M bot rhythm/mirror · H hazard cannon on/off · V hitbox drawing ·
-- J trade test vs bot · K trade test, two players · L cancel test vs bot

local ContextActionService = game:GetService("ContextActionService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Study")
local Config = require(Shared:WaitForChild("Config"))
local Timeline = require(Shared:WaitForChild("Timeline"))
local ClipPlayer = require(script:WaitForChild("ClipPlayer"))
local Bindings = require(script:WaitForChild("Bindings"))
local KnockBody = require(Shared:WaitForChild("KnockBody"))
local Knockback = require(Shared:WaitForChild("Knockback"))

local net = ReplicatedStorage:WaitForChild("StudyNet")
local PunchRequest = net:WaitForChild("PunchRequest") :: RemoteEvent
local PunchReply = net:WaitForChild("PunchReply") :: RemoteEvent
local PunchEvent = net:WaitForChild("PunchEvent") :: RemoteEvent
local Knock = net:WaitForChild("Knock") :: RemoteEvent
local Tune = net:WaitForChild("Tune") :: RemoteEvent
local Report = net:WaitForChild("Report") :: RemoteEvent

-- A measurement line: printed here and sent to the server, which prints it tagged with this player, so a
-- two-client test reads from one Output.
local function report(text: string)
	print("[STUDY-C] " .. text)
	Report:FireServer(text)
end

local player = Players.LocalPlayer
local cfg = table.clone(Config.Punch)

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function syncSettings()
	local startup = Workspace:GetAttribute("StudyStartup")
	local grace = Workspace:GetAttribute("StudyTradeGrace")
	if typeof(startup) == "number" then
		cfg.Startup = startup
	end
	if typeof(grace) == "number" then
		cfg.TradeGrace = grace
	end
end
syncSettings()

-- Frame rate, printed with every timing measurement (runs under ~40 fps are noise).
local fps = 60
RunService.RenderStepped:Connect(function(dt)
	fps = fps * 0.95 + (1 / math.max(dt, 1e-3)) * 0.05
end)

-- HUD ----------------------------------------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "StudyHud"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
local info = Instance.new("TextLabel")
info.BackgroundTransparency = 0.35
info.BackgroundColor3 = Color3.fromRGB(20, 20, 24)
info.TextColor3 = Color3.fromRGB(235, 235, 235)
info.Font = Enum.Font.Code
info.TextSize = 14
info.TextXAlignment = Enum.TextXAlignment.Left
info.TextYAlignment = Enum.TextYAlignment.Top
info.Position = UDim2.fromOffset(12, 60)
info.Size = UDim2.fromOffset(470, 250)
info.Parent = gui
local padding = Instance.new("UIPadding")
padding.PaddingLeft = UDim.new(0, 8)
padding.PaddingTop = UDim.new(0, 6)
padding.Parent = info
local flash = Instance.new("TextLabel")
flash.BackgroundTransparency = 1
flash.TextColor3 = Color3.fromRGB(255, 230, 90)
flash.TextStrokeTransparency = 0.2
flash.Font = Enum.Font.GothamBlack
flash.TextSize = 42
flash.AnchorPoint = Vector2.new(0.5, 0.5)
flash.Position = UDim2.fromScale(0.5, 0.3)
flash.Size = UDim2.fromOffset(600, 60)
flash.Text = ""
flash.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")

local hudState = {
	binding = "",
	last = "-",
	startDelay = "-",
	strikeGap = "-",
	reaction = "-",
	rollbacks = 0,
}
local flashSeq = 0
local function showFlash(text: string, colour: Color3)
	flashSeq += 1
	local mine = flashSeq
	flash.Text = text
	flash.TextColor3 = colour
	task.delay(0.8, function()
		if flashSeq == mine then
			flash.Text = ""
		end
	end)
end

-- Predicted timeline -----------------------------------------------------------------------------------------
local state = Timeline.new()
local seq = 0
type Pending = { clickAt: number, playedAt: number?, strikeAt: number? }
local pending: { [number]: Pending } = {}
local currentSeq = 0 -- the press that started the punch on screen

local function myCharacter(): Model?
	return player.Character
end

local function onOwnStrike(seqId: number): (number) -> ()
	return function(t: number)
		local p = pending[seqId]
		if p then
			p.strikeAt = t
		end
	end
end

local function playOwn(at: number, seqId: number)
	local character = myCharacter()
	if character then
		ClipPlayer.playAt(character, at, at + cfg.Startup, onOwnStrike(seqId))
	end
end

local function press(plannedAt: number?)
	local character = myCharacter()
	if not character then
		return
	end
	local t = now()
	for _, e in Timeline.advance(cfg :: any, state, t) do
		if e.kind == "start" then
			playOwn(e.at, currentSeq)
		end
	end
	local result = Timeline.press(cfg :: any, state, t)
	if result == "refused" then
		-- Never sent: the server can't see it, so say so (a planned test press only, not every click).
		if plannedAt then
			report(
				string.format(
					"planned press refused LOCALLY (%s, ready in %.0f ms), never sent  fps %.0f",
					state.phase,
					(Timeline.readyAt(state) - t) * 1000,
					fps
				)
			)
		end
		return
	end
	seq += 1
	pending[seq] = { clickAt = t }
	if result == "started" then
		currentSeq = seq
		pending[seq].playedAt = t
		playOwn(t, seq)
	else
		currentSeq = seq -- it plays when the local timeline throws it
	end
	PunchRequest:FireServer(seq, t, plannedAt)
end

RunService.Heartbeat:Connect(function()
	-- The buffer is judged when a press ARRIVES at the server, about half a round trip after it leaves here.
	-- The local schedule is the server's (re-based on its "start"), so the prediction's buffer is widened by that
	-- travel time, both for accepting a press and for throwing it. Without this, a press 0.06 s early on screen
	-- looked 0.11-0.18 s early here at 100-200 ms ping and was refused locally, never sent (measured 2026-11-23).
	cfg.Buffer = Config.Punch.Buffer + math.clamp(player:GetNetworkPing() / 2, 0, 0.15)
	for _, e in Timeline.advance(cfg :: any, state, now()) do
		if e.kind == "start" then
			local p = pending[currentSeq]
			if p then
				p.playedAt = e.at
			end
			playOwn(e.at, currentSeq)
		end
	end
end)

PunchReply.OnClientEvent:Connect(function(seqId: number, result: string, _serverNow: number)
	if result == "refused" or result == "dropped" then
		-- The server said no: undo the predicted windup quietly.
		hudState.rollbacks += 1
		local character = myCharacter()
		if character and seqId == currentSeq then
			ClipPlayer.stop(character)
			state = Timeline.new()
		end
		report(string.format("rollback seq %d (%s)", seqId, result))
	end
end)

-- Server events --------------------------------------------------------------------------------------------------
-- Live windows, for drawing hitboxes: model -> { activeAt, activeEnd }
local windows: { [Model]: { activeAt: number, activeEnd: number } } = {}

PunchEvent.OnClientEvent:Connect(function(kind: string, model: Model, ...)
	local mine = model == myCharacter()
	if kind == "start" then
		local _punchId, startAt, activeAt, activeEnd, seqId, buffered = ...
		windows[model] = { activeAt = activeAt, activeEnd = activeEnd }
		if mine then
			-- Re-base the prediction on the server's schedule.
			state.startAt, state.activeAt, state.activeEnd = startAt, activeAt, activeEnd
			state.readyAt = activeEnd + cfg.MissRecovery
			local p = pending[if seqId ~= 0 then seqId else currentSeq]
			if buffered and p and not p.playedAt then
				-- The server threw a buffered press the prediction didn't: show it now, timed to the server.
				p.playedAt = now()
				playOwn(startAt, currentSeq)
				report(
					"buffered punch shown late, from the server's start (the prediction missed it)"
				)
			end
			if p and p.playedAt then
				hudState.startDelay = string.format("%.0f ms", (startAt - p.playedAt) * 1000)
				report(
					string.format(
						"own windup shown %.0f ms before the server's startup began%s  fps %.0f",
						(startAt - p.playedAt) * 1000,
						if buffered then " (buffered)" else "",
						fps
					)
				)
			end
		else
			local shown = ClipPlayer.playAt(model, startAt, activeAt, nil)
			hudState.reaction = string.format("%.0f ms", shown * 1000)
			report(
				string.format(
					"saw %s's windup with %.0f ms left before its throw  fps %.0f",
					model.Name,
					shown * 1000,
					fps
				)
			)
		end
	elseif kind == "active" then
		local _punchId, at = ...
		if mine then
			local p = pending[currentSeq]
			if p and p.strikeAt then
				hudState.strikeGap = string.format("%+.0f ms", (at - p.strikeAt) * 1000)
				report(
					string.format(
						"own fist struck on screen %.0f ms before the server's throw began  fps %.0f",
						(at - p.strikeAt) * 1000,
						fps
					)
				)
			end
		end
	elseif kind == "land" then
		local target, _punchId, at, outcome, targetPhase = ...
		local me = myCharacter()
		if outcome == "trade" then
			showFlash("TRADE", Color3.fromRGB(255, 200, 60))
		elseif target == me then
			showFlash("HIT BY " .. model.Name, Color3.fromRGB(255, 90, 90))
		elseif mine then
			showFlash("HIT", Color3.fromRGB(120, 255, 140))
		end
		hudState.last = string.format(
			"%s %s -> %s (target was %s)",
			outcome,
			model.Name,
			target.Name,
			targetPhase
		)
		if mine or (outcome == "trade" and target == me) then
			Timeline.land(cfg :: any, state, at, outcome)
		end
	elseif kind == "cancel" then
		local _punchId, at, cause = ...
		ClipPlayer.stop(model)
		windows[model] = nil
		if mine then
			state = Timeline.new()
			state.readyAt = at
			showFlash("WINDUP CANCELLED (" .. cause .. ")", Color3.fromRGB(255, 120, 60))
		end
		hudState.last = string.format("%s's windup cancelled by a %s", model.Name, cause)
	end
end)

-- Slide steering: A/D (or the gamepad stick's left-right) push fully SIDEWAYS to the slide, toward the screen's
-- left or right (the owner, 2026-11-23: first "relative to the slide", then "pressing a makes u go right while d
-- makes u go left": you usually slide back toward the camera, which mirrors the slide's own left and right).
-- W and S do nothing while sliding. `steerSign` is fixed when each slide starts, so it never flips mid-slide.
local steerSign = 1
local function keysSide(): number
	local side = 0
	if UserInputService:IsKeyDown(Enum.KeyCode.D) then
		side += 1
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.A) then
		side -= 1
	end
	if side == 0 and UserInputService:GetGamepadConnected(Enum.UserInputType.Gamepad1) then
		for _, input in UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1) do
			if input.KeyCode == Enum.KeyCode.Thumbstick1 and math.abs(input.Position.X) > 0.2 then
				side = input.Position.X
			end
		end
	end
	return side
end

-- -1 (curve toward the slide's left) to +1 (its right), already matched to the screen.
local function slideSteer(): number
	return keysSide() * steerSign
end

Knock.OnClientEvent:Connect(function(vx: number, vy: number, vz: number)
	local character = myCharacter()
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not root then
		return
	end
	local camRight = Workspace.CurrentCamera.CFrame.RightVector
	steerSign = Knockback.screenSign(vx, vz, camRight.X, camRight.Z)
	KnockBody.apply(humanoid, root, Vector3.new(vx, vy, vz), Config.Knockback :: any, slideSteer)
end)

player.CharacterAdded:Connect(function()
	state = Timeline.new()
end)

-- Hitbox drawing (V) -----------------------------------------------------------------------------------------------
-- Slide trail (T): dots on the floor along your own slide, orange where you were steering, white where not,
-- so a curve is easy to see. Client-only; each dot fades after 4 s.
local drawTrail = true
local lastDot = 0
local trailFolder = Instance.new("Folder")
trailFolder.Name = "StudySlideTrail"
trailFolder.Parent = Workspace
RunService.Heartbeat:Connect(function()
	local character = myCharacter()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked in the if below
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not drawTrail or not root or not humanoid or not KnockBody.sliding(root) then
		return
	end
	local t = os.clock()
	if t - lastDot < 0.025 then
		return
	end
	lastDot = t
	local dot = Instance.new("Part")
	dot.Anchored = true
	dot.CanCollide = false
	dot.CanQuery = false
	dot.CanTouch = false
	dot.Material = Enum.Material.Neon
	dot.Size = Vector3.new(0.5, 0.05, 0.5)
	dot.Color = if math.abs(slideSteer()) > 0.1
		then Color3.fromRGB(255, 150, 40)
		else Color3.fromRGB(240, 240, 240)
	dot.CFrame = CFrame.new(root.Position.X, 0.05, root.Position.Z)
	dot.Parent = trailFolder
	task.delay(4, function()
		dot:Destroy()
	end)
end)

local drawBoxes = false
local boxes: { [Model]: BasePart } = {}
RunService.RenderStepped:Connect(function()
	if not drawBoxes then
		return
	end
	local t = now()
	for model, w in windows do
		-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
		local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or not model.Parent then
			continue
		end
		local box = boxes[model]
		if not box then
			box = Instance.new("Part")
			box.Anchored = true
			box.CanCollide = false
			box.CanQuery = false
			box.CanTouch = false
			box.Material = Enum.Material.ForceField
			local s = cfg.HitboxSize
			box.Size = Vector3.new(s.x, s.y, s.z)
			box.Parent = Workspace
			boxes[model] = box
		end
		local o = cfg.HitboxOffset
		box.CFrame = root.CFrame * CFrame.new(o.x, o.y, o.z)
		local live = t >= w.activeAt and t <= w.activeEnd
		box.Color = if live then Color3.fromRGB(255, 40, 40) else Color3.fromRGB(90, 160, 255)
		box.Transparency = if live then 0.2 else 0.85
		if t > w.activeEnd + 0.4 then
			windows[model] = nil
			box:Destroy()
			boxes[model] = nil
		end
	end
end)

-- Experiment plans: press at the server times the plan gives this player -------------------------------------
local planPresses: { number } = {}
Workspace:GetAttributeChangedSignal("StudyPlan"):Connect(function()
	planPresses = {}
	local text = Workspace:GetAttribute("StudyPlan")
	if typeof(text) ~= "string" then
		return
	end
	local ok, plan = pcall(HttpService.JSONDecode, HttpService, text)
	if not ok then
		return
	end
	for _, p in plan.presses do
		if p.user == player.UserId then
			table.insert(planPresses, p.at)
		end
	end
	table.sort(planPresses)
	report(string.format("plan: %d presses for me", #planPresses))
end)
RunService.Heartbeat:Connect(function()
	local t = now()
	while planPresses[1] and t >= planPresses[1] do
		local at = table.remove(planPresses, 1) :: number
		press(at)
	end
end)

-- Feel switch and test keys -------------------------------------------------------------------------------------
local keys: { [Enum.KeyCode]: () -> () } = {
	[Enum.KeyCode.One] = function()
		Tune:FireServer("startup", 1)
	end,
	[Enum.KeyCode.Two] = function()
		Tune:FireServer("startup", 2)
	end,
	[Enum.KeyCode.Three] = function()
		Tune:FireServer("startup", 3)
	end,
	[Enum.KeyCode.Four] = function()
		Tune:FireServer("grace", 1)
	end,
	[Enum.KeyCode.Five] = function()
		Tune:FireServer("grace", 2)
	end,
	[Enum.KeyCode.LeftBracket] = function()
		Tune:FireServer("botOffset", -Config.Bot.OffsetStep)
	end,
	[Enum.KeyCode.RightBracket] = function()
		Tune:FireServer("botOffset", Config.Bot.OffsetStep)
	end,
	[Enum.KeyCode.Zero] = function()
		Tune:FireServer("botToggle")
	end,
	[Enum.KeyCode.M] = function()
		Tune:FireServer("botMode")
	end,
	[Enum.KeyCode.H] = function()
		Tune:FireServer("hazardToggle")
	end,
	-- Steering strength while sliding. Client-only: only the owning client steers its own slide.
	[Enum.KeyCode.Six] = function()
		Config.Knockback.SteerAccel = Config.Presets.Steer[1]
	end,
	[Enum.KeyCode.Seven] = function()
		Config.Knockback.SteerAccel = Config.Presets.Steer[2]
	end,
	[Enum.KeyCode.Eight] = function()
		Config.Knockback.SteerAccel = Config.Presets.Steer[3]
	end,
	[Enum.KeyCode.T] = function()
		drawTrail = not drawTrail
	end,
	[Enum.KeyCode.V] = function()
		drawBoxes = not drawBoxes
		if not drawBoxes then
			for model, box in boxes do
				box:Destroy()
				boxes[model] = nil
			end
		end
	end,
	[Enum.KeyCode.J] = function()
		Tune:FireServer(
			"experiment",
			HttpService:JSONEncode({
				kind = "trade",
				vsBot = true,
				reps = 2,
				offsets = { -0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12 },
			})
		)
	end,
	[Enum.KeyCode.K] = function()
		Tune:FireServer(
			"experiment",
			HttpService:JSONEncode({
				kind = "trade",
				vsBot = false,
				reps = 2,
				offsets = { -0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12 },
			})
		)
	end,
	[Enum.KeyCode.L] = function()
		Tune:FireServer(
			"experiment",
			HttpService:JSONEncode({ kind = "cancel", vsBot = true, reps = 2 })
		)
	end,
}
ContextActionService:BindAction(
	"StudyKeys",
	function(_, inputState, input)
		if inputState == Enum.UserInputState.Begin then
			local fn = keys[input.KeyCode]
			if fn then
				fn()
			end
		end
		return Enum.ContextActionResult.Pass
	end,
	false,
	table.unpack((function()
		local list = {}
		for key in keys do
			table.insert(list, key)
		end
		return list
	end)())
)

Bindings.start(Config.Binding.Punch, function()
	press(nil)
end, function(names)
	hudState.binding = names
end)

-- HUD refresh -------------------------------------------------------------------------------------------------------
Workspace.AttributeChanged:Connect(syncSettings)
RunService.RenderStepped:Connect(function()
	local offset = Workspace:GetAttribute("StudyBotOffset") :: number?
	info.Text = table.concat({
		string.format(
			"PUNCH STUDY  %s   %.0f fps",
			tostring(Workspace:GetAttribute("StudyBuild")),
			fps
		),
		string.format("punch: %s", hudState.binding),
		string.format(
			"[1/2/3] startup  %.2f s     [4/5] trade grace  %.2f s",
			cfg.Startup,
			cfg.TradeGrace
		),
		string.format(
			"[0] bot %s  [M] %s  [ ] offset %+.2f s   [H] hazard %s",
			if Workspace:GetAttribute("StudyBotOn") then "on" else "off",
			tostring(Workspace:GetAttribute("StudyBotMode")),
			offset or 0,
			if Workspace:GetAttribute("StudyHazardOn") then "on" else "off"
		),
		string.format(
			"[6/7/8] slide steering %d   [T] slide trail %s",
			Config.Knockback.SteerAccel,
			if drawTrail then "on" else "off"
		),
		string.format("me: %s   ping %.0f ms", state.phase, player:GetNetworkPing() * 1000),
		"last: " .. hudState.last,
		"own windup ahead of server start: " .. hudState.startDelay,
		"own fist ahead of server throw:  " .. hudState.strikeGap,
		"other's windup I got to see:     " .. hudState.reaction,
		string.format("rollbacks: %d", hudState.rollbacks),
		"[V] hitboxes  [J] trade test vs bot  [K] 2 players  [L] cancel test",
	}, "\n")
end)

print("[STUDY-C] PunchClient ready")
