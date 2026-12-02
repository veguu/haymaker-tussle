--!strict
-- PunchClient - input, the predicted windup, playing everyone's punches, the HUD and the feel switch.
--
-- On a press the client runs the same Timeline rules locally. If they allow it, the windup plays AT ONCE and the
-- press goes to the server. The server's answer decides: a refusal rolls the windup back quietly; its "start"
-- re-bases the local timeline on the server's times. Everything else (hits, trades, cancels, knockback) only
-- happens when the server says so.
--
-- Keys (Studio): E/R feel-switch page, 1-4 pick an option on it · B bot mode · 0 bot punches on/off · T slide trail · [ ] bot offset -/+0.02 ·
-- H hazard cannon on/off · V hitbox drawing ·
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
local Drive = require(Shared:WaitForChild("Drive"))
local Momentum = require(Shared:WaitForChild("Momentum"))
local WallBounce = require(Shared:WaitForChild("WallBounce"))
local Speed = require(script:WaitForChild("Speed"))
local PunchWind = require(script:WaitForChild("PunchWind"))
local PunchHit = require(script:WaitForChild("PunchHit"))
local Air = require(Shared:WaitForChild("Air"))
local Moves = require(script:WaitForChild("Moves"))
-- Piece 4: the jump's hand-keyed clips on every character (it runs on its own once required).
local JumpAnims = require(script:WaitForChild("JumpAnims"))
local DashFx = require(script:WaitForChild("DashFx"))
local KickFx = require(script:WaitForChild("KickFx"))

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
-- Piece 4: the air kick runs on the same timeline with its own phases (Config.Kick). `moveKind` is the move the
-- timeline is running (or will throw next, when a press is buffered); mcfg() gives its numbers.
local kcfg = table.clone(Config.Kick)
local moveKind: "punch" | "kick" = "punch"
local function mcfg(): any
	return if moveKind == "kick" then kcfg else cfg
end

local function now(): number
	return Workspace:GetServerTimeNow()
end

-- The feel switch: the server holds every page's choice in the Workspace attribute "StudyChoices" (JSON);
-- every client writes the same options into its own Config, so running and slides use the same numbers.
local choices: { number } = Config.defaultChoices()
local function syncSettings()
	local text = Workspace:GetAttribute("StudyChoices")
	if typeof(text) == "string" then
		local ok, decoded = pcall(HttpService.JSONDecode, HttpService, text)
		if ok and typeof(decoded) == "table" then
			choices = decoded
		end
	end
	Config.apply(choices)
	cfg.Startup = Config.Punch.Startup
	cfg.TradeGrace = Config.Punch.TradeGrace
	cfg.CancelLockout = Config.Punch.CancelLockout
	for k, v in Config.Kick do
		if k ~= "Buffer" then
			(kcfg :: any)[k] = v
		end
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
-- The running driver (piece 2); declared here because the press decides punch or kick from its jump state.
local drive: Drive.Drive? = nil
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
	if not character then
		return
	end
	if moveKind == "kick" then
		-- Piece 4: the air kick's own clips (KickAir, then KickLand), not the jab.
		JumpAnims.kick(character)
		local p = pending[seqId]
		if p then
			p.strikeAt = at + kcfg.Startup
		end
		return
	end
	ClipPlayer.playAt(character, at, at + cfg.Startup, onOwnStrike(seqId))
end

