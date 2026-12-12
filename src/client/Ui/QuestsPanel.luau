--!strict
-- QuestsPanel - the daily quests in a menu panel (design/ui-style-plan-round2.md section 5), so they can be seen
-- and claimed from anywhere, not only at the lobby's notice board. The quests themselves are QuestService's: this
-- only draws the board it is sent (QuestState, Core/Quests.view) and sends "claim this id" (QuestClaim). It decides
-- nothing: a claim is checked and paid by the server, once.
--
-- THE LOOK: three rows, each a block of the panel's green; on each, the tier as a small slab (EASY slate, MEDIUM
-- blue, HARD purple), the quest's words, a progress bar with its count, and on the right the reward: the Coins
-- on a gold badge while it is not done, a green CLAIM button once it is, a tick once claimed.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local QuestsConfig = require(ReplicatedStorage.Shared.Config.Quests)
local Net = require(ReplicatedStorage.Shared.Net)
local Candy = require(script.Parent.Candy)
local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local Icons = require(script.Parent.Icons)
local Look = require(script.Parent.InterimHud)

local QuestsPanel = {}

local SPEC = {
	Width = 520,
	Row = 84,
	Between = 12,
	Tier = Vector2.new(84, 28),
	Claim = Vector2.new(124, 48),
	Bar = 14,
	Words = 18,
}

local TIER_JOB = { Easy = "plain", Medium = "menu", Hard = "fact" }

-- each quest id's tier, from the pool (the board sent to the client does not carry it)
local tierOf: { [string]: string } = {}
for _, def in QuestsConfig.Pool do
	tierOf[def.id] = def.tier
end

