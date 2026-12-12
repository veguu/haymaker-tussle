--!strict
-- InterimHudController - the INTERIM controls (spicycaik, 2026-12-06: "add back like some decent looking ui so that i
-- can control stuff ... remove the previous placeholder ui especially the class switch thing that blocks the
-- screen"). The old UI went on 2026-12-04 and the new HUD is not built yet; this stands in for it.
--
-- What is on screen:
--   a strip of three buttons on the left edge (KITS, SETTINGS, AFK);
--   the kit panel (K): the kits of Config/Abilities. A player wears an owned kit or buys one with a second press,
--     between rounds (AbilityEquip, AbilityBuy); in Studio and for admins a press wears any kit at once (ClassSelect);
--   the settings panel: the saved switches (SettingSet), read back through MenuController;
--   AFK: sit out the next rounds (AfkToggle), hidden in a round where the server refuses it;
--   the speed bar, and over it the developer's readouts (Studio and admins only).
-- The server checks every request. This file holds no rule: it keeps one small `state`, and ONE `render` paints every
-- piece from that state and the player's attributes, by the state table at the top of Ui/InterimHud.
-- A developer who sets the local attribute HT_UiAsPlayer sees the kit panel as a player does (prices, the second
-- press, kits locked in a round), to check those states in Studio. Delete both files when the new HUD has these.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local TextService = game:GetService("TextService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local RoundHud = require(ReplicatedStorage.Shared.Core.RoundHud)
local Net = require(ReplicatedStorage.Shared.Net)
local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Candy = require(script.Parent.Parent.Ui.Candy)
local Icons = require(script.Parent.Parent.Ui.Icons)
local QuestsPanel = require(script.Parent.Parent.Ui.QuestsPanel)
local CodesPanel = require(script.Parent.Parent.Ui.CodesPanel)
local ShopPanel = require(script.Parent.Parent.Ui.ShopPanel)
local Look = require(script.Parent.Parent.Ui.InterimHud)

local spec = Look.Spec
local tone = Look.Tone
local colour = Look.colour
local book: any = Abilities

-- The server's reasons for a refusal (AbilityResult), in words.
local REFUSALS: { [string]: string } = {
	coins = "Not enough Coins.",
	inRound = "Kits change between rounds.",
	loading = "Still loading, try again.",
	busy = "Try again in a moment.",
	notOwned = "You don't own that kit.",
}

local InterimHudController = Knit.CreateController({ Name = "InterimHudController" })

--- The height of `text` in the display face at the blurb's size, wrapped at `width` units; two lines if it cannot
--- be measured.
local function measure(text: string, width: number): number
	local params = Instance.new("GetTextBoundsParams")
	params.Text = text
	params.Font = Font.new(Candy.DisplayFamily, Enum.FontWeight.Bold)
	params.Size = math.max(spec.Text.Blurb, Tokens.textFloor)
	params.Width = width
	local ok, bounds = pcall(TextService.GetTextBoundsAsync, TextService, params)
	return if ok then math.ceil(bounds.Y) + 4 else spec.Text.Blurb * 2 + 8
end

---------------------------------------------------------------------------------------------------------------------
-- BUILDERS: each makes one piece and hands back what render needs. None of them decides a state.

type Strip = {
	gui: Frame,
	kits: Candy.IconButton,
	shop: Candy.IconButton,
	quests: Candy.IconButton,
	codes: Candy.IconButton,
	settings: Candy.IconButton,
	afk: Candy.IconButton?,
	afkHolder: GuiObject?,
	hints: { GuiObject },
}

-- The side cluster (design/ui-style-plan-round2.md section 2): two columns of glossy pictures that ARE the
-- buttons, each with its word under it. Kits and Shop, Quests and Codes, Settings and AFK.
local function buildStrip(parent: Instance, withAfk: boolean, canHint: () -> boolean): Strip
	local s = spec.Strip
	local cell = Vector2.new(s.Button, s.Button + s.Label)
	local count = if withAfk then 6 else 5
	local rows = math.ceil(count / s.Columns)
	local gui = Instance.new("Frame")
	gui.Name = "Strip"
	gui.BackgroundTransparency = 1
	gui.AnchorPoint = Vector2.new(0, 0.5)
	gui.Position = UDim2.new(0, spec.Edge, s.Height, 0)
	gui.Size = UDim2.fromOffset(
		cell.X * s.Columns + s.Across * (s.Columns - 1),
		cell.Y * rows + s.Down * (rows - 1)
	)
	gui.ZIndex = 6 -- above the dim
	gui.Parent = parent
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.fromOffset(cell.X, cell.Y)
	grid.CellPadding = UDim2.fromOffset(s.Across, s.Down)
	grid.FillDirection = Enum.FillDirection.Horizontal
	grid.FillDirectionMaxCells = s.Columns
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = gui

	local hints: { GuiObject } = {}
	local function button(
		order: number,
		name: string,
		label: string,
		words: string,
		icon: string
	): (Candy.IconButton, GuiObject)
		local holder = Instance.new("Frame")
		holder.Name = name
		holder.BackgroundTransparency = 1
		holder.LayoutOrder = order
		holder.Parent = gui
		local b = Candy.iconButton(holder, "Button", s.Button, Icons.id(icon))
		local under = Candy.words(holder, "Label", s.LabelText)
		under.Text = label
		under.AnchorPoint = Vector2.new(0.5, 1)
		under.Position = UDim2.new(0.5, 0, 1, 0)
		under.Size = UDim2.new(1, 20, 0, s.Label)
		under.TextTruncate = Enum.TextTruncate.None
		under.ZIndex = 4
		-- The hint: a pill beside it, shown under the pointer while no panel is open.
		local hint = Candy.pill(holder, "Hint", Vector2.new(0, 32))
		hint.AnchorPoint = Vector2.new(0, 0.5)
		hint.Position = UDim2.new(1, spec.Gap, 0, s.Button / 2)
		hint.AutomaticSize = Enum.AutomaticSize.X
		hint.Visible = false
		hint.ZIndex = 8
		hint:SetAttribute("UICheckIgnore", true)
		local inset = Instance.new("UIPadding")
		inset.PaddingLeft = UDim.new(0, 12)
		inset.PaddingRight = UDim.new(0, 12)
		inset.Parent = hint
		local text = Candy.words(hint, "Words", spec.Text.Body)
		text.Text = words
		text.AutomaticSize = Enum.AutomaticSize.X
		text.Size = UDim2.fromScale(0, 1)
		text.TextTruncate = Enum.TextTruncate.None
		text.ZIndex = 9
		table.insert(hints, hint)
		b.gui.MouseEnter:Connect(function()
			hint.Visible = canHint()
		end)
		b.gui.MouseLeave:Connect(function()
			hint.Visible = false
		end)
		return b, holder
	end

	local kits = button(1, "Kits", "KITS", `Kits ({spec.KitsKey})`, "strip_kits")
	local shop = button(2, "Shop", "SHOP", "Shop", "strip_shop")
	local quests = button(3, "Quests", "QUESTS", "Daily quests", "strip_quests")
	local codes = button(4, "Codes", "CODES", "Codes", "strip_codes")
	local settings = button(5, "Settings", "SETTINGS", "Settings", "strip_settings")
	local afk, afkHolder = nil, nil
	if withAfk then
		afk, afkHolder = button(6, "Afk", "AFK", "AFK: sit out the next rounds", "strip_afk")
	end
	return {
		gui = gui,
		kits = kits,
		shop = shop,
		quests = quests,
		codes = codes,
		settings = settings,
		afk = afk,
		afkHolder = afkHolder,
		hints = hints,
	}
end
type Card = {
	slab: Candy.Slab,
	name: TextLabel,
	portrait: ImageLabel,
	badge: Candy.Slab,
	word: TextLabel,
	coin: ImageLabel,
	mark: ImageLabel,
	rays: ImageLabel,
}
type Kits = {
	panel: Look.Panel,
	cards: { [string]: Card },
	coins: TextLabel,
	blurb: TextLabel,
	about: Frame,
	mobility: TextLabel,
	attack: TextLabel,
	blurbHeight: { [string]: number },
	width: number,
	bodyFor: (blurb: number) -> number,
}

local function buildKits(parent: Instance): Kits
	local k = spec.Kits
	local pad = spec.Panel.Pad
	local top = Look.top()
	local rows = math.ceil(#book.Order / k.Columns)
	local width = k.Columns * k.Card.X + (k.Columns - 1) * k.Gap
	local gridHeight = rows * k.Card.Y + (rows - 1) * k.Gap
	local function bodyFor(blurb: number): number
		return gridHeight + k.Gap + blurb + k.Lines + k.Skills + 16
	end

	local blurbHeight: { [string]: number } = {}
	local tallest = 0
	for _, id in book.Order do
		blurbHeight[id] = measure(book.Kits[id].blurb, width - 8)
		tallest = math.max(tallest, blurbHeight[id])
	end

	local panel = Look.panel(
		parent,
		"Kits",
		"KITS",
		width + pad * 2,
		bodyFor(tallest),
		"kits",
		Icons.id("strip_kits")
	)

	-- Coins at the right of the header: the coin, then the count.
	local purse = Instance.new("UIListLayout")
	purse.FillDirection = Enum.FillDirection.Horizontal
	purse.HorizontalAlignment = Enum.HorizontalAlignment.Right
	purse.VerticalAlignment = Enum.VerticalAlignment.Center
	purse.Padding = UDim.new(0, 6)
	purse.SortOrder = Enum.SortOrder.LayoutOrder
	purse.Parent = panel.readout
	local headCoin = Icons.image(panel.readout, "candyCoin", 30)
	headCoin.LayoutOrder = 1
	headCoin.ZIndex = 5
	local coins = Candy.words(panel.readout, "Coins", 22)
	coins.LayoutOrder = 2
	coins.AutomaticSize = Enum.AutomaticSize.X
	coins.Size = UDim2.fromOffset(0, 28)
	coins.TextTruncate = Enum.TextTruncate.None
	coins.ZIndex = 5

	local cards: { [string]: Card } = {}
	for index, id in book.Order do
		local col, row = (index - 1) % k.Columns, (index - 1) // k.Columns
		local slab = Candy.slab(panel.gui, "Kit" .. id, k.Card, "plain", true)
		-- the kit's own colour (Tokens class.*; the Boxer is the Base class): the owner, 2026-12-11
		local kitColour = Tokens.hex["class." .. id] or Tokens.hex["class.Base"]
		slab.tint(kitColour)
		local kitTones = CandyLook.tinted(kitColour, "rest")
		slab.gui.Position =
			UDim2.fromOffset(pad + col * (k.Card.X + k.Gap), top + row * (k.Card.Y + k.Gap))
		-- the portrait, with the rays behind it while this kit is described
		local frame = Instance.new("Frame")
		frame.Name = "Portrait"
		frame.BackgroundTransparency = 1
		frame.AnchorPoint = Vector2.new(0.5, 0)
		frame.Position = UDim2.new(0.5, 0, 0, 8)
		frame.Size = UDim2.new(1, -16, 0, k.Portrait)
		frame.ZIndex = 3
		frame.ClipsDescendants = true
		frame.Parent = slab.face
		-- a deeper well of the kit's colour behind the grey fighter, so the pale portrait stands out
		frame.BackgroundTransparency = 0
		frame.BackgroundColor3 = Color3.new(1, 1, 1)
		local wellCorner = Instance.new("UICorner")
		wellCorner.CornerRadius = UDim.new(0, 10)
		wellCorner.Parent = frame
		local wellLight = Instance.new("UIGradient")
		wellLight.Rotation = 90
		wellLight.Color = ColorSequence.new(
			Color3.fromHex(CandyLook.mix(kitTones.base, CandyLook.Ink, 0.15)),
			Color3.fromHex(kitTones.lip)
		)
		wellLight.Parent = frame
		local wellEdge = Instance.new("UIStroke")
		wellEdge.Color = Color3.fromHex(CandyLook.Ink)
		wellEdge.Thickness = 2
		wellEdge.Parent = frame
		local rays = Candy.rays(frame, Icons.id("rays"), k.Portrait * 1.6)
		rays.ZIndex = 3
		local portrait = Icons.image(frame, "portrait_" .. id, k.Portrait)
		portrait.ZIndex = 4
		local name = Candy.words(slab.face, "Name", spec.Text.Name)
		name.Text = book.Kits[id].name
		name.Position = UDim2.fromOffset(6, 8 + k.Portrait + 2)
		name.Size = UDim2.new(1, -12, 0, 26)
		name.ZIndex = 4
		local badge = Candy.slab(slab.face, "Badge", k.Badge, "money", false)
		badge.gui.AnchorPoint = Vector2.new(0.5, 1)
		badge.gui.Position = UDim2.new(0.5, 0, 1, -8)
		badge.gui.ZIndex = 4
		-- the badge's contents get their own holder: the face also holds the shine strip, which a
		-- row layout on the face would count as an item and push the word off the badge
		local content = Instance.new("Frame")
		content.Name = "Content"
		content.BackgroundTransparency = 1
		content.Size = UDim2.fromScale(1, 1)
		content.ZIndex = 5
		content.Parent = badge.face
		local row_ = Instance.new("UIListLayout")
		row_.FillDirection = Enum.FillDirection.Horizontal
		row_.HorizontalAlignment = Enum.HorizontalAlignment.Center
		row_.VerticalAlignment = Enum.VerticalAlignment.Center
		row_.Padding = UDim.new(0, 3)
		row_.SortOrder = Enum.SortOrder.LayoutOrder
		row_.Parent = content
		local coin = Icons.image(content, "candyCoin", k.Coin)
		coin.LayoutOrder = 1
		coin.ZIndex = 5
		local mark = Icons.image(content, "candyTick", k.Coin)
		mark.LayoutOrder = 1
		mark.ZIndex = 5
		local word = Candy.words(content, "Word", spec.Text.Badge)
		word.LayoutOrder = 2
		word.AutomaticSize = Enum.AutomaticSize.X
		word.Size = UDim2.fromOffset(0, k.Badge.Y - 8)
		word.TextTruncate = Enum.TextTruncate.None
		word.ZIndex = 5
		cards[id] = {
			slab = slab,
			name = name,
			portrait = portrait,
			badge = badge,
			word = word,
			coin = coin,
			mark = mark,
			rays = rays,
		}
	end

	-- Under the grid: the described kit's blurb at its real height, then its two skills behind their keys.
	-- They sit on a block of the panel's own colour (Pet Simulator 99's coloured side blocks), in white.
	local about = Candy.block(panel.gui, "About", panel.tones)
	about.Position = UDim2.fromOffset(pad - 8, top + gridHeight + k.Gap)
	about.Size = UDim2.fromOffset(width + 16, tallest + k.Lines + k.Skills + 16)
	local inset = Instance.new("UIPadding")
	inset.PaddingLeft = UDim.new(0, 12)
	inset.PaddingRight = UDim.new(0, 12)
	inset.PaddingTop = UDim.new(0, 8)
	inset.Parent = about
	local stack = Instance.new("UIListLayout")
	stack.Padding = UDim.new(0, k.Lines)
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.Parent = about
	local blurb = Candy.words(about, "Blurb", spec.Text.Blurb)
	blurb.LayoutOrder = 1
	blurb.TextWrapped = true
	blurb.TextTruncate = Enum.TextTruncate.None
	blurb.TextYAlignment = Enum.TextYAlignment.Top
	local line = Instance.new("Frame")
	line.Name = "Skills"
	line.BackgroundTransparency = 1
	line.LayoutOrder = 2
	line.Size = UDim2.fromOffset(width - 8, k.Skills)
	line.Parent = about
	local across = Instance.new("UIListLayout")
	across.FillDirection = Enum.FillDirection.Horizontal
	across.VerticalAlignment = Enum.VerticalAlignment.Center
	across.Padding = UDim.new(0, 8)
	across.SortOrder = Enum.SortOrder.LayoutOrder
	across.Parent = line
	local function skill(order: number, letter: string): TextLabel
		local cap = Candy.slab(line, "Key" .. letter, Vector2.new(k.Key, k.Key + 2), "plain", false)
		cap.gui.LayoutOrder = order
		local glyph = Candy.words(cap.face, "Letter", spec.Text.Body)
		glyph.Text = letter
		glyph.Size = UDim2.fromScale(1, 1)
		glyph.ZIndex = 4
		local label = Candy.words(line, "Skill" .. letter, spec.Text.Blurb)
		label.LayoutOrder = order + 1
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.fromOffset(0, k.Skills)
		label.TextTruncate = Enum.TextTruncate.None
		return label
	end
	local mobility = skill(1, "Q")
	local space = Instance.new("Frame")
	space.BackgroundTransparency = 1
	space.LayoutOrder = 3
	space.Size = UDim2.fromOffset(10, 1)
	space.Parent = line
	local attack = skill(4, "E")

	return {
		panel = panel,
		cards = cards,
		coins = coins,
		blurb = blurb,
		about = about,
		mobility = mobility,
		attack = attack,
		blurbHeight = blurbHeight,
		width = width,
		bodyFor = bodyFor,
	}
end

type Settings = { panel: Look.Panel, switches: { [string]: Candy.Toggle } }

local function buildSettings(parent: Instance): Settings
	local s = spec.Settings
	local pad = spec.Panel.Pad
	local top = Look.top()
	local count = #spec.Switches
	local panel = Look.panel(
		parent,
		"Settings",
		"SETTINGS",
		s.Width,
		count * s.Switch.Y + (count - 1) * s.Between,
		"settings",
		Icons.id("strip_settings")
	)
	local switches: { [string]: Candy.Toggle } = {}
	for index, entry in spec.Switches do
		local y = top + (index - 1) * (s.Switch.Y + s.Between)
		-- each switch sits on a block of the panel's colour, its name in white
		local row = Candy.block(panel.gui, "Row_" .. entry.id, panel.tones)
		row.Position = UDim2.fromOffset(pad - 8, y - 3)
		row.Size = UDim2.new(1, -(pad - 8) * 2, 0, s.Switch.Y + 6)
		local label = Candy.words(panel.gui, entry.id, spec.Text.Row)
		label.ZIndex = 3
		label.Text = entry.label
		label.Position = UDim2.fromOffset(pad, y)
		label.Size = UDim2.new(1, -(pad * 2 + s.Switch.X + spec.Gap), 0, s.Switch.Y)
		local toggle = Candy.toggle(panel.gui, "Switch_" .. entry.id, s.Switch)
		toggle.gui.AnchorPoint = Vector2.new(1, 0)
		toggle.gui.Position = UDim2.new(1, -pad, 0, y)
		switches[entry.id] = toggle
	end
	return { panel = panel, switches = switches }
end

---------------------------------------------------------------------------------------------------------------------

function InterimHudController:KnitStart()
	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	local staff = RunService:IsStudio() or player:GetAttribute("HT_Admin") == true
	local menu = Knit.GetController("MenuController") :: any
	local shiftLock = Knit.GetController("ShiftLockController") :: any

	-- THE STATE: which panel is open, the picked card, the kit waiting for a second press, and the foot note.
	local state = {
		open = nil :: string?,
		picked = nil :: string?,
		armed = nil :: string?,
		note = nil :: string?,
		refused = false,
	}
	local function developer(): boolean
		return staff and player:GetAttribute("HT_UiAsPlayer") ~= true
	end

	local hud = Instance.new("ScreenGui")
	hud.Name = "HT_InterimHud"
	hud.ResetOnSpawn = false
	hud.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	hud.DisplayOrder = 6

	local dimGui = Instance.new("ScreenGui")
	dimGui.Name = "HT_InterimDim"
	dimGui.ResetOnSpawn = false
	dimGui.IgnoreGuiInset = true
	dimGui.ScreenInsets = Enum.ScreenInsets.None
	dimGui.DisplayOrder = 5
	dimGui.Enabled = false
	local dim = Instance.new("TextButton")
	dim.Name = "Dim"
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BorderSizePixel = 0
	dim.BackgroundColor3 = colour(tone.Ink)
	dim.BackgroundTransparency = spec.Dim
	dim.Size = UDim2.fromScale(1, 1)
	dim:SetAttribute("UICheckIgnore", true)
	dim.Parent = dimGui

	local afkRemote = if (GameConfig :: any).Round.AfkEnabled then Net.client("AfkToggle") else nil
	local strip = buildStrip(hud, afkRemote ~= nil, function()
		return state.open == nil
	end)
	local kits = buildKits(hud)
	local settings = buildSettings(hud)
	-- round 2's panels (design/ui-style-plan-round2.md), each in its own module; keyed by the name show() takes
	local quests = QuestsPanel.build(hud, spec)
	local codes = CodesPanel.build(hud, spec)
	local shop = ShopPanel.build(hud, spec)
	local extras: { [string]: Look.Panel } =
		{ quests = quests.panel, codes = codes.panel, shop = shop.panel }
	local shopState = Net.client("ShopState")
	if shopState then
		shopState.OnClientEvent:Connect(function(view: any, said: any)
			if typeof(view) == "table" then
				shop.setSaved(view, if typeof(said) == "string" then said else nil)
			end
		end)
	end
	local bar, readouts = self:_speedBar(hud, staff)

	-- One scale for every piece; a panel's is the one that fits it.
	local scales: { { scale: UIScale, panel: Look.Panel? } } = {}
	local function scaleWith(gui: Instance, panel: Look.Panel?)
		local scale = Instance.new("UIScale")
		scale.Parent = gui
		table.insert(scales, { scale = scale, panel = panel })
	end
	scaleWith(strip.gui)
	scaleWith(kits.panel.gui, kits.panel)
	scaleWith(settings.panel.gui, settings.panel)
	for _, panel in extras do
		scaleWith(panel.gui, panel)
	end
	if bar then
		scaleWith(bar)
	end

	---------------------------------------------------------------------------------------------------------------
	-- RENDER: every piece from `state` and the attributes, by the state table in Ui/InterimHud.
	local function render()
		local open = state.open
		dimGui.Enabled = open ~= nil
		kits.panel.gui.Visible = open == "kits"
		settings.panel.gui.Visible = open == "settings"
		for name, panel in extras do
			panel.gui.Visible = open == name
		end
		if bar then
			bar.Visible = open == nil
		end
		for _, readout in readouts do
			readout.Visible = open == nil
		end
		if open then
			for _, hint in strip.hints do
				hint.Visible = false
			end
		end

		-- The strip.
		strip.kits.mark(
			if open == "kits" then tone.Open else nil,
			if open == "kits" then 4 else nil
		)
		strip.settings.mark(
			if open == "settings" then tone.Open else nil,
			if open == "settings" then 4 else nil
		)
		for name, button in { shop = strip.shop, quests = strip.quests, codes = strip.codes } do
			button.mark(if open == name then tone.Open else nil)
		end
		strip.quests.dot(quests.ready())
		if strip.afk and strip.afkHolder then
			local away = player:GetAttribute("HT_AFK") == true
			strip.afk.set(if away then "go" else "menu")
			strip.afkHolder.Visible = player:GetAttribute("HT_InRound") ~= true
		end

		-- The kit panel.
		local dev = developer()
		local worn = player:GetAttribute("HT_Kit")
		local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
		local locked = not dev and player:GetAttribute("HT_InRound") == true
		local described = state.picked or worn
		kits.coins.Text = tostring(player:GetAttribute("HT_Coins") or 0)
		for id, card in kits.cards do
			local sunk = locked and id ~= worn
			local word, job, priced, ticked = "", "plain", false, false
			if id == worn then
				word, job, ticked = "WORN", "go", true
			elseif id == state.armed then
				word, job = "BUY!", "go"
			elseif owned[id] or dev then
				word, job = "WEAR", "menu"
			else
				word, job, priced = tostring(book.Kits[id].price), "money", true
			end
			card.word.Text = word
			card.coin.Visible = priced
			card.mark.Visible = ticked
			card.badge.set(job, sunk)
			card.slab.set("plain", sunk)
			card.slab.mark(
				if id == state.picked then tone.Choice else nil,
				if id == state.picked then 4 else nil
			)
			card.rays.Visible = id == described
			card.portrait.ImageTransparency = if sunk then 0.45 else 0
		end
		local kit = book.Kits[described]
		if kit then
			local height = kits.blurbHeight[described]
			kits.blurb.Text = kit.blurb
			kits.blurb.Size = UDim2.fromOffset(kits.width - 8, height)
			kits.about.Size =
				UDim2.fromOffset(kits.width + 16, height + spec.Kits.Lines + spec.Kits.Skills + 16)
			kits.mobility.Text = kit.mobility.name
			kits.attack.Text = kit.attack.name
			kits.panel.setBody(kits.bodyFor(height))
		end
		local foot = kits.panel.foot
		foot.Text = state.note or (if locked then REFUSALS.inRound else Look.Hint)
		foot.TextColor3 = colour(
			if state.note then (if state.refused then tone.No else tone.Text) else tone.Quiet
		)

		-- The settings panel.
		settings.panel.foot.Text = Look.Hint
		settings.panel.foot.TextColor3 = colour(tone.Quiet)
		for _, entry in spec.Switches do
			settings.switches[entry.id].set(menu:GetSetting(entry.id) ~= false)
		end
	end

	---------------------------------------------------------------------------------------------------------------
	-- ACTIONS: each changes `state` or asks the server, then renders.
	local function note(text: string?, refused: boolean?)
		state.note, state.refused = text, refused == true
	end
	local function show(name: string?)
		state.open = if state.open == name then nil else name
		state.picked, state.armed = nil, nil
		note(nil)
		render()
		local opened = if state.open == "kits"
			then kits.panel
			elseif state.open == "settings" then settings.panel
			elseif state.open then extras[state.open]
			else nil
		if state.open == "quests" then
			quests.ask() -- the board may have moved on since it was last sent
		elseif state.open == "codes" then
			codes.clear()
		elseif state.open == "shop" then
			shop.tab("coins")
		end
		for _, entry in scales do
			if opened and entry.panel == opened then
				Candy.pop(entry.scale, entry.scale.Scale) -- springs in from a little smaller
			end
		end
		if shiftLock.FreeMouse then
			shiftLock:FreeMouse(state.open ~= nil) -- in shift lock the mouse must come free to press anything
		end
	end

	-- the emote key with nothing on the wheel opens the Shop on Emotes (EmoteController)
	self.OpenShop = function(_self: any, tab: string)
		if state.open ~= "shop" then
			show("shop")
		end
		shop.tab(tab)
	end

	local buy = Net.client("AbilityBuy")
	local equip = Net.client("AbilityEquip")
	local result = Net.client("AbilityResult")
	local classSelect = if staff then Net.client("ClassSelect") else nil
	local function pressKit(id: string)
		local worn = player:GetAttribute("HT_Kit")
		local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
		local second = state.armed == id
		state.picked, state.armed = id, nil
		note(nil)
		if id == worn then
			render() -- already worn: picking it only describes it
			return
		elseif developer() and classSelect then
			classSelect:FireServer(id)
		elseif player:GetAttribute("HT_InRound") == true then
			note(REFUSALS.inRound, true)
		elseif owned[id] then
			if equip then
				equip:FireServer(id)
			end
		elseif second then
			if buy then
				buy:FireServer(id)
			end
		else
			state.armed = id
			local kit = book.Kits[id]
			note(`Press again to buy {kit.name} for {kit.price} Coins.`)
		end
		render()
	end

	for id, card in kits.cards do
		(card.slab.gui :: TextButton).Activated:Connect(function()
			pressKit(id)
		end)
	end
	for id, switch in settings.switches do
		switch.gui.Activated:Connect(function()
			local remote = Net.client("SettingSet")
			if remote then
				remote:FireServer(id, menu:GetSetting(id) == false) -- drawn when the saved copy comes back
			end
		end)
	end
	(strip.kits.gui :: TextButton).Activated:Connect(function()
		show("kits")
	end);
	(strip.settings.gui :: TextButton).Activated:Connect(function()
		show("settings")
	end)
	for name, button in { shop = strip.shop, quests = strip.quests, codes = strip.codes } do
		button.gui.Activated:Connect(function()
			show(name)
		end)
	end
	for _, panel in extras do
		panel.close.Activated:Connect(function()
			show(nil)
		end)
	end
	(quests :: any).onChanged(render)
	quests.ask()
	if strip.afk and afkRemote then
		(strip.afk.gui :: TextButton).Activated:Connect(function()
			afkRemote:FireServer() -- no arguments, ever: the server flips it and limits how often
		end)
	end
	dim.Activated:Connect(function()
		show(nil)
	end)
	kits.panel.close.Activated:Connect(function()
		show(nil)
	end)
	settings.panel.close.Activated:Connect(function()
		show(nil)
	end)
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if input.KeyCode == Enum.KeyCode.Escape and state.open then
			show(nil)
		elseif input.KeyCode == (Enum.KeyCode :: any)[spec.KitsKey] and not processed then
			show("kits")
		end
	end)

	-- What the server says back.
	if result then
		result.OnClientEvent:Connect(function(action: any, _id: any, reason: any)
			if reason == "ok" then
				note(if action == "buy" then "Bought. Press it to wear it." else nil)
			else
				note(REFUSALS[reason] or "The server said no.", true)
			end
			render()
		end)
	end
	menu.SettingChanged:Connect(render)
	player:GetAttributeChangedSignal("HT_Kit"):Connect(function()
		if state.open == "kits" then
			show(nil) -- wearing a kit ends the visit
		else
			render()
		end
	end)
	player:GetAttributeChangedSignal("HT_InRound"):Connect(function()
		state.armed = nil -- a round starting or ending drops a half-made purchase and its line
		note(nil)
		render()
	end)
	for _, attribute in { "HT_OwnedKits", "HT_Coins", "HT_AFK", "HT_UiAsPlayer" } do
		player:GetAttributeChangedSignal(attribute):Connect(render)
	end

	local function rescale()
		local view = hud.AbsoluteSize
		local base = Look.scaleFor(view)
		for _, entry in scales do
			if entry.panel then
				local fit = Look.fitScale(view, entry.panel.tallest)
				entry.scale.Scale = fit
				entry.panel.place(fit)
			else
				entry.scale.Scale = base
			end
		end
	end
	hud:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)
	dimGui.Parent = playerGui
	hud.Parent = playerGui
	rescale()
	render()
