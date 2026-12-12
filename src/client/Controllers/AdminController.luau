--!strict
-- AdminController - the owner's admin panel (owner 2026-11-27: "Yes, all of it"), for looking at maps in Studio.
--
-- Built ONLY for a player the server marked (player attribute HT_Admin: Config/Admin's UserId, or anyone in a Studio
-- play test); nobody else's client ever makes it. P (Config/Admin.Key) or the ADMIN button bottom-left (the old SOUNDS
-- (P) spot; the sound picker is a button in the Test tab now) opens and closes it. Everything that changes the game goes to AdminService as AdminCommand, which checks it all again; the panel
-- shows the state the server sends back (AdminState).
--
-- ONLY THIS CLIENT: fly and noclip, the walk speed, the free camera, hiding the HUD and the fighters, the look checks
-- and the stats overlay. A look check hides things on this client only (parts, Decals and Textures by their
-- LocalTransparencyModifier; Beams, particle emitters and trails taken out and put back), and puts back exactly what
-- it took when switched off. A map change rebuilds the map and its lighting, so every check is applied again to the
-- new map. The phone path hides what MapEnvironments `phoneHide` names, as a phone does (a phone ALSO keeps fewer
-- creatures; that part can't be shown here). The lowest-quality preview is an APPROXIMATION (no shadows, no bloom,
-- sun rays or distance blur, plus the phone path); the real check is Studio's own quality stepped down to Level 1 in a
-- play test (Haymaker Tussle/LESSONS.md).
--
-- THE LOOK OF IT: a plain owner's tool (not the game's UI), made a lot bigger (owner 2026-11-27): it fills the left
-- side from under the fighters' row down to the bottom-left corner (Config/Admin.Panel), with no blur behind it (the
-- map stays sharp to look at). Opens and closes with a short slide (none with Reduced Motion).
-- A fourth tab, Feel (2026-12-03): combat and movement numbers changed while you play (Ui/FeelTab).
-- MADE SIMPLER (owner 2026-11-28, his pick B from work/map2s-3/admin_options_sheet.jpg): three tabs, Play (the round,
-- the NPCs, you), View (the map, the camera, the looks) and Test (speed, sounds); every button and switch is a one-line
-- tile, two to a row; the map life list is folded behind one tile.