-- Piece 4: the kick's lunge, when my own kick's active window starts (the owner's answer: "Lunge down").
local function lungeOwn()
	local d = drive
	if not d or d.released then
		return
	end
	local v = d.root.AssemblyLinearVelocity
	local frame = Air.kickFrame(kcfg, d.root.CFrame, v.X, v.Z)
	d:lunge(Air.lunge(kcfg, frame))
end

local function onOwnEvents(events: { Timeline.Event })
	for _, e in events do
		if e.kind == "start" then
			local p = pending[currentSeq]
			if p then
				p.playedAt = e.at
			end
			playOwn(e.at, currentSeq)
		elseif e.kind == "active" and moveKind == "kick" then
			lungeOwn()
		end
	end
end

local function press(plannedAt: number?)
	local character = myCharacter()
	if not character then
		return
	end
	local t = now()
	onOwnEvents(Timeline.advance(mcfg(), state, t))
	-- Piece 4 (User rule): left click in the air is the air kick; on the ground it stays the jab.
	local kind: "punch" | "kick" = if drive and drive.jump.airborne then "kick" else "punch"
	local result = Timeline.press(if kind == "kick" then kcfg else cfg :: any, state, t)
	if result ~= "refused" then
		moveKind = kind
	end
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
	PunchRequest:FireServer(seq, t, plannedAt or false, kind)
	if kind == "kick" then
		showFlash("KICK", Color3.fromRGB(150, 220, 255))
	end
end

RunService.Heartbeat:Connect(function()
	-- The buffer is judged when a press ARRIVES at the server, about half a round trip after it leaves here.
	-- The local schedule is the server's (re-based on its "start"), so the prediction's buffer is widened by that
	-- travel time, both for accepting a press and for throwing it. Without this, a press 0.06 s early on screen
	-- looked 0.11-0.18 s early here at 100-200 ms ping and was refused locally, never sent (measured 2026-11-23).
	cfg.Buffer = Config.Punch.Buffer + math.clamp(player:GetNetworkPing() / 2, 0, 0.15)
	kcfg.Buffer = cfg.Buffer
	onOwnEvents(Timeline.advance(mcfg(), state, now()))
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

-- Drawn by the ghost block further down (piece 2).
local drawGhost: (Model, number, number, number) -> ()

-- Server events --------------------------------------------------------------------------------------------------
-- Live windows, for drawing hitboxes: model -> { activeAt, activeEnd }
local windows: { [Model]: { activeAt: number, activeEnd: number, kind: string? } } = {}
-- kickfx-2: each attacker's last move kind, so a kick's landing doesn't play the punch's hit VFX (PunchHit).
local lastKind: { [Model]: string } = setmetatable({}, { __mode = "k" }) :: any

PunchEvent.OnClientEvent:Connect(function(kind: string, model: Model, ...)
	local mine = model == myCharacter()
	if kind == "start" then
		local _punchId, startAt, activeAt, activeEnd, seqId, buffered, kindOf = ...
		windows[model] = { activeAt = activeAt, activeEnd = activeEnd, kind = kindOf or "punch" }
		lastKind[model] = kindOf or "punch"
		if mine then
			-- Re-base the prediction on the server's schedule.
			state.startAt, state.activeAt, state.activeEnd = startAt, activeAt, activeEnd
			state.readyAt = activeEnd + mcfg().MissRecovery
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
		elseif kindOf == "kick" then
			hudState.last = model.Name .. " air kick"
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
		local target, _punchId, at, outcome, targetPhase, speedA, ax, az = ...
		if typeof(speedA) == "number" and typeof(ax) == "number" and typeof(az) == "number" then
			drawGhost(target, speedA, ax, az)
		end
		-- The hit VFX (PunchHit), at the target's torso, sending it away from the puncher.
		if typeof(target) == "Instance" and target:IsA("Model") and lastKind[model] == "kick" then
			-- kickfx-8: the kick's own hit burst (KickFx), sparks along the kicker -> target line.
			local torso = target:FindFirstChild("Torso")
				or target:FindFirstChild("HumanoidRootPart")
			local kicker = model:FindFirstChild("HumanoidRootPart")
			if torso and torso:IsA("BasePart") and kicker and kicker:IsA("BasePart") then
				KickFx.hit(torso.Position, torso.Position - kicker.Position)
			end
		elseif typeof(target) == "Instance" and target:IsA("Model") then
			local torso = target:FindFirstChild("Torso")
				or target:FindFirstChild("HumanoidRootPart")
			if torso and torso:IsA("BasePart") then
				local from = if typeof(ax) == "number" and typeof(az) == "number"
					then Vector3.new(ax, torso.Position.Y, az)
					else model:GetPivot().Position
				PunchHit.play(torso.Position, torso.Position - from, torso.Size.Y, torso)
			end
		end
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
			Timeline.land(mcfg(), state, at, outcome)
		end
	elseif kind == "bump" then
		local other, before, sliderAfter, otherAfter = ...
		showFlash(
			string.format("BUMP %.0f -> %.0f / %.0f", before, sliderAfter, otherAfter),
			Color3.fromRGB(255, 170, 60)
		)
		hudState.last = string.format(
			"bump: %s slid into %s at %.0f; %s %.0f, %s %.0f",
			model.Name,
			other.Name,
			before,
			model.Name,
			sliderAfter,
			other.Name,
			otherAfter
		)
	elseif kind == "cancel" then
		local _punchId, at, cause = ...
		ClipPlayer.stop(model)
		windows[model] = nil
		if mine then
			-- The cancel lockout (piece 2): no punch until at + CancelLockout; a press near its end buffers.
			state = Timeline.new()
			state.phase = "recovery"
			state.outcome = "cancelled"
			state.readyAt = at + (cfg.CancelLockout or 0)
			showFlash("WINDUP CANCELLED (" .. cause .. ")", Color3.fromRGB(255, 120, 60))
		end
		hudState.last = string.format("%s's windup cancelled by a %s", model.Name, cause)
	end
end)

-- Running (piece 2) -----------------------------------------------------------------------------------------------
-- The default controls are off: this script reads WASD / the left stick itself, makes it camera-relative (the
-- owner's pick, 2026-11-23), steps Momentum and hands it to Drive, which moves the body by physics only.
-- Space stays jump in the real game; the arc jump is piece 5, so it does nothing here.
local controls = nil
task.spawn(function()
	local ok, module = pcall(function()
		return require(
			player:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule") :: ModuleScript
		) :: any
	end)
	if ok and module then
		controls = module:GetControls()
		controls:Disable()
	end
end)

local function moveInput(): (number, number)
	-- Lag tests (piece 2): with the Workspace attribute "StudyAutoLap" set to my name, I run laps of radius 35
	-- round the middle (the same steering as the bot's lap mode), so a remote client can watch steady running.
	if Workspace:GetAttribute("StudyAutoLap") == player.Name then
		local character = player.Character
		-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			local pos = Vector3.new(root.Position.X, 0, root.Position.Z)
			local r = pos.Magnitude
			local radial = if r > 1e-3 then pos.Unit else Vector3.new(1, 0, 0)
			local tangent = Vector3.new(-radial.Z, 0, radial.X)
			local want = (tangent + radial * math.clamp((35 - r) / 8, -1, 1)).Unit
			return want.X, want.Z
		end
	end
	local fwd, side = 0, 0
	if UserInputService:GetFocusedTextBox() == nil then
		if UserInputService:IsKeyDown(Enum.KeyCode.W) then
			fwd += 1
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.S) then
			fwd -= 1
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.D) then
			side += 1
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.A) then
			side -= 1
		end
	end
	if
		fwd == 0
		and side == 0
		and UserInputService:GetGamepadConnected(Enum.UserInputType.Gamepad1)
	then
		for _, input in UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1) do
			if input.KeyCode == Enum.KeyCode.Thumbstick1 and input.Position.Magnitude > 0.15 then
				fwd, side = input.Position.Y, input.Position.X
			end
		end
	end
	local cam = Workspace.CurrentCamera.CFrame
	local f = Vector3.new(cam.LookVector.X, 0, cam.LookVector.Z)
	local r = Vector3.new(cam.RightVector.X, 0, cam.RightVector.Z)
	if f.Magnitude < 1e-3 or r.Magnitude < 1e-3 then
		return 0, 0
	end
	local v = f.Unit * fwd + r.Unit * side
	if v.Magnitude > 1 then
		v = v.Unit
	end
	return v.X, v.Z
