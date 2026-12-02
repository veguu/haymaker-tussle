--!strict
-- PunchServer - the server-authoritative punch for the timeline study (Studio scratch place only).
--
-- A client only says "I pressed" (a sequence number, and its clock for measuring). The server rate-limits it,
-- runs the punch's phases on its OWN clock from the moment the press arrives, sweeps the hitbox through the
-- active window, decides hit, trade or cancel, and tells every client. All times are
-- workspace:GetServerTimeNow(), the clock every client can read too.
--
-- Frame order, every Heartbeat:
--   1. record every body's CFrame (server-side history, for speeds and the sweep)
--   2. find every contact due this frame, across all punches, and resolve them in the order they happened
--   3. advance every timeline to now and tell clients about phase changes
-- Log lines start with [STUDY] so they can be filtered from Output.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local HttpService = game:GetService("HttpService")
local Stats = game:GetService("Stats")

local Shared = ReplicatedStorage:WaitForChild("Study")
local Config = require(Shared:WaitForChild("Config"))
local Timeline = require(Shared:WaitForChild("Timeline"))
local Hitbox = require(Shared:WaitForChild("Hitbox"))
local Knockback = require(Shared:WaitForChild("Knockback"))
local RateLimit = require(Shared:WaitForChild("RateLimit"))
local Fixtures = require(script:WaitForChild("Fixtures"))

local P = Config.Punch
local BUILD = "build-1"
print(`[STUDY] PunchServer BUILD {BUILD}`)

local function now(): number
	return Workspace:GetServerTimeNow()
end

-- Remotes ---------------------------------------------------------------------------------------------------
local net = Instance.new("Folder")
net.Name = "StudyNet"
local function remote(name: string): RemoteEvent
	local r = Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = net
	return r
end
local PunchRequest = remote("PunchRequest") -- client -> server: (seq, clientClock)
local PunchReply = remote("PunchReply") -- server -> the presser: (seq, result, serverNow)
local PunchEvent = remote("PunchEvent") -- server -> all: (kind, model, ...)
local Knock = remote("Knock") -- server -> the owner: (vx, vy, vz, seconds)
local Tune = remote("Tune") -- client -> server (Studio only): feel switch and test controls
local Report = remote("Report") -- client -> server (Studio only): a client's measurement line, printed here
local Recoil = remote("Recoil") -- server -> the puncher's owner: (dx, dz, push, damp, seconds, curve)
net.Parent = ReplicatedStorage

-- Piece 2: every feel-switch page's choice, applied here and mirrored to clients as JSON.
local choices: { number } = Config.defaultChoices()
Config.apply(choices)

-- Live settings, mirrored to Workspace attributes so clients predict with the same numbers.
local function publishSettings()
	Workspace:SetAttribute("StudyChoices", HttpService:JSONEncode(choices))
	Workspace:SetAttribute("StudyBotOn", Config.Bot.Enabled)
	Workspace:SetAttribute("StudyBotOffset", Config.Bot.Offset)
	Workspace:SetAttribute("StudyBotMode", Fixtures.botMode)
	Workspace:SetAttribute("StudyHazardOn", Config.Hazard.Enabled)
	Workspace:SetAttribute("StudyBuild", BUILD)
end

-- Fighters --------------------------------------------------------------------------------------------------
type Fighter = {
	model: Model,
	root: BasePart,
	humanoid: Humanoid,
	player: Player?,
	state: Timeline.State,
	history: Hitbox.History,
	bucket: RateLimit.Bucket,
	checkedTo: number, -- how far this punch's sweep has looked
	reached: { [Model]: boolean }, -- targets this punch already resolved
	knockedUntil: number,
	pressSeq: number, -- the seq of the press that started the current punch (0 for buffered or bot)
	costClock: number, -- os.clock seconds spent on this punch (sweep + resolve)
	-- Piece 2
	stagger: Knockback.Stagger,
	watch: Watch?, -- the knock being measured
	hitsTaken: number, -- since this body spawned (or the bot was reset)
	lastHit: { by: string, speed: number, launch: number, mult: number }?,
}

