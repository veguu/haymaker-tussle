--!strict
-- AbilityController - the two ability keys and the kit behind them. T (gamepad B) is the equipped
-- kit's MOBILITY skill, R (gamepad L2) its ATTACK skill; see Config/Abilities. A press goes to that
-- skill's handler below. A skill with no handler yet (a placeholder kit) says so instead.
--
-- The server owns which kit you wear (player attributes HT_Kit, HT_OwnedKits, HT_Coins, written by
-- PlayerDataService); this only reads them, and asks to buy or equip through AbilityService.
--
-- The action names stay "HaymakerPropel" and "HaymakerUppercut": the HUD draws its cooldowns on the
-- touch buttons by those names.

local CollectionService = game:GetService("CollectionService")
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Signal = require(ReplicatedStorage.Packages.Signal)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local Blink = require(ReplicatedStorage.Shared.Core.Blink)
local Payout = require(ReplicatedStorage.Shared.Core.Payout)
local SkillMove = require(ReplicatedStorage.Shared.Core.SkillMove)
local Net = require(ReplicatedStorage.Shared.Net)

local book: any = Abilities

local SLOT_ACTIONS = {
	mobility = "HaymakerPropel",
	attack = "HaymakerUppercut",
}

-- What each reason from the server means, for the notice.
local REASONS = {
	unknown = "That kit doesn't exist.",
	owned = "You already own that kit.",
	coins = "Not enough Coins.",
	notOwned = "Buy that kit first.",
	equipped = "You're already wearing that kit.",
	inRound = "You can't change kit during a round.",
	loading = "Your data is still loading.",
	busy = "Slow down a little.",
}

local AbilityController = Knit.CreateController({
	Name = "AbilityController",
	-- (kitId) when the equipped kit changes, or first arrives.
	KitChanged = Signal.new(),
	-- () when Coins or owned kits change.
	InventoryChanged = Signal.new(),
	-- (text, good) a short message for the player: a buy went through, a placeholder skill, a refusal.
	Notice = Signal.new(),
	-- (slot) a kit skill that isn't the Base kit's went, or its press was turned down. For the HUD.
	SkillUsed = Signal.new(),
	SkillBlocked = Signal.new(),
})

local blinkCfg: any = Abilities.Blink
local lastBlink = -math.huge
local blinkRemote: RemoteEvent? = nil

-- The states nothing can be started from: stunned, in a clash, held for
-- a round's countdown, spectating.
local function canAct(character: Model): boolean
	return character:GetAttribute("HT_Stunned") == nil
		and character:GetAttribute("HT_Clash") == nil
		and character:GetAttribute("HT_RoundHold") == nil
		and character:GetAttribute("HT_Spectating") == nil
end

-- Blink: this client moves its own body (as it does for the dash), then tells the server, which shows
-- everyone else. It goes the way you're moving, through other fighters, and stops short of anything
-- solid at chest or knee height.
local function blink(): boolean
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local now = os.clock()
	if
		not character
		or not root
		or not root:IsA("BasePart")
		or not canAct(character)
		or (
			not (Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true)
			and not Blink.ready(blinkCfg, now, lastBlink)
		)
	then
		return false
	end
	local velocity = root.AssemblyLinearVelocity
	local look = root.CFrame.LookVector
	local dirX, dirZ = Blink.direction(blinkCfg, velocity.X, velocity.Z, look.X, look.Z)
	if not dirX or not dirZ then
		return false
	end
	local direction = Vector3.new(dirX, 0, dirZ)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged("HT_Combatant")
	params.IgnoreWater = true
	params.RespectCanCollide = true
	local reach = direction * (blinkCfg.Distance + blinkCfg.WallGap)
	local wall: number? = nil
	for _, drop in { 0, 1.6 } do
		local hit = workspace:Raycast(root.Position - Vector3.yAxis * drop, reach, params)
		if hit and (wall == nil or hit.Distance < wall) then
			wall = hit.Distance
		end
	end
	local travel = Blink.travel(blinkCfg, wall)
	if travel < 1 then
		return false
	end
	lastBlink = now
	local from = root.Position
	root.CFrame += direction * travel
	Knit.GetController("FxController"):Blink(character, from, root.Position)
	if blinkRemote then
		blinkRemote:FireServer()
	end
	return true
end

