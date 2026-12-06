--!strict
-- InterimHud - the look and the layout numbers of the INTERIM controls (spicycaik, 2026-12-06), and the few
-- builders they are made with. The old UI was removed on 2026-12-04 so the HUD can be rebuilt from the mock; until
-- that HUD exists, this gives a kit picker, the settings switches, an AFK button and the speed bar.
-- Controllers/InterimHudController wires them. DELETE BOTH FILES when the new HUD has these controls.
--
-- Every size here is in design units at a 1280 x 720 window; the controller scales the pieces. Colours are token
-- names from Shared/Tokens, never literals. Every plate (panel, card, button) is the same stack: a darker lip
-- underneath, a face, and an ink outline of one of two thicknesses (Spec.Stroke).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Tokens = require(ReplicatedStorage.Shared.Tokens)
local Typography = require(ReplicatedStorage.Shared.Typography)

local InterimHud = {}

InterimHud.Spec = {
	KitsKey = "K", -- opens and closes the kit panel
	Scale = { Reference = Vector2.new(1280, 720), Min = 0.8, Max = 1.35 }, -- 0.8 keeps 15-unit text at 12 px
	Stroke = { Panel = 3, Button = 2 }, -- the only two outline thicknesses
	Lip = 4, -- how far a plate's lip shows below its outline
	Edge = 12, -- inset from the screen's edge
	Gap = 10, -- 8 px between buttons at the smallest scale
	Text = { Title = 22, Name = 17, Body = 15 },
	Strip = { Button = 48, Icon = 28, Height = 0.36 }, -- the three buttons, left edge, centred at this height
	Panel = { Header = 68, Pad = 18, Close = Vector2.new(84, 56) },
	Kits = { Columns = 4, Card = Vector2.new(122, 84), Info = 64 },
	Settings = { Width = 340, Row = 64, Switch = Vector2.new(84, 56) },
	-- The switches a player can turn off (Core/PlayerSettings). "roster" is left out: the roster it hid is gone.
	Switches = {
		{ id = "shake", label = "Screen shake" },
		{ id = "flash", label = "Flashes" },
		{ id = "effects", label = "Effects" },
	},
	Bar = { Width = 220, Height = 10, Y = 0.74 }, -- the speed bar, bottom centre (its old place and size)
}

local spec = InterimHud.Spec

function InterimHud.colour(name: string): Color3
	return Tokens.colour(name)
end

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

--- A text label: `size` units, a token colour, left-aligned unless told otherwise. Never under the text floor.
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

--- A plate: a clear holder of `size` at `position`, a lip under it and a face on top. `class` is the face's
--- ("Frame" for a panel, "TextButton" for anything pressed). Returns the holder, the face and the face's outline.
function InterimHud.plate(
	parent: Instance,
	name: string,
	class: string,
	size: Vector2,
	faceColour: string,
	stroke: number,
	radius: number
): (Frame, GuiObject, UIStroke)
	local holder = Instance.new("Frame")
	holder.Name = name
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(size.X, size.Y)
	holder.Parent = parent

	local ink = Tokens.colour("ink.950")
	local lip = Instance.new("Frame")
	lip.Name = "Lip"
	lip.BorderSizePixel = 0
	lip.BackgroundColor3 = ink
	lip.Size = UDim2.fromScale(1, 1)
	lip.Position = UDim2.fromOffset(0, spec.Lip)
	lip.ZIndex = 1
	corner(lip, radius)
	local lipLine = Instance.new("UIStroke")
	lipLine.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	lipLine.Thickness = stroke
	lipLine.Color = ink
	lipLine.Parent = lip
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
		face.AutoButtonColor = true
	end
	corner(face, radius)
	local line = Instance.new("UIStroke")
	line.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	line.Thickness = stroke
	line.Color = ink
	line.Parent = face
	face.Parent = holder
	return holder, face, line
end

export type Panel = {
	holder: Frame,
	face: GuiObject,
	status: TextLabel,
	extra: Frame, -- the header's right side, left of Close (the Coins readout goes here)
	close: TextButton,
}

--- A centred panel with a header: title on the left, one status line beside it, a Close button on the right.
--- Hidden until its holder is shown. Content goes on `face`, below Spec.Panel.Header.
function InterimHud.panel(parent: Instance, name: string, title: string, size: Vector2): Panel
	local p = spec.Panel
	local holder, face =
		InterimHud.plate(parent, name, "Frame", size, "ink.900", spec.Stroke.Panel, Tokens.radius.l)
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.Visible = false

	local heading =
		InterimHud.label(face, "Title", title, spec.Text.Title, "ivory.50", Enum.FontWeight.Heavy)
	heading.Position = UDim2.fromOffset(p.Pad, 0)
	heading.Size = UDim2.fromOffset(110, p.Header)

	local closeHolder, closeFace = InterimHud.plate(
		face,
		"Close",
		"TextButton",
		p.Close,
		"ink.700",
		spec.Stroke.Button,
		Tokens.radius.s
	)
	closeHolder.AnchorPoint = Vector2.new(1, 0)
	closeHolder.Position = UDim2.new(1, -p.Pad, 0, 4)
	local close = closeFace :: TextButton
	close.Modal = true -- while a panel shows, the mouse is free even in shift lock
	local closeText = InterimHud.label(close, "Text", "CLOSE", spec.Text.Body, "ivory.50")
	closeText.Size = UDim2.fromScale(1, 1)
	closeText.TextXAlignment = Enum.TextXAlignment.Center

	local extra = Instance.new("Frame")
	extra.Name = "Extra"
	extra.BackgroundTransparency = 1
	extra.AnchorPoint = Vector2.new(1, 0)
	extra.Position = UDim2.new(1, -(p.Pad + p.Close.X + spec.Gap), 0, 0)
	extra.Size = UDim2.fromOffset(84, p.Header)
	extra.Parent = face

	local status = InterimHud.label(face, "Status", "", spec.Text.Body, "coral.500")
	status.Position = UDim2.fromOffset(p.Pad + 110 + spec.Gap, 0)
	status.Size = UDim2.new(1, -(p.Pad * 2 + 110 + spec.Gap * 3 + p.Close.X + 84), 0, p.Header)

	return { holder = holder, face = face, status = status, extra = extra, close = close }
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