-- Piece 2: every knock is watched by the server from its own position samples until the body is slow again:
-- slide distance, time to control (speed under StopSpeed after MinSeconds), and whether it ended in a ring-out.
export type Watch = {
	at: number,
	x: number,
	z: number,
	launch: number,
	punchSpeed: number,
	mult: number,
	staggerBefore: number,
	by: string,
	kind: string,
	controlAt: number?,
	controlDist: number?,
	peak: number,
}

local fighters: { [Model]: Fighter } = {}

-- Fighters never physically collide with each other (bumps are decided by the server, piece 2).
local PhysicsService = game:GetService("PhysicsService")
pcall(function()
	PhysicsService:RegisterCollisionGroup("StudyFighters")
end)
PhysicsService:CollisionGroupSetCollidable("StudyFighters", "StudyFighters", false)
local function joinGroup(model: Model)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CollisionGroup = "StudyFighters"
		end
	end
	model.DescendantAdded:Connect(function(part)
		if part:IsA("BasePart") then
			part.CollisionGroup = "StudyFighters"
		end
	end)
end

local function addFighter(model: Model, player: Player?)
	local root = model:WaitForChild("HumanoidRootPart", 10) :: BasePart?
	local humanoid = model:WaitForChild("Humanoid", 10) :: Humanoid?
	if not root or not humanoid then
		warn(`[STUDY] {model.Name} has no root or humanoid`)
		return
	end
	if humanoid.RigType ~= Enum.HumanoidRigType.R6 then
		warn(`[STUDY] {model.Name} is {humanoid.RigType.Name}, the study expects R6`)
	end
	fighters[model] = {
		model = model,
		root = root,
		humanoid = humanoid,
		player = player,
		state = Timeline.new(),
		history = Hitbox.history(1),
		bucket = RateLimit.new(P.RequestBurst, now()),
		checkedTo = -math.huge,
		reached = {},
		knockedUntil = -math.huge,
		pressSeq = 0,
		costClock = 0,
		stagger = Knockback.newStagger(),
		watch = nil,
		hitsTaken = 0,
		lastHit = nil,
	}
	joinGroup(model)
	model.Destroying:Connect(function()
		fighters[model] = nil
	end)
	humanoid.Died:Connect(function()
		fighters[model] = nil
	end)
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		addFighter(character, player)
	end)
end)

-- Telling clients -------------------------------------------------------------------------------------------
local stats = {
	requests = 0,
	dropped = 0,
	refused = 0,
	buffered = 0,
	started = 0,
	eventsSent = 0,
	payloadBytes = 0,
}

-- A rough payload size: 1 byte per bool, 8 per number, length+1 per string, 4 per instance ref. Roblox's own
-- per-packet overhead isn't included; the Stats check in report.md measures that separately.
local function payloadSize(...: any): number
	local n = 0
	for i = 1, select("#", ...) do
		local v = select(i, ...)
		local t = typeof(v)
		if t == "number" then
			n += 8
		elseif t == "string" then
			n += #v + 1
		elseif t == "boolean" then
			n += 1
		elseif t == "Instance" then
			n += 4
		end
	end
	return n
end

local function broadcast(kind: string, ...: any)
	stats.eventsSent += 1
	stats.payloadBytes += payloadSize(kind, ...) * #Players:GetPlayers()
	PunchEvent:FireAllClients(kind, ...)
end

local function onTimelineEvents(f: Fighter, events: { Timeline.Event })
	for _, e in events do
		if e.kind == "start" then
			-- A buffered press came out.
			f.checkedTo = -math.huge
			f.reached = {}
			f.pressSeq = 0
			f.costClock = 0
			broadcast(
				"start",
				f.model,
				e.punchId,
				e.at,
				f.state.activeAt,
				f.state.activeEnd,
				0,
				true
			)
			-- How late the frame that threw it was (the punch itself is scheduled at e.at exactly).
			local lag = now() - e.at
			print(
				string.format(
					"[STUDY] buffered start %s punch %d  frame lag %.0f ms",
					f.model.Name,
					e.punchId,
					lag * 1000
				)
			)
			Fixtures.note({
				outcome = "bufferedStart",
				who = f.model.Name,
				punchId = e.punchId,
				frameLag = lag,
			})
		elseif e.kind == "active" then
			broadcast("active", f.model, e.punchId, e.at)
		elseif e.kind == "miss" then
			broadcast("miss", f.model, e.punchId, e.at)
			print(
				string.format(
					"[STUDY] miss %s punch %d  cost %.0f us",
					f.model.Name,
					e.punchId,
					f.costClock * 1e6
				)
			)
		end
	end
