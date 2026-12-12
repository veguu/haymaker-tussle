--!strict
-- DummyService - server-owned R6 bodies. Their movement and knockback run here, on the same Momentum
-- rules as players, and they're tagged as combatants, so punches, stagger and kicks treat them exactly as
-- they treat a person.
--
-- Training dummies are passive: TrainingService gives them no brain, and the most one ever does by itself
-- is walk a marked path and go home.
--
-- The one exception is the 1v1 arena's test bot, made here when exactly one player is in the server. Its
-- spec has `fights`, so Core/BotBrain pushes a stick and presses punch, and everything after that is the
-- normal movement and combat rules. It only chases players who've finished the tutorial. Since 2026-12-06 it and the
-- fill bots also use the links at their level (TestBot.Links, GameConfig.BotLinks; design/bot-links-plan.md): a dash
-- in, the dash punch, the uppercut, what to do with a landed punch's opening, a dash back from the edge. Each is
-- checked by MoveService on the players' rules, and moved here. Trainers play plain.
--
-- FILL BOTS (Round.BotFill, a test of a full round): the same brain, but they fight the nearest fighter in
-- the round (player or bot), only while they're in it (tagged HT_Fighter, not held, not out). They wait
-- along the lobby's viewing edge, never go home on their own, and are removed - not rebuilt - when they
-- fall out or the round ends. RoundService spawns and clears them.
--
-- TRAINERS (the lobby's training sections, 2026-11-19): a spec with `trainer` is a bot tied to one spot. It fights
-- only a player who is in free practice (HT_TrainingFree) and inside its radius, with its own settings
-- (Lobby.Training.Bots), and walks home when nobody is. It is never the arena's bot and is never parked.
-- DORMANT (SetDormant): a dummy nobody can reach is anchored at home and skipped every frame, so the training
-- sections cost nothing while the training grounds are empty.
--
-- Going home waits for a launch, a kick, a bounce or a combo to finish: see TrainingLayout.shouldReset.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Typography = require(ReplicatedStorage.Shared.Typography)
local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local AirRecovery = require(ReplicatedStorage.Shared.Core.AirRecovery)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local BotBrain = require(ReplicatedStorage.Shared.Core.BotBrain)
local BotMind = require(ReplicatedStorage.Shared.Core.BotMind)
local BotStyles = require(ReplicatedStorage.Shared.Config.BotStyles)
local BotLooks = require(ReplicatedStorage.Shared.Core.BotLooks)
local BotLooksConfig = require(ReplicatedStorage.Shared.Config.BotLooks)
local Clash = require(ReplicatedStorage.Shared.Core.Clash)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local Legs = require(ReplicatedStorage.Shared.Core.Legs)
local DiveKick = require(ReplicatedStorage.Shared.Core.DiveKick)
local Momentum = require(ReplicatedStorage.Shared.Core.Momentum)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Jump = require(ReplicatedStorage.Shared.Core.Jump)
local Net = require(ReplicatedStorage.Shared.Net)
local Round = require(ReplicatedStorage.Shared.Core.Round)
local Pond = require(ReplicatedStorage.Shared.Core.Pond)
local TrainingGrounds = require(ReplicatedStorage.Shared.Core.TrainingGrounds)
local TrainingLayout = require(ReplicatedStorage.Shared.Core.TrainingLayout)
local Ultimates = require(ReplicatedStorage.Shared.Core.Ultimates)
local Combatants = require(script.Parent.Parent.Combatants)

-- Bots move by the same rework numbers as players (Config/CombatConfig).
local moveCfg = CombatConfig.movementSettings(GameConfig.Movement :: any)
local kickCfg = GameConfig.Kick
local trainingCfg: any = GameConfig.Training
local botCfg = GameConfig.TestBot
local punchCfg = GameConfig.Punch
-- The arena's bot and the fill bots play at a links level (design/bot-links-plan.md, agreed 2026-12-06: Normal). Its
-- reaction time, reach guessing and wild swings come with the level. The trainers play plain, on their own settings.
local linksCfg: any = (GameConfig :: any).BotLinks
local fightLinks = BotBrain.level(linksCfg, (botCfg :: any).Links)
local fightCfg: any = BotBrain.withLinks(botCfg, fightLinks)
local arena = GameConfig.Arena
local ARENA_CENTER = Vector3.new(arena.CenterX, arena.CenterY, arena.CenterZ)
-- Players spawn at the 1v1 arena's centre facing -Z, so this is straight ahead, a short run away.
local BOT_SPOT = Vector3.new(0, 3, -12)
local HOME_TOLERANCE = 0.5
local PATROL_ARRIVE = 1.5
local LABEL_DISTANCE = 140
local FIGHTER_TAG = "HT_Fighter" -- RoundService's tag for everyone still in the round
local FILL_ATTRIBUTE = "HT_FillBot"
-- BOTS FROZEN (workspace attribute, set only by the owner's Bots button): every bot stops where it is - no
-- walking, no punching - so the map can be looked at in peace. Physics still applies (a flying bot lands).
local FROZEN_ATTRIBUTE = "HT_BotsFrozen"
local PARK_DROP = Vector3.new(0, 600, 0) -- how far below its home the arena's bot waits between rounds
local CAN_FREEZE_ATTRIBUTE = "HT_CanFreezeBots" -- on a player: they may press the Bots button
local FREEZE_TOGGLE_SECONDS = 0.3

local PHYSICS_COLOUR = Color3.fromRGB(255, 140, 40)
local STATIONARY_COLOUR = Color3.fromRGB(150, 205, 255)

-- The stock R6 clips Roblox's Animate script plays on players. Tracks play on the server so every
-- client sees them.
local CLIPS = { Idle = 180435571, Run = 180426354, Fall = 180436148 }
local CLIP_FADE = 0.15
local RUN_CLIP_SPEED = 14.5 -- the stock script plays the run clip at speed / 14.5

export type Patrol = { ax: number, az: number, bx: number, bz: number, speed: number }

export type Spec = {
	name: string,
	home: CFrame,
	startStagger: number,
	resetSeconds: number,
	stationary: boolean?,
	patrol: Patrol?,
	fights: boolean?, -- the test bot: chases and punches players
	fill: boolean?, -- a fill bot: fights anyone in the round, removed when out
	colour: Color3?,
	look: BotLooks.Look?, -- one of a round's bots: the regular it is (Core/BotLooks)
	fallY: number?, -- below this it goes home; the training fall line if left out
	-- a training-section bot: its settings (Lobby.Training.Bots), the spot it guards and how far from it
	trainer: { bot: any, x: number, z: number, radius: number }?,
}

type Dummy = {
	spec: Spec,
	model: Model,
	state: Momentum.State,
	lastHit: number,
	busySince: number?,
	-- THE WALL STICK (CombatConfig.Knock.WallStick*): knocked into a wall, it is held there until this time.
	stuckUntil: number?,
	stuckAt: CFrame?,
	requested: boolean,
	slammed: boolean?,
	stationary: boolean,
	parked: boolean?, -- held out of sight while there's no arena (the arena's own bot, between rounds)
	dormant: boolean?, -- asleep at home, anchored, not stepped (SetDormant)
	toB: boolean,
	align: AlignOrientation,
	tracks: { [string]: AnimationTrack },
	clip: string?,
	label: TextLabel?,
	steerX: number,
	steerZ: number,
	reachSince: number?,
	lastPunch: number?,
	judged: any?,
	clashSpot: Vector3?,
	-- The M1 lock holding it: who, how far in front of them (fixed when it began), when last seen.
	lockBy: Model?,
	lockAhead: number?,
	lockSeenAt: number?,
	-- Its own last ground punch: it runs no faster than Punch.MoveSpeed for MoveSeconds after (Combat.stringSpeed).
	punchedAt: number?,
	-- THE LINKS (design/bot-links-plan.md): what its brain keeps, when it last thought about them, and whether it was
	-- in the air last step (touching down near the edge is its cue to dash back in).
	mind: BotBrain.Mind?,
	linkAt: number?,
	wasAir: boolean?,
	touchedDownAt: number?,
	-- Its settling step after a punch (Core/Legs.SETTLE_BOT): which punch it was for, and how far it has gone.
	settleFor: number?,
	settled: number?,
	-- A clash dummy's next swing on its beat, and the flash that warns of it (a trainer whose bot has a Beat).
	beatDue: number?,
	tell: Highlight?,
	thoughtAt: number?, -- the last time trainerThink ran (a stun, a launch or a lock skips it)
	mind: BotMind.Memory?, -- a fill bot's memory (Core/BotMind): its target, tension, grudge
	mindHitAt: number?, -- the lastHit its memory has heard about
	note: string?, -- its last decision, for the label in Studio
	grounded: boolean?, -- on the floor this step
	jumpAt: number?, -- a fill bot's own jump: when, and the root's height at takeoff
	jumpFromY: number?,
	jumpReadyAt: number?,
	-- a fill bot's slam dive (the client's own dive, MovementController, with Config/CombatConfig.Slam's numbers)
	dive: {
		at: number,
		t: number,
		target: Vector3,
		floorY: number,
		vx: number,
		vz: number,
		maxSpeed: number,
	}?,
	skillReadyAt: { [string]: number }?, -- a fill bot's kit skills, by slot: when each is off cooldown
	-- a fill bot's skill run (the Boxer's Gut Punch: the client's Fly for a player, SpecialController)
	run: {
		startAt: number,
		dirX: number,
		dirZ: number,
		speed: number,
		left: number,
		contact: number,
	}?,
}

local DummyService = Knit.CreateService({
	Name = "DummyService",
})

local dummies: { [Model]: Dummy } = {}

-- THE CLASH DUMMY'S WARNING (owner, 2026-11-20: a clashing dummy): it glows cream with a gold edge for the
-- Tell seconds before each swing on its beat, so a player can throw their punch with it and clash.
local function setTell(dummy: Dummy, on: boolean)
	if not on and not dummy.tell then
		return
	end
	local tell = dummy.tell
	if not tell then
		local made = Instance.new("Highlight")
		made.Name = "HT_Tell"
		made.FillColor = Color3.fromRGB(255, 244, 214)
		made.FillTransparency = 0.3
		made.OutlineColor = Color3.fromRGB(255, 210, 63)
		made.OutlineTransparency = 0
		made.DepthMode = Enum.HighlightDepthMode.Occluded
		made.Parent = dummy.model
		dummy.tell = made
		tell = made
	end
	if tell and tell.Enabled ~= on then
		tell.Enabled = on
	end
end

local function freshState(home: CFrame): Momentum.State
	local look = home.LookVector
	return Momentum.new(look.X, look.Z)
end

function DummyService:ApplyKnockback(
	model: Model,
	x: number,
	z: number,
	up: number,
	airUp: number,
	speedKeep: number?
)
	local dummy = dummies[model]
	local root = Combatants.rootOf(model)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not dummy or not root or not humanoid then
		return
	end
	dummy.lastHit = os.clock()
	if dummy.stationary then
		return
	end
	dummy.state = Momentum.applyKnock(dummy.state, moveCfg, x, z, speedKeep)
	local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
	local current = root.AssemblyLinearVelocity
	-- A negative air lift is a slam: it drives them down rather than adding to their rise. None at all
	-- leaves the fall as it was, so a hit never holds anyone up.
	local rise = if grounded
		then math.max(current.Y, up)
		elseif airUp < 0 then airUp
		elseif airUp == 0 then current.Y
		else math.max(current.Y, airUp)
	if airUp < 0 and not grounded then
		dummy.slammed = true
	elseif airUp > 0 then
		dummy.slammed = false
	end
	-- A grounded Humanoid holds itself to the floor, which would cancel the lift.
	if rise > 1 then
		humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
	end
	-- All the knock it has, not just this hit's: a bounce adds lift, and must not stop it dead.
	local flatX, flatZ = Momentum.velocity(dummy.state)
	root.AssemblyLinearVelocity = Vector3.new(flatX, rise, flatZ)
end

local function loadTracks(humanoid: Humanoid): { [string]: AnimationTrack }
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local tracks: { [string]: AnimationTrack } = {}
	for name, id in CLIPS do
		local animation = Instance.new("Animation")
		animation.AnimationId = `rbxassetid://{id}`
		local track = (animator :: Animator):LoadAnimation(animation)
		track.Priority = Enum.AnimationPriority.Core
		track.Looped = true
		tracks[name] = track
	end
	return tracks
end

-- Puts the root part exactly here. A rig's pivot isn't at its root, so pivoting straight to
-- this spot would sink the body into the floor until the Humanoid lifted it back out.
local function placeAt(model: Model, spot: CFrame)
	local root = Combatants.rootOf(model)
	local rootToPivot = if root
		then root.CFrame:ToObjectSpace(model:GetPivot())
		else CFrame.identity
	model:PivotTo(spot * rootToPivot)
end

local function paint(model: Model, colour: Color3)
	for _, part in model:GetChildren() do
		if part:IsA("BasePart") and part.Name ~= "HumanoidRootPart" then
			part.Color = colour
		end
	end
end

local function labelText(dummy: Dummy): string
	return if dummy.stationary
		then `{dummy.spec.name}\nSTATIONARY, NO KNOCKBACK`
		else dummy.spec.name
end

local function addLabel(model: Model): TextLabel?
	local head = model:FindFirstChild("Head")
	if not head or not head:IsA("BasePart") then
		return nil
	end
	local board = Instance.new("BillboardGui")
	board.Name = "HT_DummyName"
	board.Size = UDim2.fromOffset(190, 40)
	board.StudsOffset = Vector3.new(0, 4.1, 0)
	board.MaxDistance = LABEL_DISTANCE
	board.AlwaysOnTop = true
	board.Adornee = head
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextColor3 = Color3.fromRGB(255, 225, 150)
	label.TextStrokeTransparency = 0.3
	Typography.apply(label, "World")
	label.TextSize = 15
	label.TextWrapped = true
	label.Parent = board
	board.Parent = head
	return label
end

local function applyStationary(dummy: Dummy, on: boolean)
	local root = Combatants.rootOf(dummy.model)
	local was = dummy.stationary
	dummy.stationary = on
	dummy.model:SetAttribute(Combatants.STATIONARY_ATTRIBUTE, if on then true else nil)
	-- (a dummy made with a colour of its own keeps it: a round's bots were all painted the training orange here)
	if on then
		paint(dummy.model, STATIONARY_COLOUR)
	elseif was or not dummy.spec.colour then
		paint(dummy.model, dummy.spec.colour or PHYSICS_COLOUR)
	end
	if dummy.label then
		dummy.label.Text = labelText(dummy)
	end
	if root then
		root.Anchored = on
		if not on then
			root:SetNetworkOwner(nil)
		end
	end
end

-- Back to the start, with nothing left over from whatever it was doing.
local function sendHome(self: any, dummy: Dummy)
	local root = Combatants.rootOf(dummy.model)
	local humanoid = dummy.model:FindFirstChildOfClass("Humanoid")
	Knit.GetService("KickService"):Release(dummy.model)
	if root then
		if not root.Anchored then
			root.AssemblyLinearVelocity = Vector3.zero
			root.AssemblyAngularVelocity = Vector3.zero
		end
		placeAt(dummy.model, dummy.spec.home)
	end
	if humanoid and not dummy.stationary then
		humanoid:ChangeState(Enum.HumanoidStateType.Running)
	end
	dummy.state = freshState(dummy.spec.home)
	dummy.slammed = false
	dummy.requested = false
	dummy.busySince = nil
	dummy.toB = true
	dummy.lastHit = 0
	dummy.align.CFrame = dummy.spec.home.Rotation
	dummy.steerX, dummy.steerZ = 0, 0
	dummy.clashSpot = nil
	Knit.GetService("ClashService"):EndFor(dummy.model, "fell")
	Knit.GetService("StaggerService"):Set(dummy.model, dummy.spec.startStagger, true)
	self.DummyReset:Fire(dummy.model)
end

-- A dummy's own rig, in its colour.
local function rig(spec: Spec): Model
	local description = Instance.new("HumanoidDescription")
	local body = spec.colour or PHYSICS_COLOUR
	description.HeadColor = if spec.colour then Color3.fromRGB(245, 205, 170) else PHYSICS_COLOUR
	description.TorsoColor = body
	description.LeftArmColor = body
	description.RightArmColor = body
	description.LeftLegColor = body:Lerp(Color3.new(0, 0, 0), 0.35)
	description.RightLegColor = body:Lerp(Color3.new(0, 0, 0), 0.35)
	local model = Players:CreateHumanoidModelFromDescription(description, Enum.HumanoidRigType.R6)
	description:Destroy()
	return model
end

-- A round's bots are copies of one blank body: Roblox takes a moment to build a rig, and a round can need 24.
local blankBody: Model? = nil
local function botBody(look: BotLooks.Look): Model
	local blank = blankBody
	if not blank then
		local description = Instance.new("HumanoidDescription")
		blank = Players:CreateHumanoidModelFromDescription(description, Enum.HumanoidRigType.R6)
		description:Destroy()
		blankBody = blank
	end
	local model = (blank :: Model):Clone()
	local shirt, skin = Color3.fromRGB(unpack(look.colour)), Color3.fromRGB(unpack(look.skin))
	local shorts = shirt:Lerp(Color3.new(0, 0, 0), BotLooksConfig.ShortsShade)
	local colours = {
		Head = skin,
		["Left Arm"] = skin,
		["Right Arm"] = skin,
		Torso = shirt,
		["Left Leg"] = shorts,
		["Right Leg"] = shorts,
	}
	local body = model:FindFirstChildOfClass("BodyColors")
	for name, colour in colours do
		if body then
			(body :: any)[string.gsub(name, " ", "") .. "Color3"] = colour
		end
		local part = model:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			part.Color = colour
		end
	end
	model:SetAttribute("HT_Look", look.id)
	model:SetAttribute("HT_Shirt", look.shirt)
	return model
end

--- Builds a dummy where the spec says. This takes a moment, because Roblox builds the rig.
function DummyService:Spawn(spec: Spec): Model
	local model = if spec.look then botBody(spec.look) else rig(spec)
	model.Name = spec.name
	model:SetAttribute(Combatants.DUMMY_ATTRIBUTE, true)
	if spec.fights and not spec.fill then
		model:SetAttribute(Combatants.BOT_ATTRIBUTE, true)
	end
	if spec.fill then
		model:SetAttribute(FILL_ATTRIBUTE, true)
		model:SetAttribute("HT_Kit", BotStyles.Kit) -- the kit it fights with, read by every client's looks
	end
	placeAt(model, spec.home)
	local humanoid = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	humanoid.AutoRotate = false
	humanoid.WalkSpeed = 0
	humanoid.UseJumpPower = true
	humanoid.JumpPower = 0
	humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	humanoid:SetStateEnabled(Enum.HumanoidStateType.FallingDown, false)
	humanoid:SetStateEnabled(Enum.HumanoidStateType.Ragdoll, false)
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	-- A round's bot wears its name over its head as a player does (Roblox's own name display), with nothing that
	-- marks it as a bot (the owner, 2026-12-11: "i dont want ppl to know if a bot is a bot actually").
	if spec.fill then
		humanoid.DisplayName = spec.name
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.Viewer
	end
	model.Parent = workspace
	local root = model:WaitForChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)

	-- Body facing follows the heading, the same way a player's does.
	local attachment = Instance.new("Attachment")
	attachment.Name = "HT_Facing"
	attachment.Parent = root
	local align = Instance.new("AlignOrientation")
	align.Name = "HT_Facing"
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment
	align.Attachment0 = attachment
	align.MaxTorque = math.huge
	align.MaxAngularVelocity = math.huge
	align.Responsiveness = moveCfg.FacingResponsiveness
	align.CFrame = spec.home.Rotation
	align.Parent = root

	Knit.GetService("KnockbackService"):RegisterBody(model)
	CollectionService:AddTag(model, Combatants.TAG)
	local dummy: Dummy = {
		spec = spec,
		model = model,
		state = freshState(spec.home),
		lastHit = 0,
		requested = false,
		stationary = false,
		toB = true,
		align = align,
		tracks = loadTracks(humanoid),
		label = if spec.fill then nil else addLabel(model), -- (training dummies keep their label)
		steerX = 0,
		steerZ = 0,
	}
	dummies[model] = dummy
	applyStationary(dummy, spec.stationary == true)
	Knit.GetService("StaggerService"):Set(model, spec.startStagger, true)
	return model
