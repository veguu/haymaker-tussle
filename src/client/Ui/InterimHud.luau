--!strict
-- InterimHud - the look and the layout numbers of the INTERIM controls (spicycaik, 2026-12-06), and the few
-- builders they are made with. The old UI was removed on 2026-12-04 so the HUD can be rebuilt from the mock; until
-- that HUD exists, this gives a kit picker, the settings switches, an AFK button and the speed bar.
-- Controllers/InterimHudController wires them. DELETE BOTH FILES when the new HUD has these controls.
--
-- WHAT THE LOOK IS BASED ON: the colours are Shared/Tokens; the shapes are the page chrome of the HUD mock
-- (design/style/hud_page: `border: 2px solid var(--line)` on a dark panel, 10-12 unit corners, a white outline on
-- the picked tile, key letters on a light cap). The mock has no menus, so the panels themselves are this file's own.
--
-- ONE PLATE for everything (a strip button, a hint, a panel, a card, a switch): a flat face and a 2-unit outline.
-- Depth on a dark screen comes from the lighter outline; there is no lip anywhere.
--
-- EVERY STATE, written before any colour was picked. Three separate channels, so no two states can look alike:
-- the FACE says what a thing is doing, the OUTLINE says it is chosen, the TEXT says its value.
--   kit card    normal         plate face, line outline, ivory name, its value (price beside the coin ring,
--                              OWNED in stone)
--               under pointer  the face lightens (hover face); outline unchanged
--               picked         ivory outline. The panel's description is ALWAYS the picked card's (one variable)
--               second press   picked, and the value reads PRESS AGAIN in ivory
--               worn           yellow outline, WORN in yellow (it is the card described when none is picked)
--               locked         (a player, in a round, any card but the worn one) hollow: the face sinks to the
--                              panel's, name and value in faint stone; the pointer does nothing to it
--               locked+pressed picked (ivory outline) like any other press, and the foot line says why in red
--   strip btn   normal         plate face, line outline, ivory icon; its hint shows beside it under the pointer,
--                              only while no panel is open (a hint can never sit under a panel)
--               under pointer  the face lightens
--               panel open     ivory outline
--               AFK on         yellow face and outline, dark icon
--   switch      ON             yellow face and outline, ON in dark ink
--               OFF            off face, line outline, OFF in stone; the pointer lightens the face
--   speed bar   always         panel face, line outline, a stone fill (how fast the meter lets you go), blue
--                              when the meter is full, an ivory tick for your real speed that never leaves the bar
--
-- THE COLOURS of those states, each with one meaning (image art and data colours included):
--   yellow (coral.500)  ON, and nothing else: the kit you wear, a switch that is on, AFK when it is on
--   ivory (ivory.50)    text, Coins and prices, key caps, the white line icons and the speed tick; as an outline,
--                       CHOSEN: the picked card, the button whose panel is open
--   red (danger.600)    the server said no. Nothing else.
--   stone               stone.300 quiet text and the speed bar's fill; stone.500 everything locked
--   blue (teal.400)     a full meter, on the speed bar only
--   inks                faces: ink.800 a plate, ink.700 a plate under the pointer, ink.900 a panel and a locked
--                       card, ink.600 an off switch; ink.950 the dim, the notch and dark text on yellow or ivory;
--                       line.300 every outline
-- Left out because they would carry a second meaning (the owner, 2026-12-06: "Drop kit colours"): the kits' own
-- colours, the coloured class emblems, the gold coin picture and the red glove icon.
--
-- ONE LAYOUT, every piece placed together at the smallest window first (a phone, about 300 px of usable height),
-- and every piece through the same scale: a panel is the only thing open while it shows (the whole screen dims,
-- top bar included; the speed bar and the developer readouts hide). The strip stays above the dim so the other
-- panel is one press away. A press anywhere outside closes the panel, so it carries no Close button. Sizes are
-- design units at 1280 x 720; a panel also shrinks until it fits the window with Spec.Edge to spare on every side.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Typography = require(ReplicatedStorage.Shared.Typography)

local InterimHud = {}

