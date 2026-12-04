--!strict
-- FeelTab - the admin panel's Feel tab (design/feel-panel-plan.md): combat and movement numbers on sliders, changed
-- while you play, with two saved sets (A and B) swapped by a key and compared blind, and any set as text to copy.
-- AdminController builds it with the panel's own pieces (`ui`). The numbers in force are always the server's
-- (FeelController): this only asks for a set and shows the one that is playing.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local FeelConfig = require(ReplicatedStorage.Shared.Config.Feel)
local Feel = require(ReplicatedStorage.Shared.Core.Feel)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local HudTheme = require(script.Parent.HudTheme)

local cfg: any = FeelConfig
local C = HudTheme.Colour
local GOOD = C.Muted
local BAD = Color3.fromRGB(255, 110, 100)
local SMALL = 16
local BADGE = 30 -- read at a glance in a fight

local FeelTab = {}

function FeelTab.build(ui: any)
	local player = Players.LocalPlayer
	local page = ui.page
	local feel = Knit.GetController("FeelController")
	local defaults = feel.Defaults
	local saved: { [string]: string } = {} -- A and B, as text
	local blind: string? = nil -- in a blind test: the set that is called 1
	local verdict = ""

	local function number(item: any, value: number): string
		local shown = if item.step < 0.1
			then string.format("%.2f", value)
			else string.format("%.0f", value)
		return if item.unit == "" then shown else `{shown} {item.unit}`
	end
	local function playing(): string?
		return Feel.slotOf(feel:Text(), saved.A, saved.B)
	end
	-- What a saved set is called now: its letter, or in a blind test 1 or 2.
	local function called(slot: string): string
		return if blind == nil then slot elseif slot == blind then "1" else "2"
	end
	local function ask(text: string)
		ui.send("feel.set", text)
	end
	local function busy(): boolean
		if blind ~= nil then
			ui.say("finish the blind test first")
			return true
		end
		return false
	end

	-- which saved set is playing, on the ADMIN button's right, so it can be read in a fight
	local badge = ui.text(ui.opener, "", BADGE, true) :: TextLabel
	badge.Name = "FeelPlaying"
	badge.Position = UDim2.new(1, 10, 0, 0)
	badge.Size = UDim2.new(0, 190, 1, 0)
	badge.TextStrokeTransparency = 0.4
	badge.Visible = false
	local function showBadge()
		local slot = playing()
		badge.Visible = saved.A ~= nil and saved.B ~= nil
		badge.Text = if slot then `Feel {called(slot)}` else "Feel: other"
	end

	local function swap()
		if not saved.A or not saved.B then
			ui.say("save an A and a B first")
			return
		end
		ask(if playing() == "A" then saved.B else saved.A)
	end
	local found, keyCode = pcall(function()
		return (Enum.KeyCode :: any)[cfg.SwapKey]
	end)
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if
			found
			and input.KeyCode == keyCode
			and not processed
			and UserInputService:GetFocusedTextBox() == nil
			and saved.A
			and saved.B
		then
			swap()
		end
	end)

	ui.info(page, function()
		return "Changes the numbers for everyone in this server. Your next punch or dash uses them."
	end)

	for index, group in cfg.Groups do
		ui.heading(page, group.name)
		for _, item in group.items do
			ui.slider(page, item.name, item.min, item.max, item.step, function()
				return if blind then item.min else feel:Set()[item.path] or defaults[item.path]
			end, function(v: number)
				if blind then
					return "hidden"
				end
				local own = defaults[item.path]
				return if math.abs(v - own) < 1e-4
					then number(item, v)
					else `{number(item, v)} (game {number(item, own)})`
			end, function(v: number)
				if not busy() then
					local set = table.clone(feel:Set())
					set[item.path] = v
					-- read back, so the game's own value is left out and the text is the server's own
					ask(Feel.format(cfg, Feel.parse(cfg, defaults, Feel.format(cfg, set)) or {}))
				end
				ui.refresh()
			end)
		end
		if index == 1 then
			local line: TextLabel
			line = ui.info(page, function()
				if blind then
					return ""
				end
				local class = Moves.class(CombatConfig.Classes, player:GetAttribute("HT_Class"))
				local state, value = Feel.combo(cfg, CombatConfig, class)
				if line then
					line.TextColor3 = if state == "ok" then GOOD else BAD
				end
				return if state == "escape"
					then string.format(
						"Too slow: they get free %.2f s before your last hit lands.",
						-value
					)
					elseif state == "fast" then string.format(
						"Too fast: a punch every %.2f s. Mashing for long, the server drops some.",
						value
					)
					else string.format("The combo holds, with %.2f s to spare.", value)
			end)
		end
	end
	ui.button(page, "Reset all", function()
		if not busy() then
			ask("")
		end
	end)

	-- A AND B -----------------------------------------------------------------------------------------------------------
	ui.heading(page, `Compare ({cfg.SwapKey} swaps in a fight)`)
	ui.info(page, function()
		showBadge()
		local slot = playing()
		local now = if slot
			then `Playing: {called(slot)}.`
			elseif feel:Text() == "" then "Playing: the game's own numbers."
			else "Playing: changes you haven't saved."
		return if verdict ~= "" then `{now} {verdict}` else now
	end)
	for _, slot in { "A", "B" } do
		ui.button(page, `Save as {slot}`, function()
			if not busy() then
				saved[slot] = feel:Text()
				verdict = ""
				ui.say(`saved as {slot}`)
				ui.refresh()
			end
		end)
	end
	ui.button(page, "Swap", swap)
	ui.button(page, "Blind test", function()
		if busy() then
			return
		elseif not saved.A or not saved.B then
			ui.say("save an A and a B first")
		elseif saved.A == saved.B then
			ui.say("A and B are the same numbers")
		else
			local random = Random.new()
			blind = if random:NextInteger(0, 1) == 0 then "A" else "B"
			verdict = `Blind test: swap with {cfg.SwapKey}, then choose below.`
			ask(if random:NextInteger(0, 1) == 0 then saved.A else saved.B)
			ui.refresh()
		end
	end)
	local function finish(choice: string?)
		local first = blind
		if first == nil then
			ui.say("no blind test is on")
			return
		end
		local second = if first == "A" then "B" else "A"
		local liked = if choice == "1" then first elseif choice == "2" then second else nil
		blind = nil
		verdict =
			`{if liked then `You liked {liked}` else "You couldn't tell"}: 1 was {first}, 2 was {second}.`
		print(`[Feel] blind test: {verdict}`)
		for _, slot in { "A", "B" } do
			local set = Feel.parse(cfg, defaults, saved[slot]) or {}
			print(`[Feel] {slot}: {Feel.format(cfg, set, slot)}`)
		end
		ui.refresh()
	end
	ui.button(page, "1 is better", function()
		finish("1")
	end)
	ui.button(page, "2 is better", function()
		finish("2")
	end)
	ui.button(page, "Can't tell", function()
		finish(nil)
	end)

	-- TEXT --------------------------------------------------------------------------------------------------------------
	ui.heading(page, "Copy (Ctrl+C) or paste a set")
	local function box(name: string, hint: string, height: number): TextBox
		local b = Instance.new("TextBox")
		b.Name = name
		b.LayoutOrder = ui.nextOrder()
		b.Size = UDim2.new(1, 0, 0, height)
		b.BackgroundColor3 = C.PanelRaised
		b.TextColor3 = C.Text
		b.PlaceholderText = hint
		b.PlaceholderColor3 = C.Muted
		b.FontFace = badge.FontFace
		b.TextSize = SMALL
		b.TextXAlignment = Enum.TextXAlignment.Left
		b.TextWrapped = true
		b.ClearTextOnFocus = false
		b.Text = ""
		b.Parent = page
		ui.corner(b, 5)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, 8)
		pad.PaddingRight = UDim.new(0, 8)
		pad.Parent = b
		return b
	end
	local nameBox = box("FeelName", "a name for it", 32)
	local textBox = box("FeelText", "the set's text", 96)
	textBox.MultiLine = true
	textBox.TextYAlignment = Enum.TextYAlignment.Top
	textBox.ClipsDescendants = true

	local function copy(text: string?, name: string)
		if busy() then
			return
		elseif text == nil then
			ui.say(`nothing is saved as {name}`)
			return
		end
		local label = if nameBox.Text ~= "" then nameBox.Text else name
		local line = Feel.format(cfg, Feel.parse(cfg, defaults, text) or {}, label)
		textBox.Text = line
		print(`[Feel] {line}`)
		textBox:CaptureFocus()
		task.defer(function()
			textBox.SelectionStart = 1
			textBox.CursorPosition = #textBox.Text + 1
		end)
		ui.say("selected: press Ctrl+C, then paste it to Claude")
	end
	ui.button(page, "Copy current", function()
		copy(feel:Text(), "current")
	end)
	ui.button(page, "Load text", function()
		if busy() then
			return
		end
		local set, name = Feel.parse(cfg, defaults, textBox.Text)
		if set then
			nameBox.Text = name
			ask(Feel.format(cfg, set))
		else
			ui.say(name)
		end
	end)
	ui.button(page, "Copy A", function()
		copy(saved.A, "A")
	end)
	ui.button(page, "Copy B", function()
		copy(saved.B, "B")
	end)

	workspace:GetAttributeChangedSignal("HT_Feel"):Connect(function()
		ui.refresh()
	end)
end

return FeelTab