end

--- Puts a dummy somewhere at once, facing that way, with nothing left over from what it was doing. For a
--- round putting the bot on a spawn. Its home doesn't change: falling or a reset still sends it home.
function DummyService:PlaceAt(model: Model, spot: CFrame)
	local dummy = dummies[model]
	if not dummy then
		return
	end
	local home = dummy.spec.home
	dummy.spec.home = spot
	sendHome(self, dummy)
	dummy.spec.home = home
end

--- Asks a dummy to go home as soon as it safely can.
function DummyService:RequestReset(model: Model)
	local dummy = dummies[model]
	if dummy then
		dummy.requested = true
	end
end

--- A stationary target doesn't move for anything. The same dummy can be switched to a normal one.
function DummyService:SetStationary(model: Model, on: boolean)
	local dummy = dummies[model]
	if dummy and dummy.stationary ~= on then
		applyStationary(dummy, on)
		dummy.spec.stationary = on
		sendHome(self, dummy)
	end
end

function DummyService:IsStationary(model: Model): boolean
	local dummy = dummies[model]
	return dummy ~= nil and dummy.stationary
end

--- Puts a dummy to sleep at its home (anchored, never stepped) or wakes it. For dummies nobody is near.
function DummyService:SetDormant(model: Model, on: boolean)
	local sleeper = dummies[model]
	if sleeper and on then
		sleeper.beatDue = nil
		setTell(sleeper, false)
	end
	local dummy = dummies[model]
	if not dummy or (dummy.dormant == true) == on then
		return
	end
	local root = Combatants.rootOf(model)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if on then
		sendHome(self, dummy)
		if humanoid then
			humanoid.WalkSpeed = 0
			humanoid:Move(Vector3.zero, false)
		end
	end
	dummy.dormant = if on then true else nil
	if root and not dummy.stationary then
		root.Anchored = on
		if not on then
			root:SetNetworkOwner(nil)
		end
	end
