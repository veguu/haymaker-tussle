--!strict
-- Speed - piece 3's client side: the held boost (Left Shift / gamepad L2), its HUD meter, the speed camera with
-- speed lines, the V drawing of the volume the SERVER tested, and the auto-run that the Studio checks drive.
--
-- Boost: Shift down asks the server ("BoostRequest" true), Shift up says false. The server owns the meter; this
-- client only boosts while the server's "StudyBoosting" attribute on my character is true, plus a short
-- prediction (PredictSeconds) right after the press so the boost starts the frame you press it. A refused or
-- emptied boost ends there; let go and press again.
--
-- Camera: layered on the default camera (vault: 56 Field Notes/Layering Camera Feedback on the Default Camera).
--   Camera - 1: put back the camera as the default camera left it (plus my follow yaw), so it never sees my offsets.
--   Camera + 1: ease the yaw behind the run (that part is kept), then pull back, drop and re-aim at the focus, and
--               REPLACE my FOV share (never +=), comparing with the value I last wrote.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")
local HttpService = game:GetService("HttpService")
local Shared = ReplicatedStorage:WaitForChild("Study")
local Config = require(Shared:WaitForChild("Config"))
local SpeedCam = require(Shared:WaitForChild("SpeedCam"))
local Momentum = require(Shared:WaitForChild("Momentum"))
local Hitbox = require(Shared:WaitForChild("Hitbox"))

local player = Players.LocalPlayer
local net = ReplicatedStorage:WaitForChild("StudyNet")
local BoostRequest = net:WaitForChild("BoostRequest") :: RemoteEvent
local PunchEvent = net:WaitForChild("PunchEvent") :: RemoteEvent
local PosReport = net:WaitForChild("PosReport") :: UnreliableRemoteEvent

local Speed = {}

export type Hooks = {
	press: (number?) -> (),
	report: (string) -> (),
	drive: () -> any,
	gui: ScreenGui,
}
local hooks: Hooks

local PredictSeconds = 0.3

local function myRoot(): BasePart?
	local character = player.Character
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked by every caller
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- Boost -------------------------------------------------------------------------------------------------------
local held = false
local pressedAt = -math.huge

local function isBoostKey(input: InputObject): boolean
	for _, name in Config.Boost.Keys do
		if input.KeyCode.Name == name then
			return true
		end
	end
	return false
end

function Speed.boosting(): boolean
	local character = player.Character
	if not held or not character then
		return false
	end
	if character:GetAttribute("StudyBoosting") == true then
		return true
	end
	-- The prediction: right after the press, if the meter the server last told me allows a start.
	local meter = (character:GetAttribute("StudyBoostMeter") :: number?) or 0
	return os.clock() - pressedAt < PredictSeconds
		and meter >= Config.Boost.MinStart
		and (Config.Run.BoostSpeed or 0) > 0
end

-- The HUD meter, above the speed readout.
local meterBack = Instance.new("Frame")
meterBack.Name = "BoostMeter"
meterBack.AnchorPoint = Vector2.new(0.5, 1)
meterBack.Position = UDim2.new(0.5, 0, 1, -86)
meterBack.Size = UDim2.fromOffset(320, 14)
meterBack.BackgroundColor3 = Color3.fromRGB(20, 20, 26)
meterBack.BackgroundTransparency = 0.3
meterBack.BorderSizePixel = 0
local meterFill = Instance.new("Frame")
meterFill.BorderSizePixel = 0
meterFill.Size = UDim2.fromScale(1, 1)
meterFill.BackgroundColor3 = Color3.fromRGB(80, 200, 255)
meterFill.Parent = meterBack
local minMark = Instance.new("Frame")
minMark.BorderSizePixel = 0
minMark.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
minMark.Size = UDim2.new(0, 2, 1, 4)
minMark.AnchorPoint = Vector2.new(0.5, 0.5)
minMark.Parent = meterBack
local meterText = Instance.new("TextLabel")
meterText.BackgroundTransparency = 1
meterText.Size = UDim2.new(1, 0, 0, 16)
meterText.Position = UDim2.fromOffset(0, -18)
meterText.Font = Enum.Font.GothamBold
meterText.TextSize = 14
meterText.TextColor3 = Color3.fromRGB(230, 240, 255)
meterText.TextStrokeTransparency = 0.4
meterText.Parent = meterBack

