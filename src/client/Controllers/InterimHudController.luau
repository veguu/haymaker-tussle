--!strict
-- InterimHudController - the INTERIM controls (spicycaik, 2026-12-06: "add back some decent looking ui so that i can
-- control stuff ... remove the previous placeholder ui especially the class switch thing that blocks the screen").
-- The old UI was removed on 2026-12-04 and the new HUD is not built yet. This replaces the two placeholders
-- (ReworkPlaceholderController, AfkPlaceholderController) with two ScreenGuis: "HT_InterimHud" (everything) and
-- "HT_InterimDim" (the dark behind an open panel, on its own so it covers the whole screen, top bar included).
--
--   the strip      three small buttons on the left edge: KITS, SETTINGS, AFK. Nothing else shows until one is pressed.
--   the kit panel  the kits of Config/Abilities as cards (K opens it). A player wears an owned kit or buys one with
--                  a second press, between rounds (AbilityEquip, AbilityBuy). In Studio, and for the place's admins,
--                  a press wears any kit at once, even mid-round (ClassSelect). The server checks all of it.
--   settings       the saved switches (SettingSet), read back through MenuController.
--   AFK            sit out the next rounds (AfkToggle); hidden in a round, where the server refuses it.
--   the speed bar  where it was. The developer's lines (meter numbers, move state, Bloodlust) are for Studio and
--                  admins only.
--
-- Every state each piece can be in, and how it looks, is the table at the top of Ui/InterimHud: this file only
-- decides which state a piece is in and asks the server. No rule lives here.
-- A developer who sets the local attribute HT_UiAsPlayer sees the kit panel as a player does (prices, the second
-- press to buy, kits locked in a round), to check those states in Studio. Delete both files when the new HUD has these.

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
local InterimHud = require(script.Parent.Parent.Ui.InterimHud)

local spec = InterimHud.Spec
local tone = InterimHud.Tone
local colour = InterimHud.colour
local book: any = Abilities

-- Why the server said no (AbilityResult's reasons), in words.
local REASONS: { [string]: string } = {
	coins = "Not enough Coins.",
	inRound = "Kits change between rounds.",
	loading = "Still loading, try again.",
	busy = "Try again in a moment.",
	notOwned = "You don't own that kit.",
}

local InterimHudController = Knit.CreateController({
	Name = "InterimHudController",
})

--- How tall `text` is in body text wrapped at `width` units (two lines if it can't be measured).
local function textHeight(text: string, width: number): number
	local params = Instance.new("GetTextBoundsParams")
	params.Text = text
	params.Font = Typography.face(Enum.FontWeight.SemiBold)
	params.Size = math.max(spec.Text.Body, Tokens.textFloor)
	params.Width = width
	local ok, bounds = pcall(function()
		return TextService:GetTextBoundsAsync(params)
	end)
	return if ok then math.ceil(bounds.Y) else spec.Text.Body * 2 + 4
end

function InterimHudController:KnitStart()
	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	local staff = RunService:IsStudio() or player:GetAttribute("HT_Admin") == true
	local function developer(): boolean
		return staff and player:GetAttribute("HT_UiAsPlayer") ~= true
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_InterimHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 6

	-- The dark behind an open panel, in its own gui with no insets so it reaches every edge. A press on it closes.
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
	dim.BackgroundColor3 = colour(tone.Dim)
	dim.BackgroundTransparency = spec.Dim
	dim.Size = UDim2.fromScale(1, 1)
	dim:SetAttribute("UICheckIgnore", true) -- the whole screen on purpose
	dim.Parent = dimGui

	-- EVERY piece goes through one of these: the screen's scale, or for a panel the scale that fits it.
	type Scaled = { scale: UIScale, panel: InterimHud.Panel? }
	local scales: { Scaled } = {}
	local function scaled(piece: Instance, panel: InterimHud.Panel?)
		local scale = Instance.new("UIScale")
		scale.Parent = piece
		table.insert(scales, { scale = scale, panel = panel })
	end

	local bar, readouts = self:_speedBar(gui, staff)
	if bar then
		scaled(bar)
	end
	local open: string? = nil
	local panels: { [string]: InterimHud.Panel } = {}
	local hints: { GuiObject } = {}
	local redrawStrip: () -> () = function() end
	local function show(name: string?)
		open = if open == name then nil else name
		for id, panel in panels do
			panel.face.Visible = id == open
		end
		for _, hint in hints do
			hint.Visible = false
		end
		dimGui.Enabled = open ~= nil
		if bar then
			bar.Visible = open == nil
		end
		for _, readout in readouts do
			readout.Visible = open == nil
		end
		redrawStrip()
		-- In shift lock the mouse is held at the centre: a panel needs it back while it shows.
		local shiftLock = Knit.GetController("ShiftLockController") :: any
		if shiftLock.FreeMouse then
			shiftLock:FreeMouse(open ~= nil)
		end
	end
	dim.Activated:Connect(function()
		show(nil)
	end)

	---------------------------------------------------------------------------------------------------------------
	-- THE STRIP
	local side = spec.Strip.Button
	local strip = Instance.new("Frame")
	strip.Name = "Strip"
	strip.BackgroundTransparency = 1
	strip.AnchorPoint = Vector2.new(0, 0.5)
	strip.Position = UDim2.new(0, spec.Edge, spec.Strip.Height, 0)
	strip.Size = UDim2.fromOffset(side, side * 3 + spec.Gap * 2)
	strip.ZIndex = 6
	strip.Parent = gui
	scaled(strip)
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, spec.Gap)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = strip

	-- A strip button, and beside it (only while no panel is open) what it is, on a plate of its own.
	local function stripButton(order: number, name: string, tip: string): InterimHud.Plate
		local plate = InterimHud.plate(
			strip,
			name,
			"TextButton",
			Vector2.new(side, side),
			tone.Plate,
			Tokens.radius.m
		)
		local face = plate.face :: TextButton
		face.LayoutOrder = order
		local hint =
			InterimHud.plate(face, "Hint", "Frame", Vector2.new(0, 32), tone.Plate, Tokens.radius.s)
		local tag = hint.face
		tag.Active = false
		tag.AnchorPoint = Vector2.new(0, 0.5)
		tag.Position = UDim2.new(1, spec.Gap, 0.5, 0)
		tag.AutomaticSize = Enum.AutomaticSize.X
		tag.Visible = false
		tag:SetAttribute("UICheckIgnore", true) -- only ever shown under the pointer
		table.insert(hints, tag)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, 10)
		pad.PaddingRight = UDim.new(0, 10)
		pad.Parent = tag
		local words = InterimHud.label(tag, "Text", tip, spec.Text.Body, tone.Text)
		words.AutomaticSize = Enum.AutomaticSize.X
		words.Size = UDim2.fromScale(0, 1)
		words.TextTruncate = Enum.TextTruncate.None
		face.MouseEnter:Connect(function()
			tag.Visible = open == nil
		end)
		face.MouseLeave:Connect(function()
			tag.Visible = false
		end)
		return plate
	end

	local function lineIcon(face: GuiObject, name: string): ImageLabel
		local image = Icons.image(face, name, spec.Strip.Icon)
		image.ImageColor3 = colour(tone.Text) -- white line art, tinted
		return image
	end

	local kitsPlate = stripButton(1, "Kits", `Kits ({spec.KitsKey})`)
	InterimHud.cardsMark(kitsPlate.face, 22)
	local settingsPlate = stripButton(2, "Settings", "Settings")
	lineIcon(settingsPlate.face, "toolSettings");
	(kitsPlate.face :: TextButton).Activated:Connect(function()
		show("kits")
	end);
	(settingsPlate.face :: TextButton).Activated:Connect(function()
		show("settings")
	end)

	local afkRemote = if (GameConfig :: any).Round.AfkEnabled then Net.client("AfkToggle") else nil
	local afkPlate: InterimHud.Plate? = nil
	local afkIcon: ImageLabel? = nil
	if afkRemote then
		local plate = stripButton(3, "Afk", "AFK: sit out the next rounds")
		afkPlate = plate
		afkIcon = lineIcon(plate.face, "toolAfk");
		(plate.face :: TextButton).Activated:Connect(function()
			afkRemote:FireServer() -- no arguments, ever: the server flips it and limits how often
		end)
	end

	-- The strip's states: a panel's button is outlined while its panel is open; AFK is yellow while it is on.
	redrawStrip = function()
		kitsPlate.paint(tone.Plate, if open == "kits" then tone.Chosen else nil)
		settingsPlate.paint(tone.Plate, if open == "settings" then tone.Chosen else nil)
		if afkPlate and afkIcon then
			local on = player:GetAttribute("HT_AFK") == true
			if on then
				afkPlate.paint(tone.On, tone.On)
			else
				afkPlate.paint(tone.Plate, nil)
			end
			afkIcon.ImageColor3 = colour(if on then tone.OnText else tone.Text)
			afkPlate.face.Visible = player:GetAttribute("HT_InRound") ~= true
		end
	end
	player:GetAttributeChangedSignal("HT_AFK"):Connect(redrawStrip)
	player:GetAttributeChangedSignal("HT_InRound"):Connect(redrawStrip)
	redrawStrip()

	---------------------------------------------------------------------------------------------------------------
	-- THE KIT PANEL: the cards, then the picked kit's blurb at its real height, its two skills, the foot line.
	do
		local k = spec.Kits
		local p = spec.Panel
		local rows = math.ceil(#book.Order / k.Columns)
		local gridWidth = k.Columns * k.Card.X + (k.Columns - 1) * spec.Gap
		local gridHeight = rows * k.Card.Y + (rows - 1) * spec.Gap
		local infoGap = 6

		-- Every blurb measured once: the panel is fitted to the tallest and drawn at the described one's height.
		local blurbHeight: { [string]: number } = {}
		local tallest = 0
		for _, kitId in book.Order do
			local height = textHeight(book.Kits[kitId].blurb, gridWidth)
			blurbHeight[kitId] = height
			tallest = math.max(tallest, height)
		end
		local function bodyFor(blurb: number): number
			return gridHeight + spec.Gap + blurb + infoGap + k.Skills
		end

		local panel = InterimHud.panel(gui, "Kits", "KITS", gridWidth + p.Pad * 2, bodyFor(tallest))
		panels.kits = panel
		scaled(panel.face, panel)

		-- Coins, at the header's right end: the ivory ring, then the count.
		local wallet = Instance.new("UIListLayout")
		wallet.FillDirection = Enum.FillDirection.Horizontal
		wallet.HorizontalAlignment = Enum.HorizontalAlignment.Right
		wallet.VerticalAlignment = Enum.VerticalAlignment.Center
		wallet.Padding = UDim.new(0, 7)
		wallet.SortOrder = Enum.SortOrder.LayoutOrder
		wallet.Parent = panel.header
		local purse = InterimHud.coin(panel.header, 14, UDim2.new())
		purse.LayoutOrder = 1
		local coins = InterimHud.label(panel.header, "Coins", "0", spec.Text.Name, tone.Text)
		coins.LayoutOrder = 2
		coins.AutomaticSize = Enum.AutomaticSize.X
		coins.Size = UDim2.fromOffset(0, 22)
		coins.TextTruncate = Enum.TextTruncate.None

		local info = Instance.new("Frame")
		info.Name = "Info"
		info.BackgroundTransparency = 1
		info.Position = UDim2.fromOffset(p.Pad, p.Header + gridHeight + spec.Gap)
		info.Size = UDim2.fromOffset(gridWidth, tallest + infoGap + k.Skills)
		info.Parent = panel.face
		local stack = Instance.new("UIListLayout")
		stack.Padding = UDim.new(0, infoGap)
		stack.SortOrder = Enum.SortOrder.LayoutOrder
		stack.Parent = info

		local blurb =
			InterimHud.label(info, "Blurb", "", spec.Text.Body, tone.Text, Enum.FontWeight.SemiBold)
		blurb.LayoutOrder = 1
		blurb.Size = UDim2.fromOffset(gridWidth, tallest)
		blurb.TextWrapped = true
		blurb.TextTruncate = Enum.TextTruncate.None
		blurb.TextYAlignment = Enum.TextYAlignment.Top

		local skills = Instance.new("Frame")
		skills.Name = "Skills"
		skills.BackgroundTransparency = 1
		skills.LayoutOrder = 2
		skills.Size = UDim2.fromOffset(gridWidth, k.Skills)
		skills.Parent = info
		local row = Instance.new("UIListLayout")
		row.FillDirection = Enum.FillDirection.Horizontal
		row.VerticalAlignment = Enum.VerticalAlignment.Center
		row.Padding = UDim.new(0, 8)
		row.SortOrder = Enum.SortOrder.LayoutOrder
		row.Parent = skills
		-- A key letter on an ivory cap (the mock's key tab), then the skill's name.
		local function skill(order: number, key: string): TextLabel
			local cap = InterimHud.label(
				skills,
				"Key" .. key,
				key,
				spec.Text.Body,
				tone.OnText,
				Enum.FontWeight.Heavy
			)
			cap.LayoutOrder = order
			cap.Size = UDim2.fromOffset(k.Key, k.Key)
			cap.TextXAlignment = Enum.TextXAlignment.Center
			cap.BackgroundTransparency = 0
			cap.BackgroundColor3 = colour(tone.Text)
			local corner = Instance.new("UICorner")
			corner.CornerRadius = UDim.new(0, Tokens.radius.s)
			corner.Parent = cap
			local name = InterimHud.label(skills, "Skill" .. key, "", spec.Text.Body, tone.Text)
			name.LayoutOrder = order + 1
			name.AutomaticSize = Enum.AutomaticSize.X
			name.Size = UDim2.fromOffset(0, k.Skills)
			name.TextTruncate = Enum.TextTruncate.None
			return name
		end
		local mobility = skill(1, "T")
		local spacer = Instance.new("Frame")
		spacer.Name = "Spacer"
		spacer.BackgroundTransparency = 1
		spacer.LayoutOrder = 3
		spacer.Size = UDim2.fromOffset(10, 1)
		spacer.Parent = skills
		local attack = skill(4, "R")

		local buy = Net.client("AbilityBuy")
		local equip = Net.client("AbilityEquip")
		local result = Net.client("AbilityResult")
		local classSelect = if staff then Net.client("ClassSelect") else nil

		-- `picked` is THE one variable for both the marked card and the described kit.
		local picked: string? = nil
		local armed: string? = nil -- the unowned kit pressed once: a second press buys it
		local message: string? = nil
		local refused = false
		type Card = {
			plate: InterimHud.Plate,
			name: TextLabel,
			state: TextLabel,
			coin: Frame,
			edge: UIStroke,
		}
		local cards: { [string]: Card } = {}

		local function say(text: string?, no: boolean?)
			message, refused = text, no == true
		end

		local function redraw()
			local dev = developer()
			local worn = player:GetAttribute("HT_Kit")
			local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
			local locked = not dev and player:GetAttribute("HT_InRound") == true
			coins.Text = tostring(player:GetAttribute("HT_Coins") or 0)
			for kitId, card in cards do
				local kit = book.Kits[kitId]
				local text, textTone, priced = tostring(kit.price), tone.Text, true
				if kitId == worn then
					text, textTone, priced = "WORN", tone.On, false
				elseif kitId == armed then
					text, textTone, priced = "PRESS AGAIN", tone.Text, false
				elseif owned[kitId] or dev then
					text, textTone, priced = "OWNED", tone.Quiet, false
				end
				local sunk = locked and kitId ~= worn
				if sunk then
					textTone = tone.Faint
				end
				card.state.Text = text
				card.state.TextColor3 = colour(textTone)
				card.state.Position = UDim2.fromOffset(if priced then 30 else 12, 29)
				card.coin.Visible = priced
				card.edge.Color = colour(if sunk then tone.Faint else tone.Text)
				card.name.TextColor3 = colour(if sunk then tone.Faint else tone.Text)
				card.plate.paint(
					if sunk then tone.Panel else tone.Plate,
					if kitId == worn then tone.On elseif kitId == picked then tone.Chosen else nil
				)
			end
			local described = picked or worn
			local kit = book.Kits[described]
			if kit then
				blurb.Text = kit.blurb
				blurb.Size = UDim2.fromOffset(gridWidth, blurbHeight[described])
				mobility.Text = kit.mobility.name
				attack.Text = kit.attack.name
				panel.setBody(bodyFor(blurbHeight[described]))
			end
			local standing = if locked then REASONS.inRound else InterimHud.FootHint
			panel.foot.Text = message or standing
			panel.foot.TextColor3 =
				colour(if message then (if refused then tone.No else tone.Text) else tone.Quiet)
		end

		local function press(kitId: string)
			local kit = book.Kits[kitId]
			local worn = player:GetAttribute("HT_Kit")
			local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
			picked = kitId
			armed = if armed == kitId then armed else nil
			say(nil)
			if kitId == worn then
				armed = nil
			elseif developer() and classSelect then
				classSelect:FireServer(kitId)
			elseif player:GetAttribute("HT_InRound") == true then
				say(REASONS.inRound, true)
			elseif owned[kitId] then
				if equip then
					equip:FireServer(kitId)
				end
			elseif armed == kitId then
				armed = nil
				if buy then
					buy:FireServer(kitId)
				end
			else
				armed = kitId
				say(`Press again to buy {kit.name} for {kit.price} Coins.`)
			end
			redraw()
		end

		for index, kitId in book.Order do
			local kit = book.Kits[kitId]
			local column = (index - 1) % k.Columns
			local line = (index - 1) // k.Columns
			local plate = InterimHud.plate(
				panel.face,
				"Kit" .. kitId,
				"TextButton",
				k.Card,
				tone.Plate,
				Tokens.radius.m
			)
			local face = plate.face :: TextButton
			face.Position = UDim2.fromOffset(
				p.Pad + column * (k.Card.X + spec.Gap),
				p.Header + line * (k.Card.Y + spec.Gap)
			)
			local name = InterimHud.label(face, "Name", kit.name, spec.Text.Name, tone.Text)
			name.Position = UDim2.fromOffset(12, 8)
			name.Size = UDim2.new(1, -24, 0, 20)
			local ring, edge = InterimHud.coin(face, k.Coin, UDim2.fromOffset(18, 38))
			local state = InterimHud.label(face, "State", "", spec.Text.Body, tone.Quiet)
			state.Position = UDim2.fromOffset(12, 29)
			state.Size = UDim2.new(1, -36, 0, 18)

			cards[kitId] = { plate = plate, name = name, state = state, coin = ring, edge = edge }
			face.Activated:Connect(function()
				press(kitId)
			end)
		end

		if result then
			result.OnClientEvent:Connect(function(action: any, _kitId: any, reason: any)
				if reason == "ok" then
					say(if action == "buy" then "Bought. Press it to wear it." else nil)
				else
					say(REASONS[reason] or "The server said no.", true)
				end
				redraw()
			end)
		end
		-- Wearing a kit is the end of the visit: the panel closes when the server's answer arrives.
		player:GetAttributeChangedSignal("HT_Kit"):Connect(function()
			redraw()
			if open == "kits" then
				show(nil)
			end
		end)
		for _, attribute in { "HT_OwnedKits", "HT_Coins", "HT_UiAsPlayer" } do
			player:GetAttributeChangedSignal(attribute):Connect(redraw)
		end
		-- A round starting or ending drops a half-made purchase and its line: it no longer applies.
		player:GetAttributeChangedSignal("HT_InRound"):Connect(function()
			armed = nil
			say(nil)
			redraw()
		end)
		panel.face:GetPropertyChangedSignal("Visible"):Connect(function()
			picked, armed = nil, nil
			say(nil)
			redraw()
		end)
		redraw()
	end

	---------------------------------------------------------------------------------------------------------------
	-- SETTINGS: a switch is yellow and reads ON, or dark and reads OFF.
	do
		local s = spec.Settings
		local p = spec.Panel
		local panel = InterimHud.panel(gui, "Settings", "SETTINGS", s.Width, #spec.Switches * s.Row)
		panels.settings = panel
		scaled(panel.face, panel)
		local menu = Knit.GetController("MenuController") :: any
		local remote = Net.client("SettingSet")
		local draw: { [string]: (on: boolean) -> () } = {}

		for index, entry in spec.Switches do
			local y = p.Header + (index - 1) * s.Row
			local label =
				InterimHud.label(panel.face, entry.id, entry.label, spec.Text.Name, tone.Text)
			label.Position = UDim2.fromOffset(p.Pad, y)
			label.Size = UDim2.new(1, -(p.Pad * 2 + s.Switch.X + spec.Gap), 0, s.Switch.Y)

			local plate = InterimHud.plate(
				panel.face,
				"Switch_" .. entry.id,
				"TextButton",
				s.Switch,
				tone.Off,
				Tokens.radius.m
			)
			local button = plate.face :: TextButton
			button.AnchorPoint = Vector2.new(1, 0)
			button.Position = UDim2.new(1, -p.Pad, 0, y)
			local text = InterimHud.label(
				button,
				"Text",
				"ON",
				spec.Text.Name,
				tone.OnText,
				Enum.FontWeight.Heavy
			)
			text.Size = UDim2.fromScale(1, 1)
			text.TextXAlignment = Enum.TextXAlignment.Center

			local on = true
			draw[entry.id] = function(now: boolean)
				on = now
				text.Text = if on then "ON" else "OFF"
				text.TextColor3 = colour(if on then tone.OnText else tone.Quiet)
				if on then
					plate.paint(tone.On, tone.On)
				else
					plate.paint(tone.Off, nil)
				end
			end
			draw[entry.id](menu:GetSetting(entry.id) ~= false)
			button.Activated:Connect(function()
				if remote then
					remote:FireServer(entry.id, not on) -- shown when the server's saved copy comes back
				end
			end)
		end
		menu.SettingChanged:Connect(function(id: string, on: boolean)
			if draw[id] then
				draw[id](on)
			end
		end)
	end

	local kitsKey = (Enum.KeyCode :: any)[spec.KitsKey] :: Enum.KeyCode
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if input.KeyCode == Enum.KeyCode.Escape and open then
			show(nil)
		elseif input.KeyCode == kitsKey and not processed then
			show("kits")
		end
	end)

	local function rescale()
		local view = gui.AbsoluteSize
		local base = InterimHud.scaleFor(view)
		for _, entry in scales do
			local panel = entry.panel
			if panel then
				local fit = InterimHud.fitScale(view, panel.size)
				entry.scale.Scale = fit
				panel.place(fit)
			else
				entry.scale.Scale = base
			end
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)
	dimGui.Parent = playerGui
	gui.Parent = playerGui
	rescale()
end

-- THE SPEED BAR and above it the developer's lines. One scale, 0 to the fastest speed: the stone fill is the speed
-- the meter lets you reach (blue at a full meter), the ivory tick your real speed, the dark notch where the meter
-- stops draining. Returns the bar (nil when it is switched off in Config/CombatConfig.Placeholders) and the
-- developer readouts that are not inside it, so an open panel can hide them too.
function InterimHudController:_speedBar(gui: ScreenGui, developer: boolean): (Frame?, { GuiObject })
	local placeholders: any = CombatConfig.Placeholders
	if not placeholders.MeterBar then
		return nil, {}
	end
	local hud = (Knit.GetController("MovementController") :: any).Hud
	local moves = (Knit.GetController("MoveController") :: any).State
	local meterCfg = CombatConfig.Meter
	local b = spec.Bar
	local plain, full = colour(tone.Quiet), colour(tone.MeterFull)

	local bar = Instance.new("Frame")
	bar.Name = "SpeedBar"
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.fromScale(0.5, b.Y)
	bar.Size = UDim2.fromOffset(b.Width, b.Height)
	bar.BackgroundColor3 = colour(tone.Panel)
	bar.BorderSizePixel = 0
	bar.Parent = gui
	local line = Instance.new("UIStroke")
	line.Thickness = spec.Stroke
	line.Color = colour(tone.Line)
	line.Parent = bar
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 3)
	corner.Parent = bar

	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = plain
	fill.BorderSizePixel = 0
	fill.Parent = bar
	corner:Clone().Parent = fill

	local topSpeed = math.max(meterCfg.MaxSpeed, 1)
	local notch = Instance.new("Frame")
	notch.Name = "DrainFloor"
	notch.AnchorPoint = Vector2.new(0.5, 0)
	notch.Position = UDim2.fromScale(meterCfg.DrainAboveSpeed / topSpeed, 0)
	notch.Size = UDim2.new(0, 2, 1, 0)
	notch.BackgroundColor3 = colour(tone.Dim)
	notch.BorderSizePixel = 0
	notch.ZIndex = 2
	notch.Parent = bar

	-- Taller than the bar so it reads on the dark round it too; anchored along its own width so it never leaves
	-- the bar at either end.
	local tick = Instance.new("Frame")
	tick.Name = "RealSpeed"
	tick.AnchorPoint = Vector2.new(0, 0.5)
	tick.Position = UDim2.fromScale(0, 0.5)
	tick.Size = UDim2.fromOffset(3, b.Height + 10)
	tick.BackgroundColor3 = colour(tone.Text)
	tick.BorderSizePixel = 0
	tick.ZIndex = 3
	tick.Parent = bar

	-- A developer's readout: Studio and admins only.
	local function devLine(parent: Instance, name: string): TextLabel
		local label = InterimHud.label(parent, name, "", spec.Text.Body, tone.Text)
		label.TextStrokeTransparency = 0.3
		label.TextStrokeColor3 = colour(tone.Dim)
		label.TextTruncate = Enum.TextTruncate.None
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Visible = developer
		label:SetAttribute("UICheckIgnore", true)
		return label
	end

	local numbers = devLine(bar, "MeterNumbers")
	numbers.AnchorPoint = Vector2.new(0.5, 1)
	numbers.Position = UDim2.new(0.5, 0, 0, -8)
	numbers.Size = UDim2.fromOffset(b.Width + 160, 18)

	local shownSet, shownSpeed = -1, -1
	RunService.RenderStepped:Connect(function()
		local meter = hud.meter or 0
		local set = math.floor(
			meterCfg.MinSpeed + (meterCfg.MaxSpeed - meterCfg.MinSpeed) * meter / meterCfg.Max + 0.5
		)
		local speed = math.floor((hud.speed or 0) + 0.5)
		if set == shownSet and speed == shownSpeed then
			return
		end
		shownSet, shownSpeed = set, speed
		fill.Size = UDim2.fromScale(math.clamp(set / topSpeed, 0, 1), 1)
		fill.BackgroundColor3 = if meter >= meterCfg.Max then full else plain
		local at = math.clamp(speed / topSpeed, 0, 1)
		tick.AnchorPoint = Vector2.new(at, 0.5)
		tick.Position = UDim2.fromScale(at, 0.5)
		if developer then
			numbers.Text = `METER {math.floor(meter + 0.5)}   set {set}   speed {speed}`
		end
	end)

	if not (placeholders.MoveState and developer) then
		return bar, {}
	end
	-- THE MOVE LINE: what is charging and how far, blocking, your own airtime, and for a moment the last block,
	-- counter or miss. BLOODLUST toward each fighter on the right edge, and "G!" while a finisher is open on them.
	local status = devLine(bar, "MoveState")
	status.AnchorPoint = Vector2.new(0.5, 1)
	status.Position = UDim2.new(0.5, 0, 0, -28)
	status.Size = UDim2.fromOffset(b.Width + 160, 18)

	local lust = devLine(gui, "Bloodlust")
	lust.AnchorPoint = Vector2.new(1, 0.5)
	lust.Position = UDim2.new(1, -spec.Edge, 0.42, 0)
	lust.Size = UDim2.fromOffset(190, 150)
	lust.TextXAlignment = Enum.TextXAlignment.Right

	local shownStatus, shownLust = "", ""
	RunService.RenderStepped:Connect(function()
		local text = ""
		if moves.note ~= "" then
			text = moves.note
		elseif moves.blocking then
			text = "BLOCKING   (M1 = counter)"
		elseif moves.charging and next(moves.charges) ~= nil then
			local parts = {}
			for _, name in { "M1", "Q", "Space" } do
				local share = moves.charges[name]
				if share then
					table.insert(parts, `{name} {math.floor(share * 100 + 0.5)}%`)
				end
			end
			text = `CHARGING {moves.charging}   {table.concat(parts, "   ")}`
		elseif moves.selfAir then
			text = "YOUR JUMP   (M1 = slam)"
		end
		if text ~= shownStatus then
			shownStatus = text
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
		if all ~= shownLust then
			shownLust = all
			lust.Text = all
		end
	end)
	return bar, { lust }
end

return InterimHudController
