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
-- ONE PLATE for everything (a strip button, a panel, a card, a switch): a flat dark face and a 2-unit outline in the
-- LIGHTER line colour. Depth on a dark screen comes from that lighter edge; there is no lip anywhere.
--
-- ONE MEANING PER COLOUR, decided before anything was drawn:
--   yellow (coral.500)  ON, and nothing else: the kit you wear, a switch that is on, AFK when it is on
--   ivory               plain text, Coins and prices (beside the coin icon), and the outline of the card you picked
--   red (danger.600)    the server said no
--   stone               quiet text: hints, OWNED, and everything while kits are locked in a round
--
-- ONE LAYOUT, worked out at the smallest window first (a phone, about 300 px of usable height): a panel is the only
-- thing on screen while it is open (the world dims behind it and the speed bar hides), and it closes by pressing
-- anywhere outside it, so it carries no Close button. Sizes are design units at 1280 x 720; a panel also shrinks
-- until it fits the window with Spec.Edge to spare on every side.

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
	Dim = 0.5, -- how see-through the dark behind an open panel is
	Text = { Title = 20, Name = 17, Body = 15 },
	Strip = { Button = 48, Icon = 28, Height = 0.36 }, -- the three buttons, left edge, centred at this height
	Panel = { Header = 44, Pad = 14, Foot = 22 },
	-- The blurb has room for two lines (the longest kit blurb wraps once); the skills row follows its real height.
	Kits = { Columns = 4, Card = Vector2.new(120, 54), Blurb = 40, Skills = 24, Key = 22 },
	Settings = { Width = 300, Row = 54, Switch = Vector2.new(72, 42) },
	-- The switches a player can turn off (Core/PlayerSettings). "roster" is left out: the roster it hid is gone.
	Switches = {
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
	},
	Bar = { Width = 220, Height = 10, Y = 0.74 }, -- the speed bar, where it has always been
}

-- The colour of each meaning above. Every colour the controls use comes from here.
InterimHud.Tone = {
	On = "coral.500", -- worn, switch on, AFK on
	OnText = "ink.950", -- text and icons on a yellow face
	Text = "ivory.50",
	Quiet = "stone.300",
	Faint = "stone.500",
	No = "danger.600",
	Picked = "ivory.50", -- the outline of the card you pressed
	Line = "line.300", -- every plate's outline
	Hover = "stone.500", -- a plate's outline while the pointer is on it
	Panel = "ink.900",
	Plate = "ink.800", -- a strip button, a kit card
	Off = "ink.600", -- a switch that is off
	Dim = "ink.950",
	MeterFull = "teal.400", -- the speed bar's fill at a full meter (blue: a full meter is not a setting being on)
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
	}
end

export type Panel = {
	holder: Frame, -- the panel itself (the scaled, centred plate)
	face: Frame,
	header: Frame, -- the header's right side, for a readout
	foot: TextLabel, -- one line along the bottom: how to close it, or what just happened
	size: Vector2,
}

InterimHud.FootHint = "Press anywhere outside to close"

--- A centred panel, `width` wide with `body` units of content between its header and its foot line. Hidden until
--- shown. Content goes on `face`, from Spec.Panel.Header down, inset by Spec.Panel.Pad.
function InterimHud.panel(
	parent: Instance,
	name: string,
	title: string,
	width: number,
	body: number
): Panel
	local p = spec.Panel
	local size = Vector2.new(width, p.Header + body + p.Foot + p.Pad)
	local plate = InterimHud.plate(parent, name, "Frame", size, tone.Panel, Tokens.radius.l)
	local face = plate.face :: Frame
	face.AnchorPoint = Vector2.new(0.5, 0.5)
	face.Position = UDim2.fromScale(0.5, 0.5)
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
	foot.Position = UDim2.new(0, p.Pad, 1, -p.Pad / 2)
	foot.Size = UDim2.new(1, -p.Pad * 2, 0, p.Foot)
	foot.TextXAlignment = Enum.TextXAlignment.Center

	return { holder = face, face = face, header = header, foot = foot, size = size }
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