end

-- (drive is declared with the predicted timeline, piece 4)

local function hooksFor(d: Drive.Drive): KnockBody.Hooks
	return {
		release = function()
			d:release()
		end,
		regain = function(vx: number, vz: number)
			d:regain(Config.Run :: any, vx, vz)
		end,
		platformStand = Config.Drive.Mode ~= "controller",
	}
end

local function setupDrive(character: Model)
	if drive then
		drive:destroy()
		drive = nil
	end
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	local root = character:WaitForChild("HumanoidRootPart", 10) :: BasePart?
	if not humanoid or not root then
		return
	end
	drive = Drive.new(humanoid, root)
	humanoid.Died:Connect(function()
		if drive and drive.humanoid == humanoid then
			drive:destroy()
			drive = nil
		end
	end)
end
if player.Character then
	task.spawn(setupDrive, player.Character)
end
player.CharacterAdded:Connect(setupDrive)

-- Before physics every frame, so the body moves the frame the key is pressed.
RunService.PreSimulation:Connect(function(dt: number)
	local d = drive
	if not d or not d.root.Parent then
		return
	end
	local ix, iz = moveInput()
	local ax, az = Speed.autoInput()
	if ax and az then
		ix, iz = ax, az
	end
	d:step(Config.Run :: any, Config.Drive :: any, ix, iz, dt, Speed.boosting())
end)

