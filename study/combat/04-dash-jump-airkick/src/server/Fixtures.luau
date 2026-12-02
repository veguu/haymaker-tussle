--!strict
-- Fixtures - the study's test pieces: the arena, the sparring bot, the hazard cannon and the timed experiments.
--
-- Sparring bot: a server-owned R6 body. "rhythm" mode presses every Bot.Period at Bot.Offset (server clock);
-- "mirror" mode presses Bot.Offset after each player press reaches the server (offset >= 0 only).
-- Hazard: a block thrown at the nearest fighter. It is not a punch, so it cancels a windup with no grace.
-- Experiments: the server places two fighters face to face, then publishes a plan of press times (server clock)
-- in the Workspace attribute "StudyPlan". Each client presses at its own times through its normal press path,
-- so lag applies exactly as in play. Each row's outcome is printed as a [STUDY-ROW] JSON line.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("Config"))
local KnockBody = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("KnockBody"))
local Drive = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("Drive"))
local Momentum = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("Momentum"))
local Hitbox = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("Hitbox"))
local WallBounce = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("WallBounce"))

local Fixtures = {}
Fixtures.botMode = "stand" :: string

type Hooks = {
	addFighter: (Model, Player?) -> (),
	fighters: { [Model]: any },
	press: (any, number, number) -> any,
	hazardHit: (any, number, Vector3) -> (),
	now: () -> number,
	publish: () -> (),
	-- piece 2
	knock: (any, number, number, number, any?) -> (),
	punchKnock: (any, any, number, number, number, number, number) -> (number, number),
	-- piece 3
	boostRequest: (any, boolean, number) -> string,
}
local hooks: Hooks

local bot: Model? = nil
local experimentRunning = false
-- Piece 2: every server-simulated body (the bot and test dummies) has a Drive; dummies have an input function.
local drives: { [Model]: any } = {}
local dummyInput: { [Model]: (BasePart) -> (Vector3, boolean) } = {}
-- When set, the flee bot runs from this body instead of the nearest player (the combo test's chaser).
local fleeFrom: BasePart? = nil
local wallCooldown: { [Model]: number } = {}
-- When set (the combo test), the bot runs this mode even while an experiment is running.
local botModeOverride: string? = nil

-- Arena ------------------------------------------------------------------------------------------------------
-- Piece 2: a raised round arena with open edges over a void (falling below Arena.KillY is a ring-out), one wall
-- block for wall bounces, rings every 10 studs so distances read in captures, and a big flat RunTrack far away
-- for the automated running tests.
local function flatPart(
	name: string,
	size: Vector3,
	cf: CFrame,
	color: Color3,
	parent: Instance
): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Material = Enum.Material.SmoothPlastic
	p.Color = color
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function buildArena()
	local old = Workspace:FindFirstChild("StudyArena")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "StudyArena"
	local a = Config.Arena
	-- A cylinder's axis is X: turned upright, top face at y = 0.
	local upright = CFrame.Angles(0, 0, math.rad(90))
	local floor = flatPart(
		"Floor",
		Vector3.new(a.Height, a.Radius * 2, a.Radius * 2),
		CFrame.new(0, -a.Height / 2, 0) * upright,
		Color3.fromRGB(150, 150, 150),
		folder
	)
	floor.Shape = Enum.PartType.Cylinder
	-- Rings every 10 studs: a darker disc with a floor-coloured disc just inside it. Bigger rings sit LOWER, or they
	-- cover the smaller ones (first build: only the outer ring showed).
	for r = 10, a.Radius - 5, 10 do
		local ring = flatPart(
			"Ring" .. r,
			Vector3.new(0.02, r * 2, r * 2),
			CFrame.new(0, 0.1 - r * 0.001, 0) * upright,
			Color3.fromRGB(110, 110, 110),
			folder
		)
		ring.Shape = Enum.PartType.Cylinder
		ring.CanCollide = false
		ring.CanQuery = false
		ring.CastShadow = false
		local inner = flatPart(
			"RingInner" .. r,
			Vector3.new(0.02, r * 2 - 0.5, r * 2 - 0.5),
			CFrame.new(0, 0.1005 - r * 0.001, 0) * upright,
			floor.Color,
			folder
		)
		inner.Shape = Enum.PartType.Cylinder
		inner.CanCollide = false
		inner.CanQuery = false
		inner.CastShadow = false
	end
	-- The edge, drawn as a bright band so ring-outs read.
	local edge = flatPart(
		"EdgeBand",
		Vector3.new(a.Height + 0.1, a.Radius * 2 + 0.3, a.Radius * 2 + 0.3),
		CFrame.new(0, -a.Height / 2 - 0.06, 0) * upright,
		Color3.fromRGB(230, 170, 40),
		folder
	)
	edge.Shape = Enum.PartType.Cylinder
	edge.CanCollide = false
	edge.CanQuery = false
	-- A wall block on the +X side for wall bounces (stage B sets its bounce).
	local wall = flatPart(
		"Wall",
		Vector3.new(2, 8, 24),
		CFrame.new(a.Radius - 16, 4, 0),
		Color3.fromRGB(120, 90, 160),
		folder
	)
	wall:SetAttribute("StudyWall", true)
	game:GetService("CollectionService"):AddTag(wall, "StudyWall")
	local spawn = Instance.new("SpawnLocation")
	spawn.Anchored = true
	spawn.Size = Vector3.new(6, 0.2, 6)
	spawn.Position = Vector3.new(0, 0.1, 12)
	spawn.Transparency = 0.5
	spawn.CanCollide = false
	spawn.Neutral = true
	spawn.Parent = folder
	local h = Config.Hazard
	local cannon = flatPart(
		"HazardCannon",
		Vector3.new(3, 3, 3),
		CFrame.new(h.Cannon.x, h.Cannon.y, h.Cannon.z),
		Color3.fromRGB(200, 120, 40),
		folder
	)
	cannon.CanCollide = false
	-- The run track: flat, lines every 10 studs along X.
	local rt = a.RunTrack
	flatPart(
		"RunTrack",
		Vector3.new(rt.size, 2, rt.size),
		CFrame.new(rt.x, -1, rt.z),
		Color3.fromRGB(140, 150, 140),
		folder
	)
	for i = -rt.size / 2 + 10, rt.size / 2 - 10, 10 do
		local line = flatPart(
			"Line",
			Vector3.new(0.15, 0.02, rt.size),
			CFrame.new(rt.x + i, 0.01, rt.z),
			Color3.fromRGB(110, 120, 110),
			folder
		)
		line.CanCollide = false
		line.CanQuery = false
	end
	folder.Parent = Workspace
end

-- Bot ----------------------------------------------------------------------------------------------------------
-- Piece 2: the bot runs on the same Momentum model and Drive as players (server-owned, so no lag).
local botDrive: any = nil
-- When a test drives the bot, this replaces its mode's input.
local testInput: Vector3? = nil

local function postCFrame(): CFrame
	local p = Config.Bot.Post
	return CFrame.lookAt(Vector3.new(p.x, p.y, p.z), Vector3.new(p.x, p.y, p.z + 10))
end

local function spawnBot()
	local description = Instance.new("HumanoidDescription")
	local model = Players:CreateHumanoidModelFromDescription(description, Enum.HumanoidRigType.R6)
	model.Name = "SparringBot"
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		warn("[STUDY] bot model has no Humanoid")
		return
	end
	humanoid.AutoRotate = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Color = Color3.fromRGB(110, 140, 200)
		end
	end
	model:PivotTo(postCFrame())
	model.Parent = Workspace
	local root = model:WaitForChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)
	bot = model
	hooks.addFighter(model, nil)
	if botDrive then
		botDrive:destroy()
	end
	botDrive = Drive.new(humanoid, root)
	drives[model] = botDrive
	humanoid.Died:Connect(function()
		task.wait(1)
		model:Destroy()
		spawnBot()
	end)
end

local function hooksFor(d: any): KnockBody.Hooks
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

--- A knock on a server-simulated body (the bot or a test dummy).
function Fixtures.knockServerBody(model: Model, velocity: Vector3)
	local d = drives[model]
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if humanoid and root then
		KnockBody.apply(
			humanoid,
			root,
			velocity,
			Config.Knockback :: any,
			nil,
			if d then hooksFor(d) else nil
		)
	end
end

--- The puncher's recoil on a server-simulated body.
function Fixtures.recoilServerBody(
	model: Model,
	dx: number,
	dz: number,
	push: number,
	damp: number,
	seconds: number,
	curve: any
)
	local d = drives[model]
	if d then
		d:recoil(dx, dz, push, damp, seconds, curve)
	end
end

--- The wall block's bounce, from the Wall page. Its weight is high so it decides the bounce, not the body.
function Fixtures.applyWall()
	local arena = Workspace:FindFirstChild("StudyArena")
	local wall = arena and arena:FindFirstChild("Wall") :: BasePart?
	if wall then
		wall.CustomPhysicalProperties = PhysicalProperties.new(
			0.7,
			0.3,
			if Config.Wall.Scripted then 0 else Config.Wall.Elasticity,
			1,
			100
		)
	end
end

-- Test dummies: extra server-owned R6 bodies with the same Drive, moved by an input function.
local function spawnDummy(
	name: string,
	color: Color3,
	cf: CFrame,
	input: (BasePart) -> (Vector3, boolean)
): Model?
	local model = Players:CreateHumanoidModelFromDescription(
		Instance.new("HumanoidDescription"),
		Enum.HumanoidRigType.R6
	)
	model.Name = name
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return nil
	end
	humanoid.AutoRotate = false
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Color = color
		end
	end
	model:PivotTo(cf)
	model.Parent = Workspace
	local root = model:WaitForChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)
	hooks.addFighter(model, nil)
	drives[model] = Drive.new(humanoid, root)
	dummyInput[model] = input
	model:SetAttribute("StudyHome", cf)
	return model
