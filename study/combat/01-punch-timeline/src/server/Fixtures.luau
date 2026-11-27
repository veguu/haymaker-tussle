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

local Fixtures = {}
Fixtures.botMode = "rhythm" :: "rhythm" | "mirror"

type Hooks = {
	addFighter: (Model, Player?) -> (),
	fighters: { [Model]: any },
	press: (any, number, number) -> any,
	hazardHit: (any, number, Vector3) -> (),
	now: () -> number,
	publish: () -> (),
}
local hooks: Hooks

local bot: Model? = nil
local experimentRunning = false

-- Arena ------------------------------------------------------------------------------------------------------
local function buildArena()
	local folder = Instance.new("Folder")
	folder.Name = "StudyArena"
	local a = Config.Arena
	local floor = Instance.new("Part")
	floor.Name = "Floor"
	floor.Anchored = true
	floor.Size = Vector3.new(a.Size, a.Height, a.Size)
	floor.Position = Vector3.new(0, -a.Height / 2, 0)
	floor.Material = Enum.Material.SmoothPlastic
	floor.Color = Color3.fromRGB(150, 150, 150)
	floor.TopSurface = Enum.SurfaceType.Smooth
	floor.Parent = folder
	-- Lines every 4 studs so distances read in captures.
	for i = -a.Size / 2 + 4, a.Size / 2 - 4, 4 do
		local line = Instance.new("Part")
		line.Anchored = true
		line.CanCollide = false
		line.CanQuery = false
		line.Size = Vector3.new(0.1, 0.02, a.Size)
		line.Position = Vector3.new(i, 0.01, 0)
		line.Color = Color3.fromRGB(120, 120, 120)
		line.Material = Enum.Material.SmoothPlastic
		line.Parent = folder
	end
	local spawn = Instance.new("SpawnLocation")
	spawn.Anchored = true
	spawn.Size = Vector3.new(6, 0.2, 6)
	spawn.Position = Vector3.new(0, 0.1, 12)
	spawn.Transparency = 0.5
	spawn.CanCollide = false
	spawn.Neutral = true
	spawn.Parent = folder
	local h = Config.Hazard
	local cannon = Instance.new("Part")
	cannon.Name = "HazardCannon"
	cannon.Anchored = true
	cannon.Size = Vector3.new(3, 3, 3)
	cannon.Position = Vector3.new(h.Cannon.x, h.Cannon.y, h.Cannon.z)
	cannon.Color = Color3.fromRGB(200, 120, 40)
	cannon.Parent = folder
	folder.Parent = Workspace
end

-- Bot ----------------------------------------------------------------------------------------------------------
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
	humanoid.Died:Connect(function()
		task.wait(1)
		model:Destroy()
		spawnBot()
	end)
end

function Fixtures.knockBot(humanoid: Humanoid, root: BasePart, velocity: Vector3)
	KnockBody.apply(humanoid, root, velocity, Config.Knockback :: any)
end

local function nearestPlayerRoot(from: Vector3): BasePart?
	local best, bestDist = nil, math.huge
	for _, player in Players:GetPlayers() do
		local character = player.Character
		-- lihfolk-ignore: findfirstchild-chain -- the result is nil-checked on the next line
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then
			local d = (root.Position - from).Magnitude
			if d < bestDist then
				best, bestDist = root, d
			end
		end
	end
	return best
end

local lastBeat = -1
local function stepBot(t: number)
	local model = bot
	local f = model and hooks.fighters[model]
	if not f or experimentRunning then
		return
	end
	local root: BasePart = f.root
	if t < f.knockedUntil or KnockBody.sliding(root) then
		return
	end
	-- Fall off the map: back to the post.
	if root.Position.Y < -30 then
		model:PivotTo(postCFrame())
		root.AssemblyLinearVelocity = Vector3.zero
	end
	local post = postCFrame().Position
	local flatFromPost = Vector3.new(root.Position.X - post.X, 0, root.Position.Z - post.Z)
	-- Walk home with per-frame input. (MoveTo never moved it: setting the root's CFrame every frame to face
	-- the player cancels a MoveTo walk. Measured 2026-11-23: WalkToPoint set, MoveDirection zero.)
	local home = flatFromPost.Magnitude > 2
	f.humanoid:Move(if home then -flatFromPost.Unit else Vector3.zero, false)
	-- Face the way it walks while going home, else the nearest player.
	local target = nearestPlayerRoot(root.Position)
	if home then
		local pos = root.Position
		root.CFrame = CFrame.lookAt(pos, pos - flatFromPost.Unit)
	elseif target then
		local pos = root.Position
		local aim = Vector3.new(target.Position.X, pos.Y, target.Position.Z)
		if (aim - pos).Magnitude > 0.5 then
			root.CFrame = CFrame.lookAt(pos, aim)
		end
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
					local flat = Vector3.new(d.X, 0, d.Z)
					if flat.Magnitude > 0.1 then
						humanoid:Move(flat.Unit, false)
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

function Fixtures.isExperimentRunning(): boolean
	return experimentRunning
end

function Fixtures.init(h: Hooks)
	hooks = h
	buildArena()
	spawnBot()
	local last = hooks.now()
	RunService.Heartbeat:Connect(function()
		local t = hooks.now()
		local dt = t - last
		last = t
		stepBot(t)
		stepHazard(t, dt)
	end)
end

return Fixtures