local function refreshMeter()
	meterBack.Visible = Config.Boost.Enabled == true
	if not meterBack.Visible then
		return
	end
	local character = player.Character
	local meter = character and (character:GetAttribute("StudyBoostMeter") :: number?) or 0
	local on = character and character:GetAttribute("StudyBoosting") == true
	local share = math.clamp(meter / math.max(Config.Boost.Max, 1), 0, 1)
	meterFill.Size = UDim2.fromScale(share, 1)
	meterFill.BackgroundColor3 = if on
		then Color3.fromRGB(120, 230, 255)
		elseif meter < Config.Boost.MinStart then Color3.fromRGB(110, 110, 120)
		else Color3.fromRGB(60, 140, 220)
	minMark.Position = UDim2.fromScale(Config.Boost.MinStart / math.max(Config.Boost.Max, 1), 0.5)
	meterText.Text = string.format(
		"BOOST [Shift / L2]  %.0f%s",
		meter,
		if on then "  ON" elseif held then "  (server said no)" else ""
	)
end

-- Speed lines (run screen effects, owner picks 2026-11-25: "5 and 8" from the library streak board,
-- data/run_fx_refs/speedline_board.jpg). Two library streak textures, both a thin white spindle drawn upright:
--   5  cyncxx FinalExplosion thin streak (18244649253)
--   8  Euphoric pack streak (8121601945), thinner and sharper
-- Laid round the screen's edge, each aimed out from the middle (the way you run, for a chase camera), and ANIMATED
-- (vault "Anime Screen Effects": static, evenly spaced, identical lines read as printed): every line runs its own
-- short cycle in which it appears near the edge, flies OUTWARD past it (like scenery rushing by) and fades. Each new
-- cycle moves it to the next angle in a golden-angle walk, so lines never repeat a spot or bunch up; lengths,
-- widths, cycle times and textures come from hand-set tables (uneven on purpose). Lines are plain white (owner,
-- not the pale tints). Strength (0-0.7 from SpeedCam) sets how many lines show, how long and how opaque they are.
local LINE_TEX = { "rbxassetid://18244649253", "rbxassetid://8121601945" }
local LINES = 24
local LINE_LEN = { 1, 0.7, 1.25, 0.85, 1.1, 0.6, 0.95, 1.35 } -- x the base length
-- v2 (owner on v1: "hard to see"): about twice as wide, 40% longer, nearly solid, and starting further in from the
-- edge (0.36 -> 0.3 of the screen's larger side) so more of each line crosses the picture before it leaves.
local LINE_WIDTH = { 14, 10, 18, 12, 16, 10 } -- pixels (the textures' spindle is thin inside its box)
local LINE_CYCLE = { 0.22, 0.3, 0.18, 0.26, 0.34, 0.2, 0.28 } -- seconds per pass
-- (A v3, longer lines placed against the screen edge, was tried and reverted by the owner, 2026-11-25.)
local LINE_BASE = 240 -- pixels long at full strength, x LINE_LEN
local LINE_TRAVEL = 0.12 -- how far each line flies out per pass, x the screen's larger side
local LINE_FROM = 0.3 -- where a pass starts: x the screen's larger side from the middle
-- v4 (owner: "the lines should be a little transparent"): 0.6-0.95 -> 0.45-0.7.
local LINE_OPACITY = { 0.45, 0.7 } -- most opaque at no strength / full strength
local GOLDEN = math.pi * (3 - math.sqrt(5))
local linesGui = Instance.new("Frame")
linesGui.Name = "SpeedLines"
linesGui.BackgroundTransparency = 1
linesGui.Size = UDim2.fromScale(1, 1)
type Line = { img: ImageLabel, pass: number, cycle: number, start: number, angle: number }
local lineList: { Line } = {}
for i = 1, LINES do
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Image = LINE_TEX[(i % #LINE_TEX) + 1]
	img.ImageColor3 = Color3.new(1, 1, 1) -- plain white (owner: "they should be white tho not multi colored")
	img.ScaleType = Enum.ScaleType.Stretch
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.ImageTransparency = 1
	img.Parent = linesGui
	local cycle = LINE_CYCLE[(i % #LINE_CYCLE) + 1]
	lineList[i] = {
		img = img,
		pass = 0,
		cycle = cycle,
		start = os.clock() - cycle * ((i * 0.37) % 1), -- staggered so passes don't sync
		angle = i * GOLDEN,
	}
end

local function drawLines(strength: number)
	local cam = Workspace.CurrentCamera
	local vp = cam.ViewportSize
	local cx, cy = vp.X / 2, vp.Y / 2
	local big = math.max(vp.X, vp.Y)
	local t = os.clock()
	local k = math.clamp(strength / 0.7, 0, 1) -- SpeedCam caps lines at 0.7
	local showing = math.floor(LINES * k + 0.5)
	for i, line in lineList do
		local img = line.img
		-- Advance this line's passes; each new pass walks it to a new angle.
		local p = (t - line.start) / line.cycle
		if p >= 1 then
			local passes = math.floor(p)
			line.start += passes * line.cycle
			line.pass += passes
			line.angle += passes * GOLDEN * 3.1
			p -= passes
		end
		if i > showing or k <= 0.01 then
			img.ImageTransparency = 1
			continue
		end
		local a = line.angle
		local len = LINE_BASE * LINE_LEN[((i + line.pass) % #LINE_LEN) + 1] * (0.5 + 0.5 * k)
		local r = big * (LINE_FROM + LINE_TRAVEL * p) + len / 2
		local dx, dy = math.cos(a), math.sin(a) * 0.62 -- squashed toward a wide screen's shape
		img.Size = UDim2.fromOffset(LINE_WIDTH[(i % #LINE_WIDTH) + 1], len)
		img.Position = UDim2.fromOffset(cx + dx * r, cy + dy * r)
		img.Rotation = math.deg(math.atan2(dy, dx)) + 90 -- the textures are upright: turn the long side outward
		-- Fade in fast, hold, fade out as it leaves.
		local fade = if p < 0.15 then p / 0.15 elseif p > 0.6 then (1 - p) / 0.4 else 1
		local opacity = LINE_OPACITY[1] + (LINE_OPACITY[2] - LINE_OPACITY[1]) * k
		img.ImageTransparency = 1 - math.clamp(fade * opacity, 0, 1)
	end
end

-- Speed camera ----------------------------------------------------------------------------------------------------
local camState = SpeedCam.new()
local written: CFrame? = nil -- the CFrame I wrote after the camera step
local clean: CFrame? = nil -- what the default camera left, plus my follow yaw (put back before its next step)
local lastYaw: number? = nil
local fovAdded, fovWritten = 0, nil :: number?
local camReadout = ""

local function yawOf(look: Vector3): number
	return math.atan2(-look.X, -look.Z)
end

local function same(a: CFrame, b: CFrame): boolean
	return (a.Position - b.Position).Magnitude < 1e-3 and a.LookVector:Dot(b.LookVector) > 1 - 1e-6
end

local function removeFov(cam: Camera)
	if fovAdded ~= 0 and fovWritten and math.abs(cam.FieldOfView - fovWritten) < 1e-3 then
		cam.FieldOfView -= fovAdded
	end
	fovAdded, fovWritten = 0, nil
end

local function beforeCamera()
	local cam = Workspace.CurrentCamera
	if cam and written and clean and same(cam.CFrame, written) then
		cam.CFrame = clean
	end
	written = nil
end

local function afterCamera(dt: number)
	local cam = Workspace.CurrentCamera
	local root = myRoot()
	local cc = Config.Camera :: any
	local speed = 0
	local runYaw = nil
	if root then
		local v = flat(root.AssemblyLinearVelocity)
		speed = v.Magnitude
		if speed > 5 then
			runYaw = yawOf(v.Unit)
		end
	end
	local boosting = Speed.boosting()
	local top = Config.Run.MaxSpeed
	local fov, back, drop, lines = SpeedCam.step(cc, camState, speed, top, boosting, dt)
	drawLines(if cc.Enabled then lines else 0)
	if not cam or cam.CameraType ~= Enum.CameraType.Custom or not root then
		if cam then
			removeFov(cam)
		end
		lastYaw, clean = nil, nil
		return
	end
	-- Follow: the default camera's yaw this frame vs what I left it last frame; a difference means the player
	-- turned it by hand.
	local moduleCF = cam.CFrame
	local camYaw = yawOf(moduleCF.LookVector)
	local turnedByHand = lastYaw ~= nil
		and math.abs(
				math.atan2(
					math.sin(camYaw - (lastYaw :: number)),
					math.cos(camYaw - (lastYaw :: number))
				)
			)
			> 0.002
	local share = SpeedCam.share(cc, speed, top)
	local newYaw = if runYaw
		then SpeedCam.followYaw(cc, camState, camYaw, runYaw, share, turnedByHand, dt)
		else SpeedCam.followYaw(cc, camState, camYaw, camYaw, 0, turnedByHand, dt)
	local focus = cam.Focus.Position
	local turn = newYaw - camYaw
	local base = if math.abs(turn) > 1e-7
		then CFrame.new(focus) * CFrame.Angles(0, turn, 0) * CFrame.new(-focus) * moduleCF
		else moduleCF
	clean = base
	lastYaw = newYaw
	if back > 0.01 or drop > 0.01 then
		-- Pull back FLAT, then drop: pulling back along a downward view lifted the camera about as much as the drop
		-- lowered it (measured: height over the root 4.7 -> 4.8 at top speed).
		local flatLook = flat(base.LookVector)
		flatLook = if flatLook.Magnitude > 1e-3 then flatLook.Unit else Vector3.zero
		local pos = base.Position - flatLook * back - Vector3.new(0, drop, 0)
		local aim = focus - Vector3.new(0, drop * 0.5, 0)
		written = CFrame.lookAt(pos, aim)
	else
		written = base
	end
	cam.CFrame = written :: CFrame
	-- FOV: replace my share.
	local baseFov = if fovWritten and math.abs(cam.FieldOfView - fovWritten) < 1e-3
		then cam.FieldOfView - fovAdded
		else cam.FieldOfView
	cam.FieldOfView = math.clamp(baseFov + fov, 1, 120)
	fovWritten = cam.FieldOfView
	fovAdded = cam.FieldOfView - baseFov
	local lag = player.Character and player.Character:GetAttribute("StudyLag")
	camReadout = (
		if lag
			then string.format("server sees me %d ms late (the box leads by that)   ", lag)
			else "server delay: measuring (run about)   "
	)
		.. string.format(
			"cam fov %.1f (+%.1f) back %.1f drop %.1f lines %.2f%s",
			cam.FieldOfView,
			fovAdded,
			back,
			drop,
			lines,
			if camState.pauseLeft > 0 then " (follow paused)" else ""
		)
end

function Speed.cameraLine(): string
	return camReadout
end

-- The tested volume (V) -------------------------------------------------------------------------------------------
local boxesOn = false
local boxFolder = Instance.new("Folder")
boxFolder.Name = "StudyTestedBoxes"
boxFolder.Parent = Workspace

function Speed.toggleBoxes(): boolean
	boxesOn = not boxesOn
	if not boxesOn then
		boxFolder:ClearAllChildren()
	end
	return boxesOn
end

local function drawTested(cf: CFrame, size: Vector3, tpos: Vector3, hit: boolean, outside: number)
	local box = Instance.new("Part")
	box.Anchored = true
	box.CanCollide = false
	box.CanQuery = false
	box.CanTouch = false
	box.CastShadow = false
	box.Material = Enum.Material.Neon
	box.Color = if hit then Color3.fromRGB(255, 50, 50) else Color3.fromRGB(200, 200, 210)
	box.Transparency = 0.65
	box.Size = size
	box.CFrame = cf
	box.Parent = boxFolder
	local dot = Instance.new("Part")
	dot.Shape = Enum.PartType.Ball
	dot.Anchored = true
	dot.CanCollide = false
	dot.CanQuery = false
	dot.CanTouch = false
	dot.Material = Enum.Material.Neon
	dot.Color = Color3.fromRGB(255, 220, 60)
	dot.Size = Vector3.new(0.8, 0.8, 0.8)
	dot.Position = tpos
	dot.Parent = boxFolder
	local tag = Instance.new("BillboardGui")
	tag.Size = UDim2.fromOffset(160, 30)
	tag.StudsOffset = Vector3.new(0, size.Y / 2 + 1, 0)
	tag.AlwaysOnTop = true
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.GothamBlack
	label.TextSize = 18
	label.TextStrokeTransparency = 0.3
	label.TextColor3 = box.Color
	label.Text = if hit then "SERVER: HIT" else string.format("SERVER: MISS +%.1f", outside)
	label.Parent = tag
	tag.Parent = box
	task.delay(1.5, function()
		box:Destroy()
		dot:Destroy()
	end)
end

-- Auto-run (Studio checks only) -----------------------------------------------------------------------------------
type AutoRun = {
	id: number,
	x: number,
	z: number,
	go: number,
	target: string?,
	pursue: boolean?,
	aimSide: number?,
	aimForward: number?,
	seconds: number,
	delay: boolean?,
}
local auto: AutoRun? = nil
local autoPressed = false
-- After an auto-run press: what MY screen shows during the window (my root and the target as drawn here), put
-- through the same box test as the server. "screenOutside" is the closest it came (0 or less = it touched).
local screenCheck: { from: number, to: number, best: number, ahead: number, side: number, id: number }? =
	nil
local targetTrack: { { t: number, p: Vector3 } } = {}
local delayOwn: { string } = {}
local delayBot: { string } = {}
local lastDelaySample = 0

local function targetModel(): Model?
	local a = auto
	if not a or not a.target then
		return nil
	end
	-- lihfolk-ignore: findfirstchild-chain -- a cast, not an index; callers nil-check
	return Workspace:FindFirstChild(a.target) :: Model?
end

-- The target as MY screen shows it: position and velocity (from its last 0.1 s on screen).
local function targetSeen(): (Vector3?, Vector3)
	local model = targetModel()
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return nil, Vector3.zero
	end
	local t = os.clock()
	table.insert(targetTrack, { t = t, p = root.Position })
	while #targetTrack > 2 and t - targetTrack[1].t > 0.1 do
		table.remove(targetTrack, 1)
	end
	local first = targetTrack[1]
	local dt = t - first.t
	local v = if dt > 1e-3 then flat(root.Position - first.p) / dt else Vector3.zero
	return root.Position, v
end

local function onAutoRun()
	local text = Workspace:GetAttribute("StudyAutoRun")
	if typeof(text) ~= "string" then
		auto = nil
		return
	end
	local ok, data = pcall(HttpService.JSONDecode, HttpService, text)
	if not ok or typeof(data) ~= "table" then
		auto = nil
		return
	end
	auto = data :: any
	autoPressed = false
	targetTrack = {}
	delayOwn, delayBot = {}, {}
	local character = player.Character
	local d = hooks.drive()
	if character and d then
		-- Test fixture placement (allowed by the User rule): put me at the start, facing +X, standing.
		character:PivotTo(
			CFrame.lookAt(Vector3.new(data.x, 3, data.z), Vector3.new(data.x + 10, 3, data.z))
		)
		d.root.AssemblyLinearVelocity = Vector3.zero
		d.state = Momentum.new(1, 0)
	end
end

--- The auto-run's input (world x, z), or nil when no auto-run is driving me.
function Speed.autoInput(): (number?, number?)
	local a = auto
	if not a then
		return nil, nil
	end
	local t = now()
	if t < a.go then
		return 0, 0
	end
	if t > a.go + a.seconds then
		return 0, 0
	end
	local root = myRoot()
	if a.pursue and root then
		local q, w = targetSeen()
		if q then
			local to = flat(q - root.Position)
			local mySpeed = math.max(flat(root.AssemblyLinearVelocity).Magnitude, 20)
			local tLead = math.clamp(to.Magnitude / mySpeed, 0, 1)
			local aim = flat(q + w * tLead - root.Position)
			if aim.Magnitude > 1e-3 then
				return aim.Unit.X, aim.Unit.Z
			end
		end
	end
	return 1, 0
end

-- Each frame of an auto-run: press when, on MY screen, the target will be at (aimForward, aimSide) mid-window.
local lastDt = 1 / 60
local function stepAuto(dt: number)
	lastDt = dt
	local a = auto
	local root = myRoot()
	if not a or not root then
		return
	end
	local t = now()
	if a.delay and t >= a.go and t <= a.go + a.seconds then
		local c = os.clock()
		if c - lastDelaySample >= 1 / 30 then
			lastDelaySample = c
			table.insert(delayOwn, string.format("%.4f:%.3f", c, root.Position.X))
			local botModel = Workspace:FindFirstChild("SparringBot")
			-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
			local botRoot = botModel and botModel:FindFirstChild("HumanoidRootPart") :: BasePart?
			if botRoot then
				table.insert(delayBot, string.format("%.4f:%.3f", c, botRoot.Position.X))
			end
			for _, pair in { { "own", delayOwn }, { "bot", delayBot } } do
				local list = pair[2] :: { string }
				if #list >= 16 then
					hooks.report("DELAY " .. pair[1] .. " " .. table.concat(list, " "))
					table.clear(list)
				end
			end
		end
	end
	local sc = screenCheck
	if sc and a.target then
		local model = targetModel()
		-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
		local troot = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if troot and t >= sc.from - 1 / 120 then
			local spd = flat(root.AssemblyLinearVelocity).Magnitude
			local extra = math.min(Config.Punch.SpeedReach * spd, Config.Punch.SpeedReachMax)
			local out = Hitbox.outside(Config.Punch :: any, root.CFrame, troot.Position, extra)
			if out < sc.best then
				local lp = root.CFrame:PointToObjectSpace(troot.Position)
				sc.best, sc.ahead, sc.side = out, -lp.Z, lp.X
			end
		end
		if t > sc.to then
			screenCheck = nil
			hooks.report(
				string.format(
					"AUTORUN %d my screen during the window: screenOutside %.2f (target %.1f ahead, %.1f side)",
					sc.id,
					sc.best,
					sc.ahead,
					sc.side
				)
			)
		end
	end
	if not a.target or autoPressed or t < a.go then
		return
	end
	local q, w = targetSeen()
	if not q then
		return
	end
	local v = flat(root.AssemblyLinearVelocity)
	local speed = v.Magnitude
	-- 0.75: pursuit turns slow the runner by the curve friction (0.9 never pressed on a crossing, build speed-9).
	if speed < Config.Run.MaxSpeed * 0.75 then
		return
	end
	local h = Config.Punch.Startup + Config.Punch.Active / 2
	local rel = flat((q + w * h) - (root.Position + v * h))
	local fwd = v.Unit
	local forward = rel:Dot(fwd)
	local side = math.abs(rel:Dot(Vector3.new(-fwd.Z, 0, fwd.X)))
	local aimF, aimS = a.aimForward or 3.5, a.aimSide or 0
	if math.abs(forward - aimF) < 1.5 and math.abs(side - aimS) < 1.5 then
		autoPressed = true
		hooks.press(nil)
		local sNow = now()
		screenCheck = {
			from = sNow + Config.Punch.Startup,
			to = sNow + Config.Punch.Startup + Config.Punch.Active,
			best = math.huge,
			ahead = 0,
			side = 0,
			id = a.id,
		}
		hooks.report(
			string.format(
				"AUTORUN %d pressed: on my screen the target will be %.1f ahead, %.1f to the side mid-window; speed %.1f, target %.1f; fps %.0f",
				a.id,
				forward,
				side,
				speed,
				w.Magnitude,
				1 / math.max(lastDt, 1e-3)
			)
		)
	end
end

-- My own box, locked to my front (piece 3, second round: the owner, the box "isnt locked to the front of the player
-- as it should be; it gets left behind when i run"). Drawn on V from my windup's start to the end of the throw, on my
-- own body as my screen shows it; the server's tested volume is drawn separately (red / grey) where it judged.
local ownWindow: { from: number, to: number }? = nil
local ownBox = Instance.new("Part")
ownBox.Name = "StudyOwnBox"
ownBox.Anchored = true
ownBox.CanCollide = false
ownBox.CanQuery = false
ownBox.CanTouch = false
ownBox.CastShadow = false
ownBox.Material = Enum.Material.ForceField
local function drawOwnBox()
	local w = ownWindow
	local root = myRoot()
	local t = now()
	if not boxesOn or not w or not root or t > w.to + 0.15 then
		ownBox.Parent = nil
		return
	end
	local spd = flat(root.AssemblyLinearVelocity).Magnitude
	local P = Config.Punch :: any
	local extra = if P.HitMode == "fixed" then math.min(P.SpeedReach * spd, P.SpeedReachMax) else 0
	local cf, size = Hitbox.volume(P, root.CFrame, extra)
	ownBox.Size = size
	ownBox.CFrame = cf
	local live = t >= w.from
	ownBox.Color = if live then Color3.fromRGB(255, 150, 40) else Color3.fromRGB(90, 160, 255)
	ownBox.Transparency = if live then 0.3 else 0.8
	ownBox.Parent = Workspace
end

local lastReport = 0
local function reportPosition()
	local root = myRoot()
	local c = os.clock()
	if root and c - lastReport >= 0.1 then
		lastReport = c
		PosReport:FireServer(now(), root.Position.X, root.Position.Z)
	end
end

function Speed.init(h: Hooks)
	hooks = h
	meterBack.Parent = h.gui
	linesGui.Parent = h.gui
	UserInputService.InputBegan:Connect(function(input: InputObject)
		if
			isBoostKey(input)
			and not held
			and UserInputService:GetFocusedTextBox() == nil
			and Config.Boost.Enabled
		then
			held = true
			pressedAt = os.clock()
			BoostRequest:FireServer(true)
		end
	end)
	UserInputService.InputEnded:Connect(function(input: InputObject)
		if isBoostKey(input) and held then
			held = false
			BoostRequest:FireServer(false)
		end
	end)
	RunService:BindToRenderStep(
		"StudySpeedCamUndo",
		Enum.RenderPriority.Camera.Value - 1,
		beforeCamera
	)
	RunService:BindToRenderStep("StudySpeedCam", Enum.RenderPriority.Camera.Value + 1, afterCamera)
	RunService.RenderStepped:Connect(refreshMeter)
	RunService.RenderStepped:Connect(drawOwnBox)
	RunService.Heartbeat:Connect(reportPosition)
	RunService.Heartbeat:Connect(stepAuto)
	Workspace:GetAttributeChangedSignal("StudyAutoRun"):Connect(onAutoRun)
	PunchEvent.OnClientEvent:Connect(function(kind: string, a: Model, b: any, ...)
		if kind == "start" and a == player.Character then
			local _startAt, activeAt, activeEnd = ...
			local _ = b
			ownWindow = { from = activeAt, to = activeEnd }
			return
		end
		if kind ~= "tested" or not boxesOn then
			return
		end
		local cf, size, tpos, hit, outside = ...
		drawTested(cf, size, tpos, hit, outside)
	end)
end

return Speed