end

local function advanceTo(f: Fighter, t: number)
	onTimelineEvents(f, Timeline.advance(P :: any, f.state, t))
end

-- Knockback ---------------------------------------------------------------------------------------------------
type KnockInfo = { launch: number?, punchSpeed: number?, mult: number?, by: string?, kind: string? }

local function printWatch(f: Fighter, w: Watch, restDist: number, ringout: boolean)
	print("[STUDY-KNOCK] " .. HttpService:JSONEncode({
		who = f.model.Name,
		by = w.by,
		kind = w.kind,
		punchSpeed = w.punchSpeed,
		launch = w.launch,
		mult = w.mult,
		staggerBefore = w.staggerBefore,
		peak = w.peak,
		control = w.controlAt,
		controlDist = w.controlDist,
		rest = restDist,
		ringout = ringout,
		startR = math.sqrt(w.x * w.x + w.z * w.z),
		drive = Config.Drive.Mode,
	}))
end

local function knock(f: Fighter, vx: number, vy: number, vz: number, info: KnockInfo?)
	local kb = Config.Knockback
	-- Punches are refused only for the first moment of a slide. Open gap: the server cannot see when the
	-- owning client's slide ends.
	local t = now()
	f.knockedUntil = t + kb.MinSeconds
	local i = info or {}
	if f.watch and not f.watch.controlAt then
		-- A new knock while still sliding: close the old measurement here.
		local w = f.watch
		local p = f.root.Position
		printWatch(f, w, math.sqrt((p.X - w.x) ^ 2 + (p.Z - w.z) ^ 2), false)
	end
	f.watch = {
		at = t,
		x = f.root.Position.X,
		z = f.root.Position.Z,
		launch = i.launch or math.sqrt(vx * vx + vz * vz),
		punchSpeed = i.punchSpeed or 0,
		mult = i.mult or 1,
		staggerBefore = f.stagger.value,
		by = i.by or "?",
		kind = i.kind or "hit",
		controlAt = nil,
		controlDist = nil,
		peak = 0,
	}
	if f.player then
		Knock:FireClient(f.player, vx, vy, vz)
	else
		Fixtures.knockServerBody(f.model, Vector3.new(vx, vy, vz))
	end
end

-- A punch's knock on `f`: stagger multiplier from the meter before this hit, then the meter rises.
local function punchKnock(
	f: Fighter,
	by: Fighter,
	at: number,
	speed: number,
	share: number,
	dx: number,
	dz: number
)
	local kb = Config.Knockback
	local mult = Knockback.staggerHit(Config.Stagger :: any, f.stagger, at)
	local launch = Knockback.strength(kb :: any, speed, share, mult)
	f.hitsTaken += 1
	f.lastHit = { by = by.model.Name, speed = speed, launch = launch, mult = mult }
	knock(f, dx * launch, kb.Up, dz * launch, {
		launch = launch,
		punchSpeed = speed,
		mult = mult,
		by = by.model.Name,
		kind = if share < 1 then "trade" else "hit",
	})
	return launch, mult
end

-- The puncher's recoil (piece 2): straight back from the target.
local function recoil(a: Fighter, dx: number, dz: number)
	local r = Config.Recoil
	if r.Push <= 0 and r.Damp <= 0 then
		return
	end
	if a.player then
		stats.payloadBytes += 6 * 8
		Recoil:FireClient(a.player, dx, dz, r.Push, r.Damp, r.Seconds, r.Curve)
	else
		Fixtures.recoilServerBody(a.model, dx, dz, r.Push, r.Damp, r.Seconds, r.Curve)
	end
end

local function flatLook(cf: CFrame): (number, number)
	local look = cf.LookVector
	return look.X, look.Z
