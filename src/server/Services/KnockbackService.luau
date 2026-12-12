--!strict
-- KnockbackService - decides knockback for punches and bumps, and sends it to whoever
-- owns the body: the player's own client, or the dummy service for dummies.
--
-- Players don't solid-collide with each other. Solid collisions between client-owned
-- characters are the known route to accidental launches and fling cheats, so contact is
-- a server decision here: two characters closing fast both get a shove, well under a propel,
-- along the line they collided on. The faster one has a small edge. Core/Combat.bumpOutcome decides it.
--
-- KNOWN GAP: a cheating client could ignore a knockback sent to it, or fly. Both are WATCHED (below), never acted on: a
-- line in the server's log for someone who keeps doing it. Snapping players back would punish bad connections first.

local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local BumpPredict = require(ReplicatedStorage.Shared.BumpPredict)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local KoCall = require(ReplicatedStorage.Shared.Config.KoCall)
local KoPredict = require(ReplicatedStorage.Shared.Core.KoPredict)
local Round = require(ReplicatedStorage.Shared.Core.Round)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Combatants = require(script.Parent.Parent.Combatants)

local cfg = GameConfig.Knockback
local staggerCfg = GameConfig.Stagger
local COLLISION_GROUP = "HT_Characters"
-- How often pairs are checked. A crossing too fast to be seen inside the bump distance is still caught,
-- because each check also looks along the path since the last one (Combat.stepBumpPair).
local BUMP_CHECK_SECONDS = 0.05
-- THE WALL STICK (CombatConfig.Knock.WallStick*): a player's client says its knock stuck it in a wall. It counts only
-- this soon after a knock was sent to them, once per WALL_STUCK_GAP, and only with a wall really beside them.
local WALL_STUCK_AFTER_KNOCK = 1.5
local WALL_STUCK_GAP = 0.5
local WALL_STUCK_REACH = 4.5
local WALL_STUCK_PATIENCE = 0.5
local lastKnockAt: { [Player]: number } = setmetatable({}, { __mode = "k" }) :: any
local lastStuckAt: { [Player]: number } = setmetatable({}, { __mode = "k" }) :: any

local KnockbackService = Knit.CreateService({
	Name = "KnockbackService",
})

-- Per pair, what the last check saw (Combat.BumpPair), keyed by the pair in a fixed order.
local bumpPairs: { [Model]: { [Model]: Combat.BumpPair } } = {}
-- A bump that qualified while one of the pair was mid-swing waits here for the swing to be decided.
type Deferred = {
	at: number,
	closing: number,
	lineX: number,
	lineZ: number,
	ax: number,
	az: number,
	bx: number,
	bz: number,
}
local deferred: { [Model]: { [Model]: Deferred } } = {}
-- A dash goes from a creep to full speed in a tenth of a second. The audit's usual velocity is an
-- average over about 0.2 s, so for the first third of a dash it would still read as slow. Collisions
-- also measure over this much shorter stretch, still from positions the server saw itself.
local DASH_SPEED_WINDOW = 0.08

-- How fast this body is really going right now: the faster of the short measure and the usual one.
local function velocityOf(audit: any, dasher: Model, root: BasePart): (number, number)
	local vx, vz = audit:GetVelocity(dasher)
	local past = audit:PositionAt(dasher, DASH_SPEED_WINDOW)
	if past then
		local sx = (root.Position.X - past.X) / DASH_SPEED_WINDOW
		local sz = (root.Position.Z - past.Z) / DASH_SPEED_WINDOW
		if sx * sx + sz * sz > vx * vx + vz * vz then
			return sx, sz
		end
	end
	return vx, vz
end

local function setGroup(part: Instance)
	if part:IsA("BasePart") then
		part.CollisionGroup = COLLISION_GROUP
	end
end

--- Puts a character in the no-collide group, including parts added to it later.
function KnockbackService:RegisterBody(model: Model)
	for _, descendant in model:GetDescendants() do
		setGroup(descendant)
	end
	model.DescendantAdded:Connect(setGroup)
end