end

--- Walking speed along its marked path.
function DummyService:SetPatrolSpeed(model: Model, speed: number)
	local dummy = dummies[model]
	if dummy and dummy.spec.patrol then
		dummy.spec.patrol.speed = speed
	end
end

local function playClip(dummy: Dummy, grounded: boolean)
	local state = dummy.state
	local name = "Idle"
	if not grounded or state.knockX then
		name = "Fall"
	elseif state.speed > moveCfg.RestSnapSpeed then
		name = "Run"
	end
	if dummy.clip ~= name then
		if dummy.clip then
			dummy.tracks[dummy.clip]:Stop(CLIP_FADE)
		end
		dummy.tracks[name]:Play(CLIP_FADE)
		dummy.clip = name
	end
	if name == "Run" then
		dummy.tracks.Run:AdjustSpeed(state.speed / RUN_CLIP_SPEED)
	end
end

function DummyService:KnitInit()
	self.DummyReset = Instance.new("BindableEvent")
end

-- THE ADMIN PANEL (AdminService, the owner only, 2026-11-27): with the workspace's HT_BotsPassive on, bots pick
-- nobody (no chasing, no punching); and they always leave alone a player marked HT_AdminIgnored.
local function shunned(character: Model?): boolean
	if workspace:GetAttribute("HT_BotsPassive") == true then
		return true
	end
	local player = character and Players:GetPlayerFromCharacter(character)
	return player ~= nil and player:GetAttribute("HT_AdminIgnored") == true
end

-- The nearest player standing on the floor with the bot, who's finished the tutorial.
local function nearestPlayer(root: BasePart): BasePart?
	local tutorial = Knit.GetService("TutorialService")
	local training = Knit.GetService("TrainingService")
	local best: BasePart? = nil
	local bestDistance = math.huge
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local other = character and Combatants.isAlive(character) and Combatants.rootOf(character)
		if
			other
			and not shunned(character)
			and tutorial:IsReady(player)
			and not training:IsIn(player)
			and math.abs(other.Position.Y - root.Position.Y) <= punchCfg.VerticalLimit
		then
			local distance = (other.Position - root.Position).Magnitude
			if distance < bestDistance then
				best, bestDistance = other, distance
			end
		end
	end
	return best
end

-- A fill bot's target: the nearest other fighter still in the round, at punching height.
local function nearestFighter(root: BasePart, self: Model): BasePart?
	local best: BasePart? = nil
	local bestDistance = math.huge
	for _, model in CollectionService:GetTagged(FIGHTER_TAG) do
		if
			model ~= self
			and model:IsA("Model")
			and model:GetAttribute("HT_Eliminated") == nil
			and not shunned(model)
		then
			local other = Combatants.isAlive(model) and Combatants.rootOf(model)
			if other and math.abs(other.Position.Y - root.Position.Y) <= punchCfg.VerticalLimit then
				local distance = (other.Position - root.Position).Magnitude
				if distance < bestDistance then
					best, bestDistance = other, distance
				end
			end
		end
	end
	return best
end