InterimHud.Spec = {
	KitsKey = "K", -- opens and closes the kit panel
	-- 0.92 keeps a 48-unit button at 44 px, the smallest a thumb can hit, and 15-unit text near 14 px
	Scale = { Reference = Vector2.new(1280, 720), Min = 0.92, Max = 1.35 },
	Stroke = 2, -- the one outline thickness
	Edge = 12, -- inset from the screen's edge, and the least room left round a panel
	Gap = 8,
	Dim = 0.45, -- how see-through the dark behind an open panel is
	Text = { Title = 24, Name = 17, Body = 15 }, -- 15 is Tokens.textFloor
	Strip = { Button = 48, Icon = 26, Height = 0.36 }, -- the three buttons, left edge, centred at this height
	Panel = { Header = 48, Pad = 14, Foot = 32 },
	Kits = { Columns = 4, Card = Vector2.new(120, 56), Skills = 24, Key = 22, Coin = 12 },
	Settings = { Width = 300, Row = 54, Switch = Vector2.new(72, 42) },
	-- The switches a player can turn off (Core/PlayerSettings). "roster" is left out: the roster it hid is gone.
	Switches = {
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
	},
	Bar = { Width = 220, Height = 10, Y = 0.74 }, -- the speed bar, where it has always been
}

-- The colour of each meaning above. Every colour the controls paint comes from here.
InterimHud.Tone = {
	On = "coral.500",
	OnText = "ink.950", -- dark text on a yellow face or an ivory cap
	Text = "ivory.50",
	Chosen = "ivory.50", -- outline: the picked card, the open panel's button
	Quiet = "stone.300",
	Faint = "stone.500", -- locked
	No = "danger.600",
	Line = "line.300",
	Panel = "ink.900", -- a panel, and a locked card's sunk face
	Plate = "ink.800",
	Hover = "ink.700", -- a plate's face under the pointer
	Off = "ink.600",
	Dim = "ink.950",
	MeterFull = "teal.400",
}

local spec = InterimHud.Spec
local tone = InterimHud.Tone

function InterimHud.colour(name: string): Color3
	return Tokens.colour(name)
end