-- Of a player's last WATCH_LAUNCHES strong launches, how many barely moved them.
local WATCH_SPEED = 60
local WATCH_SECONDS = 0.5
local WATCH_LAUNCHES, WATCH_IGNORED = 8, 7
local watched: { [Player]: { launches: number, ignored: number } } = setmetatable(
	{},
	{ __mode = "k" }
) :: any
local function watchLaunch(player: Player, target: Model, x: number, z: number)
	local speed = math.sqrt(x * x + z * z)
	local root = Combatants.rootOf(target)
	if speed < WATCH_SPEED or not root then
		return
	end
	local from = root.Position
	task.delay(WATCH_SECONDS + player:GetNetworkPing(), function()
		if not root.Parent or player.Character ~= target then
			return
		end
		local moved = root.Position - from
		local along = (moved.X * x + moved.Z * z) / speed
		local seen = watched[player] or { launches = 0, ignored = 0 }
		watched[player] = seen
		seen.launches += 1
		if along < speed * WATCH_SECONDS * 0.1 then
			seen.ignored += 1
		end
		if seen.launches >= WATCH_LAUNCHES then
			if seen.ignored >= WATCH_IGNORED then
				warn(
					`[Watch] {player.Name} ({player.UserId}) hardly moved in {seen.ignored} of {seen.launches} launches`
				)
			end
			seen.launches, seen.ignored = 0, 0
		end
	end)
end

-- Up in the air over nothing and not coming down, for FLY_SECONDS in a row.
local FLY_SECONDS = 6
local aloft: { [Player]: { y: number, seconds: number } } = setmetatable({}, { __mode = "k" }) :: any

-- THE KNOCK LOCK (Core/Moves.knockLockShortest, Config/CombatConfig.Knock): the last hit's launch on each body.
local lastHit: { [Model]: { at: number, speed: number } } = setmetatable({}, { __mode = "k" }) :: any
local knockCfg: any = (CombatConfig :: any).Knock
local moveCfg: any = (CombatConfig :: any).Movement
local function watchFlying()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and Combatants.rootOf(character)
		local last = aloft[player]
		if
			not character
			or not root
			or player:GetAttribute("HT_InRound") ~= true
			or player:GetAttribute("HT_AdminGuard") == true
			or character:GetAttribute("HT_Ultimate") ~= nil
			or character:GetAttribute("HT_Spectating") ~= nil
		then
			aloft[player] = nil
			continue
		end
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { character }
		local y = root.Position.Y
		local held = last ~= nil
			and y > last.y - 3
			and workspace:Raycast(root.Position, Vector3.new(0, -25, 0), params) == nil
		local seconds = if held and last then last.seconds + 1 else 0
		if seconds == FLY_SECONDS then
			warn(`[Watch] {player.Name} ({player.UserId}) has been up in the air for {seconds} s`)
		end
		aloft[player] = { y = y, seconds = seconds }
	end
end

--- Is this fighter still inside a hit's knock lock, so that a dash or a jump from them is refused? Only for as long
--- as no fair client could be out of it, and only while the server still sees the body travelling (`speed`, its own
--- measure): a body a wall has stopped is free. The body's owner keeps the real lock (MovementController).
function KnockbackService:KnockLocked(model: Model, now: number, speed: number): boolean
	local hit = lastHit[model]
	if not hit or not (speed > knockCfg.FreeSpeed) then
		return false
	end
	local fastest = moveCfg.KnockbackDecay + moveCfg.KnockbackResist * moveCfg.Acceleration
	return now - hit.at < Moves.knockLockShortest(knockCfg, hit.speed, fastest)
end

-- THE KO HIT (Core/KoPredict, Config/KoCall; the owner: "Predict at the hit"): a launch of a fighter standing in the
-- round that will carry them off the oval if they do nothing tells every client at once, and they play crit_hit.
local koCalledAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local koPhys: KoPredict.Physics? = nil
local function callKo(self: any, target: Model, x: number, z: number, up: number, airUp: number)
	local round = Knit.GetService("RoundService")
	if not round:IsStanding(target) then
		return
	end
	local root = Combatants.rootOf(target)
	if not root then
		return
	end
	if not koPhys then
		-- the same merged numbers the bodies' owners move by (MovementController): CombatConfig over GameConfig
		local move: any = (CombatConfig :: any).movementSettings((GameConfig :: any).Movement)
		koPhys = {
			groundDecay = move.KnockbackDecay,
			airDecay = move.KnockbackAirDecay,
			gravity = workspace.Gravity,
			maxSpeed = move.KnockbackMaxSpeed,
		}
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { target }
	local grounded = workspace:Raycast(root.Position, Vector3.new(0, -4.5, 0), params) ~= nil
	local live = ActiveArena.get()
	local semiX, semiZ = Round.semiAxes(live)
	local oval = { cx = live.CenterX, cz = live.CenterZ, semiX = semiX, semiZ = semiZ }
	local pos = root.Position
	local lift = if grounded then up else airUp
	if
		not KoPredict.carriesOut(
			koPhys :: KoPredict.Physics,
			oval,
			pos.X,
			pos.Z,
			x,
			z,
			lift,
			KoCall.Margin
		)
	then
		return
	end
	local now = os.clock()
	if not KoPredict.shouldCall(koCalledAt[target], now, KoCall.Gap) then
		return
	end
	koCalledAt[target] = now
	self._koHit:FireAllClients(target)