PunchWind.init(PunchEvent)
PunchHit.preload()

-- Piece 3: boost, speed camera, speed lines, the server hitbox drawing and the auto-run checks.
Speed.init({
	press = press,
	report = report,
	drive = function()
		return drive
	end,
	gui = gui,
})

-- Piece 4: the Q dash and the Space arc jump.
Moves.start({
	drive = function()
		return drive
	end,
	gui = gui,
	flash = showFlash,
	report = report,
	squat = function()
		local character = player.Character
		if character then
			JumpAnims.squat(character)
		end
	end,
	dashed = function()
		local character = player.Character
		if character then
			JumpAnims.dash(character)
			DashFx.burst(character)
		end
		-- Proposal ("Dash + punch" page): a dash may end a MISSED punch's recovery. The server does the same.
		if
			Config.Dash.CancelMissRecovery
			and state.phase == "recovery"
			and state.outcome == "miss"
		then
			state.phase = "idle"
			state.readyAt = now()
		end
	end,
})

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

-- Any knock on my body: from the server (a hit, a bump) or from a wall bounce here.
local function knockMe(vx: number, vy: number, vz: number)
	local character = myCharacter()
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not root then
		return
	end
	local camRight = Workspace.CurrentCamera.CFrame.RightVector
	steerSign = Knockback.screenSign(vx, vz, camRight.X, camRight.Z)
	local d = drive
	-- Piece 4 (proposal): knocked in the air, the body keeps its fall and the slide starts on landing.
	if d and d.jump.airborne then
		vy = root.AssemblyLinearVelocity.Y
	end
	KnockBody.apply(
		humanoid,
		root,
		Vector3.new(vx, vy, vz),
		Config.Knockback :: any,
		slideSteer,
		if d then hooksFor(d) else nil
	)
end

Knock.OnClientEvent:Connect(knockMe)

-- The scripted wall bounce (piece 2), for my own body: the owner found the physics bounce "not enough i just rapidly
-- bounce back slightly into the wall repeatedly". Running or sliding into a wall at MinImpact or more sends me off it
-- as a slide.
local wallCooldownUntil = 0
RunService.PreSimulation:Connect(function(dt: number)
	local d = drive
	local w = Config.Wall
	if not d or not d.root.Parent or not w.Scripted or os.clock() < wallCooldownUntil then
		return
	end
	local v = d.root.AssemblyLinearVelocity
	local nx, nz = WallBounce.ahead(d.root, v.X, v.Z, dt, w.Reach)
	if not nx or not nz then
		return
	end
	local ox, oz = WallBounce.reflect(w :: any, v.X, v.Z, nx, nz)
	if ox and oz then
		wallCooldownUntil = os.clock() + w.Cooldown
		knockMe(ox, 0, oz)
		showFlash(
			string.format(
				"WALL %.0f -> %.0f",
				Vector3.new(v.X, 0, v.Z).Magnitude,
				math.sqrt(ox * ox + oz * oz)
			),
			Color3.fromRGB(190, 140, 255)
		)
		report(
			string.format(
				"wall bounce: in %.1f (into the wall %.1f), out %.1f studs/s",
				Vector3.new(v.X, 0, v.Z).Magnitude,
				-(v.X * nx + v.Z * nz),
				math.sqrt(ox * ox + oz * oz)
			)
		)
	end
end)