local CollectionService = game:GetService("CollectionService")
local ContextActionService = game:GetService("ContextActionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Stats = game:GetService("Stats")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local AdminConfig = require(ReplicatedStorage.Shared.Config.Admin)
local FeelLogConfig = require(ReplicatedStorage.Shared.Config.FeelLog)
local Envs = require(ReplicatedStorage.Shared.Config.MapEnvironments)
local Admin = require(ReplicatedStorage.Shared.Core.Admin)
local Round = require(ReplicatedStorage.Shared.Core.Round)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Net = require(ReplicatedStorage.Shared.Net)
local Typography = require(ReplicatedStorage.Shared.Typography)
local HudTheme = require(script.Parent.Parent.Ui.HudTheme)
local FeelTab = require(script.Parent.Parent.Ui.FeelTab)
local SoundPicker = require(script.Parent.Parent.Ui.SoundPicker)

local cfg: any = AdminConfig
local C = HudTheme.Colour
local GUI_NAME = "HT_Admin"
local MARKS_NAME = "HT_AdminMarks"
local SINK_ACTION = "HT_AdminFreeCamKeys"
local FREECAM_STEP = "HT_AdminFreeCam"
local MOVE_STEP = "HT_AdminMove"
local FONT = Typography.face(Typography.Roles.Label)
local FONT_BOLD = Typography.face(Typography.Roles.Button)
local MONO = Font.new(Typography.FAMILIES.mono, Enum.FontWeight.Medium)
local P: any = cfg.Panel
local TEXT = P.Text
local SMALL = P.Small
local ROW = P.Row

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end
local ON = rgb(cfg.Colours.On)

-- HT_Life's pieces, as the panel names them (anything else shows by its own name). Fx's attachments are grouped by
-- the word their names start with; Fall* and Mist* are the waterfalls, which have their own switch.
local LIFE_NAMES: { [string]: string } = {
	Butterflies = "Butterflies",
	Bees = "Bees",
	Birds = "Birds",
	Animals = "Animals",
	Balloons = "Balloons",
	Rim = "Vines and roots",
	Puffs = "Dandelions",
	Static = "Still pieces",
	Petals = "Petals",
	["Fx:Splash"] = "Pond splashes",
	["Fx:Seeds"] = "Dandelion seeds",
	["Fx:Smoke"] = "Chimney smoke",
}
local WATERFALL_PREFIXES = { Fall = true, Mist = true }

local AdminController = Knit.CreateController({
	Name = "AdminController",
})

type State = { [string]: any }

function AdminController:KnitStart()
	local player = Players.LocalPlayer
	local built = false
	local function maybeBuild()
		if built or player:GetAttribute("HT_Admin") ~= true then
			return
		end
		built = true
		self:_build(player)
	end
	player:GetAttributeChangedSignal("HT_Admin"):Connect(maybeBuild)
	maybeBuild()
end

function AdminController:_build(player: Player)
	local command = Net.client("AdminCommand")
	local stateRemote = Net.client("AdminState")
	if not command or not stateRemote then
		return
	end
	local playerGui = player:WaitForChild("PlayerGui")
	local mapState = ReplicatedStorage:WaitForChild("HT_MapState") :: Folder
	local roundState = ReplicatedStorage:WaitForChild("HT_RoundState", 10) :: Folder?

	local state: State = {}
	local refreshers: { () -> () } = {}
	local status: TextLabel
	local function refresh()
		for _, f in refreshers do
			f()
		end
	end
	local function say(line: string?)
		if line and line ~= "" and status then
			status.Text = line
		end
	end
	local function send(name: string, value: any?)
		if value == nil then
			command:FireServer(name)
		else
			command:FireServer(name, value)
		end
	end
	local rebuildDynamic: () -> () = function() end
	stateRemote.OnClientEvent:Connect(function(incoming: State, line: string?)
		if type(incoming) == "table" then
			state = incoming
		end
		say(line)
		rebuildDynamic()
		refresh()
	end)

	-- THE GUI ---------------------------------------------------------------------------------------------------------
	local gui = Instance.new("ScreenGui")
	gui.Name = GUI_NAME
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
	gui.DisplayOrder = 60

	local root = Instance.new("Frame")
	root.Name = "Root"
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, 1)
	root.Parent = gui
	-- the HUD's scale on each piece, about its own anchor (a UIScale on the full-screen root shrinks everything
	-- toward the top-left corner)
	local scales: { UIScale } = {}
	local function scaled(piece: GuiObject)
		local s = Instance.new("UIScale")
		s.Parent = piece
		table.insert(scales, s)
	end

	local function corner(parent: Instance, radius: number)
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0, radius)
		c.Parent = parent
	end
	local function text(parent: Instance, words: string, size: number?, bold: boolean?): TextLabel
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.FontFace = if bold then FONT_BOLD else FONT
		t.TextSize = size or TEXT
		t.TextColor3 = C.Text
		t.TextXAlignment = Enum.TextXAlignment.Left
		t.TextWrapped = true
		t.Text = words
		t.Parent = parent
		return t
	end

	-- the ADMIN button: bottom-left, in the old SOUNDS (P) spot, and P opens it (owner 2026-11-27: "replace it with
	-- the p (sounds) thing"; the sound picker is a button inside the panel now)
	local edge = HudTheme.Size.Edge
	local currentScale = 1
	local opener = Instance.new("TextButton")
	opener.Name = "Opener"
	opener.AnchorPoint = Vector2.new(0, 1)
	opener.Position = UDim2.new(0, edge, 1, -edge)
	opener.Size = UDim2.fromOffset(P.Button[1], P.Button[2])
	opener.BackgroundColor3 = C.Panel
	opener.BackgroundTransparency = HudTheme.Transparency.Panel
	opener.AutoButtonColor = true
	opener.FontFace = FONT_BOLD
	opener.TextSize = SMALL
	opener.TextColor3 = C.Text
	opener.Text = `ADMIN ({cfg.Key})`
	opener.Parent = root
	scaled(opener)
	corner(opener, 6)

	-- Beside the interim strip (the owner's answer, 2026-12-11, design/hud-area1-plan.md section 7): its left edge
	-- 8 px right of the strip, its bottom level with the strip's, on every device. The bottom left is where the chat
	-- goes on a computer. Until the strip exists it keeps the old bottom-left spot.
	local stripWatch: { RBXScriptConnection } = {}
	local function placeOpener()
		local hud = playerGui:FindFirstChild("HT_InterimHud")
		local strip = hud and hud:FindFirstChild("Strip")
		if not (strip and strip:IsA("GuiObject")) then
			opener.Position = UDim2.new(0, edge, 1, -edge)
			return
		end
		local at = strip.AbsolutePosition - root.AbsolutePosition
		opener.Position =
			UDim2.fromOffset(at.X + strip.AbsoluteSize.X + 8, at.Y + strip.AbsoluteSize.Y)
	end
	local function watchStrip()
		for _, c in stripWatch do
			c:Disconnect()
		end
		table.clear(stripWatch)
		local hud = playerGui:FindFirstChild("HT_InterimHud")
		local strip = hud and hud:FindFirstChild("Strip")
		if strip and strip:IsA("GuiObject") then
			table.insert(
				stripWatch,
				strip:GetPropertyChangedSignal("AbsolutePosition"):Connect(placeOpener)
			)
			table.insert(
				stripWatch,
				strip:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeOpener)
			)
		end
		placeOpener()
	end
	playerGui.ChildAdded:Connect(function(child)
		if child.Name == "HT_InterimHud" then
			task.defer(watchStrip)
		end
	end)
	root:GetPropertyChangedSignal("AbsolutePosition"):Connect(placeOpener)
	task.defer(watchStrip)

	-- Roblox's chat hides while the panel is open and comes back when it closes (the owner's answer, 2026-12-11).
	local function chatShown(on: boolean)
		pcall(function()
			local window = TextChatService:FindFirstChildOfClass("ChatWindowConfiguration")
			if window then
				window.Enabled = on
			end
		end)
	end

	-- a plain Frame, never a CanvasGroup (UI Map: a CanvasGroup draws its lettering soft when scaled)
	local shownAt = UDim2.new(0, edge, 1, -edge)
	local function hiddenAt(): UDim2
		return UDim2.new(0, -math.ceil(P.Width * currentScale) - 20, 1, -edge)
	end
	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0, 1)
	panel.Position = hiddenAt()
	panel.Size = UDim2.fromOffset(P.Width, P.Height)
	panel.BackgroundColor3 = C.Panel
	panel.BackgroundTransparency = HudTheme.Transparency.Panel
	panel.Visible = false
	panel.Parent = root
	scaled(panel)
	corner(panel, 8)

	local header = text(panel, "ADMIN PANEL", TEXT, true)
	header.Position = UDim2.fromOffset(12, 6)
	header.Size = UDim2.new(1, -24 - P.Header, 0, P.Header - 12)
	local close = Instance.new("TextButton")
	close.Name = "Close"
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.new(1, -8, 0, 6)
	close.Size = UDim2.fromOffset(P.Header - 12, P.Header - 12)
	close.BackgroundColor3 = C.PanelRaised
	close.FontFace = FONT_BOLD
	close.TextSize = SMALL
	close.TextColor3 = C.Text
	close.Text = "X"
	close.Parent = panel
	corner(close, 5)

	local tabBar = Instance.new("Frame")
	tabBar.Name = "Tabs"
	tabBar.BackgroundTransparency = 1
	tabBar.Position = UDim2.fromOffset(8, P.Header)
	tabBar.Size = UDim2.new(1, -16, 0, P.Tabs)
	tabBar.Parent = panel
	local tabLayout = Instance.new("UIListLayout")
	tabLayout.FillDirection = Enum.FillDirection.Horizontal
	tabLayout.Padding = UDim.new(0, 3)
	tabLayout.SortOrder = Enum.SortOrder.LayoutOrder
	tabLayout.Parent = tabBar

	status = text(panel, "Ready.", SMALL)
	status.Name = "Status"
	status.TextColor3 = C.Muted
	status.AnchorPoint = Vector2.new(0, 1)
	status.Position = UDim2.new(0, 12, 1, -4)
	status.Size = UDim2.new(1, -24, 0, P.Status)
	status.TextYAlignment = Enum.TextYAlignment.Center

	local pages: { [string]: ScrollingFrame } = {}
	local tabButtons: { [string]: TextButton } = {}
	local function showTab(name: string)
		for key, page in pages do
			page.Visible = key == name
			tabButtons[key].BackgroundColor3 = if key == name then C.Accent else C.PanelRaised
			tabButtons[key].TextColor3 = if key == name then C.OnAccent else C.Text
		end
	end
	local function page(name: string, order: number): ScrollingFrame
		local tab = Instance.new("TextButton")
		tab.Name = name
		tab.LayoutOrder = order
		tab.Size = UDim2.new(1 / 4, -3, 1, 0)
		tab.BackgroundColor3 = C.PanelRaised
		tab.AutoButtonColor = true
		tab.FontFace = FONT_BOLD
		tab.TextSize = SMALL - 1
		tab.TextColor3 = C.Text
		tab.Text = name
		tab.Parent = tabBar
		corner(tab, 4)
		local list = Instance.new("ScrollingFrame")
		list.Name = name
		list.BackgroundTransparency = 1
		list.BorderSizePixel = 0
		list.Position = UDim2.fromOffset(10, P.Header + P.Tabs + 10)
		list.Size = UDim2.new(1, -20, 1, -(P.Header + P.Tabs + 10) - P.Status - 8)
		list.CanvasSize = UDim2.new()
		list.AutomaticCanvasSize = Enum.AutomaticSize.Y
		list.ScrollBarThickness = 6
		list.ScrollingDirection = Enum.ScrollingDirection.Y
		list.Visible = false
		list.Parent = panel
		local layout = Instance.new("UIListLayout")
		layout.Padding = UDim.new(0, 4)
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Parent = list
		local pad = Instance.new("UIPadding")
		pad.PaddingRight = UDim.new(0, 6)
		pad.Parent = list
		pages[name] = list
		tabButtons[name] = tab
		tab.Activated:Connect(function()
			showTab(name)
		end)
		return list
	end

	local order = 0
	local function nextOrder(): number
		order += 1
		return order
	end
	-- SIMPLER (owner 2026-11-28, his pick B from work/map2s-3/admin_options_sheet.jpg): every button and switch is a
	-- one-line tile, two to a row; a page's headings, notes and sliders stay full width and start a new row of tiles
	local gridFor: { [Instance]: Frame } = {}
	local function tileHolder(parent: Instance): Instance
		if not parent:IsA("ScrollingFrame") then
			return parent -- a list frame (maps, spots, map life) has its own grid
		end
		local g = gridFor[parent]
		if not g then
			local f = Instance.new("Frame")
			f.Name = "Tiles"
			f.BackgroundTransparency = 1
			f.LayoutOrder = nextOrder()
			f.Size = UDim2.new(1, 0, 0, 0)
			f.AutomaticSize = Enum.AutomaticSize.Y
			f.Parent = parent
			local grid = Instance.new("UIGridLayout")
			grid.CellSize = UDim2.new(0.5, -3, 0, ROW)
			grid.CellPadding = UDim2.fromOffset(6, 6)
			grid.SortOrder = Enum.SortOrder.LayoutOrder
			grid.Parent = f
			gridFor[parent] = f
			g = f
		end
		return g :: Frame
	end
	local function heading(parent: Instance, words: string)
		gridFor[parent] = nil
		local t = text(parent, words, SMALL, true)
		t.TextColor3 = C.Muted
		t.LayoutOrder = nextOrder()
		t.Size = UDim2.new(1, 0, 0, SMALL + 10)
		t.TextYAlignment = Enum.TextYAlignment.Bottom
	end
	local function info(parent: Instance, get: () -> string)
		gridFor[parent] = nil
		local t = text(parent, "", SMALL)
		t.LayoutOrder = nextOrder()
		t.Size = UDim2.new(1, 0, 0, 0)
		t.AutomaticSize = Enum.AutomaticSize.Y
		t.TextColor3 = C.Muted
		table.insert(refreshers, function()
			t.Text = get()
		end)
		t.Text = get()
		return t
	end
	local function button(parent: Instance, words: string, onClick: () -> ()): TextButton
		local b = Instance.new("TextButton")
		b.Name = string.sub(string.gsub(words, "[^%w]", ""), 1, 40) -- a findable name (play tests click by path)
		b.LayoutOrder = nextOrder()
		b.Size = UDim2.new(1, 0, 0, ROW)
		b.BackgroundColor3 = C.PanelRaised
		b.AutoButtonColor = true
		b.FontFace = FONT_BOLD
		b.TextSize = TEXT - 2
		b.TextColor3 = C.Text
		b.TextXAlignment = Enum.TextXAlignment.Left
		b.Text = "  " .. words
		b.TextTruncate = Enum.TextTruncate.AtEnd
		b.Parent = tileHolder(parent)
		corner(b, 6)
		b.Activated:Connect(onClick)
		return b
	end
	-- a switch: the row's right end says ON or OFF in its colour
	local function toggle(parent: Instance, words: string, get: () -> boolean, set: (boolean) -> ())
		local b = button(parent, words, function() end)
		local pill = Instance.new("TextLabel")
		pill.AnchorPoint = Vector2.new(1, 0.5)
		pill.Position = UDim2.new(1, -6, 0.5, 0)
		pill.Size = UDim2.fromOffset(ROW, ROW - 14)
		pill.FontFace = FONT_BOLD
		pill.TextSize = SMALL - 1
		pill.Parent = b
		corner(pill, 4)
		local function show()
			local on = get()
			pill.Text = if on then "ON" else "OFF"
			pill.BackgroundColor3 = if on then ON else C.Track
			pill.TextColor3 = if on then C.OnAccent else C.Muted
		end
		b.Activated:Connect(function()
			set(not get())
			show()
		end)
		table.insert(refreshers, show)
		show()
		return b
	end
	-- a slider: drag the bar; `onCommit` runs when it's let go (one request, not one per frame)
	local function slider(
		parent: Instance,
		words: string,
		min: number,
		max: number,
		step: number,
		get: () -> number,
		label: (number) -> string,
		onCommit: (number) -> ()
	)
		gridFor[parent] = nil
		local holder = Instance.new("Frame")
		holder.LayoutOrder = nextOrder()
		holder.Size = UDim2.new(1, 0, 0, ROW + 16)
		holder.BackgroundColor3 = C.PanelRaised
		holder.Parent = parent
		corner(holder, 5)
		local caption = text(holder, words, SMALL)
		caption.Position = UDim2.fromOffset(10, 4)
		caption.Size = UDim2.new(1, -20, 0, SMALL + 6)
		local track = Instance.new("TextButton")
		track.Text = ""
		track.AutoButtonColor = false
		track.BackgroundColor3 = C.Track
		track.Position = UDim2.new(0, 10, 0, SMALL + 18)
		track.Size = UDim2.new(1, -20, 0, 10)
		track.Parent = holder
		corner(track, 3)
		local fill = Instance.new("Frame")
		fill.BackgroundColor3 = C.Accent
		fill.BorderSizePixel = 0
		fill.Size = UDim2.fromScale(0, 1)
		fill.Parent = track
		corner(fill, 3)
		local value = get()
		local dragging = false
		local function show(v: number)
			fill.Size = UDim2.fromScale((v - min) / (max - min), 1)
			caption.Text = `{words}: {label(v)}`
		end
		local function at(x: number): number
			local share =
				math.clamp((x - track.AbsolutePosition.X) / math.max(track.AbsoluteSize.X, 1), 0, 1)
			return math.clamp(math.floor((min + share * (max - min)) / step + 0.5) * step, min, max)
		end
		track.InputBegan:Connect(function(input: InputObject)
			if
				input.UserInputType == Enum.UserInputType.MouseButton1
				or input.UserInputType == Enum.UserInputType.Touch
			then
				dragging = true
				value = at(input.Position.X)
				show(value)
			end
		end)
		UserInputService.InputChanged:Connect(function(input: InputObject)
			if
				dragging
				and (
					input.UserInputType == Enum.UserInputType.MouseMovement
					or input.UserInputType == Enum.UserInputType.Touch
				)
			then
				value = at(input.Position.X)
				show(value)
			end
		end)
		UserInputService.InputEnded:Connect(function(input: InputObject)
			if
				dragging
				and (
					input.UserInputType == Enum.UserInputType.MouseButton1
					or input.UserInputType == Enum.UserInputType.Touch
				)
			then
				dragging = false
				onCommit(value)
			end
		end)
		table.insert(refreshers, function()
			if not dragging then
				value = get()
				show(value)
			end
		end)
		show(value)
	end

	-- opening and closing: a short slide in from the left edge and back out (nothing just vanishes)
	local open = false
	local placeStats: () -> () = function() end
	local function setOpen(on: boolean)
		open = on
		-- Reduced Motion (Roblox's setting): no slide, it's just there
		local seconds = if GuiService.ReducedMotionEnabled then 0 else cfg.Panel.Open
		local slide = TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		if on then
			panel.Visible = true
			panel.Position = hiddenAt()
			TweenService:Create(panel, slide, { Position = shownAt }):Play()
			opener.Visible = false
			chatShown(false)
			placeStats()
			send("state")
		else
			local tween = TweenService:Create(panel, slide, { Position = hiddenAt() })
			tween:Play()
			tween.Completed:Connect(function()
				if not open then
					panel.Visible = false
					opener.Visible = true
					chatShown(true)
					placeStats()
				end
			end)
		end
	end
	opener.Activated:Connect(function()
		setOpen(true)
	end)
	close.Activated:Connect(function()
		setOpen(false)
	end)
	local found, keyCode = pcall(function()
		return (Enum.KeyCode :: any)[cfg.Key]
	end)
	local panelKey = if found and keyCode then keyCode else Enum.KeyCode.P
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if
			input.KeyCode == panelKey and not (processed and UserInputService:GetFocusedTextBox())
		then
			setOpen(not open)
		end
	end)

	local function layout()
		local camera = workspace.CurrentCamera
		local view = if camera then camera.ViewportSize else HudTheme.Scale.Reference
		-- as big as the band from P.Top (the fighters' row and the cog stay clear) down to the bottom edge allows, at
		-- most P.MaxScale, and its right edge left of the bottom HUD (the skill tiles and the dial): P.MaxWidth of the
		-- screen, P.MaxWidthTouch on a phone (its HUD never scales below 1, so it reaches further in)
		local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
		local share = if touch then P.MaxWidthTouch else P.MaxWidth
		local k = math.min(
			P.MaxScale,
			(view.Y * (1 - P.Top) - edge) / P.Height,
			(view.X * share - edge) / P.Width
		)
		for _, s in scales do
			s.Scale = k
		end
		currentScale = k
		if not open then
			panel.Position = hiddenAt()
		end
		placeStats()
	end
	local camera0 = workspace.CurrentCamera
	if camera0 then
		camera0:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
	layout()

	-- ROUND -----------------------------------------------------------------------------------------------------------
	local function roundAttr(name: string): any
		return roundState and roundState:GetAttribute(name)
	end
	local function timerLine(): string
		local phase = roundAttr("Phase") or state.phase or "?"
		local now = workspace:GetServerTimeNow()
		local held = roundAttr("Paused")
		local ends = roundAttr("CountdownEnd") or roundAttr("FightEnd")
		local timer = if type(held) == "number"
			then `held at {Admin.clock(held)}`
			elseif type(ends) == "number" then Admin.clock(Admin.left(ends, now))
			else "no countdown"
		local alive, total = roundAttr("Alive") or 0, roundAttr("Total") or 0
		local limit = state.fightLimit or 0
		local limitText = if limit > 0 then Admin.clock(limit) else "none"
		return `{phase}: {timer}. Standing {alive} of {total}. Fight limit: {limitText}.`
	end
	local roundPage = page("Play", 1) -- Play: the round, the NPCs, you
	heading(roundPage, "Round")
	info(roundPage, timerLine)
	button(roundPage, "Start now", function()
		send("round.start")
	end)
	button(roundPage, "Stop round", function()
		send("round.stop")
	end)
	toggle(roundPage, "Hold countdown", function()
		return state.paused == true
	end, function(on)
		send("round.pause", on)
	end)
	button(roundPage, "Restart round", function()
		send("round.restart")
	end)
	button(roundPage, "Next round", function()
		send("round.next")
	end)
	local limits = cfg.FightLimit
	slider(roundPage, "Round length", 0, limits.Max, limits.Step, function()
		return state.fightLimit or 0
	end, function(v)
		return if v <= 0 then "no limit" else Admin.clock(math.max(v, limits.Min))
	end, function(v)
		send("round.length", if v <= 0 then 0 else math.max(v, limits.Min))
	end)

	-- NPCs ------------------------------------------------------------------------------------------------------------
	local npcPage = roundPage
	heading(npcPage, "Fighters and NPCs")
	info(npcPage, function()
		return `NPCs here: {state.bots or 0}. Bot fill: {if state.fill == false then "off" else "on"}.`
	end)
	toggle(npcPage, "Bots passive", function()
		return state.passive == true
	end, function(on)
		send("npc.passive", on)
	end)
	toggle(npcPage, "Freeze all", function()
		return state.freeze == true
	end, function(on)
		send("npc.freeze", on)
	end)
	toggle(npcPage, "Bot fill", function()
		return state.fill ~= false
	end, function(on)
		send("npc.fill", on)
	end)
	local spawnCount = 5
	slider(npcPage, "How many to spawn", 1, cfg.MaxSpawn, 1, function()
		return spawnCount
	end, function(v)
		return tostring(v)
	end, function(v)
		spawnCount = v
	end)
	button(npcPage, "Spawn bots", function()
		say(`building {spawnCount} NPCs...`)
		send("npc.spawn", spawnCount)
	end)
	button(npcPage, "Remove bots", function()
		send("npc.clear")
	end)
	button(npcPage, "Reset stagger", function()
		send("stagger.reset")
	end)

	-- MAP -------------------------------------------------------------------------------------------------------------
	local mapPage = page("View", 2) -- View: the map, the camera, the looks
	heading(mapPage, "Map")
	info(mapPage, function()
		local id = state.map or ActiveArena.mapId() or "?"
		local entry: any = Envs.Maps[id]
		local name = if entry and entry.name then `{entry.name} ({id})` else id
		return `Up now: {name}. Locked: {state.lock or "no"}.`
	end)
	gridFor[mapPage] = nil
	local mapButtons = Instance.new("Frame")
	mapButtons.Name = "Maps"
	mapButtons.BackgroundTransparency = 1
	mapButtons.LayoutOrder = nextOrder()
	mapButtons.Size = UDim2.new(1, 0, 0, 0)
	mapButtons.AutomaticSize = Enum.AutomaticSize.Y
	mapButtons.Parent = mapPage
	local mapLayout = Instance.new("UIGridLayout")
	mapLayout.CellSize = UDim2.new(0.5, -3, 0, ROW)
	mapLayout.CellPadding = UDim2.fromOffset(6, 6)
	mapLayout.SortOrder = Enum.SortOrder.LayoutOrder
	mapLayout.Parent = mapButtons
	button(mapPage, "Reload map", function()
		send("map.reload")
	end)
	toggle(mapPage, "Keep map", function()
		return state.lock ~= nil
	end, function(on)
		send("map.lock", on)
	end)

	-- ME --------------------------------------------------------------------------------------------------------------
	local flying, noclip = false, false
	local walkOverride: number? = nil
	local mePage = roundPage
	heading(mePage, "You")
	toggle(mePage, "No knockout", function()
		return state.guard == true
	end, function(on)
		send("self.guard", on)
	end)
	toggle(mePage, "Bots ignore me", function()
		return state.ignore == true
	end, function(on)
		send("self.ignore", on)
	end)
	local setFly: (boolean) -> () = function() end
	local setNoclip: (boolean) -> () = function() end
	toggle(mePage, "Fly", function()
		return flying
	end, function(on)
		setFly(on)
	end)
	toggle(mePage, "Noclip", function()
		return noclip
	end, function(on)
		setNoclip(on)
	end)
	info(mePage, function()
		return "Fly: WASD, Space up, Ctrl down, Shift fast. Flying turns on no ring-out."
	end)
	slider(mePage, "Walk speed", 0, cfg.WalkSpeed.Max, cfg.WalkSpeed.Step, function()
		return walkOverride or 0
	end, function(v)
		local w = Admin.walkSpeed(cfg, v)
		return if w then `{w} studs/s` else "the game's own"
	end, function(v)
		walkOverride = Admin.walkSpeed(cfg, v)
		say(if walkOverride then `walk speed {walkOverride}` else "walk speed: the game's own")
	end)
	heading(mePage, "Teleport")
	gridFor[mePage] = nil
	local spotButtons = Instance.new("Frame")
	spotButtons.Name = "Spots"
	spotButtons.BackgroundTransparency = 1
	spotButtons.LayoutOrder = nextOrder()
	spotButtons.Size = UDim2.new(1, 0, 0, 0)
	spotButtons.AutomaticSize = Enum.AutomaticSize.Y
	spotButtons.Parent = mePage
	local spotLayout = mapLayout:Clone()
	spotLayout.Parent = spotButtons

	-- the map and spot buttons come from the server's state (whatever is in HT_Maps; the live map's spots)
	local lastMaps, lastSpots = "", ""
	rebuildDynamic = function()
		local mapKey, spotKey = "", ""
		for _, m in state.maps or {} do
			mapKey ..= m.id .. ","
		end
		for _, s in state.spots or {} do
			spotKey ..= s.id .. ","
		end
		if mapKey ~= lastMaps then
			lastMaps = mapKey
			for _, child in mapButtons:GetChildren() do
				if child:IsA("TextButton") then
					child:Destroy()
				end
			end
			for _, m in state.maps or {} do
				-- the map that's up says ON (as the mock); a click on another one switches to it
				toggle(mapButtons, m.name, function()
					return (state.map or ActiveArena.mapId()) == m.id
				end, function(on)
					if on then
						send("map.switch", m.id)
					end
				end)
			end
		end
		if spotKey ~= lastSpots then
			lastSpots = spotKey
			for _, child in spotButtons:GetChildren() do
				if child:IsA("TextButton") then
					child:Destroy()
				end
			end
			for _, s in state.spots or {} do
				button(spotButtons, s.name, function()
					send("self.teleport", s.id)
				end)
			end
		end
	end

	-- CAMERA ----------------------------------------------------------------------------------------------------------
	local freeOn, hudHidden, fightersHidden = false, false, false
	local setFree: (boolean) -> () = function() end
	local setHud: (boolean) -> () = function() end
	local camPage = mapPage
	heading(camPage, "Camera")
	toggle(camPage, "Free camera", function()
		return freeOn
	end, function(on)
		setFree(on)
	end)
	toggle(camPage, "Hide HUD", function()
		return hudHidden
	end, function(on)
		setHud(on)
	end)
	toggle(camPage, "Hide fighters", function()
		return fightersHidden
	end, function(on)
		fightersHidden = on
	end)
	info(camPage, function()
		return "Free camera: WASD move, E or Space up, Q or Ctrl down, hold right mouse to look, Shift fast, wheel speed."
	end)

	-- LOOK CHECKS -----------------------------------------------------------------------------------------------------
	-- Each check that hides map pieces is a key; holds[inst] counts the keys hiding it, so two checks never undo
	-- each other.
	local holds: { [Instance]: { count: number, parent: Instance? } } = {}
	local byKey: { [string]: { Instance } } = {}
	local function hold(key: string, inst: Instance)
		local h = holds[inst]
		if h then
			h.count += 1
		elseif inst:IsA("BasePart") or inst:IsA("Decal") then
			(inst :: any).LocalTransparencyModifier = 1
			holds[inst] = { count = 1 }
		elseif inst:IsA("Beam") or inst:IsA("ParticleEmitter") or inst:IsA("Trail") then
			holds[inst] = { count = 1, parent = inst.Parent }
			inst.Parent = nil
		else
			return
		end
		local list = byKey[key]
		if not list then
			list = {}
			byKey[key] = list
		end
		table.insert(list, inst)
	end
	local function holdAll(key: string, inst: Instance)
		hold(key, inst)
		for _, d in inst:GetDescendants() do
			hold(key, d)
		end
	end
	local function release(key: string)
		local list = byKey[key]
		byKey[key] = nil
		for _, inst in list or {} do
			local h = holds[inst]
			if h then
				h.count -= 1
				if h.count <= 0 then
					holds[inst] = nil
					local parent = h.parent
					if parent then
						if parent:IsDescendantOf(game) then
							inst.Parent = parent
						end
					else
						(inst :: any).LocalTransparencyModifier = 0
					end
				end
			end
		end
	end

	-- property overrides (Lighting): the value before, put back when the check is switched off
	local saved: { [string]: { { inst: Instance, prop: string, value: any } } } = {}
	local function override(key: string, inst: Instance, prop: string, value: any)
		local list = saved[key]
		if not list then
			list = {}
			saved[key] = list
		end
		table.insert(list, { inst = inst, prop = prop, value = (inst :: any)[prop] });
		(inst :: any)[prop] = value
	end
	local function restore(key: string)
		local list = saved[key]
		saved[key] = nil
		for i = #(list or {}), 1, -1 do
			local s = (list :: any)[i]
			if s.inst.Parent then
				(s.inst :: any)[s.prop] = s.value
			end
		end
	end

	local look = {
		shadows = true,
		post = true,
		blur = true,
		atmosphere = true,
		phone = false,
		waterfalls = true,
		studs = true,
		groundMap = true,
		grain = true,
		cloudShadows = true,
		ring = false,
		spawns = false,
	}
	local lifeOn: { [string]: boolean } = {}
	local lowest = false
	local beforeLowest: { [string]: boolean } = {}

	local function mapModel(): Model?
		local m = workspace:FindFirstChild("HT_Map")
		return if m and m:IsA("Model") then m else nil
	end
	local function entry(): any
		local id = mapState:GetAttribute("Map")
		return if type(id) == "string" then Envs.Maps[id] else nil
	end
	local function lifeKey(inst: Instance, life: Instance): string?
		if inst.Parent == life then
			return if inst.Name == "Fx" then nil else inst.Name
		end
		local fx = life:FindFirstChild("Fx")
		if fx and inst.Parent == fx then
			local word = string.match(inst.Name, "^(%a+)")
			if word and not WATERFALL_PREFIXES[word] then
				return `Fx:{word}`
			end
		end
		return nil
	end
	local function isWaterfall(name: string): boolean
		local word = string.match(name, "^(%a+)")
		return (word ~= nil and WATERFALL_PREFIXES[word] == true)
			or string.find(string.lower(name), "waterfall", 1, true) ~= nil
	end

	-- hides what a switched-off map check names, on the map that's up now
	local function applyMapChecks()
		for _, key in { "phone", "waterfalls", "studs", "groundMap", "grain", "cloudShadows" } do
			release(key)
		end
		for key in byKey do
			if string.sub(key, 1, 5) == "life:" then
				release(key)
			end
		end
		local m = mapModel()
		if not m then
			return
		end
		local e = entry()
		local life = m:FindFirstChild("HT_Life")
		local spinnerParts: { [string]: boolean } = {}
		for _, s in (e and e.spinners) or {} do
			for _, name in s.parts or {} do
				spinnerParts[name] = true
			end
		end
		for _, d in m:GetDescendants() do
			local name = d.Name
			if
				look.phone == true
				and e
				and e.phoneHide
				and (d:IsA("BasePart") or d:IsA("Decal"))
			then
				if not spinnerParts[name] and not (life and d:IsDescendantOf(life)) then
					for _, k in e.phoneHide do
						if string.find(name, k, 1, true) then
							hold("phone", d)
							break
						end
					end
				end
			end
			if not look.waterfalls and isWaterfall(name) then
				holdAll("waterfalls", d)
			end
			if d:IsA("Texture") then
				if not look.studs and name == "HT_FloorStuds" then
					hold("studs", d)
				elseif not look.groundMap and name == "HT_GroundMap" then
					hold("groundMap", d)
				elseif not look.grain and name == "HT_GrassGrain" then
					hold("grain", d)
				elseif not look.cloudShadows and name == "HT_CloudShadow" then
					hold("cloudShadows", d)
				end
			end
			if life then
				local k = lifeKey(d, life)
				if k and lifeOn[k] == false then
					holdAll("life:" .. k, d)
				end
			end
		end
	end

	local function applyLighting()
		for _, key in { "shadows", "post", "blur", "atmosphere" } do
			restore(key)
		end
		if not look.shadows then
			override("shadows", Lighting, "GlobalShadows", false)
		end
		for _, effect in Lighting:GetChildren() do
			if not look.post and (effect:IsA("BloomEffect") or effect:IsA("SunRaysEffect")) then
				override("post", effect, "Enabled", false)
			elseif not look.blur and effect:IsA("DepthOfFieldEffect") then
				override("blur", effect, "Enabled", false)
			elseif not look.atmosphere and effect:IsA("Atmosphere") then
				override("atmosphere", effect, "Density", 0)
				override("atmosphere", effect, "Haze", 0)
				override("atmosphere", effect, "Glare", 0)
			end
		end
	end

	-- the ring-out line, the floor's edge, the fall line, and the spawns: parts on this client only
	local marks: Folder? = nil
	local function drawMarks()
		if marks then
			marks:Destroy()
			marks = nil
		end
		if not (look.ring or look.spawns) or not ActiveArena.hasArena() then
			return
		end
		local folder = Instance.new("Folder")
		folder.Name = MARKS_NAME
		local a0 = ActiveArena.get()
		local cx, cy, cz = a0.CenterX, a0.CenterY, a0.CenterZ
		local function segment(p: Vector3, q: Vector3, colour: Color3, thick: number)
			local part = Instance.new("Part")
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = false
			part.Material = Enum.Material.Neon
			part.Color = colour
			part.Size = Vector3.new(thick, thick, (q - p).Magnitude + thick)
			part.CFrame = CFrame.lookAt((p + q) / 2, q)
			part.Parent = folder
		end
		local function oval(a: number, b: number, y: number, colour: Color3, thick: number)
			local points = Admin.ring(cx, cz, a, b, cfg.RingSegments)
			for i, p in points do
				local q = points[i % #points + 1]
				segment(Vector3.new(p.x, y, p.z), Vector3.new(q.x, y, q.z), colour, thick)
			end
		end
		local a, b = Round.semiAxes(a0)
		if look.ring then
			local margin = a0.PlayAreaMargin
			oval(a + margin, b + margin, cy + 0.4, rgb(cfg.Colours.RingOut), 0.8)
			oval(a, b, cy + 0.4, rgb(cfg.Colours.Edge), 0.5)
			oval(a + margin, b + margin, cy - a0.EliminationDepth, rgb(cfg.Colours.RingOut), 0.5)
		end
		if look.spawns then
			local colour = rgb(cfg.Colours.Spawn)
			oval(
				a0.SpawnSemiX or a0.SpawnRadius,
				a0.SpawnSemiZ or a0.SpawnRadius,
				cy + 0.3,
				colour,
				0.4
			)
			for _, s in Round.spawnPoints(a0, math.max(a0.SpawnCount, 1), 0) do
				local foot = Vector3.new(s.x, cy, s.z)
				-- a post (upright, so no lookAt straight up) and a short arm the way the fighter faces
				local post = Instance.new("Part")
				post.Anchored = true
				post.CanCollide = false
				post.CanQuery = false
				post.CanTouch = false
				post.CastShadow = false
				post.Material = Enum.Material.Neon
				post.Color = colour
				post.Size = Vector3.new(0.8, 7, 0.8)
				post.CFrame = CFrame.new(foot + Vector3.new(0, 3.5, 0))
				post.Parent = folder
				segment(
					foot + Vector3.new(0, 6, 0),
					foot + Vector3.new(s.faceX * 3, 6, s.faceZ * 3),
					colour,
					0.5
				)
			end
		end
		folder.Parent = workspace
		marks = folder
	end

	local function applyAll()
		applyLighting()
		applyMapChecks()
		drawMarks()
	end

	local lookPage = mapPage
	local function lookToggle(words: string, field: string, after: () -> ())
		toggle(lookPage, words, function()
			return (look :: any)[field] == true
		end, function(on)
			(look :: any)[field] = on
			after()
		end)
	end
	heading(lookPage, "Graphics")
	toggle(lookPage, "Low graphics", function()
		return lowest
	end, function(on)
		lowest = on
		if on then
			for _, f in { "shadows", "post", "blur", "phone" } do
				beforeLowest[f] = (look :: any)[f]
			end
			look.shadows, look.post, look.blur, look.phone = false, false, false, true
			say(
				"lowest-quality preview: an approximation; Editor Quality Level 1 is the real check"
			)
		else
			for f, v in beforeLowest do
				(look :: any)[f] = v
			end
		end
		applyAll()
		refresh()
	end)
	lookToggle("Phone path", "phone", applyMapChecks)
	lookToggle("Shadows", "shadows", applyLighting)
	lookToggle("Bloom, rays", "post", applyLighting)
	lookToggle("Blur", "blur", applyLighting)
	lookToggle("Atmosphere", "atmosphere", applyLighting)
	heading(lookPage, "Map pieces")
	lookToggle("Waterfalls", "waterfalls", applyMapChecks)
	lookToggle("Studs", "studs", applyMapChecks)
	lookToggle("Ground map", "groundMap", applyMapChecks)
	lookToggle("Grain", "grain", applyMapChecks)
	lookToggle("Cloud shadows", "cloudShadows", applyMapChecks)
	heading(lookPage, "Map life")
	local lifeOpen = false
	local lifeButtons: Frame
	toggle(lookPage, "Map life list", function()
		return lifeOpen
	end, function(on)
		lifeOpen = on
		lifeButtons.Visible = on
	end)
	gridFor[lookPage] = nil
	lifeButtons = Instance.new("Frame")
	lifeButtons.Name = "Life"
	lifeButtons.BackgroundTransparency = 1
	lifeButtons.LayoutOrder = nextOrder()
	lifeButtons.Size = UDim2.new(1, 0, 0, 0)
	lifeButtons.AutomaticSize = Enum.AutomaticSize.Y
	lifeButtons.Visible = false -- folded: the "Map life list" tile opens it
	lifeButtons.Parent = lookPage
	local lifeLayout = mapLayout:Clone()
	lifeLayout.Parent = lifeButtons
	local lifeNoteText = ""
	info(lookPage, function()
		return lifeNoteText
	end)
	heading(lookPage, "Marks")
	lookToggle("Ring-out line", "ring", drawMarks)
	lookToggle("Spawn points", "spawns", drawMarks)
	info(lookPage, function()
		return "Red: the ring-out line and the fall line below it. Yellow: the floor's edge. Green: the spawns."
	end)

	-- one switch per piece of the live map's HT_Life (Map 2's pieces show up by themselves when it has them)
	local function buildLifeToggles()
		for _, child in lifeButtons:GetChildren() do
			if child:IsA("TextButton") then
				child:Destroy()
			end
		end
		local m = mapModel()
		local life = m and m:FindFirstChild("HT_Life")
		local keys: { string } = {}
		local seen: { [string]: boolean } = {}
		if life then
			for _, d in life:GetDescendants() do
				local k = lifeKey(d, life)
				if k and not seen[k] then
					seen[k] = true
					table.insert(keys, k)
				end
			end
		end
		table.sort(keys)
		for _, k in keys do
			toggle(lifeButtons, LIFE_NAMES[k] or k, function()
				return lifeOn[k] ~= false
			end, function(on)
				lifeOn[k] = on
				applyMapChecks()
			end)
		end
		lifeNoteText = if #keys > 0
			then "Hidden pieces still move: their cost stays in the Test tab's map life line."
			else "This map has no map life."
		refresh()
	end

	-- PERFORMANCE -----------------------------------------------------------------------------------------------------
	local statsOn = false
	-- THE STATS BOX never covers the HUD (UI Map: nothing overlaps): with the panel open it sits inside it, above the
	-- status line (the page list gives up the room); closed, it sits just above the ADMIN button
	local statsHeight = cfg.Panel.Stats
	local overlay = text(root, "", SMALL)
	overlay.Name = "Stats"
	overlay.FontFace = MONO
	overlay.BackgroundColor3 = C.PanelRaised
	overlay.BackgroundTransparency = 0.1
	overlay.TextYAlignment = Enum.TextYAlignment.Top
	overlay.TextWrapped = false
	overlay.TextTruncate = Enum.TextTruncate.AtEnd
	overlay.Visible = false
	corner(overlay, 6)
	local overlayScale = Instance.new("UIScale")
	overlayScale.Parent = overlay
	local overlayPad = Instance.new("UIPadding")
	overlayPad.PaddingLeft = UDim.new(0, 8)
	overlayPad.PaddingTop = UDim.new(0, 4)
	overlayPad.Parent = overlay
	placeStats = function()
		local inside = open and statsOn
		for _, list in pages do
			list.Size = UDim2.new(
				1,
				-20,
				1,
				-(P.Header + P.Tabs + 10) - P.Status - 8 - (if inside then statsHeight else 0)
			)
		end
		if open then
			overlay.Parent = panel
			overlay.AnchorPoint = Vector2.new(0, 1)
			overlay.Position = UDim2.new(0, 10, 1, -P.Status - 6)
			overlay.Size = UDim2.new(1, -20, 0, statsHeight - 6)
			overlayScale.Scale = 1 -- the panel's own scale applies to it in there
		else
			overlay.Parent = root
			-- closed: just above the ADMIN button
			overlay.AnchorPoint = Vector2.new(0, 1)
			local above = edge + math.ceil(currentScale * (P.Button[2] + 8))
			overlay.Position = UDim2.new(0, edge, 1, -above)
			overlay.Size = UDim2.fromOffset(P.Width, statsHeight - 6)
			overlayScale.Scale = currentScale
		end
		overlay.Visible = statsOn
	end

	-- FEEL: combat and movement numbers, changed while you play (Ui/FeelTab)
	FeelTab.build({
		page = page("Feel", 4),
		opener = opener,
		heading = heading,
		info = info,
		button = button,
		slider = slider,
		text = text,
		corner = corner,
		nextOrder = nextOrder,
		refresh = refresh,
		say = say,
		send = send,
	})

	local measureLine = "Not measured yet."
	local measuring: { frames: { number }, cpu: { number }, gpu: { number }, ends: number }? = nil
	local perfPage = page("Test", 3) -- Test: speed and sounds
	heading(perfPage, "Performance")
	toggle(perfPage, "Live stats", function()
		return statsOn
	end, function(on)
		statsOn = on
		placeStats()
	end)
	button(perfPage, `Measure {cfg.MeasureSeconds} s`, function()
		if measuring then
			return
		end
		measuring = { frames = {}, cpu = {}, gpu = {}, ends = os.clock() + cfg.MeasureSeconds }
		measureLine = `measuring for {cfg.MeasureSeconds} s: keep the view still...`
		refresh()
	end)
	info(perfPage, function()
		return measureLine
	end)
	info(perfPage, function()
		return "GPU time reads 0 while Studio's viewport isn't being drawn: don't trust a 0."
	end)
	heading(perfPage, "Sounds")
	button(perfPage, "Sound picker", function()
		if not SoundPicker.toggle() then
			say("the sound picker is Studio only, and only while sounds are still to be picked")
		end
	end)
	-- THE FEEL RECORDER (design/combat-feel-plan.md): a tap of its key keeps the moments round it (FeelLogController)
	heading(perfPage, "Feel recorder")
	local feelLog = Knit.GetController("FeelLogController")
	local feelLogCfg: any = FeelLogConfig
	toggle(
		perfPage,
		`Record ({feelLogCfg.BadKey} = felt bad, {feelLogCfg.GoodKey} = felt good)`,
		function()
			return feelLog:Wanted()
		end,
		function(on)
			feelLog:SetOn(on)
			refresh()
		end
	)
	info(perfPage, function()
		local count, last = feelLog:Status()
		return `{count} mark(s), {last}. Tell Claude "done" BEFORE pressing Stop: Stop throws the marks away.`
	end)
	button(perfPage, "Print marks to the Output", function()
		say("printing the marks to the Output")
		task.spawn(function()
			feelLog:Print()
		end)
	end)
	button(perfPage, "Clear marks", function()
		feelLog:Clear()
		refresh()
	end)

	local function stat(name: string): number?
		local ok, v = pcall(function()
			return (Stats :: any)[name]
		end)
		return if ok and type(v) == "number" then v else nil
	end
	local function ms(seconds: number?): string
		return if seconds then string.format("%.2f", seconds * 1000) else "-"
	end

	-- FLY, NOCLIP, WALK SPEED -----------------------------------------------------------------------------------------
	local flyBits: { Instance } = {}
	local flyVelocity: LinearVelocity? = nil
	local collideSaved: { [BasePart]: boolean } = {}
	local function body(): (Model?, BasePart?, Humanoid?)
		local character = player.Character
		local rootPart = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		return character, if rootPart and rootPart:IsA("BasePart") then rootPart else nil, humanoid
	end
	setFly = function(on: boolean)
		for _, bit in flyBits do
			bit:Destroy()
		end
		table.clear(flyBits)
		flyVelocity = nil
		local _, rootPart, humanoid = body()
		flying = false
		if on and rootPart and humanoid then
			local attachment = Instance.new("Attachment")
			attachment.Name = "HT_AdminFly"
			attachment.Parent = rootPart
			local lv = Instance.new("LinearVelocity")
			lv.Name = "HT_AdminFly"
			lv.Attachment0 = attachment
			lv.MaxForce = math.huge
			lv.RelativeTo = Enum.ActuatorRelativeTo.World
			lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
			lv.VectorVelocity = Vector3.zero
			lv.Parent = rootPart
			flyBits = { attachment, lv }
			flyVelocity = lv
			humanoid.PlatformStand = true
			flying = true
			if state.guard ~= true then
				send("self.guard", true) -- flying off the arena would otherwise be a ring-out
				say("fly on (no ring-out switched on too)")
			end
		elseif humanoid then
			humanoid.PlatformStand = false
			if rootPart then
				rootPart.AssemblyLinearVelocity = Vector3.zero
			end
		end
	end
	setNoclip = function(on: boolean)
		noclip = on
		if not on then
			for part, was in collideSaved do
				if part.Parent then
					part.CanCollide = was
				end
			end
			table.clear(collideSaved)
		end
	end
	RunService.Stepped:Connect(function()
		if not noclip then
			return
		end
		local character = player.Character
		if not character then
			return
		end
		for _, d in character:GetDescendants() do
			if d:IsA("BasePart") then
				if collideSaved[d] == nil then
					collideSaved[d] = d.CanCollide
				end
				d.CanCollide = false
			end
		end
	end)
	player.CharacterAdded:Connect(function()
		flying = false
		table.clear(flyBits)
		flyVelocity = nil
		table.clear(collideSaved)
		refresh()
	end)
	local function keyDown(...: Enum.KeyCode): boolean
		for _, k in { ... } do
			if UserInputService:IsKeyDown(k) then
				return true
			end
		end
		return false
	end
	-- after MovementController's own step (Input + 1), so the override is what the Humanoid uses this frame
	RunService:BindToRenderStep(MOVE_STEP, Enum.RenderPriority.Input.Value + 2, function()
		local _, rootPart, humanoid = body()
		if walkOverride and humanoid and not flying then
			humanoid.WalkSpeed = walkOverride
		end
		local lv = flyVelocity
		if flying and lv and rootPart and not freeOn then
			local cam = workspace.CurrentCamera
			local view = if cam then cam.CFrame else CFrame.identity
			local move = Vector3.zero
			if UserInputService:GetFocusedTextBox() == nil then
				if keyDown(Enum.KeyCode.W) then
					move += view.LookVector
				end
				if keyDown(Enum.KeyCode.S) then
					move -= view.LookVector
				end
				if keyDown(Enum.KeyCode.D) then
					move += view.RightVector
				end
				if keyDown(Enum.KeyCode.A) then
					move -= view.RightVector
				end
				if keyDown(Enum.KeyCode.Space) then
					move += Vector3.yAxis
				end
				if keyDown(Enum.KeyCode.LeftControl, Enum.KeyCode.RightControl) then
					move -= Vector3.yAxis
				end
			end
			local speed = if keyDown(Enum.KeyCode.LeftShift) then cfg.Fly.Fast else cfg.Fly.Speed
			lv.VectorVelocity = if move.Magnitude > 0 then move.Unit * speed else Vector3.zero
		elseif flying and lv then
			lv.VectorVelocity = Vector3.zero -- the free camera has the keys: hold still
		end
	end)

	-- FREE CAMERA -----------------------------------------------------------------------------------------------------
	local freeCF = CFrame.identity
	local yaw, pitch = 0, 0
	local speedMul = 1
	local savedType: Enum.CameraType = Enum.CameraType.Custom
	-- the PlayerModule's controls (to stop walking while the free camera has the keys): in PlayerScripts, or the
	-- game's own copy in StarterPlayer (as MovementController finds it); looked for in the background, never waited on
	local controls: any = nil
	task.spawn(function()
		local playerScripts = player:WaitForChild("PlayerScripts")
		for _ = 1, 100 do
			local module = playerScripts:FindFirstChild("PlayerModule")
				or game:GetService("StarterPlayer"):FindFirstChild("PlayerModule")
			if module then
				pcall(function()
					controls = (require(module :: any) :: any):GetControls()
				end)
				return
			end
			task.wait(0.1)
		end
	end)
	UserInputService.InputChanged:Connect(function(input: InputObject)
		if freeOn and input.UserInputType == Enum.UserInputType.MouseWheel then
			local step = cfg.FreeCam.WheelStep
			speedMul =
				math.clamp(speedMul * (if input.Position.Z > 0 then step else 1 / step), 0.1, 10)
			say(`free camera speed x{string.format("%.2f", speedMul)}`)
		end
	end)
	setFree = function(on: boolean)
		local cam = workspace.CurrentCamera
		if not cam or on == freeOn then
			return
		end
		freeOn = on
		if on then
			savedType = cam.CameraType
			freeCF = cam.CFrame
			local x, y = freeCF:ToOrientation()
			pitch, yaw = math.deg(x), math.deg(y)
			cam.CameraType = Enum.CameraType.Scriptable
			if controls then
				pcall(function()
					controls:Disable()
				end)
			end
			-- the keys the free camera uses do nothing else while it's on (punch, skills, jump)
			ContextActionService:BindActionAtPriority(
				SINK_ACTION,
				function()
					return Enum.ContextActionResult.Sink
				end,
				false,
				Enum.ContextActionPriority.High.Value + 100,
				Enum.KeyCode.W,
				Enum.KeyCode.A,
				Enum.KeyCode.S,
				Enum.KeyCode.D,
				Enum.KeyCode.Q,
				Enum.KeyCode.E,
				Enum.KeyCode.Space,
				Enum.KeyCode.LeftShift,
				Enum.KeyCode.LeftControl,
				Enum.UserInputType.MouseButton2
			)
			RunService:BindToRenderStep(
				FREECAM_STEP,
				Enum.RenderPriority.Last.Value,
				function(dt: number)
					local c = workspace.CurrentCamera
					if not c then
						return
					end
					if UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then
						UserInputService.MouseBehavior = Enum.MouseBehavior.LockCurrentPosition
						local delta = UserInputService:GetMouseDelta()
						yaw -= delta.X * cfg.FreeCam.LookPerPixel
						pitch = math.clamp(pitch - delta.Y * cfg.FreeCam.LookPerPixel, -85, 85)
					else
						UserInputService.MouseBehavior = Enum.MouseBehavior.Default
					end
					local turn = CFrame.fromOrientation(math.rad(pitch), math.rad(yaw), 0)
					local move = Vector3.zero
					if UserInputService:GetFocusedTextBox() == nil then
						if keyDown(Enum.KeyCode.W) then
							move += turn.LookVector
						end
						if keyDown(Enum.KeyCode.S) then
							move -= turn.LookVector
						end
						if keyDown(Enum.KeyCode.D) then
							move += turn.RightVector
						end
						if keyDown(Enum.KeyCode.A) then
							move -= turn.RightVector
						end
						if keyDown(Enum.KeyCode.E, Enum.KeyCode.Space) then
							move += Vector3.yAxis
						end
						if keyDown(Enum.KeyCode.Q, Enum.KeyCode.LeftControl) then
							move -= Vector3.yAxis
						end
					end
					local speed = (
						if keyDown(Enum.KeyCode.LeftShift)
							then cfg.FreeCam.Fast
							else cfg.FreeCam.Speed
					) * speedMul
					local at = freeCF.Position
						+ (if move.Magnitude > 0 then move.Unit * speed * dt else Vector3.zero)
					freeCF = CFrame.new(at) * turn
					c.CameraType = Enum.CameraType.Scriptable
					c.CFrame = freeCF
				end
			)
			say("free camera on")
		else
			RunService:UnbindFromRenderStep(FREECAM_STEP)
			ContextActionService:UnbindAction(SINK_ACTION)
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
			cam.CameraType = if savedType == Enum.CameraType.Scriptable
				then Enum.CameraType.Custom
				else savedType
			local _, _, humanoid = body()
			if humanoid then
				cam.CameraSubject = humanoid
			end
			if controls then
				pcall(function()
					controls:Enable()
				end)
			end
			say("free camera off")
		end
	end

	-- HIDE THE HUD AND THE FIGHTERS -----------------------------------------------------------------------------------
	-- every top-level gui but the panel is held off; what the game asks of it meanwhile (a phase change switching a
	-- piece on or off) is remembered in `wanted` and is what it gets back
	local hudSaved: { [LayerCollector]: RBXScriptConnection } = {}
	local wanted: { [LayerCollector]: boolean } = {}
	local forcing = false
	local coreSaved: { [Enum.CoreGuiType]: boolean } = {}
	local hudWatch: RBXScriptConnection? = nil
	local function hideGui(g: Instance)
		if g:IsA("LayerCollector") and g.Name ~= GUI_NAME and hudSaved[g] == nil then
			wanted[g] = g.Enabled
			forcing = true
			g.Enabled = false
			forcing = false
			hudSaved[g] = g:GetPropertyChangedSignal("Enabled"):Connect(function()
				if forcing then
					return
				end
				wanted[g] = g.Enabled
				if g.Enabled then
					forcing = true
					g.Enabled = false
					forcing = false
				end
			end)
		end
	end
	setHud = function(on: boolean)
		hudHidden = on
		if on then
			for _, g in playerGui:GetChildren() do
				hideGui(g)
			end
			hudWatch = playerGui.ChildAdded:Connect(hideGui)
			for _, t in Enum.CoreGuiType:GetEnumItems() do
				if t ~= Enum.CoreGuiType.All then
					coreSaved[t] = StarterGui:GetCoreGuiEnabled(t)
					pcall(StarterGui.SetCoreGuiEnabled, StarterGui, t, false)
				end
			end
		else
			if hudWatch then
				hudWatch:Disconnect()
				hudWatch = nil
			end
			for g, connection in hudSaved do
				connection:Disconnect()
				if g.Parent then
					g.Enabled = wanted[g] == true
				end
			end
			table.clear(hudSaved)
			table.clear(wanted)
			for t, was in coreSaved do
				pcall(StarterGui.SetCoreGuiEnabled, StarterGui, t, was)
			end
			table.clear(coreSaved)
		end
	end

	local fighterTouched: { [Instance]: boolean } = {} -- parts and decals (LTM) and billboards (Enabled) we hid
	local function hideFighters()
		for _, model in CollectionService:GetTagged("HT_Combatant") do
			for _, d in model:GetDescendants() do
				if d:IsA("BasePart") or d:IsA("Decal") then
					(d :: any).LocalTransparencyModifier = 1
					fighterTouched[d] = true
				elseif d:IsA("BillboardGui") and d.Enabled then
					d.Enabled = false
					fighterTouched[d] = true
				end
			end
		end
	end
	local function showFighters()
		for d in fighterTouched do
			if d.Parent then
				if d:IsA("BillboardGui") then
					d.Enabled = true
				else
					(d :: any).LocalTransparencyModifier = 0
				end
			end
		end
		table.clear(fighterTouched)
	end

	-- THE CLOCK: the panel's lines, the stats overlay, the measurement, the hidden fighters -------------------------
	local frames: { number } = {}
	local mapCounted: { seq: any, count: number } = { seq = nil, count = 0 }
	local lastTick = 0
	local wasHidingFighters = false
	RunService.RenderStepped:Connect(function(dt: number)
		table.insert(frames, dt)
		if #frames > 240 then
			table.remove(frames, 1)
		end
		local m = measuring
		if m then
			table.insert(m.frames, dt)
			table.insert(m.cpu, stat("RenderCPUFrameTime") or 0)
			table.insert(m.gpu, stat("RenderGPUFrameTime") or 0)
			if os.clock() >= m.ends then
				measuring = nil
				local s = Admin.summary(m.frames)
				local cpu = Admin.percentile(m.cpu, 0.5)
				local gpu = Admin.percentile(m.gpu, 0.5)
				measureLine = if s
					then string.format(
						"%d frames: median %.2f ms (%.0f fps), 95th %.2f ms; render CPU %s ms, GPU %s ms (medians). Map: %s.",
						s.frames,
						s.medianMs,
						s.fps,
						s.p95Ms,
						ms(cpu),
						ms(gpu),
						tostring(mapState:GetAttribute("Map"))
					)
					else "no frames measured"
				print(`[Admin] measure: {measureLine}`)
				refresh()
			end
		end
		local now = os.clock()
		if now - lastTick < cfg.StatsEvery then
			return
		end
		lastTick = now
		if fightersHidden then
			hideFighters()
			wasHidingFighters = true
		elseif wasHidingFighters then
			showFighters()
			wasHidingFighters = false
		end
		if open then
			refresh()
		end
		if statsOn then
			local recent = Admin.summary(frames)
			local model = mapModel()
			local life = model and model:FindFirstChild("HT_Life")
			local lifeAvg = life and life:GetAttribute("LifeAvgMs")
			local lifePeak = life and life:GetAttribute("LifePeakMs")
			local lifeParts = life and life:GetAttribute("LifeParts")
			local heartbeat = stat("HeartbeatTimeMs")
			local physics = stat("PhysicsStepTimeMs")
			local primitives = stat("PrimitivesCount") or "-"
			local moving = stat("MovingPrimitivesCount") or "-"
			local instances = stat("InstanceCount") or "-"
			-- counted once per map (a whole model's descendants every update would cost the frame it measures)
			local seq = mapState:GetAttribute("Seq")
			if model and mapCounted.seq ~= seq then
				mapCounted.seq, mapCounted.count = seq, #model:GetDescendants()
			end
			local mapCount = mapCounted.count
			local mapId = tostring(mapState:GetAttribute("Map"))
			local cpu, gpu = ms(stat("RenderCPUFrameTime")), ms(stat("RenderGPUFrameTime"))
			local lifeLine = if life
				then `life {lifeAvg or "-"} ms (peak {lifePeak or "-"}), {lifeParts or "-"} moving`
				else "map life: none on this map"
			local fpsLine = if recent
				then string.format(
					"FPS %.0f  frame %.1f ms  95th %.1f",
					recent.fps,
					recent.medianMs,
					recent.p95Ms
				)
				else "FPS -"
			overlay.Text = table.concat({
				fpsLine,
				`render CPU {cpu}  GPU {gpu} ms`,
				string.format("heartbeat %.2f  physics %.2f ms", heartbeat or 0, physics or 0),
				lifeLine,
				`map {mapId}: {mapCount} instances`,
				`prims {primitives}  moving {moving}  inst {instances}`,
			}, "\n")
		end
	end)

	-- A MAP CHANGE: the old map's pieces are gone and the lighting is the new map's: apply every check again once
	-- the new geometry is here (EnvironmentController applies its lighting first).
	local generation = 0
	mapState:GetAttributeChangedSignal("Seq"):Connect(function()
		generation += 1
		local mine = generation
		-- the old map's instances are gone with it: forget them without putting anything back
		table.clear(holds)
		table.clear(byKey)
		table.clear(saved)
		task.spawn(function()
			local deadline = os.clock() + 8
			local seq = mapState:GetAttribute("Seq")
			while os.clock() < deadline and mine == generation do
				local m = workspace:FindFirstChild("HT_Map")
				if m and m:GetAttribute("Seq") == seq then
					break
				end
				task.wait(0.1)
			end
			task.wait(0.5)
			if mine == generation then
				applyAll()
				buildLifeToggles()
			end
		end)
	end)

	showTab("Play")
	buildLifeToggles()
	layout()
	gui.Parent = playerGui
	send("state")
end

return AdminController