end

--- Launches a target. `up` applies if it's on the ground, `airUp` if it's in the air.
--- `speedKeep` is the share of running speed it keeps; left out, the normal hit rule applies.
--- `selfRecoil` marks what a punch costs its own thrower, which isn't a hit and works differently in
--- the air. The body's owner decides that, because only it really knows whether it's in the air.
function KnockbackService:Launch(
	target: Model,
	x: number,
	z: number,
	up: number,
	airUp: number,
	speedKeep: number?,
	selfRecoil: boolean?
)
	local player = Combatants.playerOf(target)
	if player and player:GetAttribute("HT_AdminGuard") == true then
		return -- the admin panel's "no knockback" (AdminService sets it, the owner only)
	end
	if FeelTap.on then
		FeelTap.note("launch", {
			who = target.Name,
			x = x,
			z = z,
			up = up,
			airUp = airUp,
			own = selfRecoil or nil, -- what a punch costs its own thrower, not a hit
		})
	end
	if not selfRecoil then
		local ok, err = pcall(callKo, self, target, x, z, up, airUp) -- a sound cue: never in the way of the launch
		if not ok then
			warn(`[KoHit] {err}`)
		end
	end
	if player then
		self._remote:FireClient(player, Vector3.new(x, up, z), airUp, speedKeep, selfRecoil)
		lastKnockAt[player] = os.clock()
		if not selfRecoil then
			watchLaunch(player, target, x, z)
			lastHit[target] = { at = os.clock(), speed = math.sqrt(x * x + z * z) }
		end
	else
		Knit.GetService("DummyService"):ApplyKnockback(target, x, z, up, airUp, speedKeep)
	end
end

local function pairState(a: Model, b: Model): Combat.BumpPair
	bumpPairs[a] = bumpPairs[a] or {}
	local state = bumpPairs[a][b]
	if not state then
		state = Combat.newBumpPair()
		bumpPairs[a][b] = state
	end
	return state
end

-- Can these two bump at all right now? A stationary training target, anyone in the air or in a clash
-- never does.
local function eligible(combat: any, a: Model, b: Model): boolean
	return combat:CanFight(a, b)
		and not a:GetAttribute("HT_Air")
		and not b:GetAttribute("HT_Air")
		and not a:GetAttribute("HT_Clash")
		and not b:GetAttribute("HT_Clash")
		and not a:GetAttribute(Combatants.STATIONARY_ATTRIBUTE)
		and not b:GetAttribute(Combatants.STATIONARY_ATTRIBUTE)
end

-- Both are knocked along the line A was travelling relative to B (A back, B forward), each by the other's
-- speed (Combat.bumpOutcome). A dash into someone is just this at dash speed.
local function applyBump(self: any, a: Model, b: Model, bump: Deferred)
	local outcome = Combat.bumpOutcome(
		cfg,
		staggerCfg,
		GameConfig.Movement.PropelSpeed,
		bump.closing,
		bump.ax,
		bump.az,
		bump.bx,
		bump.bz
	)
	local stagger = Knit.GetService("StaggerService")
	local round = Knit.GetService("RoundService")
	-- A player's own client already knocked them the instant they touched (BumpPredict): this would be a
	-- second, late knock. Bots, and bumps outside a round, are knocked from here.
	local predicted = BumpPredict.predicted(a, b)
	if outcome.knockA > 0 then
		round:NoteHit(a, b)
		stagger:AddAmount(a, outcome.staggerA)
	end
	if outcome.knockA > 0 and not (predicted and Combatants.playerOf(a)) then
		self:Launch(
			a,
			-bump.lineX * outcome.knockA,
			-bump.lineZ * outcome.knockA,
			0,
			0,
			outcome.keepA
		)
	end
	if outcome.knockB > 0 then
		round:NoteHit(b, a)
		stagger:AddAmount(b, outcome.staggerB)
	end
	if outcome.knockB > 0 and not (predicted and Combatants.playerOf(b)) then
		self:Launch(
			b,
			bump.lineX * outcome.knockB,
			bump.lineZ * outcome.knockB,
			0,
			0,
			outcome.keepB
		)
	end
	self._bumpHappened:FireAllClients(a, b, math.floor(outcome.knockA), math.floor(outcome.knockB))
	if workspace:GetAttribute("HaymakerCombatDebug") then
		print(
			`[Combat] bump {a.Name} and {b.Name}, closing {math.floor(bump.closing)}, knocks {math.floor(
				outcome.knockA
			)} and {math.floor(outcome.knockB)}, stagger {outcome.staggerA} and {outcome.staggerB}`
		)
	end
