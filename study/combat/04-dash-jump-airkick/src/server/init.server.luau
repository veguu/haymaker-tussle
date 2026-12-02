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
local BoostMeter = require(Shared:WaitForChild("BoostMeter"))
local Dash = require(Shared:WaitForChild("Dash"))
local Air = require(Shared:WaitForChild("Air"))
local Fixtures = require(script:WaitForChild("Fixtures"))

local P = Config.Punch
local BUILD = "kickfx-27"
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
local BoostRequest = remote("BoostRequest") -- client -> server (piece 3): (on: boolean)
-- Piece 4: client -> server (seq): a Q dash or an arc jump happened on the client; the server checks its cooldown.
local DashRequest = remote("DashRequest")
local JumpRequest = remote("JumpRequest")
local MoveReply = remote("MoveReply") -- server -> the mover: (what, seq, ok, why)
-- Piece 3, second round: client -> server, ~10 a second: (its synced server time, x, z) of its own body, for the
-- live lead (how late this server sees that player). Unreliable: a lost report doesn't matter.
local PosReport = Instance.new("UnreliableRemoteEvent")
PosReport.Name = "PosReport"
PosReport.Parent = net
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
	travel: number, -- piece 3: the last accepted press's trip to the server (arrival - its clock stamp), seconds
	costClock: number, -- os.clock seconds spent on this punch (sweep + resolve)
	-- Piece 2
	stagger: Knockback.Stagger,
	watch: Watch?, -- the knock being measured
	hitsTaken: number, -- since this body spawned (or the bot was reset)
	lastHit: { by: string, speed: number, launch: number, mult: number }?,
	-- Piece 3
	boost: BoostMeter.State,
	boostShown: number, -- the meter value last written to the attribute
	posReports: { { number } }, -- piece 3: waiting to be matched (time, x, z)
	lagSamples: { number },
	liveLag: number?, -- the median of lagSamples once there are LiveLeadMinSamples
	aura: Trail?,
	sweep: Sweep?, -- the current punch's lag compensation and closest approaches (for the miss log)
	overSpeedLogged: number,
	-- Piece 4
	dash: Dash.State,
	air: Air.State,
	kind: "punch" | "kick", -- the move the timeline is running
	moveBucket: RateLimit.Bucket,
	jumpUp: number, -- the take-off vertical speed of the jump the server last accepted (from its own speed measure)
	kickStandY: number?, -- the floor height this kick is judged over (set on its first sweep)
	kickBest: { [Fighter]: KickBest }, -- closest approach per target, for the miss log
}

-- Piece 4: a kick's closest approach to one target: how far outside, when, and where the target sat in the kick's
-- box frame (x right, y up the box, z along the kick: negative = in front), with the lead and the kicker's height.
export type KickBest = {
	outside: number,
	at: number,
	localX: number,
	localY: number,
	localZ: number,
	lead: number,
	rewind: number,
	height: number,
	vy: number,
	raw: number, -- the same moment with no lead and no rewind
}

-- Piece 3: what the sweep of one punch used and saw.
export type Sweep = {
	lead: number,
	rewind: number,
	extra: number,
	ping: number,
	speed: number,
	best: {
		[Model]: {
			outside: number,
			raw: number,
			t: number,
			cf: CFrame,
			tpos: Vector3,
			ahead: number,
			side: number,
			yawLead: number,
		},
	},
	reported: boolean,
	hits: { [Model]: boolean },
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
		history = Hitbox.history(2), -- piece 3: 2 s, so a 0.6 s live lead can still be matched
		bucket = RateLimit.new(P.RequestBurst, now()),
		checkedTo = -math.huge,
		reached = {},
		knockedUntil = -math.huge,
		pressSeq = 0,
		travel = 0,
		costClock = 0,
		stagger = Knockback.newStagger(),
		watch = nil,
		hitsTaken = 0,
		lastHit = nil,
		boost = BoostMeter.new(Config.Boost :: any, now()),
		boostShown = -1,
		posReports = {},
		lagSamples = {},
		liveLag = nil,
		aura = nil,
		sweep = nil,
		overSpeedLogged = -math.huge,
		dash = Dash.new(),
		air = Air.new(),
		kind = "punch",
		moveBucket = RateLimit.new(Config.Dash.RequestBurst + Config.Jump.RequestBurst, now()),
		kickStandY = nil,
		kickBest = {},
		jumpUp = 0,
	}
	-- Piece 3: the boost aura, a PLACEHOLDER until the FX piece. Made by the server so every client sees it; a
	-- trail between two attachments across the shoulders, only on while the server says this fighter is boosting.
	local a0 = Instance.new("Attachment")
	a0.Name = "StudyAura0"
	a0.Position = Vector3.new(0, 1.2, 0.4)
	a0.Parent = root
	local a1 = Instance.new("Attachment")
	a1.Name = "StudyAura1"
	a1.Position = Vector3.new(0, -1.6, 0.4)
	a1.Parent = root
	local trail = Instance.new("Trail")
	trail.Name = "StudyBoostAura"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Lifetime = 0.25
	trail.MinLength = 0.1
	trail.FaceCamera = true
	trail.LightEmission = 1
	trail.Color = ColorSequence.new(Color3.fromRGB(120, 220, 255), Color3.fromRGB(40, 90, 255))
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	trail.Enabled = false
	trail.Parent = root
	fighters[model].aura = trail
	model:SetAttribute("StudyBoosting", false)
	model:SetAttribute("StudyBoostMeter", Config.Boost.Max)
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