export type Quests = {
	panel: Look.Panel,
	render: () -> (),
	ready: () -> number, -- finished quests not yet claimed (the strip's red dot)
	ask: () -> (), -- "send me my board"
}

type Row = {
	tier: Candy.Slab,
	tierWord: TextLabel,
	words: TextLabel,
	fill: Frame,
	count: TextLabel,
	claim: Candy.Slab,
	claimWord: TextLabel,
	coin: ImageLabel,
	tick: ImageLabel,
	id: string?,
	done: boolean,
	claimed: boolean,
}

local function clock(seconds: number): string
	local h, m = seconds // 3600, (seconds % 3600) // 60
	return if h > 0 then `{h} h {m} m` else `{m} m`
end

function QuestsPanel.build(parent: Instance, spec: any): Quests
	local pad = spec.Panel.Pad
	local top = Look.top()
	local body = 3 * SPEC.Row + 2 * SPEC.Between
	local panel =
		Look.panel(parent, "Quests", "QUESTS", SPEC.Width, body, "quests", Icons.id("strip_quests"))
	local claimRemote = Net.client("QuestClaim")
	local stateRemote = Net.client("QuestState")

	local board: { list: { any }, resetIn: number }? = nil
	local rows: { Row } = {}
	for index = 1, 3 do
		local y = top + (index - 1) * (SPEC.Row + SPEC.Between)
		local block = Candy.block(panel.gui, "Quest" .. index, panel.tones)
		block.Position = UDim2.fromOffset(pad - 8, y)
		block.Size = UDim2.new(1, -(pad - 8) * 2, 0, SPEC.Row)

		local tier = Candy.slab(block, "Tier", SPEC.Tier, "plain", false)
		tier.gui.Position = UDim2.fromOffset(10, 8)
		tier.gui.ZIndex = 3
		local tierWord = Candy.words(tier.face, "Word", 14)
		tierWord.Size = UDim2.fromScale(1, 1)
		tierWord.ZIndex = 5

		local words = Candy.words(block, "Words", SPEC.Words)
		words.TextXAlignment = Enum.TextXAlignment.Left
		words.Position = UDim2.fromOffset(SPEC.Tier.X + 20, 8)
		words.Size = UDim2.new(1, -(SPEC.Tier.X + 30 + SPEC.Claim.X), 0, SPEC.Tier.Y)
		words.ZIndex = 3

		-- the progress bar: an ink-rimmed dark track, a green fill, the count written on it
		local track = Instance.new("Frame")
		track.Name = "Track"
		track.BackgroundColor3 = Color3.fromHex(CandyLook.Ink)
		track.BorderSizePixel = 0
		track.Position = UDim2.fromOffset(10, SPEC.Row - SPEC.Bar - 16)
		track.Size = UDim2.new(1, -(SPEC.Claim.X + 30), 0, SPEC.Bar + 6)
		track.ZIndex = 3
		track.Parent = block
		local trackCorner = Instance.new("UICorner")
		trackCorner.CornerRadius = UDim.new(1, 0)
		trackCorner.Parent = track
		local fill = Instance.new("Frame")
		fill.Name = "Fill"
		fill.BackgroundColor3 = Color3.fromHex(CandyLook.Jobs.money.base)
		fill.BorderSizePixel = 0
		fill.Position = UDim2.fromOffset(3, 3)
		fill.Size = UDim2.new(0, 0, 1, -6)
		fill.ZIndex = 4
		fill.Parent = track
		local fillCorner = Instance.new("UICorner")
		fillCorner.CornerRadius = UDim.new(1, 0)
		fillCorner.Parent = fill
		local count = Candy.words(track, "Count", 14)
		count.Size = UDim2.fromScale(1, 1)
		count.ZIndex = 5

		local claim = Candy.slab(block, "Claim", SPEC.Claim, "money", true)
		claim.gui.AnchorPoint = Vector2.new(1, 0.5)
		claim.gui.Position = UDim2.new(1, -10, 0.5, 0)
		claim.gui.ZIndex = 3
		local content = Instance.new("Frame")
		content.Name = "Content"
		content.BackgroundTransparency = 1
		content.Size = UDim2.fromScale(1, 1)
		content.ZIndex = 5
		content.Parent = claim.face
		local across = Instance.new("UIListLayout")
		across.FillDirection = Enum.FillDirection.Horizontal
		across.HorizontalAlignment = Enum.HorizontalAlignment.Center
		across.VerticalAlignment = Enum.VerticalAlignment.Center
		across.Padding = UDim.new(0, 4)
		across.SortOrder = Enum.SortOrder.LayoutOrder
		across.Parent = content
		local coin = Icons.image(content, "candyCoin", 24)
		coin.LayoutOrder = 1
		coin.ZIndex = 6
		local tick = Icons.image(content, "candyTick", 24)
		tick.LayoutOrder = 1
		tick.ZIndex = 6
		local claimWord = Candy.words(content, "Word", 18)
		claimWord.LayoutOrder = 2
		claimWord.AutomaticSize = Enum.AutomaticSize.X
		claimWord.Size = UDim2.fromOffset(0, SPEC.Claim.Y - 10)
		claimWord.TextTruncate = Enum.TextTruncate.None
		claimWord.ZIndex = 6

		local row: Row = {
			tier = tier,
			tierWord = tierWord,
			words = words,
			fill = fill,
			count = count,
			claim = claim,
			claimWord = claimWord,
			coin = coin,
			tick = tick,
			id = nil,
			done = false,
			claimed = false,
		}
		rows[index] = row
		claim.gui.Activated:Connect(function()
			if row.id and row.done and not row.claimed and claimRemote then
				claimRemote:FireServer(row.id) -- the server checks and pays it, once
			end
		end)
	end

	local function render()
		local list = if board then board.list else {}
		for index, row in rows do
			local quest = list[index]
			row.id = quest and quest.id
			row.done = quest ~= nil and quest.progress >= quest.goal
			row.claimed = quest ~= nil and quest.claimed == true
			local tier = if quest then tierOf[quest.id] or "Easy" else "Easy"
			row.tier.set(TIER_JOB[tier] or "plain")
			row.tierWord.Text = string.upper(tier)
			row.words.Text = if quest then quest.text else "..."
			row.count.Text = if quest then quest.progressText else ""
			local share = if quest
				then math.clamp(quest.progress / math.max(quest.goal, 1), 0, 1)
				else 0
			row.fill.Size = UDim2.new(share, -6 * share, 1, -6)
			row.fill.Visible = share > 0
			row.coin.Visible = not row.done and not row.claimed
			row.tick.Visible = row.claimed
			if row.claimed then
				row.claim.set("plain")
				row.claimWord.Text = "DONE"
			elseif row.done then
				row.claim.set("go")
				row.claimWord.Text = "CLAIM"
			else
				row.claim.set("money")
				row.claimWord.Text = if quest then tostring(quest.reward) else ""
			end
		end
		panel.foot.Text = if board
			then `New quests in {clock(board.resetIn)}`
			else "Loading your quests..."
		panel.foot.TextColor3 = Color3.fromHex(Look.Tone.Quiet)
	end

	local function ready(): number
		local n = 0
		if board then
			for _, quest in board.list do
				if quest.progress >= quest.goal and not quest.claimed then
					n += 1
				end
			end
		end
		return n
	end

	local changed: (() -> ())? = nil
	if stateRemote then
		stateRemote.OnClientEvent:Connect(function(view: any)
			if type(view) == "table" and type(view.list) == "table" then
				board = view
				render()
				if changed then
					changed()
				end
			end
		end)
	end

	local quests = {
		panel = panel,
		render = render,
		ready = ready,
		ask = function()
			if claimRemote then
				claimRemote:FireServer(nil) -- "send me my board"
			end
		end,
	};
	(quests :: any).onChanged = function(callback: () -> ())
		changed = callback
	end
	render()
	return quests
end

return QuestsPanel