end

-- Contacts ----------------------------------------------------------------------------------------------------
type Contact = { attacker: Fighter, target: Fighter, at: number }

local function punchLive(f: Fighter): boolean
	return f.state.phase == "startup" or f.state.phase == "active"
end

-- Every contact between `from` and `to` for one attacker: the first sweep moment each target is inside the box.
local function findContacts(a: Fighter, from: number, to: number, out: { Contact })
	local times = Hitbox.sweepTimes(from, to, P.SweepStep)
	for model, target in fighters do
		if target == a or a.reached[model] then
			continue
		end
		for _, t in times do
			local acf = Hitbox.at(a.history, t)
			local tcf = Hitbox.at(target.history, t)
			if acf and tcf and Hitbox.contains(P :: any, acf, tcf.Position) then
				table.insert(out, { attacker = a, target = target, at = t })
				break
			end
		end
	end
end

local function resolve(c: Contact)
	local a, b, at = c.attacker, c.target, c.at
	local clock0 = os.clock()
	advanceTo(a, at)
	advanceTo(b, at)
	if not Timeline.isActive(a.state, at) or a.reached[b.model] then
		return
	end
	a.reached[b.model] = true
	-- Does B's own punch, at this same moment, reach A? Only matters if B's punch is live.
	local reachesBack = false
	if punchLive(b) then
		local bcf = Hitbox.at(b.history, at)
		local acf = Hitbox.at(a.history, at)
		reachesBack = bcf ~= nil and acf ~= nil and Hitbox.contains(P :: any, bcf, acf.Position)
	end
	local bPhase, bActiveAt = b.state.phase, b.state.activeAt
	local result, status = Timeline.contact(P :: any, a.state, b.state, at, reachesBack)
	local acf = Hitbox.at(a.history, at) :: CFrame
	local bcf = Hitbox.at(b.history, at) :: CFrame
	local speedA = Hitbox.speed(a.history, 0.1)
	local speedB = Hitbox.speed(b.history, 0.1)
	local kb = Config.Knockback
	if result == "trade" then
		b.reached[a.model] = true
		-- Each is knocked by the OTHER's speed at half the scaling.
		local fax, faz = flatLook(acf)
		local fbx, fbz = flatLook(bcf)
		local bdx, _, bdz = Knockback.velocity(kb :: any, acf.X, acf.Z, bcf.X, bcf.Z, fax, faz, 1)
		local adx, _, adz = Knockback.velocity(kb :: any, bcf.X, bcf.Z, acf.X, acf.Z, fbx, fbz, 1)
		local strengthB = punchKnock(b, a, at, speedA, P.TradeSpeedShare, bdx, bdz)
		local strengthA = punchKnock(a, b, at, speedB, P.TradeSpeedShare, adx, adz)
		local bvx, bvz = bdx * strengthB, bdz * strengthB
		local avx, avz = adx * strengthA, adz * strengthA
		broadcast(
			"land",
			a.model,
			b.model,
			a.state.punchId,
			at,
			"trade",
			bPhase,
			speedA,
			acf.X,
			acf.Z
		)
		Fixtures.noteHit(a.model, b.model, at, "trade")
		Fixtures.note({
			outcome = "trade",
			a = a.model.Name,
			b = b.model.Name,
			bPhase = bPhase,
			throwDue = bActiveAt - at,
			speedA = speedA,
			speedB = speedB,
			launchA = math.sqrt(avx * avx + avz * avz),
			launchB = math.sqrt(bvx * bvx + bvz * bvz),
		})
		print(
			string.format(
				"[STUDY] TRADE %s<->%s at %.3f  B was %s (throw due %+.3f)  speedA %.1f speedB %.1f  |  A launched %.1f (from B's speed x %.2f)  B launched %.1f (from A's speed x %.2f)",
				a.model.Name,
				b.model.Name,
				at,
				bPhase,
				bActiveAt - at,
				speedA,
				speedB,
				math.sqrt(avx * avx + avz * avz),
				P.TradeSpeedShare,
				math.sqrt(bvx * bvx + bvz * bvz),
				P.TradeSpeedShare
			)
		)
	else
		local fax, faz = flatLook(acf)
		local dx, _, dz = Knockback.velocity(kb :: any, acf.X, acf.Z, bcf.X, bcf.Z, fax, faz, 1)
		local strength = punchKnock(b, a, at, speedA, 1, dx, dz)
		-- The puncher's recoil: straight back from the target.
		recoil(a, -dx, -dz)
		broadcast(
			"land",
			a.model,
			b.model,
			a.state.punchId,
			at,
			"hit",
			bPhase,
			speedA,
			acf.X,
			acf.Z
		)
		Fixtures.noteHit(a.model, b.model, at, "hit")
		Fixtures.note({
			outcome = "hit",
			a = a.model.Name,
			b = b.model.Name,
			bPhase = bPhase,
			bStatus = status,
			throwDue = if bPhase == "startup" then bActiveAt - at else nil,
			reachesBack = reachesBack,
			speedA = speedA,
			launch = strength,
		})
		if status == "cancelled" then
			broadcast("cancel", b.model, b.state.punchId, at, "punch")
		end
		print(
			string.format(
				"[STUDY] HIT %s->%s at %.3f  B was %s%s  reachesBack %s  speedA %.1f  launched %.1f",
				a.model.Name,
				b.model.Name,
				at,
				bPhase,
				if bPhase == "startup"
					then string.format(" (throw due %+.3f, %s)", bActiveAt - at, status)
					else "",
				tostring(reachesBack),
				speedA,
				strength
			)
		)
	end
	a.costClock += os.clock() - clock0