end

-- THE SPEED BAR, by its rows in the state table: the track, the fill (blue while a dash's boost has you past running
-- speed), the notch at the running speed (dark over the fill, stone over the empty track), and the ivory tick of the
-- real speed with a dark edge, kept inside the bar. (It drew the gear shift's meter until 2026-12-06; there is no
-- meter now, so the fill follows the real speed: design/run-and-keys-plan.md.) Over it, the developer's readouts. Returns the bar (nil when switched off in
-- Config/CombatConfig.Placeholders) and the readouts that live outside it, so an open panel can hide them.
function InterimHudController:_speedBar(
	parent: Instance,
	developer: boolean
): (Frame?, { GuiObject })
	local switches: any = CombatConfig.Placeholders
	if not switches.MeterBar then
		return nil, {}
	end
	local hud = (Knit.GetController("MovementController") :: any).Hud
	local moves = (Knit.GetController("MoveController") :: any).State
	local movement: any = CombatConfig.Movement
	local b = spec.Bar
	local top = math.max(movement.MaxSpeed, 1)
	local floorAt = math.clamp(movement.RunSpeed / top, 0, 1)

	local track = Instance.new("Frame")
	track.Name = "SpeedBar"
	track.AnchorPoint = Vector2.new(0.5, 1)
	track.Position = UDim2.fromScale(0.5, b.Y)
	track.Size = UDim2.fromOffset(b.Width, b.Height)
	track.BackgroundColor3 = colour(tone.BarTrack)
	track.BorderSizePixel = 0
	track.Parent = parent
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0, math.floor(b.Height / 2)) -- round ends, the candy family's
	round.Parent = track
	local trackEdge = Instance.new("UIStroke")
	trackEdge.Thickness = spec.Stroke
	trackEdge.Color = colour(tone.Ink)
	trackEdge.Parent = track

	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.BorderSizePixel = 0
	fill.Size = UDim2.fromScale(0, 1)
	fill.Parent = track
	round:Clone().Parent = fill

	local notch = Instance.new("Frame")
	notch.Name = "Notch"
	notch.BorderSizePixel = 0
	notch.AnchorPoint = Vector2.new(0.5, 0)
	notch.Position = UDim2.fromScale(floorAt, 0)
	notch.Size = UDim2.new(0, b.Notch, 1, 0)
	notch.ZIndex = 2
	notch.Parent = track

	local tick = Instance.new("Frame")
	tick.Name = "Tick"
	tick.BorderSizePixel = 0
	tick.BackgroundColor3 = colour(tone.BarTick)
	tick.AnchorPoint = Vector2.new(0, 0.5)
	tick.Position = UDim2.fromScale(0, 0.5)
	tick.Size = UDim2.fromOffset(b.Tick.X, b.Tick.Y)
	tick.ZIndex = 3
	tick.Parent = track
	local tickEdge = Instance.new("UIStroke")
	tickEdge.Thickness = 1
	tickEdge.Color = colour(tone.Ink)
	tickEdge.Parent = tick

	local function readout(holder: Instance, name: string): TextLabel
		local label = Candy.words(holder, name, spec.Text.Body)
		label.TextTruncate = Enum.TextTruncate.None
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Visible = developer
		label:SetAttribute("UICheckIgnore", true)
		return label
	end
	local numbers = readout(track, "MeterNumbers")
	numbers.AnchorPoint = Vector2.new(0.5, 1)
	numbers.Position = UDim2.new(0.5, 0, 0, -10)
	numbers.Size = UDim2.fromOffset(b.Width + 160, 18)

	local lastSpeed = -1
	RunService.RenderStepped:Connect(function()
		local speed = math.floor((hud.speed or 0) + 0.5)
		if speed == lastSpeed then
			return
		end
		lastSpeed = speed
		local run = math.floor(movement.RunSpeed + 0.5)
		local filled = math.clamp(speed / top, 0, 1)
		fill.Size = UDim2.fromScale(filled, 1)
		fill.BackgroundColor3 = colour(if speed > run then tone.BarFull else tone.BarFill)
		notch.BackgroundColor3 = colour(if filled > floorAt then tone.Ink else tone.BarFill)
		notch.Position = UDim2.fromScale(math.clamp(run / top, 0, 1), 0)
		local at = filled
		tick.AnchorPoint = Vector2.new(at, 0.5)
		tick.Position = UDim2.fromScale(at, 0.5)
		if developer then
			numbers.Text = `SPEED {speed}   running {run}`
		end
	end)

	if not (switches.MoveState and developer) then
		return track, {}
	end
	-- The move line (blocking, your airtime, the last block, counter or miss) and, on the right edge,
	-- BLOODLUST toward each fighter with "G!" while a finisher is open on them.
	local status = readout(track, "MoveState")
	status.AnchorPoint = Vector2.new(0.5, 1)
	status.Position = UDim2.new(0.5, 0, 0, -30)
	status.Size = UDim2.fromOffset(b.Width + 160, 18)
	local lust = readout(parent, "Bloodlust")
	lust.AnchorPoint = Vector2.new(1, 0.5)
	lust.Position = UDim2.new(1, -spec.Edge, 0.42, 0)
	lust.Size = UDim2.fromOffset(190, 150)
	lust.TextXAlignment = Enum.TextXAlignment.Right
	-- On a phone the Bloodlust box hides while Roblox's chat is open (design/hud-area1-plan.md section 7): the
	-- opened chat and the round HUD take that room. Checked twice a second.
	task.spawn(function()
		while lust.Parent do
			local view = workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize
				or Vector2.zero
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			local ok, chatOpen = pcall(StarterGui.GetCore, StarterGui, "ChatActive")
			lust.Visible = not (RoundHud.isPhone(view.X, view.Y, touch) and ok and chatOpen == true)
			task.wait(0.5)
		end
	end)

	local lastStatus, lastLust = "", ""
	RunService.RenderStepped:Connect(function()
		local text = ""
		if moves.note ~= "" then
			text = moves.note
		elseif moves.blocking then
			text = "BLOCKING   (M1 = counter)"
		elseif moves.selfAir then
			text = "YOUR JUMP   (M1 = slam)"
		end
		if text ~= lastStatus then
			lastStatus = text
			status.Text = text
		end
		local lines = {}
		for _, entry in moves.bloodlust do
			if entry.target and entry.target.Parent then
				table.insert(
					lines,
					`{entry.target.Name}  {entry.value}{if entry.open > 0 then "  G!" else ""}`
				)
			end
		end
		local all = if #lines > 0 then "BLOODLUST\n" .. table.concat(lines, "\n") else ""
		if all ~= lastLust then
			lastLust = all
			lust.Text = all
		end
	end)
	return track, { lust }
end

return InterimHudController