end

local function removeDummy(model: Model?)
	if model then
		local d = drives[model]
		if d then
			d:destroy()
		end
		drives[model] = nil
		dummyInput[model] = nil
		model:Destroy()
	end
end

--- After a ring-out: the bot goes to its post, a dummy to where it was spawned.
function Fixtures.resetServerBody(model: Model)
	if model == bot then
		Fixtures.resetBot()
		return
	end
	local home = model:GetAttribute("StudyHome")
	local d = drives[model]
	if typeof(home) == "CFrame" and d then
		model:PivotTo(home)
		d.root.AssemblyLinearVelocity = Vector3.zero
		d.state = Momentum.new(home.LookVector.X, home.LookVector.Z)
	end
end

function Fixtures.nextBotMode()
	local modes = Config.BotRun.Modes
	local i = table.find(modes, Fixtures.botMode) or 0
	Fixtures.botMode = modes[i % #modes + 1]
end

--- Puts the bot back at its post, standing still (after a ring-out).
function Fixtures.resetBot()
	local f = bot and hooks.fighters[bot]
	if f and botDrive then
		f.model:PivotTo(postCFrame())
		f.root.AssemblyLinearVelocity = Vector3.zero
		botDrive.state = Momentum.new(0, 1)
	end
end

local function nearestPlayerRoot(from: Vector3): BasePart?
	local best, bestDist = nil, math.huge
	for _, player in Players:GetPlayers() do
		local character = player.Character
		-- lihfolk-ignore: findfirstchild-chain -- the result is nil-checked on the next line
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and root.Position.Y > Config.Arena.KillY then
			local d = (root.Position - from).Magnitude
			if d < bestDist then
				best, bestDist = root, d
			end
		end
	end
	return best
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

--- Near the edge: drop the outward part of `want`, pull inward, and ease off the speed, so a bot runs along the
--- rim instead of off it. Used by the flee bot and the combo test's chaser.
local function edgeSafe(pos: Vector3, want: Vector3): Vector3
	local R = Config.Arena.Radius
	local r = pos.Magnitude
	local margin = Config.BotRun.EdgeMargin
	local near = math.clamp((r - (R - margin)) / margin, 0, 1)
	local radial = if r > 1e-3 then pos.Unit else Vector3.new(1, 0, 0)
	local out = want:Dot(radial)
	local w = want
	if out > 0 then
		w -= radial * out * near
	end
	w -= radial * near * 1.5
	if w.Magnitude < 1e-3 then
		return Vector3.zero
	end
	return w.Unit * (1 - 0.6 * near)
end

-- The bot's wanted direction (world, length 0-1) for its mode, and whether it wants to punch now.
local function botInput(root: BasePart): (Vector3, boolean)
	local pos = flat(root.Position)
	local target = fleeFrom or nearestPlayerRoot(root.Position)
	local mode = botModeOverride or Fixtures.botMode
	if mode == "flee" and target then
		local away = pos - flat(target.Position)
		away = if away.Magnitude > 1e-3 then away.Unit else Vector3.new(1, 0, 0)
		-- Near the edge: drop the outward part of "away", pull inward, and ease off the speed, so it runs along the rim
		-- instead of off it. (The first version only pulled inward inside 18 studs: with the heavy run, top 55 and
		-- a 300 deg/s turn at speed, it ran itself off the edge 13 times in 45 s.)
		return edgeSafe(pos, away), false
	elseif mode == "chase" and target then
		local to = flat(target.Position) - pos
		local punch = to.Magnitude < Config.BotRun.ChaseReach
		return if to.Magnitude > 1.5 then to.Unit else Vector3.zero, punch
	elseif mode == "lap" then
		-- Piece 3: the lap grows with the arena (35 on the radius-70 disc).
		local L = math.max(Config.BotRun.LapRadius, Config.Arena.Radius * 0.5)
		local r = pos.Magnitude
		local radial = if r > 1e-3 then pos.Unit else Vector3.new(1, 0, 0)
		local tangent = Vector3.new(-radial.Z, 0, radial.X)
		local want = tangent + radial * math.clamp((L - r) / 8, -1, 1)
		return want.Unit, false
	end
	-- stand / rhythm: hold the post.
	local post = Config.Bot.Post
	local home = Vector3.new(post.x, 0, post.z) - pos
	if home.Magnitude > 2 then
		return home.Unit * math.clamp(home.Magnitude / 10, 0.3, 1), false
	end
	return Vector3.zero, false
end

local lastBeat = -1
local function stepBot(t: number, dt: number)
	local model = bot
	local f = model and hooks.fighters[model]
	local d = botDrive
	if not f or not d then
		return
	end
	local root: BasePart = f.root
	if KnockBody.sliding(root) then
		return
	end
	local input, wantsPunch
	if testInput then
		input, wantsPunch = testInput, false
	elseif experimentRunning and not botModeOverride then
		-- Piece 1's timed experiments move the bot themselves (Humanoid:Move); stay out of their way.
		return
	else
		input, wantsPunch = botInput(root)
	end
	-- Standing still: turn to face the nearest player (the model's heading; the AlignOrientation turns it).
	if not testInput and input.Magnitude < 0.05 and d.state.speed <= 1 then
		local target = nearestPlayerRoot(root.Position)
		if target then
			local to = flat(target.Position - root.Position)
			if to.Magnitude > 0.5 then
				d.state.hx, d.state.hz = to.Unit.X, to.Unit.Z
			end
		end
	end
	d:step(Config.Run :: any, Config.Drive :: any, input.X, input.Z, dt, f.boost.active)
	-- Debug readout of the bot's running model (Studio checks read it).
	f.model:SetAttribute(
		"StudyModel",
		string.format(
			"speed %.2f coast %.2f released %s",
			d.state.speed,
			d.state.coastElapsed,
			tostring(d.released)
		)
	)
	if testInput or experimentRunning or t < f.knockedUntil then
		return
	end
	if wantsPunch and Config.Bot.Enabled then
		hooks.press(f, t, 0)
	end
	-- Rhythm: one press per period, at the offset.
	if Config.Bot.Enabled and Fixtures.botMode == "rhythm" then
		local beat = math.floor((t - Config.Bot.Offset) / Config.Bot.Period)
		if beat ~= lastBeat then
			if lastBeat >= 0 then
				local at = beat * Config.Bot.Period + Config.Bot.Offset
				hooks.press(f, at, 0)
				Workspace:SetAttribute("StudyBotBeat", at)
			end
			lastBeat = beat
		end
	end
end

function Fixtures.onPlayerPressed(_model: Model, at: number)
	local model = bot
	if experimentRunning or not model or not Config.Bot.Enabled or Fixtures.botMode ~= "mirror" then
		return
	end
	local delay = math.max(Config.Bot.Offset, 0)
	task.delay(delay, function()
		local f = hooks.fighters[model]
		if f then
			hooks.press(f, at + delay, 0)
		end
	end)
end

-- Running test (piece 2) ---------------------------------------------------------------------------------------
-- On the RunTrack, the bot runs scripted inputs with each Run preset and each Drive mode:
--   accel: from rest, full input along +X: time to 95% and 99.5% of top speed (the body's real speed, from the
--          server's own position samples)
--   coast: from top speed, let go: distance and time to under 1 stud/s
--   brake: from top speed, hold the opposite key: distance and time until it stops going forward
--   turn:  hold a speed (input length = speed / top), then keep the input 80 deg right of the heading for
--          1.5 s: radius = path length / heading change of the real velocity
-- Prints one [STUDY-RUN] JSON line per measurement, then [STUDY-RUN-DONE].
local function botFighter(): any
	return bot and hooks.fighters[bot]
end

local function realVelocity(f: any): Vector3
	local _, vx, vz = Hitbox.speed(f.history, 0.05)
	return Vector3.new(vx, 0, vz)
end

local function waitFrames(seconds: number)
	local t0 = os.clock()
	while os.clock() - t0 < seconds do
		RunService.Heartbeat:Wait()
	end
end

local function placeOnTrack(x: number)
	local f = botFighter()
	local rt = Config.Arena.RunTrack
	testInput = Vector3.zero
	local cf = CFrame.lookAt(Vector3.new(rt.x + x, 3, rt.z), Vector3.new(rt.x + x + 10, 3, rt.z))
	f.model:PivotTo(cf)
	f.root.AssemblyLinearVelocity = Vector3.zero
	botDrive.state = Momentum.new(1, 0)
	waitFrames(0.6)
end

-- Turns at three speeds (see the header).
local function runTurns(
	_label: string,
	_mode: string,
	row: (string, { [string]: any }) -> (),
	f: any,
	top: number
): { any }
	for _, speed in { 15, 30, top } do
		placeOnTrack(-200)
		local share = math.min(speed / top, 1)
		testInput = Vector3.new(share, 0, 0)
		waitFrames(top / Config.Run.Acceleration + 0.8)
		local held = realVelocity(f).Magnitude
		local path, turned = 0, 0
		local lastPos = f.root.Position
		local lastV = realVelocity(f)
		local t0 = os.clock()
		while os.clock() - t0 < 1.5 do
			local st = botDrive.state
			-- 80 deg to the right of the heading, same length: a held turn that never asks for a brake.
			local c, sn = math.cos(math.rad(80)), math.sin(math.rad(80))
			testInput = Vector3.new(st.hx * c - st.hz * sn, 0, st.hx * sn + st.hz * c) * share
			RunService.Heartbeat:Wait()
			local pos = f.root.Position
			path += flat(pos - lastPos).Magnitude
			lastPos = pos
			local v = realVelocity(f)
			if v.Magnitude > 1 and lastV.Magnitude > 1 then
				local a = math.atan2(lastV.X * v.Z - lastV.Z * v.X, lastV.X * v.X + lastV.Z * v.Z)
				turned += math.abs(a)
			end
			lastV = v
		end
		row("turn", {
			target = speed,
			held = held,
			endSpeed = realVelocity(f).Magnitude,
			radius = if turned > 1e-3 then path / turned else nil,
			degPerSec = math.deg(turned) / 1.5,
		})
		testInput = Vector3.zero
	end
	return {}
end

local function runOne(label: string, mode: string, only: string?): { any }
	local rows = {}
	local f = botFighter()
	local top = Config.Run.MaxSpeed
	local function row(kind: string, data: { [string]: any })
		data.kind = kind
		data.preset = label
		data.mode = mode
		data.top = top
		table.insert(rows, data)
		print("[STUDY-RUN] " .. HttpService:JSONEncode(data))
	end
	if only == "turn" then
		return runTurns(label, mode, row, f, top)
	end
	-- accel
	placeOnTrack(-280)
	local t0 = os.clock()
	local x0 = f.root.Position.X
	local t95, t100, peak = nil, nil, 0
	testInput = Vector3.new(1, 0, 0)
	while os.clock() - t0 < 4 do
		RunService.Heartbeat:Wait()
		local s = realVelocity(f).Magnitude
		peak = math.max(peak, s)
		if not t95 and s >= top * 0.95 then
			t95 = os.clock() - t0
		end
		if not t100 and s >= top * 0.995 then
			t100 = os.clock() - t0
		end
		if t100 and os.clock() - t0 > t100 + 0.3 then
			break
		end
	end
	row("accel", { t95 = t95, t100 = t100, peak = peak, dist = f.root.Position.X - x0 })
	-- coast (from top speed, straight on)
	testInput = Vector3.zero
	t0 = os.clock()
	x0 = f.root.Position.X
	local tStop = nil
	while os.clock() - t0 < 6 do
		RunService.Heartbeat:Wait()
		if realVelocity(f).Magnitude < 1 then
			tStop = os.clock() - t0
			break
		end
	end
	row("coast", { seconds = tStop, dist = f.root.Position.X - x0 })
	-- brake
	placeOnTrack(-280)
	testInput = Vector3.new(1, 0, 0)
	waitFrames(top / Config.Run.Acceleration + 0.6)
	local v0 = realVelocity(f).Magnitude
	testInput = Vector3.new(-1, 0, 0)
	t0 = os.clock()
	x0 = f.root.Position.X
	local maxX = x0
	tStop = nil
	while os.clock() - t0 < 4 do
		RunService.Heartbeat:Wait()
		maxX = math.max(maxX, f.root.Position.X)
		if realVelocity(f).X <= 0.5 then
			tStop = os.clock() - t0
			break
		end
	end
	row("brake", { from = v0, seconds = tStop, dist = maxX - x0 })
	testInput = Vector3.zero
	runTurns(label, mode, row, f, top)
	return rows
end

-- Combos (piece 2) ---------------------------------------------------------------------------------------------
-- After each landed hit: does the attacker get to punch again with the target in reach (ready + within
-- Combo.Reach) before Combo.Window runs out? Hits on the same target closer than Combo.ChainGap are one chain.
type Pending = { a: Model, b: Model, at: number, ax: number, az: number, kind: string }
local pendingCombos: { Pending } = {}
local chains: { [string]: { count: number, last: number } } = {}
local comboLog = {
	hits = 0,
	caught = 0,
	catchTimes = {} :: { number },
	ran = {} :: { number },
	chains = {} :: { number },
}

local function finishChain(key: string)
	local c = chains[key]
	if c and c.count > 0 then
		table.insert(comboLog.chains, c.count)
		print("[STUDY-CHAIN] " .. HttpService:JSONEncode({ pair = key, length = c.count }))
	end
	chains[key] = nil
end

function Fixtures.noteHit(a: Model, b: Model, at: number, kind: string)
	local key = a.Name .. ">" .. b.Name
	local c = chains[key]
	if c and at - c.last > Config.Combo.ChainGap then
		finishChain(key)
		c = nil
	end
	if not c then
		c = { count = 0, last = at }
		chains[key] = c
	end
	local chain = c :: { count: number, last: number }
	chain.count += 1
	chain.last = at
	-- A new hit closes this pair's earlier pending catch.
	for i = #pendingCombos, 1, -1 do
		local p = pendingCombos[i]
		if p.a == a and p.b == b then
			table.remove(pendingCombos, i)
		end
	end
	local fa = hooks.fighters[a]
	if fa then
		comboLog.hits += 1
		table.insert(
			pendingCombos,
			{ a = a, b = b, at = at, ax = fa.root.Position.X, az = fa.root.Position.Z, kind = kind }
		)
	end
end

local ringedOut: { [Model]: boolean } = {}
function Fixtures.noteRingOut(model: Model)
	ringedOut[model] = true
	for key in chains do
		if key:sub(-#model.Name - 1) == ">" .. model.Name then
			finishChain(key)
		end
	end
end

local function stepCombos(t: number)
	for i = #pendingCombos, 1, -1 do
		local p = pendingCombos[i]
		local fa, fb = hooks.fighters[p.a], hooks.fighters[p.b]
		if not fa or not fb then
			table.remove(pendingCombos, i)
			continue
		end
		local elapsed = t - p.at
		local s = fa.state
		local ready = s.phase == "idle" or (s.phase == "recovery" and t >= s.readyAt)
		local d = Vector3.new(
			fa.root.Position.X - fb.root.Position.X,
			0,
			fa.root.Position.Z - fb.root.Position.Z
		)
		if ready and d.Magnitude <= Config.Combo.Reach then
			local ran = math.sqrt((fa.root.Position.X - p.ax) ^ 2 + (fa.root.Position.Z - p.az) ^ 2)
			comboLog.caught += 1
			table.insert(comboLog.catchTimes, elapsed)
			table.insert(comboLog.ran, ran)
			print("[STUDY-COMBO] " .. HttpService:JSONEncode({
				a = p.a.Name,
				b = p.b.Name,
				caught = true,
				after = elapsed,
				ran = ran,
			}))
			table.remove(pendingCombos, i)
		elseif elapsed > Config.Combo.Window or ringedOut[p.b] then
			print("[STUDY-COMBO] " .. HttpService:JSONEncode({
				a = p.a.Name,
				b = p.b.Name,
				caught = false,
				ringout = ringedOut[p.b] == true,
			}))
			table.remove(pendingCombos, i)
		end
	end
	table.clear(ringedOut)
end

-- Knockback experiments (piece 2) ----------------------------------------------------------------------------
-- All on the bot, with a "virtual" puncher at a given server-measured speed, through the server's real
-- punchKnock (stagger, cap, MaxSpeed) and the real slide. The bot keeps being driven with no input, so the
-- slide hands back to running exactly as in play.
local VIRTUAL = { model = { Name = "virtual" } }

local function pageIndex(name: string): number
	for i, p in Config.Pages do
		if p.name == name then
			return i
		end
	end
	error("no page " .. name)
end

local function setOption(pageName: string, option: number): string
	local page = Config.Pages[pageIndex(pageName)]
	local o = page.options[option]
	for k, v in o.set do
		(Config :: any)[page.target][k] = v
	end
	if pageName == "Wall" then
		Fixtures.applyWall()
	end
	return o.label
end

local function restoreChoices()
	local text = Workspace:GetAttribute("StudyChoices")
	local ok, choices =
		pcall(HttpService.JSONDecode, HttpService, if typeof(text) == "string" then text else "[]")
	Config.apply(if ok and typeof(choices) == "table" then choices else Config.defaultChoices())
	Fixtures.applyWall()
end

local function placeBot(pos: Vector3, look: Vector3)
	local f = botFighter()
	f.model:PivotTo(CFrame.lookAt(pos, pos + look))
	f.root.AssemblyLinearVelocity = Vector3.zero
	botDrive.state = Momentum.new(look.X, look.Z)
	f.stagger = { value = 0, lastHit = -math.huge }
	f.hitsTaken = 0
	waitFrames(0.5)
end

-- Follows one knock on fighter `f` until it is slow again: slide to control, total to rest, time to control.
local function followKnock(f: any, maxSeconds: number): { [string]: any }
	local t0 = os.clock()
	local x0, z0 = f.root.Position.X, f.root.Position.Z
	local out: { [string]: any } = { ringout = false }
	local peak = 0
	local slowFor = 0
	while os.clock() - t0 < maxSeconds do
		RunService.Heartbeat:Wait()
		if f.root.Position.Y < Config.Arena.KillY + 5 or not f.root.Parent then
			out.ringout = true
			break
		end
		local speed = Hitbox.speed(f.history, 0.1)
		peak = math.max(peak, speed)
		local e = os.clock() - t0
		local dist = math.sqrt((f.root.Position.X - x0) ^ 2 + (f.root.Position.Z - z0) ^ 2)
		-- Control = the slide actually handing back (KnockBody), not a speed guess: a background Studio
		-- sometimes skips server physics for ~0.1 s, freezing positions, which once read as "stopped".
		if not out.control and e > 0.05 and not KnockBody.sliding(f.root) then
			out.control = e
			out.controlDist = dist
		end
		-- Rest = the running model has coasted to zero AND the body has been slow for 0.2 s.
		local d = drives[f.model]
		local modelStopped = not d or d.state.speed < 0.5
		if out.control and speed < 1 and modelStopped then
			slowFor += 1 / 60
		else
			slowFor = 0
		end
		if slowFor >= 0.2 then
			out.rest = e
			out.restDist = dist
			break
		end
	end
	out.peak = peak
	return out
end

local function knockTest(spec: { [string]: any })
	local f = botFighter()
	local speeds = spec.speeds or { 0, 10, 20, 30, 40, 55 }
	for _, preset in spec.presets or { 1, 2, 3, 4 } do
		local label = setOption("Knockback", preset)
		for _, share in spec.shares or { 1, 0.5 } do
			for _, speed in speeds do
				placeBot(Vector3.new(-50, 3, 0), Vector3.new(-1, 0, 0))
				local launch, mult = hooks.punchKnock(f, VIRTUAL, hooks.now(), speed, share, 1, 0)
				local r = followKnock(f, 8)
				r.kind = "knock"
				r.preset = label
				r.share = share
				r.punchSpeed = speed
				r.launch = launch
				r.mult = mult
				r.drive = Config.Drive.Mode
				print("[STUDY-KB] " .. HttpService:JSONEncode(r))
			end
		end
	end
end

local function ringoutTest(spec: { [string]: any })
	local f = botFighter()
	local R = Config.Arena.Radius
	for _, preset in spec.presets or { 2 } do
		local kbLabel = setOption("Knockback", preset)
		for _, st in spec.staggers or { 1, 2, 3 } do
			local stLabel = setOption("Stagger", st)
			for _, speed in spec.speeds or { 30, 55 } do
				for _, start in { "middle", "edge" } do
					local x = if start == "middle" then 0 else -(R - 12)
					placeBot(Vector3.new(x, 3, 0), Vector3.new(1, 0, 0))
					local hits, out, lastLaunch = 0, false, 0
					local launches = {}
					while hits < (spec.maxHits or 25) do
						hits += 1
						-- Always straight out toward the nearest edge (-X), from wherever it came to rest.
						local launch = hooks.punchKnock(f, VIRTUAL, hooks.now(), speed, 1, -1, 0)
						lastLaunch = launch
						table.insert(launches, math.round(launch))
						local ringout = false
						if spec.fast then
							-- Fast follow-up: the next hit `fast` seconds after the slide hands back (a chaser
							-- catching up), not after the coast stops.
							local t0 = os.clock()
							repeat
								RunService.Heartbeat:Wait()
								ringout = f.root.Position.Y < Config.Arena.KillY + 5
							until ringout
								or (os.clock() - t0 > 0.1 and not KnockBody.sliding(f.root))
							local t1 = os.clock()
							while not ringout and os.clock() - t1 < spec.fast do
								RunService.Heartbeat:Wait()
								ringout = f.root.Position.Y < Config.Arena.KillY + 5
							end
							if not ringout and f.root.Position.Y < -2 then
								-- Already off the edge and falling: count it.
								waitFrames(1)
								ringout = true
							end
						else
							ringout = followKnock(f, 8).ringout
						end
						if ringout then
							out = true
							break
						end
						if not spec.fast then
							-- The next hit comes half a second after it stops.
							waitFrames(0.5)
						end
					end
					print("[STUDY-RO] " .. HttpService:JSONEncode({
						kind = "ringout",
						pace = if spec.fast
							then string.format("%.1f s after control", spec.fast)
							else "0.5 s after rest",
						knock = kbLabel,
						stagger = stLabel,
						punchSpeed = speed,
						start = start,
						startR = math.abs(x),
						hits = hits,
						ringout = out,
						lastLaunch = lastLaunch,
						launches = launches,
					}))
					waitFrames(1.5)
				end
			end
		end
	end
end

local function wallTest(spec: { [string]: any })
	local f = botFighter()
	local wallX = Config.Arena.Radius - 16 - 1 -- the wall's near face
	for _, option in spec.walls or { 1, 2, 3 } do
		local label = setOption("Wall", option)
		for _, launch in spec.launches or { 40, 70 } do
			placeBot(Vector3.new(wallX - 7, 3, 0), Vector3.new(-1, 0, 0))
			hooks.knock(f, launch, 0, 0, { launch = launch, by = "wall test", kind = "wall" })
			local pre, post, t0 = 0, 0, os.clock()
			local flipped: number? = nil
			while os.clock() - t0 < 2 do
				RunService.Heartbeat:Wait()
				local _, vx = Hitbox.speed(f.history, 0.03)
				if not flipped then
					if vx > 0 then
						pre = math.max(pre, vx)
					elseif pre > 5 and vx < 0 then
						flipped = os.clock()
					end
				end
				if flipped then
					post = math.max(post, -vx)
					if os.clock() - flipped > 0.3 then
						break
					end
				end
			end
			print("[STUDY-WALL] " .. HttpService:JSONEncode({
				wall = label,
				launch = launch,
				before = pre,
				after = post,
				ratio = if pre > 0 then post / pre else nil,
				bounced = flipped ~= nil,
			}))
			waitFrames(1)
		end
	end
end

local function bumpTest(spec: { [string]: any })
	local f = botFighter()
	local dummy = spawnDummy(
		"BumpDummy",
		Color3.fromRGB(200, 150, 90),
		CFrame.lookAt(Vector3.new(-12, 3, 0), Vector3.new(-20, 3, 0)),
		function()
			return Vector3.zero, false
		end
	)
	if not dummy then
		return
	end
	waitFrames(1)
	local df = hooks.fighters[dummy]
	for _, option in spec.bumps or { 1, 2, 3, 4 } do
		local label = setOption("Bump", option)
		for _, launch in spec.launches or { 40, 70 } do
			-- Let the dummy finish any slide and coast first, or its hand-back drags it off its spot after the reset.
			followKnock(df, 6)
			Fixtures.resetServerBody(dummy)
			waitFrames(0.3)
			placeBot(Vector3.new(-24, 3, 0), Vector3.new(-1, 0, 0))
			local dx0 = df.root.Position.X
			hooks.knock(f, launch, 0, 0, { launch = launch, by = "bump test", kind = "bumptest" })
			local sliderRun = followKnock(f, 6)
			waitFrames(1)
			print("[STUDY-BUMPTEST] " .. HttpService:JSONEncode({
				bump = label,
				launch = launch,
				sliderTravel = sliderRun.restDist,
				dummyTravel = math.abs(df.root.Position.X - dx0),
			}))
		end
	end
	removeDummy(dummy)
end

local function mean(list: { number }): number?
	if #list == 0 then
		return nil
	end
	local s = 0
	for _, v in list do
		s += v
	end
	return s / #list
end

local function comboTest(spec: { [string]: any })
	local f = botFighter()
	local seconds = spec.seconds or 60
	local chaser = spawnDummy(
		"Chaser",
		Color3.fromRGB(200, 80, 80),
		CFrame.lookAt(Vector3.new(0, 3, 25), Vector3.new(0, 3, 0)),
		function(root: BasePart)
			local to = Vector3.new(
				f.root.Position.X - root.Position.X,
				0,
				f.root.Position.Z - root.Position.Z
			)
			local pos = Vector3.new(root.Position.X, 0, root.Position.Z)
			return if to.Magnitude > 1.5 then edgeSafe(pos, to.Unit) else Vector3.zero,
				to.Magnitude < Config.BotRun.ChaseReach
		end
	)
	if not chaser then
		return
	end
	fleeFrom = chaser:WaitForChild("HumanoidRootPart") :: BasePart
	for _, preset in spec.presets or { 1, 2, 3 } do
		local label = setOption("Knockback", preset)
		comboLog = { hits = 0, caught = 0, catchTimes = {}, ran = {}, chains = {} }
		placeBot(Vector3.new(0, 3, -10), Vector3.new(0, 0, -1))
		Fixtures.resetServerBody(chaser)
		botModeOverride = "flee"
		local ringouts = 0
		local t0 = os.clock()
		local wasOut = false
		while os.clock() - t0 < seconds do
			RunService.Heartbeat:Wait()
			local out = f.root.Position.Y < Config.Arena.KillY + 5
			if out and not wasOut then
				ringouts += 1
			end
			wasOut = out
		end
		botModeOverride = nil
		for key in chains do
			finishChain(key)
		end
		local longest = 0
		for _, c in comboLog.chains do
			longest = math.max(longest, c)
		end
		print("[STUDY-COMBO-SUM] " .. HttpService:JSONEncode({
			knock = label,
			seconds = seconds,
			hits = comboLog.hits,
			caught = comboLog.caught,
			share = if comboLog.hits > 0 then comboLog.caught / comboLog.hits else nil,
			meanCatch = mean(comboLog.catchTimes),
			meanRan = mean(comboLog.ran),
			chains = comboLog.chains,
			meanChain = mean(comboLog.chains),
			longest = longest,
			ringouts = ringouts,
			recoil = Config.Recoil.Push,
		}))
	end
	fleeFrom = nil
	removeDummy(chaser)
end

-- Recoil curve (piece 2): on the RunTrack the bot runs at top speed holding W, then takes the recoil of a landed
-- hit (push straight back, run speed damped, top speed recovering). Its real speed every 0.05 s for 1.5 s.
local function recoilTest(spec: { [string]: any })
	local f = botFighter()
	for _, option in spec.recoils or { 1, 2, 3, 4 } do
		local label = setOption("Recoil", option)
		placeOnTrack(-280)
		testInput = Vector3.new(1, 0, 0)
		waitFrames(Config.Run.MaxSpeed / Config.Run.Acceleration + 0.6)
		local r = Config.Recoil
		local before = Hitbox.speed(f.history, 0.1)
		if r.Push > 0 or r.Damp > 0 then
			botDrive:recoil(-1, 0, r.Push, r.Damp, r.Seconds, r.Curve)
		end
		local samples = {}
		local t0 = os.clock()
		local nextAt = 0
		while os.clock() - t0 < 1.5 do
			RunService.Heartbeat:Wait()
			local e = os.clock() - t0
			if e >= nextAt then
				local _, vx = Hitbox.speed(f.history, 0.05)
				table.insert(samples, math.round(vx * 10) / 10)
				nextAt += 0.05
			end
		end
		print(
			"[STUDY-RECOIL] "
				.. HttpService:JSONEncode({ recoil = label, before = before, every005 = samples })
		)
		testInput = Vector3.zero
	end
end

-- Sleep A/B: the bot stands still for `wait` seconds, then takes a knock; did it move?
local function standKnockTest(spec: { [string]: any })
	local f = botFighter()
	local moved, total = 0, 0
	for _ = 1, spec.reps or 20 do
		placeBot(Vector3.new(-30, 3, 0), Vector3.new(-1, 0, 0))
		waitFrames(spec.wait or 2)
		local x0 = f.root.Position.X
		hooks.knock(f, spec.launch or 40, 0, 0, { by = "stand test", kind = "stand" })
		waitFrames(0.4)
		total += 1
		local dx = f.root.Position.X - x0
		if dx > 1 then
			moved += 1
		end
		followKnock(f, 5)
	end
	print("[STUDY-STAND] " .. HttpService:JSONEncode({
		keepAwake = Config.Drive.KeepAwake,
		drive = Config.Drive.Mode,
		moved = moved,
		total = total,
	}))
end

--- Piece 2 experiments: spec.kind = "knock" | "ringout" | "wall" | "bump" | "combo".
function Fixtures.piece2Test(spec: { [string]: any })
	if experimentRunning or not botFighter() then
		warn("[STUDY] piece 2 test: busy or no bot")
		return
	end
	experimentRunning = true
	testInput = Vector3.zero
	task.spawn(function()
		local fns = {
			stand = standKnockTest,
			recoil = recoilTest,
			knock = knockTest,
			ringout = ringoutTest,
			wall = wallTest,
			bump = bumpTest,
			combo = comboTest,
		}
		local fn = fns[spec.kind]
		if spec.kind == "combo" then
			testInput = nil
		end
		local ok, err = pcall(fn, spec)
		if not ok then
			warn("[STUDY] piece 2 test failed: " .. tostring(err))
		end
		botModeOverride = nil
		fleeFrom = nil
		testInput = nil
		restoreChoices()
		Fixtures.resetBot()
		experimentRunning = false
		print("[STUDY-P2-DONE] " .. tostring(spec.kind))
	end)
end

function Fixtures.runTest(spec: { [string]: any })
	if experimentRunning or not botFighter() then
		warn("[STUDY] run test: busy or no bot")
		return
	end
	experimentRunning = true
	task.spawn(function()
		local runPage = 1
		local presets = spec.presets or { 1, 2, 3, 4 }
		local modes = spec.modes or { "humanoid", "controller" }
		local savedRun = table.clone(Config.Run)
		local savedMode = Config.Drive.Mode
		for _, mode in modes do
			Config.Drive.Mode = mode
			for _, i in presets do
				local option = Config.Pages[runPage].options[i]
				for k, v in option.set do
					(Config.Run :: any)[k] = v
				end
				local ok, err = pcall(runOne, option.label, mode, spec.only)
				if not ok then
					warn("[STUDY] run test failed: " .. tostring(err))
				end
			end
		end
		for k, v in savedRun do
			(Config.Run :: any)[k] = v
		end
		Config.Drive.Mode = savedMode
		testInput = nil
		Fixtures.resetBot()
		experimentRunning = false
		print("[STUDY-RUN-DONE]")
	end)
end

-- Hazard -------------------------------------------------------------------------------------------------------
type Block = { part: BasePart, velocity: Vector3, born: number, target: any?, hitDone: boolean }
local blocks: { Block } = {}

-- Throws a block from `from`. With `target` and `arriveAt`, it is aimed to reach that fighter at that time.
local function throwBlock(from: Vector3, velocity: Vector3, target: any?)
	local h = Config.Hazard
	local part = Instance.new("Part")
	part.Name = "HazardBlock"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Size = Vector3.new(h.Size, h.Size, h.Size)
	part.Color = Color3.fromRGB(230, 140, 40)
	part.Material = Enum.Material.SmoothPlastic
	part.CFrame = CFrame.new(from)
	part.Parent = Workspace
	table.insert(
		blocks,
		{ part = part, velocity = velocity, born = hooks.now(), target = target, hitDone = false }
	)
end

local lastHazard = 0
local function stepHazard(t: number, dt: number)
	local h = Config.Hazard
	if h.Enabled and not experimentRunning and t - lastHazard >= h.Period then
		lastHazard = t
		local cannon = Vector3.new(h.Cannon.x, h.Cannon.y, h.Cannon.z)
		local target = nearestPlayerRoot(cannon)
		if target then
			local dir = Vector3.new(target.Position.X - cannon.X, 0, target.Position.Z - cannon.Z)
			if dir.Magnitude > 1e-3 then
				throwBlock(cannon, dir.Unit * h.Speed, nil)
			end
		end
	end
	for i = #blocks, 1, -1 do
		local b = blocks[i]
		local pos = b.part.Position + b.velocity * dt
		b.part.CFrame = CFrame.new(pos)
		if not b.hitDone then
			for _, f in hooks.fighters do
				if b.target and f ~= b.target then
					continue
				end
				if (f.root.Position - pos).Magnitude <= h.Size / 2 + 1.5 then
					b.hitDone = true
					hooks.hazardHit(f, t, b.velocity)
					break
				end
			end
		end
		if b.hitDone or t - b.born > 3 then
			b.part:Destroy()
			table.remove(blocks, i)
		end
	end
end

-- A block that HITS `f` at server time `at`, thrown from the fighter's right. It counts as a hit at
-- Size/2 + 1.5 studs from the root, so it starts that much further out (without it, it hit 0.055 s early).
local function hazardAt(f: any, at: number)
	local h = Config.Hazard
	local lead = math.max(at - hooks.now(), 0.02)
	local reach = h.Size / 2 + 1.5
	local root: BasePart = f.root
	local side = root.CFrame.RightVector
	local from = root.Position + side * (h.Speed * lead + reach)
	throwBlock(from, -side * h.Speed, f)
end

-- Experiments ----------------------------------------------------------------------------------------------------
type Row = {
	i: number,
	T: number,
	kind: string,
	offset: number,
	notes: { any },
	presses: { any },
	-- Hazard rows: the block hits this long after A's punch STARTS ON THE SERVER (not after the planned press:
	-- the server's windup begins when the press arrives).
	hazardDelay: number?,
	aModel: Model?,
	-- Stand B out of reach (hazard and buffer rows).
	far: boolean?,
	pingA: number?,
	pingB: number?,
}
local rows: { Row } = {}

-- Client measurement lines for the current experiment (the server's Report handler passes them here).
local clientLog = { own = {}, strike = {}, saw = {}, refusedLocal = 0, rollback = 0 }

function Fixtures.noteClient(text: string)
	if Fixtures.p3Client and Fixtures.p3Client(text) then
		return
	end
	if not experimentRunning then
		return
	end
	local own = text:match("own windup shown (%-?%d+) ms before")
	local strike = text:match("own fist struck on screen (%-?%d+) ms before")
	local saw = text:match("windup with (%-?%d+) ms left")
	if own then
		table.insert(clientLog.own, tonumber(own))
	elseif strike then
		table.insert(clientLog.strike, tonumber(strike))
	elseif saw then
		table.insert(clientLog.saw, tonumber(saw))
	elseif text:find("refused LOCALLY") then
		clientLog.refusedLocal += 1
	elseif text:find("rollback seq") then
		clientLog.rollback += 1
	end
end

local function stat(t: { number }): string
	if #t == 0 then
		return "n/a"
	end
	local sum, lo, hi = 0, math.huge, -math.huge
	for _, v in t do
		sum += v
		lo = math.min(lo, v)
		hi = math.max(hi, v)
	end
	return string.format("avg %.0f min %d max %d (n=%d)", sum / #t, lo, hi, #t)
end

--- Prints the finished experiment as CSV (one [STUDY-CSV] line per row) and a [STUDY-SUM] line: trades and
--- cancels binned by the press gap the SERVER saw (B's arrival - A's), and the client timing stats.
--- `aName` and `bName` are the two fighters (A pressed first in the plan).
function Fixtures.summarize(aName: string, bName: string)
	print(
		"[STUDY-CSV] i,kind,planned,pingA,pingB,arrA,arrB,gap,outcome,hitter,bPhase,bStatus,throwDue,launchA,launchB,starts,refused"
	)
	local bins: { [string]: { trade: number, total: number } } = {}
	for _, row in rows do
		local arrA, arrB
		local starts, refused = 0, 0
		for _, p in row.presses do
			if p.who == aName and arrA == nil then
				arrA = p.arrived
			elseif p.who == bName and arrB == nil then
				arrB = p.arrived
			end
			if p.result == "refused" then
				refused += 1
			end
		end
		local n = row.notes[1] or {}
		for _, note in row.notes do
			if note.outcome == "bufferedStart" then
				starts += 1
			end
		end
		local gap = if arrA and arrB then arrB - arrA else nil
		if row.kind == "trade" and gap then
			local key = string.format("%.2f", math.round(math.abs(gap) / 0.04) * 0.04)
			local bin = bins[key] or { trade = 0, total = 0 }
			bin.total += 1
			if n.outcome == "trade" then
				bin.trade += 1
			end
			bins[key] = bin
		end
		print(
			string.format(
				"[STUDY-CSV] %d,%s,%+.2f,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%d,%d",
				row.i,
				row.kind,
				row.offset,
				tostring(row.pingA or ""),
				tostring(row.pingB or ""),
				if arrA then string.format("%.3f", arrA) else "",
				if arrB then string.format("%.3f", arrB) else "",
				if gap then string.format("%+.3f", gap) else "",
				tostring(n.outcome or "none"),
				tostring(n.a or n.b or ""),
				tostring(n.bPhase or ""),
				tostring(n.bStatus or ""),
				if n.throwDue then string.format("%.3f", n.throwDue) else "",
				if n.launchA
					then string.format("%.1f", n.launchA)
					elseif n.launch then string.format("%.1f", n.launch)
					else "",
				if n.launchB then string.format("%.1f", n.launchB) else "",
				starts,
				refused
			)
		)
	end
	local keys = {}
	for key in bins do
		table.insert(keys, key)
	end
	table.sort(keys)
	local parts = {}
	for _, key in keys do
		table.insert(
			parts,
			string.format("|gap|~%s: %d/%d trade", key, bins[key].trade, bins[key].total)
		)
	end
	print(
		string.format(
			"[STUDY-SUM] startup %.2f grace %.2f | %s | own windup ahead of server start %s | own fist ahead of server throw %s | other's windup seen %s | local refusals %d rollbacks %d",
			Config.Punch.Startup,
			Config.Punch.TradeGrace,
			table.concat(parts, ", "),
			stat(clientLog.own),
			stat(clientLog.strike),
			stat(clientLog.saw),
			clientLog.refusedLocal,
			clientLog.rollback
		)
	)
	clientLog = { own = {}, strike = {}, saw = {}, refusedLocal = 0, rollback = 0 }
end

function Fixtures.note(outcome: { [string]: any })
	local t = hooks.now()
	for _, row in rows do
		if t >= row.T - 0.6 and t <= row.T + 1.2 then
			table.insert(row.notes, outcome)
			return
		end
	end
end

function Fixtures.notePress(model: Model, plannedAt: number?, arrivedAt: number, result: string)
	local t = hooks.now()
	for _, row in rows do
		if t >= row.T - 0.6 and t <= row.T + 1.2 then
			table.insert(row.presses, {
				who = model.Name,
				arrived = arrivedAt - row.T,
				result = result,
				planned = plannedAt and (plannedAt - row.T) or nil,
			})
			local f = hooks.fighters[model]
			if row.hazardDelay and model == row.aModel and result == "started" and f then
				hazardAt(f, arrivedAt + row.hazardDelay)
			end
			return
		end
	end
end

local function pingOf(model: Model): number
	local player = Players:GetPlayerFromCharacter(model)
	return if player then player:GetNetworkPing() else 0
end

-- Places A and B face to face, `gap` studs apart, at a fixed spot on the arena.
local function placePair(a: any, b: any, gap: number)
	local centre = Vector3.new(0, 3, 24)
	local pa = centre - Vector3.new(gap / 2, 0, 0)
	local pb = centre + Vector3.new(gap / 2, 0, 0)
	a.model:PivotTo(CFrame.lookAt(pa, pb))
	b.model:PivotTo(CFrame.lookAt(pb, pa))
	a.root.AssemblyLinearVelocity = Vector3.zero
	b.root.AssemblyLinearVelocity = Vector3.zero
end

local function fightersInOrder(vsBot: boolean): (any?, any?)
	local list = {}
	for _, player in Players:GetPlayers() do
		local f = player.Character and hooks.fighters[player.Character]
		if f then
			table.insert(list, { id = player.UserId, f = f })
		end
	end
	table.sort(list, function(x, y)
		return x.id > y.id -- Studio test players are -1, -2: Player1 first
	end)
	local a = list[1] and list[1].f
	local b = if vsBot then (bot and hooks.fighters[bot]) else (list[2] and list[2].f)
	return a, b
end

--[[ Spec (JSON):
  {"kind":"trade","offsets":[-0.1,-0.05,0,0.05,0.1],"reps":3,"period":2.2,"vsBot":false,"gap":3.5}
    A presses at T, B at T + offset. Two clients, or one client against the bot (the bot presses on the server).
  {"kind":"cancel","reps":2,"period":2.2,"vsBot":true}
    A presses at T. A hazard reaches A in its startup, in its active window and in its recovery; then B's punch
    lands in A's startup (B pressed early enough that its throw lands 0.06 s into A's windup).
]]
function Fixtures.startExperiment(specText: string)
	if experimentRunning then
		warn("[STUDY] an experiment is already running")
		return
	end
	local ok, spec = pcall(HttpService.JSONDecode, HttpService, specText)
	if not ok or typeof(spec) ~= "table" then
		warn("[STUDY] bad experiment spec")
		return
	end
	if spec.kind == "run" then
		Fixtures.runTest(spec)
		return
	end
	if
		spec.kind == "boost"
		or spec.kind == "botpass"
		or spec.kind == "playerrun"
		or spec.kind == "delay"
	then
		Fixtures.piece3Test(spec)
		return
	end
	if
		spec.kind == "stand"
		or spec.kind == "recoil"
		or spec.kind == "knock"
		or spec.kind == "ringout"
		or spec.kind == "wall"
		or spec.kind == "bump"
		or spec.kind == "combo"
	then
		Fixtures.piece2Test(spec)
		return
	end
	local vsBot = spec.vsBot == true
	local a, b = fightersInOrder(vsBot)
	if not a or not b then
		warn("[STUDY] an experiment needs two fighters (two players, or one player with vsBot)")
		return
	end
	experimentRunning = true
	local period = tonumber(spec.period) or 2.2
	local reps = tonumber(spec.reps) or 3
	local gap = tonumber(spec.gap) or 3.5
	local P = Config.Punch
	-- A test may set its own windup and grace (any number, not just the presets).
	if typeof(spec.startup) == "number" then
		P.Startup = math.clamp(spec.startup, 0.05, 0.5)
	end
	if typeof(spec.grace) == "number" then
		P.TradeGrace = math.clamp(spec.grace, 0, 0.3)
	end
	hooks.publish()
	local plan = {} -- what each client presses, and what the server does itself
	rows = {}
	local t0 = hooks.now() + 2
	local i = 0
	local function addRow(kind: string, offset: number)
		i += 1
		local T = t0 + (i - 1) * period
		table.insert(rows, { i = i, T = T, kind = kind, offset = offset, notes = {}, presses = {} })
		return T
	end
	local function pressFor(f: any, at: number)
		local player = Players:GetPlayerFromCharacter(f.model)
		if player then
			table.insert(plan, { user = player.UserId, at = at })
		else
			task.delay(math.max(at - hooks.now(), 0), function()
				local res = hooks.press(f, hooks.now(), 0)
				Fixtures.notePress(f.model, at, hooks.now(), res)
			end)
		end
	end
	if spec.kind == "trade" then
		local offsets = spec.offsets or { -0.1, -0.05, 0, 0.05, 0.1 }
		for _ = 1, reps do
			for _, offset in offsets do
				local T = addRow("trade", offset)
				pressFor(a, T)
				pressFor(b, T + offset)
			end
		end
	elseif spec.kind == "buffer" then
		-- A throws a punch that misses (B stands out of reach), then presses 0.06 s before it is ready (inside
		-- the 0.1 buffer) and mashes again 0.03 s later. Exactly one more punch must come out, at the ready time.
		local ready = P.Startup + P.Active + P.MissRecovery
		for _ = 1, reps do
			local T = addRow("buffer", 0)
			rows[#rows].far = true
			pressFor(a, T)
			pressFor(a, T + ready - 0.06)
			pressFor(a, T + ready - 0.03)
		end
	elseif spec.kind == "cancel" then
		for _ = 1, reps do
			for _, case in { "hazardStartup", "hazardActive", "hazardRecovery", "punchStartup" } do
				local T = addRow(case, 0)
				local row = rows[#rows]
				row.aModel = a.model
				-- Hit times after A's server start: mid-windup, mid-throw (0.05 window), mid-recovery.
				if case == "hazardStartup" then
					row.hazardDelay = 0.06
				elseif case == "hazardActive" then
					row.hazardDelay = P.Startup + P.Active / 2
				elseif case == "hazardRecovery" then
					row.hazardDelay = P.Startup + P.Active + 0.1
				end
				pressFor(a, T)
				if case == "punchStartup" then
					-- B's throw lands early in A's SERVER windup, which starts when A's press arrives (about half A's
					-- ping plus a frame after the plan; timed from the plan alone, at lag B hit A before A's press
					-- arrived). It must land more than TradeGrace before A's throw, or it is a near-tie and trades:
					-- with startup 0.16 and grace 0.10 only the first 0.06 s of a windup can be cancelled by a punch.
					local into = math.max(0.02, P.Startup - P.TradeGrace - 0.03)
					pressFor(b, T + into - P.Startup + pingOf(a.model) / 2 + 0.02)
				end
			end
		end
	end
	Workspace:SetAttribute(
		"StudyPlan",
		HttpService:JSONEncode({ id = math.random(1, 1e9), presses = plan })
	)
	print(
		string.format(
			"[STUDY] experiment %s: %d rows, startup %.2f grace %.2f, A %s (ping %.0f ms) B %s (ping %.0f ms)",
			tostring(spec.kind),
			#rows,
			P.Startup,
			P.TradeGrace,
			a.model.Name,
			pingOf(a.model) * 1000,
			b.model.Name,
			pingOf(b.model) * 1000
		)
	)
	task.spawn(function()
		for _, row in rows do
			-- Place the pair a second before the row, after the last row's knock is over.
			task.wait(math.max(row.T - 1.1 - hooks.now(), 0))
			-- Hazard rows stand B out of reach, so A's punch can't land and muddy the row. With "botRun" the bot
			-- starts further back and RUNS in at that speed, so a trade shows each side launched by the OTHER's speed.
			local run = if typeof(spec.botRun) == "number" and b.model == bot
				then spec.botRun
				else nil
			local lead = 0.5
			placePair(
				a,
				b,
				if row.hazardDelay or row.far
					then 14
					elseif run then gap + run * (lead + P.Startup)
					else gap
			)
			if run then
				task.wait(math.max(row.T - lead - hooks.now(), 0))
				local humanoid: Humanoid = b.humanoid
				humanoid.WalkSpeed = run
				-- Run at A until the throw is over (or the bot is knocked into a slide).
				while
					hooks.now() < row.T + P.Startup + P.Active and not KnockBody.sliding(b.root)
				do
					local d = a.root.Position - b.root.Position
					local toward = Vector3.new(d.X, 0, d.Z)
					if toward.Magnitude > 0.1 then
						humanoid:Move(toward.Unit, false)
					end
					task.wait()
				end
				humanoid:Move(Vector3.zero, false)
				humanoid.WalkSpeed = 16
			end
			task.wait(math.max(row.T + 1.0 - hooks.now(), 0))
			row.pingA = math.round(pingOf(a.model) * 1000)
			row.pingB = math.round(pingOf(b.model) * 1000)
			print("[STUDY-ROW] " .. HttpService:JSONEncode({
				i = row.i,
				kind = row.kind,
				offset = row.offset,
				startup = P.Startup,
				grace = P.TradeGrace,
				pingA = row.pingA,
				pingB = row.pingB,
				presses = row.presses,
				notes = row.notes,
			}))
		end
		Fixtures.summarize(a.model.Name, b.model.Name)
		experimentRunning = false
		Workspace:SetAttribute("StudyPlan", nil)
		print("[STUDY] experiment done")
	end)
end

-- Piece 3 ----------------------------------------------------------------------------------------------------------
-- The arena page: rebuild the floor when the radius changes (the bot's lap grows with it).
local builtRadius = Config.Arena.Radius
function Fixtures.applyArena()
	if Config.Arena.Radius ~= builtRadius then
		builtRadius = Config.Arena.Radius
		buildArena()
		print(string.format("[STUDY] arena rebuilt at radius %d", Config.Arena.Radius))
	end
end

-- Key N: the bot boosts whenever its meter is full (while lapping, chasing or fleeing), so the aura and the speed
-- can be watched on someone else.
Fixtures.botBoost = false
function Fixtures.toggleBotBoost()
	Fixtures.botBoost = not Fixtures.botBoost
	local f = botFighter()
	if f and not Fixtures.botBoost and f.boost.active then
		hooks.boostRequest(f, false, hooks.now())
	end
	Workspace:SetAttribute("StudyBotBoost", Fixtures.botBoost)
end
local function stepBotBoost(t: number)
	local f = botFighter()
	if
		f
		and Fixtures.botBoost
		and not f.boost.active
		and f.boost.meter >= Config.Boost.Max - 0.5
	then
		hooks.boostRequest(f, true, t)
	end
end

local function p3(data: { [string]: any })
	print("[STUDY-P3] " .. HttpService:JSONEncode(data))
end

-- Check: boost on the RunTrack. The bot runs at top speed, asks the SERVER to boost (the same boostRequest a
-- client's Shift goes through), holds it until the meter runs out, then asks again on the empty meter.
local function boostTest(_spec: { [string]: any })
	local f = botFighter()
	placeOnTrack(-280)
	f.boost.meter = Config.Boost.Max
	testInput = Vector3.new(1, 0, 0)
	waitFrames(1)
	p3({
		check = "boost",
		step = "running",
		speed = realVelocity(f).Magnitude,
		meter = f.boost.meter,
	})
	local t0 = hooks.now()
	local result = hooks.boostRequest(f, true, t0)
	local samples = {}
	local stoppedAt = nil
	local peak = 0
	while hooks.now() - t0 < 4.5 do
		waitFrames(0.1)
		local s = realVelocity(f).Magnitude
		peak = math.max(peak, s)
		table.insert(samples, string.format("%.1f:%.0f/%.0f", hooks.now() - t0, s, f.boost.meter))
		if not f.boost.active and not stoppedAt then
			stoppedAt = hooks.now() - t0
			break
		end
	end
	local again = hooks.boostRequest(f, true, hooks.now())
	waitFrames(0.8)
	local after = realVelocity(f).Magnitude
	p3({
		check = "boost",
		start = result,
		peak = peak,
		ranOutAfter = stoppedAt,
		expectedRunOut = Config.Boost.Max / math.max(Config.Boost.DrainPerSecond, 1e-6),
		askAgainOnEmpty = again,
		speed08After = after,
		samples = table.concat(samples, " "),
	})
	testInput = Vector3.zero
end

-- Check: the bot runs at top speed past a standing dummy and punches so the dummy is in front mid-window (the
-- server's own bodies: no lag). aimSide = 0 must land; aimSide = 10 (passes 10 studs to the side) must miss.
local function botPassTest(spec: { [string]: any })
	local f = botFighter()
	local rt = Config.Arena.RunTrack
	for _, side in spec.sides or { 0, 10 } do
		placeOnTrack(-250)
		local dummyPos = Vector3.new(rt.x - 100, 3, rt.z + side)
		local dummy = spawnDummy(
			"PassDummy",
			Color3.fromRGB(200, 120, 120),
			CFrame.new(dummyPos),
			function()
				return Vector3.zero, false
			end
		)
		waitFrames(0.6)
		testInput = Vector3.new(1, 0, 0)
		local pressed = false
		local t0 = os.clock()
		while os.clock() - t0 < 4 do
			RunService.Heartbeat:Wait()
			local v = realVelocity(f).Magnitude
			local ahead = dummyPos.X - f.root.Position.X
			-- Mid-window is Startup + Active/2 away; aim the dummy at the box's centre then (3 + reach/2).
			local reach = math.min(Config.Punch.SpeedReach * v, Config.Punch.SpeedReachMax)
			local lead = v * (Config.Punch.Startup + Config.Punch.Active / 2) + 3 + reach / 2
			if not pressed and v > Config.Run.MaxSpeed * 0.95 and ahead <= lead then
				pressed = true
				hooks.press(f, hooks.now(), 0)
				p3({ check = "botpass", side = side, pressAt = ahead, speed = v })
			end
			if pressed and ahead < -20 then
				break
			end
		end
		testInput = Vector3.zero
		waitFrames(0.5)
		p3({ check = "botpass", side = side, done = true })
		removeDummy(dummy)
		waitFrames(0.5)
	end
end

-- Check: MY client punches at full speed (client-owned body, real lag). The server puts a dummy on the RunTrack and
-- publishes "StudyAutoRun"; my client runs it (steering itself), and presses when ON ITS OWN SCREEN the dummy
-- will be inside the box mid-window (its rule: predicted forward in aimForward +- 1.5, side within 1.5 of aimSide).
-- Cases: "cross" (the dummy crosses my path at `u`, I steer at it: must land), "pass" (oncoming, offset 1.5:
-- must land), "beside" (oncoming, offset 9, aimed at 9: must miss), "early" (offset 1.5, pressed with it 20
-- ahead: must miss). Each under every HitMode in `modes`.
local function playerRunTest(spec: { [string]: any })
	local me: Player? = Players:GetPlayers()[1]
	local mine = me and me.Character and hooks.fighters[me.Character]
	if not me or not mine then
		warn("[STUDY] playerrun: no player")
		return
	end
	local rt = Config.Arena.RunTrack
	local savedMode = Config.Punch.HitMode
	local cases = spec.cases or { "cross", "pass", "beside", "early" }
	local id = 0
	for _, mode in spec.modes or { "fixed", "piece2" } do
		Config.Punch.HitMode = mode
		hooks.publish()
		for _, case in cases do
			for rep = 1, spec.reps or 3 do
				id += 1
				local startX = rt.x - 200
				local z = rt.z + (rep - 2) * 30
				local dummyStart, dummyDir, speedShare, pursue, aimSide, aimForward
				if case == "cross" then
					local u = spec.u or 60
					-- Start it so it reaches my line when I do (from the current run numbers): I cover 160 studs.
					local top, acc = Config.Run.MaxSpeed, Config.Run.Acceleration
					local myArrival = top / acc + (160 - top * top / acc / 2) / top
					local its = u / acc
					local dist = u * its / 2 + u * math.max(myArrival - its, 0)
					dummyStart = Vector3.new(rt.x - 40, 3, z - dist)
					dummyDir = Vector3.new(0, 0, 1)
					speedShare = u / Config.Run.MaxSpeed
					pursue, aimSide, aimForward = true, 0, 3.5
				else
					local offset = if case == "beside" then 9 else 1.5
					dummyStart = Vector3.new(rt.x + 60, 3, z + offset)
					dummyDir = Vector3.new(-1, 0, 0)
					speedShare = 1
					pursue = false
					aimSide = if case == "beside" then 9 else 1.5
					aimForward = if case == "early" then 20 else 3.5
				end
				local dummy = spawnDummy(
					"RunDummy",
					Color3.fromRGB(220, 160, 60),
					CFrame.new(dummyStart),
					function()
						return Vector3.zero, false
					end
				)
				if not dummy then
					continue
				end
				local go = hooks.now() + 1.2
				Workspace:SetAttribute(
					"StudyAutoRun",
					HttpService:JSONEncode({
						id = id,
						x = startX,
						z = z,
						go = go,
						target = dummy.Name,
						pursue = pursue,
						aimSide = aimSide,
						aimForward = aimForward,
						seconds = 3.2,
					})
				)
				while hooks.now() < go do
					RunService.Heartbeat:Wait()
				end
				dummyInput[dummy] = function()
					return dummyDir * speedShare, false
				end
				waitFrames(3.4)
				p3({ check = "playerrun", id = id, mode = mode, case = case, rep = rep })
				removeDummy(dummy)
				Workspace:SetAttribute("StudyAutoRun", nil)
				waitFrames(0.6)
			end
		end
	end
	Config.Punch.HitMode = savedMode
	hooks.publish()
end

-- Check: how late the server sees my own body, and how late my screen shows the server's bot (vault: "Server
-- Melee Checks Run on Stale Positions", measuring the two delays). In Studio the client and server share one
-- process, so os.clock() is one clock. My client runs straight (StudyAutoRun, no target) and sends its samples of
-- its own X and the bot's X as "DELAY" report lines; the server keeps its own samples of both and matches them.
local delayClient = { own = {} :: { { number } }, bot = {} :: { { number } } }
local function p3Client(text: string): boolean
	local kind, rest = text:match("^DELAY (%a+) (.+)$")
	if not kind then
		return false
	end
	local list = if kind == "own" then delayClient.own else delayClient.bot
	for c, x in rest:gmatch("(%-?[%d%.]+):(%-?[%d%.]+)") do
		table.insert(list, { tonumber(c) :: number, tonumber(x) :: number })
	end
	return true
end
-- When did the series `s` (time, x; x rising) reach `x`? Interpolated; nil outside the series.
local function timeAt(s: { { number } }, x: number): number?
	for i = 2, #s do
		local a, b = s[i - 1], s[i]
		if a[2] <= x and x <= b[2] and b[2] > a[2] then
			return a[1] + (b[1] - a[1]) * (x - a[2]) / (b[2] - a[2])
		end
	end
	return nil
end
local function median(list: { number }): number?
	if #list == 0 then
		return nil
	end
	table.sort(list)
	return list[math.ceil(#list / 2)]
end
local function delayTest(_spec: { [string]: any })
	local me: Player? = Players:GetPlayers()[1]
	local mine = me and me.Character and hooks.fighters[me.Character]
	local f = botFighter()
	if not me or not mine or not f then
		warn("[STUDY] delay: no player or bot")
		return
	end
	local rt = Config.Arena.RunTrack
	delayClient.own, delayClient.bot = {}, {}
	-- The bot runs +X on a parallel line 40 studs away; I run +X too.
	f.model:PivotTo(
		CFrame.lookAt(Vector3.new(rt.x - 250, 3, rt.z + 40), Vector3.new(rt.x, 3, rt.z + 40))
	)
	f.root.AssemblyLinearVelocity = Vector3.zero
	botDrive.state = Momentum.new(1, 0)
	testInput = Vector3.zero
	local go = hooks.now() + 1.2
	Workspace:SetAttribute(
		"StudyAutoRun",
		HttpService:JSONEncode({
			id = -1,
			x = rt.x - 250,
			z = rt.z,
			go = go,
			seconds = 3.5,
			delay = true,
		})
	)
	while hooks.now() < go do
		RunService.Heartbeat:Wait()
	end
	testInput = Vector3.new(1, 0, 0)
	local serverOwn, serverBot = {}, {}
	local t0 = os.clock()
	while os.clock() - t0 < 3.5 do
		RunService.Heartbeat:Wait()
		table.insert(serverOwn, { os.clock(), mine.root.Position.X })
		table.insert(serverBot, { os.clock(), f.root.Position.X })
	end
	testInput = Vector3.zero
	Workspace:SetAttribute("StudyAutoRun", nil)
	waitFrames(1.5) -- the last client lines arrive
	-- Own body: the server sees X at time cs; the client had that X at timeAt(client own) -> lag = cs - cc.
	local ownLags = {}
	for _, s in serverOwn do
		local cc = timeAt(delayClient.own, s[2])
		if cc and s[2] > rt.x - 240 then
			table.insert(ownLags, s[1] - cc)
		end
	end
	-- The bot on my screen: the client shows X at cc; the server had it at timeAt(server bot) -> delay = cc - cs.
	local showLags = {}
	for _, c in delayClient.bot do
		local cs = timeAt(serverBot, c[2])
		if cs and c[2] > rt.x - 240 then
			table.insert(showLags, c[1] - cs)
		end
	end
	p3({
		check = "delay",
		ownSamples = #ownLags,
		ownBodyLate = median(ownLags),
		botSamples = #showLags,
		botShownLate = median(showLags),
		clientLines = #delayClient.own + #delayClient.bot,
		ping = me:GetNetworkPing(),
	})
end

Fixtures.p3Client = p3Client

function Fixtures.piece3Test(spec: { [string]: any })
	if experimentRunning or not botFighter() then
		warn("[STUDY] piece 3 test: busy or no bot")
		return
	end
	experimentRunning = true
	testInput = Vector3.zero
	task.spawn(function()
		local fns = {
			boost = boostTest,
			botpass = botPassTest,
			playerrun = playerRunTest,
			delay = delayTest,
		}
		local fn = fns[spec.kind]
		local ok, err = pcall(fn, spec)
		if not ok then
			warn("[STUDY] piece 3 test failed: " .. tostring(err))
		end
		testInput = nil
		Workspace:SetAttribute("StudyAutoRun", nil)
		Fixtures.resetBot()
		experimentRunning = false
		print("[STUDY-P3-DONE] " .. tostring(spec.kind))
	end)
end

function Fixtures.isExperimentRunning(): boolean
	return experimentRunning
end

function Fixtures.init(h: Hooks)
	hooks = h
	builtRadius = Config.Arena.Radius
	buildArena()
	Fixtures.applyWall()
	spawnBot()
	RunService.PreSimulation:Connect(function(dt: number)
		local t = hooks.now()
		stepBot(t, dt)
		stepBotBoost(t)
		-- Sleep A/B test (piece 2): the Workspace attribute StudyKeepAwake (true/false) switches Drive.KeepAwake for
		-- the server bodies.
		-- Server bodies must stay server-owned. Measured 2026-11-23: the bot had gone back to AUTOMATIC ownership (my
		-- client owned it) although spawned with SetNetworkOwner(nil); the client's simulation then overruled some
		-- server knocks (the "knock never moved" rows). Re-assert every frame and log when it happens.
		for model, d in drives do
			if d.root.Parent and d.root:GetNetworkOwnershipAuto() then
				d.root:SetNetworkOwner(nil)
				print(
					string.format(
						"[STUDY] ownership of %s had gone automatic (pad %s); set back to the server",
						model.Name,
						tostring(d.root:FindFirstChild("StudyKnockPad") ~= nil)
					)
				)
			end
		end
		-- Scripted wall bounce for server bodies (the client does its own player).
		local wcfg = Config.Wall
		if wcfg.Scripted then
			for model, d in drives do
				local f = hooks.fighters[model]
				if not f or (wallCooldown[model] or 0) > t then
					continue
				end
				local v = d.root.AssemblyLinearVelocity
				local nx, nz = WallBounce.ahead(d.root, v.X, v.Z, dt, wcfg.Reach)
				if nx and nz then
					local ox, oz = WallBounce.reflect(wcfg :: any, v.X, v.Z, nx, nz)
					if ox and oz then
						wallCooldown[model] = t + wcfg.Cooldown
						hooks.knock(f, ox, 0, oz, { by = "wall", kind = "wall" })
						print("[STUDY-WALLBOUNCE] " .. HttpService:JSONEncode({
							who = model.Name,
							impact = -(v.X * nx + v.Z * nz),
							before = Vector3.new(v.X, 0, v.Z).Magnitude,
							after = math.sqrt(ox * ox + oz * oz),
						}))
					end
				end
			end
		end
		local awake = Workspace:GetAttribute("StudyKeepAwake")
		if typeof(awake) == "boolean" then
			Config.Drive.KeepAwake = awake
		end
		-- Test dummies (piece 2): same Drive, their own input; they punch through the server's press.
		for model, input in dummyInput do
			local f = hooks.fighters[model]
			local d = drives[model]
			if f and d and not KnockBody.sliding(f.root) then
				local want, punch = input(f.root)
				d:step(Config.Run :: any, Config.Drive :: any, want.X, want.Z, dt, f.boost.active)
				if punch and t >= f.knockedUntil then
					hooks.press(f, t, 0)
				end
			end
		end
	end)
	local last = hooks.now()
	RunService.Heartbeat:Connect(function()
		local t = hooks.now()
		local dt = t - last
		last = t
		stepHazard(t, dt)
		stepCombos(t)
	end)
end

return Fixtures