end

-- A hazard (not a punch) struck this fighter.
local function hazardHit(f: Fighter, at: number, vel: Vector3)
	advanceTo(f, at)
	local phase = f.state.phase
	local sinceStart = at - f.state.startAt
	local status = Timeline.struck(P :: any, f.state, at, "hazard")
	if status == "cancelled" then
		broadcast("cancel", f.model, f.state.punchId, at, "hazard")
	end
	local kb = Config.Hazard
	local dir = Vector3.new(vel.X, 0, vel.Z)
	dir = if dir.Magnitude > 1e-3 then dir.Unit else Vector3.new(0, 0, 1)
	knock(f, dir.X * kb.Knock, kb.Up, dir.Z * kb.Knock, { by = "hazard", kind = "hazard" })
	print(
		string.format(
			"[STUDY] HAZARD hit %s %.3f s after its punch started, while %s -> %s",
			f.model.Name,
			sinceStart,
			phase,
			status
		)
	)
	Fixtures.note({
		outcome = "hazard",
		b = f.model.Name,
		bPhase = phase,
		bStatus = status,
		sinceStart = sinceStart,
	})
end

-- Pressing ----------------------------------------------------------------------------------------------------
local function press(f: Fighter, at: number, seq: number): Timeline.PressResult
	advanceTo(f, at)
	if at < f.knockedUntil then
		return "refused"
	end
	local result = Timeline.press(P :: any, f.state, at)
	if result == "started" then
		f.checkedTo = -math.huge
		f.reached = {}
		f.pressSeq = seq
		f.costClock = 0
		broadcast(
			"start",
			f.model,
			f.state.punchId,
			f.state.startAt,
			f.state.activeAt,
			f.state.activeEnd,
			seq,
			false
		)
	end
	return result
end

-- `plannedAt` is only sent by the experiment runner's presses, for measuring; it changes nothing.
PunchRequest.OnServerEvent:Connect(
	function(player: Player, seq: any, clientClock: any, plannedAt: any)
		stats.requests += 1
		local t = now()
		local character = player.Character
		local f = character and fighters[character]
		if
			not f
			or typeof(seq) ~= "number"
			or typeof(clientClock) ~= "number"
			or seq ~= seq
			or clientClock ~= clientClock
			or math.abs(clientClock) == math.huge
		then
			stats.dropped += 1
			return
		end
		if not RateLimit.take(f.bucket, t, P.RequestsPerSecond, P.RequestBurst) then
			stats.dropped += 1
			PunchReply:FireClient(player, seq, "dropped", t)
			return
		end
		local clock0 = os.clock()
		local result = press(f, t, seq)
		f.costClock += os.clock() - clock0
		stats[result] += 1
		PunchReply:FireClient(player, seq, result, t)
		-- The client's clock is used for MEASURING only: how long after the click the server started the windup.
		print(
			string.format(
				"[STUDY] press %s seq %d -> %s  arrival delay %.0f ms  ping %.0f ms",
				player.Name,
				seq,
				result,
				(t - clientClock) * 1000,
				player:GetNetworkPing() * 1000
			)
		)
		Fixtures.notePress(
			f.model,
			if typeof(plannedAt) == "number" then plannedAt else nil,
			t,
			result
		)
		Fixtures.onPlayerPressed(f.model, t)
	end
)

