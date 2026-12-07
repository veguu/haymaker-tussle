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
local TextService = game:GetService("TextService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local Net = require(ReplicatedStorage.Shared.Net)
local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Typography = require(ReplicatedStorage.Shared.Typography)
local Icons = require(script.Parent.Parent.Ui.Icons)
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

--- The height of `text` as body text wrapped at `width` units; two lines if it cannot be measured.
local function measure(text: string, width: number): number
	local params = Instance.new("GetTextBoundsParams")
	params.Text = text
	params.Font = Typography.face(Enum.FontWeight.SemiBold)
	params.Size = math.max(spec.Text.Body, Tokens.textFloor)
	params.Width = width
	local ok, bounds = pcall(TextService.GetTextBoundsAsync, TextService, params)
	return if ok then math.ceil(bounds.Y) else spec.Text.Body * 2 + 4
end

---------------------------------------------------------------------------------------------------------------------
-- BUILDERS: each makes one piece and hands back what render needs. None of them decides a state.

type Strip = {
	gui: Frame,
	kits: Look.Plate,
	settings: Look.Plate,
	afk: Look.Plate?,
	afkIcon: ImageLabel?,
	hints: { GuiObject },
}

local function buildStrip(parent: Instance, withAfk: boolean, canHint: () -> boolean): Strip
	local size = spec.Strip.Button
	local gui = Instance.new("Frame")
	gui.Name = "Strip"
	gui.BackgroundTransparency = 1
	gui.AnchorPoint = Vector2.new(0, 0.5)
	gui.Position = UDim2.new(0, spec.Edge, spec.Strip.Height, 0)
	gui.Size = UDim2.fromOffset(size, size * 3 + spec.Gap * 2)
	gui.ZIndex = 6 -- above the dim
	gui.Parent = parent
	local column = Instance.new("UIListLayout")
	column.Padding = UDim.new(0, spec.Gap)
	column.SortOrder = Enum.SortOrder.LayoutOrder
	column.Parent = gui

	local hints: { GuiObject } = {}
	local function button(order: number, name: string, words: string): Look.Plate
		local plate = Look.plate(gui, name, "TextButton", Vector2.new(size, size), Tokens.radius.m)
		plate.gui.LayoutOrder = order
		-- The hint: a plate like the button's, beside it, shown under the pointer while no panel is open.
		local hint = Look.plate(plate.gui, "Hint", "Frame", Vector2.new(0, 32), Tokens.radius.s)
		hint.gui.Active = false
		hint.gui.AnchorPoint = Vector2.new(0, 0.5)
		hint.gui.Position = UDim2.new(1, spec.Gap, 0.5, 0)
		hint.gui.AutomaticSize = Enum.AutomaticSize.X
		hint.gui.Visible = false
		hint.gui:SetAttribute("UICheckIgnore", true)
		local inset = Instance.new("UIPadding")
		inset.PaddingLeft = UDim.new(0, 10)
		inset.PaddingRight = UDim.new(0, 10)
		inset.Parent = hint.gui
		local label = Look.text(hint.gui, "Words", spec.Text.Body, tone.Text)
		label.Text = words
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.fromScale(0, 1)
		label.TextTruncate = Enum.TextTruncate.None
		table.insert(hints, hint.gui)
		plate.gui.MouseEnter:Connect(function()
			hint.gui.Visible = canHint()
		end)
		plate.gui.MouseLeave:Connect(function()
			hint.gui.Visible = false
		end)
		return plate
	end
	local function icon(plate: Look.Plate, name: string): ImageLabel
		local image = Icons.image(plate.gui, name, spec.Strip.Icon)
		image.ImageColor3 = colour(tone.Text) -- white line art
		return image
	end

	local kits = button(1, "Kits", `Kits ({spec.KitsKey})`)
	Look.cardsMark(kits.gui, spec.Strip.Mark)
	local settings = button(2, "Settings", "Settings")
	icon(settings, "toolSettings")
	local afk, afkIcon = nil, nil
	if withAfk then
		afk = button(3, "Afk", "AFK: sit out the next rounds")
		afkIcon = icon(afk :: Look.Plate, "toolAfk")
	end
	return {
		gui = gui,
		kits = kits,
		settings = settings,
		afk = afk,
		afkIcon = afkIcon,
		hints = hints,
	}
end

type Card = { plate: Look.Plate, name: TextLabel, value: TextLabel, ring: Frame, ringEdge: UIStroke }
type Kits = {
	panel: Look.Panel,
	cards: { [string]: Card },
	coins: TextLabel,
	blurb: TextLabel,
	mobility: TextLabel,
	attack: TextLabel,
	blurbHeight: { [string]: number },
	width: number,
	bodyFor: (blurb: number) -> number,
}

local function buildKits(parent: Instance): Kits
	local k = spec.Kits
	local pad, band = spec.Panel.Pad, spec.Panel.Band
	local rows = math.ceil(#book.Order / k.Columns)
	local width = k.Columns * k.Card.X + (k.Columns - 1) * spec.Gap
	local gridHeight = rows * k.Card.Y + (rows - 1) * spec.Gap
	local function bodyFor(blurb: number): number
		return gridHeight + spec.Gap + blurb + k.Lines + k.Skills
	end

	local blurbHeight: { [string]: number } = {}
	local tallest = 0
	for _, id in book.Order do
		blurbHeight[id] = measure(book.Kits[id].blurb, width)
		tallest = math.max(tallest, blurbHeight[id])
	end

	local panel = Look.panel(parent, "Kits", "KITS", width + pad * 2, bodyFor(tallest))

	-- Coins at the right of the title band: the ring, then the count.
	local purse = Instance.new("UIListLayout")
	purse.FillDirection = Enum.FillDirection.Horizontal
	purse.HorizontalAlignment = Enum.HorizontalAlignment.Right
	purse.VerticalAlignment = Enum.VerticalAlignment.Center
	purse.Padding = UDim.new(0, 7)
	purse.SortOrder = Enum.SortOrder.LayoutOrder
	purse.Parent = panel.readout
	local headRing = Look.ring(panel.readout, 14, UDim2.new())
	headRing.LayoutOrder = 1
	local coins = Look.text(panel.readout, "Coins", spec.Text.Name, tone.Text)
	coins.LayoutOrder = 2
	coins.AutomaticSize = Enum.AutomaticSize.X
	coins.Size = UDim2.fromOffset(0, 22)
	coins.TextTruncate = Enum.TextTruncate.None

	local cards: { [string]: Card } = {}
	for index, id in book.Order do
		local col, row = (index - 1) % k.Columns, (index - 1) // k.Columns
		local plate = Look.plate(panel.gui, "Kit" .. id, "TextButton", k.Card, Tokens.radius.m)
		plate.gui.Position =
			UDim2.fromOffset(pad + col * (k.Card.X + spec.Gap), band + row * (k.Card.Y + spec.Gap))
		local name = Look.text(plate.gui, "Name", spec.Text.Name, tone.Text)
		name.Text = book.Kits[id].name
		name.Position = UDim2.fromOffset(12, 8)
		name.Size = UDim2.new(1, -24, 0, 20)
		local ring, ringEdge = Look.ring(plate.gui, k.Ring, UDim2.fromOffset(18, 38))
		local value = Look.text(plate.gui, "Value", spec.Text.Body, tone.Quiet)
		value.Position = UDim2.fromOffset(12, 29)
		value.Size = UDim2.new(1, -36, 0, 18)
		cards[id] = { plate = plate, name = name, value = value, ring = ring, ringEdge = ringEdge }
	end

	-- Under the grid: the described kit's blurb at its real height, then its two skills behind their keys.
	local about = Instance.new("Frame")
	about.Name = "About"
	about.BackgroundTransparency = 1
	about.Position = UDim2.fromOffset(pad, band + gridHeight + spec.Gap)
	about.Size = UDim2.fromOffset(width, tallest + k.Lines + k.Skills)
	about.Parent = panel.gui
	local stack = Instance.new("UIListLayout")
	stack.Padding = UDim.new(0, k.Lines)
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.Parent = about
	local blurb = Look.text(about, "Blurb", spec.Text.Body, tone.Text, Enum.FontWeight.SemiBold)
	blurb.LayoutOrder = 1
	blurb.TextWrapped = true
	blurb.TextTruncate = Enum.TextTruncate.None
	blurb.TextYAlignment = Enum.TextYAlignment.Top
	local line = Instance.new("Frame")
	line.Name = "Skills"
	line.BackgroundTransparency = 1
	line.LayoutOrder = 2
	line.Size = UDim2.fromOffset(width, k.Skills)
	line.Parent = about
	local across = Instance.new("UIListLayout")
	across.FillDirection = Enum.FillDirection.Horizontal
	across.VerticalAlignment = Enum.VerticalAlignment.Center
	across.Padding = UDim.new(0, 8)
	across.SortOrder = Enum.SortOrder.LayoutOrder
	across.Parent = line
	local function skill(order: number, letter: string): TextLabel
		Look.keyCap(line, letter, k.Key).LayoutOrder = order
		local label = Look.text(line, "Skill" .. letter, spec.Text.Body, tone.Text)
		label.LayoutOrder = order + 1
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.fromOffset(0, k.Skills)
		label.TextTruncate = Enum.TextTruncate.None
		return label
	end
	local mobility = skill(1, "T")
	local space = Instance.new("Frame")
	space.BackgroundTransparency = 1
	space.LayoutOrder = 3
	space.Size = UDim2.fromOffset(10, 1)
	space.Parent = line
	local attack = skill(4, "R")

	return {
		panel = panel,
		cards = cards,
		coins = coins,
		blurb = blurb,
		mobility = mobility,
		attack = attack,
		blurbHeight = blurbHeight,
		width = width,
		bodyFor = bodyFor,
	}
end

type Switch = { plate: Look.Plate, word: TextLabel }
type Settings = { panel: Look.Panel, switches: { [string]: Switch } }

local function buildSettings(parent: Instance): Settings
	local s = spec.Settings
	local pad, band = spec.Panel.Pad, spec.Panel.Band
	local count = #spec.Switches
	local panel = Look.panel(
		parent,
		"Settings",
		"SETTINGS",
		s.Width,
		count * s.Switch.Y + (count - 1) * s.Between
	)
	local switches: { [string]: Switch } = {}
	for index, entry in spec.Switches do
		local y = band + (index - 1) * (s.Switch.Y + s.Between)
		local label = Look.text(panel.gui, entry.id, spec.Text.Name, tone.Text)
		label.Text = entry.label
		label.Position = UDim2.fromOffset(pad, y)
		label.Size = UDim2.new(1, -(pad * 2 + s.Switch.X + spec.Gap), 0, s.Switch.Y)
		local plate =
			Look.plate(panel.gui, "Switch_" .. entry.id, "TextButton", s.Switch, Tokens.radius.m)
		plate.gui.AnchorPoint = Vector2.new(1, 0)
		plate.gui.Position = UDim2.new(1, -pad, 0, y)
		local word = Look.text(plate.gui, "Word", spec.Text.Name, tone.Ink, Enum.FontWeight.Heavy)
		word.Size = UDim2.fromScale(1, 1)
		word.TextXAlignment = Enum.TextXAlignment.Center
		switches[entry.id] = { plate = plate, word = word }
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
		strip.kits.set(tone.Plate, if open == "kits" then tone.Picked else nil)
		strip.settings.set(tone.Plate, if open == "settings" then tone.Picked else nil)
		if strip.afk and strip.afkIcon then
			local away = player:GetAttribute("HT_AFK") == true
			strip.afk.set(if away then tone.On else tone.Plate, if away then tone.On else nil)
			strip.afkIcon.ImageColor3 = colour(if away then tone.Ink else tone.Text)
			strip.afk.gui.Visible = player:GetAttribute("HT_InRound") ~= true
		end

		-- The kit panel.
		local dev = developer()
		local worn = player:GetAttribute("HT_Kit")
		local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
		local locked = not dev and player:GetAttribute("HT_InRound") == true
		kits.coins.Text = tostring(player:GetAttribute("HT_Coins") or 0)
		for id, card in kits.cards do
			local sunk = locked and id ~= worn
			local word, wordTone, priced = "", tone.Text, false
			if id == worn then
				word, wordTone, priced = "WORN", tone.On, false
			elseif id == state.armed then
				word, wordTone, priced = "PRESS AGAIN", tone.Text, false
			elseif owned[id] or dev then
				word, wordTone, priced = "OWNED", tone.Quiet, false
			else
				word, wordTone, priced = tostring(book.Kits[id].price), tone.Text, true
			end
			if sunk then
				wordTone = tone.Locked
			end
			card.value.Text = word
			card.value.TextColor3 = colour(wordTone)
			card.value.Position = UDim2.fromOffset(if priced then 30 else 12, 29)
			card.ring.Visible = priced
			card.ringEdge.Color = colour(if sunk then tone.Locked else tone.Text)
			card.name.TextColor3 = colour(if sunk then tone.Locked else tone.Text)
			local outline = if id == worn
				then tone.On
				elseif id == state.picked then tone.Picked
				else nil
			card.plate.set(if sunk then tone.Panel else tone.Plate, outline)
		end
		local described = state.picked or worn
		local kit = book.Kits[described]
		if kit then
			local height = kits.blurbHeight[described]
			kits.blurb.Text = kit.blurb
			kits.blurb.Size = UDim2.fromOffset(kits.width, height)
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
		for _, entry in spec.Switches do
			local switch = settings.switches[entry.id]
			local on = menu:GetSetting(entry.id) ~= false
			switch.word.Text = if on then "ON" else "OFF"
			switch.word.TextColor3 = colour(if on then tone.Ink else tone.Quiet)
			switch.plate.set(if on then tone.On else tone.Off, if on then tone.On else nil)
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
		if shiftLock.FreeMouse then
			shiftLock:FreeMouse(state.open ~= nil) -- in shift lock the mouse must come free to press anything
		end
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
		(card.plate.gui :: TextButton).Activated:Connect(function()
			pressKit(id)
		end)
	end
	for id, switch in settings.switches do
		(switch.plate.gui :: TextButton).Activated:Connect(function()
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
	if strip.afk and afkRemote then
		(strip.afk.gui :: TextButton).Activated:Connect(function()
			afkRemote:FireServer() -- no arguments, ever: the server flips it and limits how often
		end)
	end
	dim.Activated:Connect(function()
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

-- THE SPEED BAR, by its rows in the state table: the track, the fill (blue at a full meter), the notch where the
-- meter stops draining (dark over the fill, stone over the empty track), and the ivory tick of the real speed with a
-- dark edge, kept inside the bar. Over it, the developer's readouts. Returns the bar (nil when switched off in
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
	local meter = CombatConfig.Meter
	local b = spec.Bar
	local top = math.max(meter.MaxSpeed, 1)
	local floorAt = meter.DrainAboveSpeed / top

	local track = Instance.new("Frame")
	track.Name = "SpeedBar"
	track.AnchorPoint = Vector2.new(0.5, 1)
	track.Position = UDim2.fromScale(0.5, b.Y)
	track.Size = UDim2.fromOffset(b.Width, b.Height)
	track.BackgroundColor3 = colour(tone.Panel)
	track.BorderSizePixel = 0
	track.Parent = parent
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0, 3)
	round.Parent = track
	local trackEdge = Instance.new("UIStroke")
	trackEdge.Thickness = spec.Stroke
	trackEdge.Color = colour(tone.Line)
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
	tick.BackgroundColor3 = colour(tone.Text)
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
		local label = Look.text(holder, name, spec.Text.Body, tone.Text)
		label.TextStrokeTransparency = 0.3
		label.TextStrokeColor3 = colour(tone.Ink)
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

	local lastSet, lastSpeed = -1, -1
	RunService.RenderStepped:Connect(function()
		local level = hud.meter or 0
		local set =
			math.floor(meter.MinSpeed + (meter.MaxSpeed - meter.MinSpeed) * level / meter.Max + 0.5)
		local speed = math.floor((hud.speed or 0) + 0.5)
		if set == lastSet and speed == lastSpeed then
			return
		end
		lastSet, lastSpeed = set, speed
		local filled = math.clamp(set / top, 0, 1)
		fill.Size = UDim2.fromScale(filled, 1)
		fill.BackgroundColor3 = colour(if level >= meter.Max then tone.Full else tone.Quiet)
		notch.BackgroundColor3 = colour(if filled > floorAt then tone.Ink else tone.Quiet)
		local at = math.clamp(speed / top, 0, 1)
		tick.AnchorPoint = Vector2.new(at, 0.5)
		tick.Position = UDim2.fromScale(at, 0.5)
		if developer then
			numbers.Text = `METER {math.floor(level + 0.5)}   set {set}   speed {speed}`
		end
	end)

	if not (switches.MoveState and developer) then
		return track, {}
	end
	-- The move line (charging, blocking, your airtime, the last block, counter or miss) and, on the right edge,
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

	local lastStatus, lastLust = "", ""
	RunService.RenderStepped:Connect(function()
		local text = ""
		if moves.note ~= "" then
			text = moves.note
		elseif moves.blocking then
			text = "BLOCKING   (M1 = counter)"
		elseif moves.charging and next(moves.charges) ~= nil then
			local parts = {}
			for _, key in { "M1", "Q", "Space" } do
				local share = moves.charges[key]
				if share then
					table.insert(parts, `{key} {math.floor(share * 100 + 0.5)}%`)
				end
			end
			text = `CHARGING {moves.charging}   {table.concat(parts, "   ")}`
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