-- Piece 4: the numbers of the move this fighter's timeline is running.
local function cfgOf(f: Fighter): any
	return if f.kind == "kick" then Config.Kick else P
end

local function onTimelineEvents(f: Fighter, events: { Timeline.Event })
	for _, e in events do
		if e.kind == "start" then
			-- A buffered press came out.
			f.checkedTo = -math.huge
			f.reached = {}
			f.sweep = nil
			f.kickStandY = nil
			f.kickBest = {}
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
				true,
				f.kind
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
			if f.kind == "kick" then
				-- Piece 4: a kick that missed, with how close each nearby target came to its box.
				local near = {}
				local function r2(x: number): number
					return math.round(x * 100) / 100
				end
				for target, b in f.kickBest do
					if b.outside < 40 then
						near[target.model.Name] = {
							outside = r2(b.outside),
							noLeadOutside = r2(b.raw),
							at = r2(b.at),
							box = { r2(b.localX), r2(b.localY), r2(b.localZ) },
							lead = r2(b.lead),
							rewind = r2(b.rewind),
							height = r2(b.height),
							vy = r2(b.vy),
						}
					end
				end
				print("[STUDY-KICK] " .. HttpService:JSONEncode({
					who = f.model.Name,
					result = "miss",
					outside = near,
					aim = Config.Kick.Aim,
					lunge = Config.Kick.Lunge,
				}))
			end
		end
	end
end

local function advanceTo(f: Fighter, t: number)
	onTimelineEvents(f, Timeline.advance(cfgOf(f), f.state, t))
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
	dz: number,
	bonus: number?
)
	local kb = Config.Knockback
	local mult = Knockback.staggerHit(Config.Stagger :: any, f.stagger, at)
	-- Piece 4: the air kick's landing bonus is added on top (already capped by Kick.BonusCap), never past MaxSpeed.
	local launch =
		math.min(Knockback.strength(kb :: any, speed, share, mult) + (bonus or 0), kb.MaxSpeed)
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
type Contact = {
	attacker: Fighter,
	target: Fighter,
	at: number,
	cf: CFrame,
	tpos: Vector3,
	kick: Air.Contact?,
}

-- Piece 4: the root's standing height over the floor under a body (R6: the root's centre 3 above the soles).
local floorParams = RaycastParams.new()
floorParams.FilterType = Enum.RaycastFilterType.Exclude
local function standY(f: Fighter): number
	local list = {}
	for model in fighters do
		table.insert(list, model)
	end
	floorParams.FilterDescendantsInstances = list
	local p = f.root.Position
	local hit = Workspace:Raycast(p, Vector3.new(0, -80, 0), floorParams)
	return if hit then hit.Position.Y + 3 else p.Y - 80
end

