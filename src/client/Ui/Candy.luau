--!strict
-- Candy - the builders of the game UI's "chunky simulator" look (design/ui-style-plan.md, agreed 2026-12-11), so
-- every screen calls the same pieces and nothing is styled by hand. The rules (colours by job, outline thickness,
-- the press) are in Shared/Core/CandyLook, tested; this file only turns them into Roblox objects.
--
-- BASED ON: Pet Simulator 99's menus (frames in design/ui_style/refs/ps99_sheet.jpg): a light tray with a coloured
-- header band, slabs with a lit top on a darker lip, thick dark outlines, white words with a dark outline; and the
-- vault's "Ink and Candy" kit (21 LihFolk UI Design System). The pictures (icons, portraits, rays) are made in
-- Blender (design/ui_style/icons/) and listed in Ui/Icons.
--
-- THE PIECES:
--   words    display words: white, heavy and rounded, with an ink outline a ninth of their size
--   read     reading text on the light tray (dark, no outline)
--   slab     a candy slab: a lip, and over it a face with a lit-top gradient and a fading shine. A button slab
--            grows under the pointer and its face sinks on a press. Its job colours it; it can be locked.
--   badge    a small slab that is not pressable (a state on a card)
--   panel    the light tray with an ink rim, faint diagonal bands and a header slab carrying the title
--   pill     a dark rounded pill with an outline (the coin count, a hint, a note)
--   toggle   a pill switch: green with the knob right (ON), slate with the knob left (OFF)
--
-- FONT: the agreed lettering is Lilita One, which Roblox cannot load (design/hud-area1-plan.md section 3). Until
-- the letter sheet (Ui/SpriteText, HUD session) exists, `words` uses Roblox's Fredoka One, the nearest heavy
-- rounded face Roblox has, with the same ink outline. `Candy.DisplayFamily` is the one place to change.

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local Typography = require(ReplicatedStorage.Shared.Typography)

local Candy = {}

Candy.Look = CandyLook
Candy.DisplayFamily = "rbxasset://fonts/families/FredokaOne.json"

local function hex(h: string): Color3
	return Color3.fromHex(h)
end
Candy.colour = hex

local function reduced(): boolean
	local ok, on = pcall(function()
		return (GuiService :: any).ReducedMotionEnabled
	end)
	return ok and on == true
end

local function tween(
	object: Instance,
	seconds: number,
	goal: { [string]: any },
	style: Enum.EasingStyle?
)
	if reduced() then
		for key, value in goal do
			(object :: any)[key] = value
		end
		return
	end
	TweenService:Create(
		object,
		TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		goal
	):Play()
end

local function corner(parent: Instance, radius: number): UICorner
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
	return c
end

local function rim(parent: Instance, thickness: number, colour: string): UIStroke
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Thickness = thickness
	s.Color = hex(colour)
	s.Parent = parent
	return s
end

local function blank(class: string, name: string, parent: Instance?): GuiObject
	local g = Instance.new(class) :: GuiObject
	g.Name = name
	g.BackgroundTransparency = 1
	g.BorderSizePixel = 0
	if g:IsA("TextButton") then
		g.Text = ""
		g.AutoButtonColor = false
	end
	if parent then
		g.Parent = parent
	end
	return g
end

--- Display words: `size` units, white, heavy and rounded, with an ink outline sized for them. Centred.
function Candy.words(parent: Instance, name: string, size: number): TextLabel
	local t = blank("TextLabel", name, parent) :: TextLabel
	t.FontFace = Font.new(Candy.DisplayFamily, Enum.FontWeight.Bold, Enum.FontStyle.Normal)
	t.TextSize = size
	t.TextColor3 = hex(CandyLook.Word)
	t.TextXAlignment = Enum.TextXAlignment.Center
	t.TextTruncate = Enum.TextTruncate.AtEnd
	t.Text = ""
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Thickness = CandyLook.stroke(size)
	s.Color = hex(CandyLook.Ink)
	s.Parent = t
	return t
end

