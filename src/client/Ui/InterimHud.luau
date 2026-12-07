--!strict
-- InterimHud - the look and the layout numbers of the INTERIM controls (spicycaik, 2026-12-06), and the few
-- builders they are made with. The old UI was removed on 2026-12-04 so the HUD can be rebuilt from the mock; until
-- that HUD exists, this gives a kit picker, the settings switches, an AFK button and the speed bar.
-- Controllers/InterimHudController wires them. DELETE BOTH FILES when the new HUD has these controls.
--
-- WHAT THE LOOK IS BASED ON: the colours are Shared/Tokens; the shapes are the page chrome of the HUD mock
-- (design/style/hud_page: dark panels, 2-unit outlines in a lighter line colour, 10-unit corners, yellow for the
-- thing that is on). The mock has no menus, so the panels themselves are this file's own.
--
-- ONE LAYOUT, worked out at the smallest window first (a phone, 667 x 317 of usable height): a panel is the only
-- thing on screen while it is open (the world dims behind it and the speed bar hides), and it closes by pressing
-- anywhere outside it, so it carries no Close button. Sizes are design units at 1280 x 720. Two kinds of plate:
--   raised  over the world (a strip button, a panel): ink outline, and a dark lip underneath
--   flat    on a panel (a kit card, a switch): a lighter outline, no lip. Yellow means on, worn or picked.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Typography = require(ReplicatedStorage.Shared.Typography)

local InterimHud = {}

InterimHud.Spec = {
	KitsKey = "K", -- opens and closes the kit panel
	-- 0.92 keeps a 48-unit button at 44 px, the smallest a thumb can hit, and 15-unit text near 14 px
	Scale = { Reference = Vector2.new(1280, 720), Min = 0.92, Max = 1.35 },
	Stroke = { Raised = 3, Flat = 2 }, -- the only two outline thicknesses
	Lip = 4,
	Edge = 12, -- inset from the screen's edge
	Gap = 10,
	Dim = 0.5, -- how see-through the dark behind an open panel is
	Text = { Title = 22, Name = 17, Body = 15 },
	Strip = { Button = 48, Icon = 28, Height = 0.36 }, -- the three buttons, left edge, centred at this height
	Panel = { Header = 52, Pad = 16, Foot = 24 },
	Kits = { Columns = 4, Card = Vector2.new(124, 60), Blurb = 40, Skills = 26 },
	Settings = { Width = 320, Row = 60, Switch = Vector2.new(76, 48) },
	-- The switches a player can turn off (Core/PlayerSettings). "roster" is left out: the roster it hid is gone.
	Switches = {
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
	},
	Bar = { Width = 220, Height = 10, Y = 0.74 }, -- the speed bar, where it has always been
}

local spec = InterimHud.Spec

function InterimHud.colour(name: string): Color3
	return Tokens.colour(name)
end

local function round(parent: Instance, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = parent
end

local function outline(parent: Instance, thickness: number, colourName: string): UIStroke
	local line = Instance.new("UIStroke")
	line.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	line.Thickness = thickness
	line.Color = Tokens.colour(colourName)
	line.Parent = parent
	return line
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

--- A RAISED plate, for over the world: a clear holder of `size`, a dark lip under it and the face on top.
--- `class` is the face's ("Frame" or "TextButton"). Returns the holder and the face.
function InterimHud.raised(
	parent: Instance,
	name: string,
	class: string,
	size: Vector2,
	faceColour: string,
	radius: number
): (Frame, GuiObject)
	local holder = Instance.new("Frame")
	holder.Name = name
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(size.X, size.Y)
	holder.Parent = parent

	local lip = Instance.new("Frame")
	lip.Name = "Lip"
	lip.BorderSizePixel = 0
	lip.BackgroundColor3 = Tokens.colour("ink.950")
	lip.Size = UDim2.fromScale(1, 1)
	lip.Position = UDim2.fromOffset(0, spec.Lip)
	round(lip, radius)
	outline(lip, spec.Stroke.Raised, "ink.950")
	lip.Parent = holder

	local face = Instance.new(class) :: GuiObject
	face.Name = "Face"
	face.BorderSizePixel = 0
	face.BackgroundColor3 = Tokens.colour(faceColour)
	face.Size = UDim2.fromScale(1, 1)
	face.ZIndex = 2
	face.Active = true -- a press on a plate never falls through to the game
	if face:IsA("TextButton") then
		face.Text = ""
	end
	round(face, radius)
	outline(face, spec.Stroke.Raised, "ink.950")
	face.Parent = holder
	return holder, face
end

--- A FLAT plate, for on a panel: one button with a lighter outline. Returns it and its outline.
function InterimHud.flat(
	parent: Instance,
	name: string,
	size: Vector2,
	faceColour: string
): (TextButton, UIStroke)
	local button = Instance.new("TextButton")
	button.Name = name
	button.Text = ""
	button.BorderSizePixel = 0
	button.BackgroundColor3 = Tokens.colour(faceColour)
	button.Size = UDim2.fromOffset(size.X, size.Y)
	round(button, Tokens.radius.m)
	local line = outline(button, spec.Stroke.Flat, "line.300")
	button.Parent = parent
	return button, line
end

export type Panel = {
	holder: Frame,
	face: GuiObject,
	header: Frame, -- the header's right side, for a readout
	foot: TextLabel, -- one line along the bottom: how to close it, or what just happened
}

InterimHud.FootHint = "Press anywhere outside to close"

--- A centred panel, `width` wide with `body` units of content between its header and its foot line. Hidden until
--- its holder is shown. Content goes on `face`, from Spec.Panel.Header down, inset by Spec.Panel.Pad.
function InterimHud.panel(
	parent: Instance,
	name: string,
	title: string,
	width: number,
	body: number
): Panel
	local p = spec.Panel
	local size = Vector2.new(width, p.Header + body + p.Foot + p.Pad)
	local holder, face = InterimHud.raised(parent, name, "Frame", size, "ink.900", Tokens.radius.l)
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.ZIndex = 10
	holder.Visible = false

	local heading =
		InterimHud.label(face, "Title", title, spec.Text.Title, "ivory.50", Enum.FontWeight.Heavy)
	heading.Position = UDim2.fromOffset(p.Pad, 0)
	heading.Size = UDim2.new(0.5, -p.Pad, 0, p.Header)

	local header = Instance.new("Frame")
	header.Name = "Header"
	header.BackgroundTransparency = 1
	header.AnchorPoint = Vector2.new(1, 0)
	header.Position = UDim2.new(1, -p.Pad, 0, 0)
	header.Size = UDim2.new(0.5, -p.Pad, 0, p.Header)
	header.Parent = face

	local foot = InterimHud.label(face, "Foot", InterimHud.FootHint, spec.Text.Body, "stone.300")
	foot.AnchorPoint = Vector2.new(0, 1)
	foot.Position = UDim2.new(0, p.Pad, 1, -p.Pad / 2)
	foot.Size = UDim2.new(1, -p.Pad * 2, 0, p.Foot)
	foot.TextXAlignment = Enum.TextXAlignment.Center

	return { holder = holder, face = face, header = header, foot = foot }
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

return InterimHud