-- Tuning (Studio only) -----------------------------------------------------------------------------------------
Tune.OnServerEvent:Connect(function(player: Player, what: any, value: any, ...: any)
	if not RunService:IsStudio() or typeof(what) ~= "string" then
		return
	end
	if what == "choice" and typeof(value) == "number" then
		local pageIndex = value
		local option = select(1, ...)
		local page = Config.Pages[pageIndex]
		if not page or typeof(option) ~= "number" or not page.options[option] then
			return
		end
		choices[pageIndex] = option
		Config.apply(choices)
		Fixtures.applyWall()
		print(
			string.format(
				"[STUDY] choice %s -> %d: %s",
				page.name,
				option,
				page.options[option].label
			)
		)
	elseif what == "botOffset" and typeof(value) == "number" then
		Config.Bot.Offset =
			math.clamp(math.round((Config.Bot.Offset + value) * 1000) / 1000, -0.3, 0.3)
	elseif what == "botToggle" then
		Config.Bot.Enabled = not Config.Bot.Enabled
	elseif what == "botMode" then
		Fixtures.nextBotMode()
	elseif what == "hazardToggle" then
		Config.Hazard.Enabled = not Config.Hazard.Enabled
	elseif what == "bumpDemo" then
		-- Bump demo (piece 2): the bot is launched at the asking player at 55, so its slide bumps into them.
		local me = player.Character and fighters[player.Character]
		local botModel = Workspace:FindFirstChild("SparringBot")
		local b = botModel and fighters[botModel :: Model]
		if me and b then
			local d = me.root.Position - b.root.Position
			local dir = Vector3.new(d.X, 0, d.Z)
			if dir.Magnitude > 0.5 then
				dir = dir.Unit
				-- From its post (~25 studs) a 55 launch stopped short of the player at moderate friction (the owner
				-- "couldnt tell anything"). Put the bot 14 studs away first (a test fixture move), then launch.
				local from = me.root.Position - dir * 14
				b.model:PivotTo(CFrame.lookAt(from, me.root.Position))
				b.root.AssemblyLinearVelocity = Vector3.zero
				task.wait(0.3)
				knock(
					b,
					dir.X * 55,
					0,
					dir.Z * 55,
					{ by = "bump demo", kind = "bumpdemo", launch = 55 }
				)
			end
		end
	elseif what == "experiment" and typeof(value) == "string" then
		Fixtures.startExperiment(value)
	else
		return
	end
	publishSettings()
	print(
		string.format(
			"[STUDY] tune by %s: %s  startup %.2f  grace %.2f  bot %s %s offset %+.2f  hazard %s",
			player.Name,
			tostring(what),
			P.Startup,
			P.TradeGrace,
			Config.Bot.Enabled and "on" or "off",
			Fixtures.botMode,
			Config.Bot.Offset,
			Config.Hazard.Enabled and "on" or "off"
		)
	)
end)

-- Client measurements (Studio only): with several client windows, each has its own Output, so clients send their
-- [STUDY-C] lines here and the server prints them in one place, tagged with the player.
Report.OnServerEvent:Connect(function(player: Player, text: any)
	if not RunService:IsStudio() or typeof(text) ~= "string" or #text > 400 then
		return
	end
	print(string.format("[STUDY-C@%s] %s", player.Name, text))
	Fixtures.noteClient(text)
end)

