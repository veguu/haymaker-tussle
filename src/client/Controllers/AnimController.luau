--!strict
-- AnimController - plays the boxer's clips on every fighter this client can see, the bot too.
--
-- The clips are uploaded animations, whose ids are in Config/AnimAssetIds. Runtime-registered ids play
-- nothing in a live game, with no error, so those are only ever used in Studio, to preview a clip that
-- hasn't been uploaded yet. Each client drives every fighter's clips itself, from what already
-- replicates: velocity, and the server's PunchStarted.
--
-- Layers, lowest first: the stock walk and run (Core), the guard and standing stance (Idle), the
-- sprint (Movement), the brake and landing (Action), the swings (Action2), the
-- reactions to being hit (Action4).
--
-- Hit stop and shake are purely visual: the pose freezes and the body shakes through the root joint's
-- C1, which the movement code leaves alone and which doesn't replicate. Nothing the server or physics
-- cares about ever moves or waits. See the vault's Nintendo-Inspired Combat Animation Research.

local CollectionService = game:GetService("CollectionService")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local AnimAssetIds = require(ReplicatedStorage.Shared.Config.AnimAssetIds)
local AnimSequence = require(ReplicatedStorage.Shared.AnimSequence)
local AnimVariants = require(ReplicatedStorage.Shared.AnimVariants)
local ClipData = require(ReplicatedStorage.Shared.ClipData)
local Net = require(ReplicatedStorage.Shared.Net)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local QClip = require(ReplicatedStorage.Shared.Core.QClip)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local WallStickLook = require(ReplicatedStorage.Shared.Core.WallStickLook)
local RootCarry = require(ReplicatedStorage.Shared.Core.RootCarry)
local LiveLegs = require(script.Parent.Parent.LiveLegs)

local cfg = GameConfig.Animation
-- Every clip that is played (Shared/ClipBuild): the baked ones, each kit's own punches made from them, the ultimate's,
-- the hand-keyed and remade ones, and the legless Run twins. Built here from the keyframes in Studio; in a live game
-- the server sends the timings alone (Shared/ClipData).
local Clips: any = ClipData.get().clips
-- Which block stands in for the boxing block (F held), by kit (filled below from the kits' styles). Without leg
-- tracks, like BlockHoldRun, so a blocker can step.
local KIT_BLOCKS: { [string]: string } = {}
-- A blocked hit rocks the guard (design/kits/block_rock_blueprint_v1.md): the kit's guard knocked back and up as one
-- piece, the shoulders rocking, a give, a rebound, settled in 20 frames. Legless, like the blocks. The Boxer's is the
-- default. A block here has no stun, so any swing the defender throws cuts it (PlaySwing).
local KIT_ROCKS: { [string]: string } = {}
local BLOCK_ROCK = "BlockRockRun"
local ROCK_FADE = 0.03
-- A guard-BREAKING hit beats the block (design/kits/guard_break_blueprint_v1.md): the kit's guard blown apart, a
-- stagger step back, an open hold for the whole stun, a scramble back to the stance. The Boxer's is the default.
-- Played whole on the ground; its legless Run twin in the air or a fast slide (the chop launches).
local KIT_BREAKS: { [string]: string } = {}
local GUARD_BREAK = "GuardBreak"
local BREAK_FADE = 0.03

-- THE BOXER'S OWN CHAIN, by its place in the chain (not by the server's left or right): lead jab, rear
-- jab, lead hook, then the planted driving straight that launches (animations/hand/straight_right.py).
-- A momentum or charged punch comes in as the chain's last place, so it is the straight too. Only where
-- those clips exist (Studio, until they are uploaded): anywhere else the Boxer throws the shared hooks.
local CHAIN_SWINGS: { [string]: { string } } = {
	Boxer = { "JabLeft", "JabRight", "BoxHookLeft", "StraightRight" },
}
-- The basic punches whose feet walk under them (LiveLegs), so their clip is played whole up to STEP_MAX_SPEED: past that he is
-- running, and the run keeps the legs.
local STEPPING: { [string]: boolean } =
	{ JabLeft = true, JabRight = true, BoxHookLeft = true, StraightRight = true, BoxCharged = true }