-- Piece 4: the kicker's height and vertical speed over its kick, predicted from the jump and the lunge the server
-- accepted (Air.predict). nil when its jump record is too old to matter.
local function kickHeightAt(f: Fighter): ((number) -> (number, number))?
	if f.air.takeoffAt == -math.huge then
		return nil
	end
	local K = Config.Kick
	local lungeAt = if K.Lunge > 0 then f.state.activeAt else nil
	local lungeVy = -K.Lunge * math.sin(math.rad(K.Pitch))
	local up, at = f.jumpUp, f.air.takeoffAt
	return function(t: number): (number, number)
		return Air.predict(up, at, Workspace.Gravity, Config.Jump.FallExtra, lungeAt, lungeVy, t)
	end
end

local function punchLive(f: Fighter): boolean
	return f.state.phase == "startup" or f.state.phase == "active"
end

-- Piece 3: the lag compensation one punch uses, fixed when its active window starts (Punch.HitMode).
local function sweepFor(a: Fighter): Sweep
	local sw = a.sweep
	if sw and sw.reported == false then
		return sw
	end
	local speed = Hitbox.speed(a.history, 0.1)
	local ping = if a.player then a.player:GetNetworkPing() else 0
	local lead, rewind, extra = Hitbox.compFor(P, a.player ~= nil, a.travel, speed, a.liveLag)
	local fresh: Sweep = {
		lead = lead,
		rewind = rewind,
		extra = extra,
		ping = ping,
		speed = speed,
		best = {},
		reported = false,
		hits = {},
	}
	a.sweep = fresh
	return fresh
end

-- Every contact between `from` and `to` for one attacker: the first sweep moment each target is inside the box.
-- Piece 3: the attacker is LED and the target REWOUND (Hitbox.probe); the closest approach to every target is
-- kept, with what the piece 2 check (no lead, no rewind) would have seen at the same moment, for the miss log.
local function findContacts(a: Fighter, from: number, to: number, out: { Contact })
	if a.kind == "kick" then
		-- Piece 4: the air kick. Same lead and rewind as the punch (sweepFor), its own box along the kick's line.
		local sw = sweepFor(a)
		if not a.kickStandY then
			a.kickStandY = standY(a)
		end
		local targets: { Air.Target } = {}
		for model, target in fighters do
			if target ~= a and not a.reached[model] then
				table.insert(targets, { id = target, history = target.history })
			end
		end
		local found, best = Air.sweep(
			Config.Kick :: any,
			P,
			Hitbox,
			a.history,
			targets,
			from,
			to,
			P.SweepStep,
			sw.lead,
			sw.rewind,
			Workspace.Gravity,
			Config.Jump.FallExtra,
			a.kickStandY :: number,
			kickHeightAt(a)
		)
		for target, b in best do
			local old = a.kickBest[target]
			if old == nil or b.outside < old.outside then
				local g, fe, sy = Workspace.Gravity, Config.Jump.FallExtra, a.kickStandY :: number
				local frame, vy, height = Air.poseAt(
					Config.Kick :: any,
					P,
					Hitbox,
					a.history,
					b.t,
					sw.lead,
					g,
					fe,
					sy,
					kickHeightAt(a)
				)
				local raw = Air.poseAt(Config.Kick :: any, P, Hitbox, a.history, b.t, 0, g, fe, sy)
				local tcf = Hitbox.at(target.history, b.t - sw.rewind)
				local tnow = Hitbox.at(target.history, b.t)
				if frame and tcf and raw and tnow then
					local lp = frame:PointToObjectSpace(tcf.Position)
					a.kickBest[target] = {
						outside = b.outside,
						at = b.t - a.state.activeAt,
						localX = lp.X,
						localY = lp.Y,
						localZ = lp.Z,
						lead = sw.lead,
						rewind = sw.rewind,
						height = height,
						vy = vy,
						raw = Air.outside(Config.Kick :: any, raw, tnow.Position),
					}
				end
			end
		end
		for _, c in found do
			table.insert(
				out,
				{ attacker = a, target = c.id, at = c.at, cf = c.frame, tpos = c.tpos, kick = c }
			)
		end
		return
	end
	local times = Hitbox.sweepTimes(from, to, P.SweepStep)
	local sw = sweepFor(a)
	for model, target in fighters do
		if target == a or a.reached[model] then
			continue
		end
		local best = sw.best[model]
		for _, t in times do
			local outside, cf, tpos =
				Hitbox.probe(P, a.history, target.history, t, sw.lead, sw.rewind, sw.extra)
			if cf and tpos and (not best or outside < best.outside) then
				local raw = Hitbox.probe(P, a.history, target.history, t, 0, 0, 0)
				local lp = cf:PointToObjectSpace(tpos)
				local _, _, yawRate = Hitbox.motionAt(a.history, t, P.LeadWindow)
				best = {
					outside = outside,
					raw = raw,
					t = t,
					cf = cf,
					tpos = tpos,
					ahead = -lp.Z,
					side = lp.X,
					yawLead = math.deg(
						math.clamp(yawRate, -P.LeadMaxYawRate, P.LeadMaxYawRate) * sw.lead
					),
				}
				sw.best[model] = best
			end
			if outside <= 0 and cf and tpos then
				table.insert(out, { attacker = a, target = target, at = t, cf = cf, tpos = tpos })
				break
			end
		end
	end