-- Each built skill's press. Returns whether it went (false: turned down). Add a new skill here, then
-- mark it built. A skill that isn't the Base kit's also needs a line in TIMINGS for the HUD.
local HANDLERS: { [string]: () -> boolean } = {
	Dash = function()
		return Knit.GetController("MovementController"):RequestDash()
	end,
	Uppercut = function()
		return Knit.GetController("CombatController"):ThrowUppercut()
	end,
	Blink = blink,
	Cyclone = function()
		return Knit.GetController("CombatController"):ThrowSkill("Cyclone")
	end,
}

-- Each skill's timing for the HUD: when it's ready (os.clock()), its whole cooldown, and whether the
-- body could use it right now. The Dash and the Uppercut have their own in the HUD already.
local TIMINGS: { [string]: () -> (number, number, boolean) } = {
	Blink = function()
		local character = Players.LocalPlayer.Character
		return lastBlink + (if Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true
			then 0
			else blinkCfg.Cooldown),
			blinkCfg.Cooldown,
			character ~= nil and canAct(character)
	end,
	Cyclone = function()
		return Knit.GetController("CombatController"):GetSkillTiming("Cyclone")
	end,
}

-- THE NEWER KITS (Inferno, Frost, Beast, Dragon; Config/Abilities.KitMoves and KitSwings). A mobility
-- skill is this client's own move, like the dash: MovementController starts it on its next step, shows
-- it, and tells the server, which shows everyone else. An attack skill is a heavy swing, like the Cyclone.
local lastKitMove: { [string]: number } = {}

local function kitMove(skillId: string): boolean
	local move = book.KitMoves[skillId]
	local character = Players.LocalPlayer.Character
	local now = os.clock()
	if
		not move
		or not character
		or not canAct(character)
		or (not (Players.LocalPlayer:GetAttribute("HT_NoCooldowns") == true) and not SkillMove.ready(
			move,
			now,
			lastKitMove[skillId]
		))
		or not Knit.GetController("MovementController"):SkillMove(skillId, move)
	then
		return false
	end
	lastKitMove[skillId] = now
	return true
end

for skillId, move in book.KitMoves :: { [string]: any } do
	HANDLERS[skillId] = function()
		return kitMove(skillId)
	end
	TIMINGS[skillId] = function()
		local character = Players.LocalPlayer.Character
		return (lastKitMove[skillId] or -math.huge) + (if Players.LocalPlayer:GetAttribute(
				"HT_NoCooldowns"
			) == true
			then 0
			else move.Cooldown),
			move.Cooldown,
			character ~= nil and canAct(character)
	end
end
for skillId in book.KitSwings :: { [string]: any } do
	HANDLERS[skillId] = function()
		return Knit.GetController("CombatController"):ThrowSkill(skillId)
	end
	TIMINGS[skillId] = function()
		return Knit.GetController("CombatController"):GetSkillTiming(skillId)
	end
end

-- THE FOUR ACTIVE KITS' SPECIALS (Config/CombatConfig.Specials): SpecialController plays the press on this
-- body and tells the server, which decides every hit. The handlers above this are the archived kits': no
-- active kit gives those skills, so no key reaches them.
for skillId in CombatConfig.Specials :: { [string]: any } do
	HANDLERS[skillId] = function()
		return Knit.GetController("SpecialController"):Use(skillId)
	end
	TIMINGS[skillId] = function()
		return Knit.GetController("SpecialController"):Timing(skillId)
	end
end

--- The kit you're wearing, by id.
function AbilityController:GetKitId(): string
	local kitId = Players.LocalPlayer:GetAttribute("HT_Kit")
	return if typeof(kitId) == "string" and book.Kits[kitId] then kitId else book.DefaultKit
end

--- The skill a slot ("mobility" or "attack") gives with the kit you're wearing.
function AbilityController:GetSkill(slot: string): AbilityKit.Skill
	return AbilityKit.skill(book, self:GetKitId(), slot)
end

--- Your Coins.
function AbilityController:GetCoins(): number
	local coins = Players.LocalPlayer:GetAttribute("HT_Coins")
	return if typeof(coins) == "number" then coins else 0
end

--- The kits you own, as a set of ids.
function AbilityController:GetOwned(): { [string]: boolean }
	local owned = AbilityKit.decodeOwned(book, Players.LocalPlayer:GetAttribute("HT_OwnedKits"))
	owned[book.DefaultKit] = true
	return owned
end

--- True once the server has your profile; false while it loads.
function AbilityController:IsReady(): boolean
	return Players.LocalPlayer:GetAttribute("HT_DataReady") == true
end

--- True when your progress won't be saved this session (no DataStore access, or it failed to load).
function AbilityController:IsTemporary(): boolean
	return Players.LocalPlayer:GetAttribute("HT_DataTemp") == true