local function round(parent: Instance, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = parent
end

--- A text label: `size` units, a token colour, bold and left-aligned unless changed. Never under the text floor.
function InterimHud.label(
	parent: Instance,
	name: string,
	text: string,
	size: number,
	colourName: string,
	weight: Enum.FontWeight?
): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.BackgroundTransparency = 1
	label.FontFace = Typography.face(weight or Enum.FontWeight.Bold)
	label.TextSize = math.max(size, Tokens.textFloor)
	label.TextColor3 = Tokens.colour(colourName)
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.Text = text
	label.Parent = parent
	return label
end

export type Plate = {
	face: GuiObject,
	-- sets the face (its resting colour) and the outline (nil = the plain line); the pointer only ever lightens a
	-- resting Plate or Off face, so it can never be mistaken for a chosen or on state
	paint: (faceColour: string, lineColour: string?) -> (),
	hovered: () -> boolean,
}

--- THE plate: `class` ("Frame" or "TextButton") of `size`, a flat face and the outline.
function InterimHud.plate(
	parent: Instance,
	name: string,
	class: string,
	size: Vector2,
	faceColour: string,
	radius: number
): Plate
	local face = Instance.new(class) :: GuiObject
	face.Name = name
	face.BorderSizePixel = 0
	face.Size = UDim2.fromOffset(size.X, size.Y)
	face.Active = true -- a press on a plate never falls through to the game
	if face:IsA("TextButton") then
		face.Text = ""
		face.AutoButtonColor = false
	end
	round(face, radius)
	local line = Instance.new("UIStroke")
	line.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	line.Thickness = spec.Stroke
	line.Parent = face
	face.Parent = parent

	local rest, edge, under = faceColour, tone.Line, false
	local function apply()
		local lightens = under and (rest == tone.Plate or rest == tone.Off)
		face.BackgroundColor3 = Tokens.colour(if lightens then tone.Hover else rest)
		line.Color = Tokens.colour(edge)
	end
	if face:IsA("TextButton") then
		face.MouseEnter:Connect(function()
			under = true
			apply()
		end)
		face.MouseLeave:Connect(function()
			under = false
			apply()
		end)
	end
	apply()
	return {
		face = face,
		paint = function(faceName: string, lineName: string?)
			rest, edge = faceName, lineName or tone.Line
			apply()
		end,
		hovered = function()
			return under
		end,
	}
end

--- The coin mark: an ivory ring `size` units across, centred on `position`. Returns the ring and its edge.
function InterimHud.coin(parent: Instance, size: number, position: UDim2): (Frame, UIStroke)
	local ring = Instance.new("Frame")
	ring.Name = "Coin"
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = position
	ring.Size = UDim2.fromOffset(size, size)
	ring.BackgroundTransparency = 1
	round(ring, size)
	local edge = Instance.new("UIStroke")
	edge.Thickness = spec.Stroke
	edge.Color = Tokens.colour(tone.Text)
	edge.Parent = ring
	ring.Parent = parent
	return ring, edge
end

--- The kits button's mark: four small ivory cards in a square (the panel's grid in little), `size` units across.
function InterimHud.cardsMark(parent: Instance, size: number): Frame
	local mark = Instance.new("Frame")
	mark.Name = "Icon"
	mark.AnchorPoint = Vector2.new(0.5, 0.5)
	mark.Position = UDim2.fromScale(0.5, 0.5)
	mark.Size = UDim2.fromOffset(size, size)
	mark.BackgroundTransparency = 1
	mark.Parent = parent
	local gap = math.floor(size / 7)
	local side = (size - gap) / 2
	for index = 0, 3 do
		local card = Instance.new("Frame")
		card.Name = "Card" .. index
		card.BorderSizePixel = 0
		card.BackgroundColor3 = Tokens.colour(tone.Text)
		card.Position = UDim2.fromOffset((index % 2) * (side + gap), (index // 2) * (side + gap))
		card.Size = UDim2.fromOffset(side, side)
		round(card, 3)
		card.Parent = mark
	end
	return mark
end

export type Panel = {
	face: Frame,
	header: Frame, -- the header's right side, for a readout
	foot: TextLabel, -- one line along the bottom: how to close it, or what just happened
	size: Vector2, -- the tallest it can be, which is what it is fitted and centred by
	-- sets the body to `body` units (never above the tallest); the panel grows downward, its top stays put
	setBody: (body: number) -> (),
	place: (scale: number) -> (), -- puts the top where the tallest panel would be centred at this scale
}

InterimHud.FootHint = "Press anywhere outside to close"

--- A panel, `width` wide with up to `body` units of content between its header and its foot line. Hidden until
--- shown. Content goes on `face`, from Spec.Panel.Header down, inset by Spec.Panel.Pad; everything is left-aligned
--- to that inset, the foot line too.
function InterimHud.panel(
	parent: Instance,
	name: string,
	title: string,
	width: number,
	body: number
): Panel
	local p = spec.Panel
	local function height(units: number): number
		return p.Header + units + p.Foot
	end
	local size = Vector2.new(width, height(body))
	local plate = InterimHud.plate(parent, name, "Frame", size, tone.Panel, Tokens.radius.l)
	local face = plate.face :: Frame
	face.AnchorPoint = Vector2.new(0.5, 0) -- anchored at the top: a taller body grows it downward
	face.Position = UDim2.new(0.5, 0, 0.5, -size.Y / 2)
	face.ZIndex = 10
	face.Visible = false

	local heading =
		InterimHud.label(face, "Title", title, spec.Text.Title, tone.Text, Enum.FontWeight.Heavy)
	heading.Position = UDim2.fromOffset(p.Pad, 0)
	heading.Size = UDim2.new(0.5, -p.Pad, 0, p.Header)

	local header = Instance.new("Frame")
	header.Name = "Header"
	header.BackgroundTransparency = 1
	header.AnchorPoint = Vector2.new(1, 0)
	header.Position = UDim2.new(1, -p.Pad, 0, 0)
	header.Size = UDim2.new(0.5, -p.Pad, 0, p.Header)
	header.Parent = face

	local foot = InterimHud.label(face, "Foot", InterimHud.FootHint, spec.Text.Body, tone.Quiet)
	foot.AnchorPoint = Vector2.new(0, 1)
	foot.Position = UDim2.new(0, p.Pad, 1, 0)
	foot.Size = UDim2.new(1, -p.Pad * 2, 0, p.Foot)

	return {
		face = face,
		header = header,
		foot = foot,
		size = size,
		setBody = function(units: number)
			face.Size = UDim2.fromOffset(width, math.min(height(units), size.Y))
		end,
		place = function(scale: number)
			face.Position = UDim2.new(0.5, 0, 0.5, -size.Y * scale / 2)
		end,
	}
end

--- The scale every piece is drawn at in a screen of this size.
function InterimHud.scaleFor(view: Vector2): number
	local rule = spec.Scale
	return math.clamp(
		math.min(view.X / rule.Reference.X, view.Y / rule.Reference.Y),
		rule.Min,
		rule.Max
	)
end

--- A panel's scale: the screen's, made smaller if needed so `size` fits with Spec.Edge on every side and clear of
--- the strip on the left.
function InterimHud.fitScale(view: Vector2, size: Vector2): number
	local base = InterimHud.scaleFor(view)
	local roomY = (view.Y - spec.Edge * 2) / size.Y
	local roomX = (view.X - (spec.Edge + spec.Strip.Button * base + spec.Gap) * 2) / size.X
	return math.max(math.min(base, roomY, roomX), 0.1)
end

return InterimHud