end

-- Piece 3: once a punch's active window is fully swept, one [STUDY-SWEEP] line per nearby target (hit or miss),
-- and the volume the server tested goes to every client (drawn on V): at the hit, or at the closest approach.
local function reportSweep(a: Fighter)
	local sw = a.sweep
	if not sw or sw.reported then
		return
	end
	sw.reported = true
	local s = a.state
	for model, best in sw.best do
		local target = fighters[model]
		local hit = sw.hits[model] == true
		if not hit and best.outside > 40 then
			continue
		end
		local speedB = if target then Hitbox.speed(target.history, 0.1) else 0
		print("[STUDY-SWEEP] " .. HttpService:JSONEncode({
			a = a.model.Name,
			b = model.Name,
			result = if hit then "hit" else "miss",
			outside = math.round(best.outside * 100) / 100,
			piece2Outside = math.round(best.raw * 100) / 100,
			at = math.round((best.t - s.activeAt) * 1000) / 1000,
			lead = sw.lead,
			rewind = math.round(sw.rewind * 1000) / 1000,
			extra = math.round(sw.extra * 100) / 100,
			ping = math.round(sw.ping * 1000),
			travelMs = math.round(a.travel * 1000),
			liveLagMs = if a.liveLag then math.round(a.liveLag * 1000) else nil,
			speedA = math.round(sw.speed * 10) / 10,
			speedB = math.round(speedB * 10) / 10,
			mode = P.HitMode,
			ahead = math.round(best.ahead * 10) / 10,
			side = math.round(best.side * 10) / 10,
			yawLead = math.round(best.yawLead),
		}))
		local vcf, vsize = Hitbox.volume(P :: any, best.cf, sw.extra)
		PunchEvent:FireAllClients(
			"tested",
			a.model,
			model,
			vcf,
			vsize,
			best.tpos,
			hit,
			best.outside
		)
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
	if a.sweep then
		a.sweep.hits[b.model] = true
	end
	-- Does B's own punch, at this same moment, reach A? Only matters if B's punch is live. Piece 3: judged with B's
	-- own compensation.
	local reachesBack = false
	if punchLive(b) then
		local bsw = sweepFor(b)
		if b.kind == "kick" then
			-- Piece 4: B is kicking: its own kick box, posed from B alone.
			local frame = Air.poseAt(
				Config.Kick :: any,
				P,
				Hitbox,
				b.history,
				at,
				bsw.lead,
				Workspace.Gravity,
				Config.Jump.FallExtra,
				b.kickStandY or standY(b),
				kickHeightAt(b)
			)
			local apos = Hitbox.at(a.history, at - bsw.rewind)
			reachesBack = frame ~= nil
				and apos ~= nil
				and Air.outside(Config.Kick :: any, frame, (apos :: CFrame).Position) <= 0
		else
			reachesBack = Hitbox.probe(P, b.history, a.history, at, bsw.lead, bsw.rewind, bsw.extra)
				<= 0
		end
	end
	local bPhase, bActiveAt = b.state.phase, b.state.activeAt
	local result, status = Timeline.contact(cfgOf(a), a.state, b.state, at, reachesBack)
	-- Piece 3: the knock's direction comes from the poses the hit was judged on (attacker led, target rewound).
	local acf = c.cf
	local bcf = (Hitbox.at(b.history, at) :: CFrame).Rotation + c.tpos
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
		-- Piece 4: an air kick's landing bonus, from where the server judged the kicker (led, height included).
		local bonus = 0
		local kick = c.kick
		if kick then
			local g = Workspace.Gravity + (if kick.vy < 0 then Config.Jump.FallExtra else 0)
			local toGround = Air.timeToGround(kick.height, kick.vy, g)
			local airborne = kick.height > 0.05
			bonus = Air.landingBonus(Config.Kick :: any, airborne, toGround, math.max(-kick.vy, 0))
			print("[STUDY-KICK] " .. HttpService:JSONEncode({
				who = a.model.Name,
				b = b.model.Name,
				result = "hit",
				height = math.round(kick.height * 100) / 100,
				vy = math.round(kick.vy * 10) / 10,
				toGround = math.round(toGround * 1000) / 1000,
				window = Config.Kick.BonusWindow,
				bonus = math.round(bonus * 10) / 10,
				cap = Config.Kick.BonusCap,
				speedA = math.round(speedA * 10) / 10,
				aim = Config.Kick.Aim,
				lunge = Config.Kick.Lunge,
			}))
		end
		local strength = punchKnock(b, a, at, speedA, 1, dx, dz, bonus)
		-- The puncher's recoil: straight back from the target (not for a kick in the air).
		if not kick then
			recoil(a, -dx, -dz)
		end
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
local function press(
	f: Fighter,
	at: number,
	seq: number,
	kind: ("punch" | "kick")?
): Timeline.PressResult
	advanceTo(f, at)
	if at < f.knockedUntil then
		return "refused"
	end
	-- Piece 4 (User rule): the kick only in the air, as the SERVER sees it (its own jump record and samples).
	local k: "punch" | "kick" = kind or "punch"
	if k == "kick" and not Air.canKick(f.air) then
		print(
			string.format(
				'[STUDY-KICK] {"who":"%s","result":"refused: not airborne"}',
				f.model.Name
			)
		)
		return "refused"
	end
	local result = Timeline.press(if k == "kick" then Config.Kick :: any else P :: any, f.state, at)
	if result ~= "refused" then
		f.kind = k
	end
	if result == "started" then
		f.checkedTo = -math.huge
		f.reached = {}
		f.sweep = nil
		f.kickStandY = nil
		f.kickBest = {}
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
			false,
			f.kind
		)
	end
	return result
