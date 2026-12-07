--!strict
-- InterimHud - what the INTERIM controls look like (spicycaik, 2026-12-06: "add back like some decent looking ui so
-- that i can control stuff ... u dont need to put too much effort"), and the builders they are made from. It stands
-- in until the HUD is rebuilt from the mock. Controllers/InterimHudController decides what state each piece is in.
-- DELETE BOTH FILES when the new HUD has these controls.
--
-- BASED ON: Shared/Tokens for every colour, and the HUD mock's page chrome (design/style/hud_page): a 2-unit
-- `--line` border on a dark panel, 10-12 unit corners, a white outline round the picked tile, key letters on a light
-- cap. The mock draws no menus; the panels are this file's own, in that chrome.
--
-- THE STATE TABLE, written before anything was drawn. Every drawn element is in it, and each is given a look on
-- every background it can sit on. Three channels never mix: the FACE shows activity (it lightens under the
-- pointer), the OUTLINE shows choice (yellow = on or worn, ivory = picked or open), the TEXT shows the value.
--
--   PANEL       face ink.900, outline line.300. A title band and a foot band of the same height, the title and
--               the foot line centred in them, so the space above and below the content is equal.
--               Foot line: the standing hint (stone), a note (ivory), or the server's refusal (red).
--   KIT CARD    normal          face ink.800, outline line.300, name ivory, value under it
--               under pointer   face ink.700 (only a normal card; a locked one does not react)
--               picked          outline ivory. The panel describes exactly the picked card (one variable), or
--                               the worn kit when none is picked
--               waiting         picked, value PRESS AGAIN in ivory (a second press buys)
--               worn            outline yellow, value WORN in yellow; wins over picked
--               locked          (a player in a round, every card but the worn one) face ink.900, the panel's own,
--                               so the card is only an outline; name and value stone.500; picked still shows
--               values          price: an ivory ring and the number in ivory (stone.500 when locked);
--                               OWNED in stone.300; WORN; PRESS AGAIN
--   STRIP BTN   normal          face ink.800, outline line.300, icon ivory
--               under pointer   face ink.700, and its hint beside it (a plate like the button's), only while no
--                               panel is open, so a hint can never meet a panel
--               panel open      outline ivory
--               AFK on          face and outline yellow, icon ink.950
--   SWITCH      on              face and outline yellow, ON in ink.950
--               off             face ink.600, outline line.300, OFF in stone.300; under the pointer face ink.700
--   KEY CAP     ivory face, letter ink.950, then the skill's name in ivory
--   COIN RING   a 2-unit ivory ring (stone.500 on a locked card). There is no coin picture: the gold art would be
--               a second yellow.
--   DIM         ink.950 at 45 %, its own full-screen gui (top bar and safe areas included)
--   SPEED BAR   track           face ink.900, outline line.300
--               fill            stone.300 (how fast the meter lets you go); teal.400 when the meter is full
--               notch           where the meter stops draining: a 2-unit line the bar's height. Over the fill it
--                               is ink.950, over the empty track it is stone.300, so it reads on both
--               tick            your real speed: 4 units wide, taller than the bar, ivory with a 1-unit ink.950
--                               edge, so it reads on the fill, on the empty track and on the world. Anchored
--                               along its own width, so it never leaves the bar at either end
--               readouts        developer only, ivory with a dark text stroke; hidden with the bar
--
-- WHAT EACH COLOUR MEANS (nothing else may use it):
--   yellow coral.500   ON: the worn kit, a switch that is on, AFK on
--   ivory ivory.50     text and icons; as an outline: picked, or the open panel's button; the speed tick
--   red danger.600     the server said no
--   stone.300          quiet text (hints, OWNED, OFF) and the speed bar's fill
--   stone.500          locked
--   teal.400           a full meter
--   ink.700/800/900/600/950, line.300   faces, the dim, edges and dark text, as in the table
-- Not used, by the owner's word ("Drop kit colours", 2026-12-06): kit colours, coloured emblems, the gold coin.
--
-- LAYOUT: every piece placed together at the smallest window first (a phone, about 300 px of usable height), and
-- every piece through one scale (1280 x 720 design units). An open panel is the only open thing: the screen dims,
-- the bar and readouts hide, the strip stays above the dim so the other panel is one press away. A panel shrinks
-- until it fits with Spec.Edge to spare and clear of the strip, and grows downward only, so its cards never move.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Typography = require(ReplicatedStorage.Shared.Typography)

local InterimHud = {}

InterimHud.Spec = {
	KitsKey = "K",
	-- 0.92 keeps a 48-unit button at 44 px (a thumb's least) and 15-unit text near 14 px
	Scale = { Reference = Vector2.new(1280, 720), Min = 0.92, Max = 1.35 },
	Stroke = 2,
	Edge = 12,
	Gap = 8,
	Dim = 0.45,
	Text = { Title = 24, Name = 17, Body = 15 }, -- Body is Tokens.textFloor
	Strip = { Button = 48, Icon = 26, Mark = 22, Height = 0.36 },
	Panel = { Band = 44, Pad = 14 }, -- the title band and the foot band are both Band tall
	Kits = { Columns = 4, Card = Vector2.new(120, 56), Ring = 12, Key = 22, Skills = 24, Lines = 6 },
	Settings = { Width = 300, Switch = Vector2.new(72, 42), Between = 10 },
	Switches = { -- Core/PlayerSettings; "roster" is left out, the roster it hid is gone
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
	},
	Bar = { Width = 220, Height = 10, Y = 0.92, Notch = 2, Tick = Vector2.new(4, 20) },
}

InterimHud.Tone = {
	On = "coral.500",
	Ink = "ink.950", -- dark text on yellow or ivory, the dim, the notch over the fill, the tick's edge
	Text = "ivory.50",
	Picked = "ivory.50",
	Quiet = "stone.300",
	Locked = "stone.500",
	No = "danger.600",
	Full = "teal.400",
	Line = "line.300",
	Panel = "ink.900",
	Plate = "ink.800",
	Pointer = "ink.700",
	Off = "ink.600",
}

local spec = InterimHud.Spec
local tone = InterimHud.Tone

function InterimHud.colour(name: string): Color3
	return Tokens.colour(name)
end

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

local function edge(parent: Instance, thickness: number, colourName: string): UIStroke
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Thickness = thickness
	s.Color = Tokens.colour(colourName)
	s.Parent = parent
	return s
end

--- Text: `size` units in a token colour, left-aligned and bold unless set otherwise, never under the floor.
function InterimHud.text(
	parent: Instance,
	name: string,
	size: number,
	colourName: string,
	weight: Enum.FontWeight?
): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = name
	t.BackgroundTransparency = 1
	t.FontFace = Typography.face(weight or Enum.FontWeight.Bold)
	t.TextSize = math.max(size, Tokens.textFloor)
	t.TextColor3 = Tokens.colour(colourName)
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.TextTruncate = Enum.TextTruncate.AtEnd
	t.Text = ""
	t.Parent = parent
	return t
end

export type Plate = {
	gui: GuiObject,
	-- the resting face and the outline (nil = the plain line). Only a resting Plate or Off face lightens under
	-- the pointer, so the pointer never looks like a choice or an "on".
	set: (face: string, outline: string?) -> (),
}

--- A plate: a "Frame" or "TextButton" of `size` with a flat face and a 2-unit outline.
function InterimHud.plate(
	parent: Instance,
	name: string,
	class: string,
	size: Vector2,
	radius: number
): Plate
	local gui = Instance.new(class) :: GuiObject
	gui.Name = name
	gui.BorderSizePixel = 0
	gui.Size = UDim2.fromOffset(size.X, size.Y)
	gui.Active = true -- a press never falls through to the game
	if gui:IsA("TextButton") then
		gui.Text = ""
		gui.AutoButtonColor = false
	end
	corner(gui, radius)
	local outline = edge(gui, spec.Stroke, tone.Line)
	gui.Parent = parent

	local face, line, pointed = tone.Plate, tone.Line, false
	local function show()
		local lit = pointed and (face == tone.Plate or face == tone.Off)
		gui.BackgroundColor3 = Tokens.colour(if lit then tone.Pointer else face)
		outline.Color = Tokens.colour(line)
	end
	if gui:IsA("TextButton") then
		gui.MouseEnter:Connect(function()
			pointed = true
			show()
		end)
		gui.MouseLeave:Connect(function()
			pointed = false
			show()
		end)
	end
	show()
	return {
		gui = gui,
		set = function(faceName: string, outlineName: string?)
			face, line = faceName, outlineName or tone.Line
			show()
		end,
	}
end

--- The coin ring, `size` units across, centred on `at`. Returns it and its edge (recoloured when locked).
function InterimHud.ring(parent: Instance, size: number, at: UDim2): (Frame, UIStroke)
	local r = Instance.new("Frame")
	r.Name = "Coin"
	r.AnchorPoint = Vector2.new(0.5, 0.5)
	r.Position = at
	r.Size = UDim2.fromOffset(size, size)
	r.BackgroundTransparency = 1
	corner(r, size)
	local s = edge(r, spec.Stroke, tone.Text)
	r.Parent = parent
	return r, s
end

--- The kits button's mark: four ivory squares, the panel's card grid in little.
function InterimHud.cardsMark(parent: Instance, size: number)
	local holder = Instance.new("Frame")
	holder.Name = "Icon"
	holder.BackgroundTransparency = 1
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.Size = UDim2.fromOffset(size, size)
	holder.Parent = parent
	local gap = math.floor(size / 7)
	local side = (size - gap) / 2
	for i = 0, 3 do
		local sq = Instance.new("Frame")
		sq.BorderSizePixel = 0
		sq.BackgroundColor3 = Tokens.colour(tone.Text)
		sq.Position = UDim2.fromOffset((i % 2) * (side + gap), (i // 2) * (side + gap))
		sq.Size = UDim2.fromOffset(side, side)
		corner(sq, 3)
		sq.Parent = holder
	end
end

--- A key cap: the letter in ink on an ivory cap, `size` units square.
function InterimHud.keyCap(parent: Instance, letter: string, size: number): TextLabel
	local cap =
		InterimHud.text(parent, "Key" .. letter, spec.Text.Body, tone.Ink, Enum.FontWeight.Heavy)
	cap.Text = letter
	cap.TextXAlignment = Enum.TextXAlignment.Center
	cap.Size = UDim2.fromOffset(size, size)
	cap.BackgroundTransparency = 0
	cap.BackgroundColor3 = Tokens.colour(tone.Text)
	corner(cap, Tokens.radius.s)
	return cap
end

export type Panel = {
	gui: Frame,
	readout: Frame, -- the right half of the title band
	foot: TextLabel,
	tallest: Vector2, -- the size it is fitted and centred by
	setBody: (units: number) -> (), -- grows or shrinks downward only
	place: (scale: number) -> (),
}

InterimHud.Hint = "Press anywhere outside to close"

--- A panel `width` units wide holding up to `body` units of content between its title band and its foot band.
--- Content goes on `gui` from y = Spec.Panel.Band, inset Spec.Panel.Pad. Hidden until shown.
function InterimHud.panel(
	parent: Instance,
	name: string,
	title: string,
	width: number,
	body: number
): Panel
	local band, pad = spec.Panel.Band, spec.Panel.Pad
	local tallest = Vector2.new(width, band + body + band)
	local plate = InterimHud.plate(parent, name, "Frame", tallest, Tokens.radius.l)
	plate.set(tone.Panel, nil)
	local gui = plate.gui :: Frame
	gui.AnchorPoint = Vector2.new(0.5, 0)
	gui.ZIndex = 10
	gui.Visible = false

	local heading = InterimHud.text(gui, "Title", spec.Text.Title, tone.Text, Enum.FontWeight.Heavy)
	heading.Text = title
	heading.Position = UDim2.fromOffset(pad, 0)
	heading.Size = UDim2.new(0.5, -pad, 0, band)

	local readout = Instance.new("Frame")
	readout.Name = "Readout"
	readout.BackgroundTransparency = 1
	readout.AnchorPoint = Vector2.new(1, 0)
	readout.Position = UDim2.new(1, -pad, 0, 0)
	readout.Size = UDim2.new(0.5, -pad, 0, band)
	readout.Parent = gui

	local foot = InterimHud.text(gui, "Foot", spec.Text.Body, tone.Quiet)
	foot.AnchorPoint = Vector2.new(0, 1)
	foot.Position = UDim2.new(0, pad, 1, 0)
	foot.Size = UDim2.new(1, -pad * 2, 0, band)

	local function place(scale: number)
		gui.Position = UDim2.new(0.5, 0, 0.5, -tallest.Y * scale / 2)
	end
	place(1)
	return {
		gui = gui,
		readout = readout,
		foot = foot,
		tallest = tallest,
		setBody = function(units: number)
			gui.Size = UDim2.fromOffset(width, math.min(band + units + band, tallest.Y))
		end,
		place = place,
	}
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
	local roomX = (view.X - (spec.Edge + spec.Strip.Button * base + spec.Gap) * 2) / size.X
	return math.max(math.min(base, roomY, roomX), 0.1)
end

return InterimHud
