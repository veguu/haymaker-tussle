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
--   the speed bar  bottom centre, as before: fill = the speed your meter sets, red tick = your real speed. The
--                  developer's lines (move state, Bloodlust) stay for Studio and admins.
--
-- It only draws and asks: no rule lives here. The look is Ui/InterimHud. Delete both when the new HUD has these.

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
local colour = InterimHud.colour
local book: any = Abilities

-- Why the server said no (AbilityResult's reasons), in words.
local REASONS: { [string]: string } = {
	coins = "Not enough Coins.",
	inRound = "Wait for the round to end.",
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
	return if ok then result else colour("stone.300")
end

function InterimHudController:KnitStart()
	local player = Players.LocalPlayer
	local developer = RunService:IsStudio() or player:GetAttribute("HT_Admin") == true

	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_InterimHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 5

	-- Every piece that scales with the window gets one of these.
	local scales: { UIScale } = {}
	local floors: { [UIScale]: number } = {}
	local function scaled(piece: Instance, floor: number?)
		local scale = Instance.new("UIScale")
		scale.Parent = piece
		table.insert(scales, scale)
		floors[scale] = floor or 0
	end

	local open: string? = nil
	local panels: { [string]: InterimHud.Panel } = {}
	local function show(name: string?)
		open = if open == name then nil else name
		for id, panel in panels do
			panel.holder.Visible = id == open
		end
		-- In shift lock the mouse is held at the centre: a panel needs it back while it shows.
		local shiftLock = Knit.GetController("ShiftLockController") :: any
		if shiftLock.FreeMouse then
			shiftLock:FreeMouse(open ~= nil)
		end
	end

	---------------------------------------------------------------------------------------------------------------
	-- THE STRIP
	local strip = Instance.new("Frame")
	strip.Name = "Strip"
	strip.BackgroundTransparency = 1
	strip.AnchorPoint = Vector2.new(0, 0.5)
	strip.Position = UDim2.new(0, spec.Edge, spec.Strip.Height, 0)
	strip.Size =
		UDim2.fromOffset(spec.Strip.Button, spec.Strip.Button * 3 + (spec.Gap + spec.Lip) * 2)
	strip.Parent = gui
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, spec.Gap + spec.Lip)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = strip

	local function stripButton(
		order: number,
		name: string,
		icon: string,
		tip: string
	): (Frame, TextButton)
		local side = spec.Strip.Button
		local holder, face = InterimHud.plate(
			strip,
			name,
			"TextButton",
			Vector2.new(side, side),
			"ink.800",
			spec.Stroke.Button,
			Tokens.radius.m
		)
		holder.LayoutOrder = order
		local image = Icons.image(face, icon, spec.Strip.Icon)
		image.Name = "Icon"
		-- What the button is, beside it while the pointer is on it.
		local hint = InterimHud.label(holder, "Hint", tip, spec.Text.Body, "ivory.50")
		hint.AnchorPoint = Vector2.new(0, 0.5)
		hint.Position = UDim2.new(1, spec.Gap, 0.5, 0)
		hint.Size = UDim2.fromOffset(160, 20)
		hint.TextStrokeTransparency = 0.3
		hint.TextStrokeColor3 = colour("ink.950")
		hint.Visible = false
		hint:SetAttribute("UICheckIgnore", true) -- only ever shown under the pointer
		face.MouseEnter:Connect(function()
			hint.Visible = true
		end)
		face.MouseLeave:Connect(function()
			hint.Visible = false
		end)
		return holder, face :: TextButton
	end

	local _, kitsButton = stripButton(1, "Kits", "classes", `Kits ({spec.KitsKey})`)
	local _, settingsButton = stripButton(2, "Settings", "toolSettings", "Settings")
	kitsButton.Activated:Connect(function()
		show("kits")
	end)
	settingsButton.Activated:Connect(function()
		show("settings")
	end)

	---------------------------------------------------------------------------------------------------------------
	-- AFK
	local afkRemote = if (GameConfig :: any).Round.AfkEnabled then Net.client("AfkToggle") else nil
	if afkRemote then
		local afkHolder, afkButton =
			stripButton(3, "Afk", "toolAfk", "AFK: sit out the next rounds")
		local function redraw()
			local on = player:GetAttribute("HT_AFK") == true
			afkButton.BackgroundColor3 = colour(if on then "coral.500" else "ink.800")
			local image = afkButton:FindFirstChild("Icon")
			if image and image:IsA("ImageLabel") then
				image.ImageColor3 = colour(if on then "ink.950" else "ivory.50")
			end
			afkHolder.Visible = player:GetAttribute("HT_InRound") ~= true
		end
		player:GetAttributeChangedSignal("HT_AFK"):Connect(redraw)
		player:GetAttributeChangedSignal("HT_InRound"):Connect(redraw)
		afkButton.Activated:Connect(function()
			afkRemote:FireServer() -- no arguments, ever: the server flips it and limits how often
		end)
		redraw()
	end
	scaled(strip, 1) -- never under full size: its buttons are the smallest a thumb can hit

	---------------------------------------------------------------------------------------------------------------
	-- THE KIT PANEL
	do
		local k = spec.Kits
		local p = spec.Panel
		local rows = math.ceil(#book.Order / k.Columns)
		local gridWidth = k.Columns * k.Card.X + (k.Columns - 1) * spec.Gap
		local rowHeight = k.Card.Y + spec.Lip + spec.Gap
		local panel = InterimHud.panel(
			gui,
			"Kits",
			"KITS",
			Vector2.new(gridWidth + p.Pad * 2, p.Header + rows * rowHeight + k.Info + p.Pad)
		)
		panels.kits = panel
		scaled(panel.holder)

		local coin = Icons.image(panel.extra, "coin", 22, UDim2.new(0, 11, 0.5, 0))
		coin.Name = "Coin"
		local coins = InterimHud.label(panel.extra, "Coins", "0", spec.Text.Name, "gold.400")
		coins.Position = UDim2.fromOffset(28, 0)
		coins.Size = UDim2.new(1, -28, 1, 0)

		local blurb = InterimHud.label(
			panel.face,
			"Blurb",
			"",
			spec.Text.Body,
			"ivory.50",
			Enum.FontWeight.Medium
		)
		blurb.Position = UDim2.fromOffset(p.Pad, p.Header + rows * rowHeight)
		blurb.Size = UDim2.fromOffset(gridWidth, 40)
		blurb.TextWrapped = true
		blurb.TextYAlignment = Enum.TextYAlignment.Top
		local skills = InterimHud.label(panel.face, "Skills", "", spec.Text.Body, "stone.300")
		skills.Position = UDim2.fromOffset(p.Pad, p.Header + rows * rowHeight + 42)
		skills.Size = UDim2.fromOffset(gridWidth, 20)

		local buy = Net.client("AbilityBuy")
		local equip = Net.client("AbilityEquip")
		local result = Net.client("AbilityResult")
		local classSelect = if developer then Net.client("ClassSelect") else nil

		local selected: string? = nil
		local armed: string? = nil -- the unowned kit pressed once: a second press buys it
		local cards: { [string]: { face: TextButton, line: UIStroke, state: TextLabel } } = {}

		local function redraw()
			local worn = player:GetAttribute("HT_Kit")
			local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
			local locked = not developer and player:GetAttribute("HT_InRound") == true
			coins.Text = tostring(player:GetAttribute("HT_Coins") or 0)
			for kitId, card in cards do
				local kit = book.Kits[kitId]
				local text, tone = `{kit.price} COINS`, "gold.400"
				if kitId == worn then
					text, tone = "WORN", "coral.500"
				elseif kitId == armed then
					text, tone = "PRESS AGAIN", "coral.300"
				elseif owned[kitId] or developer then
					text, tone = "OWNED", "go.400"
				end
				card.state.Text = text
				card.state.TextColor3 = colour(tone)
				card.line.Color = colour(if kitId == selected then "coral.500" else "ink.950")
				card.face.BackgroundColor3 = colour(if kitId == worn then "ink.500" else "ink.700")
				card.face.BackgroundTransparency = if locked then 0.5 else 0
			end
			local kit = book.Kits[selected or worn]
			if kit then
				blurb.Text = kit.blurb
				skills.Text = `T  {kit.mobility.name}      R  {kit.attack.name}`
			end
		end

		local function press(kitId: string)
			local kit = book.Kits[kitId]
			local worn = player:GetAttribute("HT_Kit")
			local owned = AbilityKit.decodeOwned(book, player:GetAttribute("HT_OwnedKits"))
			selected = kitId
			panel.status.Text = ""
			if kitId == worn then
				armed = nil
			elseif classSelect then
				armed = nil
				classSelect:FireServer(kitId)
			elseif player:GetAttribute("HT_InRound") == true then
				armed = nil
				panel.status.Text = REASONS.inRound
			elseif owned[kitId] then
				armed = nil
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
				panel.status.Text = `Press again: {kit.price} Coins.`
			end
			redraw()
		end

		for index, kitId in book.Order do
			local kit = book.Kits[kitId]
			local column = (index - 1) % k.Columns
			local row = (index - 1) // k.Columns
			local holder, face, line = InterimHud.plate(
				panel.face,
				"Kit" .. kitId,
				"TextButton",
				k.Card,
				"ink.700",
				spec.Stroke.Button,
				Tokens.radius.s
			)
			holder.Position =
				UDim2.fromOffset(p.Pad + column * (k.Card.X + spec.Gap), p.Header + row * rowHeight)

			local stripe = Instance.new("Frame")
			stripe.Name = "Stripe"
			stripe.BorderSizePixel = 0
			stripe.BackgroundColor3 = classColour(kitId)
			stripe.Position = UDim2.fromOffset(6, 8)
			stripe.Size = UDim2.new(0, 5, 1, -16)
			stripe.Parent = face
			local round = Instance.new("UICorner")
			round.CornerRadius = UDim.new(0, 3)
			round.Parent = stripe

			local emblem =
				Icons.image(face, "class_" .. artName(kitId), 26, UDim2.new(1, -19, 0, 19))
			emblem.Name = "Emblem"
			local name = InterimHud.label(face, "Name", kit.name, spec.Text.Name, "ivory.50")
			name.Position = UDim2.fromOffset(18, 8)
			name.Size = UDim2.new(1, -54, 0, 20)
			local class = InterimHud.label(
				face,
				"Class",
				kit.class,
				spec.Text.Body,
				"stone.300",
				Enum.FontWeight.Medium
			)
			class.Position = UDim2.fromOffset(18, 30)
			class.Size = UDim2.new(1, -24, 0, 18)
			local state = InterimHud.label(face, "State", "", spec.Text.Body, "gold.400")
			state.Position = UDim2.new(0, 18, 1, -26)
			state.Size = UDim2.new(1, -24, 0, 18)

			local button = face :: TextButton
			cards[kitId] = { face = button, line = line, state = state }
			button.Activated:Connect(function()
				press(kitId)
			end)
		end

		if result then
			result.OnClientEvent:Connect(function(action: any, _kitId: any, reason: any)
				if reason == "ok" then
					panel.status.Text = if action == "buy"
						then "Bought. Press it to wear it."
						else ""
				else
					panel.status.Text = REASONS[reason] or "The server said no."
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
		for _, attribute in { "HT_OwnedKits", "HT_Coins", "HT_InRound" } do
			player:GetAttributeChangedSignal(attribute):Connect(redraw)
		end
		panel.holder:GetPropertyChangedSignal("Visible"):Connect(function()
			selected, armed = nil, nil
			panel.status.Text = ""
			redraw()
		end)
		panel.close.Activated:Connect(function()
			show(nil)
		end)
		redraw()
	end

	---------------------------------------------------------------------------------------------------------------
	-- SETTINGS
	do
		local s = spec.Settings
		local p = spec.Panel
		local panel = InterimHud.panel(
			gui,
			"Settings",
			"SETTINGS",
			Vector2.new(s.Width, p.Header + #spec.Switches * s.Row + spec.Gap)
		)
		panels.settings = panel
		scaled(panel.holder)
		local menu = Knit.GetController("MenuController") :: any
		local remote = Net.client("SettingSet")
		local draw: { [string]: (on: boolean) -> () } = {}

		for index, entry in spec.Switches do
			local y = p.Header + (index - 1) * s.Row
			local label =
				InterimHud.label(panel.face, entry.id, entry.label, spec.Text.Name, "ivory.50")
			label.Position = UDim2.fromOffset(p.Pad, y)
			label.Size = UDim2.new(1, -(p.Pad * 2 + s.Switch.X + spec.Gap), 0, s.Switch.Y)

			local holder, face = InterimHud.plate(
				panel.face,
				"Switch_" .. entry.id,
				"TextButton",
				s.Switch,
				"ink.600",
				spec.Stroke.Button,
				Tokens.radius.s
			)
			holder.AnchorPoint = Vector2.new(1, 0)
			holder.Position = UDim2.new(1, -p.Pad, 0, y)
			local text = InterimHud.label(face, "Text", "ON", spec.Text.Name, "ink.950")
			text.Size = UDim2.fromScale(1, 1)
			text.TextXAlignment = Enum.TextXAlignment.Center

			local on = true
			draw[entry.id] = function(now: boolean)
				on = now
				text.Text = if on then "ON" else "OFF"
				text.TextColor3 = colour(if on then "ink.950" else "stone.300")
				face.BackgroundColor3 = colour(if on then "teal.400" else "ink.600")
			end
			draw[entry.id](menu:GetSetting(entry.id) ~= false)
			local button = face :: TextButton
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
		panel.close.Activated:Connect(function()
			show(nil)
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
		local value = InterimHud.scaleFor(gui.AbsoluteSize)
		for _, scale in scales do
			scale.Scale = math.max(value, floors[scale])
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)

	self:_speedBar(gui, developer)
	gui.Parent = player:WaitForChild("PlayerGui")
	rescale()
end

-- THE SPEED BAR, bottom centre, and above it the developer's lines. One scale, 0 to the fastest speed: the fill is
-- the speed the meter sets, the red tick the real speed, the notch where the meter stops draining.
function InterimHudController:_speedBar(gui: ScreenGui, developer: boolean)
	local placeholders: any = CombatConfig.Placeholders
	if not placeholders.MeterBar then
		return
	end
	local hud = (Knit.GetController("MovementController") :: any).Hud
	local moves = (Knit.GetController("MoveController") :: any).State
	local meterCfg = CombatConfig.Meter
	local b = spec.Bar
	local plain, full = colour("ivory.50"), colour("coral.500")

	local bar = Instance.new("Frame")
	bar.Name = "SpeedBar"
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.fromScale(0.5, b.Y)
	bar.Size = UDim2.fromOffset(b.Width, b.Height)
	bar.BackgroundColor3 = colour("ink.900")
	bar.BackgroundTransparency = 0.2
	bar.BorderSizePixel = 0
	bar.Parent = gui
	local line = Instance.new("UIStroke")
	line.Thickness = spec.Stroke.Button
	line.Color = colour("ink.950")
	line.Parent = bar
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0, 3)
	round.Parent = bar

	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = plain
	fill.BorderSizePixel = 0
	fill.Parent = bar
	round:Clone().Parent = fill

	local topSpeed = math.max(meterCfg.MaxSpeed, 1)
	local notch = Instance.new("Frame")
	notch.Name = "DrainFloor"
	notch.AnchorPoint = Vector2.new(0.5, 0)
	notch.Position = UDim2.fromScale(meterCfg.DrainAboveSpeed / topSpeed, 0)
	notch.Size = UDim2.new(0, 2, 1, 0)
	notch.BackgroundColor3 = colour("ink.950")
	notch.BorderSizePixel = 0
	notch.ZIndex = 2
	notch.Parent = bar

	local tick = Instance.new("Frame")
	tick.Name = "RealSpeed"
	tick.AnchorPoint = Vector2.new(0.5, 0.5)
	tick.Position = UDim2.fromScale(0, 0.5)
	tick.Size = UDim2.fromOffset(3, b.Height + 8)
	tick.BackgroundColor3 = colour("danger.600")
	tick.BorderSizePixel = 0
	tick.ZIndex = 3
	tick.Parent = bar

	local function devLine(name: string, tone: string): TextLabel
		local label = InterimHud.label(gui, name, "", spec.Text.Body, tone)
		label.TextStrokeTransparency = 0.3
		label.TextStrokeColor3 = colour("ink.950")
		label.TextTruncate = Enum.TextTruncate.None
		label.Visible = developer
		label:SetAttribute("UICheckIgnore", true) -- developer's readouts: Studio and admins only
		return label
	end

	local numbers = devLine("MeterNumbers", "ivory.50")
	numbers.Parent = bar
	numbers.AnchorPoint = Vector2.new(0.5, 1)
	numbers.Position = UDim2.new(0.5, 0, 0, -4)
	numbers.Size = UDim2.fromOffset(b.Width + 160, 18)
	numbers.TextXAlignment = Enum.TextXAlignment.Center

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
		return
	end
	-- THE MOVE LINE: what is charging and how far, blocking, your own airtime, and for a moment the last block,
	-- counter or miss. BLOODLUST toward each fighter on the right edge, and "G!" while a finisher is open on them.
	local status = devLine("MoveState", "coral.500")
	status.Parent = bar
	status.AnchorPoint = Vector2.new(0.5, 1)
	status.Position = UDim2.new(0.5, 0, 0, -24)
	status.Size = UDim2.fromOffset(b.Width + 160, 18)
	status.TextXAlignment = Enum.TextXAlignment.Center

	local lust = devLine("Bloodlust", "danger.600")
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
end

return InterimHudController