end

-- `plannedAt` is only sent by the experiment runner's presses, for measuring; it changes nothing.
PunchRequest.OnServerEvent:Connect(
	function(player: Player, seq: any, clientClock: any, plannedAt: any, kindArg: any)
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
		local result = press(f, t, seq, if kindArg == "kick" then "kick" else "punch")
		if result == "started" or result == "buffered" then
			f.travel = math.clamp(t - clientClock, 0, P.TravelCap)
		end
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

-- Piece 4: the Q dash and the arc jump. The client moves at once (physics on its own body); the server checks the
-- cooldown on its OWN clock (arrival times, a little slack for jitter) behind a rate limit, logs it, and tells
-- every client (for the other players' VFX). A refusal is logged and told to the mover; the study doesn't pull the
-- body back (open gap: the real game decides what a refused dash costs).
local function moveRequest(player: Player, seq: any, what: "dash" | "jump")
	local t = now()
	local character = player.Character
	local f = character and fighters[character]
	if not f or typeof(seq) ~= "number" or seq ~= seq then
		stats.dropped += 1
		return
	end
	local rate = Config.Dash.RequestsPerSecond + Config.Jump.RequestsPerSecond
	local burst = Config.Dash.RequestBurst + Config.Jump.RequestBurst
	local ok, why = false, nil :: string?
	local speed = Hitbox.speed(f.history, 0.1)
	if not RateLimit.take(f.moveBucket, t, rate, burst) then
		why = "rate limit"
	elseif what == "dash" then
		local early = f.dash.readyAt - t
		if t < f.knockedUntil then
			why = "knocked"
		elseif Dash.serverAccept(Config.Dash :: any, f.dash, t) then
			ok = true
			-- Proposal ("Dash + punch" page): the dash ends a missed punch's recovery.
			if Config.Dash.CancelMissRecovery then
				advanceTo(f, t)
				if f.state.phase == "recovery" and f.state.outcome == "miss" then
					f.state.phase = "idle"
					f.state.readyAt = t
				end
			end
		else
			why =
				string.format("cooldown: %.2f s early (slack %.2f)", early, Config.Dash.ServerSlack)
		end
	else
		local early = f.air.readyAt - t
		if Air.serverJump(Config.Jump :: any, f.air, t) then
			ok = true
			local _, up = Air.launch(Config.Jump :: any, speed, 0, -1)
			f.jumpUp = up
		else
			why =
				string.format("cooldown: %.2f s early (slack %.2f)", early, Config.Jump.ServerSlack)
		end
	end
	MoveReply:FireClient(player, what, seq, ok, why)
	if ok then
		broadcast(what, f.model, t)
	end
	print("[STUDY-MOVE] " .. HttpService:JSONEncode({
		who = player.Name,
		what = what,
		seq = seq,
		ok = ok,
		why = why,
		speed = math.round(speed * 10) / 10,
		count = if what == "dash" then f.dash.count else f.air.count,
	}))
end
DashRequest.OnServerEvent:Connect(function(player: Player, seq: any)
	moveRequest(player, seq, "dash")
end)
JumpRequest.OnServerEvent:Connect(function(player: Player, seq: any)
	moveRequest(player, seq, "jump")
end)

-- Piece 4: the server's own view of who is in the air: a jump it accepted, until its samples see the body come back
-- down (raycast to the floor). Kicks are refused outside it.
local function stepAir(t: number)
	for _, f in fighters do
		local a = f.air
		if a.airborne and f.root.Parent then
			local was, seen = a.airborne, a.seenUp
			Air.serverSample(a, t, f.root.Position.Y - standY(f), 0.6, 0.3, 1.2)
			if was and not a.airborne then
				print(
					string.format(
						"[STUDY-MOVE] %s landed (server) %.2f s after its jump arrived, seen up: %s",
						f.model.Name,
						t - a.takeoffAt,
						tostring(seen)
					)
				)
			end
		end
	end
end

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
		Fixtures.applyArena()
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
	elseif what == "botBoost" then
		Fixtures.toggleBotBoost()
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

-- Piece 3 (Studio only): a test can override Punch numbers, e.g. '{"LeadMaxYawRate":0}'; "" puts the defaults back.
local punchDefaults = table.clone(P)
Workspace:GetAttributeChangedSignal("StudyPunchOverride"):Connect(function()
	local text = Workspace:GetAttribute("StudyPunchOverride")
	if not RunService:IsStudio() then
		return
	end
	for k, v in punchDefaults do
		(P :: any)[k] = v
	end
	Config.apply(choices)
	local ok, over = pcall(
		HttpService.JSONDecode,
		HttpService,
		if typeof(text) == "string" and text ~= "" then text else "{}"
	)
	if ok and typeof(over) == "table" then
		for k, v in over do
			if typeof(v) == "number" or typeof(v) == "string" then
				(P :: any)[k] = v
			end
		end
	end
	print("[STUDY] punch override: " .. tostring(text))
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

-- Live lead (piece 3, second round) ------------------------------------------------------------------------------
-- Each player reports where its body is (its own synced time, x, z). Once the server's record has had time to pass
-- that spot, the moment it did gives that player's delay. The median of the last 15 is their lead.
PosReport.OnServerEvent:Connect(function(player: Player, tc: any, x: any, z: any)
	local character = player.Character
	local f = character and fighters[character]
	if not f or typeof(tc) ~= "number" or typeof(x) ~= "number" or typeof(z) ~= "number" then
		return
	end
	if tc ~= tc or x ~= x or z ~= z or #f.posReports > 30 then
		return
	end
	table.insert(f.posReports, { tc, x, z })
end)

local function median(list: { number }): number
	local copy = table.clone(list)
	table.sort(copy)
	return copy[math.ceil(#copy / 2)]
end

local function stepLiveLag(t: number)
	for _, f in fighters do
		local reports = f.posReports
		while #reports > 0 and t - reports[1][1] > P.LeadCap + 0.3 do
			local r = table.remove(reports, 1) :: { number }
			local lag = Hitbox.lagOf(f.history, r[1], r[2], r[3], 1.5, 15)
			if lag and lag > -0.05 and lag < P.LeadCap + 0.2 then
				table.insert(f.lagSamples, lag)
				if #f.lagSamples > 15 then
					table.remove(f.lagSamples, 1)
				end
				if #f.lagSamples >= P.LiveLeadMinSamples then
					f.liveLag = median(f.lagSamples)
					f.model:SetAttribute("StudyLag", math.round(f.liveLag * 1000))
				end
			end
		end
	end
end

-- Boost (piece 3) ---------------------------------------------------------------------------------------------
-- The server owns every meter. A client asks "on" / "off"; the server starts only on a meter with at least
-- MinStart, drains it, stops it at empty, and tells everyone through the character's attributes (StudyBoosting,
-- StudyBoostMeter). The client's running only boosts while StudyBoosting is true (after a short prediction).
local function setBoosting(f: Fighter, on: boolean, why: string)
	f.model:SetAttribute("StudyBoosting", on)
	if f.aura then
		f.aura.Enabled = on
	end
	print(
		string.format(
			"[STUDY-BOOST] %s %s (%s) meter %.1f",
			f.model.Name,
			if on then "ON" else "off",
			why,
			f.boost.meter
		)
	)
end

local function boostRequest(f: Fighter, on: boolean, t: number): string
	local cfg = Config.Boost :: any
	if on then
		if not cfg.Enabled then
			return "off"
		end
		local result = BoostMeter.start(cfg, f.boost, t)
		if result == "started" then
			setBoosting(f, true, "request")
		elseif result == "empty" then
			print(
				string.format("[STUDY-BOOST] %s refused: meter %.1f", f.model.Name, f.boost.meter)
			)
		end
		return result
	end
	if f.boost.active then
		BoostMeter.stop(cfg, f.boost, t)
		setBoosting(f, false, "released")
	end
	return "stopped"
end

local boostBuckets: { [Player]: RateLimit.Bucket } = {}
BoostRequest.OnServerEvent:Connect(function(player: Player, on: any)
	local character = player.Character
	local f = character and fighters[character]
	if not f or typeof(on) ~= "boolean" then
		return
	end
	local t = now()
	local bucket = boostBuckets[player]
	if not bucket then
		bucket = RateLimit.new(6, t)
		boostBuckets[player] = bucket
	end
	if not RateLimit.take(bucket, t, 10, 6) then
		return
	end
	boostRequest(f, on, t)
end)
Players.PlayerRemoving:Connect(function(player)
	boostBuckets[player] = nil
end)

local function stepBoost(t: number)
	local cfg = Config.Boost :: any
	for _, f in fighters do
		if BoostMeter.update(cfg, f.boost, t) then
			setBoosting(f, false, "empty")
		end
		local shown = math.round(f.boost.meter)
		if shown ~= f.boostShown then
			f.boostShown = shown
			f.model:SetAttribute("StudyBoostMeter", shown)
		end
		-- How a free boost would show: a player measured (by the server's own samples) well over the run's top
		-- speed while the server says not boosting and not sliding. Logged only, at most once a second.
		if f.player and not f.boost.active and t - f.overSpeedLogged > 1 then
			local speed = Hitbox.speed(f.history, 0.2)
			if
				speed > Config.Run.MaxSpeed * cfg.OverSpeedSlack
				and f.watch == nil -- not in a knock slide (the server watches every knock)
				and t - f.boost.stoppedAt > 1
				-- Piece 4: a dash or a jump is meant to go over the top speed for a moment.
				and t - f.dash.startAt > 1.2
				and not f.air.airborne
				and t - f.air.landedAt > 1
			then
				f.overSpeedLogged = t
				print(
					string.format(
						"[STUDY-OVERSPEED] %s at %.1f studs/s, not boosting (top %.0f)",
						f.model.Name,
						speed,
						Config.Run.MaxSpeed
					)
				)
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
	stepAir(t)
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
			-- Just inside the window's end: a contact AT activeEnd is already "recovery" and was dropped (measured: a
			-- "miss" with the target 0.09 inside the box).
			local to = math.min(t, s.activeEnd - 1e-6)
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
	-- Piece 3: the miss log and the tested volume, once a punch's active window is fully swept.
	for _, f in fighters do
		if f.sweep and not f.sweep.reported and t >= f.state.activeEnd then
			reportSweep(f)
		end
	end
	stepBoost(t)
	stepLiveLag(t)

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
	boostRequest = boostRequest,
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