local STEP_MAX_SPEED = 32
-- Clips that keep BOTH their keyed legs (LiveLegs leaves them as keyed, as it does a kick's kicking leg). Their legs were
-- posed with the Blender leg rig and pass the knee checks on their own, and a foot that turns on its ball is part of the
-- move: LiveLegs' straightening (Core/Legs.bend) turned the Bruiser uppercut's rear-foot pivot from 41 degrees to 0. The
-- owner, 2026-12-07: "Keep own legs" (design/kits/kit_moves_redo_plan.md 4.1).
-- InfUlt (2026-12-11): the Flashover attacker, keyed in Blender on its own footprints (design/kits/flashover_attacker_plan_v3.md).
-- The Wingbeat's clips (2026-12-11, plan question 7): the flight's legs and the landings' planted feet are keyed; a
-- landing piece hands its legs back at its `ownUntil` (the game's legs then take the run-on or the settle).
local OWN_LEGS: { [string]: boolean } = {
	BrzUp = true,
	InfUlt = true,
	InfUltHit = true, -- its target (design/kits/flashover_target_plan_v1.md)
	DrgT = true,
	DrgTRun = true,
	DrgTWall = true,
	DrgTLand = true,
	DrgTLandFall = true,
	DrgTLandCoast = true,
	DrgTStop = true,
	-- The Claw Drag's clips (2026-12-11, claw_drag_plan.md 12 item 10): the run's carried feet and the stop's crouch are keyed.
	BstT = true,
	BstTStop = true,
	BstTClose = true,
	BstTDrag = true,
	BstTHeave = true,
	-- The Trickster Roll's clips (2026-12-11, roll_plan.md 9.1 item 9): the roll's legs and its stops' feet are keyed.
	TrkT = true,
	TrkTStop = true,
	TrkTBack = true,
	TrkTBackRun = true,
}
-- Kit stances whose legs were posed to be played as keyed: while the fighter stands in one, LiveLegs leaves both legs
-- alone. Core/Legs.bend otherwise moved the front leg's top 0.7 to 1.24 studs off its hip in seven of the eight stances
-- (the owner, 2026-12-11: "the legs are the biggest issue out of everything"; design/kits/stance_legs_plan_v1.md, step A).
-- A kit joins this list once its stance has been re-posed for it (step C); until then its stance plays as before.
local STANCE_OWN_LEGS: { [string]: boolean } = {}
-- THE WALL STICK'S BODY CLIP (design/push-dash-restart/wall-stick-plan-draft.md, section 5): the body slammed back flat
-- into the crater, one arm up by the head, the other across the chest, the legs hanging, then peeled off the wall as
-- the game lets go. A Blender clip, not made yet: its slot is here, and while the clip has no id (Config/AnimAssetIds)
-- and no Studio-registered keys, WallStuck does nothing and the knocked clip holds as before. Its hanging legs are its
-- own: LiveLegs would put each foot back under its knee.
local WALL_STUCK = "WallStuck"
local WALL_STUCK_FADE = 0.03 -- a snap: the slam arrives hard
local WALL_STUCK_OUT = 0.2 -- the cross-fade into whatever plays next
-- THE WALL PUSH-OFF'S BODY CLIPS (design/push-dash-restart/wall-push-off-plan-draft.md, section 5): the push dash kicks
-- off a wall, the leg on the wall's side driving back at it while the body springs away. WallPushOffR (the right leg
-- pushes) and WallPushOffL, keyed in Blender (animations/hand/wall_clips_blender.py). Played over the dash or run at
-- Action priority, faded out from PUSH_OFF_OUT_AT; their legs are their own (LiveLegs leaves them). Nothing plays while
-- a clip has no id (Config/AnimAssetIds) and no Studio-registered keys.
local PUSH_OFF = { Right = "WallPushOffR", Left = "WallPushOffL" }
local PUSH_OFF_OUT_AT = 0.2 -- seconds in: from here it hands back to the dash or the run ...
local PUSH_OFF_FADE = 0.1 -- ... over this long
-- Between these speeds a fighter walks (LiveLegs) in place of Roblox's stock walk, which swings straight legs and never lifts
-- them. Faster is the sprint.
local WALK_FROM, WALK_TO = 1.5, 18
-- Which arm each of those clips punches with (for the swing's effects), whatever side the server named.
local CLIP_ARMS: { [string]: string } = {
	JabLeft = "Left Arm",
	JabRight = "Right Arm",
	StraightRight = "Right Arm",
	BoxHookLeft = "Left Arm",
	BoxHook = "Right Arm",
	BoxUppercut = "Right Arm",
	BoxCharged = "Right Arm",
	BoxGut = "Right Arm",
	BoxSlam = "Right Arm",
	BoxDash = "Right Arm",
}
-- A KIT'S OWN MOVES, by the swing's name (the `side` PlaySwing is given). Only where the clips exist (Studio,
-- until they are uploaded); a kit with none, or a name it has no clip for, throws the shared swing below.
local KIT_SWINGS: { [string]: { [string]: string } } = {
	Boxer = {
		Uppercut = "BoxUppercut",
		Charged = "BoxCharged", -- M1 held: an overhand haymaker
		Gut = "BoxGut", -- T
		Slam = "BoxSlam", -- the falling hammer fist
		Counter = "BoxHook", -- a slip, then the right hand over the top
		DashPunch = "BoxDash",
		-- Any other plain left or right (the air punch, the barrage's beats) is a jab.
		Left = "JabLeft",
		Right = "JabRight",
	},
}

-- THE REMADE ELEMENTAL KITS (design/kits/elemental_kits_blueprint_v1.md section 4): one clip set each, made in Eclipse
-- Animator, by prefix. Every name is wired here; each plays only once its clip exists (the tables above fall back to
-- the boxer's clips until then). The chain is lead, rear, lead, rear (M1Fx.Clips knows which arm each one punches
-- with); the specials' swings are "KitR" (R, and the Trickster's backfist), "KitRTell" (the Trickster's open stance)
-- and "KitT" (T).
local ELEMENTAL_PREFIX: { [string]: string } = {
	Inferno = "Inf",
	Frost = "Frs",
	Tempest = "Tmp",
	Trickster = "Trk",
	Beast = "Bst",
	Dragon = "Drg",
	Bruiser = "Brz",
}
-- Each one's own STANDING pose, arms included (Config/AnimClipsKitStyles). Unlike a weapon kit's stance it is
-- only for standing: their hands are empty, so on the move they pump like everyone's.
local ELEMENTAL_STANCES: { [string]: string } = {}
for kitId, prefix in ELEMENTAL_PREFIX do
	ELEMENTAL_STANCES[kitId] = prefix .. "Stance"
	KIT_BLOCKS[kitId] = prefix .. "BlockRun"
	CHAIN_SWINGS[kitId] = { prefix .. "Hit1", prefix .. "Hit2", prefix .. "Hit3", prefix .. "Hit4" }
	KIT_SWINGS[kitId] = {
		Charged = prefix .. "Hit4", -- a charged M1 is the finisher, stronger (memory: "Charged M1 is a spectrum")
		KitR = prefix .. "R",
		KitRTell = prefix .. "RTell",
		KitT = prefix .. "T",
		Uppercut = prefix .. "Up",
		Slam = prefix .. "Slam",
		Counter = prefix .. "Ctr",
		DashPunch = prefix .. "Dash",
		Left = prefix .. "Hit1",
		Right = prefix .. "Hit2",
	}
	for _, name in { "Hit1", "Hit2", "Hit3", "Hit4", "Up", "Slam", "Ctr", "Dash" } do
		local clip = Clips[prefix .. name]
		CLIP_ARMS[prefix .. name] = clip and clip.limb or "Right Arm" -- whatever lands: a fist, a foot, a head
		if
			clip
			and string.sub(name, 1, 3) == "Hit"
			and (clip.steps or not string.find(CLIP_ARMS[prefix .. name], "Leg"))
		then
			STEPPING[prefix .. name] = true -- a kick from before the remake keeps the legs it was keyed with
		end
	end
	CLIP_ARMS[prefix .. "R"] = "Right Arm"
	-- a Q move's own clip names the arm its hit lands with (the Claw Drag's first bite is the left claw)
	CLIP_ARMS[prefix .. "T"] = Clips[prefix .. "T"] and Clips[prefix .. "T"].limb or "Right Arm"
end

-- The kit a fighter is wearing, for the punches it throws: a player's HT_Kit, or a round bot's own. Nil otherwise.
local function kitOf(model: Model): string?
	local player = game:GetService("Players"):GetPlayerFromCharacter(model)
	local kit = if player then player:GetAttribute("HT_Kit") else model:GetAttribute("HT_Kit") -- a round's bot wears its kit on its body (DummyService)
	return if typeof(kit) == "string" then kit else nil
end
local maxSpeed = GameConfig.Movement.MaxSpeed
local COMBATANT_TAG = "HT_Combatant"
local OFF_WEIGHT = 0.001 -- a looping track stays running and in step, without showing
local SWING_FADE = 0.033
local SLAM_HOLD_MAX = 3 -- longer than any dive
local SLAM_FADE = 0.08
-- studs a body may move in one frame beyond what its speed explains before it counts as moved by the server
-- (a respawn, a return to the station or the lobby), not as having fallen there
local TELEPORT_STUDS = 10
local ROOT_HEIGHT = 3 -- an R6 body's middle above the floor it stands on
-- From here on, running off takes the legs back from these clips (0.2 s after the fist lands).
local FREE_AFTER: { [string]: number } = {
	BoxDash = 32 / 60,
	BoxSlam = 49 / 60,
	BoxGut = 55 / 60,
	BoxHook = 30 / 60,
}
-- The moves with a pose to wait in (the clip's `hold`): the lean of a dash, the fall of a slam, the slip of a counter.
local WAITS: { [string]: string } = { BoxDash = "DashPunch", BoxSlam = "Slam", BoxHook = "Counter" }
for _, prefix in ELEMENTAL_PREFIX do
	for name, move in { Dash = "DashPunch", Slam = "Slam", Ctr = "Counter" } do
		local clip = Clips[prefix .. name]
		if clip and clip.hold then
			WAITS[prefix .. name], FREE_AFTER[prefix .. name] = move, clip.free
		end
	end
	-- A Q move's own clip (KitMoves/BlenderMoves) with an arrival: running off after it takes the legs back.
	local q = Clips[prefix .. "T"]
	if q and q.free then
		FREE_AFTER[prefix .. "T"] = q.free
	end
	-- its own stop (the Claw Drag's BstTStop): walking off once its claws have landed takes the legs back
	local stop = Clips[prefix .. "TStop"]
	if stop and stop.free then
		FREE_AFTER[prefix .. "TStop"] = stop.free
	end
	-- the Trickster Roll's backward clips (roll_plan.md 9.1 item 9)
	for _, name in { "TBack", "TBackRun" } do
		local clip = Clips[prefix .. name]
		if clip and clip.free then
			FREE_AFTER[prefix .. name] = clip.free
			CLIP_ARMS[prefix .. name] = clip.limb or "Right Arm"
		end
	end
	for hit = 1, 4 do -- a kick that keeps both its own legs: they go back to the run once it has landed
		local clip = Clips[`{prefix}Hit{hit}`]
		if clip and clip.free then
			FREE_AFTER[`{prefix}Hit{hit}`] = clip.free
		end
	end
end
-- CLIPS THAT BEGIN WHERE THE ONE BEFORE THEM IS CUT SHORT (one animator's string, kept whole): a leg still up from the last kick, a
-- chest still turned. Pressed later than that, or on its own, the same start would pop: it is eased into instead.
local FOLLOWS: { [string]: string } = {
	TmpHit2 = "TmpHit1",
	TmpHit3 = "TmpHit2",
	TmpHit4 = "TmpHit3",
	InfHit2 = "InfHit1",
	InfHit3 = "InfHit2",
	InfHit4 = "InfHit3",
	BrzHit2 = "BrzHit1",
	BrzHit3 = "BrzHit2",
	BrzHit4 = "BrzHit3",
	FrsHit2 = "FrsHit1",
	FrsHit3 = "FrsHit2",
	FrsHit4 = "FrsHit3",
	TrkHit2 = "TrkHit1",
	TrkHit3 = "TrkHit2",
	TrkHit4 = "TrkHit3",
	BstHit2 = "BstHit1",
	BstHit3 = "BstHit2",
	BstHit4 = "BstHit3",
	DrgHit2 = "DrgHit1",
	DrgHit3 = "DrgHit2",
	DrgHit4 = "DrgHit3",
}
local FOLLOWS_UNTIL = 24 / 60 -- the one before has come down by here
local LATE_FADE = 0.1
local FREE_FADE = 0.2
local COUNTER_MISS_FADE = 0.2 -- slow: a counter that met nothing leaves him open
local DASH_LEAN_AT = 4 / 60 -- M1 is already held, so the fist is back: skip the part where it goes there
local DASH_LEAN_FADE = 0.08
local DASH_HOLD_MAX = 0.8 -- longer than any dash: a lean still waiting by then has lost its punch
local KICK_FADE = 0.016 -- a landing's first frame is its big pose: it has to arrive at once
local FAST_FADE = 0.05
-- The landing crouch after a hard landing (HardLand, keyed in Blender: design/push-dash-restart/landing-crouch-plan.md).
-- Running off only cuts it once the sink is over and the hold has begun (its frame 12), so the impact always shows; it
-- fades into whatever plays underneath over its last quarter second (vault: Clip Handoffs - Air to Land to Idle).
local CROUCH_RUN_OFF_FROM = 12 / 60
local CROUCH_FADE_OUT = 0.25
-- Its rise stands the body up a step ahead (1.45 studs). That travel is baked out of the clip into its `carry` curve
-- (Core/RootCarry), and your own root is carried forward along its facing by the same amount as the clip plays, so the
-- clip ends over the root and its fade-out slides nothing back. Anything that cuts the crouch stops the carry at once;
-- a wall within CARRY_REACH studs ahead stops it too (a ledge is walked off as any step would be).
local CARRY_REACH = 1
local CARRY_RAY_DROPS = { 0, 2 } -- studs below the root the wall is looked for at: the chest, and the shins
local STRIKE_EVENT = AnimSequence.STRIKE_EVENT
local TIP_LIFE = 0.5 -- seconds the fist's position stays useful after the strike

local SWING_ARMS: { [string]: string } = {
	Left = "Left Arm",
	Right = "Right Arm",
	Uppercut = "Right Arm",
	Cyclone = "Right Arm",
	HaymakerUp = "Right Arm",
	Charged = "Right Arm",
	Gut = "Right Arm",
	Slam = "Right Arm",
	Counter = "Left Arm",
	DashPunch = "Right Arm",
	BlinkTell = "Right Arm",
	BlinkCut = "Right Arm",
	KitR = "Right Arm",
	KitRTell = "Left Arm",
	KitT = "Right Arm",
}

local SWING_CLIPS: { [string]: string } = {
	Left = "HookLeft",
	Right = "HookRight",
	Uppercut = "Uppercut",
	-- The Cyclone is the right hook thrown while the whole body turns once round (the spin is added on
	-- the root joint, below): AnimClips has no room for a clip of its own.
	Cyclone = "HookRight",
	-- the ultimate's rising haymaker, up and away (Haymaker Rush, held then let go)
	HaymakerUp = "HaymakerUp",
	-- Named moves of the rework: a kit with its own clip plays that (KIT_SWINGS); the rest borrow a hook.
	Charged = "HookRight",
	Gut = "HookRight",
	Slam = "HookRight",
	Counter = "HookLeft",
	DashPunch = "HookRight",
	BlinkTell = "HookRight",
	KitR = "HookRight", -- a remade kit's R, until its own clip exists
	KitRTell = "HookLeft",
	KitT = "Uppercut",
	BlinkCut = "Uppercut",
	Rain = "HookRight",
	Chop = "HookRight",
	Slash = "HookRight",
	Power = "HookRight",
}
-- How long each heavy swing takes to strike; the rest use the punch's windup.
local SWING_WINDUPS: { [string]: number } = {
	Uppercut = GameConfig.Uppercut.Windup,
	Cyclone = Abilities.Cyclone.Windup,
}
-- The newer kits' attack skills (Config/Abilities.KitSwings) borrow a swing clip each, stretched to
-- their own windup: AnimClips has no room for more clips.
for skillId, swing in Abilities.KitSwings :: { [string]: any } do
	SWING_ARMS[skillId] = swing.Arm
	SWING_CLIPS[skillId] = swing.Clip
	SWING_WINDUPS[skillId] = swing.Windup
end
-- Someone else charging an attack skill (R held), from the server's attribute (the skill it will be).
local READY_ATTRIBUTE = "HT_ChargingSkill"
-- A CHARGED M1 THAT IS A SPECTRUM, not a move of its own (the owner, 2026-11-30: "a more powerful version of the
-- regular slice ... a spectrum of charge rather than a binary shift"): the clip on the left is the plain end, the
-- one on the right the full-power end, keyed on one clock (animations/hand/sam_charged.py). Both play together,
-- time for time, weighted by the charge, while M1 is held and when it is thrown.
local CHARGE_BLENDS: { [string]: string } = {}
-- The full-power end that goes with a swing clip (or its arms-only Run variant), if it has one.
local function blendPartner(name: string): string?
	local running = string.sub(name, -3) == "Run"
	local full = CHARGE_BLENDS[if running then string.sub(name, 1, -4) else name]
	return if full then (if running then `{full}Run` else full) else nil
end

local AnimController = Knit.CreateController({
	Name = "AnimController",
})

type Fighter = {
	tracks: { [string]: AnimationTrack },
	stanceLegs: boolean?, -- standing still in a kit stance that keeps its own legs (STANCE_OWN_LEGS)
	runTime: number,
	lastSpeed: number,
	brakingFor: number,
	strikePending: { (cancelled: boolean?) -> () }?,
	hurried: AnimationTrack?, -- an M1 whose lead-in is sped up (CombatConfig.Punch.FistSpeedMax)
	strikeArm: string?,
	strikeTip: Vector3?,
	strikeAt: number,
	rootJoint: Motor6D?,
	baseC1: CFrame,
	offsetting: boolean,
	swingName: string?,
	wing: QClip.WingState?, -- what a Wingbeat's flight has shown so far (Core/QClip.latch), from its press
	claw: QClip.ClawState?, -- a Claw Drag's run, carry and throw (Core/QClip.claw), from its press
	roll: QClip.RollState?, -- a Trickster Roll's split and late key (Core/QClip.branch, lateKey), from its press
	rollBack: boolean?, -- the next Q press is the backward roll (AnimController:SetRollBack)
	rocking: AnimationTrack?, -- a block rock playing (BlockRock), cut by the next swing
	breaking: AnimationTrack?, -- the guard-break clip playing (GuardBreak)
	breakName: string?, -- its clip name without "Run", so it can move to its legless twin
	breakUntil: number, -- the hit flinches stay off until then: the break is the reaction
	slamUntil: number?, -- a held slam gives up then (Slam)
	dashPunchUntil: number?, -- someone else's dash punch is on its way until then (DashLean)
	heldSwing: string?, -- the swing track waiting drawn back while a punch is held
	readySeen: string?, -- someone else's held punch, from the server's attribute
	lastSide: string?,
	stopUntil: number,
	stopped: { AnimationTrack },
	chargeShare: number?, -- how charged the held or thrown M1 is, 0 to 1 (SetCharge)
	blendPlaying: string?, -- the full-power end playing beside a charge-blended swing
	shakeStart: number,
	shakeUntil: number,
	shakeStuds: number,
	hitAt: number,
	floorHitAt: number,
	wasAirborne: boolean,
	lastRise: number,
	fallPeak: number, -- the fastest fall (studs/s, down) since the body last stopped going up
	ownLandingAt: number, -- when a move that shows its own landing began (OwnLanding): a slam dive, a leap
	lastRootAt: Vector3?, -- where the body was last frame, to tell a fall from a move by the server
	lastRootTime: number,
	wasBraking: boolean,
	brakeSpeed: number,
	tiltAxis: Vector3,
	tiltAngle: number,
	tiltSpeed: number,
	skidding: boolean,
	spinAt: number, -- when a Cyclone's body spin started
	spinSeconds: number,
	barrageClip: string?, -- the barrage loop playing now (SetBarrage)
	dashing: boolean, -- a scripted sprint (SetDash): the run shows though the body is set, not moving
	-- in an ultimate's cutscene (SetCutscene, kits-7i): the timeline poses the body, so the knocked-about blends
	-- (AirTumble, Slammed, HitSkid) stay off and the flinches show (the gap study: AirTumble averaged them away)
	cutscene: boolean,
	clipName: string?, -- the whole-body pose clip the ultimate's timeline is driving (SyncClip)
	kit: string?, -- whose kit's clips are loaded on top of the shared ones (wearKit)
	weights: { [AnimationTrack]: number }, -- the weight each always-running loop was last given (setWeight)
	owed: number, -- seconds of update a far fighter is behind by (FAR_STEPS)
	stretched: { part: BasePart, size: Vector3, joint: Motor6D?, c1: CFrame }?, -- an arm mid-smear (StretchArm)
	wallStuck: AnimationTrack?, -- the wall stick's pressed-in clip playing (WallStuck)
	wallStuckSpeed: number, -- its middle part's speed, stretched to the hold
	pushOff: AnimationTrack?, -- a wall push-off's kick playing (PushOff)
	landing: AnimationTrack?, -- the landing crouch playing (HardLand), cut by anything the body does next
	landingAt: number, -- when it began
	-- your own root carried forward with the crouch's rise (Core/RootCarry): the track, its curve, how far it has gone,
	-- and the clip time last read off the track (a fading track no longer says it is playing, so time runs on from there)
	carry: { track: AnimationTrack, curve: { number }, carried: number, t: number, at: number }?,
}

local animations: { [string]: Animation } = {}
local fighters: { [Model]: Fighter } = {}
local baseC1s: { [Motor6D]: CFrame } = {}
-- Past FAR_STUDS from the camera a fighter's animation is worked out every FAR_STEPS frames.
local FAR_STUDS, FAR_STEPS = 90, 3

-- Which remade kit's clip this is, by its prefix; nil for the shared ones. A fighter only loads the shared clips and its
-- own kit's (a full round is 25 fighters, and every kit's clips on every one of them was 4000 tracks).
local clipKits: { [string]: string } = {}
local function kitOfClip(name: string): string?
	if not clipKits[name] then
		clipKits[name] = "" -- shared, unless one of these matches
		for kitId, prefix in ELEMENTAL_PREFIX do
			if string.sub(name, 1, #prefix) == prefix and animations[name] then
				clipKits[name] = kitId
			end
		end
	end
	return if clipKits[name] ~= "" then clipKits[name] else nil
end

local function clamp01(value: number): number
	return math.clamp(value, 0, 1)
end

local function setUpFighter(model: Model): Fighter?
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return nil
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	local rootJoint = root and root:FindFirstChild("RootJoint") :: Motor6D?
	if rootJoint and not baseC1s[rootJoint] then
		baseC1s[rootJoint] = rootJoint.C1
	end
	local fighter: Fighter = {
		tracks = {},
		runTime = 0,
		lastSpeed = 0,
		brakingFor = 0,
		strikeAt = 0,
		rootJoint = rootJoint,
		baseC1 = if rootJoint then baseC1s[rootJoint] else CFrame.identity,
		offsetting = false,
		stopUntil = 0,
		stopped = {},
		breakUntil = 0,
		shakeStart = 0,
		shakeUntil = 0,
		shakeStuds = 0,
		hitAt = -math.huge,
		floorHitAt = -math.huge,
		wasAirborne = false,
		lastRise = 0,
		fallPeak = 0,
		ownLandingAt = -math.huge,
		lastRootAt = nil,
		lastRootTime = 0,
		wasBraking = false,
		brakeSpeed = 0,
		tiltAxis = Vector3.xAxis,
		tiltAngle = 0,
		tiltSpeed = 0,
		skidding = false,
		spinAt = -math.huge,
		spinSeconds = 1,
		dashing = false,
		cutscene = false,
		weights = {},
		owed = 0,
		wallStuckSpeed = 1,
		landingAt = -math.huge,
	}
	-- One clip's track, with its strike's callbacks. Loaded when first asked for, if it wasn't with the rest.
	local function load(name: string): AnimationTrack?
		local animation = animations[name]
		if not animation then
			return nil
		end
		local track = (animator :: Animator):LoadAnimation(animation)
		rawset(fighter.tracks, name, track)
		if Clips[name].strike then
			track:GetMarkerReachedSignal(STRIKE_EVENT):Connect(function()
				-- The lead-in was slowed to the windup. From the strike on, the swing plays at its own pace.
				if track.Speed > 0 and (track.Speed < 1 or fighter.hurried == track) then
					track:AdjustSpeed(1)
				end
				fighter.hurried = nil
				local arm = fighter.strikeArm
					and model:FindFirstChild(fighter.strikeArm) :: BasePart?
				if arm then
					fighter.strikeTip = (arm.CFrame * CFrame.new(0, -arm.Size.Y / 2, 0)).Position
					fighter.strikeAt = os.clock()
				end
				local waiting = fighter.strikePending
				fighter.strikePending = nil
				if waiting then
					for _, callback in waiting do
						callback()
					end
				end
			end)
		end
		return track
	end
	setmetatable(fighter.tracks :: any, {
		__index = function(_, name: string): AnimationTrack?
			return load(name)
		end,
	})
	for name in animations do
		if not kitOfClip(name) then
			load(name)
		end
	end
	-- These run the whole time and are only ever faded, so they never restart mid-stride.
	for _, name in
		{
			"Guard",
			"Stance",
			"Sprint",
			"Brake",
			"AirTumble",
			"Slammed",
			"HitSkid",
			"BlockHoldRun",
		}
	do
		local track = fighter.tracks[name]
		if track then
			track:Play(0, OFF_WEIGHT)
		end
	end
	fighters[model] = fighter
	return fighter
end

-- The fighter has put on another kit: its clips are loaded now (so its first swing is ready), its stance and block run
-- like the shared loops, and the last kit's are let go.
local function wearKit(fighter: Fighter, kit: string?)
	for _, name in { ELEMENTAL_STANCES[fighter.kit or ""], KIT_BLOCKS[fighter.kit or ""] } do
		local track = name and rawget(fighter.tracks, name)
		if track then
			track:Stop(cfg.FadeSeconds)
			fighter.weights[track] = nil
		end
	end
	-- The last kit's own clips are unloaded (they load again if it is worn again): kept, every kit tried would stay
	-- on the body, and Roblox stops loading animations on a character past 256 (Codex review, 2026-12-06).
	local leaving = fighter.kit
	if leaving and leaving ~= kit then
		for name, track in fighter.tracks do
			if kitOfClip(name) == leaving then
				rawset(fighter.tracks, name, nil)
				fighter.weights[track] = nil
				local held = table.find(fighter.stopped, track)
				if held then
					table.remove(fighter.stopped, held)
				end
				task.delay(cfg.FadeSeconds, function()
					track:Destroy()
				end)
			end
		end
	end
	fighter.kit = kit
	if not kit then
		return
	end
	for name in animations do
		if kitOfClip(name) == kit then
			local _ = fighter.tracks[name]
		end
	end
	for _, name in { ELEMENTAL_STANCES[kit], KIT_BLOCKS[kit] } do
		local track = name and fighter.tracks[name]
		if track then
			track:Play(0, OFF_WEIGHT)
		end
	end
end

-- The weight of one of the loops that are only ever faded. Given only when it changes.
local function setWeight(fighter: Fighter, track: AnimationTrack?, weight: number, fade: number?)
	if not track then
		return
	end
	weight = math.max(weight, OFF_WEIGHT)
	local last = fighter.weights[track]
	if last and math.abs(last - weight) < 0.01 and (weight > OFF_WEIGHT or last <= OFF_WEIGHT) then
		return
	end
	fighter.weights[track] = weight
	track:AdjustWeight(weight, fade or cfg.FadeSeconds)
end

-- A running swing's body turn, at this moment in its clip. It's in degrees toward the punch.
local function swingTurn(fighter: Fighter): number
	local name = fighter.swingName
	local clip = name and Clips[name]
	local track = name and fighter.tracks[name]
	if not clip or not clip.turn or not track or not track.IsPlaying then
		return 0
	end
	local turn = clip.turn
	local t = track.TimePosition
	for index = 2, #turn do
		local before, after = turn[index - 1], turn[index]
		if t <= after[1] then
			local share = (t - before[1]) / math.max(after[1] - before[1], 0.001)
			return before[2] + (after[2] - before[2]) * clamp01(share)
		end
	end
	return turn[#turn][2]
end

-- What the root joint adds on top of the animation: hit shake, and a running swing's body turn. A
-- swing can't turn the torso over a run, because the legs hang off it, so the whole body turns.
local function applyBodyOffset(fighter: Fighter, now: number, airborne: boolean, dt: number)
	local joint = fighter.rootJoint
	if not joint then
		return
	end
	local turn = swingTurn(fighter)
	-- A Cyclone: the whole body goes once round, fastest at the start so the fist comes through as the
	-- swing strikes, easing out to where it began.
	local spun = (now - fighter.spinAt) / math.max(fighter.spinSeconds, 0.01)
	if spun >= 0 and spun < 1 then
		turn += 360 * (1 - (1 - spun) ^ 2)
	end
	local shaking = now < fighter.shakeUntil
	-- Thrown over by a hit, then springing back past upright and settling: the bounce in a reaction.
	-- It runs on a capped step, so a slow frame can't blow the spring up.
	if fighter.tiltAngle ~= 0 or fighter.tiltSpeed ~= 0 then
		local step = math.min(dt, 1 / 30)
		local pull = -cfg.HitTiltStiffness * fighter.tiltAngle
			- cfg.HitTiltDamping * fighter.tiltSpeed
		fighter.tiltSpeed += pull * step
		fighter.tiltAngle += fighter.tiltSpeed * step
		if math.abs(fighter.tiltAngle) < 0.002 and math.abs(fighter.tiltSpeed) < 0.02 then
			fighter.tiltAngle, fighter.tiltSpeed = 0, 0
		end
	end
	if not shaking and turn == 0 and fighter.tiltAngle == 0 then
		if fighter.offsetting then
			fighter.offsetting = false
			joint.C1 = fighter.baseC1
		end
		return
	end
	fighter.offsetting = true
	local offset = Vector3.zero
	if shaking then
		-- Large at first and dying away. Sideways on the floor, in every direction in the air, since
		-- going up and down on the floor would sink the feet into it.
		local left = (fighter.shakeUntil - now)
			/ math.max(fighter.shakeUntil - fighter.shakeStart, 0.001)
		local size = fighter.shakeStuds * left
		offset = Vector3.new(
			(math.random() * 2 - 1) * size,
			if airborne then (math.random() * 2 - 1) * size else 0,
			(math.random() * 2 - 1) * size
		)
	end
	joint.C1 = CFrame.new(offset)
		* CFrame.Angles(0, math.rad(-turn), 0)
		* CFrame.fromAxisAngle(fighter.tiltAxis, -fighter.tiltAngle)
		* fighter.baseC1
end

local function shake(fighter: Fighter, seconds: number, studs: number)
	local now = os.clock()
	-- A bigger shake isn't cut short by a smaller one.
	if now < fighter.shakeUntil and fighter.shakeStuds > studs then
		return
	end
	fighter.shakeStart = now
	fighter.shakeUntil = now + seconds
	fighter.shakeStuds = studs
end

-- Freezes whichever attack poses this fighter is showing. They creep rather than stop dead, and a
-- longer stop always beats a shorter one. Movement underneath carries on.
local function freezePose(fighter: Fighter, seconds: number)
	fighter.stopUntil = math.max(fighter.stopUntil, os.clock() + seconds)
	local names = { fighter.swingName }
	for _, name in names do
		local track = name and fighter.tracks[name]
		if track and track.IsPlaying and not table.find(fighter.stopped, track) then
			track:AdjustSpeed(cfg.HitStopCreep)
			table.insert(fighter.stopped, track)
		end
	end
end

--- How long until a falling body's feet reach the floor; 0 when they are on it, nil over nothing.
local function untilFloor(root: BasePart): number?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
	params.RespectCanCollide = true
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -400, 0), params)
	if not hit then
		return nil
	end
	return Moves.fallTime(
		hit.Distance - ROOT_HEIGHT,
		root.AssemblyLinearVelocity.Y,
		workspace.Gravity + CombatConfig.Slam.DiveGravity
	)
end

-- A held slam's punch goes so that its fist lands with the body. Hit on the way down, it is lost.
local function watchSlam(model: Model, fighter: Fighter, root: BasePart, now: number)
	local held = fighter.heldSwing :: string
	local track = fighter.tracks[held]
	if
		not track.IsPlaying
		or now > (fighter.slamUntil or 0)
		or model:GetAttribute("HT_Stunned") ~= nil
		or model:GetAttribute("HT_Air") ~= nil
	then
		fighter.heldSwing = nil
		AnimController:CancelSwing(model)
		return
	end
	local clip = Clips[held]
	local lead = clip.strike - clip.hold
	local left = untilFloor(root)
	if left and left <= lead then
		AnimController:PlaySwing(model, "Slam", lead)
	end
end

-- How far a chain punch will carry this fighter forward: MovementController's step-in, up to whoever is in front.
local function stepRoom(model: Model, root: BasePart): number
	local look = root.CFrame.LookVector
	local room = math.huge
	for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
		local otherRoot = other ~= model and other:FindFirstChild("HumanoidRootPart")
		if otherRoot and otherRoot:IsA("BasePart") then
			local offset = otherRoot.Position - root.Position
			local along = offset.X * look.X + offset.Z * look.Z
			local across = math.abs(offset.X * look.Z - offset.Z * look.X)
			if
				along > 0
				and along <= CombatConfig.Punch.StepRange
				and across < 3
				and math.abs(offset.Y) < 6
			then
				room = math.min(room, along - CombatConfig.Punch.StepStop)
			end
		end
	end
	return if room == math.huge then 0 else math.clamp(room, 0, 5)
end

-- A push dash turning hard: heading through Dash.TurnBurstDegrees inside Dash.TurnBurstSeconds, at
-- Dash.TurnBurstSpeed or more, sets off FxController:TurnBurst. One heading kept per body, renewed as it ages.
local turns: { [Model]: { x: number, z: number, at: number, burstAt: number } } = setmetatable(
	{},
	{ __mode = "k" }
) :: any
local function watchTurn(model: Model, velocity: Vector3, now: number)
	local dash = (CombatConfig :: any).Dash
	local flat = Vector3.new(velocity.X, 0, velocity.Z)
	local speed = flat.Magnitude
	local memo = turns[model]
	if speed < dash.TurnBurstSpeed then
		if memo then
			memo.at = -math.huge
		end
		return
	end
	local way = flat / speed
	if not memo or now - memo.at > dash.TurnBurstSeconds then
		turns[model] =
			{ x = way.X, z = way.Z, at = now, burstAt = if memo then memo.burstAt else -math.huge }
		return
	end
	local cos = memo.x * way.X + memo.z * way.Z
	if
		cos <= math.cos(math.rad(dash.TurnBurstDegrees))
		and now - memo.burstAt > dash.TurnBurstSeconds * 2
	then
		-- the heading before the turn (a wall along it means a bounce) and how far it turned
		local oldWay = Vector3.new(memo.x, 0, memo.z)
		local degrees = math.deg(math.acos(math.clamp(cos, -1, 1)))
		memo.burstAt = now
		memo.x, memo.z, memo.at = way.X, way.Z, now
		Knit.GetController("FxController"):TurnBurst(model, degrees, oldWay)
	end
end

--- Your own root carried forward with the landing crouch's rise (Core/RootCarry), read off the track's time each physics
--- step so the root and the clip move together: what was keyed shows, and the clip ends over the root. The root is
--- moved the way an assembly is (its root part's CFrame, as MovementController's drag does), along its flat facing,
--- velocity untouched. A wall ahead (chest or shin height, CARRY_REACH studs off) ends the carry there.
local carryParams = RaycastParams.new()
carryParams.FilterType = Enum.RaycastFilterType.Exclude
carryParams.RespectCanCollide = true
local function carryRoot(model: Model, fighter: Fighter)
	local carry = fighter.carry
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not carry or not root then
		fighter.carry = nil
		return
	end
	local now = os.clock()
	local track = carry.track
	local t
	if track.IsPlaying then
		t = track.TimePosition
		carry.t, carry.at = t, now
	elseif carry.t >= track.Length - CROUCH_FADE_OUT - 0.05 then
		t = carry.t + (now - carry.at) -- its own fade-out: the clip runs on to its end
	else
		fighter.carry = nil -- stopped early by something that is not the crouch's fade
		return
	end
	local finished = t >= track.Length
	local due = RootCarry.step(carry.curve, t, carry.carried)
	if due > 0 then
		local flat = root.CFrame.LookVector * Vector3.new(1, 0, 1)
		if flat.Magnitude < 0.5 then
			return -- not standing upright: wait
		end
		local facing = flat.Unit
		carryParams.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
		local wall: number? = nil
		for _, drop in CARRY_RAY_DROPS do
			local hit = workspace:Raycast(
				root.Position - Vector3.new(0, drop, 0),
				facing * (due + CARRY_REACH),
				carryParams
			)
			if hit and math.abs(hit.Normal.Y) < 0.5 and (wall == nil or hit.Distance < wall) then
				wall = hit.Distance
			end
		end
		local moved, blocked = RootCarry.clear(due, wall, CARRY_REACH)
		if moved > 0 then
			root.CFrame = root.CFrame + facing * moved
		end
		carry.carried += due
		if blocked then
			fighter.carry = nil
			return
		end
	end
	if finished then
		fighter.carry = nil
	end
end

-- THE WINGBEAT'S FLIGHT AND ITS ENDINGS (design/kits/plans_v2/wingbeat_plan.md section 6.2): a flight clip with no
-- arrival, ended by what its body is seen doing (Core/QClip.wing), on every screen.

-- The root's height above its standing height over the floor below (at most 12 studs down), or nil over nothing.
local function wingFloor(model: Model, root: BasePart): number?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local skip: { Instance } = CollectionService:GetTagged(COMBATANT_TAG)
	table.insert(skip, model)
	params.FilterDescendantsInstances = skip
	params.RespectCanCollide = true
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -12, 0), params)
	return if hit then hit.Distance - ROOT_HEIGHT else nil
end

-- The flight clip's family name (DrgT for DrgT, DrgTRun and DrgTWall), whose endings are `<base>Land` and so on.
local function wingBase(name: string): string
	return (string.gsub(string.gsub(name, "Wall$", ""), "Run$", ""))
end

-- Hands the swing over to another clip of the same move, from frame `at` (seconds), at `speed`. The old one may be
-- frozen while it fades (a wall: no time jump). No clip of that name here (not uploaded): the swing simply ends.
local function wingSwap(
	fighter: Fighter,
	name: string,
	fade: number,
	at: number,
	speed: number,
	freezeOld: boolean?
)
	local old = fighter.swingName and fighter.tracks[fighter.swingName]
	local new = fighter.tracks[name]
	if old and old.IsPlaying then
		if freezeOld then
			old:AdjustSpeed(0)
		end
		old:Stop(fade)
	end
	if not new then
		fighter.swingName = nil
		return
	end
	new:Play(fade, 1, speed)
	new.TimePosition = at
	fighter.swingName = name
end

-- One update of a Wingbeat clip on this fighter: remember what the body shows, then do what the rule says.
local function updateWing(
	model: Model,
	fighter: Fighter,
	root: BasePart,
	grounded: boolean,
	now: number
)
	local name = fighter.swingName
	local s = fighter.wing
	local clip = name and Clips[name]
	local track = name and fighter.tracks[name]
	if not name or not s or not clip or not track or not track.IsPlaying then
		return
	end
	if not (clip.land or clip.landing) then
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local flat = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local frame = track.TimePosition * 60
	QClip.latch(s, frame, flat, -velocity.Y, grounded, clip.landing == true)
	local airborne = not grounded or math.abs(velocity.Y) > 12
	local knocked = (
		model:GetAttribute("HT_Air") ~= nil
		or model:GetAttribute("HT_Stunned") ~= nil
		or (airborne and now - fighter.hitAt < cfg.RecentHitSeconds)
	) and not fighter.cutscene
	local blocking = if model == game:GetService("Players").LocalPlayer.Character
		then Knit.GetController("MoveController").State.blocking == true
		else model:GetAttribute("HT_Blocking") == true
	local d = if clip.land and (velocity.Y < 0 or grounded) then wingFloor(model, root) else nil
	local t = QClip.touchdown(d, -velocity.Y, QClip.running(s, frame), grounded)
	local what, value = QClip.wing(clip, frame, s, {
		knocked = knocked,
		grounded = grounded,
		blocking = blocking,
		flat = flat,
		rise = velocity.Y,
		t = t,
	})
	local W = QClip.Wing
	if what == "stop" then
		AnimController:CancelSwing(model)
	elseif what == "leave" or what == "block" or what == "release" then
		track:Stop(value)
		fighter.swingName = nil
	elseif what == "land" then
		local piece = wingBase(name) .. value
		local late = grounded and (t == nil or t <= 0)
		local contact = Clips[piece] and Clips[piece].contact or 4 / 60
		local at = if late then math.max(contact * 60 - (t or 0), 0) / 60 else 0
		local speed = if late or t == nil then 1 else QClip.landSpeed(t, contact * 60)
		QClip.newPiece(s)
		wingSwap(fighter, piece, if late then W.LateFade else W.LandFade, at, speed)
	elseif what == "wall" then
		wingSwap(fighter, value, W.WallFade, 0, 1, true)
	elseif what == "coast" then
		wingSwap(fighter, value, W.CoastFade, track.TimePosition, track.Speed)
	elseif what == "wrap" then
		track.TimePosition = value / 60
	elseif
		clip.landing
		and clip.contact
		and track.Speed ~= 1
		and track.TimePosition >= clip.contact
	then
		track:AdjustSpeed(1) -- the feet have met the floor: real speed from here
	end
end

-- THE CLAW DRAG'S RUN, CARRY AND THROW (design/kits/plans_v2/claw_drag_plan.md sections 8 and 12; Core/QClip.claw),
-- read from the replicated bodies, so every screen shows the same carry.

-- Studs to the nearest fighter ahead of `root` in its lane (within 3 across and 6 up or down), or nil.
local function fighterAhead(model: Model, root: BasePart): number?
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	if look.Magnitude < 0.05 then
		return nil
	end
	look = look.Unit
	local best: number? = nil
	for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
		local otherRoot = other ~= model and other:FindFirstChild("HumanoidRootPart")
		if otherRoot and otherRoot:IsA("BasePart") then
			local offset = otherRoot.Position - root.Position
			local ahead = offset:Dot(look)
			local across = (offset - look * ahead) * Vector3.new(1, 0, 1)
			if
				ahead > 0
				and across.Magnitude < 3
				and math.abs(offset.Y) < 6
				and (best == nil or ahead < best)
			then
				best = ahead
			end
		end
	end
	return best
end

-- One update of a Claw Drag clip on this fighter.
local function updateClaw(model: Model, fighter: Fighter, root: BasePart, dt: number)
	local name = fighter.swingName
	local s = fighter.claw
	local clip = name and Clips[name]
	local track = name and fighter.tracks[name]
	if not name or not s or not clip or not track or not track.IsPlaying then
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local what, value, at, fade = QClip.claw(clip, track.TimePosition * 60, s, {
		ahead = fighterAhead(model, root),
		flat = Vector3.new(velocity.X, 0, velocity.Z).Magnitude,
		dt = dt,
		remote = model ~= game:GetService("Players").LocalPlayer.Character,
	})
	if what == "swap" then
		wingSwap(fighter, value, fade or SWING_FADE, (at or 0) / 60, 1)
	elseif what == "wrap" then
		track.TimePosition = value / 60
	elseif what == "rate" and math.abs(track.Speed - value) > 0.01 then
		track:AdjustSpeed(value) -- the carry is played by the distance carried
	end
end

-- THE TRICKSTER ROLL'S SPLIT AND LATE KEY (roll_plan.md 9.1 items 7 and 14; Core/QClip.branch, lateKey), read from the
-- replicated body, so every screen splits the same way.
local function updateRoll(fighter: Fighter, root: BasePart)
	local name = fighter.swingName
	local s = fighter.roll
	local clip = name and Clips[name]
	local track = name and fighter.tracks[name]
	if not name or not s or not clip or not track or not track.IsPlaying then
		return
	end
	local at = track.TimePosition
	local v = root.AssemblyLinearVelocity
	local flat = Vector3.new(v.X, 0, v.Z)
	if clip.branch and not s.branched and at >= clip.branch then
		s.branched = true
		local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
		local along = if look.Magnitude > 0.05
			then flat:Dot(look.Unit) * (if s.backward then -1 else 1)
			else flat.Magnitude
		local to = QClip.branch(clip, at, along)
		if to and fighter.tracks[to] then
			wingSwap(fighter, to, SWING_FADE, at, 1) -- the companion, from the same time
		end
		return
	end
	if QClip.lateKey(clip, at * 60, s, flat.Magnitude) then
		track:Stop(QClip.Roll.LateFade) -- a key pressed after the split: the game's own movement takes the body
		fighter.swingName = nil
		fighter.roll = nil
	end
end

local function updateFighter(model: Model, dt: number)
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not root or not humanoid then
		return
	end
	local fighter = fighters[model]
	-- The stock Animate script clears every track on a character when it starts, which can be
	-- after we set up. If the always-on guard has stopped, load them all again.
	if fighter and fighter.tracks.Guard and not fighter.tracks.Guard.IsPlaying then
		-- (and let the cleared ones go: an Animator only takes 256)
		for _, old in fighter.tracks do
			old:Destroy()
		end
		fighter = nil
	end
	fighter = fighter or setUpFighter(model)
	if not fighter then
		return
	end

	if model ~= game:GetService("Players").LocalPlayer.Character then
		local ready = model:GetAttribute(READY_ATTRIBUTE) :: string?
		if ready ~= fighter.readySeen then
			fighter.readySeen = ready
			if ready then
				AnimController:HoldSwing(model, ready)
			elseif fighter.heldSwing then
				-- Thrown, the swing itself takes over; dropped, this lets go a moment later.
				task.delay(0.25, function()
					if fighter.readySeen == nil and fighter.heldSwing then
						fighter.heldSwing = nil
						AnimController:CancelSwing(model)
					end
				end)
			end
		end
	end
	-- A held punch waits drawn back at its clip's hold point.
	local heldTrack = fighter.heldSwing and fighter.tracks[fighter.heldSwing]
	local holdAt = fighter.heldSwing and Clips[fighter.heldSwing].hold
	if
		heldTrack
		and holdAt
		and heldTrack.IsPlaying
		and heldTrack.Speed > 0
		and heldTrack.TimePosition + dt >= holdAt -- before it runs past: at 20 fps it showed the punch, then jumped back
	then
		heldTrack:AdjustSpeed(0)
		heldTrack.TimePosition = holdAt
	end
	-- A charge-blended swing: its full-power end rides beside it, on the same frame at the same speed, and the
	-- two share the weight by the charge. Held, the charge is still rising, so the wind deepens as you watch.
	local blendName = fighter.swingName and blendPartner(fighter.swingName)
	local mainTrack = fighter.swingName and fighter.tracks[fighter.swingName]
	local fullTrack = blendName and fighter.tracks[blendName]
	if blendName and mainTrack and fullTrack and mainTrack.IsPlaying then
		local share = math.clamp(fighter.chargeShare or 0, 0, 1)
		if fighter.blendPlaying and fighter.blendPlaying ~= blendName then
			local old = fighter.tracks[fighter.blendPlaying]
			if old and old.IsPlaying then
				old:Stop(cfg.HoldSwapFade)
			end
		end
		if not fullTrack.IsPlaying then
			fullTrack:Play(SWING_FADE, math.max(share, 0.001), mainTrack.Speed)
		end
		fullTrack.TimePosition = mainTrack.TimePosition
		if fullTrack.Speed ~= mainTrack.Speed then
			fullTrack:AdjustSpeed(mainTrack.Speed)
		end
		mainTrack:AdjustWeight(math.max(1 - share, 0.001), 0.05)
		fullTrack:AdjustWeight(math.max(share, 0.001), 0.05)
		fighter.blendPlaying = blendName
	elseif fighter.blendPlaying then
		local old = fighter.tracks[fighter.blendPlaying]
		if old and old.IsPlaying then
			old:Stop(SWING_FADE)
		end
		fighter.blendPlaying = nil
	end

	local now = os.clock()
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	if fighter.heldSwing and WAITS[fighter.heldSwing] == "Slam" then
		watchSlam(model, fighter, root, now)
	end
	-- A held punch follows how you're moving NOW, not how you were when you pressed. The standing clip poses
	-- the legs and torso too (a planted stance), and it waits frozen above the run's priority, so held while
	-- you then ran it pinned the legs still. Once the hold has settled, moving swaps it for the arms-and-head
	-- variant (the run moves the legs) and stopping swaps it back, cross-faded at the same drawn-back pose.
	if heldTrack and holdAt and heldTrack.IsPlaying and heldTrack.Speed == 0 then
		local name = fighter.heldSwing :: string
		local base = if string.sub(name, -3) == "Run" then string.sub(name, 1, -4) else name
		local want = name
		if speed >= cfg.HoldMoveSpeed then
			want = `{base}Run`
		elseif speed <= cfg.HoldStandSpeed then
			want = base
		end
		local other = fighter.tracks[want]
		local otherHold = other and Clips[want].hold
		if want ~= name and other and otherHold then
			other:Play(cfg.HoldSwapFade, 1, 0)
			other.TimePosition = otherHold
			heldTrack:Stop(cfg.HoldSwapFade)
			fighter.heldSwing = want
			fighter.swingName = want
		end
	end
	local state = humanoid:GetState()
	local grounded = state ~= Enum.HumanoidStateType.Freefall
		and state ~= Enum.HumanoidStateType.FallingDown
		and state ~= Enum.HumanoidStateType.Ragdoll
	local airborne = not grounded or math.abs(velocity.Y) > 12

	-- The hit stop ends.
	if now >= fighter.stopUntil and #fighter.stopped > 0 then
		for _, track in fighter.stopped do
			if track.IsPlaying then
				track:AdjustSpeed(1)
			end
		end
		table.clear(fighter.stopped)
	end

	-- The Wingbeat's flight and its endings (Core/QClip.wing): before the end-fade check, so a wrapped loop is seen.
	if fighter.wing and fighter.swingName then
		updateWing(model, fighter, root, grounded, now)
	end

	-- The Claw Drag's run, carry and throw (Core/QClip.claw): before the end-fade check, so the carry's loop is seen.
	if fighter.claw and fighter.swingName then
		updateClaw(model, fighter, root, dt)
	end

	-- The Trickster Roll's split at frame 16 and the late key after it (Core/QClip.branch, lateKey).
	if fighter.roll and fighter.swingName then
		updateRoll(fighter, root)
	end

	-- A swing that has run its course fades into whatever is underneath, so it never pops. (The Claw Drag's carry
	-- loops on until its rule ends it.)
	local swing = fighter.swingName and fighter.tracks[fighter.swingName]
	if
		swing
		and swing.IsPlaying
		and swing.TimePosition >= swing.Length - cfg.SwingEndFade
		and not (fighter.claw and Clips[fighter.swingName :: string].heave)
	then
		swing:Stop(cfg.SwingEndFade)
		fighter.swingName = nil
	elseif
		swing
		and swing.IsPlaying
		and FREE_AFTER[fighter.swingName :: string]
		and swing.TimePosition >= FREE_AFTER[fighter.swingName :: string]
		and speed >= cfg.RunVariantSpeed
	then
		swing:Stop(FREE_FADE) -- running off after the punch: the legs go back to the run
		-- the roll's run-out is keyed to the Sprint's poses: the Sprint takes over in step (Core/QClip.sprintHandoff)
		local sprintTrack = fighter.tracks.Sprint
		if fighter.swingName == "TrkT" and sprintTrack and sprintTrack.Length > 0 then
			sprintTrack.TimePosition = QClip.sprintHandoff(swing.TimePosition * 60)
				% sprintTrack.Length
		end
		fighter.swingName = nil
	end

	applyBodyOffset(fighter, now, airborne, dt)

	local kit = kitOf(model)
	if kit ~= fighter.kit then
		wearKit(fighter, kit)
	end

	-- Being knocked about in the air: stretched while launched, trailing when driven down.
	local air = model:GetAttribute("HT_Air")
	local knocked = air ~= nil
		or model:GetAttribute("HT_Stunned") ~= nil
		or (airborne and now - fighter.hitAt < cfg.RecentHitSeconds)
	knocked = knocked and not fighter.cutscene
	-- Pressed into a wall (WallStuck): its own clip is the pose; the knocked clips wait under it. Its middle is played at
	-- the speed that fills the game's hold, the contact and the peel at their own (hit stop has its own say).
	local pin = fighter.wallStuck
	if
		pin
		and (
			not pin.IsPlaying
			or (pin.Length > WALL_STUCK_OUT and pin.TimePosition >= pin.Length - WALL_STUCK_OUT)
		)
	then
		if pin.IsPlaying then
			pin:Stop(WALL_STUCK_OUT) -- cross-fades into whatever plays next, so the last pose never snaps
		end
		fighter.wallStuck, pin = nil, nil
	end
	if pin and now >= fighter.stopUntil then
		local look = MoveFxConfig.WallStick
		local t = pin.TimePosition
		local want = if t >= look.ClipSnap and t < look.ClipHoldEnd
			then fighter.wallStuckSpeed
			else 1
		if math.abs(pin.Speed - want) > 1e-3 then
			pin:AdjustSpeed(want)
		end
	end
	knocked = knocked and pin == nil
	local slammed = knocked and air == nil and velocity.Y < -cfg.SlammedFallSpeed
	local onFloorHit = now - fighter.floorHitAt < 0.26
	setWeight(
		fighter,
		fighter.tracks.AirTumble,
		if knocked and airborne and not slammed and not onFloorHit then 1 else 0,
		FAST_FADE
	)
	setWeight(fighter, fighter.tracks.Slammed, if slammed then 1 else 0, FAST_FADE)

	-- Knocked backward along the floor: heels dug in. When the slide ends, the weight rocks forward.
	local look = root.CFrame.LookVector
	local sliding = Vector3.new(velocity.X, 0, velocity.Z):Dot(Vector3.new(look.X, 0, look.Z))
	-- (never under a kit's Q clip with keyed legs: the roll's backward slide is not a skid; roll_plan.md 9.1 item 4)
	local qClip = fighter.swingName ~= nil
		and OWN_LEGS[fighter.swingName :: string] == true
		and string.sub(fighter.swingName :: string, 4, 4) == "T"
	local skidding = not airborne
		and not qClip
		and now - fighter.hitAt < cfg.SkidHoldSeconds
		and sliding < -cfg.SkidMinSpeed
		and pin == nil
	setWeight(
		fighter,
		fighter.tracks.HitSkid,
		if skidding and not fighter.cutscene then 1 else 0,
		FAST_FADE
	)
	local settleAfterSkid = fighter.tracks.BrakeSettle
	if fighter.skidding and not skidding and not airborne and settleAfterSkid then
		settleAfterSkid:Play(FAST_FADE, 0.8, 1)
	end
	fighter.skidding = skidding

	-- A guard break that started on the ground goes legless once the hit launches the body or slides it, so the
	-- stagger step never shows in the air and the heels-dug skid keeps the legs (same time, same speed).
	local breaking = fighter.breaking
	if breaking and not breaking.IsPlaying then
		fighter.breaking = nil
	elseif breaking and fighter.breakName and (airborne or skidding) then
		local twin = fighter.tracks[`{fighter.breakName}Run`]
		if twin and twin ~= breaking then
			twin:Play(BREAK_FADE, 1, breaking.Speed)
			twin.TimePosition = breaking.TimePosition
			breaking:Stop(BREAK_FADE)
			fighter.breaking = twin
		end
	end

	-- A body the server moved (a respawn, a return to the station or the lobby) did not fall where it arrives:
	-- what it fell before is forgotten, so neither landing below plays there.
	local lastAt = fighter.lastRootAt
	local elapsed = now - fighter.lastRootTime
	if
		lastAt
		and (root.Position - lastAt).Magnitude
			> velocity.Magnitude * elapsed * 1.5 + TELEPORT_STUDS
	then
		fighter.fallPeak = 0
		fighter.lastRise = 0
		fighter.wasAirborne = false
	end
	fighter.lastRootAt = root.Position
	fighter.lastRootTime = now

	-- A HARD landing (Core/Moves.landingKeep): its own look (FxController:HardLanding), judged by the fastest
	-- fall since the body last stopped going up, not by the landing clip's test above. The frame the body is seen
	-- down, most of the fall is already gone: a fall at 148 read 76 there, and often under the clip's own
	-- threshold, so nested inside it the hard landing was missed (2026-12-07). Three things are not hard landings
	-- (the code review, 2026-12-07): a body the server moved (a respawn, a return to the station or the lobby: it
	-- did not fall there, so its fall is forgotten); a move that shows its own landing (a slam dive, the Pounce,
	-- the Flip: OwnLanding), or any swing playing as it lands; and a fall older than a re-launch or a wall stick's
	-- hold (the count starts again whenever the body stops falling).
	local inMove = fighter.swingName ~= nil
		or fighter.heldSwing ~= nil
		or now - fighter.ownLandingAt < SLAM_HOLD_MAX
	local hard = false
	if fighter.wasAirborne and not airborne then
		local fell = math.max(fighter.fallPeak, -fighter.lastRise)
		hard = not onFloorHit and not inMove and fell >= CombatConfig.Movement.HardLandFallSpeed
		if hard then
			Knit.GetController("FxController"):HardLanding(model, fell)
		end
		fighter.ownLandingAt = -math.huge -- the move's own landing has come
	end
	-- Coming down: a hard landing drops into the landing crouch (HardLand), unless the body lands knocked about, in a
	-- cutscene or a dash. Any other landing, or one whose crouch isn't here (not uploaded, in a live game), plays the
	-- soft Land clip as before, unless the floor's arrival already had its own moment.
	local land = fighter.tracks.Land
	local crouch = fighter.tracks.HardLand
	if hard and crouch and not knocked and not fighter.cutscene and not fighter.dashing then
		crouch:Play(KICK_FADE, 1, 1)
		fighter.landing = crouch
		fighter.landingAt = now
		local curve = Clips.HardLand and Clips.HardLand.carry
		fighter.carry = if model == game:GetService("Players").LocalPlayer.Character
				and RootCarry.has(curve)
			then { track = crouch, curve = curve, carried = 0, t = 0, at = os.clock() }
			else nil
	elseif
		fighter.wasAirborne
		and not airborne
		and fighter.lastRise <= -cfg.LandMinFallSpeed
		and not onFloorHit
		and land
	then
		local still = 1 - clamp01(speed / cfg.LandFullStillSpeed)
		land:Play(KICK_FADE, math.max(still, cfg.LandWeightMin), 1)
	end
	watchTurn(model, velocity, now)
	fighter.fallPeak = if airborne and velocity.Y < -1
		then math.max(fighter.fallPeak, -velocity.Y)
		else 0
	fighter.wasAirborne = airborne
	fighter.lastRise = velocity.Y

	-- The longer the run at speed, the faster the stride, and it winds back down when you stop.
	if grounded and speed >= maxSpeed * cfg.RunRampMinShare then
		fighter.runTime = math.min(fighter.runTime + dt, cfg.RunRampSeconds)
	else
		fighter.runTime = math.max(fighter.runTime - dt * cfg.RunRampFallRate, 0)
	end
	local ramp = cfg.RunRampStart
		+ (cfg.RunRampEnd - cfg.RunRampStart) * clamp01(fighter.runTime / cfg.RunRampSeconds)
	local pace = math.clamp(speed / maxSpeed, cfg.RunPaceMin, cfg.RunPaceMax)

	-- Braking is read from the slowdown itself, so it works for every fighter on this client.
	-- It has to last a moment, because a hit or a bump is one sudden drop, not a brake.
	local slowing = dt > 0 and (fighter.lastSpeed - speed) / dt or 0
	fighter.lastSpeed = speed
	-- Above top speed it's a propel fading, not a brake.
	if
		grounded
		and speed >= cfg.BrakeMinSpeed
		and speed <= maxSpeed * 1.05
		and slowing >= cfg.BrakeDeceleration
	then
		fighter.brakingFor += dt
	elseif speed < cfg.BrakeMinSpeed or slowing < cfg.BrakeDeceleration * 0.5 then
		fighter.brakingFor = 0
	end
	local braking = fighter.brakingFor >= cfg.BrakeHoldSeconds
	-- Blocking (F held; the server's HT_Blocking). Your own shows the moment you press or let go (MoveController).
	local blocking = if model == game:GetService("Players").LocalPlayer.Character
		then Knit.GetController("MoveController").State.blocking
		else model:GetAttribute("HT_Blocking") == true

	-- The landing crouch gives way to whatever the body does next: a swing, a dash, a jump or a fall, a block, a hit,
	-- being knocked about, a cutscene. Running off cuts it once the hold has begun; otherwise it fades out at its end.
	-- While it plays the skid (Brake, same layer) stays off: the hard landing's own slowdown is not a brake.
	local crouching = fighter.landing
	local cut = airborne
		or fighter.swingName ~= nil
		or fighter.heldSwing ~= nil
		or fighter.dashing
		or fighter.cutscene
		or blocking
		or knocked
		or skidding
		or fighter.hitAt > fighter.landingAt
	-- The root carry runs on through the crouch's own fade-out (the rise ends in it), but stops the moment anything
	-- cuts the crouch: it is the clip's own travel, and a cut clip has none left to show.
	if fighter.carry and cut then
		fighter.carry = nil
	end
	if crouching and not crouching.IsPlaying then
		fighter.landing, crouching = nil, nil
	elseif crouching then
		local t = crouching.TimePosition
		local fade = nil
		if cut then
			fade = FAST_FADE
		elseif t >= CROUCH_RUN_OFF_FROM and speed > cfg.SprintBlendLow and slowing < 0 then
			fade = cfg.FadeSeconds
			fighter.carry = nil -- running off: the run takes the body on from here
		elseif t >= crouching.Length - CROUCH_FADE_OUT then
			fade = CROUCH_FADE_OUT
		end
		if fade then
			crouching:Stop(fade)
			fighter.landing, crouching = nil, nil
		end
	end
	if crouching then
		braking = false
		fighter.brakingFor = 0
	end

	local sprint = fighter.tracks.Sprint
	if sprint then
		local stride
		if fighter.dashing then
			-- a scripted dash (the ultimate's rush): full sprint at the top stride, whatever the body's velocity says
			setWeight(fighter, sprint, 1, FAST_FADE)
			stride = cfg.RunRampEnd * cfg.RunPaceMax
		else
			local blend =
				clamp01((speed - cfg.SprintBlendLow) / (cfg.SprintBlendHigh - cfg.SprintBlendLow))
			setWeight(fighter, sprint, if grounded and not braking then blend else 0)
			stride = ramp * pace
		end
		if math.abs(sprint.Speed - stride) > 0.01 then
			sprint:AdjustSpeed(stride)
		end
	end
	-- Standing: an elemental kit stands in its own stance, arms included; everyone else boxes (Stance and Guard).
	local standing = if grounded
			and speed < cfg.StanceMaxSpeed
			and not fighter.dashing
		then 1
		else 0
	local ownName = kit and ELEMENTAL_STANCES[kit]
	local ownStance = if ownName then fighter.tracks[ownName] else nil
	setWeight(fighter, ownStance, standing)
	fighter.stanceLegs = ownStance ~= nil
		and standing == 1
		and STANCE_OWN_LEGS[ownName :: string] == true
	setWeight(fighter, fighter.tracks.Stance, if ownStance then 0 else standing)
	setWeight(fighter, fighter.tracks.Guard, if ownStance then 1 - standing else 1, 0.15)
	-- Blocking (`blocking`, above): the high guard, over everything but a swing.
	-- A kit with its own block (KIT_BLOCKS) holds that; the rest hold the boxing one.
	local blockName = kit and KIT_BLOCKS[kit]
	local kitBlock = blockName and fighter.tracks[blockName]
	setWeight(
		fighter,
		fighter.tracks.BlockHoldRun,
		if blocking and not kitBlock then 1 else 0,
		0.08
	)
	setWeight(fighter, kitBlock or nil, if blocking then 1 else 0, 0.08)

	-- The skid shows at once, as strongly as how fast you were going. When it ends the momentum rocks
	-- you forward over your feet, unless you're running again, which simply takes over.
	if braking and not fighter.wasBraking then
		fighter.brakeSpeed = speed
	end
	local brakeShare = clamp01(fighter.brakeSpeed / maxSpeed)
	local brake = fighter.tracks.Brake
	if braking then
		setWeight(fighter, brake, math.max(cfg.BrakeWeightMin, brakeShare), cfg.BrakeFadeIn)
	else
		setWeight(fighter, brake, 0, cfg.BrakeFadeOut)
	end
	local settle = fighter.tracks.BrakeSettle
	if settle then
		if
			fighter.wasBraking
			and not braking
			and brakeShare >= cfg.BrakeSettleMinShare
			and grounded
		then
			settle:Play(FAST_FADE, math.max(cfg.BrakeWeightMin, brakeShare), 1)
		elseif settle.IsPlaying and speed > cfg.SprintBlendLow and slowing < 0 then
			-- Only speeding back up cuts it short. It always starts with some speed left.
			settle:Stop(cfg.FadeSeconds)
		end
	end
	fighter.wasBraking = braking
end

--- Where a clip is on a fighter, in the clip's own seconds; nil when it is not playing. For what rides on a
--- clip without being part of it.
function AnimController:ClipTime(model: Model?, name: string): (number?, number?)
	local fighter = model and fighters[model]
	local track = fighter and fighter.tracks[name]
	if track and track.IsPlaying then
		return track.TimePosition, track.Length
	end
	return nil, nil
end

--- Throws a swing on a fighter. `side` is the server's: Left, Right or Uppercut.
function AnimController:PlaySwing(
	model: Model,
	side: string,
	windupOverride: number?,
	step: number?
)
	-- An ordinary punch is the kit's own, when the kit has one (only the look: the swing is the same).
	-- `step` is the punch's place in the chain (1 to Punch.ComboHits), for kits with a clip per place.
	local kit = kitOf(model) or "Boxer" -- a bot has no kit: it fights like him
	local chain = if step and kit then CHAIN_SWINGS[kit] else nil
	local chainClip = if chain and step then chain[step] else nil
	local kitClip = if kit and KIT_SWINGS[kit] then KIT_SWINGS[kit][side] else nil
	-- A charged punch comes in as the chain's last place; a kit whose charged move is a blend by the charge
	-- throws that instead of its finisher.
	local blended = kitClip ~= nil and CHARGE_BLENDS[kitClip] ~= nil and Clips[kitClip] ~= nil
	local own = if blended
		then kitClip
		elseif chainClip and Clips[chainClip] then chainClip
		elseif kitClip and Clips[kitClip] then kitClip
		else nil
	local clip = own or AnimVariants.swing(kit, side) or SWING_CLIPS[side]
	local fighter = fighters[model]
	if not clip or not fighter then
		return
	end
	-- the Trickster Roll aimed backward plays its own clip (Core/QClip.rollBack, read at the press)
	local rollBack = fighter.rollBack == true
	fighter.rollBack = nil
	if
		rollBack
		and Clips[clip]
		and Clips[clip].back
		and fighter.tracks[Clips[clip].back :: string]
	then
		clip = Clips[clip].back :: string
		own = clip
	end
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local speed = 0
	if root then
		local velocity = root.AssemblyLinearVelocity
		speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	end
	local steps = STEPPING[clip] and speed < STEP_MAX_SPEED
	local keeps = Clips[clip] ~= nil and Clips[clip].early == "keep" -- a roll's companions are swapped by its own rule
	local chosen = if ((speed >= cfg.RunVariantSpeed and not steps) or fighter.dashing)
			and not keeps
			and fighter.tracks[`{clip}Run`]
		then `{clip}Run`
		else clip
	local held = fighter.heldSwing
	fighter.heldSwing = nil
	-- A held swing carries on as it is, even if the run variant would now be the other one.
	if
		held
		and string.sub(held, 1, #clip) == clip
		and fighter.tracks[held]
		and fighter.tracks[held].IsPlaying
	then
		chosen = held
	end
	local last = FOLLOWS[chosen] and fighter.tracks[FOLLOWS[chosen]]
	local fade = if last and not (last.IsPlaying and last.TimePosition < FOLLOWS_UNTIL)
		then LATE_FADE
		else SWING_FADE
	if FeelTap.on then
		FeelTap.note("swing", {
			who = model.Name,
			clip = chosen,
			side = side,
			step = step,
			fade = fade,
			windup = windupOverride,
		})
	end
	-- Every other swing stops: the boxer's and the kits' alike (a swing clip is one with a strike).
	local beside = blendPartner(chosen) -- a charge-blended swing keeps its full-power end playing beside it
	for name, other in fighter.tracks do
		if name ~= chosen and name ~= beside and Clips[name].strike and other.IsPlaying then
			other:Stop(SWING_FADE)
		end
	end
	-- A block rock never holds the guard up over a swing (a block has no stun).
	if fighter.rocking then
		if fighter.rocking.IsPlaying then
			fighter.rocking:Stop(SWING_FADE)
		end
		fighter.rocking = nil
	end
	local track = fighter.tracks[chosen]
	if track then
		-- Hits waiting on the swing this replaces shouldn't be lost.
		local waiting = fighter.strikePending
		fighter.strikePending = nil
		if waiting then
			for _, callback in waiting do
				callback()
			end
		end
		-- the Claw Drag pressed with a fighter already close ahead: its close load, straight into the carry
		local closeName = Clips[chosen].close
		if closeName and fighter.tracks[closeName] and root then
			local ahead = fighterAhead(model, root)
			if ahead and ahead <= QClip.Claw.CatchReach then
				chosen = closeName
				track = fighter.tracks[closeName]
			end
		end
		fighter.swingName = chosen
		-- a flight clip ended by its markers (the Wingbeat) remembers its flight from the press (Core/QClip.latch)
		fighter.wing = if Clips[chosen].stopBefore then QClip.newWing() else nil
		-- the Claw Drag remembers its carry from the press (Core/QClip.claw)
		fighter.claw = if Clips[chosen].drag then QClip.newClaw() else nil
		-- the Trickster Roll remembers its split from the press (Core/QClip.branch)
		fighter.roll = if Clips[chosen].branch or Clips[chosen].lateFrom
			then QClip.newRoll(rollBack)
			else nil
		fighter.lastSide = side
		fighter.strikeArm = (own and CLIP_ARMS[own]) or SWING_ARMS[side]
		if STEPPING[chosen] and root then
			local kick = string.find(fighter.strikeArm :: string, "Leg") ~= nil
			local right = string.find(fighter.strikeArm :: string, "Right") ~= nil
			-- the punching side's leg comes through, or the one a kick stands on
			LiveLegs.punch(model, stepRoom(model, root), if right ~= kick then 1 else -1, kick)
		end
		fighter.strikePending = {}
		fighter.strikeTip = nil
		-- The lead-in to the strike is stretched over the whole windup, so the fist lands when the server
		-- decides the hit.
		local strike = Clips[chosen].strike or 0
		local windup =
			math.max(windupOverride or SWING_WINDUPS[side] or GameConfig.Punch.Windup, 0.01)
		if side == "Cyclone" then
			fighter.spinAt = os.clock()
			fighter.spinSeconds = Abilities.Cyclone.SpinSeconds
		else
			-- A kit swing that spins the body too (the Trickster's Backfist).
			local kitSwing = (Abilities.KitSwings :: any)[side]
			if kitSwing and kitSwing.Spin then
				fighter.spinAt = os.clock()
				fighter.spinSeconds = kitSwing.Spin
			end
		end
		if held == chosen and track.IsPlaying then
			-- Let go of a held attack skill (R): it carries on from where it waited. A kit's own held
			-- move is paced so its fist lands when the hit does (hold point to strike over the windup).
			local holdAt = Clips[chosen].hold
			if FREE_AFTER[chosen] and holdAt then
				track.TimePosition = math.max(track.TimePosition, holdAt) -- the dash or the fall was a short one
			end
			track:AdjustSpeed(
				if own
						and holdAt
						and strike > holdAt
					then math.clamp((strike - holdAt) / windup, 0.1, 1)
					else 1
			)
		else
			-- Only an M1 (it has a place in the chain) may be played faster than drawn.
			local most = if step then CombatConfig.Punch.FistSpeedMax else 1
			local speedUp = if strike > 0 then math.min(strike / windup, most) else 1
			fighter.hurried = if speedUp > 1 then track else nil
			track:Play(fade, 1, speedUp)
			if FREE_AFTER[chosen] and Clips[chosen].hold then
				track.TimePosition = Clips[chosen].hold -- what comes before never showed: straight to the punch
			end
		end
	end
end

--- A punch held back: its swing plays up to the clip's hold point (where the arm is drawn back) and
--- waits there until it's thrown (PlaySwing carries on from there) or let go (CancelSwing).
function AnimController:HoldSwing(model: Model, side: string, fade: number?)
	local kit = kitOf(model) or "Boxer"
	local kitClip = if kit and KIT_SWINGS[kit] then KIT_SWINGS[kit][side] else nil
	local clip = (if kitClip and Clips[kitClip] then kitClip else nil)
		or AnimVariants.swing(kit, side)
		or SWING_CLIPS[side]
	local fighter = fighters[model]
	if not clip or not fighter then
		return
	end
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local speed = 0
	if root then
		local velocity = root.AssemblyLinearVelocity
		speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	end
	local chosen = if speed >= cfg.RunVariantSpeed and fighter.tracks[`{clip}Run`]
		then `{clip}Run`
		else clip
	local track = fighter.tracks[chosen]
	if not track or not Clips[chosen].hold then
		return
	end
	if fighter.swingName and fighter.swingName ~= chosen then
		local old = fighter.tracks[fighter.swingName]
		if old and old.IsPlaying then
			old:Stop(fade or SWING_FADE)
		end
	end
	fighter.heldSwing = chosen
	fighter.swingName = chosen
	track:Play(fade or SWING_FADE, 1, 1)
end

--- The lean a dash punch flies in, held until PlaySwing throws it. Only for a kit whose clip has one.
function AnimController:DashLean(model: Model)
	self:HoldSwing(model, "DashPunch", DASH_LEAN_FADE)
	local fighter = fighters[model]
	if fighter then
		fighter.dashPunchUntil = os.clock() + DASH_HOLD_MAX
	end
	local lean = fighter and fighter.heldSwing
	if lean and WAITS[lean] == "DashPunch" then
		fighter.tracks[lean].TimePosition = DASH_LEAN_AT
		task.delay(DASH_HOLD_MAX, function()
			if fighter.heldSwing == lean then
				self:DropDashLean(model)
			end
		end)
	end
end

--- A counter attempt: the slip, held for as long as it may catch something (CounterEnd). A kit whose clip has no such
--- pose throws it whole.
function AnimController:Counter(model: Model)
	self:HoldSwing(model, "Counter")
	local fighter = fighters[model]
	local held = fighter and fighter.heldSwing
	if not held or WAITS[held] ~= "Counter" then
		self:PlaySwing(model, "Counter", 0.06)
	end
end

--- It caught a hit: the punch goes. Or it met nothing, and the hands come home empty. `mine` is the counter's own client,
--- which has shown its attempt already.
function AnimController:CounterEnd(model: Model, caught: boolean, mine: boolean)
	local fighter = fighters[model]
	local held = fighter and fighter.heldSwing
	local slipping = held ~= nil and WAITS[held] == "Counter"
	if caught and (slipping or not mine) then
		local kit = kitOf(model)
		local clip = Clips[held or (KIT_SWINGS[kit or "Boxer"] or KIT_SWINGS.Boxer).Counter]
		self:PlaySwing(model, "Counter", if clip.hold then clip.strike - clip.hold else 0.06)
	elseif fighter and slipping then
		fighter.heldSwing = nil
		self:CancelSwing(model, COUNTER_MISS_FADE)
	end
end

--- A slam: the arched fall, held until updateFighter sees the floor coming (a fall has no fixed length). A kit whose
--- clip has no such pose plays it from the click.
function AnimController:Slam(model: Model)
	self:OwnLanding(model)
	self:HoldSwing(model, "Slam", SLAM_FADE)
	local fighter = fighters[model]
	local held = fighter and fighter.heldSwing
	if not held or WAITS[held] ~= "Slam" then
		self:PlaySwing(model, "Slam", 0.3)
		return
	end
	fighter.slamUntil = os.clock() + SLAM_HOLD_MAX
end

--- THE WALL STICK: `model` slammed into a wall and held there for `seconds` (CombatConfig.Knock.WallStickSeconds). Plays
--- its pressed-in clip (WALL_STUCK) over the knocked clips, its middle stretched to fill the hold
--- (Core/WallStickLook.holdSpeed), so the peel starts as the game lets go. Nothing happens while the clip has no id.
function AnimController:WallStuck(model: Model?, seconds: number)
	local fighter = model and fighters[model]
	if not fighter or not animations[WALL_STUCK] or fighter.cutscene then
		return
	end
	local track = fighter.tracks[WALL_STUCK]
	if not track then
		return
	end
	local look = MoveFxConfig.WallStick
	fighter.wallStuckSpeed = WallStickLook.holdSpeed(seconds, look.ClipSnap, look.ClipHoldEnd)
	track.Priority = Enum.AnimationPriority.Action4
	track.Looped = false
	if fighter.wallStuck == track and track.IsPlaying then
		track.TimePosition = 0
	else
		track:Play(WALL_STUCK_FADE, 1, 1)
	end
	fighter.wallStuck = track
	for _, name in { "AirTumble", "Slammed", "HitSkid" } do
		setWeight(fighter, rawget(fighter.tracks, name), 0, WALL_STUCK_FADE)
	end
end

--- THE WALL PUSH-OFF: `model`'s push dash kicked off a wall with the leg on `side` ("Right" or "Left": the wall's side
--- after the turn). Plays that leg's kick-off clip (PUSH_OFF) at once over the dash or run, then hands back. Nothing
--- happens while the clip has no id.
function AnimController:PushOff(model: Model?, side: string)
	local fighter = model and fighters[model]
	local name = PUSH_OFF[side]
	if not fighter or not name or not animations[name] or fighter.cutscene then
		return
	end
	local track = fighter.tracks[name]
	if not track then
		return
	end
	local old = fighter.pushOff
	if old and old ~= track and old.IsPlaying then
		old:Stop(KICK_FADE)
	end
	track.Priority = Enum.AnimationPriority.Action
	track.Looped = false
	if track.IsPlaying then
		track.TimePosition = 0
	else
		track:Play(KICK_FADE, 1, 1)
	end
	fighter.pushOff = track
	task.delay(PUSH_OFF_OUT_AT, function()
		if
			fighter.pushOff == track
			and track.IsPlaying
			and track.TimePosition >= PUSH_OFF_OUT_AT - 0.05
		then
			track:Stop(PUSH_OFF_FADE)
		end
	end)
end

--- `model` began a move that shows its own landing (a slam dive; a leaping skill with its own touchdown, such as the
--- Beast's Pounce or the Trickster's Flip). Its next touchdown is not also a plain hard landing
--- (FxController:HardLanding), which would stack a second floor effect and camera kick on the move's own.
function AnimController:OwnLanding(model: Model?)
	local fighter = model and fighters[model]
	if fighter then
		fighter.ownLandingAt = os.clock()
	end
end

--- The dash ended without its punch.
function AnimController:DropDashLean(model: Model)
	local fighter = fighters[model]
	local held = fighter and fighter.heldSwing
	if held and WAITS[held] == "DashPunch" then
		fighter.heldSwing = nil
		self:CancelSwing(model)
	end
end

--- How charged a fighter's held or thrown M1 is, 0 to 1: the share of the full-power end in a charge-blended
--- swing (CHARGE_BLENDS). Set it before the swing is thrown, and every frame while M1 is held.
function AnimController:SetCharge(model: Model?, share: number)
	local fighter = model and fighters[model]
	if fighter then
		fighter.chargeShare = math.clamp(share, 0, 1)
	end
end

--- A hit landed on `model`'s guard and was blocked (MoveController, DefenceResult "block", on every client): the
--- guard rocks (KIT_ROCKS, the Boxer's BlockRock otherwise). A block has no stun, so the rock is short and the next
--- swing cuts it: the pose never shows a lock the fighter is not in.
function AnimController:BlockRock(model: Model?)
	local fighter = model and fighters[model]
	if not fighter or fighter.cutscene then
		return
	end
	local kit = kitOf(model :: Model)
	local track = fighter.tracks[(kit and KIT_ROCKS[kit]) or BLOCK_ROCK]
		or fighter.tracks[BLOCK_ROCK]
	if not track then
		return
	end
	track:Play(ROCK_FADE, 1, 1)
	fighter.rocking = track
end

--- A guard-breaking hit forced `model`'s block open (MoveController, DefenceResult "break", on every client): the
--- kit's guard break (KIT_BREAKS, the Boxer's otherwise), stretched to the defender's real stun (`stun` seconds,
--- Moves.breakClipSpeed) so its scramble back ends as control returns. Its legless twin when airborne or sliding.
function AnimController:GuardBreak(model: Model?, stun: number?)
	local fighter = model and fighters[model]
	if not fighter or fighter.cutscene then
		return
	end
	local kit = kitOf(model :: Model)
	local name = (kit and KIT_BREAKS[kit]) or GUARD_BREAK
	if not fighter.tracks[name] then
		name = GUARD_BREAK
	end
	local root = (model :: Model):FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = (model :: Model):FindFirstChildOfClass("Humanoid")
	local moving = false
	if root then
		local v = root.AssemblyLinearVelocity
		moving = Vector3.new(v.X, 0, v.Z).Magnitude >= cfg.RunVariantSpeed
	end
	local airborne = humanoid ~= nil and humanoid.FloorMaterial == Enum.Material.Air
	local chosen = if (moving or airborne) and fighter.tracks[`{name}Run`]
		then `{name}Run`
		else name
	local track = fighter.tracks[chosen]
	if not track then
		return
	end
	if fighter.rocking then
		fighter.rocking:Stop(BREAK_FADE)
		fighter.rocking = nil
	end
	if fighter.breaking and fighter.breaking ~= track then
		fighter.breaking:Stop(BREAK_FADE)
	end
	-- The hit's own flinch would land a frame later and stomp the break: it stays off while the break plays.
	for _, other in { "HitFlinch", "HitFlinchHeavy", "HitFlinchBack" } do
		local playing = fighter.tracks[other]
		if playing and playing.IsPlaying then
			playing:Stop(BREAK_FADE)
		end
	end
	local speed = Moves.breakClipSpeed(CombatConfig.Block, stun)
	track:Play(BREAK_FADE, 1, speed)
	fighter.breaking = track
	fighter.breakName = name
	fighter.breakUntil = os.clock() + track.Length / speed
end

--- A swing the server refused or that got beaten stops here, so it doesn't play through someone.
--- Anything waiting on its strike still gets shown, because that came from the server.
function AnimController:CancelSwing(model: Model?, fade: number?)
	local fighter = model and fighters[model]
	if not fighter or not fighter.swingName then
		return
	end
	local track = fighter.tracks[fighter.swingName]
	if track and track.IsPlaying then
		track:Stop(fade or FAST_FADE)
	end
	fighter.swingName = nil
	-- The swing never reached its strike. The callbacks still run, so nothing waits for ever, but they are told:
	-- an effect that only draws the strike (Fx/M1/M1Play) must not draw one for a punch that was refused.
	local waiting = fighter.strikePending
	fighter.strikePending = nil
	if waiting then
		for _, callback in waiting do
			callback(true)
		end
	end
end

--- A Q move's run ended (MovementController's flight, for `reason`). Its own clip is keyed to the run's shape, so a
--- run that went its whole way plays on; one cut short jumps to the clip's arrival, and a stun or knock ends it
--- (Core/QClip). Only the clip still playing as the swing is touched.
--- The next Q press on this fighter is the Trickster Roll aimed backward (Core/QClip.rollBack): PlaySwing plays the
--- clip's `back` (TrkTBack) instead. Read once, by the next PlaySwing.
function AnimController:SetRollBack(model: Model?, back: boolean)
	local fighter = model and fighters[model]
	if fighter then
		fighter.rollBack = back
	end
end

function AnimController:QRunEnded(model: Model?, reason: string)
	local fighter = model and fighters[model]
	local name = fighter and fighter.swingName
	if not fighter or not name or not Clips[name] then
		return
	end
	local track = fighter.tracks[name]
	if not track or not track.IsPlaying then
		return
	end
	if fighter.wing then
		fighter.wing.ended = reason -- this screen's own flight ended: the Wingbeat's rule reads it (Core/QClip.wing)
	end
	-- (a clip with no `free` still hears a stun or a knock: onRunEnd answers "keep" for the rest)
	local what, to = QClip.onRunEnd(Clips[name], reason, track.TimePosition)
	if what == "jump" and to then
		track.TimePosition = to
	elseif what == "swap" and Clips[name].stop then
		wingSwap(fighter, Clips[name].stop :: string, to or SWING_FADE, 0, 1) -- the run's own stop (the Claw Drag)
	elseif what == "stop" then
		self:CancelSwing(model, to)
	end
end

--- Starts or stops a barrage loop on a fighter: the clash barrage, or `clip` (the ultimate's BarrageUp).
--- `phase` is how far into the loop to start, so two fighters half a loop apart alternate their punches.
function AnimController:SetBarrage(model: Model?, playing: boolean, phase: number?, clip: string?)
	local fighter = model and fighters[model]
	if not fighter then
		return
	end
	local old = fighter.barrageClip and fighter.tracks[fighter.barrageClip]
	if
		old
		and old.IsPlaying
		and (not playing or fighter.barrageClip ~= (clip or "ClashBarrage"))
	then
		old:Stop(FAST_FADE)
	end
	fighter.barrageClip = nil
	local track = fighter.tracks[clip or "ClashBarrage"]
	if not track or not playing then
		return
	end
	-- the ultimate's loop: a swing still playing would fight it for the arms (the clash keeps its old behaviour)
	if clip and fighter.swingName and fighter.tracks[fighter.swingName] then
		fighter.tracks[fighter.swingName]:Stop(FAST_FADE)
		fighter.swingName = nil
	end
	fighter.barrageClip = clip or "ClashBarrage"
	track:Play(FAST_FADE, 1, 1)
	track.TimePosition = (phase or 0) * track.Length
end

--- Keeps a playing barrage loop on the shared clock: `seconds` since it started. A slow frame or a hitch can't
--- let the fists drift off the hits' beat (the flurry's hits are timed on the server's clock).
function AnimController:SyncBarrage(model: Model?, seconds: number)
	local fighter = model and fighters[model]
	local track = fighter and fighter.barrageClip and fighter.tracks[fighter.barrageClip]
	if not track or not track.IsPlaying or track.Length <= 0 then
		return
	end
	local want = seconds % track.Length
	local off = math.abs(track.TimePosition - want)
	if math.min(off, track.Length - off) > 0.02 then
		track.TimePosition = want
	end
end

--- A cutscene's swing on the shared clock (kits-7f, measured: the strike marker's freeze landed 0.07-0.08 s late
--- and a frame rate drop delayed swings, so fists missed). `lead` 0..1 is how far through the lead-in to contact,
--- `after` seconds past the held contact; `contact` moves the contact pose off the clip's strike (seconds, as
--- measured in play). The track is held at that time; ReleaseSwing lets it run on.
function AnimController:SyncSwing(model: Model?, lead: number, after: number, contact: number?)
	local fighter = model and fighters[model]
	local name = fighter and fighter.swingName
	local track = name and fighter and fighter.tracks[name]
	if not track or not track.IsPlaying then
		return
	end
	local hold = (Clips[name].strike or 0) + (contact or 0)
	track:AdjustSpeed(0)
	track.TimePosition = math.clamp(lead * hold + after, 0, math.max(track.Length - 0.02, 0))
end

--- Lets a SyncSwing'd swing play on by itself from where it is.
function AnimController:ReleaseSwing(model: Model?)
	local fighter = model and fighters[model]
	local name = fighter and fighter.swingName
	local track = name and fighter and fighter.tracks[name]
	if track and track.IsPlaying then
		track:AdjustSpeed(1)
	end
end

--- Drives a whole-body pose clip (Config/AnimClipsUltimate: RushIn, UpperSet, LeapUp) on the shared clock:
--- `seconds` into it, held on its last frame past its end (kits-7j). Switching to another clip cross-fades.
function AnimController:SyncClip(model: Model?, name: string, seconds: number)
	local fighter = model and fighters[model]
	if not fighter then
		return
	end
	if fighter.clipName ~= name then
		local old = fighter.clipName and fighter.tracks[fighter.clipName]
		if old and old.IsPlaying then
			old:Stop(FAST_FADE)
		end
		fighter.clipName = name
	end
	local track = fighter.tracks[name]
	if not track then
		return
	end
	if not track.IsPlaying then
		track:Play(FAST_FADE, 1, 0)
	end
	track:AdjustSpeed(0)
	track.TimePosition = math.clamp(seconds, 0, math.max(track.Length - 0.02, 0))
end

--- Stops the pose clip SyncClip is driving.
function AnimController:StopClip(model: Model?)
	local fighter = model and fighters[model]
	local track = fighter and fighter.clipName and fighter.tracks[fighter.clipName]
	if track and track.IsPlaying then
		track:Stop(SWING_FADE)
	end
	if fighter then
		fighter.clipName = nil
	end
end

--- THE SMEAR (kits-7j, the owner's pick from the gap study, B12): the striking arm drawn ~1.4x long for a moment on
--- the strike, as an anime smear frame; the shoulder stays put (the joint is moved down the longer arm). Only what
--- this client shows; it springs back after `seconds`.
function AnimController:StretchArm(model: Model?, armName: string, factor: number, seconds: number)
	local fighter = model and fighters[model]
	-- lihfolk-ignore: findfirstchild-chain (nil-checked on the next lines)
	local arm = model and model:FindFirstChild(armName) :: BasePart?
	local torso = model and model:FindFirstChild("Torso")
	if not fighter or not arm or not arm:IsA("BasePart") then
		return
	end
	local function restore()
		local was = fighter.stretched
		if was then
			fighter.stretched = nil
			if was.part.Parent then
				was.part.Size = was.size
			end
			if was.joint and was.joint.Parent then
				was.joint.C1 = was.c1
			end
		end
	end
	restore()
	local jointName = if armName == "Right Arm" then "Right Shoulder" else "Left Shoulder"
	local found = if torso then torso:FindFirstChild(jointName) else nil
	local joint: Motor6D? = if found and found:IsA("Motor6D") then found else nil
	local size = arm.Size
	fighter.stretched =
		{ part = arm, size = size, joint = joint, c1 = if joint then joint.C1 else CFrame.identity }
	local grow = size.Y * (factor - 1)
	arm.Size = Vector3.new(size.X, size.Y + grow, size.Z)
	if joint then
		-- the arm's top moved up by half the growth in its own space: move the joint with it
		joint.C1 = joint.C1 + Vector3.new(0, grow / 2, 0)
	end
	task.delay(seconds, function()
		if fighter.stretched and fighter.stretched.part == arm then
			restore()
		end
	end)
end

--- Marks a fighter as posed by an ultimate's cutscene (or not): its knocked-about blends stay off meanwhile.
function AnimController:SetCutscene(model: Model?, on: boolean)
	local fighter = model and fighters[model]
	if fighter then
		fighter.cutscene = on
	end
end

--- A scripted sprint on a body that is being set, not moved (the ultimate's rush): the run plays at its top
--- stride while `on`, and a swing thrown meanwhile is its running variant.
function AnimController:SetDash(model: Model?, on: boolean)
	local fighter = model and fighters[model]
	if fighter then
		fighter.dashing = on
	end
end

--- Runs `callback` when this fighter's swing reaches its Hit event, or at once if no swing is
--- on its way there. The server already decided the hit; this is only when to show it.
--- If the swing is cancelled first (CancelSwing) the callback still runs, with `cancelled` = true.
function AnimController:AtStrike(model: Model?, callback: (cancelled: boolean?) -> ())
	local fighter = model and fighters[model]
	if fighter and fighter.strikePending then
		table.insert(fighter.strikePending, callback)
		return
	end
	callback()
end

--- Where the fist was at the strike, if that was just now.
--- The arm this fighter's current (or last) swing is thrown with, for effects that ride the fist.
--- The last swing this fighter threw: Left, Right, Uppercut or Kick.
function AnimController:LastSwing(model: Model?): string?
	local fighter = model and fighters[model]
	return fighter and fighter.lastSide
end

function AnimController:SwingArm(model: Model?): BasePart?
	local fighter = model and fighters[model]
	local arm = fighter and fighter.strikeArm and (model :: Model):FindFirstChild(fighter.strikeArm)
	return if arm and arm:IsA("BasePart") then arm else nil
end

--- The clip this fighter's current (or last) swing plays, as AnimController chose it (its Run twin included), for
--- effects that follow the clip (Fx/M1/M1Fx).
function AnimController:SwingClip(model: Model?): string?
	local fighter = model and fighters[model]
	return fighter and fighter.swingName
end

--- How charged this fighter's thrown M1 was, 0 to 1 (only known for the local player's own; 0 otherwise).
function AnimController:ChargeShare(model: Model?): number
	local fighter = model and fighters[model]
	return fighter and fighter.chargeShare or 0
end

function AnimController:StrikeTip(model: Model?): Vector3?
	local fighter = model and fighters[model]
	if fighter and fighter.strikeTip and os.clock() - fighter.strikeAt <= TIP_LIFE then
		return fighter.strikeTip
	end
	return nil
end

--- This player's own fist has just met someone on their own screen, before the server has said so (CombatController):
--- a short freeze of the punch at its contact, lighter than a confirmed hit's. `strength` is the launch it would have.
function AnimController:ContactStop(attacker: Model, strength: number)
	local fighter = fighters[attacker]
	if fighter then
		local share = clamp01(strength / cfg.HitStopFullStrength) * 0.5
		freezePose(fighter, cfg.HitStopMin + (cfg.HitStopMax - cfg.HitStopMin) * share)
		if FeelTap.on then
			FeelTap.note("freeze", {
				who = attacker.Name,
				at = "contact",
				seconds = cfg.HitStopMin + (cfg.HitStopMax - cfg.HitStopMin) * share,
			})
		end
	end
end

--- A hit has landed: the puncher's pose freezes for a moment sized to the hit. The one hit takes a
--- pained pose that says how hard and from where, frozen on its first frame through the stop while
--- they shake, and their whole body is thrown over away from the hit and springs back. All of it is
--- only what this client shows.
function AnimController:HitLanded(
	attacker: Model?,
	target: Model,
	strength: number,
	step: number?,
	stopSeconds: number?, -- a cutscene's freeze (Ultimates Blow.freeze): the hit-stop holds this long instead
	felt: boolean? -- the attacker's own screen already froze the punch at its contact (ContactStop)
)
	local share = clamp01(strength / cfg.HitStopFullStrength)
	local stop = stopSeconds or (cfg.HitStopMin + (cfg.HitStopMax - cfg.HitStopMin) * share)
	local attackerFighter = attacker and fighters[attacker]
	if attackerFighter and not felt then
		if attackerFighter.lastSide == "Uppercut" then
			stop += cfg.UppercutHitStopExtra
		end
		freezePose(attackerFighter, stop)
		shake(attackerFighter, stop, cfg.AttackerShakeStuds)
	end
	local fighter = fighters[target]
	if not fighter then
		return
	end
	fighter.hitAt = os.clock()
	shake(fighter, stop * cfg.VictimShakeShare, cfg.VictimShakeStuds * (0.6 + 0.4 * share))

	-- Where the hit came from, in the body's own terms. Without an attacker it's from the front.
	local root = target:FindFirstChild("HumanoidRootPart") :: BasePart?
	local attackerRoot = attacker and attacker:FindFirstChild("HumanoidRootPart") :: BasePart?
	local fromBehind = false
	if root and attackerRoot then
		local away = root.CFrame:VectorToObjectSpace(root.Position - attackerRoot.Position)
		local flat = Vector3.new(away.X, 0, away.Z)
		if flat.Magnitude > 0.01 then
			flat = flat.Unit
			fromBehind = flat.Z < -0.3 -- pushed toward where it's facing
			-- Up crossed with the push: turning about this tips the head away from the hit.
			fighter.tiltAxis = Vector3.new(flat.Z, 0, -flat.X)
			fighter.tiltAngle = 0
			-- A kick of speed rather than a set angle, so it swings over and back on its own.
			local peak = math.rad(cfg.HitTiltDegrees) * (0.35 + 0.65 * share)
			-- not in an ultimate's cutscene (kits-7k): the timeline turns the body there, and 16 flurry hits of this
			-- spring stacked up and laid the target flat over the striker's head
			fighter.tiltSpeed = if fighter.cutscene
				then 0
				else peak * math.sqrt(cfg.HitTiltStiffness)
		end
	end

	-- A string's stunning punches (strength 0, `step` 1-3) alternate the light and the heavy flinch, so every
	-- hit of a fast combo reads as its own blow (the user, 2026-11-16: "hit animations of the victim reacting
	-- to each hit").
	local stringHit = strength <= 0 and step ~= nil and step > 0
	local name = if fromBehind
		then "HitFlinchBack"
		elseif stringHit and (step :: number) % 2 == 0 then "HitFlinchHeavy"
		elseif share >= cfg.HeavyHitShare then "HitFlinchHeavy"
		else "HitFlinch"
	for _, other in { "HitFlinch", "HitFlinchHeavy", "HitFlinchBack" } do
		local track = fighter.tracks[other]
		if track and track.IsPlaying and other ~= name then
			track:Stop(cfg.FlinchFade)
		end
	end
	-- no flinch while a cutscene's pose clip holds the body (kits-7m: the target limp and dangling in the juggle; the
	-- flinches stiffened it), only the shake; nor while a guard break plays (it IS this hit's reaction)
	local breaking = os.clock() < fighter.breakUntil
	local flinch = if (fighter.cutscene and fighter.clipName) or breaking
		then nil
		else fighter.tracks[name]
	if FeelTap.on then
		FeelTap.note("hit", {
			attacker = if attacker then attacker.Name else nil,
			target = target.Name,
			strength = strength,
			step = step,
			freeze = stop,
			flinch = if flinch then name else nil,
			felt = felt or nil,
		})
	end
	if flinch then
		flinch:Play(cfg.FlinchFade, 1, cfg.HitStopCreep)
		fighter.stopUntil = math.max(fighter.stopUntil, os.clock() + stop)
		if not table.find(fighter.stopped, flinch) then
			table.insert(fighter.stopped, flinch)
		end
	end
end

function AnimController:KnitStart()
	local missing = {}
	for name, clip in Clips do
		local animation = Instance.new("Animation")
		animation.Name = name
		local id = AnimAssetIds[name]
		if id then
			animation.AnimationId = `rbxassetid://{id}`
			animations[name] = animation
		else
			table.insert(missing, name)
			if RunService:IsStudio() and clip.frames then -- (sent as timings alone, Shared/ClipData: nothing to register)
				local ok, result = pcall(function()
					return KeyframeSequenceProvider:RegisterKeyframeSequence(
						AnimSequence.build(name, clip)
					)
				end)
				if ok then
					animation.AnimationId = result
					animations[name] = animation
				end
			end
		end
	end
	if #missing > 0 then
		table.sort(missing)
		warn(
			`[Haymaker Tussle] not uploaded, so these won't play in a live game: {table.concat(
				missing,
				", "
			)}`
		)
	end

	-- Server swings for everyone but ourselves; our own swing already played on the click.
	local started = Net.client("PunchStarted")
	if started then
		started.OnClientEvent:Connect(
			function(
				attacker: Model,
				side: string,
				_step: number?,
				windup: number?,
				kind: string?,
				_power: number?
			)
				if
					attacker
					and attacker.Parent
					and attacker ~= game:GetService("Players").LocalPlayer.Character
				then
					-- The server calls a dash punch a "Right" with momentum. Their dash said which one it is.
					local fighter = fighters[attacker]
					if
						kind == "momentum"
						and fighter
						and fighter.dashPunchUntil
						and os.clock() < fighter.dashPunchUntil
					then
						fighter.dashPunchUntil = nil
						side, _step = "DashPunch", nil
					end
					self:PlaySwing(
						attacker,
						side,
						windup,
						if type(_step) == "number" and _step >= 1 then _step else nil
					)
				end
			end
		)
	end

	local frame = 0
	RunService.RenderStepped:Connect(function(dt: number)
		local seen: { [Model]: boolean } = {}
		local camera = workspace.CurrentCamera
		local from = if camera then camera.CFrame.Position else Vector3.zero
		for index, instance in CollectionService:GetTagged(COMBATANT_TAG) do
			if instance:IsA("Model") then
				seen[instance] = true
				local fighter = fighters[instance]
				local root = fighter and instance.PrimaryPart
				if fighter then
					fighter.owed += dt
				end
				if
					fighter
					and root
					and not fighter.cutscene
					and (index + frame) % FAR_STEPS ~= 0
					and (root.Position - from).Magnitude > FAR_STUDS
				then
					continue -- its turn comes, with the time it missed
				end
				updateFighter(instance, if fighter then fighter.owed else dt)
				if fighter then
					fighter.owed = 0
				end
			end
		end
		frame += 1
		for model in fighters do
			if not seen[model] then
				local joint = fighters[model].rootJoint
				if joint and not model.Parent then
					baseC1s[joint] = nil -- gone for good: nothing keeps the body it was part of
				end
				fighters[model] = nil
			end
		end
	end)
	RunService.PreSimulation:Connect(function(dt: number)
		local mine = game:GetService("Players").LocalPlayer.Character
		local carrying = mine and fighters[mine]
		if carrying and carrying.carry then
			-- cosmetic: a fault here drops the carry and never stops the step below or the movement
			local ok = pcall(carryRoot, mine :: Model, carrying)
			if not ok then
				carrying.carry = nil
			end
		end
		for model, fighter in fighters do
			local name = fighter.swingName
			local track = name and fighter.tracks[name]
			local playing = track ~= nil and track.IsPlaying
			local steps = playing and STEPPING[name :: string] == true
			-- the landing crouch keys its own planted legs: no walking feet, no Legs.bend over them
			local crouched = fighter.landing ~= nil and fighter.landing.IsPlaying
			if not playing and not fighter.skidding and not fighter.wasBraking and not crouched then
				steps = fighter.lastSpeed > WALK_FROM
					and fighter.lastSpeed < WALK_TO
					and not fighter.dashing
					and not fighter.cutscene
					and model:GetAttribute("HT_Stunned") == nil
			end
			LiveLegs.update(
				model,
				dt,
				steps and not fighter.wasAirborne,
				if playing then fighter.strikeArm else nil,
				playing and Clips[name :: string] ~= nil and Clips[name :: string].plant == true,
				(
					playing
					and OWN_LEGS[name :: string] == true
					and (
						Clips[name :: string].ownUntil == nil
						or (track :: AnimationTrack).TimePosition
							< Clips[name :: string].ownUntil
					)
				)
					or (not playing and not steps and fighter.stanceLegs == true)
					or (fighter.wallStuck ~= nil and fighter.wallStuck.IsPlaying)
					or (fighter.pushOff ~= nil and fighter.pushOff.IsPlaying)
					or crouched
			)
		end
	end)
end

return AnimController
