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
-- ONE PLATE for everything (a strip button, a hint, a panel, a card, a switch): a flat dark face and a 2-unit
-- outline in the LIGHTER line colour. Depth on a dark screen comes from that lighter edge; there is no lip anywhere.
--
-- EVERY COLOUR THAT CAN REACH THE SCREEN, and its one meaning (listed before anything was drawn, image art and
-- data colours included):
--   yellow (coral.500)  ON, and nothing else: the kit you wear, a switch that is on, AFK when it is on
--   ivory               text, Coins and prices, key caps, the white line icons; as an OUTLINE: the card you
--                       picked, the strip button whose panel is open, a plate under the pointer
--   red (danger.600)    the server said no (the kit panel's foot line). Nothing else.
--   stone               quiet text (hints, OWNED) and everything while kits are locked in a round
--   blue (teal.400)     the speed bar's fill at a full meter, and nothing else
--   inks                faces, the dim, the off switch; line.300 for every outline
-- Left out on purpose because they would carry a second meaning (the owner, 2026-12-06: "Drop kit colours"): the
-- kits' own colours (class.Base is the same hex as the yellow, class.Beast as the red), the coloured class
-- emblems, the gold coin picture and the red glove icon. The coin is drawn here as an ivory ring instead.
--
-- ONE LAYOUT, worked out at the smallest window first (a phone, about 300 px of usable height): a panel is the only
-- thing open while it shows (the whole screen dims, top bar included, and the speed bar hides). The strip stays
-- over the dim so the other panel is one press away, and its open panel's button is outlined in ivory. A press
-- anywhere outside closes the panel, so it carries no Close button. Sizes are design units at 1280 x 720; a panel
-- also shrinks until it fits the window with Spec.Edge to spare on every side.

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
	Text = { Title = 20, Name = 17, Body = 15 },
	Strip = { Button = 48, Icon = 26, Height = 0.36 }, -- the three buttons, left edge, centred at this height
	Panel = { Header = 44, Pad = 14, Foot = 30 },
	-- Cards hold a name and a state line. The blurb's height follows the picked kit's real text.
	Kits = { Columns = 4, Card = Vector2.new(120, 54), Skills = 24, Key = 22, Coin = 12 },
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
	On = "coral.500", -- worn, switch on, AFK on
	OnText = "ink.950", -- text and icons on a yellow face, and the letters on a key cap
	Text = "ivory.50",
	Quiet = "stone.300",
	Faint = "stone.500", -- locked
	No = "danger.600", -- refused
	Picked = "ivory.50", -- outline: the card you pressed, the open panel's strip button
	Hover = "ivory.200", -- outline: a plate under the pointer
	Line = "line.300", -- every plate's outline
	Panel = "ink.900",
	Plate = "ink.800", -- a strip button, a kit card, a hint
	Off = "ink.600", -- a switch that is off
	Dim = "ink.950",
	MeterFull = "teal.400", -- the speed bar's fill at a full meter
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
	line: UIStroke,
	-- the outline's colour when nothing else is asked of it; the pointer lightens it, `setLine` overrides it
	setLine: (colourName: string?) -> (),
	-- the face's colour (a card locked in a round sinks into the panel)
	setFace: (colourName: string) -> (),
}

--- THE plate: `class` ("Frame" or "TextButton") of `size`, a flat face and the lighter outline. A button's outline
--- lightens under the pointer unless `setLine` has given it a meaning (worn, picked).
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
	face.BackgroundColor3 = Tokens.colour(faceColour)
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
	line.Color = Tokens.colour(tone.Line)
	line.Parent = face
	face.Parent = parent

	local meaning: string? = nil
	local hovered = false
	local function paint()
		line.Color = Tokens.colour(meaning or (if hovered then tone.Hover else tone.Line))
	end
	if face:IsA("TextButton") then
		face.MouseEnter:Connect(function()
			hovered = true
			paint()
		end)
		face.MouseLeave:Connect(function()
			hovered = false
			paint()
		end)
	end
	return {
		face = face,
		line = line,
		setLine = function(colourName: string?)
			meaning = colourName
			paint()
		end,
		setFace = function(colourName: string)
			face.BackgroundColor3 = Tokens.colour(colourName)
		end,
	}
end

--- The coin mark: an ivory ring `size` units across, centred on `position`. Coins have no picture here: the gold
--- coin art would be a second yellow.
function InterimHud.coin(parent: Instance, size: number, position: UDim2): Frame
	local ring = Instance.new("Frame")
	ring.Name = "Coin"
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = position
	ring.Size = UDim2.fromOffset(size, size)
	ring.BackgroundTransparency = 1
	round(ring, size)
	local edge = Instance.new("UIStroke")
	edge.Name = "Edge"
	edge.Thickness = spec.Stroke
	edge.Color = Tokens.colour(tone.Text)
	edge.Parent = ring
	ring.Parent = parent
	return ring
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
	holder: Frame, -- the panel itself (the scaled plate)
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
--- shown. Content goes on `face`, from Spec.Panel.Header down, inset by Spec.Panel.Pad.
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
	-- Anchored at the top so a taller blurb grows it downward and never moves the cards.
	face.AnchorPoint = Vector2.new(0.5, 0)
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
	foot.TextXAlignment = Enum.TextXAlignment.Center

	return {
		holder = face,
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
