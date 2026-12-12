--!strict
-- RoundService - runs rounds: Intermission -> Starting -> Fighting -> RoundOver -> Intermission. The
-- rules are in Core/Round; this applies them to the place.
--
-- WHAT IT PUBLISHES (the contract HudController reads): a Folder ReplicatedStorage.HT_RoundState with
-- attributes Phase, Round, Alive, Total, CountdownEnd (server time, or nil), ShrinkActive, ShrinkSeq
-- and Winner (a name, "" for no winner, nil during a round); a RemoteEvent in it, RingOut, fired to all
-- with (victimName, attackerName?, "knocked" | "fell" | "left"); and the player attribute HT_Eliminated.
-- A second RemoteEvent, RingOutFinisher, fires to all the moment a body crosses the out line (not for someone who
-- left), with (victimBody, crossingPosition, pusherClass?): the ring-out finisher's cue (design/ringout_vfx_plan.md).
-- HUD AREA 1 (design/hud-area1-plan.md section 4, the owner's "Yes, add it"): a Folder Fighters in HT_RoundState,
-- one ObjectValue per fighter named by its seat (1, 2, 3 ...; Value = the body) with attributes Name, UserId (0 for a
-- bot), Bot (the look's id, "test" for the test bot, "" for a player), KOs, KOSeq (rises with every credit, so a
-- tie for the crown goes to whoever got there first), Place (0, then the place once the out is settled: shared by
-- everyone in one batch, Round.place) and Out (false, then the cause; set after Place). Filled when a round starts
-- or an admin spawns a bot into one, emptied when the next round's Intermission starts. RingOut's arguments 8 to
-- 10 are the victim's seat, the attacker's seat (or nil) and the batch number; WinnerSeat (0 for none) is set
-- with Winner.
--
-- WHO PLAYS: every player with a living character who hasn't switched AFK on, up to Round.MaxPlayers. In
-- Studio the 1v1 arena's test bot also counts (Round.StudioBotCounts), so a round can be tested alone.
-- New, waiting and eliminated players go to the lobby (LobbyService), or the training arena if it's off.
--
-- AFK is a lobby setting: switched on there, you aren't put in the next round. It can't be switched while
-- you're in a round (player attribute HT_InRound, which the button reads), so it never moves anyone.
--
-- WHO'S OUT: anyone below the elimination line or past the play area, and anyone who leaves, dies or
-- resets. Outs are settled in batches; the ring-out goes to whoever last hit them
-- within Round.CreditSeconds (punch, kick, bump or clash: the services that knock people call NoteHit).
--
-- Through Starting, everyone in the round is held still on their spawn with HT_RoundHold, which
-- movement, punches and the boost all respect.
--
-- BOT FILL (Round.BotFill; Studio-only only while Round.BotFillStudioOnly): one real player is enough to start the
-- countdown, then fill bots
-- are built along the lobby's viewing edge until the round would have BotFill fighters, and the round waits
-- for them. They're placed and held like everyone else; any left when the round ends are removed.
-- Bots fight on alone (the owner, 2026-12-11: "Let the bots fight on"): once no real player is left, the round
-- goes on until one bot wins. Bots alone once stalled (14 were still at it after 338 s in a test, 2026-12-02), so a
-- bots-only fight ends at Round.BotsOnlyLimitSeconds at the latest (Round.limitWinner: most ring-outs, then nearest
-- the centre), and with Round.BotsOnlyShrink on, its out line closes in once it has been quiet for
-- Round.BotsOnlyQuietSeconds (Round.shrinkStep, Round.isOutShrunk; published as ShrinkActive / ShrinkSeq).
--
-- MAPS: the finished map stays up through RoundOver (the winner's moment). When the round ends, everyone still
-- on it is sent to the lobby FIRST, then MapService:RoundEnded() takes the arena away behind the fade and brings
-- in the lobby's own environment (Maps.LobbyBetweenRounds). As the intermission countdown runs out,
-- MapService:ChangeForNextRound() loads the next arena and its environment behind another fade; fighters are
-- placed only once that swap is done.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Round = require(ReplicatedStorage.Shared.Core.Round)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Net = require(ReplicatedStorage.Shared.Net)
local Lobby = require(ReplicatedStorage.Shared.Core.Lobby)
local Combatants = require(script.Parent.Parent.Combatants)

local cfg: any = GameConfig.Round
local arena: any = GameConfig.Arena
local FOLDER = "HT_RoundState"
local ELIMINATED = "HT_Eliminated"
local HOLD = "HT_RoundHold"
-- The round's end (design/combat-cinematics-plan.md M4, M5): the winner is tagged for every client's camera, and
-- HT_RoundState's EndOutAt is where the last credited ring-out crossed the line (nil when nobody was knocked out).
local WINNER_TAG = "HT_RoundWinner"
local lastOutAt: Vector3? = nil
-- A bots-only fight (design/bots/ai-rework-plan.md, section 7): when it began, when its last ring-out was, how far
-- its out line has closed in, and every fighter's ring-outs this round (for the limit's winner).
local botsOnlySince: number? = nil
local quietSince = 0
local shrunk = 0
local ringOutsBy: { [Model]: number } = {}
local lastStepAt: number? = nil
local AFK = "HT_AFK"
local IN_ROUND = "HT_InRound"
local FIGHTER_TAG = "HT_Fighter" -- on every body still in the round: what the Spectate button lists
local STAND_HEIGHT = 3 -- a standing body's root is this far above the floor

local RoundService = Knit.CreateService({
	Name = "RoundService",
})

type Out = { name: string, at: number, left: boolean, pos: Vector3? }

local phase = "Intermission"
local roundNumber = 1
local endsAt: number? = nil -- os.clock() when the current phase's countdown ends
local roster: { [Model]: string } = {} -- everyone who started this round, and their name
local standing: { [Model]: boolean } = {} -- who's still in it
local outs: { [Model]: Out } = {} -- gone, waiting for the batch to settle
local firstOutAt: number? = nil
local lastHits: { [Model]: Round.Hit } = setmetatable({}, { __mode = "k" }) :: any
-- The body behind each lastHits entry (which only keeps a name), for RewardService's ring-out Coins.
local lastHitters: { [Model]: Model } = setmetatable({}, { __mode = "k" }) :: any
local lastAfkToggle: { [Player]: number } = {}
local folder: Folder
local ringOut: RemoteEvent
local finisher: RemoteEvent -- RingOutFinisher, fired on the crossing (see noteOut)
local fighters: Folder -- HT_RoundState.Fighters: one seat per fighter (see the header)
local seatOf: { [Model]: ObjectValue } = {}
local seatCount = 0
local creditSeq = 0
local batchNumber = 0
local filling = false
-- THE ADMIN PANEL (AdminService checks who asks; the owner only, 2026-11-27): a held countdown, a time limit on the
-- fight (the game has none: nil), and bot fill switched off.
local paused = false
local pausedLeft: number? = nil -- the held countdown's seconds left (nil: none was running)
local fightLimit: number? = nil
local noFill = false
local GUARD = "HT_AdminGuard" -- on a player: never counted out by where they are (the panel's "no ring-out")

local function trace(message: string)
	if
		workspace:GetAttribute("HaymakerCombatDebug")
		or workspace:GetAttribute("HaymakerRoundDebug")
	then
		print(`[Round] {message}`)
	end
end

local function nameOf(model: Model): string
	local player = Combatants.playerOf(model)
	return if player then player.DisplayName else model.Name
end

-- An os.clock() moment as the server time clients count down to.
local function serverTime(clockAt: number): number
	return workspace:GetServerTimeNow() + (clockAt - os.clock())
end

local function countStanding(): number
	local count = 0
	for _ in standing do
		count += 1
	end
	return count
end

-- Is everyone still standing a bot? (Two or more of them then fight on to a winner: see the header.)
local function botsOnly(): boolean
	for model in standing do
		if Combatants.playerOf(model) then
			return false
		end
	end
	return next(standing) ~= nil
end

local function publish()
	folder:SetAttribute("Phase", phase)
	folder:SetAttribute("Round", roundNumber)
	folder:SetAttribute("Alive", countStanding())
	local total = 0
	for _ in roster do
		total += 1
	end
	folder:SetAttribute("Total", total)
	-- (a fight's admin time limit goes out as FightEnd, so the HUD's countdowns never see it; a held countdown
	-- goes out as Paused, its seconds left, with no CountdownEnd)
	local running = endsAt ~= nil and not paused
	folder:SetAttribute(
		"CountdownEnd",
		if running and phase ~= "Fighting" then serverTime(endsAt :: number) else nil
	)
	folder:SetAttribute(
		"FightEnd",
		if running and phase == "Fighting" then serverTime(endsAt :: number) else nil
	)
	folder:SetAttribute("Paused", if paused then pausedLeft or 0 else nil)
end

local function setPhase(nextPhase: string, seconds: number?)
	phase = nextPhase
	endsAt = if seconds then os.clock() + seconds else nil
	if paused then
		pausedLeft = seconds -- a new countdown starts held too
	end
	trace(`phase {phase}{if seconds then ` for {seconds} s` else ""}`)
	publish()
end

-- The Studio test bot, when it exists and is allowed to count.
local function fillOn(): boolean
	return not noFill
		and (cfg.BotFill or 0) > 0
		and (RunService:IsStudio() or not cfg.BotFillStudioOnly)
end

-- The test bot counts in Studio, and anywhere bots fill the rounds (Team Test runs on a real server).
local function studioBot(): Model?
	if not (RunService:IsStudio() or fillOn()) or not cfg.StudioBotCounts then
		return nil
	end
	for _, model in Combatants.all() do
		if model:GetAttribute(Combatants.BOT_ATTRIBUTE) then
			return model
		end
	end
	return nil
end

-- Everyone who'd be put in a round starting now.
local function ready(): { Model }
	local list: { Model } = {}
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if character and Combatants.isAlive(character) and not player:GetAttribute(AFK) then
			table.insert(list, character)
		end
	end
	local bot = studioBot()
	if bot then
		table.insert(list, bot)
	end
	for _, model in Knit.GetService("DummyService"):FillBots() do
		if Combatants.isAlive(model) then
			table.insert(list, model)
		end
	end
	return list
end

-- Builds the fill bots a round starting now would need, in rows just BEHIND the lobby's spawn patch (in the
-- background: building rigs takes a moment). The round waits while `filling`. (They stood along the viewing
-- edge until 2026-11-10 b, right in everyone's view of the arena.)
local function lobbySpots(need: number): { CFrame }
	local lobby: any = GameConfig.Lobby
	local x0, x1 = Lobby.bounds(lobby)
	local z0 = lobby.SpawnZ + lobby.SpawnSpread + 8 -- behind the spawn patch, facing the arena over it
	local spots: { CFrame } = {}
	local perRow = 8
	for i = 0, need - 1 do
		local col, row = i % perRow, i // perRow
		local x = x0 + 24 + (x1 - x0 - 48) * (col + 0.5) / perRow
		local z = z0 + row * 7
		local at = Vector3.new(x, lobby.FloorY + Lobby.heightAt(lobby, z) + STAND_HEIGHT, z)
		table.insert(spots, CFrame.lookAt(at, at - Vector3.zAxis))
	end
	return spots
end

local function fillUp()
	if filling or not fillOn() then
		return
	end
	local need = math.min(cfg.BotFill, cfg.MaxPlayers) - #ready()
	if need <= 0 then
		return
	end
	filling = true
	local spots = lobbySpots(need)
	task.spawn(function()
		local ok, err = pcall(function()
			Knit.GetService("DummyService"):SpawnFill(spots)
		end)
		if not ok then
			warn(`[Round] bot fill failed: {err}`)
		end
		trace(`filled {need} bots`)
		filling = false
	end)
end

-- Moves a fighter onto a spot, with nothing left over from what it was doing.
local function place(model: Model, spot: CFrame)
	Knit.GetService("KickService"):Release(model)
	Knit.GetService("ClashService"):EndFor(model, "fell")
	Knit.GetService("StaggerService"):Reset(model)
	local player = Combatants.playerOf(model)
	if not player then
		Knit.GetService("DummyService"):PlaceAt(model, spot)
		Knit.GetService("DummyService"):SetHome(model, spot) -- fill bots only: their home is their spawn
		return
	end
	Knit.GetService("TrainingService"):Release(player)
	Knit.GetService("LobbyService"):Release(player)
	local root = Combatants.rootOf(model)
	if root then
		root.AssemblyLinearVelocity = Vector3.zero
		model:PivotTo(spot * root.CFrame:ToObjectSpace(model:GetPivot()))
	end
	RoundService._bodyReset:FireClient(player, spot.LookVector, "moved")
end

--- Sends a player to wait for the next round: the lobby, or the training arena if the lobby is off.
function RoundService:SendToLobby(player: Player)
	local character = player.Character
	if character then
		Knit.GetService("KickService"):Release(character)
		Knit.GetService("ClashService"):EndFor(character, "fell")
	end
	if GameConfig.Lobby.Enabled then
		Knit.GetService("LobbyService"):Enter(player)
	else
		Knit.GetService("TrainingService"):EnterLobby(player)
	end
end

-- HUD area 1's seats (the header): who the fighter is, their knockouts, their place and how they went out.
local function clearSeats()
	for _, seat in fighters:GetChildren() do
		seat:Destroy()
	end
	table.clear(seatOf)
	seatCount = 0
	folder:SetAttribute("WinnerSeat", 0)
end

local function addSeat(model: Model)
	if seatOf[model] then
		return
	end
	seatCount += 1
	local player = Combatants.playerOf(model)
	local look = model:GetAttribute("HT_Look")
	local seat = Instance.new("ObjectValue")
	seat.Name = tostring(seatCount)
	seat.Value = model
	seat:SetAttribute("Name", roster[model] or nameOf(model))
	seat:SetAttribute("UserId", if player then player.UserId else 0)
	seat:SetAttribute(
		"Bot",
		if player then "" elseif typeof(look) == "string" then look else "test"
	)
	seat:SetAttribute("KOs", 0)
	seat:SetAttribute("KOSeq", 0)
	seat:SetAttribute("Place", 0)
	seat:SetAttribute("Out", false)
	seat.Parent = fighters
	seatOf[model] = seat
end

local function startRound()
	local list = ready()
	local count = Round.rosterSize(cfg, #list)
	if not Round.canStart(cfg, count) then
		setPhase("Intermission", nil)
		return
	end
	-- A random order, so who stands next to whom changes every round.
	for i = #list, 2, -1 do
		local j = math.random(i)
		list[i], list[j] = list[j], list[i]
	end
	table.clear(roster)
	table.clear(standing)
	table.clear(outs)
	firstOutAt = nil
	clearSeats()
	-- the live map's spawn oval (the map swap, if any, is done before this runs)
	local spawns = Round.spawnPoints(ActiveArena.get(), count, math.random() * math.pi * 2)
	for index = 1, count do
		local model = list[index]
		local spawn = spawns[index]
		roster[model] = nameOf(model)
		standing[model] = true
		local inPlayer = Combatants.playerOf(model)
		if inPlayer then
			inPlayer:SetAttribute(IN_ROUND, true)
		end
		lastHits[model] = nil
		lastHitters[model] = nil
		CollectionService:AddTag(model, FIGHTER_TAG)
		model:SetAttribute(HOLD, true)
		addSeat(model)
		local at = Vector3.new(spawn.x, arena.CenterY + STAND_HEIGHT, spawn.z)
		place(model, CFrame.lookAt(at, at + Vector3.new(spawn.faceX, 0, spawn.faceZ)))
	end
	folder:SetAttribute("Winner", nil)
	lastOutAt = nil
	botsOnlySince, quietSince, shrunk, lastStepAt = nil, 0, 0, nil
	table.clear(ringOutsBy)
	folder:SetAttribute("ShrinkActive", false)
	Knit.GetService("RewardService"):RoundStarted(roster) -- Coins: a fresh tally for everyone in it
	trace(`round {roundNumber}: {count} fighters`)
	setPhase("Starting", cfg.StartingSeconds)
end

local function finishRound(winner: Model?)
	for model in standing do
		if model.Parent then
			CollectionService:RemoveTag(model, FIGHTER_TAG)
		end
	end
	folder:SetAttribute(
		"WinnerSeat",
		if winner and seatOf[winner] then tonumber(seatOf[winner].Name) else 0
	)
	folder:SetAttribute("Winner", if winner then roster[winner] else "")
	folder:SetAttribute("ShrinkActive", false)
	folder:SetAttribute("EndOutAt", if winner then lastOutAt else nil)
	if winner and winner.Parent then
		winner:SetAttribute(HOLD, true) -- the winner stands still for the round-end camera
		CollectionService:AddTag(winner, WINNER_TAG)
	end
	Knit.GetService("RewardService"):RoundEnded(winner) -- Coins: everyone who started it is paid
	trace(`round {roundNumber} over: {if winner then roster[winner] else "no winner"}`)
	setPhase("RoundOver", cfg.RoundOverSeconds)
end

-- Settles everyone waiting in the batch: the ring-out feed, out of the round, and off to the lobby.
local function settleOuts()
	-- Everyone in one batch shares one place: one more than those still standing once the whole batch is out
	-- (Round.place; plan 5.9). Worked out before the loop, which takes them out one by one.
	local inBatch = 0
	for model in outs do
		if standing[model] then
			inBatch += 1
		end
	end
	local batchPlace = Round.place(countStanding() - inBatch)
	if inBatch > 0 then
		batchNumber += 1
	end
	for model, out in outs do
		standing[model] = nil
		if model.Parent then
			CollectionService:RemoveTag(model, FIGHTER_TAG)
		end
		local credited = if out.left then nil else Round.credit(cfg, lastHits[model], out.at)
		local cause = Round.cause(out.left, credited)
		-- after the three the HUD reads, the round's camera moments' fields (CinematicController, plan M3): the
		-- victim's and the knocker's user ids (0 for bots), where the victim crossed and where the knocker stood
		local victimPlayer = Combatants.playerOf(model)
		local knocker = if credited then lastHitters[model] else nil
		local knockerRoot = if knocker and knocker.Parent then Combatants.rootOf(knocker) else nil
		local knockerPlayer = if knocker then Combatants.playerOf(knocker) else nil
		local seat = seatOf[model]
		local knockerSeat = if knocker then seatOf[knocker] else nil
		if seat then
			seat:SetAttribute("Place", batchPlace) -- before Out: Out is the HUD's trigger
			seat:SetAttribute("Out", cause)
		end
		if knockerSeat then
			creditSeq += 1
			knockerSeat:SetAttribute("KOs", ((knockerSeat:GetAttribute("KOs") or 0) :: number) + 1)
			knockerSeat:SetAttribute("KOSeq", creditSeq)
		end
		ringOut:FireAllClients(
			out.name,
			credited,
			cause,
			if victimPlayer then victimPlayer.UserId else 0,
			out.pos,
			if knockerRoot then knockerRoot.Position else nil,
			if knockerPlayer then knockerPlayer.UserId else 0,
			if seat then tonumber(seat.Name) else nil,
			if knockerSeat then tonumber(knockerSeat.Name) else nil,
			batchNumber
		)
		if credited and out.pos then
			lastOutAt = out.pos
		end
		local hitter = lastHitters[model]
		if credited and hitter then
			Knit.GetService("RewardService"):RingOut(hitter) -- Coins for the ring-out
			ringOutsBy[hitter] = (ringOutsBy[hitter] or 0) + 1
		end
		if not out.left then
			quietSince = os.clock() -- a ring-out holds a bots-only shrink for another quiet spell
		end
		trace(`{out.name} out: {cause}{if credited then ` by {credited}` else ""}`)
		model:SetAttribute(HOLD, nil)
		local player = Combatants.playerOf(model)
		if player then
			player:SetAttribute(IN_ROUND, nil)
			player:SetAttribute(ELIMINATED, true)
			if player.Character == model and Combatants.isAlive(model) then
				RoundService:SendToLobby(player)
			end
		elseif model.Parent then
			model:SetAttribute(ELIMINATED, true)
		end
	end
	table.clear(outs)
	firstOutAt = nil
	publish()
end

local function noteOut(model: Model, left: boolean)
	if outs[model] or not standing[model] then
		return
	end
	local root = if left then nil else Combatants.rootOf(model)
	local at = os.clock()
	outs[model] = {
		name = roster[model] or nameOf(model),
		at = at,
		left = left,
		pos = if root then root.Position else nil,
	}
	firstOutAt = firstOutAt or at
	-- The ring-out finisher starts on the crossing itself, not on the settle (design/ringout_vfx_plan.md): the body,
	-- where it crossed, and the class of whoever is credited (a bot pusher is a Brawler, the bots' Boxer kit).
	if root then
		local credited = Round.credit(cfg, lastHits[model], at)
		local pusher = if credited then lastHitters[model] else nil
		local pusherPlayer = if pusher then Combatants.playerOf(pusher) else nil
		local class: string? = nil
		if pusher then
			local worn = if pusherPlayer then pusherPlayer:GetAttribute("HT_Class") else nil
			class = if type(worn) == "string" then worn else "Brawler"
		end
		finisher:FireAllClients(model, root.Position, class)
	end
end

-- Who's gone since the last look.
local function checkOuts()
	local live = ActiveArena.get() -- the live map's oval: its ring-out line
	for model in standing do
		if outs[model] then
			continue
		end
		local player = Combatants.playerOf(model)
		local gone = model.Parent == nil
			or not Combatants.isAlive(model)
			or (player ~= nil and player.Character ~= model)
			or (
				player == nil
				and not model:GetAttribute(Combatants.BOT_ATTRIBUTE)
				and not model:GetAttribute("HT_FillBot")
			)
		if gone or (player ~= nil and player.Parent == nil) then
			noteOut(model, true)
			continue
		end
		local root = Combatants.rootOf(model)
		if
			root
			and not (player ~= nil and player:GetAttribute(GUARD) == true)
			and Round.isOutShrunk(
				live,
				shrunk,
				arena.FinalStageRadius,
				root.Position.X,
				root.Position.Y,
				root.Position.Z
			)
		then
			noteOut(model, false)
		end
	end
end

local function beginFight()
	for model in standing do
		model:SetAttribute(HOLD, nil)
	end
	settleOuts()
	local result = Round.settle(countStanding())
	if result == "fight" then
		setPhase("Fighting", fightLimit) -- nil unless the admin panel set a time limit
		return
	end
	-- Everyone else left during the countdown: there's no fight to have.
	if result == "winner" then
		finishRound(next(standing))
	else
		finishRound(nil)
	end
end

local function endRound()
	for _, model in CollectionService:GetTagged(WINNER_TAG) do
		CollectionService:RemoveTag(model, WINNER_TAG)
	end
	lastOutAt = nil
	folder:SetAttribute("EndOutAt", nil)
	for model in roster do
		model:SetAttribute(HOLD, nil)
		if model.Parent then
			CollectionService:RemoveTag(model, FIGHTER_TAG)
		end
		if model.Parent and not Combatants.playerOf(model) then
			model:SetAttribute(ELIMINATED, nil)
		end
	end
	for _, player in Players:GetPlayers() do
		player:SetAttribute(ELIMINATED, nil)
		player:SetAttribute(IN_ROUND, nil)
	end
	-- Whoever is still on the arena waits in the lobby for the next one.
	for model in standing do
		local player = Combatants.playerOf(model)
		if player and player.Character == model and Combatants.isAlive(model) then
			RoundService:SendToLobby(player)
		end
	end
	table.clear(roster)
	table.clear(standing)
	table.clear(outs)
	firstOutAt = nil
	Knit.GetService("DummyService"):ClearFill()
	roundNumber += 1
	folder:SetAttribute("Winner", nil)
	clearSeats()
	setPhase("Intermission", nil)
	-- Everyone is in the lobby by now: the arena goes (behind the fade) and the lobby's environment comes in.
	Knit.GetService("MapService"):RoundEnded()
end

-- A bots-only fight's clock: its shrink (with Round.BotsOnlyShrink on) and its limit. True when the limit ended
-- the round. Held while the admin panel holds the countdowns.
local function botsOnlyStep(now: number): boolean
	local dt = if lastStepAt then now - lastStepAt else 0
	lastStepAt = now
	if not botsOnly() or countStanding() < 2 then
		return false
	end
	if not botsOnlySince then
		botsOnlySince = now
		quietSince = math.max(quietSince, now)
		trace(`bots only: {countStanding()} left`)
	end
	if paused then
		botsOnlySince = (botsOnlySince :: number) + dt
		quietSince += dt
		return false
	end
	if now - (botsOnlySince :: number) >= cfg.BotsOnlyLimitSeconds then
		settleOuts()
		local entries: { Round.LimitEntry } = {}
		local byId: { [string]: Model } = {}
		for model in standing do
			local root = Combatants.rootOf(model)
			local id = roster[model] or model.Name
			byId[id] = model
			table.insert(entries, {
				id = id,
				ringOuts = ringOutsBy[model] or 0,
				fromCentre = if root
					then Vector3.new(
						root.Position.X - arena.CenterX,
						0,
						root.Position.Z - arena.CenterZ
					).Magnitude
					else math.huge,
			})
		end
		local won = Round.limitWinner(entries)
		trace(`bots-only limit: {won or "nobody"} wins`)
		finishRound(if won then byId[won] else nil)
		return true
	end
	if cfg.BotsOnlyShrink then
		local before = shrunk
		shrunk = Round.shrinkStep(cfg, shrunk, now - quietSince, dt)
		local active = shrunk > before
		if active ~= (folder:GetAttribute("ShrinkActive") == true) then
			folder:SetAttribute("ShrinkActive", active)
			if active then
				folder:SetAttribute(
					"ShrinkSeq",
					((folder:GetAttribute("ShrinkSeq") or 0) :: number) + 1
				)
			end
		end
	end
	return false
end

local function step()
	local now = os.clock()
	if paused and endsAt and pausedLeft then
		endsAt = now + pausedLeft -- held by the admin panel: the countdown stays where it was
	end
	if phase == "Intermission" then
		local list = ready()
		local count = #list
		-- with bot fill on, one real player is enough: the bots are built once the countdown runs
		if fillOn() then
			for _, model in list do
				if Combatants.playerOf(model) then
					count = math.max(count, cfg.BotFill)
					break
				end
			end
		end
		local canStart = Round.canStart(cfg, Round.rosterSize(cfg, count))
		if canStart and not endsAt then
			setPhase("Intermission", cfg.IntermissionSeconds)
		elseif not canStart and endsAt then
			setPhase("Intermission", nil)
		end
		if endsAt then
			fillUp()
		end
		if endsAt and now >= endsAt then
			-- never place fighters while the map is being swapped or bots are still being built: wait.
			-- The next map (if the rotation is due) comes in only now, as this round starts.
			local maps = Knit.GetService("MapService")
			if maps:IsChanging() or filling or maps:ChangeForNextRound() then
				endsAt = now + 1
				publish()
			else
				startRound()
			end
		end
	elseif phase == "Starting" then
		checkOuts()
		if endsAt and now >= endsAt then
			beginFight()
		end
	elseif phase == "Fighting" then
		checkOuts()
		if endsAt and now >= endsAt then
			-- the admin panel's time limit ran out: whoever is out goes out, and nobody wins
			settleOuts()
			finishRound(nil)
		elseif botsOnlyStep(now) then
			return
		elseif Round.batchDue(arena, firstOutAt, now) then
			settleOuts()
			local result = Round.settle(countStanding())
			if result == "winner" then
				finishRound(next(standing))
			elseif result == "none" then
				finishRound(nil)
			end
		end
	elseif phase == "RoundOver" then
		if endsAt and now >= endsAt then
			endRound()
		end
	end
end

--- Are rounds running at all?
function RoundService:IsEnabled(): boolean
	return cfg.Enabled == true
end

--- Is this body still in the current round (spawned and not yet out)?
function RoundService:IsStanding(model: Model): boolean
	return standing[model] == true and outs[model] == nil
end

--- The round's say on whether these two may hit each other, or nil to leave it to the usual rules.
--- Two fighters still in the round fight only once the countdown is over; someone in the round and
--- someone who isn't never touch; an eliminated bot leaves everyone alone until the next round.
function RoundService:AllowsFight(a: Model, b: Model): boolean?
	if not cfg.Enabled or phase == "Intermission" then
		return nil
	end
	local inA, inB = self:IsStanding(a), self:IsStanding(b)
	if inA or inB then
		return inA and inB and phase == "Fighting"
	end
	for _, model in { a, b } do
		if roster[model] and not Combatants.playerOf(model) then
			return false
		end
	end
	return nil
end

--- Someone was knocked by someone else: a punch, kick, bump or clash. Used for ring-out credit.
function RoundService:NoteHit(victim: Model, by: Model)
	if victim == by then
		return
	end
	-- A body already noted out (or out) keeps its real hitter: a later hit would replace the entry and then be
	-- refused by Round.credit, losing that hitter the knockout (plan 5.10). Outside a round nothing changes.
	if roster[victim] and not self:IsStanding(victim) then
		return
	end
	lastHits[victim] = { by = nameOf(by), at = os.clock() }
	lastHitters[victim] = by
	-- Coins: only a hit between two fighters still in the round, once it's really under way.
	if phase == "Fighting" and self:IsStanding(victim) and self:IsStanding(by) then
		Knit.GetService("RewardService"):Hit(by)
	end
end

-- THE ADMIN PANEL (owner 2026-11-27). AdminService has already checked who is asking and what they sent; each of
-- these just does it and returns a line for the panel.

--- Start a round now: an intermission's countdown is cut to nothing (the map and any fill bots still come in first,
--- and it still needs Round.MinPlayers fighters), a round's own countdown ends at once, the winner's moment is
--- skipped. Lets go of a held countdown.
function RoundService:AdminStart(): string
	if not cfg.Enabled then
		return "rounds are switched off"
	end
	paused, pausedLeft = false, nil
	if phase == "Starting" then
		beginFight()
		return "countdown skipped: fight"
	elseif phase == "Fighting" then
		publish()
		return "a round is already being fought"
	elseif phase == "RoundOver" then
		endRound()
	end
	setPhase("Intermission", 0)
	return "starting a round now"
end

--- End the round now with no winner and go straight back to the intermission (its countdown starts again).
function RoundService:AdminStop(): string
	paused, pausedLeft = false, nil
	if phase == "Starting" or phase == "Fighting" then
		settleOuts()
		finishRound(nil)
		endRound()
		return "round stopped: no winner"
	elseif phase == "RoundOver" then
		endRound()
		return "round ended"
	end
	publish()
	return "no round to stop"
end

--- Hold (true) or carry on (false) whichever countdown is running: the intermission's, the round's start, a fight's
--- time limit, the winner's moment. Outs are still settled while it's held.
function RoundService:AdminPause(on: boolean): string
	if on and not paused then
		paused = true
		pausedLeft = if endsAt then math.max(endsAt - os.clock(), 0.1) else nil
	elseif not on and paused then
		paused = false
		if pausedLeft then
			endsAt = os.clock() + pausedLeft
		end
		pausedLeft = nil
	end
	publish()
	return if paused then "countdown held" else "countdown running"
end

--- Stop the round and start another at once: on the map that's up when `sameMap` (MapService keeps it for the
--- next round), otherwise on the rotation's next (or the locked map).
function RoundService:AdminRestart(sameMap: boolean): string
	if sameMap then
		Knit.GetService("MapService"):AdminKeepNext()
	end
	self:AdminStop()
	return self:AdminStart() .. (if sameMap then " on the same map" else " on the next map")
end

--- A time limit on the fight in seconds (0: none, the game's own rule). A fight under way gets it from now.
function RoundService:AdminLength(seconds: number): string
	fightLimit = if seconds > 0 then seconds else nil
	if phase == "Fighting" then
		endsAt = if fightLimit then os.clock() + fightLimit else nil
		if paused then
			pausedLeft = fightLimit
		end
		publish()
	end
	return if fightLimit then `fights end after {fightLimit} s` else "no time limit"
end

--- Bot fill on or off (off: a round is only the players and the bots already here).
function RoundService:AdminFill(on: boolean): string
	noFill = not on
	return if on then "bot fill on" else "bot fill off"
end

--- The round as the panel shows it.
function RoundService:AdminState(): { [string]: any }
	return { paused = paused, fightLimit = fightLimit or 0, fill = not noFill, phase = phase }
end

--- Builds `count` fill bots for the panel: on the live arena's spawn oval, or behind the lobby's spawn patch when
--- there's no arena; a round that's on takes them in at once. Yields while they're built. How many were made.
function RoundService:AdminSpawn(count: number): number
	local dummies = Knit.GetService("DummyService")
	local spots: { CFrame } = {}
	if ActiveArena.hasArena() then
		for _, spawn in Round.spawnPoints(ActiveArena.get(), count, math.random() * math.pi * 2) do
			local at = Vector3.new(spawn.x, arena.CenterY + STAND_HEIGHT, spawn.z)
			table.insert(spots, CFrame.lookAt(at, at + Vector3.new(spawn.faceX, 0, spawn.faceZ)))
		end
	else
		spots = lobbySpots(count)
	end
	local made = dummies:SpawnFill(spots)
	if phase == "Starting" or phase == "Fighting" then
		for _, model in made do
			if model.Parent and not roster[model] then
				roster[model] = nameOf(model)
				standing[model] = true
				lastHits[model] = nil
				CollectionService:AddTag(model, FIGHTER_TAG)
				if phase == "Starting" then
					model:SetAttribute(HOLD, true)
				end
				addSeat(model)
			end
		end
		publish()
	end
	return #made
end

function RoundService:KnitInit()
	self._bodyReset = Net.server("BodyReset")
	self._afkToggle = Net.server("AfkToggle")
	local made = Instance.new("Folder")
	made.Name = FOLDER
	local remote = Instance.new("RemoteEvent")
	remote.Name = "RingOut"
	remote.Parent = made
	finisher = Instance.new("RemoteEvent")
	finisher.Name = "RingOutFinisher"
	finisher.Parent = made
	local seats = Instance.new("Folder")
	seats.Name = "Fighters"
	seats.Parent = made
	made:SetAttribute("WinnerSeat", 0)
	folder, ringOut, fighters = made, remote, seats
end

function RoundService:KnitStart()
	if not cfg.Enabled then
		return
	end
	folder:SetAttribute("ShrinkActive", false)
	folder:SetAttribute("ShrinkSeq", 0)
	publish()
	folder.Parent = ReplicatedStorage

	-- AFK: sit out the next rounds. Only from the lobby: someone in a round can't switch it.
	self._afkToggle.OnServerEvent:Connect(function(player: Player, ...)
		if not cfg.AfkEnabled or select("#", ...) ~= 0 then
			return
		end
		local now = os.clock()
		if now - (lastAfkToggle[player] or -math.huge) < cfg.AfkToggleSeconds then
			return
		end
		lastAfkToggle[player] = now
		local character = player.Character
		if player:GetAttribute(IN_ROUND) or (character and standing[character]) then
			trace(`{player.Name} AFK refused: in a round`)
			return
		end
		local on = not player:GetAttribute(AFK)
		player:SetAttribute(AFK, if on then true else nil)
		trace(`{player.Name} AFK {if on then "on" else "off"}`)
	end)

	-- A bot that's sent home mid-fight (it fell) is out, even if the fall check didn't see it first.
	local dummies = Knit.GetService("DummyService")
	dummies.DummyReset.Event:Connect(function(model: Model)
		if phase == "Fighting" and standing[model] then
			noteOut(model, false)
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		lastAfkToggle[player] = nil
		local character = player.Character
		if character and standing[character] then
			noteOut(character, true)
		end
	end)

	RunService.Heartbeat:Connect(step)
end

return RoundService