player.CharacterAdded:Connect(function()
	state = Timeline.new()
end)

-- Ghost of the puncher's speed at the hit (piece 2): a see-through block where the puncher stood, an arrow toward
-- the target as long as the speed (0.3 studs per stud/s), and the number. Fades after 3 s.
local ghostFolder = Instance.new("Folder")
ghostFolder.Name = "StudyHitGhosts"
ghostFolder.Parent = Workspace
drawGhost = function(target: Model, speed: number, ax: number, az: number)
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local troot = target:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not troot then
		return
	end
	local from = Vector3.new(ax, 3, az)
	local to = Vector3.new(troot.Position.X, 3, troot.Position.Z)
	local dir = if (to - from).Magnitude > 0.1 then (to - from).Unit else Vector3.new(0, 0, -1)
	local ghost = Instance.new("Part")
	ghost.Anchored = true
	ghost.CanCollide = false
	ghost.CanQuery = false
	ghost.CanTouch = false
	ghost.Material = Enum.Material.Neon
	ghost.Color = Color3.fromRGB(120, 220, 255)
	ghost.Transparency = 0.6
	ghost.Size = Vector3.new(2, 5, 1)
	ghost.CFrame = CFrame.lookAt(from, from + dir)
	ghost.Parent = ghostFolder
	local len = math.max(speed * 0.3, 0.3)
	local arrow = ghost:Clone()
	arrow.Size = Vector3.new(0.3, 0.3, len)
	arrow.Transparency = 0.2
	arrow.CFrame = CFrame.lookAt(
		from + dir * (len / 2) + Vector3.new(0, 1.5, 0),
		from + dir * len + Vector3.new(0, 1.5, 0)
	)
	arrow.Parent = ghostFolder
	local board = Instance.new("BillboardGui")
	board.Size = UDim2.fromOffset(160, 30)
	board.StudsOffset = Vector3.new(0, 3.5, 0)
	board.AlwaysOnTop = true
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(1, 1)
	text.Font = Enum.Font.GothamBold
	text.TextSize = 20
	text.TextColor3 = Color3.fromRGB(150, 230, 255)
	text.TextStrokeTransparency = 0.3
	text.Text = string.format("%.1f st/s", speed)
	text.Parent = board
	board.Parent = ghost
	task.delay(3, function()
		ghost:Destroy()
		arrow:Destroy()
	end)
end

-- The puncher's recoil (piece 2): the server says push and damping; the running model does the rest.
local Recoil = net:WaitForChild("Recoil") :: RemoteEvent
Recoil.OnClientEvent:Connect(
	function(dx: number, dz: number, push: number, damp: number, seconds: number, curve: string)
		local d = drive
		if d then
			d:recoil(dx, dz, push, damp, seconds, curve :: any)
		end
	end
)

