--!strict
-- InterimHudController - the INTERIM controls (spicycaik, 2026-12-06: "add back some decent looking ui so that i can
-- control stuff ... remove the previous placeholder ui especially the class switch thing that blocks the screen").
-- The old UI was removed on 2026-12-04 and the new HUD is not built yet. This replaces the two placeholders
-- (ReworkPlaceholderController, AfkPlaceholderController) with one ScreenGui, "HT_InterimHud":
--
--   the strip      three small buttons on the left edge: KITS, SETTINGS, AFK. Nothing else shows until one is pressed.
--   the kit panel  the kits of Config/Abilities as cards (K opens it). A player wears an owned kit or buys one with
--                  a second press, between rounds (AbilityEquip, AbilityBuy). In Studio, and for the place's admins,
--                  a press wears any kit at once, even mid-round (ClassSelect). The server checks all of it.
--   settings       the saved switches (SettingSet), read back through MenuController.
--   AFK            sit out the next rounds (AfkToggle); hidden in a round, where the server refuses it.
--   the speed bar  where it was: fill = the speed your meter sets, red tick = your real speed. The developer's
--                  lines (move state, Bloodlust) stay for Studio and admins.
--
-- A panel is the only thing on screen while it is open: the world dims, the speed bar hides, the mouse is free even
-- in shift lock, and a press anywhere outside it (or K, or Escape) closes it.
-- The look and what each colour means are in Ui/InterimHud. It only draws and asks: no rule lives here.
-- A developer who sets the local attribute HT_UiAsPlayer sees the kit panel as a player does (prices, the second
-- press to buy, kits locked in a round), to check those states in Studio. Delete both files when the new HUD has these.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local Net = require(ReplicatedStorage.Shared.Net)
local Tokens = require(ReplicatedStorage.Shared.Tokens)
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

-- The token and icon names of a kit: the Boxer wears the old Base kit's colour and emblem.
local function artName(kitId: string): string
	return if kitId == "Boxer" then "Base" else kitId
end

local function classColour(kitId: string): Color3
	local ok, result = pcall(Tokens.colour, "class." .. artName(kitId))
	return if ok then result else colour(tone.Quiet)
end

function InterimHudController:KnitStart()
	local player = Players.LocalPlayer
	local staff = RunService:IsStudio() or player:GetAttribute("HT_Admin") == true
	local function developer(): boolean
		return staff and player:GetAttribute("HT_UiAsPlayer") ~= true
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_InterimHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 5

	-- Every piece that scales with the window gets one of these; a panel's also shrinks to fit (its `fit` size).
	local scales: { { scale: UIScale, fit: Vector2? } } = {}
	local function scaled(piece: Instance, fit: Vector2?)
		local scale = Instance.new("UIScale")
		scale.Parent = piece
		table.insert(scales, { scale = scale, fit = fit })
	end

	-- The dark behind an open panel. A press on it closes the panel.
	local dim = Instance.new("TextButton")
	dim.Name = "Dim"
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BorderSizePixel = 0
	dim.BackgroundColor3 = colour(tone.Dim)
	dim.BackgroundTransparency = spec.Dim
	dim.Size = UDim2.fromScale(1, 1)
	dim.ZIndex = 5
	dim.Visible = false
	dim:SetAttribute("UICheckIgnore", true) -- the whole screen on purpose
	dim.Parent = gui

	local bar = self:_speedBar(gui, staff)
	local open: string? = nil
	local panels: { [string]: InterimHud.Panel } = {}
	local function show(name: string?)
		open = if open == name then nil else name
		for id, panel in panels do
			panel.holder.Visible = id == open
		end
		dim.Visible = open ~= nil
		if bar then
			bar.Visible = open == nil
		end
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
	strip.ZIndex = 6 -- over the dim, so the other panel is one press away
	strip.Parent = gui
	scaled(strip)
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, spec.Gap)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = strip

	local function stripButton(order: number, name: string, icon: string, tip: string): TextButton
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
		Icons.image(face, icon, spec.Strip.Icon)
		-- What the button is, beside it while the pointer is on it.
		local hint = InterimHud.label(face, "Hint", tip, spec.Text.Body, tone.Text)
		hint.AnchorPoint = Vector2.new(0, 0.5)
		hint.Position = UDim2.new(1, spec.Gap + 2, 0.5, 0)
		hint.Size = UDim2.fromOffset(220, 20)
		hint.TextStrokeTransparency = 0.3
		hint.TextStrokeColor3 = colour(tone.Dim)
		hint.Visible = false
		hint:SetAttribute("UICheckIgnore", true) -- only ever shown under the pointer
		face.MouseEnter:Connect(function()
			hint.Visible = true
		end)
		face.MouseLeave:Connect(function()
			hint.Visible = false
		end)
		return face
	end

	stripButton(1, "Kits", "classes", `Kits ({spec.KitsKey})`).Activated:Connect(function()
		show("kits")
	end)
	stripButton(2, "Settings", "toolSettings", "Settings").Activated:Connect(function()
		show("settings")
	end)

	-- AFK: yellow while it is on.
	local afkRemote = if (GameConfig :: any).Round.AfkEnabled then Net.client("AfkToggle") else nil
	if afkRemote then
		local afkButton = stripButton(3, "Afk", "toolAfk", "AFK: sit out the next rounds")
		local function redraw()
			local on = player:GetAttribute("HT_AFK") == true
			afkButton.BackgroundColor3 = colour(if on then tone.On else tone.Plate)
			local image = afkButton:FindFirstChild("Icon")
			if image and image:IsA("ImageLabel") then
				image.ImageColor3 = colour(if on then tone.OnText else tone.Text)
			end
			afkButton.Visible = player:GetAttribute("HT_InRound") ~= true
		end
		player:GetAttributeChangedSignal("HT_AFK"):Connect(redraw)
		player:GetAttributeChangedSignal("HT_InRound"):Connect(redraw)
		afkButton.Activated:Connect(function()
			afkRemote:FireServer() -- no arguments, ever: the server flips it and limits how often
		end)
		redraw()
	end

	---------------------------------------------------------------------------------------------------------------
	-- THE KIT PANEL
	do
		local k = spec.Kits
		local p = spec.Panel
		local rows = math.ceil(#book.Order / k.Columns)
		local gridWidth = k.Columns * k.Card.X + (k.Columns - 1) * spec.Gap
		local gridHeight = rows * k.Card.Y + (rows - 1) * spec.Gap
		local infoGap = 6
		local panel = InterimHud.panel(
			gui,
			"Kits",
			"KITS",
			gridWidth + p.Pad * 2,
			gridHeight + spec.Gap + k.Blurb + infoGap + k.Skills + spec.Gap
		)
		panels.kits = panel
		scaled(panel.holder, panel.size)

		-- Coins, at the header's right end: the coin icon, then the count in plain ivory.
		local wallet = Instance.new("UIListLayout")
		wallet.FillDirection = Enum.FillDirection.Horizontal
		wallet.HorizontalAlignment = Enum.HorizontalAlignment.Right
		wallet.VerticalAlignment = Enum.VerticalAlignment.Center
		wallet.Padding = UDim.new(0, 6)
		wallet.SortOrder = Enum.SortOrder.LayoutOrder
		wallet.Parent = panel.header
		local coin = Icons.image(panel.header, "coin", 20)
		coin.Name = "Coin"
		coin.LayoutOrder = 1
		local coins = InterimHud.label(panel.header, "Coins", "0", spec.Text.Name, tone.Text)
		coins.LayoutOrder = 2
		coins.AutomaticSize = Enum.AutomaticSize.X
		coins.Size = UDim2.fromOffset(0, 22)
		coins.TextTruncate = Enum.TextTruncate.None

		-- The picked kit: what it is, then its two skills behind their keys, the row right under the text.
		local info = Instance.new("Frame")
		info.Name = "Info"
		info.BackgroundTransparency = 1
		info.Position = UDim2.fromOffset(p.Pad, p.Header + gridHeight + spec.Gap)
		info.Size = UDim2.fromOffset(gridWidth, k.Blurb + infoGap + k.Skills)
		info.Parent = panel.face
		local stack = Instance.new("UIListLayout")
		stack.Padding = UDim.new(0, infoGap)
		stack.SortOrder = Enum.SortOrder.LayoutOrder
		stack.Parent = info

		local blurb =
			InterimHud.label(info, "Blurb", "", spec.Text.Body, tone.Text, Enum.FontWeight.SemiBold)
		blurb.LayoutOrder = 1
		blurb.AutomaticSize = Enum.AutomaticSize.Y
		blurb.Size = UDim2.fromOffset(gridWidth, 0)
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
		-- A key letter on a light cap (the mock's key tab), then the skill's name.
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
		spacer.Size = UDim2.fromOffset(8, 1)
		spacer.Parent = skills
		local attack = skill(4, "R")

		local buy = Net.client("AbilityBuy")
		local equip = Net.client("AbilityEquip")
		local result = Net.client("AbilityResult")
		local classSelect = if staff then Net.client("ClassSelect") else nil

		local selected: string? = nil
		local armed: string? = nil -- the unowned kit pressed once: a second press buys it
		local message: string? = nil
		local refused = false
		type Card = { plate: InterimHud.Plate, name: TextLabel, state: TextLabel, coin: ImageLabel }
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
				if locked and kitId ~= worn then
					textTone = tone.Faint
				end
				card.state.Text = text
				card.state.TextColor3 = colour(textTone)
				card.state.Position = UDim2.fromOffset(if priced then 42 else 20, 29)
				card.coin.Visible = priced
				card.coin.ImageTransparency = if locked then 0.5 else 0
				card.name.TextColor3 =
					colour(if locked and kitId ~= worn then tone.Faint else tone.Text)
				card.plate.setLine(
					if kitId == worn
						then tone.On
						elseif kitId == selected and not locked then tone.Picked
						else nil
				)
			end
			local kit = book.Kits[selected or worn]
			if kit then
				blurb.Text = kit.blurb
				mobility.Text = kit.mobility.name
				attack.Text = kit.attack.name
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
			selected = kitId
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

			local stripe = Instance.new("Frame")
			stripe.Name = "Stripe"
			stripe.BorderSizePixel = 0
			stripe.BackgroundColor3 = classColour(kitId)
			stripe.Position = UDim2.fromOffset(7, 9)
			stripe.Size = UDim2.new(0, 5, 1, -18)
			stripe.Parent = face
			local corner = Instance.new("UICorner")
			corner.CornerRadius = UDim.new(0, 3)
			corner.Parent = stripe

			local emblem =
				Icons.image(face, "class_" .. artName(kitId), 22, UDim2.new(1, -19, 0, 18))
			emblem.Name = "Emblem"
			local name = InterimHud.label(face, "Name", kit.name, spec.Text.Name, tone.Text)
			name.Position = UDim2.fromOffset(20, 7)
			name.Size = UDim2.new(1, -56, 0, 20)
			local price = Icons.image(face, "coin", 16, UDim2.fromOffset(30, 38))
			price.Name = "PriceCoin"
			local state = InterimHud.label(face, "State", "", spec.Text.Body, tone.Quiet)
			state.Position = UDim2.fromOffset(20, 29)
			state.Size = UDim2.new(1, -48, 0, 18)

			cards[kitId] = { plate = plate, name = name, state = state, coin = price }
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
		for _, attribute in { "HT_OwnedKits", "HT_Coins", "HT_InRound", "HT_UiAsPlayer" } do
			player:GetAttributeChangedSignal(attribute):Connect(redraw)
		end
		panel.holder:GetPropertyChangedSignal("Visible"):Connect(function()
			selected, armed = nil, nil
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
		scaled(panel.holder, panel.size)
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
				button.BackgroundColor3 = colour(if on then tone.On else tone.Off)
				plate.setLine(if on then tone.On else nil)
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
			entry.scale.Scale = if entry.fit then InterimHud.fitScale(view, entry.fit) else base
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)
	gui.Parent = player:WaitForChild("PlayerGui")
	rescale()
end

-- THE SPEED BAR and above it the developer's lines. One scale, 0 to the fastest speed: the fill is the speed the
-- meter sets (blue at a full meter), the red tick the real speed, the notch where the meter stops draining.
-- Returns the bar (nil when it is switched off in Config/CombatConfig.Placeholders).
function InterimHudController:_speedBar(gui: ScreenGui, developer: boolean): Frame?
	local placeholders: any = CombatConfig.Placeholders
	if not placeholders.MeterBar then
		return nil
	end
	local hud = (Knit.GetController("MovementController") :: any).Hud
	local moves = (Knit.GetController("MoveController") :: any).State
	local meterCfg = CombatConfig.Meter
	local b = spec.Bar
	local plain, full = colour(tone.Text), colour(tone.MeterFull)

	local bar = Instance.new("Frame")
	bar.Name = "SpeedBar"
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.fromScale(0.5, b.Y)
	bar.Size = UDim2.fromOffset(b.Width, b.Height)
	bar.BackgroundColor3 = colour(tone.Panel)
	bar.BackgroundTransparency = 0.2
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

	local tick = Instance.new("Frame")
	tick.Name = "RealSpeed"
	tick.AnchorPoint = Vector2.new(0.5, 0.5)
	tick.Position = UDim2.fromScale(0, 0.5)
	tick.Size = UDim2.fromOffset(3, b.Height + 8)
	tick.BackgroundColor3 = colour(tone.No)
	tick.BorderSizePixel = 0
	tick.ZIndex = 3
	tick.Parent = bar

	-- A developer's readout: Studio and admins only.
	local function devLine(parent: Instance, name: string, textTone: string): TextLabel
		local label = InterimHud.label(parent, name, "", spec.Text.Body, textTone)
		label.TextStrokeTransparency = 0.3
		label.TextStrokeColor3 = colour(tone.Dim)
		label.TextTruncate = Enum.TextTruncate.None
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Visible = developer
		label:SetAttribute("UICheckIgnore", true)
		return label
	end

	local numbers = devLine(bar, "MeterNumbers", tone.Text)
	numbers.AnchorPoint = Vector2.new(0.5, 1)
	numbers.Position = UDim2.new(0.5, 0, 0, -4)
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
		tick.Position = UDim2.fromScale(math.clamp(speed / topSpeed, 0, 1), 0.5)
		if developer then
			numbers.Text = `METER {math.floor(meter + 0.5)}   set {set}   speed {speed}`
		end
	end)

	if not (placeholders.MoveState and developer) then
		return bar
	end
	-- THE MOVE LINE: what is charging and how far, blocking, your own airtime, and for a moment the last block,
	-- counter or miss. BLOODLUST toward each fighter on the right edge, and "G!" while a finisher is open on them.
	local status = devLine(bar, "MoveState", tone.Text)
	status.AnchorPoint = Vector2.new(0.5, 1)
	status.Position = UDim2.new(0.5, 0, 0, -24)
	status.Size = UDim2.fromOffset(b.Width + 160, 18)

	local lust = devLine(gui, "Bloodlust", tone.No)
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
	return bar
end

return InterimHudController
