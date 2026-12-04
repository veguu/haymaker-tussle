--!strict
-- MenuController - THE POSTER WINDOW (2026-11-16), the lobby's one window, built to the approved mockup (the
-- vault's UI Research/fight-poster-prototype.html: `.sheet`, `draw()`). It replaces the Ringside shared window
-- and its Settings panel. NavController's buttons open it on the page they name.
--
-- A WINDOW, not a screen: the arena stays visible round it and behind the menu buttons. A cream slash down its
-- left side, the page's word repeated across it and a field of dots, both drifting slowly up and to the right,
-- and the whole window takes the colour of what is open (your picked class in Classes).
--   Classes   every class as a rough-cut tile in one warm-to-cool sweep; the picked one's Q and R, and Equip.
--   Shop      the classes you don't own, for Coins. Buy asks twice (Buy, then Confirm). Passes and Cosmetics are
--             shown as PLANNED: they are not in the game, and nothing is sold for Robux.
--   Ranked    PLANNED. No ranks, seasons or rewards are invented.
--   Moves     the controls for the device in your hands.
--   More      Settings, AFK, Spectate, and the planned rest (Cosmetics, Profile, Leaderboards, Emotes, Codes).
--   Settings  the switches for what you see and feel in a fight, saved with your profile.
-- In a round only More, Moves and Settings open; the match never pauses.
--
-- Everything shown comes from AbilityController (the server's attributes); this only asks it to buy or equip.
-- Its notices show as a toast at the top centre, under the strip, window open or not. M opens and closes the window; so do the X
-- and gamepad B. Sizes are the mockup's pixels at 1280 x 720; the window scales as a whole (Ui/PosterKit).
-- The window's edge leans 0.6 degrees as in the mockup; its CONTENTS stand straight, because Roblox cannot clip
-- or scroll anything that is turned. The drifting word needs a CanvasGroup for the same reason.

local ContextActionService = game:GetService("ContextActionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local PlayerSettings = require(ReplicatedStorage.Shared.Core.PlayerSettings)
local Net = require(ReplicatedStorage.Shared.Net)
local Signal = require(ReplicatedStorage.Packages.Signal)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local PosterEase = require(ReplicatedStorage.Shared.Core.PosterEase)
local Tokens = require(ReplicatedStorage.Shared.Tokens)
local ClassPreview = require(script.Parent.Parent.Ui.ClassPreview)
local Drift = require(script.Parent.Parent.Ui.Drift)
local HudMotion = require(script.Parent.Parent.Ui.HudMotion)
local Callouts = require(script.Parent.Parent.Ui.Callouts)
local HudTheme = require(script.Parent.Parent.Ui.HudTheme)
local Poster = require(script.Parent.Parent.Ui.Poster)
local PosterKit = require(script.Parent.Parent.Ui.PosterKit)
local Shapes = require(script.Parent.Parent.Ui.Shapes)
local UiSound = require(script.Parent.Parent.Ui.UiSound)

local book: any = Abilities
ClassPreview.lite = Drift.lite
-- how many class tiles a page of the Classes screen holds: three rows of three on the LEFT (ui-23a: the right
-- column is the picked class's pose and its info frame, swapped there on the owner's word, 2026-11-20; it was two
-- rows of four across the page)
local CLASSES_PER_PAGE = 9
-- the Classes page's tile grid, in page coordinates
local TILE_COLS, TILE_X, TILE_Y = 3, 44, 34
-- the right column: the pose above, the info frame below it
local INFO_W, INFO_BOTTOM = 320, 518
local INFO_X = 836 - INFO_W
-- What every skill row on the Classes page says instead of the skill's own description. "" shows the real ones.
local SKILL_DETAIL_PLACEHOLDER = "Placeholder. This move's description comes later."
-- PLACEHOLDER TILES after the real classes (the owner, 2026-11-18: "make like 2 more pages with like 8
-- placeholders for both", to see the page arrows): dark striped tiles that say SOON and answer no press. They are
-- not classes: nothing about them is in Config/Abilities, the Shop or the saved data. Set to 0 to remove them.
local PLACEHOLDER_CLASSES = 16
local colour = Tokens.colour
local make = PosterKit.make
local spring = PosterEase.spring
-- the window's way in: fast, then settling, passing its place by about a hundredth of the run
local slideIn = PosterEase.bezier(0.22, 1.06, 0.36, 1)

local TOGGLE_ACTION = "HaymakerMenu"
local CLOSE_ACTION = "HaymakerMenuClose"

-- the mockup's window: 948 x 612 with a 6-unit ink border. (The mockup stands it 306 from the left and 86 from
-- the top, its edge under the open menu strip; here it stands clear of everything, see layout().)
local SHEET = Vector2.new(948, 612)
local BORDER = 6
local ROUND_TALL = 400 -- the window's height in a round: its title and about three rows; longer pages scroll
-- the menu strips' right edge in their own units: the widest (Moves, 44 in and 250 wide) sitting out 18 as the
-- open one and grown by 4 %, then a gap
local NAV_RIGHT = 26 + 44 + 18 + 250 * 1.02 + 12
-- the blur behind the open window: its size, and how long it takes to come and go
local BLUR = { Size = 10, In = 0.25, Out = 0.18 }
local BODY = Vector2.new(836, 580) -- the contents' box, 84 right and 8 down inside the border
local TILT = 0 -- straight since 2026-11-19 (the owner: less angular); the paper leaned 0.6 degrees before

-- the mockup lays the classes out as one sweep of colour, warm to cool
local SWEEP = { "Base", "Bruiser", "Inferno", "Beast", "Trickster", "Dragon", "Frost", "Tempest" }
local TITLES = {
	shop = "Shop",
	ranked = "Ranked",
	moves = "Moves",
	more = "More",
	settings = "Settings",
}
local TONES = {
	shop = "gold.400",
	ranked = "danger.600",
	moves = "violet.400",
	more = "violet.400",
	settings = "violet.400",
}
-- what opens while a round is on
-- In a round the MENU button's window is the Settings page and nothing else (the owner, 2026-11-18: simpler);
-- the controls have their own small panel at the bottom right (NavController).
local IN_ROUND_OK = { settings = true }
-- the old window's page names, still accepted by Open()
local OLD_NAMES = { Shop = "shop", Abilities = "classes", Cosmetics = "more" }
-- `help` is what the "?" beside the name shows under the pointer
local SETTINGS = {
	-- (who hears each: HudController the row; FxController and StaggerFeelController the shake; CombatController the
	-- flash; FxController the effects. They are saved with the profile: Core/PlayerSettings)
	{
		id = "roster",
		name = "Fighter row",
		help = "Shows everyone still standing across the top in a fight.",
	},
	{ id = "shake", name = "Camera shake", help = "Shakes your camera on big hits." },
	{ id = "flash", name = "Hit flash", help = "Flashes the fighter you hit." },
	{ id = "effects", name = "Full effects", help = "Off: fewer particles, for a slower phone." },
}
-- the Settings page's own plain rows: one column, a flat cream card each
local SROW = {
	X = 40,
	Width = 780,
	Height = 56,
	Gap = 10,
	Switch = Vector2.new(88, 36),
	Knob = 24,
	TipHold = 3,
}
local PLANNED = { "Cosmetics", "Profile", "Leaderboards", "Emotes", "Codes" }

local MenuController = Knit.CreateController({
	Name = "MenuController",
	-- (entry: string?) when the window opens on a page, changes page or closes
	Changed = Signal.new(),
	-- (id: string, on: boolean) when a Settings switch is pressed
	SettingChanged = Signal.new(),
})

local function classColour(kitId: string): Color3
	local hex = Tokens.hex[`class.{kitId}`]
	return if hex then Color3.fromHex(hex) else colour("coral.500")
end

-- A skill's cooldown in seconds, from where the game keeps it, or nil when it has none listed.
local function cooldownOf(skillId: string): number?
	if skillId == "Dash" then
		return GameConfig.Movement.PropelCooldown
	elseif skillId == "Uppercut" then
		return GameConfig.Uppercut.Cooldown
	end
	local own = book[skillId] or book.KitMoves[skillId] or book.KitSwings[skillId]
	return if typeof(own) == "table" and typeof(own.Cooldown) == "number" then own.Cooldown else nil
end

local function seconds(value: number): string
	-- (the figure alone: the cooldown counter writes SEC beside it)
	return if value % 1 == 0 then `{value}` else string.format("%.1f", value)
end

local function deviceOf(): string
	local kind = UserInputService:GetLastInputType()
	if kind == Enum.UserInputType.Touch then
		return "touch"
	elseif string.find(kind.Name, "Gamepad") then
		return "gamepad"
	end
	return "mouse"
end

-- "Punch: a 4-hit string. The fourth knocks them away." -> "Punch", "A 4-hit string. The fourth knocks ..."
local function splitMove(action: string): (string, string)
	local name, rest = string.match(action, "^([^:%.]+)[:%.]%s*(.*)$")
	if not name then
		return action, ""
	end
	rest = rest or ""
	if rest ~= "" then
		rest = string.upper(string.sub(rest, 1, 1)) .. string.sub(rest, 2)
	end
	return name, rest
end

function MenuController:KnitStart()
	local player = Players.LocalPlayer
	local ability = Knit.GetController("AbilityController")

	local gui = make("ScreenGui", nil, {
		Name = "HT_Menu",
		ResetOnSpawn = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
		DisplayOrder = 20,
	})

	-- THE WINDOW -----------------------------------------------------------------------------------------
	local holder = make("Frame", gui, {
		Name = "Sheet",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(SHEET.X, SHEET.Y),
		Visible = false,
	})
	local holderScale = make("UIScale", holder, {})
	-- everything slides in from the right together
	local slide = make("Frame", holder, {
		Name = "Slide",
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
	})
	local slideScale = make("UIScale", slide, {})
	-- the paper: shadow, ink border and the coloured field, leaning a little
	local decor = make("Frame", slide, {
		Name = "Paper",
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		Rotation = TILT,
	})
	make("Frame", decor, {
		Name = "Shadow",
		BackgroundColor3 = colour("ink.900"),
		BorderSizePixel = 0, -- solid: the corner bars below lie partly over it, and a see-through one showed darker there
		Position = UDim2.fromOffset(10, 12),
		Size = UDim2.fromScale(1, 1),
	})
	-- The shadow's two open corners, closed (owner, 2026-11-18: the top-right and bottom-left corners read as a
	-- border that did not meet). One turned bar from each of the border's corners to the shadow's, so the paper
	-- reads as one solid block. Each bar lies under the border and the shadow except for that small triangle.
	do
		local reach = Vector2.new(10, 12)
		local long = reach.Magnitude
		local thick = 8
		local turn = math.deg(math.atan2(reach.Y, reach.X))
		local normal = Vector2.new(-reach.Y, reach.X) / long * (thick / 2)
		for _, corner in
			{
				{ name = "ShadowTopRight", x = 1, y = 0, side = 1 },
				{ name = "ShadowBottomLeft", x = 0, y = 1, side = -1 },
			}
		do
			local centre = reach / 2 + normal * corner.side
			make("Frame", decor, {
				Name = corner.name,
				BackgroundColor3 = colour("ink.900"),
				BorderSizePixel = 0,
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.new(corner.x, centre.X, corner.y, centre.Y),
				Size = UDim2.fromOffset(long, thick),
				Rotation = turn,
				ZIndex = 0,
			})
		end
	end
	make("Frame", decor, {
		Name = "Border",
		BackgroundColor3 = colour("ink.900"),
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 1,
	})
	local field = make("Frame", decor, {
		Name = "Field",
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(BORDER, BORDER),
		Size = UDim2.new(1, -2 * BORDER, 1, -2 * BORDER),
		ZIndex = 2,
	})
	-- the drifting dots and word, clipped to the field EXACTLY and leaning with the paper (it is the paper's
	-- child). A CanvasGroup, because the word is turned 14 degrees and a turned thing is only ever clipped by one
	-- of these. (Until 2026-11-18 it stood straight, 12 in from the edge: a plain band showed all round the
	-- pattern, widest along the top, and when the paper kicked to 4 degrees the pattern stuck out past its border.)
	local back = make("CanvasGroup", decor, {
		Name = "Back",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(BORDER, BORDER),
		Size = UDim2.new(1, -2 * BORDER, 1, -2 * BORDER),
		ZIndex = 3,
	})
	local dots = make("ImageLabel", back, {
		Name = "Dots",
		BackgroundTransparency = 1,
		Image = Shapes.ids.dots,
		ScaleType = Enum.ScaleType.Tile,
		TileSize = UDim2.fromOffset(32, 32),
		Position = UDim2.fromOffset(-32, -32),
		Size = UDim2.new(1, 64, 1, 64),
	})
	local wordsTurn = make("Frame", back, {
		Name = "Words",
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(-0.12, -0.34),
		Size = UDim2.fromScale(1.7, 2),
		Rotation = 0, -- (the word wall leaned 14 degrees until 2026-11-19: less angular)
		ZIndex = 2,
	})
	local words = make("ImageLabel", wordsTurn, {
		Name = "Tile",
		BackgroundTransparency = 1,
		ScaleType = Enum.ScaleType.Tile,
		Visible = false,
	})
	local wordWidth = 300
	-- the band that sweeps across when the page changes: a shade lighter than the field, never white
	local wipeLean = (SHEET.Y * 1.2) * math.tan(math.rad(18))
	local wipe = Shapes.slant(back, "ivory.50", wipeLean, {
		Name = "Wipe",
		Position = UDim2.fromScale(-0.45, -0.1),
		Size = UDim2.new(0.34, wipeLean, 1.2, 0),
		Visible = false,
		ZIndex = 3,
	})
	-- (it lies over the dots, the word and the wipe, inside the same clipped group: the group cuts the ink
	-- line's two ends flush with the border, where a turned bar's square ends used to stop short or stick out)
	-- Things that stay upright but must keep their place on the leaning paper (the X) are told the lean too.
	local tiltFollowers: { (degrees: number) -> () } = {}
	local function setTilt(degrees: number)
		decor.Rotation = degrees
		for _, follow in tiltFollowers do
			follow(degrees)
		end
	end
	-- (THE SPINE, a cream notebook binding with punch holes down the left edge, 2026-11-19, was removed on
	-- 2026-11-20: the owner, "i DONT like the notebook style of the ui". The field now runs edge to edge.)
	-- The window's height. It is the mockup's 612 in the lobby and SHORT in a round, where its pages are a few
	-- rows and the room between the strip and the skill tiles is small: a shorter window can be drawn larger.
	local sheetTall = SHEET.Y
	local function setTall(tall: number)
		sheetTall = tall
		holder.Size = UDim2.fromOffset(SHEET.X, tall)
	end
	setTall(SHEET.Y)

	-- the contents: straight, in the mockup's own coordinates
	local body = make("Frame", slide, {
		Name = "Body",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(BORDER + 34, BORDER + 8),
		Size = UDim2.new(0, BODY.X, 1, -(SHEET.Y - BODY.Y)),
		ZIndex = 5,
	})
	-- THE PAGE TITLE (ui-23a, 2026-11-20; the owner: "the actual title of the ui will be top left maybe a little
	-- tilted while playing an animation, and classes title is its own thing ... apply that for all the titles";
	-- then "MAKE IT POP OUT TOWARDS THE LEFT A LITTLE ... and it should have no frame"). It names the PAGE (CLASSES,
	-- SHOP, MOVES ...), sits on the window's top-left corner and sticks out past its left edge and over its top,
	-- bare lettering with no plate, turned TITLE_TURN, and sways a little for as long as the window is open. What
	-- a page is ABOUT (the picked class's name) is a separate heading on the page itself.
	-- Built as pivot (turned) > sway (the idle swing) > the title box, its left-middle on the pivot, so it turns
	-- and grows about its left end and the open slam and the idle swing never write the same property.
	local TITLE_TURN = -5
	local titlePivot = make("Frame", slide, {
		Name = "TitlePivot",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(-30, 8),
		Size = UDim2.fromOffset(0, 0),
		Rotation = TITLE_TURN,
		ZIndex = 7,
	})
	local titleSway = make("Frame", titlePivot, {
		Name = "Sway",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(0, 0),
	})
	local titleBox, setTitle = PosterKit.title(titleSway, 84, {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromOffset(0, 0),
		Size = UDim2.fromOffset(802, 84),
		ZIndex = 3,
	})
	local titleScale = make("UIScale", titleBox, {})
	local titleRest = TITLE_TURN
	local titleSwing: Tween? = nil
	local function setSwing(on: boolean)
		if titleSwing then
			titleSwing:Cancel()
			titleSwing = nil
		end
		titleSway.Rotation = 0
		titleSway.Position = UDim2.fromOffset(0, 0)
		if on and not HudMotion.reduced() then
			titleSway.Rotation = -1.6
			titleSway.Position = UDim2.fromOffset(0, 2)
			titleSwing = TweenService:Create(
				titleSway,
				TweenInfo.new(1.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
				{ Rotation = 1.6, Position = UDim2.fromOffset(0, -3) }
			)
			titleSwing:Play()
		end
	end
	-- (a note since ui-19d: the coach's hand, in sentence case; capitals in that hand are hard to read)
	-- (beside the page title on the top band; the Classes page moves it over its tiles, where the big pose
	-- cannot cover it: see SUB_CLASSES)
	local SUB_HOME = UDim2.fromOffset(300, 14)
	local sub = Poster.note(body, 19, {
		Name = "Sub",
		Position = SUB_HOME,
		Size = UDim2.fromOffset(796, 30),
		ZIndex = 3,
	})
	-- THE PICKED CLASS, STANDING: your avatar in that class's pose, right of the tiles and over the Equip button
	-- (Ui/ClassPreview): an R6 body about 290 units across, standing INSIDE the window between the tiles and its
	-- right edge. It is the window's own child, not the page's, so a pose that throws an arm wide is not cut off
	-- at the page's edge: it reaches a little past the window's side, as the owner's references do.
	local preview = ClassPreview.new(slide, {
		-- (centred in the open space between the tiles and the window edge, and UNDER the page, since 2026-11-18:
		-- the owner wants it further in, with the tiles, the rows and the button drawn over it where they meet)
		-- (2026-11-18: tried CLEAR of the page arrow and the tiles, at 0.82 of this size and 93 further right,
		-- 618, 121 at 328 x 353; the owner looked and had it put back here)
		Position = UDim2.fromOffset(BORDER + 84 + 525, BORDER + 8 + 44),
		Size = UDim2.fromOffset(400, 430),
		ZIndex = 4,
	})
	local classPage = 1
	-- (a testing knob: the workspace attribute HT_ClassesPerPage makes pages smaller, to see the arrows)
	local function classesPerPage(): number
		local forced = workspace:GetAttribute("HT_ClassesPerPage")
		return if typeof(forced) == "number" and forced >= 1
			then math.floor(forced)
			else CLASSES_PER_PAGE
	end
	-- the page: under the top band, scrolling when it has more than fits (the shop, for a new player). Its children
	-- still use PAGE_TOP (the mockup's 118); the frame itself stands at PAGE_AT since the title left the window
	-- (ui-23a), so every page moved up by the difference.
	local PAGE_AT = 56
	local page = make("ScrollingFrame", body, {
		Name = "Page",
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(0, PAGE_AT),
		Size = UDim2.new(1, 14, 1, -PAGE_AT),
		CanvasSize = UDim2.new(),
		ScrollBarThickness = 6,
		ScrollBarImageColor3 = colour("ink.900"),
		ScrollingDirection = Enum.ScrollingDirection.Y,
		ZIndex = 2,
	})
	local PAGE_TOP = 118 -- a page's children use the mockup's body coordinates, less this

	-- THE TOAST ------------------------------------------------------------------------------------------
	-- the mockup's `.toast`: cream, an ink border, 18 px, turned 1.5 degrees, 88 from the top; it pops in
	local toastGui = make("ScreenGui", nil, {
		Name = "HT_Toast",
		ResetOnSpawn = false,
		ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets,
		DisplayOrder = 22,
	})
	local toast = make("Frame", toastGui, {
		Name = "Toast",
		BackgroundColor3 = colour("ink.900"),
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(0, 44),
		AutomaticSize = Enum.AutomaticSize.X,
		Rotation = 0, -- straight: small text turned even a degree is drawn soft (measured 2026-11-17)
		Visible = false,
	})
	local toastScale = make("UIScale", toast, {})
	make("UIPadding", toast, {
		PaddingLeft = UDim.new(0, 4),
		PaddingRight = UDim.new(0, 4),
		PaddingTop = UDim.new(0, 4),
		PaddingBottom = UDim.new(0, 4),
	})
	local toastText = Poster.text(toast, "label", 18, "ink.900", {
		BackgroundColor3 = colour("ivory.50"),
		BackgroundTransparency = 0,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(0, 1),
		AutomaticSize = Enum.AutomaticSize.X,
	})
	-- (it set Titillium Web by hand until 2026-11-19; now it keeps the label face, Oswald, like everything else)
	make("UIPadding", toastText, { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) })
	local TOAST = { Gap = 10, Bigger = 1.3 }
	local toastToken = 0
	local function showToast(message: string)
		toastToken += 1
		local mine = toastToken
		-- AT THE TOP CENTRE, right under the top strip, as in the mockup (the owner, 2026-11-18, with a picture of
		-- the mockup's: "i like it how it is in the screenshot, right in the middle on the top of ur screen"). From
		-- 2026-11-17 until then it stood in the top-left corner, so that it lay over nothing; now it may lie on the
		-- open window's top edge, as the mockup's does. It still stands UNDER the fighters' row and under a
		-- pop-up that is on screen (`Callouts.taken`).
		local stage = PosterKit.stage()
		local full = stage.nav * TOAST.Bigger
		local camera = workspace.CurrentCamera
		local view = if camera then camera.ViewportSize else HudTheme.Scale.Reference
		local strip = HudTheme.Strip
		local under = strip.Top + strip.Tall * strip.Shrink * HudTheme.scaleFor(view)
		under = math.max(under, Callouts.taken() or 0)
		toastText.Text = message
		toast.Position = UDim2.new(0.5, 0, 0, under + TOAST.Gap + 22 * full)
		toast.Visible = true
		Poster.run(toast, 0.55, function(t: number)
			local s = spring(t)
			toastScale.Scale = math.max(full * (0.3 + 0.7 * s), 0.01)
			toast.Rotation = -12 + 12 * s
		end)
		task.delay(2.2, function()
			if toastToken == mine then
				toast.Visible = false
			end
		end)
	end
	ability.Notice:Connect(function(message: string)
		showToast(message)
	end)

	-- STATE ----------------------------------------------------------------------------------------------
	local entry: string? = nil
	local lastEntry = "classes"
	local pick: string = ability:GetKitId()
	local confirming: string? = nil
	local settingsState: { [string]: boolean } = {}
	for _, setting in SETTINGS do
		settingsState[setting.id] = true
	end
	MenuController._settings = settingsState
	-- The saved ones, once the profile is in.
	local settingRemote = Net.client("SettingSet")
	local function readSettings()
		local off = PlayerSettings.decode(player:GetAttribute("HT_SettingsOff"))
		for _, setting in SETTINGS do
			local on = not off[setting.id]
			if settingsState[setting.id] ~= on then
				settingsState[setting.id] = on
				MenuController.SettingChanged:Fire(setting.id, on)
			end
		end
	end
	player:GetAttributeChangedSignal("HT_SettingsOff"):Connect(readSettings)
	task.defer(readSettings)
	local fieldColour = colour("coral.500")
	local driftSince = os.clock()
	local driftConn: RBXScriptConnection? = nil
	local draw: (fresh: boolean) -> ()
	local open: (to: string) -> ()
	-- when Equip and Confirm were last pressed: their sounds answer only the player's own request
	local askedEquip, askedBuy = -math.huge, -math.huge
	local ASKED_FOR = 5
	local close: () -> ()

	local function inRound(): boolean
		return player:GetAttribute("HT_InRound") == true
	end

	-- The window's colour, and with it the dots, the word and the wipe (each the field mixed toward white).
	-- `detail`, when given, colours the dots, the word and the wipe itself: a WHITE window has nothing lighter to
	-- mix toward, so its details are drawn in a pale tint instead.
	local function tint(tone: Color3, detail: Color3?)
		fieldColour = tone
		field.BackgroundColor3 = tone
		local white = Color3.new(1, 1, 1)
		dots.ImageColor3 = detail or tone:Lerp(white, 0.38)
		words.ImageColor3 = detail or tone:Lerp(white, 0.42)
		Shapes.paint(wipe, detail or tone:Lerp(white, 0.4))
	end

	-- The word repeated behind the page. A word with no tile draws none.
	local function setWord(word: string)
		local tile = Shapes.words[word]
		words.Visible = tile ~= nil
		if tile then
			wordWidth = tile.width
			words.Image = tile.id
			words.TileSize = UDim2.fromOffset(tile.width, 168)
			words.Size = UDim2.new(1, 2 * tile.width, 1, 168)
		end
	end

	-- The drift: the word moves one word-and-gap right and two rows up every 18 s, the dots one cell every 7 s,
	-- both looping without a seam. It runs only while the window is open, and not under Reduced Motion.
	local function drift()
		local t = os.clock() - driftSince
		local a = (t / 18) % 1
		words.Position = UDim2.fromOffset(-wordWidth + wordWidth * a, -168 * a)
		local b = (t / 7) % 1
		dots.Position = UDim2.fromOffset(-32 + 32 * b, -32 * b)
	end
	local function setDrift(on: boolean)
		if driftConn then
			driftConn:Disconnect()
			driftConn = nil
		end
		drift()
		if on and not HudMotion.reduced() then
			driftConn = RunService.RenderStepped:Connect(drift)
		end
	end

	-- The page change: one soft band sweeps across (0.5 s), and the paper gives a small kick (0.6 s).
	local function hit()
		if HudMotion.reduced() then
			return
		end
		wipe.Visible = true
		local width = SHEET.X * 0.34 + wipeLean
		Poster.run(wipe, 0.5, function(t: number)
			local e = PosterEase.easeOut(t)
			wipe.Position = UDim2.new(-0.45, width * 4.7 * e, -0.1, 0)
			local clear = 1 - 0.55 * (1 - e)
			for _, piece in wipe:GetChildren() do
				if piece:IsA("ImageLabel") then
					piece.ImageTransparency = clear
				elseif piece:IsA("Frame") then
					piece.BackgroundTransparency = clear
				end
			end
		end, function()
			wipe.Visible = false
		end)
		Poster.run(decor, 0.6, function(t: number)
			local s = spring(t)
			slideScale.Scale = 0.9 + 0.1 * s
			setTilt(4 + (TILT - 4) * s)
		end)
	end

	-- PAGES ----------------------------------------------------------------------------------------------
	local function clear()
		sub.Position = SUB_HOME
		Drift.clear("page")
		for _, child in page:GetChildren() do
			Poster.stop(child)
			child:Destroy()
		end
		page.CanvasPosition = Vector2.zero
		page.CanvasSize = UDim2.new()
	end

	-- An action button (`.act`): 250 x 66, the words in 28 px Oswald. `kind` picks its colours; "off" is a
	-- button that can't be pressed, "sure" the second press of a purchase.
	local function action(
		parent: Instance,
		x: number,
		y: number,
		words_: string,
		kind: string,
		onPress: (() -> ())?,
		height: number?,
		slot: number? -- which idle-drift pace it keeps when the page is drawn again
	): (PosterKit.Cut, TextLabel)
		local fill = if kind == "go"
			then colour("go.400")
			elseif kind == "buy" then colour("gold.400")
			elseif kind == "sure" then colour("ink.900")
			elseif kind == "plain" then colour("ivory.50")
			else colour("violet.400")
		local tall = height or 66
		local cut = PosterKit.cut(parent, "act", Vector2.new(250, tall), fill)
		-- (action buttons, Equip, Buy, Confirm, Equipped: no sparkles, the owner, 2026-11-20)
		cut.fill:SetAttribute("HT_Finish", "plain")
		PosterKit.place(cut, x, y)
		local label = Poster.text(cut.face, "display", if tall < 60 then 20 else 28, "ink.900", {
			Size = UDim2.fromScale(1, 1),
			Text = string.upper(words_),
			TextColor3 = colour(if kind == "sure" then "gold.400" else "ink.900"),
			TextXAlignment = Enum.TextXAlignment.Center,
		})
		if kind == "sure" then
			-- the mockup's dashed inner line; Roblox draws no dashes, so it is a plain one
			local ring = make("Frame", cut.face, {
				BackgroundTransparency = 1,
				Position = UDim2.fromOffset(11, 11),
				Size = UDim2.new(1, -22, 1, -22),
			})
			make("UIStroke", ring, { Color = colour("gold.400"), Thickness = 3 })
		end
		if onPress and kind ~= "off" then
			PosterKit.pressable(cut, onPress)
			if not Drift.lite then
				Drift.add("page", cut.body, tall, 4, slot) -- up and down only: it carries words
			end
		end
		return cut, label
	end

	-- The class you are wearing: EQUIPPED, quiet, until the pointer comes onto it. Then it turns red, says
	-- UNEQUIP and gives a small wobble; pressing it puts the starting class back on (the owner, 2026-11-17).
	-- On a phone the first tap shows UNEQUIP for a few seconds and the second one does it.
	local WOBBLE = { { 0, 0 }, { 0.2, -4 }, { 0.5, 3 }, { 0.8, -1 }, { 1, 0 } }
	local WORN = { Arm = 0.15, TouchHold = 3, Seconds = 0.45, Pop = 1.5 }
	local function wornAction(parent: Instance, x: number, y: number)
		local armedAt: number? = nil
		local cut, label = action(parent, x, y, "Equipped", "worn", function()
			if armedAt and os.clock() - armedAt >= WORN.Arm then
				askedEquip = os.clock()
				ability:Equip(book.DefaultKit)
			end
		end, nil, 40)
		local labelScale = make("UIScale", label, {})
		local quiet, loud = colour("violet.400"), colour("stop.400")
		local function show(on: boolean)
			if (armedAt ~= nil) == on then
				return
			end
			armedAt = if on then os.clock() else nil
			label.Text = if on then "UNEQUIP" else "EQUIPPED"
			label.TextColor3 = colour(if on then "ivory.50" else "ink.900")
			local from = cut.fill.ImageColor3
			local to = if on then loud else quiet
			Poster.run(cut.fill, WORN.Seconds, function(t: number)
				cut.fill.ImageColor3 = from:Lerp(to, math.min(1, t * 3))
				labelScale.Scale = if on then WORN.Pop + (1 - WORN.Pop) * spring(t) else 1
				cut.shape.Rotation = if on
					then PosterEase.keyframes(WOBBLE, t, PosterEase.ease)
					else 0
			end)
		end
		local button = cut.button
		if button then
			button.MouseEnter:Connect(function()
				show(true)
			end)
			button.MouseLeave:Connect(function()
				if UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
					task.delay(WORN.TouchHold, function()
						if cut.root.Parent then
							show(false)
						end
					end)
				else
					show(false)
				end
			end)
		end
	end

	-- A class's name on a tile or a slab: the image of it in the mockup's own font (Ui/Shapes.letters), set in
	-- the middle of a line `tall` high as the text was; real text for a class that isn't on the sheet yet.
	local function className(
		parent: Instance,
		name: string,
		css: number,
		x: number,
		y: number,
		tall: number
	)
		local key = "class:" .. string.upper(name)
		if Poster.hasWord("words", key) then
			Poster.word(parent, "words", key, css, "ink.900", {
				Position = UDim2.fromOffset(x, y + (tall - css) / 2),
				ZIndex = 2,
			})
		else
			Poster.text(parent, "display", css, "ink.900", {
				Position = UDim2.fromOffset(x, y),
				Size = UDim2.fromOffset(250, tall),
				Text = string.upper(name),
				ZIndex = 2,
			})
		end
	end

	local function standing(kitId: string, wearing: string, owned: { [string]: boolean }): string
		return if kitId == wearing then "EQUIPPED" elseif owned[kitId] then "OWNED" else "NOT OWNED"
	end

	-- the classes in the mockup's order, then any the game has that the mockup didn't know
	local function classOrder(): { string }
		local order = {}
		for _, id in SWEEP do
			if book.Kits[id] then
				table.insert(order, id)
			end
		end
		for _, id in book.Order do
			if not table.find(order, id) then
				table.insert(order, id)
			end
		end
		return order
	end

	local function drawClasses(fresh: boolean)
		local wearing = ability:GetKitId()
		local owned = ability:GetOwned()
		if not book.Kits[pick] then
			pick = wearing
		end
		local kit = book.Kits[pick]
		tint(classColour(pick))
		setWord(pick)
		setTitle("Classes")
		local order = classOrder()
		for slot = 1, PLACEHOLDER_CLASSES do
			table.insert(order, `?{slot}`)
		end
		local per = classesPerPage()
		local pages = math.max(1, math.ceil(#order / per))
		if fresh then
			-- opened afresh: on the page that holds the picked class
			classPage = math.ceil((table.find(order, pick) or 1) / per)
		end
		classPage = math.clamp(classPage, 1, pages)
		-- the sub line over the tiles (the pose stands where it usually is, 2026-11-20)
		sub.Position = UDim2.fromOffset(TILE_X, PAGE_AT + 2)
		sub.Text = if pages > 1
			then `Your classes · pick one to fight with · page {classPage} of {pages}`
			else "Your classes · pick one to fight with"
		for index = 1, per do
			local id = order[(classPage - 1) * per + index]
			if not id then
				break
			end
			if string.sub(id, 1, 1) == "?" then
				-- a placeholder: where a class will stand one day
				local cut = PosterKit.cut(
					page,
					"class",
					Vector2.new(132, 112),
					colour("poster.dark"),
					Vector2.new(5, 6)
				)
				PosterKit.place(
					cut,
					TILE_X + ((index - 1) % TILE_COLS) * 144,
					TILE_Y + math.floor((index - 1) / TILE_COLS) * 124
				)
				cut.root.ZIndex = 2
				Shapes.image(cut.face, "classStripes", "ink.900", {
					Position = UDim2.fromOffset(4, 4),
					Size = UDim2.new(1, -8, 1, -8),
					ImageTransparency = 0.6,
				})
				Poster.text(cut.face, "display", 62, "ivory.50", {
					AnchorPoint = Vector2.new(1, 0),
					Position = UDim2.new(1, -10, 0, 4),
					Size = UDim2.fromOffset(70, 62),
					Text = "?",
					TextTransparency = 0.72,
					TextXAlignment = Enum.TextXAlignment.Right,
				})
				Poster.text(cut.face, "display", 22, "ivory.50", {
					Position = UDim2.fromOffset(12, 50),
					Size = UDim2.fromOffset(110, 32),
					Text = "SOON",
				})
				local soon = Poster.text(cut.face, "label", 15, "ivory.50", {
					BackgroundTransparency = 1,
					BorderSizePixel = 0,
					Position = UDim2.fromOffset(10, 81),
					Size = UDim2.fromOffset(0, 23),
					AutomaticSize = Enum.AutomaticSize.X,
					Text = "PLANNED",
					ZIndex = 2,
				})
				make(
					"UIPadding",
					soon,
					{ PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) }
				)
				if fresh then
					PosterKit.pop(cut.root, cut.scale, 0.12 + (index - 1) * 0.04, 1, 0)
				end
				continue
			end
			local other = book.Kits[id]
			local state = standing(id, wearing, owned)
			local picked = id == pick
			local column, rowIndex = (index - 1) % TILE_COLS, math.floor((index - 1) / TILE_COLS)
			local cut = PosterKit.cut(
				page,
				"class",
				Vector2.new(132, 112),
				classColour(id),
				Vector2.new(5, 6)
			)
			PosterKit.place(
				cut,
				TILE_X + column * 144,
				TILE_Y + rowIndex * 124 - (if picked then 8 else 0)
			)
			cut.root.ZIndex = if picked then 3 else 2
			if state == "NOT OWNED" then
				Shapes.image(cut.face, "classStripes", "ink.900", {
					Position = UDim2.fromOffset(4, 4),
					Size = UDim2.new(1, -8, 1, -8),
					ImageTransparency = 0.6,
				})
			end
			Poster.text(cut.face, "display", 62, "ink.900", {
				AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -10, 0, 4),
				Size = UDim2.fromOffset(70, 62),
				Text = string.upper(string.sub(other.name, 1, 1)),
				TextTransparency = 0.72,
				TextXAlignment = Enum.TextXAlignment.Right,
			})
			className(cut.face, other.name, 22, 12, 50, 32)
			-- the state, printed on the tile under its name (ui-23a, 2026-11-20: no square label pasted on top; the owner, "I want it to be IN THE UI")
			local badge = Poster.text(cut.face, "label", 15, "ink.900", {
				BackgroundTransparency = 1,
				BorderSizePixel = 0,
				Position = UDim2.fromOffset(10, 81),
				Size = UDim2.fromOffset(0, 23),
				AutomaticSize = Enum.AutomaticSize.X,
				Text = state,
				ZIndex = 2,
			})
			make(
				"UIPadding",
				badge,
				{ PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) }
			)
			if picked then
				-- the picked tile sits up, tipped, a little larger, with a cream line inside it
				local ring = make("Frame", cut.face, {
					BackgroundTransparency = 1,
					Position = UDim2.fromOffset(9.5, 9.5),
					Size = UDim2.new(1, -19, 1, -19),
					ZIndex = 3,
				})
				make("UIStroke", ring, { Color = colour("ivory.50"), Thickness = 3 })
				cut.scale.Scale = 1.06
				cut.root.Rotation = 0 -- (the mockup tips it 2 degrees; turned small text is drawn soft)
			end
			PosterKit.pressable(cut, function()
				if pick ~= id then
					pick = id
					confirming = nil
					UiSound.play("ui_page")
					hit()
					draw(false)
				end
			end, picked)
			if not picked and not Drift.lite then
				-- (the picked tile answers no press, so it holds still)
				Drift.add("page", cut.body, 112, 4, index)
			end
			if fresh then
				PosterKit.pop(
					cut.root,
					cut.scale,
					0.12 + (index - 1) * 0.04,
					if picked then 1.06 else 1,
					0
				)
			end
		end
		-- More classes than one page holds: an arrow right of the tiles turns to the next page, and from the
		-- second page on one left of them turns back (the owner, 2026-11-18). With one page there are none.
		-- (32 wide since ui-24a: at 40 the back arrow stood 4 past the page's left edge and the page, which clips,
		-- cut it off; the owner's picture of 2026-11-20. Now 4 in from the edge and 4 short of the tiles)
		local ARROW_W = 32
		local function pageArrow(x: number, sign: string, to: number)
			local cut = PosterKit.cut(
				page,
				"close",
				Vector2.new(ARROW_W, 72),
				colour("ivory.50"),
				Vector2.new(4, 5)
			)
			cut.fill:SetAttribute("HT_Finish", "plain")
			PosterKit.place(cut, x, TILE_Y + 150)
			Poster.text(cut.face, "display", 28, "ink.900", {
				Size = UDim2.fromScale(1, 1),
				Text = sign,
				TextXAlignment = Enum.TextXAlignment.Center,
			})
			PosterKit.pressable(cut, function()
				classPage = to
				UiSound.play("ui_page")
				hit()
				draw(false)
			end)
			if not Drift.lite then
				Drift.add("page", cut.body, 72, 3, 20 + to)
			end
		end
		if classPage < pages then
			pageArrow(TILE_X + TILE_COLS * 144 + 2, ">", classPage + 1)
		end
		if classPage > 1 then
			pageArrow(TILE_X - ARROW_W - 8, "<", classPage - 1)
		end
		-- THE INFO COLUMN, on the RIGHT (ui-23a; the owner: "descriptions and stuff like cds etc should be in a frame
		-- ... under the roblox character pose", then "i want it swapped, left side should be right"): the pose on top, and under it ONE frame holding the class's own
		-- name (its own heading, apart from the page title), its line, and its two moves with their cooldowns. The
		-- frame is as tall as what it holds, standing on INFO_BOTTOM; the pose takes the room above it.
		local device = deviceOf()
		local rows: { { key: string?, skill: any, detail: string, height: number, cooldown: number? } } =
			{}
		local rowsTall = 0
		for _, slot in { "mobility", "attack" } do
			local skill = kit[slot]
			local key = if device == "touch"
				then nil
				elseif device == "gamepad" then (if slot == "mobility" then "B" else "L2")
				elseif slot == "mobility" then "T"
				else "R"
			-- (PLACEHOLDER text for now, the owner, 2026-11-18: the moves are not final, so their real
			-- descriptions, still in Config/Abilities as each skill's `blurb`, are not shown here yet)
			local detail = if SKILL_DETAIL_PLACEHOLDER ~= ""
				then SKILL_DETAIL_PLACEHOLDER
				else skill.blurb
			local height = PosterKit.rowHeight(INFO_W - 24, key, detail)
			table.insert(rows, {
				key = key,
				skill = skill,
				detail = detail,
				height = height,
				cooldown = cooldownOf(skill.id),
			})
			rowsTall += height + 4
		end
		-- (two lines always: a count of one let a longer line be cut, and Roblox drops a wrapped line that does not
		-- wholly fit, so the box has room to spare; both seen 2026-11-20)
		local blurbTall = Poster.notePitch(18) * 2 + 24
		local NAME_TALL = 58
		local infoTall = 12 + NAME_TALL + blurbTall + rowsTall + 8
		local infoTop = INFO_BOTTOM - infoTall
		local info = PosterKit.cut(
			page,
			"slab",
			Vector2.new(INFO_W, infoTall),
			colour("ivory.50"),
			Vector2.new(5, 6)
		)
		PosterKit.place(info, INFO_X, infoTop)
		info.root.ZIndex = 1
		-- the class's own name: the lettering of the titles, smaller, on the frame's top
		local heading, setHeading = PosterKit.title(page, 52, {
			Name = "ClassName",
			Position = UDim2.fromOffset(INFO_X + 14, infoTop + 8),
			Size = UDim2.fromOffset(INFO_W - 28, 52),
			ZIndex = 4,
		})
		setHeading(kit.name)
		Poster.note(page, 18, {
			Name = "Blurb",
			Position = UDim2.fromOffset(INFO_X + 16, infoTop + 12 + NAME_TALL),
			Size = UDim2.fromOffset(INFO_W - 28, blurbTall),
			Text = kit.blurb,
			TextWrapped = true,
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextYAlignment = Enum.TextYAlignment.Top,
			ZIndex = 4,
		})
		local y = infoTop + 12 + NAME_TALL + blurbTall
		for _, made in rows do
			local row = PosterKit.row(
				page,
				INFO_W - 24,
				made.height,
				made.key,
				made.skill.name,
				made.detail,
				if not made.skill.built then "PLANNED" else nil,
				if made.skill.built and made.cooldown then seconds(made.cooldown) else nil
			)
			PosterKit.placeRow(row, INFO_X + 12, y)
			row.root.ZIndex = 4
			y += made.height + 4
		end
		-- the pose: the room above the frame, in the window's own coordinates (the page stands at body PAGE_AT)
		-- BIG, and allowed to overlap (the owner, 2026-11-20: "it can be a little bigger and underlap its surrounding
		-- uis if need, can also popout the ui and underlap the title"): a 400 x 440 view over the info column whose
		-- foot stands POSE_SINK units down behind the info frame (the page is drawn over the pose) and whose top may
		-- rise past the window's top edge. The first two tries, fitted into the room above the frame, drew the
		-- avatar too small.
		local POSE = Vector2.new(400, 440)
		local POSE_SINK = 60
		local frameTopInSlide = BORDER + 8 + PAGE_AT + infoTop
		preview.frame.Position = UDim2.fromOffset(
			BORDER + 34 + INFO_X + INFO_W / 2 - POSE.X / 2,
			frameTopInSlide + POSE_SINK - POSE.Y
		)
		preview.frame.Size = UDim2.fromOffset(POSE.X, POSE.Y)
		preview.show(pick, owned[pick] == true)
		if fresh then
			PosterKit.pop(info.root, info.scale, 0.08, 1, 0)
			PosterKit.pop(heading, make("UIScale", heading, {}), 0.12, 1, 0)
		end
		local state = standing(pick, wearing, owned)
		-- the one thing to do with the picked class: under the tiles
		local x, top = TILE_X + (TILE_COLS * 144 - 12 - 250) / 2, TILE_Y + 3 * 124 + 18
		if state == "EQUIPPED" and not inRound() and pick ~= book.DefaultKit then
			wornAction(page, x, top)
		elseif state == "EQUIPPED" then
			action(page, x, top, "Equipped", "off")
		elseif state == "NOT OWNED" then
			action(page, x, top, "See it in the Shop", "buy", function()
				open("shop")
			end, nil, 40)
		elseif inRound() then
			action(page, x, top, "Locked in a round", "off")
		else
			action(page, x, top, "Equip", "go", function()
				askedEquip = os.clock()
				ability:Equip(pick)
			end, nil, 40)
		end
	end

	-- A planned thing: a plain outlined slab that says so (the mockup's dashed one; Roblox draws no dashes).
	local function plannedSlab(
		x: number,
		y: number,
		width: number,
		name: string,
		words_: string
	): Frame
		local slab = make("Frame", page, {
			Name = name,
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(x, y),
			Size = UDim2.fromOffset(width, 181),
		})
		local ring = make("Frame", slab, {
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(2, 2),
			Size = UDim2.new(1, -4, 1, -4),
		})
		make("UIStroke", ring, { Color = colour("ink.900"), Thickness = 4 })
		Poster.text(slab, "display", 30, "ink.900", {
			Position = UDim2.fromOffset(22, 20),
			Size = UDim2.new(1, -44, 0, 45),
			Text = string.upper(name),
		})
		Poster.note(slab, 17, {
			Position = UDim2.fromOffset(22, 69),
			Size = UDim2.new(1, -44, 0, 48),
			Text = words_,
			TextWrapped = true,
			TextYAlignment = Enum.TextYAlignment.Top,
		})
		PosterKit.tag(slab, "Planned", { Position = UDim2.new(0, 22, 1, -46) })
		return slab
	end

	local function drawShop(fresh: boolean)
		tint(colour(TONES.shop))
		setWord("Shop")
		setTitle("Shop")
		sub.Text = "Classes · pay with coins"
		local owned = ability:GetOwned()
		local coins = ability:GetCoins()
		local x, y, rowHeight, count = 40, 128 - PAGE_TOP, 0, 0
		local function place(width: number, height: number): (number, number)
			if x > 40 and x + width > 40 + 796 then
				x = 40
				y += rowHeight + 14
				rowHeight = 0
			end
			local atX, atY = x, y
			x += width + 14
			rowHeight = math.max(rowHeight, height)
			return atX, atY
		end
		for _, id in classOrder() do
			local kit = book.Kits[id]
			if not owned[id] then
				count += 1
				local sure = confirming == id
				local height = if sure then 181 + 56 else 181
				local atX, atY = place(286, height)
				local cut = PosterKit.cut(
					page,
					"slab",
					Vector2.new(286, height),
					classColour(id),
					Vector2.new(5, 6)
				)
				PosterKit.place(cut, atX, atY)
				className(cut.face, kit.name, 30, 18, 16, 45)
				Poster.note(cut.face, 17, {
					Position = UDim2.fromOffset(18, 65),
					Size = UDim2.fromOffset(250, 24),
					Text = `{kit.mobility.name} · {kit.attack.name}`,
				})
				if inRound() then
					action(cut.face, 18, 99, "Locked in a round", "off")
				elseif coins < kit.price then
					action(cut.face, 18, 99, `Need {kit.price - coins} more`, "off")
				elseif sure then
					-- the second press spends the Coins
					action(cut.face, 18, 99, `Confirm · {kit.price}`, "sure", function()
						confirming = nil
						askedBuy = os.clock()
						ability:Buy(id)
					end, nil, count * 2)
					action(cut.face, 18, 99 + 66 + 8, "Cancel", "plain", function()
						confirming = nil
						draw(false)
					end, 48, count * 2 + 1)
				else
					action(cut.face, 18, 99, `Buy · {kit.price}`, "buy", function()
						confirming = id
						draw(false)
					end, nil, count * 2)
				end
				if fresh then
					PosterKit.pop(cut.root, cut.scale, 0.12 + (count - 1) * 0.04)
				end
			end
		end
		if count == 0 then
			local atX, atY = place(286, 120)
			local cut = PosterKit.cut(
				page,
				"slab",
				Vector2.new(286, 120),
				colour("ivory.50"),
				Vector2.new(5, 6)
			)
			PosterKit.place(cut, atX, atY)
			Poster.text(cut.face, "display", 30, "ink.900", {
				Position = UDim2.fromOffset(18, 16),
				Size = UDim2.fromOffset(250, 45),
				Text = "ALL OWNED",
			})
			Poster.note(cut.face, 17, {
				Position = UDim2.fromOffset(18, 65),
				Size = UDim2.fromOffset(250, 24),
				Text = "You own every class.",
			})
		end
		for _, name in { "Passes", "Cosmetics" } do
			local atX, atY = place(294, 181)
			plannedSlab(atX, atY, 294, name, "Planned. Not in the game yet.")
		end
		page.CanvasSize = UDim2.fromOffset(0, y + rowHeight + 24)
	end

	local function drawRanked()
		tint(colour(TONES.ranked))
		setWord("Ranked")
		setTitle("Ranked")
		sub.Text = "Planned · not in the game yet"
		-- the mockup's one cream slab (420 wide inside 18 of padding), not a dashed "planned" one
		local cut = PosterKit.cut(
			page,
			"slab",
			Vector2.new(456, 166),
			colour("ivory.50"),
			Vector2.new(5, 6)
		)
		PosterKit.place(cut, 40, 128 - PAGE_TOP)
		Poster.text(cut.face, "display", 30, "ink.900", {
			Position = UDim2.fromOffset(18, 16),
			Size = UDim2.fromOffset(420, 45),
			Text = "COMING LATER",
		})
		Poster.note(cut.face, 16, {
			Position = UDim2.fromOffset(18, 65),
			Size = UDim2.fromOffset(420, 50),
			Text = "This screen is a placeholder. The game has no ranked system, so no ranks, seasons or rewards are shown.",
			TextWrapped = true,
			TextYAlignment = Enum.TextYAlignment.Top,
		})
		PosterKit.tag(cut.face, "Planned", { Position = UDim2.fromOffset(18, 123) })
	end

	-- Rows in two columns (`.list`): each pair as tall as its taller row.
	type Item = {
		key: string?,
		name: string,
		detail: string?,
		right: string?,
		press: (() -> ())?,
	}
	local function drawList(items: { Item }, fresh: boolean)
		local y = 128 - PAGE_TOP
		for index = 1, #items, 2 do
			local height = 46
			for offset = 0, 1 do
				local item = items[index + offset]
				if item and item.detail and item.detail ~= "" then
					-- every line the note needs gets its room (with two heights only, Punch's three-line detail
					-- lost its last word; 2026-11-18)
					height = math.max(height, PosterKit.rowHeight(381, item.key, item.detail))
				end
			end
			for offset = 0, 1 do
				local item = items[index + offset]
				if item then
					local row = PosterKit.row(
						page,
						381,
						height,
						item.key,
						item.name,
						item.detail,
						item.right
					)
					PosterKit.placeRow(row, 40 + offset * 399, y)
					if item.press then
						PosterKit.pressRow(row, item.press)
						if not Drift.lite then
							Drift.add("page", row.body, height, 3, index + offset)
						end
					end
					if fresh then
						PosterKit.pop(row.root, row.scale, 0.12 + (index + offset - 1) * 0.04)
					end
				end
			end
			y += height + 8
		end
		page.CanvasSize = UDim2.fromOffset(0, y + 16)
	end

	local function drawMoves(fresh: boolean)
		tint(colour(TONES.moves))
		setWord("Moves")
		setTitle("Moves")
		local device = deviceOf()
		sub.Text = if device == "touch"
			then "Controls on touch"
			elseif device == "gamepad" then "Controls on a gamepad"
			else "Controls on keyboard and mouse"
		local items: { Item } = {}
		for _, move in (HudTheme.Guide :: any)[device] or {} do
			local name, detail = splitMove(move.action)
			table.insert(items, { key = move.key, name = name, detail = detail })
		end
		table.insert(items, 5, {
			key = if device == "gamepad" then "Up" elseif device == "touch" then "Ult" else "G",
			name = "Ultimate",
			detail = "When ULT READY shows, land a hit, then press it.",
		})
		drawList(items, fresh)
	end

	-- MORE is a lobby page: Settings, Spectate and AFK have their own buttons on the right edge (NavController),
	-- so it lists only what is planned. In a round there is no More page; MENU opens Settings.
	local function drawMore(fresh: boolean)
		tint(colour(TONES.more))
		setWord("More")
		setTitle("More")
		sub.Text = "Coming later"
		local items: { Item } = {}
		for _, name in PLANNED do
			table.insert(items, { name = name, right = "PLANNED" })
		end
		drawList(items, fresh)
	end

	-- SETTINGS: on purpose the PLAIN page (the owner, 2026-11-18: "similar style but looks different ... more
	-- bland, and the toggles should be more readable"). The window goes a pale grey with no repeated word behind
	-- it, and each setting is one flat cream row that reads left to right: its name, a "?" that shows what it
	-- does while the pointer is on it (a tap shows it for a few seconds), and a real switch at the right, told by
	-- its word (ON / OFF), its colour and where its knob stands. Nothing here tilts or drifts.
	local function settingRow(setting: { id: string, name: string, help: string }, y: number)
		local ink = colour("ink.900")
		local row = make("Frame", page, {
			Name = "Setting_" .. setting.id,
			BackgroundColor3 = colour("ivory.50"),
			BorderSizePixel = 0,
			Position = UDim2.fromOffset(SROW.X, y),
			Size = UDim2.fromOffset(SROW.Width, SROW.Height),
		})
		make("UICorner", row, { CornerRadius = UDim.new(0, 8) })
		make("UIStroke", row, { Color = ink, Thickness = 3 })
		local press = make("TextButton", row, {
			Name = "Press",
			BackgroundTransparency = 1,
			Size = UDim2.fromScale(1, 1),
			Text = "",
			AutoButtonColor = false,
			ZIndex = 1,
		})
		local left = make("Frame", row, {
			Name = "Left",
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(18, 0),
			Size = UDim2.new(1, -18 - SROW.Switch.X - 28, 1, 0),
			ZIndex = 2,
		})
		make("UIListLayout", left, {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder,
			Padding = UDim.new(0, 10),
		})
		Poster.text(left, "label", 20, "ink.900", {
			Name = "Name",
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromOffset(0, SROW.Height),
			Text = setting.name,
			LayoutOrder = 1,
			ZIndex = 2,
		})
		local help = make("TextButton", left, {
			Name = "Help",
			BackgroundColor3 = ink,
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(26, 26),
			Text = "",
			AutoButtonColor = false,
			LayoutOrder = 2,
			ZIndex = 3,
		})
		make("UICorner", help, { CornerRadius = UDim.new(0.5, 0) })
		Poster.text(help, "label", 16, "ivory.50", {
			Size = UDim2.fromScale(1, 1),
			Text = "?",
			TextXAlignment = Enum.TextXAlignment.Center,
			ZIndex = 3,
		})
		local tip = Poster.text(left, "label", 15, "ivory.50", {
			Name = "Tip",
			AutomaticSize = Enum.AutomaticSize.X,
			BackgroundColor3 = ink,
			BackgroundTransparency = 0,
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(0, 32),
			Text = setting.help,
			Visible = false,
			LayoutOrder = 3,
			ZIndex = 3,
		})
		make("UICorner", tip, { CornerRadius = UDim.new(0, 6) })
		make("UIPadding", tip, { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) })

		-- the switch: green with ON and the knob at the right, grey with OFF and the knob at the left
		local size = SROW.Switch
		local switch = make("Frame", row, {
			Name = "Switch",
			AnchorPoint = Vector2.new(1, 0.5),
			BorderSizePixel = 0,
			Position = UDim2.new(1, -14, 0.5, 0),
			Size = UDim2.fromOffset(size.X, size.Y),
			ZIndex = 2,
		})
		make("UICorner", switch, { CornerRadius = UDim.new(0.5, 0) })
		make("UIStroke", switch, { Color = ink, Thickness = 3 })
		local word = Poster.text(
			switch,
			"label",
			15,
			"ink.900",
			{ Size = UDim2.fromScale(1, 1), ZIndex = 2 }
		)
		make("UIPadding", word, { PaddingLeft = UDim.new(0, 13), PaddingRight = UDim.new(0, 11) })
		local knob = make("Frame", switch, {
			Name = "Knob",
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundColor3 = colour("ivory.50"),
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(SROW.Knob, SROW.Knob),
			ZIndex = 3,
		})
		make("UICorner", knob, { CornerRadius = UDim.new(0.5, 0) })
		make("UIStroke", knob, { Color = ink, Thickness = 3 })
		local knobX = size.Y / 2
		local function paint(animate: boolean)
			local on = settingsState[setting.id] == true
			switch.BackgroundColor3 = colour(if on then "go.400" else "stone.300")
			word.Text = if on then "ON" else "OFF"
			word.TextXAlignment = if on then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
			local from, to = knobX, if on then size.X - size.Y / 2 else size.Y / 2
			Poster.run(knob, if animate then 0.18 else 0, function(t: number)
				knobX = from + (to - from) * PosterEase.easeOut(t)
				knob.Position = UDim2.new(0, knobX, 0.5, 0)
			end)
		end
		paint(false)

		press.MouseEnter:Connect(function()
			UiSound.hover()
			row.BackgroundColor3 = Color3.new(1, 1, 1)
		end)
		press.MouseLeave:Connect(function()
			row.BackgroundColor3 = colour("ivory.50")
		end)
		press.MouseButton1Down:Connect(function()
			UiSound.play("ui_press")
		end)
		press.Activated:Connect(function()
			settingsState[setting.id] = not settingsState[setting.id]
			paint(true)
			MenuController.SettingChanged:Fire(setting.id, settingsState[setting.id])
			if settingRemote then
				settingRemote:FireServer(setting.id, settingsState[setting.id])
			end
		end)
		-- the "?": what the setting does, while the pointer is on it; a tap shows it for a few seconds
		local shownAt = 0
		local function showTip(on: boolean)
			tip.Visible = on
			if on then
				shownAt = os.clock()
			end
		end
		help.MouseEnter:Connect(function()
			UiSound.hover()
			showTip(true)
		end)
		help.Activated:Connect(function()
			showTip(true)
		end)
		help.MouseLeave:Connect(function()
			if UserInputService:GetLastInputType() ~= Enum.UserInputType.Touch then
				showTip(false)
				return
			end
			local mine = os.clock()
			shownAt = mine
			task.delay(SROW.TipHold, function()
				if tip.Parent and shownAt == mine then
					tip.Visible = false
				end
			end)
		end)
	end

	local function drawSettings(_fresh: boolean)
		tint(colour("ivory.50"):Lerp(colour("stone.300"), 0.45))
		setWord("") -- no repeated word behind this page
		setTitle("Settings")
		sub.Text = "What you see and feel in a fight"
		local y = 128 - PAGE_TOP
		for _, setting in SETTINGS do
			settingRow(setting, y)
			y += SROW.Height + SROW.Gap
		end
		-- whether your progress is being saved: one quiet line, not a row
		local saving = ability:IsReady() and not ability:IsTemporary()
		Poster.note(page, 18, {
			Name = "Saving",
			Position = UDim2.fromOffset(SROW.X + 4, y + 2),
			Size = UDim2.fromOffset(SROW.Width, 28),
			Text = if not ability:IsReady()
				then "LOADING YOUR DATA  ·  One moment."
				elseif saving then "SAVED  ·  Your Coins and classes are saved."
				else "NOT SAVING  ·  Changes are lost when you leave this session.",
			TextTransparency = 0.25,
		})
		y += 34
		page.CanvasSize = UDim2.fromOffset(0, y + 16)
	end

	draw = function(fresh: boolean)
		local now = entry
		if not now then
			return
		end
		clear()
		if now ~= "classes" then
			preview.hide()
		end
		if now == "classes" then
			drawClasses(fresh)
		elseif now == "shop" then
			drawShop(fresh)
		elseif now == "ranked" then
			drawRanked()
		elseif now == "moves" then
			drawMoves(fresh)
		elseif now == "settings" then
			drawSettings(fresh)
		else
			drawMore(fresh)
		end
		if fresh then
			-- the title slams in: twice its size and turned 16 degrees, on the spring over 0.6 s
			Poster.run(titleBox, 0.6, function(t: number)
				local s = spring(t)
				titleScale.Scale = 2.1 + (1 - 2.1) * s
				titlePivot.Rotation = -16 + (titleRest + 16) * s
			end)
		end
	end

	-- OPEN AND CLOSE -------------------------------------------------------------------------------------
	-- Where the window stands and how big: in the room that is left, so it never lies over anything (owner,
	-- 2026-11-17). Above it is the HUD's strip; left of it, in the lobby, the menu strips (the open one sits out
	-- to the right); under it, in a round, the skill tiles and the ULT READY badge over them, and in the lobby
	-- the spectating chip. It is `Fit.Window` of the mockup's size where that fits, and smaller where it doesn't.
	local away = SHEET.X * 1.12 -- how far right it starts and leaves, in its own units
	local function layout()
		local stage = PosterKit.stage()
		local fit = PosterKit.Fit
		local round = inRound()
		local strip = HudTheme.Strip
		local top = stage.top + strip.Top + strip.Tall * strip.Shrink * stage.hud + 8
		local below = if round and deviceOf() ~= "touch"
			then 24 + 190 * stage.hud + 8
			else 16 + 40 * stage.hud + 16
		local left = if round then 26 * stage.scale else NAV_RIGHT * stage.nav
		local right = 26 * stage.scale
		local roomX = stage.view.X - left - right
		local roomY = stage.view.Y - top - below
		setTall(if round then ROUND_TALL else SHEET.Y)
		setTilt(decor.Rotation) -- the X keeps its corner at the new height
		local want = math.clamp(stage.scale * fit.Window, fit.WindowMin, fit.WindowMax)
		-- (the 12 is the paper's hard shadow, which is part of what must fit)
		local scale =
			math.max(math.min(want, roomX / (SHEET.X + 12), roomY / (sheetTall + 12)), 0.3)
		holderScale.Scale = scale
		-- in the MIDDLE OF THE SCREEN (owner, 2026-11-17: centred in the room beside the strips it looked off
		-- centre), moved right only as far as the menu strips make it
		local wide = SHEET.X * scale
		local x =
			math.clamp((stage.view.X - wide) / 2, left, math.max(left, stage.view.X - right - wide))
		holder.Position = UDim2.fromOffset(x, top + math.max(0, roomY - sheetTall * scale) * 0.4)
		away = math.max(SHEET.X * 1.12, (stage.view.X - x) / scale + 60)
	end

	-- THE BLUR (owner, 2026-11-17): the world behind the open window goes a little soft, fading in over a quarter
	-- second and out a little faster, so it never snaps. Not in a round: you are still fighting and have to see
	-- it. Not at the two lowest graphics levels: a whole-screen effect is the first thing a weak phone can't
	-- afford. Under Reduced Motion it is set at once.
	local blur: BlurEffect? = nil
	local blurTween: Tween? = nil
	local function lowGraphics(): boolean
		local ok, level = pcall(function()
			return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
		end)
		return ok and level >= 1 and level <= 2
	end
	local function setBlur(on: boolean)
		local want = on and not inRound() and not lowGraphics()
		if want and not blur then
			blur = make("BlurEffect", Lighting, { Name = "HT_MenuBlur", Size = 0, Enabled = false })
		end
		local effect = blur
		if not effect then
			return
		end
		if blurTween then
			blurTween:Cancel()
			blurTween = nil
		end
		local goal = if want then BLUR.Size else 0
		if want then
			effect.Enabled = true
		elseif not effect.Enabled then
			return
		end
		if HudMotion.reduced() then
			effect.Size = goal
			effect.Enabled = want
			return
		end
		local tween = TweenService:Create(
			effect,
			TweenInfo.new(
				if want then BLUR.In else BLUR.Out,
				Enum.EasingStyle.Quad,
				Enum.EasingDirection.Out
			),
			{ Size = goal }
		)
		blurTween = tween
		tween.Completed:Connect(function(state: Enum.PlaybackState)
			if state == Enum.PlaybackState.Completed and not want then
				effect.Enabled = false
			end
		end)
		tween:Play()
	end

	local function onCloseKey(_: string, state: Enum.UserInputState): Enum.ContextActionResult
		if state == Enum.UserInputState.Begin then
			close()
		end
		return Enum.ContextActionResult.Sink -- every state, so the release never reaches the dash
	end

	open = function(to: string)
		if inRound() and to == "more" then
			to = "settings"
		end
		if inRound() and not IN_ROUND_OK[to] then
			return
		end
		local was = entry
		entry = to
		lastEntry = to
		confirming = nil
		layout()
		if not was then
			UiSound.play("ui_open")
			holder.Visible = true
			driftSince = os.clock()
			ContextActionService:BindActionAtPriority(
				CLOSE_ACTION,
				onCloseKey,
				false,
				Enum.ContextActionPriority.High.Value + 1,
				Enum.KeyCode.ButtonB
			)
			-- it comes in from the right, tipped 3 degrees, over 0.7 s. Its TURN settles on the spring; its PLACE
			-- on a curve that only just passes home. (Both were on the spring, which overshoots by a sixth: over
			-- this long a run that carried the window about 170 units too far left, across the menu strips, for
			-- a moment; caught in a capture, 2026-11-18. Callouts learned the same thing for its glide.)
			Poster.run(slide, 0.7, function(t: number)
				local s = spring(t)
				slide.Position = UDim2.new(0.5, away * (1 - slideIn(t)), 0.5, 0)
				setTilt(3 + (TILT - 3) * s)
			end)
		elseif was ~= to then
			UiSound.play("ui_page")
			hit()
		end
		draw(true)
		setDrift(true)
		setSwing(true)
		Drift.show("window", true)
		Drift.show("page", true)
		setBlur(true)
		MenuController.Changed:Fire(to)
	end

	close = function()
		if not entry then
			return
		end
		entry = nil
		confirming = nil
		preview.hide()
		UiSound.play("ui_close")
		ContextActionService:UnbindAction(CLOSE_ACTION)
		setDrift(false)
		setSwing(false)
		Drift.show("window", false)
		Drift.show("page", false)
		setBlur(false)
		MenuController.Changed:Fire(nil)
		local function gone()
			if not entry then
				holder.Visible = false
				clear()
			end
		end
		if HudMotion.reduced() then
			gone()
			return
		end
		-- it leaves the way it came, quickly (0.12 s)
		Poster.run(slide, 0.12, function(t: number)
			local e = PosterEase.easeIn(t)
			slide.Position = UDim2.new(0.5, away * e, 0.5, 0)
			setTilt(TILT + (3 - TILT) * e)
		end, gone)
	end

	-- the X: pink, 12 in from the top-right corner. 62 x 62 (the mockup's is 54): the window is drawn smaller
	-- than the mockup's, and this has to stay easy to hit
	local closeCut = PosterKit.cut(slide, "close", Vector2.new(62, 62), colour("danger.600"))
	closeCut.fill:SetAttribute("HT_Finish", "plain") -- (no sparkles on the X: the owner, 2026-11-20)
	PosterKit.place(closeCut, SHEET.X - BORDER - 12 - 62, BORDER + 12)
	closeCut.root.ZIndex = 7
	-- It keeps its place by the paper's top-right corner while the paper leans (it stays upright itself: small
	-- lettering is never turned). Standing still while the paper kicked to 4 degrees, its corner stuck out past
	-- the border (seen with the kick frozen, 2026-11-18).
	do
		local restAt = Vector2.new(closeCut.root.Position.X.Offset, closeCut.root.Position.Y.Offset)
		table.insert(tiltFollowers, function(degrees: number)
			local centre = Vector2.new(SHEET.X / 2, sheetTall / 2)
			local from = restAt - centre
			local angle = math.rad(degrees)
			closeCut.root.Position = UDim2.fromOffset(
				centre.X + from.X * math.cos(angle) - from.Y * math.sin(angle),
				centre.Y + from.X * math.sin(angle) + from.Y * math.cos(angle)
			)
		end)
		setTilt(TILT)
	end
	-- (ink since the soft palette, 2026-11-19: cream on the pastel pink was too faint)
	Poster.text(closeCut.face, "display", 28, "ink.900", {
		Size = UDim2.fromScale(1, 1),
		Text = "X",
		TextXAlignment = Enum.TextXAlignment.Center,
	})
	PosterKit.pressable(closeCut, function()
		close()
	end)
	Drift.add("window", closeCut.body, 62, 5) -- up and down only: the X is a letter

	MenuController._open = open
	MenuController._close = close
	MenuController._entry = function(): string?
		return entry
	end
	MenuController._toast = showToast

	ContextActionService:BindAction(TOGGLE_ACTION, function(_: string, state: Enum.UserInputState)
		if state == Enum.UserInputState.Begin then
			if entry then
				close()
			else
				open(if inRound() then "more" else lastEntry)
			end
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.KeyCode.M)

	local function redraw()
		if entry then
			if inRound() and not IN_ROUND_OK[entry] then
				close()
			else
				draw(false)
			end
		end
	end
	local function ownedCount(): number
		local count = 0
		for _ in ability:GetOwned() do
			count += 1
		end
		return count
	end
	local ownedBefore = ownedCount()
	ability.InventoryChanged:Connect(function()
		-- bought: the owned list grew after a Confirm, never on the first Buy press or as the profile loads
		local count = ownedCount()
		if count > ownedBefore and os.clock() - askedBuy < ASKED_FOR then
			askedBuy = -math.huge
			UiSound.play("ui_buy")
		end
		ownedBefore = count
		redraw()
	end)
	ability.KitChanged:Connect(function()
		if os.clock() - askedEquip < ASKED_FOR then
			askedEquip = -math.huge
			UiSound.play("ui_equip")
		end
		-- a class just equipped is the one the window shows. When that CHANGES what the Classes page shows
		-- (unequipping drops you back to the starting class), the page changes the way it does when you pick a
		-- tile: the band sweeps across and the paper kicks. It used to snap (the owner, 2026-11-18).
		local now = ability:GetKitId()
		local moved = now ~= pick
		pick = now
		if moved and entry == "classes" then
			hit()
		end
		redraw()
	end)
	player:GetAttributeChangedSignal("HT_AFK"):Connect(redraw)
	player:GetAttributeChangedSignal("HT_InRound"):Connect(function()
		-- a round starting or ending moves what the window has to stand clear of, and a fight is never blurred
		layout()
		redraw()
		setBlur(entry ~= nil)
	end)
	UserInputService.LastInputTypeChanged:Connect(layout)
	local function watchCamera()
		local camera = workspace.CurrentCamera
		if camera then
			camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
		end
		layout()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(watchCamera)
	watchCamera()
	tint(fieldColour)
	local playerGui = player:WaitForChild("PlayerGui")
	gui.Parent = playerGui
	toastGui.Parent = playerGui
end

--- Opens or closes the window (on the page it last showed).
function MenuController:SetOpen(open: boolean)
	if open and self._open then
		self._open("classes")
	elseif not open and self._close then
		self._close()
	end
end

--- Opens the window on a page: "classes", "shop", "ranked", "moves", "more" or "settings". The old window's
--- names ("Shop", "Abilities", "Cosmetics") still work.
function MenuController:Open(tab: string)
	local entry = OLD_NAMES[tab] or tab
	if self._open and (entry == "classes" or TITLES[entry]) then
		self._open(entry)
	end
end

--- Closes the window.
function MenuController:Close()
	if self._close then
		self._close()
	end
end

--- Opens the Settings page.
function MenuController:OpenSettings()
	if self._open then
		self._open("settings")
	end
end

--- Whether a Settings switch is on (nil before the menu has started, or for a switch that does not exist).
--- They are saved with the player's profile.
function MenuController:GetSetting(id: string): boolean?
	local state = self._settings
	return if state then state[id] else nil
end

--- The page that is open, or nil.
function MenuController:GetEntry(): string?
	return if self._entry then self._entry() else nil
end

--- Shows a line in the toast (top centre, under the strip).
function MenuController:Toast(message: string)
	if self._toast then
		self._toast(message)
	end
end

return MenuController