-- How I see OTHER players move (piece 2: rubber-banding at lag). Every rendered frame, each other player's root step
-- is compared with its recent direction: a "back-step" goes backwards more than 0.05 studs, a "jump" is more than
-- 2.5x the average step of the last 10 frames. Every 5 s while they moved, one line per other player is reported.
type View = {
	last: Vector3?,
	steps: { number },
	dirX: number,
	dirZ: number,
	frames: number,
	back: number,
	jumps: number,
	dist: number,
	maxStep: number,
}
local views: { [Player]: View } = {}
local viewStart = os.clock()
RunService.RenderStepped:Connect(function()
	for _, other in Players:GetPlayers() do
		if other == player then
			continue
		end
		local character = other.Character
		-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root then
			continue
		end
		local v = views[other]
		if not v then
			v = {
				last = nil,
				steps = {},
				dirX = 0,
				dirZ = 0,
				frames = 0,
				back = 0,
				jumps = 0,
				dist = 0,
				maxStep = 0,
			}
			views[other] = v
		end
		local p = Vector3.new(root.Position.X, 0, root.Position.Z)
		if v.last then
			local d = p - v.last
			local len = d.Magnitude
			if len > 0.01 then
				v.frames += 1
				v.dist += len
				v.maxStep = math.max(v.maxStep, len)
				if (d.X * v.dirX + d.Z * v.dirZ) < -0.05 then
					v.back += 1
				end
				local sum = 0
				for _, s in v.steps do
					sum += s
				end
				if #v.steps >= 10 and len > 2.5 * sum / #v.steps then
					v.jumps += 1
				end
				table.insert(v.steps, len)
				if #v.steps > 10 then
					table.remove(v.steps, 1)
				end
				-- Smoothed travel direction.
				v.dirX = v.dirX * 0.7 + d.X / len * 0.3
				v.dirZ = v.dirZ * 0.7 + d.Z / len * 0.3
			end
		end
		v.last = p
	end
	if os.clock() - viewStart >= 5 then
		local span = os.clock() - viewStart
		viewStart = os.clock()
		for other, v in views do
			if v.frames > 20 then
				report(
					string.format(
						"view of %s over %.1f s: %d moving frames, %d back-steps, %d jumps, biggest step %.2f, avg speed %.1f  ping %.0f ms  fps %.0f",
						other.Name,
						span,
						v.frames,
						v.back,
						v.jumps,
						v.maxStep,
						v.dist / span,
						player:GetNetworkPing() * 1000,
						fps
					)
				)
			end
			v.frames, v.back, v.jumps, v.dist, v.maxStep = 0, 0, 0, 0, 0
		end
	end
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
		if w.kind == "kick" then
			-- Piece 4: the kick's box, forward and down along the kick's line.
			local v = root.AssemblyLinearVelocity
			local kcf, ksize = Air.volume(kcfg, Air.kickFrame(kcfg, root.CFrame, v.X, v.Z))
			box.Size = ksize
			box.CFrame = kcf
		else
			local o = cfg.HitboxOffset
			local s = cfg.HitboxSize
			box.Size = Vector3.new(s.x, s.y, s.z)
			box.CFrame = root.CFrame * CFrame.new(o.x, o.y, o.z)
		end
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
-- E / R: next / previous page. 1-4: pick that option on the page shown. The server owns the choice.
local page = 1
local function pick(i: number)
	local p = Config.Pages[page]
	if p and p.options[i] then
		Tune:FireServer("choice", page, i)
	end
end
local keys: { [Enum.KeyCode]: () -> () } = {
	[Enum.KeyCode.One] = function()
		pick(1)
	end,
	[Enum.KeyCode.Two] = function()
		pick(2)
	end,
	[Enum.KeyCode.Three] = function()
		pick(3)
	end,
	[Enum.KeyCode.Four] = function()
		pick(4)
	end,
	[Enum.KeyCode.E] = function()
		page = page % #Config.Pages + 1
	end,
	[Enum.KeyCode.R] = function()
		page = (page - 2) % #Config.Pages + 1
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
	[Enum.KeyCode.N] = function()
		Tune:FireServer("botBoost")
		showFlash("bot boost toggled", Color3.fromRGB(120, 220, 255))
	end,
	[Enum.KeyCode.B] = function()
		Tune:FireServer("botMode")
	end,
	[Enum.KeyCode.G] = function()
		Tune:FireServer("bumpDemo")
	end,
	[Enum.KeyCode.H] = function()
		Tune:FireServer("hazardToggle")
	end,
	[Enum.KeyCode.T] = function()
		drawTrail = not drawTrail
	end,
	[Enum.KeyCode.V] = function()
		-- Piece 3: V draws the volume the SERVER tested (at the hit, or the closest approach of a miss), not this
		-- client's own view of the box.
		showFlash(
			if Speed.toggleBoxes() then "SERVER HITBOXES ON" else "hitboxes off",
			Color3.fromRGB(255, 255, 255)
		)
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
-- A big speed readout under the crosshair: the body's real flat speed (physics), and the model's target speed.
local speedLabel = Instance.new("TextLabel")
speedLabel.BackgroundTransparency = 1
speedLabel.TextColor3 = Color3.fromRGB(255, 255, 255)
speedLabel.TextStrokeTransparency = 0.3
speedLabel.Font = Enum.Font.GothamBlack
speedLabel.TextSize = 30
speedLabel.AnchorPoint = Vector2.new(0.5, 1)
speedLabel.Position = UDim2.new(0.5, 0, 1, -40)
speedLabel.Size = UDim2.fromOffset(400, 40)
speedLabel.Parent = gui
info.Size = UDim2.fromOffset(560, 250)

-- Stagger meters (piece 2): mine and the bot's, from the server's "StudyStagger" attribute, with the knockback
-- multiplier the next hit would get and a bar.
local function staggerLine(): string
	local parts = {}
	for _, model in { player.Character, Workspace:FindFirstChild("SparringBot") } do
		if model then
			local v = (model:GetAttribute("StudyStagger") :: number?) or 0
			local st = Config.Stagger
			local mult = 1 + (st.MaxMultiplier - 1) * math.clamp(v / math.max(st.Max, 1), 0, 1)
			local bars = math.round(math.clamp(v / math.max(st.Max, 1), 0, 1) * 10)
			table.insert(
				parts,
				string.format(
					"%s %s%s %.0f x%.2f",
					if model == player.Character then "me" else "bot",
					string.rep("#", bars),
					string.rep(".", 10 - bars),
					v,
					mult
				)
			)
		end
	end
	return "stagger: " .. table.concat(parts, "   ")
end

Workspace.AttributeChanged:Connect(syncSettings)
RunService.RenderStepped:Connect(function()
	local d = drive
	local real, model = 0, 0
	if d and d.root.Parent then
		local v = d.root.AssemblyLinearVelocity
		real = Vector3.new(v.X, 0, v.Z).Magnitude
		model = math.sqrt(d.lastVX * d.lastVX + d.lastVZ * d.lastVZ)
	end
	speedLabel.Text = string.format("%.1f studs/s", real)
	local p = Config.Pages[page]
	local lines = {
		string.format(
			"SPEED & HITBOX STUDY  %s   %.0f fps   ping %.0f ms",
			tostring(Workspace:GetAttribute("StudyBuild")),
			fps,
			player:GetNetworkPing() * 1000
		),
		string.format(
			"speed %.1f (model %.1f, top %.0f)  drive: %s%s",
			real,
			model,
			Config.Run.MaxSpeed * (if d then Momentum.topShare(d.state) else 1),
			Config.Drive.Mode,
			if d and d.released then "  [SLIDING]" else ""
		),
		string.format("[E/R] page %d/%d: %s", page, #Config.Pages, p.name),
	}
	for i, option in p.options do
		local chosen = (choices[page] or p.default) == i
		table.insert(
			lines,
			string.format("  %s[%d] %s", if chosen then ">" else " ", i, option.label)
		)
	end
	for _, line in
		{
			string.format(
				"[B] bot %s  [0] bot punches %s  [ ] offset %+.2f   [H] hazard %s",
				tostring(Workspace:GetAttribute("StudyBotMode")),
				if Workspace:GetAttribute("StudyBotOn") then "on" else "off",
				(Workspace:GetAttribute("StudyBotOffset") :: number?) or 0,
				if Workspace:GetAttribute("StudyHazardOn") then "on" else "off"
			),
			string.format(
				"punch: %s  %s   startup %.2f grace %.2f   steer %d   [T] trail %s",
				hudState.binding,
				state.phase,
				cfg.Startup,
				cfg.TradeGrace,
				Config.Knockback.SteerAccel,
				if drawTrail then "on" else "off"
			),
			staggerLine(),
			"last: " .. hudState.last,
			"own windup ahead of server start: "
				.. hudState.startDelay
				.. "   rollbacks "
				.. hudState.rollbacks,
			"other's windup I got to see:     " .. hudState.reaction,
			Speed.cameraLine(),
			string.format(
				"[V] your box (orange) + the server's tested box (red hit / grey miss)  [N] bot boost %s  [G] bump demo  [J][K][L] piece 1 tests",
				if Workspace:GetAttribute("StudyBotBoost") then "on" else "off"
			),
		}
	do
		table.insert(lines, line)
	end
	info.Text = table.concat(lines, "\n")
end)

print("[STUDY-C] PunchClient ready")
