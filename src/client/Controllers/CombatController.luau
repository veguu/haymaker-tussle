--!strict
-- CombatController - punch input and combat feedback. It only ever sends "I pressed
-- punch". The swing shows at once so input feels instant; hits are only shown once the
-- server confirms them. A swing the server refuses, or that gets beaten, stops, so it never
-- looks like a punch passing through someone. During a clash the same button taps instead.
--
-- The stagger labels are placeholders until the HUD. AnimController plays the swings.

local CollectionService = game:GetService("CollectionService")
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Typography = require(ReplicatedStorage.Shared.Typography)
local Knit = require(ReplicatedStorage.Packages.Knit)
local Signal = require(ReplicatedStorage.Packages.Signal)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local HitRules = require(ReplicatedStorage.Shared.Core.HitRules)
local M1Play = require(script.Parent.Parent.Fx.M1.M1Play)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local SwingSound = require(ReplicatedStorage.Shared.Core.SwingSound)
local SoundBeat = require(ReplicatedStorage.Shared.Core.SoundBeat)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)

local punchCfg = GameConfig.Punch
local holdCfg = GameConfig.SkillHold
local ACTION = "HaymakerPunch"
local upperCfg = GameConfig.Uppercut
local COMBATANT_TAG = "HT_Combatant"
local FLASH_SECONDS = 0.12
-- How big a stunning punch's burst is drawn (it carries no knockback to size it by).
local STUN_HIT_SIZE = 40
-- A contact this player's screen already showed: the server's word on that target within this long is the same hit.
local ECHO_SECONDS = 0.6

local CombatController = Knit.CreateController({
	Name = "CombatController",
	-- For the HUD: "thrown" (a swing left the hand), "blocked" (a press that couldn't punch and wasn't
	-- remembered), then the server's word on it, "hit" or "miss", or "refused".
	PunchEvent = Signal.new(),
})

local function flash(target: Model)
	if Knit.GetController("MenuController"):GetSetting("flash") == false then
		return
	end
	local highlight = Instance.new("Highlight")
	highlight.FillColor = Color3.new(1, 1, 1)
	highlight.FillTransparency = 0.3
	highlight.OutlineTransparency = 1
	highlight.DepthMode = Enum.HighlightDepthMode.Occluded
	highlight.Adornee = target
	highlight.Parent = target
	task.delay(FLASH_SECONDS, function()
		highlight:Destroy()
	end)
end

local function addStaggerLabel(model: Instance)
	if not model:IsA("Model") then
		return
	end
	-- Only training dummies carry a permanent label. Opponents get the HUD's one target chip, and
	-- your own stagger is on your panel.
	if
		model:GetAttribute("HT_Dummy") ~= true
		or model:GetAttribute("HT_Bot") == true
		or model:GetAttribute("HT_FillBot") ~= nil -- a round's bots are opponents
	then
		return
	end
	local head = model:WaitForChild("Head", 5)
	if not head or not head:IsA("BasePart") then
		return
	end
	local board = Instance.new("BillboardGui")
	board.Name = "HT_StaggerLabel"
	board.Size = UDim2.fromOffset(110, 26)
	board.StudsOffset = Vector3.new(0, 2.4, 0)
	board.AlwaysOnTop = true
	board.Adornee = head
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0.3
	Typography.apply(label, "World")
	label.TextSize = 15
	label.Parent = board
	local function refresh()
		label.Text = `Stagger {model:GetAttribute("HT_Stagger") or 0}`
	end
	model:GetAttributeChangedSignal("HT_Stagger"):Connect(refresh)
	refresh()
	board.Parent = head
end