-- Start an experiment from the Server view (an execute_luau there can't reach this script's modules, but it can
-- set an attribute): Workspace:SetAttribute("StudyRunSpec", '{"kind":"trade",...}').
Workspace:GetAttributeChangedSignal("StudyRunSpec"):Connect(function()
	local spec = Workspace:GetAttribute("StudyRunSpec")
	if RunService:IsStudio() and typeof(spec) == "string" and spec ~= "" then
		Fixtures.startExperiment(spec)
	end
end)

-- Ring-out: logged, then respawned. Stage B adds who knocked them out and how.
local ringOutBusy: { [Model]: boolean } = {}
local function onRingOut(f: Fighter, t: number)
	if ringOutBusy[f.model] then
		return
	end
	ringOutBusy[f.model] = true
	local w = f.watch
	if w then
		printWatch(
			f,
			w,
			math.sqrt((f.root.Position.X - w.x) ^ 2 + (f.root.Position.Z - w.z) ^ 2),
			true
		)
		f.watch = nil
	end
	print("[STUDY-RINGOUT] " .. HttpService:JSONEncode({
		who = f.model.Name,
		at = t,
		hitsTaken = f.hitsTaken,
		stagger = f.stagger.value,
		last = f.lastHit,
	}))
	Fixtures.noteRingOut(f.model)
	if f.player then
		local player = f.player
		-- The flag stays set: this character is replaced. (Clearing it at once logged ~30 ring-outs per fall,
		-- one a frame until the reload landed.)
		task.defer(function()
			player:LoadCharacter()
		end)
	else
		f.hitsTaken = 0
		f.stagger = Knockback.newStagger()
		f.lastHit = nil
		Fixtures.resetServerBody(f.model)
		task.defer(function()
			ringOutBusy[f.model] = nil
		end)
	end
end

-- Piece 2, every frame: stagger recovery, knock measurements, bumps.
local bumpCooldown: { [string]: number } = {}
local lastStep = now()
local function stepPiece2(t: number)
	local dt = math.clamp(t - lastStep, 0, 0.1)
	lastStep = t
	local kb = Config.Knockback
	for _, f in fighters do
		Knockback.staggerRecover(Config.Stagger :: any, f.stagger, t, dt)
		local shown = math.round(f.stagger.value * 10) / 10
		if f.model:GetAttribute("StudyStagger") ~= shown then
			f.model:SetAttribute("StudyStagger", shown)
		end
		local w = f.watch
		if w then
			local speed = Hitbox.speed(f.history, 0.1)
			local elapsed = t - w.at
			local p = f.root.Position
			local dist = math.sqrt((p.X - w.x) ^ 2 + (p.Z - w.z) ^ 2)
			w.peak = math.max(w.peak, speed)
			if
				not w.controlAt
				and (
					elapsed >= kb.MaxSeconds
					or (elapsed >= kb.MinSeconds + 0.05 and speed < kb.StopSpeed)
				)
			then
				w.controlAt = elapsed
				w.controlDist = dist
			end
			if w.controlAt and (speed < 1 or elapsed > w.controlAt + 4) then
				printWatch(f, w, dist, false)
				f.watch = nil
			end
		end
	end
	-- Bumps: a sliding fighter (its knock not yet back under control) meets another.
	local bump = Config.Bump
	if not bump.Enabled then
		return
	end
	for _, s in fighters do
		local w = s.watch
		if not w or w.controlAt then
			continue
		end
		for _, o in fighters do
			if o == s then
				continue
			end
			local key = s.model.Name .. ">" .. o.model.Name
			if (bumpCooldown[key] or 0) > t then
				continue
			end
			local sp, op = s.root.Position, o.root.Position
			if
				(Vector3.new(sp.X, 0, sp.Z) - Vector3.new(op.X, 0, op.Z)).Magnitude > bump.Distance
			then
				continue
			end
			if math.abs(sp.Y - op.Y) > 4 then
				continue
			end
			local _, svx, svz = Hitbox.speed(s.history, 0.05)
			local _, ovx, ovz = Hitbox.speed(o.history, 0.05)
			local nsx, nsz, pox, poz =
				Knockback.bump(bump :: any, sp.X, sp.Z, svx, svz, op.X, op.Z, ovx, ovz)
			if nsx and nsz and pox and poz then
				bumpCooldown[key] = t + bump.PairCooldown
				bumpCooldown[o.model.Name .. ">" .. s.model.Name] = t + bump.PairCooldown
				local before = math.sqrt(svx * svx + svz * svz)
				-- The other body is pushed by what the slider hands it, on top of its own motion.
				local ox, oz = ovx + pox, ovz + poz
				knock(o, ox, 0, oz, { by = s.model.Name, kind = "bumped" })
				knock(s, nsx, 0, nsz, { by = o.model.Name, kind = "bumper" })
				broadcast(
					"bump",
					s.model,
					o.model,
					before,
					math.sqrt(nsx * nsx + nsz * nsz),
					math.sqrt(ox * ox + oz * oz)
				)
				print("[STUDY-BUMP] " .. HttpService:JSONEncode({
					slider = s.model.Name,
					other = o.model.Name,
					before = before,
					sliderAfter = math.sqrt(nsx * nsx + nsz * nsz),
					otherAfter = math.sqrt(ox * ox + oz * oz),
					otherBefore = math.sqrt(ovx * ovx + ovz * ovz),
					preset = string.format(
						"T%.1f K%.1f R%.1f",
						bump.Transfer,
						bump.Keep,
						bump.Rebound
					),
				}))
			end
		end
	end