end

-- Decides a qualified bump against the punches between the same two. Returns true once it's settled
-- (bumped or dropped), false while it has to wait.
local function settleBump(
	self: any,
	combat: any,
	a: Model,
	b: Model,
	bump: Deferred,
	now: number
): boolean
	local verdict = Combat.bumpPriority(
		combat:PunchPendingBetween(a, b),
		combat:HitBetweenSince(a, b, bump.at - cfg.BumpPunchGuard),
		now - bump.at < cfg.BumpHoldSeconds
	)
	if verdict == "wait" then
		return now - bump.at > cfg.BumpDeferMax
	elseif verdict == "drop" then
		if workspace:GetAttribute("HaymakerCombatDebug") then
			print(`[Combat] bump {a.Name} and {b.Name} dropped: a punch landed on the same impact`)
		end
		return true
	end
	if eligible(combat, a, b) then
		applyBump(self, a, b, bump)
	end
	return true
end

function KnockbackService:_checkBumps()
	local audit = Knit.GetService("SpeedAuditService")
	local combat = Knit.GetService("CombatService")
	local list = Combatants.all()
	local now = os.clock()
	local alive: { [Model]: boolean } = {}
	for _, model in list do
		alive[model] = true
	end
	for i = 1, #list do
		local first = list[i]
		for j = i + 1, #list do
			local second = list[j]
			-- A fixed order per pair, so its remembered state is found from either side.
			local a, b = first, second
			if bumpPairs[second] and bumpPairs[second][first] then
				a, b = second, first
			end
			local rootA, rootB = Combatants.rootOf(a), Combatants.rootOf(b)
			if not rootA or not rootB then
				continue
			end
			local offset = rootB.Position - rootA.Position
			local ax, az = velocityOf(audit, a, rootA)
			local bx, bz = velocityOf(audit, b, rootB)
			local state = pairState(a, b)
			local nextState, closing =
				Combat.stepBumpPair(cfg, state, offset.X, offset.Z, ax - bx, az - bz, now)
			bumpPairs[a][b] = nextState
			if
				closing
				and math.abs(offset.Y) <= cfg.BumpVerticalLimit
				and eligible(combat, a, b)
			then
				local lineX, lineZ = Combat.bumpDirection(
					rootA.Position.X,
					rootA.Position.Z,
					ax,
					az,
					rootB.Position.X,
					rootB.Position.Z,
					bx,
					bz
				)
				local bump: Deferred = {
					at = now,
					closing = closing,
					lineX = lineX,
					lineZ = lineZ,
					ax = ax,
					az = az,
					bx = bx,
					bz = bz,
				}
				if not settleBump(self, combat, a, b, bump, now) then
					deferred[a] = deferred[a] or {}
					deferred[a][b] = bump
				end
			elseif closing then
				-- Came into contact while unable to bump: that contact is spent, as if it had bumped.
				nextState.lastBump = state.lastBump
			end
		end
	end
	-- Bumps waiting on a swing between the same two.
	for a, waiting in deferred do
		for b, bump in waiting do
			if not alive[a] or not alive[b] or settleBump(self, combat, a, b, bump, now) then
				waiting[b] = nil
			end
		end
		if next(waiting) == nil then
			deferred[a] = nil
		end
	end
	for model in bumpPairs do
		if not alive[model] and model.Parent == nil then
			bumpPairs[model] = nil
		end
	end
	for _, forModel in bumpPairs do
		for other in forModel do
			if other.Parent == nil then
				forModel[other] = nil
			end
		end
	end
end