end

--- Asks the server to buy a kit. The answer comes back as a Notice.
function AbilityController:Buy(kitId: string)
	if self._buy then
		self._buy:FireServer(kitId)
	end
end

--- Asks the server to equip an owned kit. The answer comes back as a Notice.
function AbilityController:Equip(kitId: string)
	if self._equip then
		self._equip:FireServer(kitId)
	end
end

--- Presses a slot's skill, as its key does. For on-screen buttons and tests.
function AbilityController:Use(slot: string): boolean
	local skill = self:GetSkill(slot)
	local handler = if skill.built then HANDLERS[skill.id] else nil
	if not handler then
		self.Notice:Fire(`{skill.name} isn't built yet.`, false)
		return false
	end
	-- Still recovering from the last move (Core/Endlag): a mobility skill doesn't start. (Attack
	-- skills are swings, and CombatController holds those back itself.) A landed punch lets a skill cut its recovery
	-- (the hit-confirm cancel, design/flow-plan.md).
	local endlag = Knit.GetController("EndlagController")
	-- Pressed inside the last moment of a recovery, ANY skill is remembered and goes the first frame it can, like an M1
	-- (CombatConfig.Timing.QueueSeconds; only the specials were, until 2026-12-06). The last press wins.
	local wait = endlag:BusyUntilFor("Skill") - os.clock()
	if wait > 0 and wait <= CombatConfig.Timing.QueueSeconds then
		self._queue = (self._queue or 0) + 1
		local mine = self._queue
		task.delay(wait, function()
			if self._queue == mine then
				self:Use(slot)
			end
		end)
		return true
	end
	-- Pressed on the contact this screen showed, before the server's "hit" (Core/Endlag.holdsForAnswer): held for that
	-- answer, then pressed again, so a landed punch's cancel isn't thrown away for arriving early.
	if wait > 0 and endlag:HoldsForAnswer("Skill") then
		self._queue = (self._queue or 0) + 1
		local mine = self._queue
		task.spawn(function()
			while self._queue == mine and endlag:HoldsForAnswer("Skill") do
				RunService.Heartbeat:Wait()
			end
			if self._queue == mine then
				self:Use(slot)
			end
		end)
		return true
	end
	self._queue = (self._queue or 0) + 1
	if slot == "mobility" and endlag:IsBusyFor("Skill") then
		self.SkillBlocked:Fire(slot)
		return false
	end
	local went = handler()
	if went then
		-- a skill pressed late in a plain dash takes over the rest of it (design/flow-plan.md rule C3)
		Knit.GetController("MovementController"):CutDash()
	end
	if went and (skill.id == "Blink" or book.KitMoves[skill.id]) then
		endlag:Start(skill.id)
	end
	-- The Base kit's skills tell the HUD themselves (MovementController, CombatController).
	if TIMINGS[skill.id] then
		(if went then self.SkillUsed else self.SkillBlocked):Fire(slot)
	end
	return went
end

--- A slot's timing for the HUD, for skills that aren't the Base kit's: when it's ready (os.clock()),
--- its whole cooldown, and whether it can be used right now. Nil for the Dash, the Uppercut and
--- skills that aren't built.
function AbilityController:GetTiming(slot: string): (number?, number?, boolean?)
	local timing = TIMINGS[self:GetSkill(slot).id]
	if timing then
		return timing()
	end
	return nil, nil, nil
end