--- Reading text on the light tray: `size` units in `colour`, left-aligned, never under the text floor.
function Candy.read(
	parent: Instance,
	name: string,
	size: number,
	colour: string,
	weight: Enum.FontWeight?
): TextLabel
	local t = blank("TextLabel", name, parent) :: TextLabel
	t.FontFace = Typography.face(weight or Enum.FontWeight.Bold)
	t.TextSize = size
	t.TextColor3 = hex(colour)
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.TextTruncate = Enum.TextTruncate.AtEnd
	t.Text = ""
	return t
end

export type Slab = {
	gui: GuiObject, -- the whole slab (a TextButton when pressable); place and size this
	face: Frame, -- put content here
	outline: UIStroke,
	set: (job: string, locked: boolean?) -> (),
	tint: (colour: string?) -> (), -- colour the slab from one "#RRGGBB" (a kit's) instead of its job; nil = job
	mark: (colour: string?, thickness: number?) -> (), -- recolour the outline (nil = ink)
}

--- A candy slab `size` units, doing `job`. Pressable when `button`: it grows under the pointer and its face sinks on
--- a press (neither while locked).
function Candy.slab(
	parent: Instance,
	name: string,
	size: Vector2,
	job: string,
	button: boolean
): Slab
	local gui = blank(if button then "TextButton" else "Frame", name, parent)
	gui.Size = UDim2.fromOffset(size.X, size.Y)
	gui.Active = button -- a press never falls through to the game
	local scale = Instance.new("UIScale")
	scale.Parent = gui

	local lip = blank("Frame", "Lip", gui) :: Frame
	lip.BackgroundTransparency = 0
	lip.Size = UDim2.fromScale(1, 1)
	corner(lip, CandyLook.Corner)
	local outline = rim(lip, CandyLook.Outline, CandyLook.Ink)

	local face = blank("Frame", "Face", gui) :: Frame
	face.BackgroundTransparency = 0
	face.BackgroundColor3 = Color3.new(1, 1, 1)
	face.Size = UDim2.new(1, 0, 1, -CandyLook.Lip)
	face.ZIndex = 2
	corner(face, CandyLook.Corner)
	local shade = Instance.new("UIGradient")
	shade.Rotation = 90
	shade.Parent = face

	-- the shine: a white streak along the top of the face, fading out at both ends
	local shine = blank("Frame", "Shine", face) :: Frame
	shine.BackgroundTransparency = 0
	shine.BackgroundColor3 = Color3.new(1, 1, 1)
	shine.AnchorPoint = Vector2.new(0.5, 0)
	shine.Position = UDim2.new(0.5, 0, 0, 4)
	shine.Size = UDim2.new(1, -CandyLook.Corner * 1.4, 0, 3)
	shine.ZIndex = 3
	corner(shine, 2)
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.45),
		NumberSequenceKeypoint.new(0.6, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	fade.Parent = shine

	local job_, locked_, pointed, pressed = job, false, false, false
	local tint_: string? = nil
	local function paint()
		local state = if locked_ then "locked" elseif pointed then "pointed" else "rest"
		local t = if tint_ then CandyLook.tinted(tint_, state) else CandyLook.tones(job_, state)
		lip.BackgroundColor3 = hex(t.lip)
		shade.Color = ColorSequence.new(hex(t.lit), hex(t.base))
		shine.Visible = not locked_
		face.Position = UDim2.fromOffset(0, if pressed and not locked_ then CandyLook.Sink else 0)
		tween(
			scale,
			0.12,
			{ Scale = if pointed and not locked_ then CandyLook.Grow else 1 },
			Enum.EasingStyle.Back
		)
	end
	if button then
		local b = gui :: TextButton
		b.MouseEnter:Connect(function()
			pointed = true
			paint()
		end)
		b.MouseLeave:Connect(function()
			pointed, pressed = false, false
			paint()
		end)
		b.MouseButton1Down:Connect(function()
			pressed = true
			paint()
		end)
		b.MouseButton1Up:Connect(function()
			pressed = false
			paint()
		end)
	end
	paint()
	return {
		gui = gui,
		face = face,
		outline = outline,
		set = function(newJob: string, isLocked: boolean?)
			job_, locked_ = newJob, isLocked == true
			paint()
		end,
		tint = function(colour: string?)
			tint_ = colour
			paint()
		end,
		mark = function(colour: string?, thickness: number?)
			outline.Color = hex(colour or CandyLook.Ink)
			outline.Thickness = thickness or CandyLook.Outline
		end,
	}
end

export type Tones = { lit: string, base: string, lip: string }

export type Panel = {
	gui: Frame,
	title: TextLabel,
	readout: Frame, -- the top right, left of the close button, for a count
	close: TextButton, -- the red X
	tones: Tones, -- the panel's own colour, for its blocks
}

--- A block of colour inside a panel (Pet Simulator 99's coloured side blocks and tiles): `tones` lit at the top,
--- base at the bottom, rounded, with an ink rim.
function Candy.block(parent: Instance, name: string, tones: Tones): Frame
	local b = blank("Frame", name, parent) :: Frame
	b.BackgroundTransparency = 0
	b.BackgroundColor3 = Color3.new(1, 1, 1)
	corner(b, CandyLook.Corner)
	rim(b, CandyLook.Outline, CandyLook.Ink)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(hex(tones.lit), hex(tones.base))
	g.Parent = b
	return b
end

--- The light tray `size` units in the panel colour `tones`: the title floats in big outlined words across the
--- top-left of the rim, a red X sits on the top-right corner, and the top `band` units are kept for them.
function Candy.panel(
	parent: Instance,
	name: string,
	title: string,
	size: Vector2,
	tones: Tones,
	band: number,
	icon: string? -- a picture of the panel's subject, beside the title (round 2, section 3)
): Panel
	local gui = blank("Frame", name, parent) :: Frame
	gui.BackgroundTransparency = 0
	gui.BackgroundColor3 = Color3.new(1, 1, 1)
	gui.Size = UDim2.fromOffset(size.X, size.Y)
	gui.Active = true
	corner(gui, CandyLook.PanelCorner)
	rim(gui, CandyLook.PanelOutline, CandyLook.Ink)
	-- faint diagonal bands: alternating body colours in one gradient, turned 30 degrees
	local bands = Instance.new("UIGradient")
	local keys = {}
	local count = 9
	for i = 0, count do
		local a, b = CandyLook.Body, CandyLook.BodyBand
		local c = hex(if i % 2 == 0 then a else b)
		table.insert(keys, ColorSequenceKeypoint.new(i / count, c))
		if i < count then
			table.insert(keys, ColorSequenceKeypoint.new((i + 0.999) / count, c))
		end
	end
	bands.Color = ColorSequence.new(keys)
	bands.Rotation = 30
	bands.Parent = gui

	-- the title: the biggest words on the panel, white with the ink outline, their middle ON the top rim so half
	-- sits above the panel (Pet Simulator 99's titles), with the subject's picture at their left over the corner
	local titleSize = 40
	local iconSize = 48
	local lead = 14
	if icon and icon ~= "" then
		local picture = blank("ImageLabel", "TitleIcon", gui) :: ImageLabel
		picture.Image = icon
		picture.ScaleType = Enum.ScaleType.Fit
		picture.AnchorPoint = Vector2.new(0, 0.5)
		picture.Position = UDim2.fromOffset(-8, 4)
		picture.Size = UDim2.fromOffset(iconSize, iconSize)
		picture.Rotation = -8
		picture.ZIndex = 7
		lead = iconSize - 2
	end
	local heading = Candy.words(gui, "Title", titleSize)
	heading.Text = title
	heading.TextXAlignment = Enum.TextXAlignment.Left
	heading.AnchorPoint = Vector2.new(0, 0.5)
	heading.Position = UDim2.fromOffset(lead, 2)
	heading.Size = UDim2.new(0.7, 0, 0, titleSize + 10)
	heading.TextTruncate = Enum.TextTruncate.None
	heading.Rotation = -2 -- a slight tilt, as the references' titles have
	heading.ZIndex = 6
	local _ = tones -- the panel's colour lives in its blocks (Candy.block), handed back below

	-- the red X on the top-right corner
	local closeSize = 48
	local x = Candy.slab(gui, "Close", Vector2.new(closeSize, closeSize), "no", true)
	x.gui.AnchorPoint = Vector2.new(0.5, 0.5)
	x.gui.Position = UDim2.new(1, -10, 0, 10)
	x.gui.ZIndex = 7
	local cross = Candy.words(x.face, "X", math.floor(closeSize * 0.6))
	cross.Text = "X"
	cross.Size = UDim2.fromScale(1, 1)
	cross.ZIndex = 8

	local readout = blank("Frame", "Readout", gui) :: Frame
	readout.AnchorPoint = Vector2.new(1, 0)
	readout.Position = UDim2.new(1, -(closeSize / 2 + 22), 0, 8)
	readout.Size = UDim2.new(0.4, 0, 0, band)
	readout.ZIndex = 6
	return {
		gui = gui,
		title = heading,
		readout = readout,
		close = x.gui :: TextButton,
		tones = tones,
	}
end

export type IconButton = {
	gui: TextButton,
	image: ImageLabel,
	-- the open look (grown and tilted) while `colour` is given; nil = at rest. Same call shape as Slab.mark.
	mark: (colour: string?, thickness: number?) -> (),
	set: (job: string, locked: boolean?) -> (), -- "go" rings it green (on); anything else, no ring
	dot: (count: number) -> (), -- the red notice dot with a count; 0 hides it
}

--- A side button that IS its picture (Pet Simulator 99's side buttons, design/ui-style-plan-round2.md section 2): no
--- box, the glossy Blender picture `size` units square. Under the pointer it grows to 1.1 and tilts 6 degrees on the
--- springy curve; pressed it dips 3 units; open, it keeps the grown, tilted look.
function Candy.iconButton(parent: Instance, name: string, size: number, image: string): IconButton
	local gui = blank("TextButton", name, parent) :: TextButton
	gui.Size = UDim2.fromOffset(size, size)
	gui.Active = true
	local picture = blank("ImageLabel", "Picture", gui) :: ImageLabel
	picture.Image = image
	picture.ScaleType = Enum.ScaleType.Fit
	picture.AnchorPoint = Vector2.new(0.5, 0.5)
	picture.Position = UDim2.fromScale(0.5, 0.5)
	picture.Size = UDim2.fromScale(1, 1)
	picture.ZIndex = 3
	local scale = Instance.new("UIScale")
	scale.Parent = picture

	-- "on" (the AFK moon while away): a green ring round the picture
	local ring = blank("Frame", "Ring", gui) :: Frame
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = UDim2.fromScale(0.5, 0.5)
	ring.Size = UDim2.new(1, 8, 1, 8)
	ring.Visible = false
	ring.ZIndex = 2
	corner(ring, size)
	rim(ring, 4, CandyLook.Jobs.go.base)

	local dotSize = math.floor(size * 0.34)
	local dotFrame = blank("Frame", "Dot", gui) :: Frame
	dotFrame.BackgroundTransparency = 0
	dotFrame.BackgroundColor3 = hex(CandyLook.Jobs.no.base)
	dotFrame.AnchorPoint = Vector2.new(0.5, 0.5)
	dotFrame.Position = UDim2.new(1, -4, 0, 4)
	dotFrame.Size = UDim2.fromOffset(dotSize, dotSize)
	dotFrame.Visible = false
	dotFrame.ZIndex = 5
	corner(dotFrame, dotSize)
	rim(dotFrame, 2, CandyLook.Ink)
	local dotWords = Candy.words(dotFrame, "Count", math.floor(dotSize * 0.7))
	dotWords.Size = UDim2.fromScale(1, 1)
	dotWords.ZIndex = 6

	local pointed, pressed, open = false, false, false
	local function paint()
		local up = pointed or open
		tween(scale, 0.15, { Scale = if up then 1.1 else 1 }, Enum.EasingStyle.Back)
		tween(picture, 0.15, {
			Rotation = if up then -6 else 0,
			Position = UDim2.new(0.5, 0, 0.5, if pressed then 3 else 0),
		}, Enum.EasingStyle.Back)
	end
	gui.MouseEnter:Connect(function()
		pointed = true
		paint()
	end)
	gui.MouseLeave:Connect(function()
		pointed, pressed = false, false
		paint()
	end)
	gui.MouseButton1Down:Connect(function()
		pressed = true
		paint()
	end)
	gui.MouseButton1Up:Connect(function()
		pressed = false
		paint()
	end)
	gui.SelectionGained:Connect(function()
		pointed = true
		paint()
	end)
	gui.SelectionLost:Connect(function()
		pointed = false
		paint()
	end)
	return {
		gui = gui,
		image = picture,
		mark = function(colour: string?, _thickness: number?)
			open = colour ~= nil
			paint()
		end,
		set = function(job: string, _locked: boolean?)
			ring.Visible = job == "go"
		end,
		dot = function(count: number)
			local was = dotFrame.Visible
			dotFrame.Visible = count > 0
			dotWords.Text = tostring(count)
			if count > 0 and not was then
				local pop = dotFrame:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
				pop.Parent = dotFrame
				Candy.pop(pop :: UIScale, 1)
			end
		end,
	}
end

--- A dark rounded pill `size` units with an ink outline (for a count, a hint or a note).
function Candy.pill(parent: Instance, name: string, size: Vector2): Frame
	local p = blank("Frame", name, parent) :: Frame
	p.BackgroundTransparency = 0
	p.BackgroundColor3 = hex(CandyLook.BodyText)
	p.Size = UDim2.fromOffset(size.X, size.Y)
	corner(p, math.floor(size.Y / 2))
	rim(p, CandyLook.Outline, CandyLook.Ink)
	return p
end

export type Toggle = { gui: TextButton, set: (on: boolean) -> () }

--- A pill switch `size` units: green with the knob right and ON, or slate with the knob left and OFF.
function Candy.toggle(parent: Instance, name: string, size: Vector2): Toggle
	local track = Candy.slab(parent, name, size, "plain", true)
	local knobSize = size.Y - CandyLook.Lip - 8
	local knob = blank("Frame", "Knob", track.face) :: Frame
	knob.BackgroundTransparency = 0
	knob.BackgroundColor3 = Color3.new(1, 1, 1)
	knob.AnchorPoint = Vector2.new(0, 0.5)
	knob.Size = UDim2.fromOffset(knobSize, knobSize)
	knob.ZIndex = 4
	corner(knob, knobSize)
	rim(knob, 2, CandyLook.Ink)
	local word = Candy.words(track.face, "Word", 15)
	word.Size = UDim2.new(1, -(knobSize + 8), 1, 0)
	word.ZIndex = 4
	return {
		gui = track.gui :: TextButton,
		set = function(on: boolean)
			track.set(if on then "go" else "plain")
			word.Text = if on then "ON" else "OFF"
			word.Position = UDim2.fromOffset(if on then 6 else knobSize + 6, 0)
			tween(knob, 0.15, {
				Position = if on
					then UDim2.new(1, -(knobSize + 4), 0.5, 0)
					else UDim2.new(0, 4, 0.5, 0),
			})
		end,
	}
end

--- Slow turning rays behind `parent`'s content (a featured thing): the Blender ray image, one turn in 12 s.
function Candy.rays(parent: GuiObject, image: string, size: number): ImageLabel
	local r = blank("ImageLabel", "Rays", parent) :: ImageLabel
	r.Image = image
	r.ImageColor3 = Color3.new(1, 1, 1) -- white: gold means money only
	r.ImageTransparency = 0.15
	r.AnchorPoint = Vector2.new(0.5, 0.5)
	r.Position = UDim2.fromScale(0.5, 0.5)
	r.Size = UDim2.fromOffset(size, size)
	r.ZIndex = 2
	if not reduced() then
		local spin = TweenService:Create(
			r,
			TweenInfo.new(12, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1),
			{ Rotation = 360 }
		)
		spin:Play()
		r.Destroying:Connect(function()
			spin:Cancel()
		end)
	end
	return r
end

--- A panel opening: from 0.85 of its scale to all of it on the springy curve, in 0.25 s.
function Candy.pop(scale: UIScale, to: number)
	if reduced() then
		scale.Scale = to
		return
	end
	scale.Scale = to * 0.85
	TweenService:Create(
		scale,
		TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Scale = to }
	):Play()
end

return Candy