end

-- The frame loop ----------------------------------------------------------------------------------------------
local frameCost = { total = 0, frames = 0, worst = 0 }

RunService.Heartbeat:Connect(function()
	local clock0 = os.clock()
	local t = now()
	for _, f in fighters do
		if f.root.Parent then
			Hitbox.record(f.history, t, f.root.CFrame)
		end
	end
	stepPiece2(t)
	-- Ring-outs (piece 2): below the kill height, respawn. Players reload; the bot goes back to its post.
	for _, f in fighters do
		if f.root.Parent and f.root.Position.Y < Config.Arena.KillY then
			onRingOut(f, t)
		end
	end

	-- Contacts due this frame, from every live punch, in the order they happened.
	local contacts: { Contact } = {}
	for _, f in fighters do
		local s = f.state
		if (s.phase == "startup" or s.phase == "active") and t >= s.activeAt then
			local from = math.max(f.checkedTo, s.activeAt)
			local to = math.min(t, s.activeEnd)
			if to >= from then
				local c0 = os.clock()
				findContacts(f, from, to, contacts)
				f.costClock += os.clock() - c0
				f.checkedTo = to + 1e-6
			end
		end
	end
	table.sort(contacts, function(x, y)
		return x.at < y.at
	end)
	for _, c in contacts do
		resolve(c)
	end

	for _, f in fighters do
		advanceTo(f, t)
	end

	local cost = os.clock() - clock0
	frameCost.total += cost
	frameCost.frames += 1
	frameCost.worst = math.max(frameCost.worst, cost)
end)

-- Fixtures get the pieces they need.
Fixtures.init({
	addFighter = addFighter,
	fighters = fighters,
	press = press,
	hazardHit = hazardHit,
	now = now,
	publish = publishSettings,
	knock = knock,
	punchKnock = punchKnock,
})
publishSettings()

-- Every 10 s: server cost and network numbers.
task.spawn(function()
	while true do
		task.wait(10)
		local avg = if frameCost.frames > 0 then frameCost.total / frameCost.frames else 0
		print(
			string.format(
				"[STUDY] cost: Heartbeat avg %.1f us worst %.1f us over %d frames | requests %d started %d buffered %d refused %d dropped %d | events %d, payload %d bytes | DataSend %.2f KB/s",
				avg * 1e6,
				frameCost.worst * 1e6,
				frameCost.frames,
				stats.requests,
				stats.started,
				stats.buffered,
				stats.refused,
				stats.dropped,
				stats.eventsSent,
				stats.payloadBytes,
				Stats.DataSendKbps
			)
		)
		frameCost.total, frameCost.frames, frameCost.worst = 0, 0, 0
		Workspace:SetAttribute("StudyStats", HttpService:JSONEncode(stats))
	end
end)