function AbilityController:KnitStart()
	local player = Players.LocalPlayer
	self._buy = Net.client("AbilityBuy")
	self._equip = Net.client("AbilityEquip")
	local result = Net.client("AbilityResult")
	blinkRemote = Net.client("BlinkRequest")
	local blinkStarted = Net.client("BlinkStarted")
	if blinkStarted then
		-- Someone else's blink: only where they left from is known here; the effect finds the arrival.
		blinkStarted.OnClientEvent:Connect(function(character: any)
			if typeof(character) ~= "Instance" or not character:IsA("Model") then
				return
			end
			local root = character:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") then
				Knit.GetController("FxController"):Blink(character, root.Position)
			end
		end)
	end
	local kitMoveStarted = Net.client("KitMoveStarted")
	if kitMoveStarted then
		-- Someone else's Jet, Slide, Pounce or Ascend: which way it goes is read off their body.
		kitMoveStarted.OnClientEvent:Connect(function(character: any, skillId: any)
			if
				typeof(character) == "Instance"
				and character:IsA("Model")
				and typeof(skillId) == "string"
				and book.KitMoves[skillId]
			then
				Knit.GetController("FxController"):KitMove(character, skillId)
			end
		end)
	end
	player.CharacterAdded:Connect(function()
		lastBlink = -math.huge
		table.clear(lastKitMove)
	end)
	-- What the round just paid, as a notice. The Coins themselves arrive as the HT_Coins attribute.
	local earned = Net.client("CoinsEarned")
	if earned then
		earned.OnClientEvent:Connect(function(total: any, lines: any)
			if typeof(total) == "number" and typeof(lines) == "table" then
				self.Notice:Fire(Payout.describe(total, lines), true)
			end
		end)
	end

	-- T / B: mobility. It was Q until keys-1 (the owner, 2026-11-21: Q is kept free for the combat rework).
	-- High priority and sunk, as the dash always was, so nothing under it also fires.
	ContextActionService:BindActionAtPriority(
		SLOT_ACTIONS.mobility,
		function(_name: string, inputState: Enum.UserInputState)
			if inputState == Enum.UserInputState.Begin then
				-- Moving off cancels an attack skill being charged.
				Knit.GetController("CombatController"):CancelCharge()
				self:Use("mobility")
			end
			return Enum.ContextActionResult.Sink
		end,
		true,
		Enum.ContextActionPriority.High.Value,
		Enum.KeyCode.Q, -- (T until 2026-12-06: design/run-and-keys-plan.md; the dash went to Shift)
		Enum.KeyCode.ButtonB
	)
	-- E / L2 (R until 2026-12-06: design/run-and-keys-plan.md): attack. It GOES ON THE PRESS (design/flow-plan.md, agreed
	-- 2026-12-06); it was held to wind up and thrown on the release until then, and how long it was held changed
	-- nothing. Pressed a moment before it can go, it is remembered and goes the first frame it can.
	local attackQueue = 0
	local function throwAttack(skillId: string)
		local combat = Knit.GetController("CombatController")
		local wait = combat:GetSkillTiming(skillId) - os.clock()
		if wait > 0 and wait <= CombatConfig.Timing.QueueSeconds then
			attackQueue += 1
			local mine = attackQueue
			task.delay(wait, function()
				if attackQueue == mine then
					throwAttack(skillId)
				end
			end)
			return
		end
		attackQueue += 1
		local went = combat:ThrowSkill(skillId)
		if TIMINGS[skillId] then
			(if went then self.SkillUsed else self.SkillBlocked):Fire("attack")
		elseif not went then
			self.SkillBlocked:Fire("attack")
		end
	end
	ContextActionService:BindAction(
		SLOT_ACTIONS.attack,
		function(_name: string, inputState: Enum.UserInputState)
			local combat = Knit.GetController("CombatController")
			local skill = self:GetSkill("attack")
			if inputState == Enum.UserInputState.Begin then
				if skill.built and combat:IsSkill(skill.id) then
					throwAttack(skill.id)
				else
					self:Use("attack")
				end
			end
			return Enum.ContextActionResult.Pass
		end,
		true,
		Enum.KeyCode.E,
		Enum.KeyCode.ButtonL2
	)

	-- Touch buttons are titled with the skill they fire.
	local function titles()
		ContextActionService:SetTitle(SLOT_ACTIONS.mobility, self:GetSkill("mobility").name)
		ContextActionService:SetTitle(SLOT_ACTIONS.attack, self:GetSkill("attack").name)
	end
	local shownKit = ""
	local function kitChanged()
		local kitId = self:GetKitId()
		if kitId ~= shownKit then
			shownKit = kitId
			titles()
			self.KitChanged:Fire(kitId)
		end
	end
	player:GetAttributeChangedSignal("HT_Kit"):Connect(kitChanged)
	for _, name in { "HT_Coins", "HT_OwnedKits", "HT_DataReady", "HT_DataTemp" } do
		player:GetAttributeChangedSignal(name):Connect(function()
			self.InventoryChanged:Fire()
		end)
	end
	kitChanged()

	if result then
		result.OnClientEvent:Connect(function(action: any, kitId: any, reason: any)
			local kit = AbilityKit.kit(book, kitId)
			local name = if kit then kit.name else "That kit"
			if reason == "ok" then
				self.Notice:Fire(
					if action == "buy"
						then `Bought {name}. Equip it in Classes.`
						else `{name} equipped.`,
					true
				)
			else
				self.Notice:Fire((REASONS :: any)[reason] or "That didn't work.", false)
			end
		end)
	end
end

return AbilityController