function KnockbackService:KnitInit()
	self._remote = Net.server("Knockback")
	self._bumpHappened = Net.server("BumpHappened")
	self._wallStuck = Net.server("WallStuck")
	self._wallStuckRequest = Net.server("WallStuckRequest")
	self._koHit = Net.server("KoHit")
	PhysicsService:RegisterCollisionGroup(COLLISION_GROUP)
	PhysicsService:CollisionGroupSetCollidable(COLLISION_GROUP, COLLISION_GROUP, false)
end

--- How fast a player's body met the wall, measured here (the request carries nothing): the flat speed of the server's
--- copy of the body, still on its way to the wall when the word arrives, kept between the stick speed and the last
--- hit's launch. A copy already slowed under half the stick speed falls back to the launch less its air decay since.
local function impactSpeed(character: Model, now: number): number
	local least = (CombatConfig :: any).Knock.WallStickSpeed
	local hit = lastHit[character]
	local most = if hit then math.max(hit.speed, least) else least
	local root = Combatants.rootOf(character)
	local flat = if root
		then Vector3.new(root.AssemblyLinearVelocity.X, 0, root.AssemblyLinearVelocity.Z).Magnitude
		else 0
	if flat < least / 2 then
		local decayed = if hit
			then hit.speed - GameConfig.Movement.KnockbackAirDecay * (now - hit.at)
			else 0
		return math.max(least, math.min(decayed, most))
	end
	return math.clamp(flat, least, most)
end

--- The nearest wall beside `root` (within WALL_STUCK_REACH, looked for in eight flat directions): where, and the way
--- its face points. Nil when there is none.
local function wallBeside(root: BasePart): (Vector3?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
	params.RespectCanCollide = true
	local best: RaycastResult? = nil
	for i = 0, 7 do
		local angle = i * math.pi / 4
		local way = Vector3.new(math.cos(angle), 0, math.sin(angle)) * WALL_STUCK_REACH
		local hit = workspace:Raycast(root.Position, way, params)
		if hit and math.abs(hit.Normal.Y) < 0.5 and (not best or hit.Distance < best.Distance) then
			best = hit
		end
	end
	if best then
		return best.Position, best.Normal
	end
	return nil, nil
end

--- A body stuck in a wall: everyone is told, for the crater and the pressed-in pose (FxController:WallStick).
--- `patience` is how long to keep looking for the wall: a player's word that they stuck arrives before the server's
--- copy of their body has reached it (measured in play, 2026-12-07: never found at once). `speed` is how fast it met
--- the wall (studs/s), which sizes the crater the same for every viewer.
function KnockbackService:WallStuck(body: Model, patience: number?, speed: number?)
	local untilAt = os.clock() + (patience or 0)
	local arriving = speed or (CombatConfig :: any).Knock.WallStickSpeed
	task.spawn(function()
		while true do
			local root = Combatants.rootOf(body)
			if not root or not body.Parent then
				return
			end
			local at, normal = wallBeside(root)
			if at and normal then
				-- the point on the wall's face straight behind the body: the nearest of eight rays can be up to 22.5
				-- degrees off square, which would put the crater beside the body
				local face = root.Position - normal * (root.Position - at):Dot(normal)
				self._wallStuck:FireAllClients(body, face, normal, arriving)
				return
			end
			if os.clock() >= untilAt then
				return
			end
			task.wait()
		end
	end)
end

function KnockbackService:KnitStart()
	self._wallStuckRequest.OnServerEvent:Connect(function(player: Player)
		local now = os.clock()
		local character = player.Character
		if
			not character
			or now - (lastKnockAt[player] or -math.huge) > WALL_STUCK_AFTER_KNOCK
			or now - (lastStuckAt[player] or -math.huge) < WALL_STUCK_GAP
		then
			return
		end
		lastStuckAt[player] = now
		self:WallStuck(character, WALL_STUCK_PATIENCE, impactSpeed(character, now))
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			watchFlying()
		end
	end)
	local function onCharacter(character: Model)
		self:RegisterBody(character)
	end
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(onCharacter)
		if player.Character then
			onCharacter(player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end

	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed >= BUMP_CHECK_SECONDS then
			elapsed = 0
			-- Off (user, 2026-11-11): running or dashing into someone does nothing at all.
			if GameConfig.Knockback.BumpsEnabled then
				self:_checkBumps()
			end
		end
	end)
end

return KnockbackService
