--!strict
-- InterimHud - what the INTERIM controls look like (spicycaik, 2026-12-06: "add back like some decent looking ui so
-- that i can control stuff"), restyled 2026-12-11 in the game's chunky simulator look ("pls make the guis more
-- stylish and good looking ... references from popular roblox games particularly like simulators or like those pet
-- things"; the plan design/ui-style-plan.md, agreed "Yes, all four"). Controllers/InterimHudController decides what
-- state each piece is in; this file says how each state looks, and builds on Ui/Candy (the shared builders) and
-- Shared/Core/CandyLook (the tested rules). DELETE BOTH FILES when the new HUD has these controls.
--
-- THE STATE TABLE (one look per state; the face's job colour says what a thing does, the outline says choice):
--   STRIP BTN   rest            a blue (menu) slab, its glossy icon on the face, its name in outlined words under it
--               under pointer   grows 6 % and lightens (Candy); its hint pill shows beside it while no panel is open
--               panel open      outline white, 4 units
--               AFK on          the slab goes green (on), outline ink
--   PANEL       the light tray, ink rim, faint diagonal bands, a blue header slab with the title in outlined words.
--               Foot line, reading text on the tray: the standing hint (quiet), a note (dark), or the server's
--               refusal (red).
--   KIT CARD    a slate (plain) slab: the kit's portrait on the left, its name in outlined words, a state badge
--               picked          outline blue, 4 units. The panel describes exactly the picked card, or the worn kit
--               described       slow white rays turn behind its portrait
--               badges          price      gold (money) badge: the coin and the number
--                               waiting    green (go) badge BUY! (a second press buys)
--                               owned      blue (menu) badge WEAR
--                               worn       green (go) badge WORN with the tick
--                               locked     (a player in a round, every card but the worn one) the card and its
--                                          badge go flat stone, the lock on the badge
--   SWITCH      Candy.toggle: green, knob right, ON; slate, knob left, OFF
--   KEY CAP     a small blue badge with the letter in outlined words, then the skill's name in reading text
--   COINS       on the kits header: the coin, then the count in outlined words
--   DIM         ink at 45 %, its own full-screen gui (top bar and safe areas included)
--   SPEED BAR   unchanged in place and meaning (track, fill, notch, tick), with the ink rim and round ends
--
-- WHAT EACH COLOUR MEANS (Core/CandyLook): green = on and go, red = close or no, blue = menu and choice,
-- gold = money only, slate = everything else. No kit colours (the owner, 2026-12-06).
--
-- LAYOUT: unchanged from the interim build: every piece placed together at the smallest window first, one scale
-- (1280 x 720 design units), an open panel is the only open thing, a panel shrinks to fit and grows downward only.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Candy = require(script.Parent.Candy)
local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local Tokens = require(ReplicatedStorage.Shared.Tokens)

local InterimHud = {}

InterimHud.Spec = {
	KitsKey = "K",
	-- 0.92 keeps a 52-unit button near 48 px and 15-unit text near 14 px
	Scale = { Reference = Vector2.new(1280, 720), Min = 0.92, Max = 1.35 },
	Stroke = 3,
	Edge = 12,
	Gap = 10,
	Dim = 0.45,
	Text = { Title = 24, Name = 20, Body = 16, Badge = 16, Label = 13, Blurb = 18, Row = 20 },
	-- the side cluster: pictures that ARE the buttons, two columns (round 2, section 2)
	Strip = {
		Button = 64,
		Label = 20,
		LabelText = 15,
		Columns = 2,
		Across = 12,
		Down = 10,
		Height = 0.42,
	},
	Panel = { Band = 44, Pad = 20, Foot = 34 },
	Kits = {
		Columns = 4,
		-- tall tiles like Pet Simulator 99's: the portrait on top, the name, then the badge (the owner: the wide
		-- strips were "small and long" and "super cramped")
		Card = Vector2.new(140, 184),
		Gap = 16,
		Portrait = 100,
		Badge = Vector2.new(116, 32),
		Coin = 20,
		Key = 26,
		Skills = 28,
		Lines = 6,
	},
	Settings = { Width = 400, Switch = Vector2.new(88, 42), Between = 16 },
	Switches = { -- Core/PlayerSettings; "roster" hides the fighters' row of the round HUD (RoundHudController)
		{ id = "roster", label = "Fighter row" },
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
		{ id = "cinematics", label = "Cinematics" },
		{ id = "music", label = "Music" },
		{ id = "vibration", label = "Vibration" },
	},
	Bar = { Width = 220, Height = 12, Y = 0.92, Notch = 2, Tick = Vector2.new(4, 20) },
}

-- Colours the controller paints with, by meaning. Hex strings from Core/CandyLook, or token names where the
-- speed bar keeps its old ones.
InterimHud.Tone = {
	Ink = CandyLook.Ink,
	Text = CandyLook.BodyText, -- reading text on the tray
	Quiet = CandyLook.QuietText,
	No = CandyLook.Jobs.no.base,
	Choice = CandyLook.Jobs.menu.base, -- the picked card's outline
	Open = "#FFFFFF", -- the open panel's strip button outline
	-- the speed bar (unchanged meanings)
	BarTrack = "#" .. Tokens.colour("ink.900"):ToHex(),
	BarFill = "#" .. Tokens.colour("stone.300"):ToHex(),
	BarFull = "#" .. Tokens.colour("teal.400"):ToHex(),
	BarTick = "#" .. Tokens.colour("ivory.50"):ToHex(),
}

local spec = InterimHud.Spec

function InterimHud.colour(hexOrToken: string): Color3
	if string.sub(hexOrToken, 1, 1) == "#" then
		return Color3.fromHex(hexOrToken)
	end
	local ok, c = pcall(Tokens.colour, hexOrToken)
	return if ok then c else Color3.fromHex(hexOrToken)
end

export type Panel = {
	gui: Frame,
	readout: Frame, -- the top right, left of the X
	close: TextButton, -- the red X: closes the panel
	tones: Candy.Tones, -- the panel's own colour (CandyLook.Panels)
	foot: TextLabel,
	tallest: Vector2, -- the size it is fitted and centred by
	setBody: (units: number) -> (), -- grows or shrinks downward only
	place: (scale: number) -> (),
}

InterimHud.Hint = "Press anywhere outside to close"

--- A panel `width` units wide holding up to `body` units of content between its header and its foot line.
--- Content goes on `gui` from y = InterimHud.top(), inset Spec.Panel.Pad. Hidden until shown.
function InterimHud.panel(
	parent: Instance,
	name: string,
	title: string,
	width: number,
	body: number,
	colour: string, -- a CandyLook.Panels name
	icon: string? -- the title's picture
): Panel
	local p = spec.Panel
	local top = InterimHud.top()
	local tallest = Vector2.new(width, top + body + p.Foot)
	local candy = Candy.panel(parent, name, title, tallest, CandyLook.Panels[colour], p.Band, icon)
	local gui = candy.gui
	gui.AnchorPoint = Vector2.new(0.5, 0)
	gui.ZIndex = 10
	gui.Visible = false

	local foot = Candy.read(gui, "Foot", spec.Text.Body, InterimHud.Tone.Quiet)
	foot.AnchorPoint = Vector2.new(0, 1)
	foot.Position = UDim2.new(0, p.Pad, 1, 0)
	foot.Size = UDim2.new(1, -p.Pad * 2, 0, p.Foot)

	local function place(scale: number)
		gui.Position = UDim2.new(0.5, 0, 0.5, -tallest.Y * scale / 2)
	end
	place(1)
	return {
		gui = gui,
		readout = candy.readout,
		close = candy.close,
		tones = candy.tones,
		foot = foot,
		tallest = tallest,
		setBody = function(units: number)
			gui.Size = UDim2.fromOffset(width, math.min(top + units + p.Foot, tallest.Y))
		end,
		place = place,
	}
end

--- Where a panel's content starts: under the header (inset 8) with a gap.
function InterimHud.top(): number
	return 8 + spec.Panel.Band + spec.Gap + 2
end

--- The scale of every piece in a screen of this size.
function InterimHud.scaleFor(view: Vector2): number
	local rule = spec.Scale
	return math.clamp(
		math.min(view.X / rule.Reference.X, view.Y / rule.Reference.Y),
		rule.Min,
		rule.Max
	)
end

--- A panel's scale: the screen's, smaller if `size` would not fit with Spec.Edge to spare and clear of the strip.
function InterimHud.fitScale(view: Vector2, size: Vector2): number
	local base = InterimHud.scaleFor(view)
	local roomY = (view.Y - spec.Edge * 2) / size.Y
	local cluster = (spec.Strip.Button * spec.Strip.Columns + spec.Strip.Across) * base
	local roomX = (view.X - (spec.Edge + cluster + spec.Gap) * 2) / size.X
	return math.max(math.min(base, roomY, roomX), 0.1)
end

return InterimHud