function CombatController:KnitStart()
	local player = Players.LocalPlayer
	local request = Net.client("PunchRequest")
	local started = Net.client("PunchStarted")
	local confirmed = Net.client("HitConfirmed")
	local bumped = Net.client("BumpHappened")
	local fx = Knit.GetController("FxController")
	local anim = Knit.GetController("AnimController")
	local movement = Knit.GetController("MovementController")
	local endlag = Knit.GetController("EndlagController")
	if not request or not started or not confirmed then
		warn("[Haymaker Tussle] combat remotes missing; punching is off")
		return
	end

	local clashTap = Net.client("ClashTap")
	local result = Net.client("PunchResult")
	local chargeStart = Net.client("SkillChargeStart")
	local rules: HitRules.Settings = CombatConfig.Punch

	local nextSide = "Right"
	local lastPress = -math.huge
	local recovery = 0 -- what the last swing owes on top of the cooldown, which only a whiff does
	local buffered: number? = nil
	local undoPress: number? = nil
	local undoSide = "Right"
	-- An attack skill being charged (R held): which, and since when on this clock.
	local charge: { side: string, at: number }? = nil
	-- M1 is down since this moment (this clock). The punch goes on RELEASE: how long it is held changes
	-- nothing about the punch (Core/HitRules). The server times the hold itself; this copy is only for
	-- what the puncher sees and feels at once.
	local holdAt: number? = nil
	local holdShown = false -- the air shot's hold pose is showing (the old Sniper only)
	-- The Sniper's air shot: floating while it charges, and whether this time in the air has had its one.
	local airShotCfg: any = CombatConfig.Specials.AirShot
	local specialRequest = Net.client("SpecialRequest")
	local floating = false
	local airShotUsed = false
	-- Where this client thinks the chain is: the step the next tap will be (the server decides the real one
	-- and says so on every swing). It only picks which timing the swing is SHOWN with: the fourth punch's
	-- longer startup, or a setup punch's.
	local nextStep = 1
	local undoStep = 1
	-- The string rest (Core/Combat.stringRestEnds): no punch of the M1 family before this, on this clock.
	local restUntil: number? = nil
	local undoRest: number? = nil
	local lastLanded = -math.huge
	-- A punch thrown on the floor is still in its startup until then (this clock): Space or Shift can upgrade it
	-- into the uppercut or the dash punch (design/flow-plan.md). 0 when none is.
	local startupUntil = 0
	local takenBack: number? = nil -- the punch (its number) last taken back for an upgrade: its late start is ignored
	-- How many punches this client has asked for. The server counts them too and says which one each answer is for:
	-- at a medium ping the answer to one punch comes after the next has been thrown, and must not be taken for its.
	local sent = 0
	local latest: number? = nil -- the swing out now: which punch, or nil for another move (its answers have no number)
	local shownAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any -- contacts already shown here
	-- when each attacker's last special hit was shown: a run of them is one sound (Core/SoundBeat)
	local runHitAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

	-- The class profile worn (Config/CombatConfig.Classes, the HT_Class attribute): it paces the M1.
	local function profile(): any
		return Moves.class(CombatConfig.Classes, player:GetAttribute("HT_Class"))
	end

	-- The same things the server refuses a punch for, so no swing plays that was never going to count.
	local function canPunch(character: Model?): boolean
		if character == nil then
			return false
		end
		local air = character:GetAttribute("HT_Air")
		return (air == nil or (air == "float" and GameConfig.AirRecovery.PunchWhileLaunched))
			and character:GetAttribute("HT_Stunned") == nil
			and character:GetAttribute("HT_RoundHold") == nil
			and character:GetAttribute("HT_Spectating") == nil
			and character:GetAttribute("HT_Clash") == nil
			-- (this player's own keys: the server's mark is a round trip behind, and ate the punch after a block)
			and not Knit.GetController("MoveController").State.blocking
	end
	-- Which of those refused it, in a word, for the feel recorder (shared/FeelTap). Only asked while it records.
	local function punchWhy(character: Model?): string
		if character == nil then
			return "no body"
		end
		for _, flag in { "HT_Stunned", "HT_RoundHold", "HT_Spectating", "HT_Clash" } do
			if character:GetAttribute(flag) ~= nil then
				return flag
			end
		end
		if character:GetAttribute("HT_Air") ~= nil then
			return "HT_Air"
		elseif Knit.GetController("MoveController").State.blocking then
			return "blocking"
		end
		return "charging a skill"
	end

	-- Could this punch land on `target`, as far as this screen can tell? The server has the real rules; a fighter it
	-- is unsure of simply shows nothing until the server says so.
	local function foe(target: Instance): Model?
		if
			not target:IsA("Model")
			or target == player.Character
			or target:GetAttribute("HT_Spectating") ~= nil
			or target:GetAttribute("HT_RoundHold") ~= nil
			or target:GetAttribute("HT_Ultimate") ~= nil
			or target:GetAttribute("HT_Blocking") ~= nil
		then
			return nil
		end
		local inRound = player:GetAttribute("HT_InRound") == true
		local other = Players:GetPlayerFromCharacter(target)
		local theirs = if other
			then other:GetAttribute("HT_InRound") == true
			else target:GetAttribute("HT_FillBot") ~= nil
		if inRound ~= theirs or (other and not inRound) then
			return nil
		end
		return target
	end

	-- THE CONTACT (the owner, 2026-12-03): the moment the fist meets someone ON THIS SCREEN, a flash, a light freeze
	-- and the hit's sound. The burst, the flinch, the stagger and the launch still wait for the server, so a contact it
	-- turns down looks like a graze. The same hit area and strength as the server's (Core/HitRules).
	local function showContact(
		character: Model,
		side: string,
		hitbox: any,
		strength: number,
		windup: number
	)
		local asked = os.clock()
		anim:AtStrike(character, function()
			-- Not a swing that was dropped, or one with no strike of its own.
			if os.clock() - asked < windup * 0.5 or not anim:StrikeTip(character) then
				return
			end
			local root = character:FindFirstChild("HumanoidRootPart")
			if not root or not root:IsA("BasePart") then
				return
			end
			local at = root.Position
			local look = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
			if look.Magnitude < 0.01 then
				return
			end
			look = look.Unit
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
			params.IgnoreWater = true
			local any = false
			for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
				local target = foe(other)
				local theirs = target and target:FindFirstChild("HumanoidRootPart")
				if not target or not theirs or not theirs:IsA("BasePart") then
					continue
				end
				local to = theirs.Position
				if
					Combat.inHitbox(
						hitbox,
						at.X,
						at.Y,
						at.Z,
						look.X,
						look.Z,
						to.X,
						to.Y,
						to.Z,
						side
					) and workspace:Raycast(at, to - at, params) == nil
				then
					any = true
					shownAt[target] = os.clock()
					flash(target)
					fx:ContactSound(
						target,
						if strength > 0 then strength else STUN_HIT_SIZE,
						character
					)
				end
			end
			if any then
				movement:PunchLanded()
				anim:ContactStop(character, strength)
				if FeelTap.on then
					FeelTap.note("contact", { side = side, strength = strength })
				end
			end
		end)
	end

	-- When the next swing can start: the punch's cooldown (at the class's pace), or the endlag of whatever
	-- move came last (Core/Endlag), whichever ends later.
	local function readyAt(): number
		return math.max(
			lastPress + punchCfg.Cooldown * profile().Cooldown + recovery,
			endlag:BusyUntil()
		)
	end
	-- When the next M1 can go: that, and after the string's last punch the string rest as well (design/cooldowns-plan.md
	-- piece 1), unless free practice has its cooldowns off. The uppercut and the kits' swings only wait for readyAt.
	local function m1ReadyAt(): number
		local rest = if restUntil and player:GetAttribute("HT_NoCooldowns") ~= true
			then restUntil
			else -math.huge
		return math.max(readyAt(), rest)
	end

	-- The HUD's view of the punch: when it can swing again, the whole wait that started (the rest's too), and
	-- whether the body is in a state to swing at all.
	self._timing = function(): (number, number, boolean)
		local ready = m1ReadyAt()
		return ready,
			math.max(punchCfg.Cooldown + recovery, ready - lastPress),
			canPunch(player.Character)
	end

	-- A punch goes on the RELEASE of M1 (the rework, 2026-11-29). `held` is how long it was down; left out
	-- (a buffered punch) it is a tap. In the air it is the air punch, which glides toward the aim
	-- (MovementController) and strikes after the longer AirWindup.
	local function throw(now: number, character: Model, held: number?)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		local air = humanoid ~= nil and humanoid.FloorMaterial == Enum.Material.Air
		-- Its kind (the chain or, at speed, the momentum punch; how long M1 was held changes nothing) and so its
		-- timing: the same rule the server uses (Core/HitRules, Config/CombatConfig.Timing).
		local class = profile()
		local kind = HitRules.kind(rules, movement.Hud.speed)
		if now - lastLanded > punchCfg.ComboResetSeconds then
			nextStep = 1
		end
		local step = if kind ~= "chain" then punchCfg.ComboHits elseif air then 1 else nextStep
		local timing = HitRules.timing(CombatConfig.Timing, kind, step, punchCfg.ComboHits)
		local windupPace, recoveryPace = HitRules.pace(class, kind, air, step)
		local windup = (if air then punchCfg.AirWindup else timing.startup) * windupPace
		endlag:Start(timing.name, windup + HitRules.lead(timing, 0, recoveryPace))
		startupUntil = if air then 0 else now + windup
		-- The string's last punch owes a rest once its lock is over; any other punch owes none.
		undoRest = restUntil
		restUntil = Combat.stringRestEnds(punchCfg :: any, kind, air, step, endlag:BusyUntil())
		-- The chain moves on AS THE PUNCH IS THROWN (rework-13). It used to wait for the server's "hit", which a
		-- quick chain outruns: the fourth press was still "hit 3" here, so the finisher played the jab's clip and
		-- the jab's timing (measured 2026-11-29). A miss counts as a swing too (2026-12-06); a refused punch puts
		-- it back.
		undoStep = nextStep
		if kind == "chain" and not air then
			nextStep = if step >= punchCfg.ComboHits then 1 else step + 1
			lastLanded = now
		end
		undoPress, undoSide = lastPress, nextSide
		nextSide = Combat.comboSwing(punchCfg, nextSide, now, lastPress)
		lastPress = now
		recovery = 0
		buffered = nil
		local swing = nextSide
		holdShown = false
		anim:PlaySwing(character, swing, windup, if air then nil else step)
		fx:Swing(character, SwingSound.weight(swing, step, punchCfg.ComboHits))
		M1Play.step(character, if air then nil else step)
		nextSide = Combat.nextSwing(nextSide)
		-- A momentum punch keeps the puncher's running speed: only the chain slows them to
		-- Punch.MoveSpeed. So a missed running punch carries them on past whoever they swung at.
		-- A class that shoots (the Sniper) does not glide at its target in the air: it shoots while it falls.
		movement:PunchThrown(swing, kind ~= "chain", class.AirShot == true, windup)
		sent += 1
		latest = sent
		request:FireServer()
		if FeelTap.on then
			FeelTap.note("punch", {
				act = "thrown",
				kind = kind,
				step = step,
				windup = windup,
				held = held,
				air = air or nil,
				serial = sent,
			})
			FeelTap.note("send", { remote = "PunchRequest", serial = sent })
		end
		self.PunchEvent:Fire("thrown")
		local outcome = Moves.classOutcome(
			class,
			HitRules.outcome(rules, kind, step, punchCfg.ComboHits, movement.Hud.speed),
			(CombatConfig.Punch :: any).LaunchCeiling
		)
		showContact(
			character,
			swing,
			HitRules.hitArea(punchCfg :: any, outcome),
			outcome.launch,
			windup
		)
	end

	-- Pressing M1 down starts the hold; letting go throws the punch. Released a moment too early, the
	-- release is remembered and the punch goes the moment it can. A press that can't punch tells the HUD it
	-- was blocked, and its release then does nothing. A clash (retired) takes one tap per press.
	-- The plain punch's release: the hold becomes a punch (or is remembered a moment, or is turned down).
	-- THE SNIPER'S AIR SHOT (Config/CombatConfig.Specials.AirShot; the owner, 2026-11-30). M1 held in the air
	-- past a tap: the body stops dead and the shot charges; let go, or held to a full charge, it looses one
	-- arrow where the cursor points. One per time in the air. A hit while floating drops it, like any hold.
	local function looseAirShot(character: Model?)
		floating = false
		holdShown = false
		buffered = nil
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if not character or not root or not root:IsA("BasePart") or not canPunch(character) then
			anim:CancelSwing(character)
			self.PunchEvent:Fire("blocked")
			return
		end
		local from = root.Position + Vector3.new(0, 1.5, 0)
		local aim = root.CFrame.LookVector
		local camera = workspace.CurrentCamera
		if camera then
			local cursor = UserInputService:GetMouseLocation()
			local ray = camera:ViewportPointToRay(cursor.X, cursor.Y)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { character }
			params.IgnoreWater = true
			local hit = workspace:Raycast(ray.Origin, ray.Direction * 600, params)
			local spot = if hit then hit.Position else ray.Origin + ray.Direction * 600
			if (spot - from).Magnitude > 1 then
				aim = (spot - from).Unit
			end
		end
		lastPress = os.clock()
		recovery = 0
		endlag:Start("AirShot", CombatConfig.specialLead("AirShot"))
		anim:PlaySwing(character, "Charged", 0.05)
		fx:Swing(character, SwingSound.weight("Charged", nil, punchCfg.ComboHits))
		if specialRequest then
			specialRequest:FireServer("air", aim)
		end
		self.PunchEvent:Fire("thrown")
	end

	local function releaseHold()
		local now = os.clock()
		local character = player.Character
		local heldSince = holdAt
		holdAt = nil
		if heldSince == nil then
			return
		end
		if floating then
			looseAirShot(character)
			return
		end
		-- Stunned, launched or held by something since the press: the hold is lost, nothing fires.
		if not character or not canPunch(character) or charge then
			buffered = nil
			self.PunchEvent:Fire("blocked")
			if FeelTap.on then
				FeelTap.note("punch", { act = "release refused", why = punchWhy(character) })
			end
		elseif now >= m1ReadyAt() then
			throw(now, character, now - heldSince)
		elseif Combat.pressBuffers(punchCfg, now, m1ReadyAt()) then
			buffered = now
			if FeelTap.on then
				FeelTap.note("punch", { act = "buffered", readyIn = m1ReadyAt() - now })
			end
		else
			self.PunchEvent:Fire("blocked")
			if FeelTap.on then
				FeelTap.note(
					"punch",
					{ act = "release refused", why = "not ready", readyIn = m1ReadyAt() - now }
				)
			end
		end
	end
	self._releaseHold = releaseHold
	self._dropHold = function()
		holdAt = nil
		buffered = nil
		if holdShown then
			-- now, not next frame: what dropped it may be posing the arm itself (a dash punch's lean)
			holdShown = false
			anim:CancelSwing(player.Character)
		end
	end

	-- M1 is one of the four keys: MoveController (Core/ComboInput) sees every press first, and says whether it made
	-- something else (a counter, a slam, a dash punch out of a dash). A press it leaves alone THROWS THE PUNCH AT ONCE
	-- (design/flow-plan.md, agreed 2026-12-06; it went on the release until then). Pressed a moment too early, it is
	-- remembered and goes the moment it can. Letting go does nothing.
	ContextActionService:BindAction(ACTION, function(_name: string, inputState: Enum.UserInputState)
		local now = os.clock()
		local character = player.Character
		local moves = Knit.GetController("MoveController")
		if inputState == Enum.UserInputState.Begin then
			if character and character:GetAttribute("HT_Clash") then
				if clashTap then
					clashTap:FireServer()
				end
			elseif moves:Key("M1", true) then
				buffered = nil -- the press made another move
			elseif not character or not canPunch(character) or charge then
				buffered = nil
				self.PunchEvent:Fire("blocked")
				if FeelTap.on then
					FeelTap.note("punch", { act = "press refused", why = punchWhy(character) })
				end
			elseif now >= m1ReadyAt() then
				throw(now, character)
			elseif Combat.pressBuffers(punchCfg, now, m1ReadyAt()) then
				buffered = now
				if FeelTap.on then
					FeelTap.note("punch", { act = "buffered", readyIn = m1ReadyAt() - now })
				end
			else
				self.PunchEvent:Fire("blocked")
				if FeelTap.on then
					FeelTap.note(
						"punch",
						{ act = "press refused", why = "not ready", readyIn = m1ReadyAt() - now }
					)
				end
			end
		elseif
			inputState == Enum.UserInputState.End or inputState == Enum.UserInputState.Cancel
		then
			moves:Key("M1", false)
		end
		return Enum.ContextActionResult.Pass
	end, true, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)

	-- Is a punch of ours on the floor still in its startup (so Space or Shift can upgrade it)?
	self._inStartup = function(): boolean
		return latest ~= nil and os.clock() < startupUntil
	end
	-- The punch in its startup is taken back for an upgrade (MoveController: the uppercut, the dash punch). Its lock,
	-- its cooldown, its side, its step and the string rest go back to before it, as for a refused punch; the server
	-- does the same (CombatService:CancelStartup). False when there is none to take back.
	self._cancelStartup = function(): boolean
		if not self._inStartup() then
			return false
		end
		startupUntil = 0
		takenBack = latest
		latest = nil
		buffered = nil
		endlag:Undo()
		lastPress = undoPress or lastPress
		nextSide = undoSide
		nextStep = undoStep
		restUntil = undoRest
		anim:CancelSwing(player.Character)
		movement:PunchRefused()
		return true
	end

	-- A rework move that is a swing (MoveController: the uppercut, a dash punch's strike), shown at once
	-- like a punch. `force` skips the wait for the last move's recovery (a dash punch strikes out of its
	-- own dash). False when the body can't swing.
	self._moveSwing = function(side: string, windup: number, force: boolean?): boolean
		local now = os.clock()
		local character = player.Character
		if not character or not canPunch(character) or (not force and now < readyAt()) then
			return false
		end
		latest = nil
		startupUntil = 0
		nextStep = 1 -- (the server starts the string over after a move's swing too: CombatService:ThrowMove)
		endlag:Start(if side == "Uppercut" then side else "Punch", windup + punchCfg.ActiveSeconds)
		undoPress, undoSide = lastPress, nextSide
		lastPress = now
		recovery = 0
		buffered = nil
		holdAt = nil
		holdShown = false -- this swing takes over the drawn-back arm; left on, the next frame would cancel it
		anim:PlaySwing(character, side, windup)
		fx:Swing(character, SwingSound.weight(side, nil, punchCfg.ComboHits))
		if side == "Uppercut" then
			fx:UppercutWindup(character, windup)
		end
		self.PunchEvent:Fire("thrown")
		return true
	end
	self._readyAt = readyAt
	self._canSwing = function(): boolean
		local character = player.Character
		return character ~= nil and canPunch(character) and os.clock() >= readyAt()
	end
	ContextActionService:SetTitle(ACTION, "Punch")

	-- THE ATTACK SKILLS (R). Each has its own cooldown and counts as a swing for the punch's.
	local heavies: { [string]: { cfg: any, remote: RemoteEvent?, last: number } } = {
		Uppercut = { cfg = upperCfg, remote = Net.client("UppercutRequest"), last = -math.huge },
		-- Tempest's attack skill: a spinning hook that reaches all the way round.
		Cyclone = {
			cfg = Abilities.Cyclone,
			remote = Net.client("CycloneRequest"),
			last = -math.huge,
		},
	}
	-- The newer kits' attack skills (Config/Abilities.KitSwings): each through one remote that names
	-- nothing (the server knows the kit).
	local kitSwingRemote = Net.client("KitSwingRequest")
	for skillId, swing in Abilities.KitSwings :: { [string]: any } do
		heavies[skillId] = { cfg = swing, remote = kitSwingRemote, last = -math.huge }
	end

	local function skillReady(move: any, now: number, character: Model?): boolean
		return character ~= nil
			and canPunch(character)
			-- (a landed punch lets a kit skill cut its recovery: the hit-confirm cancel, design/flow-plan.md)
			and (now >= readyAt() or endlag:Cancels("Skill"))
			and now - move.last >= (if Players.LocalPlayer:GetAttribute("HT_NoCooldowns")
					== true
				then 0
				else move.cfg.Cooldown)
			and move.remote ~= nil
	end

	local function dropCharge(character: Model?, showCancel: boolean)
		if not charge then
			return
		end
		charge = nil
		if character then
			character:SetAttribute("HT_Charging", nil)
			if showCancel then
				anim:CancelSwing(character)
			end
		end
	end

	-- Let go: the skill goes, the same however long it was held (no charge, no timing). The hold
	-- was the wind-up, so it strikes after only SkillHold.ReleaseWindup.
	local function throwHeavy(side: string): boolean
		local move = heavies[side]
		local now = os.clock()
		local character = player.Character
		if not character or not skillReady(move, now, character) then
			self.PunchEvent:Fire("blocked")
			return false
		end
		buffered = nil
		latest = nil
		startupUntil = 0
		move.last = now
		undoPress, undoSide = lastPress, nextSide
		lastPress = now
		recovery = 0
		local windup = holdCfg.ReleaseWindup
		endlag:Start(
			side,
			windup + punchCfg.ActiveSeconds + (if move.cfg.Cast then move.cfg.Cast.Lead or 0 else 0)
		)
		anim:PlaySwing(character, side, windup)
		fx:Swing(character, SwingSound.weight(side, nil, punchCfg.ComboHits))
		if move.cfg.Roots ~= false then
			movement:HeavyKickStarted(windup + move.cfg.RootAfter)
		end
		-- A kit's attack skill: its own strike effects (FxController ignores the sides that have none),
		-- and the lunge some of them carry.
		fx:KitSwing(character, side)
		local lunge = move.cfg.Lunge
		if lunge then
			movement:SkillMove(nil, {
				Kind = "burst",
				Aim = "face",
				Speed = lunge.Speed,
				Seconds = lunge.Seconds,
				Turn = 0.2,
			})
		end
		move.remote:FireServer()
		self.PunchEvent:Fire("thrown")
		return true
	end

	-- Starts holding the attack skill `side`: the arm draws back and waits, and you move
	-- at SkillHold.MoveShare. False when it can't be used now.
	self._startCharge = function(side: string): boolean
		local move = heavies[side]
		local now = os.clock()
		local character = player.Character
		if not move or charge or not skillReady(move, now, character) then
			self.PunchEvent:Fire("blocked")
			return false
		end
		local body = character :: Model
		charge = { side = side, at = now }
		body:SetAttribute("HT_Charging", true)
		anim:HoldSwing(body, side)
		if chargeStart then
			chargeStart:FireServer()
		end
		return true
	end
	-- Lets go of the charge: the skill goes. False when there was none or it was turned down.
	self._releaseCharge = function(): boolean
		local held = charge
		if not held then
			return false
		end
		charge = nil
		local character = player.Character
		if character then
			character:SetAttribute("HT_Charging", nil)
		end
		return throwHeavy(held.side)
	end
	self._cancelCharge = function()
		dropCharge(player.Character, true)
	end
	self._charging = function(): boolean
		return charge ~= nil
	end

	-- For the HUD: when the uppercut can be thrown again, and whether the body can swing at all.
	self._uppercutTiming = function(): (number, number, boolean)
		local wait = if Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true
			then 0
			else upperCfg.Cooldown
		return math.max(heavies.Uppercut.last + wait, readyAt()),
			upperCfg.Cooldown,
			canPunch(player.Character)
	end
	-- An attack skill thrown at once, with no charge (tests and on-screen buttons that only tap).
	self._throwSkill = function(side: string): boolean
		return heavies[side] ~= nil and throwHeavy(side)
	end
	self._skillTiming = function(side: string): (number, number, boolean)
		local move = heavies[side]
		if not move then
			return 0, 1, false
		end
		local wait = if Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true
			then 0
			else move.cfg.Cooldown
		-- (a landed punch's recovery doesn't hold a kit skill back: the hit-confirm cancel, design/flow-plan.md)
		local swingReady = if endlag:Cancels("Skill") then -math.huge else readyAt()
		return math.max(move.last + wait, swingReady), move.cfg.Cooldown, canPunch(player.Character)
	end
	self._isSkill = function(side: string): boolean
		return heavies[side] ~= nil
	end

	-- Anything that could swallow the release lets go of a charge: the window losing focus, a new body.
	UserInputService.WindowFocusReleased:Connect(function()
		dropCharge(player.Character, true)
	end)
	player.CharacterAdded:Connect(function()
		buffered = nil
		charge = nil
	end)

	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		local character = player.Character
		-- A hit cancels a held M1 at once (the owner, 2026-11-30): the hold is gone when the stun lands, so
		-- letting go after the stun has ended throws nothing. (Floating has its own drop, below.)
		if
			holdAt
			and not floating
			and character
			and character:GetAttribute("HT_Stunned") ~= nil
		then
			holdAt = nil
		end
		-- M1 held on the floor shows nothing: the body stays in its stance, since a hold makes the punch no stronger
		-- (design/no-charge-plan.md; it used to draw the charged punch back). Only the old Sniper air shot below still
		-- reads a hold, and no class has AirShot now.
		if
			holdAt
			and not holdShown
			and character
			and now - holdAt > CombatConfig.Punch.TapSeconds
		then
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if
				humanoid
				and humanoid.FloorMaterial == Enum.Material.Air
				and profile().AirShot
				and not airShotUsed
				and canPunch(character)
			then
				-- In the air, a class that shoots floats while this charges: stopped dead, until it looses.
				holdShown = true
				floating = true
				airShotUsed = true
				anim:HoldSwing(character, "Charged")
				movement:Fly({
					dir = Vector3.new(0, 1, 0),
					speed = 0.01,
					distance = 5,
					seconds = airShotCfg.ChargeSeconds + 0.4,
					ground = false,
					hover = true,
					exitSpeed = 0,
					stopWhen = function(): boolean
						return not floating
					end,
				})
			end
		elseif holdShown and not holdAt then
			-- The hold ended without a punch (dropped, blocked or queued): the arm comes home.
			holdShown = false
			anim:CancelSwing(character)
		end
		if floating then
			if not character or not canPunch(character) then
				-- Hit while floating: the hold is gone and the body falls. Nothing looses.
				floating = false
				holdAt = nil
			elseif
				holdAt
				and now - holdAt >= CombatConfig.Punch.TapSeconds + airShotCfg.ChargeSeconds
			then
				releaseHold() -- a full charge goes by itself: no camping in the air
			end
		elseif airShotUsed and character then
			-- Back on the floor: the next time in the air has its shot again.
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if humanoid and humanoid.FloorMaterial ~= Enum.Material.Air then
				airShotUsed = false
			end
		end
		if charge then
			if not character or not canPunch(character) then
				-- Stunned, caught or in a clash while charging: the charge is gone.
				dropCharge(character, true)
			elseif now - charge.at >= holdCfg.MaxHoldSeconds then
				-- Held as long as it can be: it goes by itself.
				self._releaseCharge()
			end
			return
		end
		if buffered then
			if not Combat.bufferLive(punchCfg, now, buffered) or not canPunch(character) then
				if FeelTap.on then
					FeelTap.note("punch", {
						act = "buffer lost",
						why = if canPunch(character) then "ran out" else punchWhy(character),
						readyIn = m1ReadyAt() - now,
					})
				end
				buffered = nil
			elseif character and now >= m1ReadyAt() then
				if FeelTap.on then
					FeelTap.note("punch", { act = "buffer fired", waited = now - buffered })
				end
				buffered = nil
				throw(now, character)
			end
		end
	end)

	if result then
		result.OnClientEvent:Connect(function(attacker: Model, kind: string, serial: any)
			if FeelTap.on then
				FeelTap.note("recv", {
					remote = "PunchResult",
					who = if attacker then attacker.Name else nil,
					kind = kind,
					serial = if type(serial) == "number" then serial else nil,
					old = if attacker == player.Character and serial ~= latest then true else nil,
				})
			end
			if attacker == player.Character then
				if kind == "hit" or kind == "miss" or kind == "refused" or kind == "cancelled" then
					self.PunchEvent:Fire(kind)
				end
				-- The answer to an earlier swing: the one out now is not it, and keeps its timing and its swing.
				if serial ~= latest then
					if kind == "hit" then
						lastLanded = os.clock()
					end
					return
				end
				if kind == "miss" then
					-- (a miss no longer starts the string over: it counts as a swing, design/cooldowns-plan.md piece 2)
					recovery = punchCfg.MissRecovery
				elseif kind == "hit" then
					endlag:Landed()
					movement:PunchLanded()
					-- A landed punch keeps the chain alive. (Its place already moved on when it was thrown.)
					lastLanded = os.clock()
				elseif kind == "refused" or kind == "cancelled" then
					endlag:Undo()
					-- It never happened, so the timing and the combo go back to before it.
					lastPress = undoPress or lastPress
					nextSide = undoSide
					nextStep = undoStep
					restUntil = undoRest
					movement:PunchRefused()
				elseif kind == "clash" then
					buffered = nil
				end
			end
			if (kind == "cancelled" or kind == "refused") and attacker then
				anim:CancelSwing(attacker)
				-- A kit's attack skill that never got to strike doesn't show its strike.
				fx:KitSwingCancel(attacker)
			elseif kind == "upgraded" and attacker and attacker ~= player.Character then
				-- Someone else's punch became their uppercut or dash punch: its swing stops here, and the new move's
				-- own start (PunchStarted, MoveStarted) follows. Our own client took its punch back already.
				anim:CancelSwing(attacker)
			end
		end)
	end

	local clashEnded = Net.client("ClashEnded")
	if clashEnded then
		-- Coming out of a clash starts the cooldown over, the same as the server does.
		clashEnded.OnClientEvent:Connect(function(a: Model, b: Model)
			local me = player.Character
			if me and (a == me or b == me) then
				lastPress = os.clock()
				recovery = 0
				buffered = nil
			end
		end)
	end

	-- Attackers are characters, not players, because the test bot punches too.
	started.OnClientEvent:Connect(
		function(
			attacker: Model,
			side: string,
			step: any,
			_: any,
			kind: any,
			_power: any,
			serial: any
		)
			if attacker == player.Character then
				if serial ~= nil and serial == takenBack then
					return -- a punch this client took back for an upgrade: its place in the string never moved
				end
				-- Our swing already played. Follow the server's side in case they differ, and its place in
				-- the chain.
				if not heavies[side] then
					nextSide = Combat.nextSwing(side)
				end
				if type(step) == "number" and step >= 1 then
					nextStep = if step >= punchCfg.ComboHits then 1 else step + 1
					-- The server counted it as the string's last punch where this screen didn't: its rest starts here too.
					-- (An air punch is always step 1 on the server, so a chain step 4 is a grounded one.)
					if kind == "chain" and step >= punchCfg.ComboHits and restUntil == nil then
						restUntil = Combat.stringRestEnds(
							punchCfg :: any,
							"chain",
							false,
							step,
							endlag:BusyUntil()
						)
					end
				end
			elseif attacker and attacker.Parent then
				-- Deferred: AnimController starts this swing's clip from the same remote, and the kits' M1 effects
				-- read which clip it is (Fx/M1/M1Play), so they must run after it whichever listener fires first.
				task.defer(function()
					if attacker.Parent then
						fx:Swing(
							attacker,
							SwingSound.weight(
								side,
								if type(step) == "number" then step else nil,
								punchCfg.ComboHits
							)
						)
						M1Play.step(attacker, if type(step) == "number" then step else nil)
						fx:KitSwing(attacker, side)
						if side == "Uppercut" then
							fx:UppercutWindup(attacker, upperCfg.Windup)
						end
					end
				end)
			end
		end
	)

	confirmed.OnClientEvent:Connect(
		function(attacker: Model, target: Model, strength: number, step: number?, ownHit: boolean?)
			if FeelTap.on then
				FeelTap.note("recv", {
					remote = "HitConfirmed",
					who = if attacker then attacker.Name else nil,
					target = if target then target.Name else nil,
					strength = strength,
					step = step,
				})
			end
			-- Hit while charging: the charge is gone (the server drops it too).
			if target == player.Character and charge then
				dropCharge(target, true)
			end
			if ownHit == true and target and target.Parent then
				-- A special whose effect is its hit (the Trickster's bombs): the body flinches now, with no punch
				-- burst, punch sound or freeze on the attacker, who is somewhere else (plan: trickster_bombs_plan_v1.md).
				flash(target)
				anim:HitLanded(nil, target, strength, nil, nil, false)
				return
			end
			if target and target.Parent then
				-- What this screen already showed at the contact isn't shown again.
				local shown = if attacker == player.Character then shownAt[target] else nil
				local felt = shown ~= nil and os.clock() - shown <= ECHO_SECONDS
				if felt then
					shownAt[target] = nil
				end
				-- A confirmation that comes after the attacker's next punch began is still for the punch that
				-- landed: which swing it is for is settled now, on arrival (Fx/M1/M1Play, Core/LateHit).
				local landed = M1Play.claim(attacker, step)
				local function show()
					if target.Parent then
						if not felt and attacker == player.Character and shownAt[target] then
							-- (the server was quicker than the fist: the contact has only just been shown)
							felt = true
							shownAt[target] = nil
						end
						-- A special's hit (no M1 step) that follows the attacker's last one within a beat is part of
						-- the same run: the run's first hit played the sound and it is left to ring (Core/SoundBeat;
						-- the owner, 2026-12-11: never match the sound to the combat timings).
						local quiet = false
						if step == nil and attacker then
							local now = os.clock()
							quiet = not SoundBeat.starts(now, runHitAt[attacker])
							runHitAt[attacker] = now
						end
						-- An uppercut's arc leaves a trail behind the body it threw.
						if anim:LastSwing(attacker) == "Uppercut" then
							fx:LaunchTrail(target)
							fx:UppercutHit(target, attacker)
						end
						if not felt then
							flash(target)
						end
						anim:HitLanded(attacker, target, strength, step, nil, felt)
						-- A kit's attack skill lands with its own hit, in its kit's look.
						local swing = anim:LastSwing(attacker)
						if swing and (Abilities.KitSwings :: any)[swing] then
							fx:KitHit(target, attacker, swing, strength, quiet)
						else
							-- The Boxer's Barrage sounds as ONE recording of a run of punches, at its first hit, in
							-- place of the punch sound (the owner, 2026-12-11: a sequence recording, never single hits).
							local barrage = attacker ~= nil
								and attacker:GetAttribute("HT_Casting") == "Barrage"
							if barrage and not quiet then
								fx:BarrageSound(attacker :: Model)
							end
							-- A stunning punch (strength 0) still lands as a hit, sized like a light one.
							M1Play.pin(attacker, landed)
							fx:HitBurst(
								target,
								attacker,
								if strength > 0 then strength else STUN_HIT_SIZE,
								anim:StrikeTip(attacker),
								felt or quiet or barrage,
								swing == "Uppercut" and fx:OwnUppercut(attacker)
							)
							M1Play.pin(attacker, nil)
							local shake = CombatConfig.Punch.HitShake
							local mine = player.Character
							if
								shake > 0
								and swing ~= "Uppercut" -- it has its own
								and mine
								and (attacker == mine or target == mine)
							then
								fx:CameraKick(shake)
							end
						end
					end
				end
				if landed then
					-- The punch that landed has already struck on this screen, so its hit is shown now. Waiting
					-- for the strike would wait for the NEXT punch's, and show this hit a punch late.
					show()
				else
					-- Shown the moment this client's swing reaches its Hit event, at the fist.
					anim:AtStrike(attacker, show)
				end
			end
			local _ = step
		end
	)

	if bumped then
		-- A shove, not a hit: the puff, and a small reaction on whoever was knocked, sized to it. The faster
		-- one carries on untouched, with no pose freeze.
		bumped.OnClientEvent:Connect(function(a: Model, b: Model, knockA: number, knockB: number)
			if a and b and a.Parent and b.Parent then
				-- Our own bump already showed the moment it happened, on this client.
				local me = player.Character
				if
					(a == me and movement:RecentlyBumped(b))
					or (b == me and movement:RecentlyBumped(a))
				then
					return
				end
				fx:BumpPuff(a, b, math.max(knockA, knockB))
				if knockA > 0 then
					anim:HitLanded(nil, a, knockA)
				end
				if knockB > 0 then
					anim:HitLanded(nil, b, knockB)
				end
			end
		end)
	end

	CollectionService:GetInstanceAddedSignal(COMBATANT_TAG):Connect(addStaggerLabel)
	for _, model in CollectionService:GetTagged(COMBATANT_TAG) do
		task.spawn(addStaggerLabel, model)
	end
end

--- A rework move's swing, shown at once (MoveController). False when the body can't swing now.
function CombatController:MoveSwing(side: string, windup: number, force: boolean?): boolean
	return self._moveSwing ~= nil and self._moveSwing(side, windup, force)
end

--- Is a punch of ours on the floor still in its startup, so a second key can upgrade it (design/flow-plan.md)?
function CombatController:InStartup(): boolean
	return self._inStartup ~= nil and self._inStartup()
end

--- Takes back the punch in its startup for an upgrade. False when there is none.
function CombatController:CancelStartup(): boolean
	return self._cancelStartup ~= nil and self._cancelStartup()
end

--- When the next swing could start (os.clock()), whatever else the body is doing.
function CombatController:ReadyAt(): number
	return if self._readyAt then self._readyAt() else -math.huge
end

--- Could a swing start right now?
function CombatController:CanSwing(): boolean
	return self._canSwing ~= nil and self._canSwing()
end

--- The plain punch's hold is let go now, as if M1 came up (a hold that ran to its longest).
function CombatController:ReleaseHold()
	if self._releaseHold then
		self._releaseHold()
	end
end

--- The plain punch's hold is forgotten: another move took the key.
function CombatController:DropHold()
	if self._dropHold then
		self._dropHold()
	end
end

--- When the next punch can be thrown, the whole cooldown that started (with any miss recovery), and
--- whether the body can punch at all right now. Before start, everything is ready.
function CombatController:GetPunchTiming(): (number, number, boolean)
	if self._timing then
		return self._timing()
	end
	return 0, punchCfg.Cooldown, true
end

--- The same for the heavy uppercut (R): when it's ready, its whole cooldown, and whether the body can swing.
function CombatController:GetUppercutTiming(): (number, number, boolean)
	if self._uppercutTiming then
		return self._uppercutTiming()
	end
	return 0, upperCfg.Cooldown, true
end

--- The Uppercut skill thrown at once, with no charge. False when it was turned down.
function CombatController:ThrowUppercut(): boolean
	return self._throwSkill ~= nil and self._throwSkill("Uppercut")
end

--- A kit's attack skill ("Uppercut", "Cyclone", a KitSwings id) thrown at once, with no charge. False
--- when it was turned down.
function CombatController:ThrowSkill(side: string): boolean
	return self._throwSkill ~= nil and self._throwSkill(side)
end

--- Is `side` an attack skill this controller throws (so R charges it)?
function CombatController:IsSkill(side: string): boolean
	return self._isSkill ~= nil and self._isSkill(side)
end

--- R pressed: starts charging the attack skill `side`. False when it can't be used now.
function CombatController:StartCharge(side: string): boolean
	return self._startCharge ~= nil and self._startCharge(side)
end

--- R let go: the charged skill goes. False when nothing was charging or it was turned down.
function CombatController:ReleaseCharge(): boolean
	return self._releaseCharge ~= nil and self._releaseCharge()
end

--- Drops a charge without throwing anything.
function CombatController:CancelCharge()
	if self._cancelCharge then
		self._cancelCharge()
	end
end

--- Is an attack skill being charged right now?
function CombatController:IsCharging(): boolean
	return self._charging ~= nil and self._charging()
end

--- That skill's timing for the HUD: when it's ready, its whole cooldown, and whether the body can swing.
function CombatController:GetSkillTiming(side: string): (number, number, boolean)
	if self._skillTiming then
		return self._skillTiming(side)
	end
	return 0, 1, true
end

return CombatController