-- Starts a dash on the bot's body: the burst the server agreed to (MoveService:DashAs), along `dir`, at that speed
-- for that long, on its own movement (Momentum's eased burst; it bends a little toward where it steers, never round).
local function flyDash(dummy: Dummy, dir: Vector3, speed: number, seconds: number)
	local from = dummy.state.speed
	local burst = Momentum.moving(dummy.state, dir.X, dir.Z, from)
	burst.propelLeft = seconds
	burst.dashSeconds = seconds
	burst.dashPeak = speed
	burst.dashFrom = from
	dummy.state = burst
end

-- THE LINKS (design/bot-links-plan.md): a few times a second the brain (Core/BotBrain) looks at what it sees and
-- picks a link: a dash in or the dash punch, what to do with a landed punch's opening, a dash back from the edge.
-- The server checks each on the players' rules (MoveService) before the body moves. True when it made a move.
local function useLinks(
	dummy: Dummy,
	root: BasePart,
	now: number,
	grounded: boolean,
	seen: Vector3?,
	shape: BotBrain.Shape,
	radius: number
): boolean
	local links = fightLinks
	local last = dummy.linkAt
	local every = linksCfg.ThinkSeconds or 0.1
	if not links or (last and now - last < every) then
		return false
	end
	local dt = if last then math.min(now - last, 0.5) else every
	dummy.linkAt = now
	local moves = Knit.GetService("MoveService")
	local position = root.Position
	local x, z = position.X - ARENA_CENTER.X, position.Z - ARENA_CENTER.Z
	local speed = dummy.state.speed
	local dashReady, jumpReady = moves:BotReady(dummy.model, now, speed)
	local distance: number? = nil
	local dirX, dirZ = 0, 0
	if seen then
		local flat = Vector3.new(seen.X - position.X, 0, seen.Z - position.Z)
		distance = flat.Magnitude
		if flat.Magnitude > 0.001 then
			dirX, dirZ = flat.X / flat.Magnitude, flat.Z / flat.Magnitude
		end
	end
	local dashReach = moves:DashReach(speed)
	local nearEdge, outX, outZ = BotBrain.nearEdge(fightCfg.EdgeMargin, radius, x, z, shape)
	local justLanded = dummy.touchedDownAt ~= nil and now - (dummy.touchedDownAt :: number) <= 0.3
	dummy.touchedDownAt = nil -- one look per touchdown
	local mind = dummy.mind or BotBrain.newMind(now)
	local move, after = BotBrain.think(links, mind, {
		now = now,
		distance = distance,
		reach = (dummy.judged or punchCfg).Range,
		dashReach = dashReach,
		dashSafe = distance ~= nil and BotBrain.landsInside(
			fightCfg.EdgeMargin,
			radius,
			x,
			z,
			dirX,
			dirZ,
			dashReach,
			shape
		),
		grounded = grounded,
		dashReady = dashReady,
		jumpReady = jumpReady,
		landedAt = Knit.GetService("CombatService"):BotLandedAt(dummy.model),
		justLanded = justLanded,
		nearEdge = nearEdge,
	}, dt, fightCfg.ReactionSeconds, math.random)
	dummy.mind = after
	if move == "string" then
		-- the opening is used to keep the string going: its next punch goes as soon as the target is in reach
		dummy.lastPunch = now - fightCfg.PunchCooldown
		return false
	elseif move == "dash" or move == "dashPunch" or move == "edgeDash" then
		local dir = if move == "edgeDash"
			then Vector3.new(-outX, 0, -outZ)
			else Vector3.new(dirX, 0, dirZ)
		local kind = if move == "dashPunch" then "dashPunch" else "dash"
		local dashSpeed, seconds = moves:DashAs(dummy.model, kind, dir, speed, now)
		if dashSpeed and seconds and dir.Magnitude > 0.001 then
			flyDash(dummy, dir.Unit, dashSpeed, seconds)
			return true
		end
	elseif move == "jump" then
		local up = moves:JumpAs(dummy.model, speed, now)
		if up then
			local moving = root.AssemblyLinearVelocity
			root.AssemblyLinearVelocity = Vector3.new(moving.X, up, moving.Z)
			return true
		end
	end
	return false
end

-- One moment of thought: returns the stick direction, and presses punch if it's time.
--
-- It's beatable the way a person is. It sees where the target was a moment ago, so moving
-- makes it swing at where you were. It guesses reach differently each swing, so it sometimes
-- swings too early. It doesn't predict or track during the windup, so a sidestep dodges.
-- At a links level it also dashes, jumps and turns some punches into the uppercut (useLinks).
local function think(dummy: Dummy, root: BasePart, now: number, grounded: boolean): (number, number)
	local target = if dummy.spec.fill
		then nearestFighter(root, dummy.model)
		else nearestPlayer(root)
	local position = root.Position
	local seen: Vector3? = nil
	if target then
		local model = target.Parent
		local lagged = if model and model:IsA("Model")
			then Knit.GetService("SpeedAuditService"):PositionAt(model, botCfg.TrackingLag)
			else nil
		seen = lagged or target.Position
	end
	-- the live map's oval and obstacles: the edge it won't run off, and the rocks it goes round
	local live = ActiveArena.get()
	local semiX, semiZ = Round.semiAxes(live)
	local shape: BotBrain.Shape = { semiX = semiX, semiZ = semiZ, obstacles = live.Obstacles }
	local inputX, inputZ = BotBrain.steer(
		botCfg,
		live.StartRadius,
		position.X - ARENA_CENTER.X,
		position.Z - ARENA_CENTER.Z,
		if seen then seen.X - ARENA_CENTER.X else nil,
		if seen then seen.Z - ARENA_CENTER.Z else nil,
		shape
	)
	-- A link made this moment (a dash, a jump) is the move: no punch on top of it.
	if useLinks(dummy, root, now, grounded, seen, shape, live.StartRadius) then
		return inputX, inputZ
	end

	local inReach = false
	local noticed = false
	if seen then
		noticed = (seen - position).Magnitude <= botCfg.NoticeDistance
		local look = root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		if noticed and flat.Magnitude > 0.001 then
			flat = flat.Unit
			inReach = Combat.inHitbox(
				dummy.judged or punchCfg,
				position.X,
				position.Y,
				position.Z,
				flat.X,
				flat.Z,
				seen.X,
				seen.Y,
				seen.Z
			)
		end
	end
	if not noticed then
		dummy.reachSince = nil
	elseif not dummy.reachSince then
		dummy.reachSince = now
	end
	if inReach and BotBrain.shouldPunch(fightCfg, now, dummy.reachSince, dummy.lastPunch) then
		dummy.lastPunch = now
		dummy.judged = BotBrain.judgedPunch(punchCfg, fightCfg.MisjudgeStuds, math.random())
		-- At a links level some punches are thrown as the uppercut instead (the player's Space-in-the-startup upgrade).
		local upgraded = false
		local mind = dummy.mind
		if fightLinks and mind then
			local moves = Knit.GetService("MoveService")
			local speed = dummy.state.speed
			local _, _, ready = moves:BotReady(dummy.model, now, speed)
			local wants = BotBrain.upgrade(
				fightLinks,
				mind,
				speed < CombatConfig.Input.MoveSpeed,
				grounded,
				ready,
				Knit.GetService("CombatService"):BotLastHitNext(dummy.model, now),
				math.random()
			)
			upgraded = wants == "uppercut" and moves:UppercutAs(dummy.model, speed, now)
			mind.lastUpgrade = if upgraded then "uppercut" else nil
		end
		if not upgraded then
			Knit.GetService("CombatService")
				:PunchAs(dummy.model, BotBrain.isWildSwing(fightCfg, math.random()))
		end
		-- Running on, held to Punch.MoveSpeed, like a player's M1 (MovementController).
		dummy.punchedAt = now
	end
	return inputX, inputZ
end

-- A FILL BOT'S THOUGHT (design/bots/ai-rework-plan.md; Core/BotMind decides, this only gathers what it may see and
-- carries out what it chose). It sees every other fighter still in the round where they were BotStyles.TrackingLag
-- ago, moving the way they were moving then, whether a swing of theirs is out and who holds them in a string; it
-- knows nothing of anyone's keys. Its punch and its dash go through the same rules as a player's.
local LEVEL: any = BotStyles.Level
local mindRules: any = CombatConfig.Punch -- what a hit does (Core/HitRules settings): its throw estimates
local mindIds: { [Model]: string } = setmetatable({}, { __mode = "k" }) :: any
local nextMindId = 0
local function mindId(model: Model): string
	local id = mindIds[model]
	if not id then
		nextMindId += 1
		id = `f{nextMindId}`
		mindIds[model] = id
	end
	return id
end

local function mindHitbox(
	fromX: number,
	fromZ: number,
	faceX: number,
	faceZ: number,
	atX: number,
	atZ: number,
	extra: number
): boolean
	local judged = if extra > 0 then BotBrain.judgedPunch(punchCfg, extra, 1) else punchCfg
	return Combat.inHitbox(judged, fromX, 0, fromZ, faceX, faceZ, atX, 0, atZ)
end

local function mindThink(dummy: Dummy, root: BasePart, now: number): (number, number)
	local memory = dummy.mind
	if not memory then
		memory = BotMind.newMemory(now)
		dummy.mind = memory
	end
	assert(memory, "a fill bot's memory")
	memory.slip = math.random()
	-- a hit taken since it last thought: it is busy again (Round keeps who threw it, not this)
	if dummy.lastHit > 0 and dummy.mindHitAt ~= dummy.lastHit then
		dummy.mindHitAt = dummy.lastHit
		BotMind.noteHit(memory, now, nil)
	end
	local combat = Knit.GetService("CombatService")
	local audit = Knit.GetService("SpeedAuditService")
	local lag = LEVEL.TrackingLag
	local others: { BotMind.View } = {}
	local targetsOf: { [string]: number } = {}
	for _, other in dummies do
		if other ~= dummy and other.spec.fill and other.mind and other.mind.target then
			local t = other.mind.target :: string
			targetsOf[t] = (targetsOf[t] or 0) + 1
		end
	end
	for _, model in CollectionService:GetTagged(FIGHTER_TAG) do
		if
			model ~= dummy.model
			and model:IsA("Model")
			and model:GetAttribute("HT_Eliminated") == nil
			and not shunned(model)
		then
			local otherRoot = Combatants.isAlive(model) and Combatants.rootOf(model)
			if
				otherRoot
				and math.abs(otherRoot.Position.Y - root.Position.Y) <= punchCfg.VerticalLimit
			then
				local seen = audit:PositionAt(model, lag) or otherRoot.Position
				local before = audit:PositionAt(model, lag + 0.1)
				local vx, vz = 0, 0
				if before then
					vx, vz = (seen.X - before.X) / 0.1, (seen.Z - before.Z) / 0.1
				end
				local look = otherRoot.CFrame.LookVector
				local swinging, holder = combat:BotSees(model)
				local id = mindId(model)
				table.insert(others, {
					id = id,
					x = seen.X,
					z = seen.Z,
					vx = vx,
					vz = vz,
					facingX = look.X,
					facingZ = look.Z,
					stunned = model:GetAttribute("HT_Stunned") ~= nil,
					knocked = model:GetAttribute("HT_Air") ~= nil,
					lockedBy = if holder then mindId(holder) else nil,
					swinging = swinging,
					crowd = targetsOf[id] or 0,
					blocking = model:GetAttribute("HT_Blocking") ~= nil,
				})
			end
		end
	end
	local vx, vz = Momentum.velocity(dummy.state)
	local finisher, resting = combat:BotString(dummy.model)
	local me: BotMind.Me = {
		view = {
			id = mindId(dummy.model),
			x = root.Position.X,
			z = root.Position.Z,
			vx = vx,
			vz = vz,
			facingX = dummy.state.headingX,
			facingZ = dummy.state.headingZ,
			stunned = false,
			knocked = dummy.state.knockX ~= nil,
			lockedBy = nil,
			swinging = false,
			crowd = 0,
		},
		speed = dummy.state.speed,
		canSwing = not resting
			and now - (dummy.lastPunch or -math.huge) >= punchCfg.Cooldown
			and dummy.model:GetAttribute("HT_Casting") == nil,
		nextIsFinisher = finisher,
		dashReady = (dummy.state.propelCooldownLeft or 0) <= 0
			and (dummy.state.propelLeft or 0) <= 0,
		hitstunOver = dummy.model:GetAttribute("HT_Stunned") == nil,
		guardShare = Knit.GetService("MoveService"):GuardShareOf(dummy.model),
		airborne = dummy.jumpFromY ~= nil and not dummy.grounded,
		attackReady = now >= ((dummy.skillReadyAt or {}).attack or 0),
		mobilityReady = now >= ((dummy.skillReadyAt or {}).mobility or 0),
		jumpReady = dummy.grounded == true
			and dummy.jumpFromY == nil
			and now >= (dummy.jumpReadyAt or 0),
	}
	local live = ActiveArena.get()
	local semiX, semiZ = Round.semiAxes(live)
	local oval: BotMind.Arena =
		{ cx = live.CenterX, cz = live.CenterZ, semiX = semiX, semiZ = semiZ }
	local decision = BotMind.decide(LEVEL, mindRules, oval, me, others, memory, now, mindHitbox)
	dummy.note = `{decision.mode}: {decision.note}`
	if decision.dash then
		local dashed =
			Momentum.tryPropel(dummy.state, moveCfg, decision.stickX, decision.stickZ, "forward")
		if dashed then
			dummy.state = dashed
		end
	end
	-- its guard (F) and counter go through MoveService on a player's rules
	local moves = Knit.GetService("MoveService")
	if moves:BlockAs(dummy.model, decision.block) and decision.counter then
		moves:CounterAs(dummy.model)
	end
	-- its jump: a player's takeoff record (MoveService), lifted with a player's numbers (MovementController)
	local humanoid = (dummy.model :: Model):FindFirstChildOfClass("Humanoid")
	if decision.jump and humanoid and moves:JumpAs(dummy.model) then
		local cc: any = CombatConfig
		local speed = dummy.state.speed
		local up = if speed < cc.Input.MoveSpeed
			then Moves.standingJump(cc.Jump)
			else (Jump.launch(GameConfig.Jump :: any, speed))
		local fx, fz = Momentum.velocity(dummy.state)
		dummy.jumpAt, dummy.jumpFromY = now, root.Position.Y
		dummy.jumpReadyAt = now + (GameConfig.Jump :: any).Cooldown
		humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
		root.AssemblyLinearVelocity = Vector3.new(fx, up, fz)
	end
	-- its slam: allowed only after that jump; the dive is stepped in stepDummy
	if decision.slam and dummy.jumpFromY then
		local target =
			moves:SlamAs(dummy.model, Vector3.new(decision.aimX, dummy.jumpFromY, decision.aimZ))
		if target then
			local slam: any = (CombatConfig :: any).Slam
			local moving = root.AssemblyLinearVelocity
			local entry = math.sqrt(moving.X * moving.X + moving.Z * moving.Z)
			dummy.dive = {
				at = now,
				t = 0,
				target = target,
				floorY = dummy.jumpFromY :: number,
				vx = moving.X,
				vz = moving.Z,
				maxSpeed = math.min(slam.MaxSteerSpeed, math.max(entry, slam.MinSteerSpeed)),
			}
		end
	end
	-- its kit's skill, pressed as a player presses it (SpecialService:CastAs)
	local slot = decision.special
	if slot then
		local id, skill = Knit.GetService("SpecialService"):CastAs(
			dummy.model,
			slot,
			Vector3.new(decision.aimX, root.Position.Y, decision.aimZ)
		)
		if id and skill then
			local ready = dummy.skillReadyAt or {}
			ready[slot] = now + skill.Cooldown
			dummy.skillReadyAt = ready
			BotMind.noteHit(memory, now, nil)
			local toward =
				Vector3.new(decision.aimX - root.Position.X, 0, decision.aimZ - root.Position.Z)
			if id == "GutPunch" and toward.Magnitude > 1 then
				-- the run: straight at where it aimed, no further than the run's cap or just past the target
				dummy.run = {
					startAt = now + skill.Startup,
					dirX = toward.Unit.X,
					dirZ = toward.Unit.Z,
					speed = skill.Speed,
					left = math.min(skill.Speed * skill.MaxSeconds, toward.Magnitude + 2),
					contact = skill.Contact,
				}
			end
			return 0, 0
		end
	end
	if decision.punch then
		dummy.lastPunch = now
		BotMind.noteHit(memory, now, nil) -- throwing is not doing nothing
		combat:PunchAs(dummy.model, false, true)
		-- Running on, held to Punch.MoveSpeed, like a player's M1 (MovementController).
		dummy.punchedAt = now
	end
	return decision.stickX, decision.stickZ
end

-- A trainer's target: the nearest player in free practice inside its radius, at punching height.
local function trainerTarget(dummy: Dummy, root: BasePart): BasePart?
	local trainer = dummy.spec.trainer
	if not trainer then
		return nil
	end
	local best: BasePart? = nil
	local bestDistance = math.huge
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local other = character
			and player:GetAttribute("HT_TrainingFree") == true
			and not shunned(character)
			and Combatants.isAlive(character)
			and Combatants.rootOf(character)
		if
			other
			and TrainingGrounds.inReach(
				trainer.x,
				trainer.z,
				trainer.radius,
				other.Position.X,
				other.Position.Z
			)
			and math.abs(other.Position.Y - root.Position.Y) <= punchCfg.VerticalLimit
		then
			local distance = (other.Position - root.Position).Magnitude
			if distance < bestDistance then
				best, bestDistance = other, distance
			end
		end
	end
	return best
end

-- A trainer's moment of thought: the same eyes and the same punch rules as `think`, on its own settings, tied to
-- its spot. An Attacker (Moves false) turns to face its target instead of walking at it.
local function trainerThink(
	dummy: Dummy,
	root: BasePart,
	now: number,
	target: BasePart?
): (number, number)
	local trainer = dummy.spec.trainer :: any
	local bot = trainer.bot
	local position = root.Position
	-- thought skipped for a while (stunned, launched, held in a string): the beat starts again with a fresh warning
	local skipped = dummy.thoughtAt ~= nil
		and now - (dummy.thoughtAt :: number) > (bot.SkipSeconds or 0.15)
	dummy.thoughtAt = now
	local seen: Vector3? = nil
	if target then
		local model = target.Parent
		local lagged = if model and model:IsA("Model")
			then Knit.GetService("SpeedAuditService"):PositionAt(model, bot.TrackingLag)
			else nil
		seen = lagged or target.Position
	end
	local inputX, inputZ = TrainingGrounds.botSteer(
		bot,
		trainer.x,
		trainer.z,
		trainer.radius,
		position.X,
		position.Z,
		if seen then seen.X else nil,
		if seen then seen.Z else nil
	)
	local inReach, noticed = false, false
	if seen then
		local toward = Vector3.new(seen.X - position.X, 0, seen.Z - position.Z)
		noticed = toward.Magnitude <= bot.NoticeDistance
		-- standing its ground, it turns on the spot to look at whoever is there
		if
			noticed
			and toward.Magnitude > 0.5
			and inputX == 0
			and inputZ == 0
			and not dummy.state.knockX
		then
			local turned = table.clone(dummy.state)
			turned.headingX, turned.headingZ = toward.Unit.X, toward.Unit.Z
			dummy.state = turned
		end
		local look = root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		if noticed and flat.Magnitude > 0.001 then
			flat = flat.Unit
			inReach = Combat.inHitbox(
				dummy.judged or punchCfg,
				position.X,
				position.Y,
				position.Z,
				flat.X,
				flat.Z,
				seen.X,
				seen.Y,
				seen.Z
			)
		end
	end
	if not noticed then
		dummy.reachSince = nil
	elseif not dummy.reachSince then
		dummy.reachSince = now
	end
	if bot.Beat then
		-- A CLASH DUMMY: a steady beat, so you can time your punch with its own. The first swing comes a full beat
		-- after you step up; each is warned by the flash, Tell seconds before.
		if not noticed then
			dummy.beatDue = nil
			setTell(dummy, false)
			return inputX, inputZ
		end
		local due = dummy.beatDue or (now + bot.Beat)
		if skipped then
			due = math.max(due, now + bot.Tell + (bot.WarnPad or 0.1))
		end
		dummy.beatDue = due
		setTell(dummy, now >= due - bot.Tell)
		if now >= due then
			dummy.beatDue = now + bot.Beat
			setTell(dummy, false)
			if inReach then
				dummy.lastPunch = now
				dummy.judged = punchCfg
				Knit.GetService("CombatService"):PunchAs(dummy.model, false)
				dummy.punchedAt = now
			end
		end
		return inputX, inputZ
	end
	if inReach and BotBrain.shouldPunch(bot, now, dummy.reachSince, dummy.lastPunch) then
		dummy.lastPunch = now
		dummy.judged = BotBrain.judgedPunch(punchCfg, bot.MisjudgeStuds, math.random())
		Knit.GetService("CombatService")
			:PunchAs(dummy.model, BotBrain.isWildSwing(bot, math.random()))
		dummy.punchedAt = now
	end
	return inputX, inputZ
end

-- Should the bot fight right now? Only if someone is ready to be fought.
local function shouldFight(): boolean
	-- The attribute is for work/test-harness, which needs it to punch only on cue.
	if not botCfg.Fights or workspace:GetAttribute("HT_TestBotQuiet") then
		return false
	end
	local tutorial = Knit.GetService("TutorialService")
	for _, player in Players:GetPlayers() do
		if tutorial:IsReady(player) then
			return true
		end
	end
	return false
end

local function stepDummy(
	self: any,
	dummy: Dummy,
	root: BasePart,
	humanoid: Humanoid,
	now: number,
	dt: number
)
	-- Stuck in a wall by a knock: held where it hit until the stick is over, then it drops.
	if dummy.stuckUntil then
		if now < dummy.stuckUntil and dummy.stuckAt then
			root.AssemblyLinearVelocity = Vector3.zero
			root.CFrame = dummy.stuckAt
			return
		end
		dummy.stuckUntil, dummy.stuckAt = nil, nil
	end
	local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
	local air = dummy.model:GetAttribute("HT_Air")
	-- Touching down (its links read this: near the edge it may dash back in, design/bot-links-plan.md).
	local airborne = not grounded or air ~= nil
	if dummy.wasAir and not airborne then
		dummy.touchedDownAt = now
	end
	dummy.wasAir = airborne
	-- A hit ends a dash of its own, as it does a player's: the burst stops, and the knock takes over.
	if (dummy.state.propelLeft or 0) > 0 and dummy.model:GetAttribute("HT_Stunned") ~= nil then
		local ended = table.clone(dummy.state)
		ended.propelLeft = nil
		dummy.state = ended
	end
	-- A clash dummy that stopped thinking (stunned, launched, held) puts its warning out at once
	if
		dummy.tell
		and dummy.tell.Enabled
		and now - (dummy.thoughtAt or 0) > ((dummy.spec.trainer :: any).bot.SkipSeconds or 0.15)
	then
		setTell(dummy, false)
	end
	-- Held on a round's spawn through the countdown, or out of the round: it stands still and leaves
	-- everyone alone.
	local held = dummy.model:GetAttribute("HT_RoundHold") ~= nil
	local stunned = dummy.model:GetAttribute("HT_Stunned") ~= nil or held
	-- The owner's Bots button (HT_BotsFrozen): nobody fights or chases, but every bot still takes its
	-- stuns, pushes and launches in full. (Until rework-13 a stopped bot skipped this whole step at
	-- WalkSpeed 0, which braked every push: a 70 studs/s finisher moved one 7 studs instead of 41.)
	local botsStopped = workspace:GetAttribute(FROZEN_ATTRIBUTE) == true
	local inRound = CollectionService:HasTag(dummy.model, FIGHTER_TAG)
	local fighting = dummy.spec.fights == true
		and (if dummy.spec.fill
			then inRound and botCfg.Fights and not workspace:GetAttribute("HT_TestBotQuiet")
			else shouldFight())
		and not held
		and dummy.model:GetAttribute("HT_Eliminated") == nil
		and not botsStopped
	-- a training-section bot fights whoever is in its ring, and nobody else
	local trainerSees = if dummy.spec.trainer
			and not held
			and not botsStopped
		then trainerTarget(dummy, root)
		else nil
	fighting = fighting or trainerSees ~= nil

	-- In a clash: walks to the spot it was given and holds there, looking at the other fighter.
	local clashAt = dummy.model:GetAttribute("HT_ClashAt") :: Vector3?
	if clashAt then
		local face = dummy.model:GetAttribute("HT_ClashFace") :: Vector3?
		if face then
			dummy.state = Momentum.new(face.X, face.Z)
			dummy.align.CFrame = CFrame.lookAt(Vector3.zero, face)
		end
		local offset = Vector3.new(clashAt.X - root.Position.X, 0, clashAt.Z - root.Position.Z)
		-- It gets there once, then stays. A server-run Humanoid overshoots, and chasing the spot
		-- again from the far side only makes it swing further each time.
		local walk = if dummy.clashSpot == clashAt
			then 0
			else Clash.alignSpeed(GameConfig.Clash, offset.Magnitude)
		if walk == 0 and dummy.clashSpot ~= clashAt then
			dummy.clashSpot = clashAt
			local velocity = root.AssemblyLinearVelocity
			root.AssemblyLinearVelocity = Vector3.new(0, velocity.Y, 0)
		end
		humanoid.WalkSpeed = walk
		humanoid:Move(if walk > 0 then offset.Unit else Vector3.zero, false)
		dummy.lastHit = now
		return
	end
	dummy.clashSpot = nil

	-- The target of someone's ultimate: set to its timeline, then flown off on its scripted flight
	-- (UltimateService, Core/Ultimates). Nothing else moves it meanwhile.
	local ult = Knit.GetService("UltimateService"):CarriedPose(dummy.model)
	if ult then
		local line = ult.line
		local t = Ultimates.clock(line, workspace:GetServerTimeNow() - ult.startedAt) -- (the pauses in, kits-8i)
		humanoid.WalkSpeed = 0
		humanoid:Move(Vector3.zero, false)
		dummy.state = Momentum.stopped(dummy.state)
		dummy.lastHit = now
		if ult.role == "attacker" then
			-- a bot throwing the ultimate: stood where the timeline puts it, facing its target, as a player's own
			-- client stands them (UltimateController), until attackerFree lets it go (UltimateService)
			local mine, theirs =
				Ultimates.pose(line, math.min(t, line.cinematic), ult.attackerStart or Vector3.zero)
			local at = ult.anchor:PointToWorldSpace(mine)
			local faces = ult.anchor:PointToWorldSpace(theirs)
			root.CFrame = CFrame.lookAt(at, Vector3.new(faces.X, at.Y, faces.Z))
			root.AssemblyLinearVelocity = Vector3.zero
		elseif t < line.cinematic then
			local _, at = Ultimates.pose(line, t, Vector3.zero)
			local spot = ult.anchor:PointToWorldSpace(at)
			-- facing back toward the attacker, who stands behind them (+Z in the anchor), turned as the timeline turns
			-- it (kits-8a: the same pose the fighters' screens show, so everyone else sees the fold and the flip too)
			local toward = ult.anchor:PointToWorldSpace(at + Vector3.new(0, 0, 1))
			root.CFrame = Ultimates.targetCFrame(spot, toward, Ultimates.tilt(line, t))
			root.AssemblyLinearVelocity = Vector3.zero
		else
			-- on from the knockback at its speed and turn (kits-8a, Ultimates.flight: no stall, no snap)
			local flying, velocity = Ultimates.flight(
				line,
				ult.anchor,
				ult.flightFrom or root.Position,
				ult.flightEnd,
				GameConfig.Ultimate.FlightSeconds,
				18,
				t
			)
			root.CFrame = flying
			root.AssemblyLinearVelocity = velocity
		end
		return
	end

	-- Stunned by a punch of someone's string: LOCKED in front of them, facing them, the same way a
	-- player's own client does it (MovementController): held at the distance it was at when the lock
	-- began (Combat.lockDistance) and FOLLOWING the spot smoothly, carried at the puncher's speed so their
	-- step moves both (Combat.lockFollow). Never snapped or dragged in.
	local locked = dummy.model:FindFirstChild("HT_DraggedBy")
	local by = if locked and locked:IsA("ObjectValue") then locked.Value else nil
	local byRoot = if by and by:IsA("Model") then Combatants.rootOf(by) else nil
	if stunned and not held and byRoot and not dummy.stationary then
		local punch = GameConfig.Punch
		local look = byRoot.CFrame.LookVector
		local moving = byRoot.AssemblyLinearVelocity
		local from = byRoot.Position
		if by ~= dummy.lockBy or now - (dummy.lockSeenAt or -math.huge) > 0.4 then
			local gap = Vector3.new(root.Position.X - from.X, 0, root.Position.Z - from.Z)
			dummy.lockBy = by :: Model
			dummy.lockAhead = Combat.lockDistance(punch, gap.Magnitude)
		end
		dummy.lockSeenAt = now
		-- The spot CombatService picked for this punch (HT_LockSpot: in front of them, a step on), still
		-- between punches; without one, in front of their body now.
		local lockSpot = dummy.model:GetAttribute("HT_LockSpot") :: Vector3?
		local x, z
		if lockSpot then
			x, z = lockSpot.X, lockSpot.Z
			moving = Vector3.zero
		else
			x, z = Combat.lockSpot(punch, from.X, from.Z, look.X, look.Z, dummy.lockAhead)
		end
		-- Never through a wall: it stops at the first solid thing between the puncher and the spot.
		local start = byRoot.Position
		local toward = Vector3.new(x - start.X, 0, z - start.Z)
		if not lockSpot and toward.Magnitude > 0.01 then
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
			params.RespectCanCollide = true
			params.IgnoreWater = true
			local hit = workspace:Raycast(
				start,
				toward.Unit * (toward.Magnitude + punch.LockBodyRadius),
				params
			)
			x, z = Combat.clipLock(punch, start.X, start.Z, x, z, if hit then hit.Distance else nil)
		end
		local nx, nz =
			Combat.lockFollow(punch, root.Position.X, root.Position.Z, x, z, moving.X, moving.Z, dt)
		local spot = Vector3.new(nx, root.Position.Y, nz)
		local stepped = Vector3.new(nx - root.Position.X, 0, nz - root.Position.Z)
		humanoid.WalkSpeed = 0
		humanoid:Move(Vector3.zero, false)
		root.CFrame = CFrame.lookAt(spot, Vector3.new(from.X, spot.Y, from.Z))
		local flat = if dt > 0 then stepped / dt else Vector3.zero
		root.AssemblyLinearVelocity = Vector3.new(flat.X, root.AssemblyLinearVelocity.Y, flat.Z)
		dummy.state = Momentum.stopped(dummy.state)
		dummy.lastHit = now
		return
	end

	local busy = air ~= nil or stunned or (not grounded and not dummy.stationary)
	if busy then
		dummy.busySince = dummy.busySince or now
	else
		dummy.busySince = nil
	end
	local patrol = dummy.spec.patrol
	if
		TrainingLayout.shouldReset(trainingCfg, {
			fell = root.Position.Y
				< (dummy.spec.fallY or (trainingCfg.CenterY - trainingCfg.FallDepth)),
			busy = busy,
			busyFor = if dummy.busySince then now - dummy.busySince else 0,
			-- A bot that's fighting is meant to be away from home.
			-- A trainer WALKS home when nobody is left to fight; it is only put back if it was knocked well
			-- out of its ring.
			displaced = patrol == nil and not fighting and not dummy.spec.fill and (
				root.Position - dummy.spec.home.Position
			).Magnitude > (if dummy.spec.trainer
				then dummy.spec.trainer.radius + 4
				else HOME_TOLERANCE),
			sinceHit = now - dummy.lastHit,
			requested = dummy.requested,
		}, dummy.spec.resetSeconds)
	then
		if dummy.spec.fill then
			-- out for good: the round hears it (DummyReset), then the body goes
			if root.Position.Y < (dummy.spec.fallY or -math.huge) and dummies[dummy.model] then
				dummies[dummy.model] = nil
				self.DummyReset:Fire(dummy.model)
				local model = dummy.model
				task.delay(1, function()
					model:Destroy()
				end)
			end
			return
		end
		sendHome(self, dummy)
		return
	end
	-- Stagger goes back too once it has stood still: a target that hasn't moved can still have been hit.
	if
		dummy.stationary
		and dummy.lastHit > 0
		and now - dummy.lastHit >= dummy.spec.resetSeconds
	then
		sendHome(self, dummy)
		return
	end
	if dummy.stationary then
		return
	end

	-- A FILL BOT'S OWN JUMP AND SLAM. Back on the floor its jump is over. A slam's dive is the client's dive
	-- (MovementController): the velocity at the click is kept, extra pull blends in, the flat path is steered to the
	-- landing (Moves.diveSteer); touching down, the slam lands through MoveService as a player's does.
	dummy.grounded = grounded
	if grounded and dummy.jumpAt and now - dummy.jumpAt > 0.2 and not dummy.dive then
		dummy.jumpAt, dummy.jumpFromY = nil, nil
	end
	local dive = dummy.dive
	if dive then
		local slam: any = (CombatConfig :: any).Slam
		if stunned or air ~= nil or now - dive.at > slam.ArmSeconds then
			dummy.dive = nil
		elseif grounded and dive.t > 0.05 then
			dummy.dive = nil
			dummy.jumpAt, dummy.jumpFromY = nil, nil
			dummy.state = Momentum.stopped(dummy.state)
			Knit.GetService("MoveService"):SlamLandAs(dummy.model)
		else
			dive.t += dt
			local moving = root.AssemblyLinearVelocity
			local pull = slam.DiveGravity * math.min(dive.t / math.max(slam.DiveBlend, 0.001), 1)
			local vy = moving.Y - pull * dt
			local height = math.max(root.Position.Y - dive.floorY, 0)
			local timeLeft = Moves.fallTime(height, vy, workspace.Gravity + pull)
			dive.vx, dive.vz = Moves.diveSteer(
				dive.vx,
				dive.vz,
				dive.target.X - root.Position.X,
				dive.target.Z - root.Position.Z,
				timeLeft,
				slam.SteerAccel,
				dive.maxSpeed,
				dt
			)
			humanoid.WalkSpeed = 0
			humanoid:Move(Vector3.zero, false)
			root.AssemblyLinearVelocity = Vector3.new(dive.vx, vy, dive.vz)
			local heading = Vector3.new(dive.vx, 0, dive.vz)
			if heading.Magnitude > 2 then
				dummy.align.CFrame = CFrame.lookAt(Vector3.zero, heading)
			end
			return
		end
	end

	-- A FILL BOT'S SKILL RUN (the Boxer's Gut Punch): planted through its startup, then straight along its aim at
	-- the skill's speed until it has gone its length or someone is within Contact ahead (SpecialService's run then
	-- throws the punch), then a skid. A hit, a throw or the floor going stops it. Any other skill plants it.
	local run = dummy.run
	if run then
		if stunned or air ~= nil or not grounded and now > run.startAt + 0.1 or run.left <= 0 then
			dummy.run = nil
			if not stunned and air == nil then
				dummy.state = Momentum.moving(dummy.state, run.dirX, run.dirZ, 12)
			end
		else
			humanoid.WalkSpeed = 0
			humanoid:Move(Vector3.zero, false)
			local dir = Vector3.new(run.dirX, 0, run.dirZ)
			dummy.align.CFrame = CFrame.lookAt(Vector3.zero, dir)
			if now < run.startAt then
				root.AssemblyLinearVelocity = Vector3.new(0, root.AssemblyLinearVelocity.Y, 0)
				return
			end
			for _, other in CollectionService:GetTagged(Combatants.TAG) do
				local otherRoot = other ~= dummy.model and Combatants.rootOf(other)
				if otherRoot then
					local offset = otherRoot.Position - root.Position
					local flat = Vector3.new(offset.X, 0, offset.Z)
					if
						flat.Magnitude <= run.contact
						and flat:Dot(dir) > 0
						and math.abs(offset.Y) <= 6
					then
						run.left = 0
					end
				end
			end
			if run.left > 0 then
				run.left -= run.speed * dt
				root.AssemblyLinearVelocity = Vector3.new(
					run.dirX * run.speed,
					root.AssemblyLinearVelocity.Y,
					run.dirZ * run.speed
				)
				return
			end
		end
	end

	-- A launched body loses its push at the same rate as on the floor, so an uppercut
	-- carries as far as any other hit of that strength.
	local inputX, inputZ = 0, 0
	if dummy.spec.trainer then
		if not air and not stunned and not workspace:GetAttribute("HT_TestBotQuiet") then
			inputX, inputZ = trainerThink(dummy, root, now, trainerSees)
		end
	elseif fighting and not air and not stunned then
		if dummy.spec.fill then
			inputX, inputZ = mindThink(dummy, root, now)
			-- a skill being cast plants it (the Barrage stands its ground), as a player's client does
			if dummy.model:GetAttribute("HT_Casting") ~= nil then
				inputX, inputZ = 0, 0
			end
		else
			inputX, inputZ = think(dummy, root, now, grounded)
		end
	elseif dummy.spec.fill and dummy.model:GetAttribute("HT_Blocking") ~= nil then
		-- thrown, stunned or out of the fight: its F is let go
		Knit.GetService("MoveService"):BlockAs(dummy.model, false)
	end
	-- Off the floor and free to act, it fights where it is being thrown, as a player would.
	if grounded or stunned or dummy.spec.trainer then
		dummy.steerX, dummy.steerZ = 0, 0
	elseif fighting and botCfg.AirSteers then
		-- Launched, it makes for the middle of the arena: away from the edge, like a person would.
		do
			local away =
				Vector3.new(ARENA_CENTER.X - root.Position.X, 0, ARENA_CENTER.Z - root.Position.Z)
			if away.Magnitude > 0.01 then
				local share = DiveKick.launchSteerShare(
					kickCfg,
					dummy.model:GetAttribute("HT_Stagger") or 0,
					GameConfig.Stagger.Max
				)
				dummy.steerX, dummy.steerZ = DiveKick.airSteer(
					dummy.steerX,
					dummy.steerZ,
					away.Unit.X,
					away.Unit.Z,
					kickCfg.LaunchSteerSpeed
						* share
						* (if dummy.spec.fill then LEVEL.AirSteerShare else botCfg.AirSteerShare),
					kickCfg.LaunchSteerAcceleration * share,
					dt
				)
			end
		end
	end
	dummy.state = Momentum.step(
		dummy.state,
		moveCfg,
		inputX,
		inputZ,
		grounded or air == "float",
		dt,
		nil,
		nil,
		(botCfg :: any).TopSpeed
	)
	-- THE WALL STICK: a knock fast and head-on into a wall holds it there (Core/Moves.wallSticks).
	do
		local knock = (CombatConfig :: any).Knock
		local kx, kz = dummy.state.knockX or 0, dummy.state.knockZ or 0
		local ks = math.sqrt(kx * kx + kz * kz)
		if ks >= knock.WallStickSpeed then
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
			params.RespectCanCollide = true
			local hit = workspace:Raycast(
				root.Position,
				Vector3.new(kx, 0, kz) / ks * (knock.WallStickReach + ks * dt),
				params
			)
			if
				hit
				and math.abs(hit.Normal.Y) < 0.5
				and Moves.wallSticks(knock, kx, kz, hit.Normal.X, hit.Normal.Z)
			then
				dummy.state = Momentum.stopped(dummy.state)
				dummy.stuckUntil = now + knock.WallStickSeconds
				-- pressed against the wall's face, not held where the ray first saw it (4 studs short: found in play)
				local flatHit = Vector3.new(hit.Position.X, root.Position.Y, hit.Position.Z)
				dummy.stuckAt = root.CFrame.Rotation + flatHit + hit.Normal * knock.WallStickGap
				root.AssemblyLinearVelocity = Vector3.zero
				root.CFrame = dummy.stuckAt :: CFrame
				Knit.GetService("KnockbackService"):WallStuck(dummy.model, nil, ks)
				return
			end
		end
	end
	-- Throwing M1s: running, no faster than Punch.MoveSpeed (Combat.stringSpeed).
	if grounded and (dummy.state.propelLeft or 0) <= 0 then
		local capped = Combat.stringSpeed(punchCfg, dummy.state.speed, dummy.punchedAt, now)
		-- never through the one it's punching (Combat.frontRoom), like a player
		if dummy.punchedAt and now - dummy.punchedAt <= punchCfg.MoveSeconds and dt > 0 then
			local others: { { x: number, z: number } } = {}
			for _, other in CollectionService:GetTagged(Combatants.TAG) do
				local otherRoot = other ~= dummy.model and Combatants.rootOf(other)
				if otherRoot then
					local offset = otherRoot.Position - root.Position
					if offset.Magnitude < 12 then
						table.insert(others, { x = offset.X, z = offset.Z })
					end
				end
			end
			capped = math.min(
				capped,
				Combat.frontRoom(punchCfg, dummy.state.headingX, dummy.state.headingZ, others) / dt
			)
		end
		if capped < dummy.state.speed then
			local slowed = table.clone(dummy.state)
			slowed.speed = capped
			dummy.state = slowed
		end
	end
	-- Settling after its string, like a player's (Core/Legs.settleStep): once the punch is over and it stands, its body
	-- steps forward up to Legs.SETTLE_BOT, eased in, and never into whoever is in front (the owner, 2026-12-06: "only the leg
	-- follows, rest of the body stays", then "A, really move")
	local sincePunch = if dummy.punchedAt then now - dummy.punchedAt else math.huge
	if
		grounded
		and not busy
		and air == nil
		and dummy.state.speed < 1
		and sincePunch > Legs.SETTLE_BOT_FROM
		and sincePunch < Legs.SETTLE_WITHIN + 0.6
		and dt > 0
	then
		if dummy.settleFor ~= dummy.punchedAt then
			dummy.settleFor, dummy.settled = dummy.punchedAt, 0
		end
		local gone = dummy.settled or 0
		local delta = (Legs.SETTLE_BOT - gone) * (1 - math.exp(-dt * Legs.SETTLE_EASE))
		if delta > 0.0005 then
			local others: { { x: number, z: number } } = {}
			for _, other in CollectionService:GetTagged(Combatants.TAG) do
				local otherRoot = other ~= dummy.model and Combatants.rootOf(other)
				if otherRoot then
					local offset = otherRoot.Position - root.Position
					if offset.Magnitude < 12 then
						table.insert(others, { x = offset.X, z = offset.Z })
					end
				end
			end
			delta = math.min(
				delta,
				math.max(
					Combat.frontRoom(punchCfg, dummy.state.headingX, dummy.state.headingZ, others),
					0
				)
			)
			if delta > 0 then
				dummy.settled = gone + delta
				root.CFrame += Vector3.new(
					dummy.state.headingX * delta,
					0,
					dummy.state.headingZ * delta
				)
			end
		end
	end
	if air == "hold" then
		dummy.lastHit = now
		dummy.state = Momentum.stopped(dummy.state)
		root.AssemblyLinearVelocity = Vector3.zero
	end
	-- The marked path carries on once a hit has run its course. It's only ever the path.
	if
		patrol
		and patrol.speed > 0
		and grounded
		and air == nil
		and not stunned
		and not dummy.state.knockX
		and now - dummy.lastHit >= trainingCfg.Patrol.ResumeSeconds
	then
		local toB, dirX, dirZ = TrainingLayout.patrolStep(
			root.Position.X,
			root.Position.Z,
			patrol.ax,
			patrol.az,
			patrol.bx,
			patrol.bz,
			dummy.toB,
			PATROL_ARRIVE
		)
		dummy.toB = toB
		dummy.state = Momentum.moving(dummy.state, dirX, dirZ, patrol.speed)
	elseif patrol and patrol.speed <= 0 and not dummy.state.knockX then
		dummy.state = Momentum.stopped(dummy.state)
	end
	local pondCfg: any = GameConfig.Pond
	local live = ActiveArena.get()
	local wade = if pondCfg.Enabled
		then Pond.speedShare(
			live.Pond,
			pondCfg.SpeedMultiplier,
			pondCfg.MaxRootAboveFloor,
			root.Position.X - live.CenterX,
			root.Position.Z - live.CenterZ,
			root.Position.Y - live.CenterY
		)
		else 1
	-- blocking, it moves at Block.MoveShare, as a player does (MovementController)
	local blockShare = if dummy.model:GetAttribute("HT_Blocking") ~= nil
		then (CombatConfig :: any).Block.MoveShare
		else 1
	local x, z = Momentum.velocity(
		dummy.state,
		Combat.staggerSpeedShare(GameConfig.Stagger, dummy.model:GetAttribute("HT_Stagger") or 0)
			* wade
			* blockShare
	)
	if grounded then
		dummy.slammed = false
	elseif air == nil then
		x += dummy.steerX
		z += dummy.steerZ
	end
	if air == "float" then
		root.AssemblyLinearVelocity = Vector3.new(
			x + dummy.steerX,
			AirRecovery.fallVelocity(
				GameConfig.AirRecovery,
				workspace.Gravity,
				kickCfg.AirGravityScale,
				root.AssemblyLinearVelocity.Y,
				dt
			),
			z + dummy.steerZ
		)
	elseif air == nil and not grounded and not dummy.slammed and not stunned then
		-- The same fall as a player's, so a launch looks the same on it.
		local moving = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(
			moving.X,
			AirRecovery.fallVelocity(GameConfig.AirRecovery, workspace.Gravity, 1, moving.Y, dt),
			moving.Z
		)
	end
	local speed = math.sqrt(x * x + z * z)
	humanoid.WalkSpeed = speed
	humanoid:Move(if speed > 0.01 then Vector3.new(x, 0, z) / speed else Vector3.zero, false)
	dummy.align.CFrame =
		CFrame.lookAt(Vector3.zero, Vector3.new(dummy.state.headingX, 0, dummy.state.headingZ))
	local face = dummy.model:GetAttribute("HT_HoldFace") :: Vector3?
	if air == "hold" and face then
		dummy.align.CFrame = CFrame.lookAt(Vector3.zero, face)
	end
end

--- Builds fill bots at these spots (they wait there until a round places them). Yields while the rigs are
--- built. Each is one of the regulars (Core/BotLooks), never the same one as a bot that is still here.
local dealing: { [number]: boolean } = {} -- numbers of fill bots being built right now (SpawnFill yields)
function DummyService:SpawnFill(spots: { CFrame }): { Model }
	local taken = table.clone(dealing)
	for model, dummy in dummies do
		if dummy.spec.fill and dummy.spec.look and model.Parent then
			taken[dummy.spec.look.number] = true
		end
	end
	local numbers = BotLooks.free(taken, #spots)
	for _, n in numbers do
		dealing[n] = true
	end
	local made: { Model } = {}
	for i, spot in spots do
		local look = BotLooks.deal(BotLooksConfig, numbers[i])
		local ok, model = pcall(self.Spawn, self, {
			name = look.name,
			look = look,
			home = spot,
			startStagger = 0,
			resetSeconds = botCfg.ReturnSeconds,
			fights = true,
			fill = true,
			colour = Color3.fromRGB(unpack(look.colour)),
			fallY = arena.CenterY - arena.EliminationDepth,
		})
		-- the number is held until the bot is here to hold it (or it failed, and with it the rest of the batch)
		dealing[numbers[i]] = nil
		if not ok then
			for j = i + 1, #numbers do
				dealing[numbers[j]] = nil
			end
			error(model, 0)
		end
		table.insert(made, model)
	end
	return made
end

--- Every fill bot that's still here.
function DummyService:FillBots(): { Model }
	local list: { Model } = {}
	for model, dummy in dummies do
		if dummy.spec.fill and model.Parent then
			table.insert(list, model)
		end
	end
	return list
end

--- Removes every fill bot (a round has ended).
function DummyService:ClearFill()
	for model, dummy in dummies do
		if dummy.spec.fill then
			dummies[model] = nil
			model:Destroy()
		end
	end
end

--- A fill bot's new home: where a round put it, so nothing ever sends it back to the lobby.
function DummyService:SetHome(model: Model, spot: CFrame)
	local dummy = dummies[model]
	if dummy and dummy.spec.fill then
		dummy.spec.home = spot
	end
end

--- Takes a body away for good, without it being rebuilt.
function DummyService:Remove(model: Model)
	dummies[model] = nil
	model:Destroy()
end

-- Studio, or the place's owners: group rank 254+ (the group's owner and its top admins), or the user who owns it.
local function mayFreeze(player: Player): boolean
	if RunService:IsStudio() then
		return true
	end
	if game.CreatorType == Enum.CreatorType.Group then
		local ok, rank = pcall(player.GetRankInGroup, player, game.CreatorId)
		return ok and rank >= 254
	end
	return player.UserId == game.CreatorId
end

function DummyService:KnitStart()
	local freezeToggle = Net.server("BotsFreezeToggle")
	local lastFreeze: { [Player]: number } = {}
	local function grant(player: Player)
		if mayFreeze(player) then
			player:SetAttribute(CAN_FREEZE_ATTRIBUTE, true)
		end
	end
	Players.PlayerAdded:Connect(grant)
	for _, player in Players:GetPlayers() do
		task.spawn(grant, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastFreeze[player] = nil
	end)
	freezeToggle.OnServerEvent:Connect(function(player: Player)
		if player:GetAttribute(CAN_FREEZE_ATTRIBUTE) ~= true then
			return
		end
		local now = os.clock()
		if now - (lastFreeze[player] or -math.huge) < FREEZE_TOGGLE_SECONDS then
			return
		end
		lastFreeze[player] = now
		workspace:SetAttribute(
			FROZEN_ATTRIBUTE,
			if workspace:GetAttribute(FROZEN_ATTRIBUTE) then nil else true
		)
	end)

	-- The 1v1 arena's bot is only for someone alone in the server. Anyone else has real people to fight.
	if GameConfig.Debug.TestFloor then
		local bot: Model? = nil
		local building = false
		local function syncBot()
			local alone = #Players:GetPlayers() == 1 and botCfg.Enabled
			if not alone and bot then
				self:Remove(bot)
				bot = nil
			elseif alone and not bot and not building then
				building = true
				task.spawn(function()
					local position = ARENA_CENTER + BOT_SPOT
					bot = self:Spawn({
						name = "TestBot1",
						home = CFrame.lookAt(position, position + Vector3.zAxis),
						startStagger = 0,
						resetSeconds = botCfg.ReturnSeconds,
						fights = true,
						fallY = arena.CenterY - arena.EliminationDepth,
					})
					building = false
					-- Building takes a moment, and someone may have joined meanwhile.
					if #Players:GetPlayers() ~= 1 and bot then
						self:Remove(bot)
						bot = nil
					end
				end)
			end
		end
		Players.PlayerAdded:Connect(function()
			task.defer(syncBot)
		end)
		Players.PlayerRemoving:Connect(function()
			task.defer(syncBot)
		end)
		self.DummyReplaced.Event:Connect(function(old: Model, new: Model)
			if old == bot then
				bot = new
			end
		end)
		syncBot()
	end

	RunService.Heartbeat:Connect(function(dt)
		local now = os.clock()
		local noArena = not ActiveArena.hasArena()
		for model, dummy in dummies do
			local root = Combatants.rootOf(model)
			local humanoid = model:FindFirstChildOfClass("Humanoid")
			if dummy.dormant then
				continue
			end
			if root and humanoid and humanoid.Health > 0 and model.Parent then
				-- A bot whose home is the arena (the Studio test bot) has nothing under it between rounds: it's
				-- held still, far below its home and out of sight, until an arena is back (then it's home
				-- again, or on the spawn the round gives it). Fill bots and practice dummies are never parked.
				local park = noArena and dummy.spec.fights == true and not dummy.spec.fill
				if park ~= (dummy.parked == true) then
					dummy.parked = park
					root.AssemblyLinearVelocity = Vector3.zero
					placeAt(model, if park then dummy.spec.home - PARK_DROP else dummy.spec.home)
					if not dummy.stationary then
						root.Anchored = park
						if not park then
							root:SetNetworkOwner(nil)
						end
					end
				end
				-- A finisher's target is always carried through it, frozen or not: its ring-out is guaranteed (the
				-- rework, 2026-11-29: a frozen bot stood through the whole cutscene and was never thrown).
				local carried = Knit.GetService("UltimateService"):CarriedPose(model) ~= nil
				if dummy.parked and not carried then
					humanoid.WalkSpeed = 0
					humanoid:Move(Vector3.zero, false)
				else
					stepDummy(self, dummy, root, humanoid, now, dt)
				end
				playClip(dummy, humanoid.FloorMaterial ~= Enum.Material.Air)
			else
				-- Never left permanently broken: a new body takes over the same spot. (A fill bot is just
				-- gone: the round already counts it out.)
				dummies[model] = nil
				if dummy.spec.fill then
					self.DummyReset:Fire(model)
					model:Destroy()
					continue
				end
				model:Destroy()
				task.spawn(function()
					local replacement = self:Spawn(dummy.spec)
					self.DummyReplaced:Fire(model, replacement)
				end)
			end
		end
	end)
end

DummyService.DummyReplaced = Instance.new("BindableEvent")

return DummyService
