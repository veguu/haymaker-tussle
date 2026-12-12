--!strict
-- SpriteText - Lilita One words from the Blender-rendered letter sheet (Config/LilitaSheet; design/hud-area1-plan.md
-- section 3): each character is an ImageLabel cut from the sheet with its ink stroke already in it, laid out on the
-- font's own advances. Until the sheet is uploaded (its Image id is empty), or for a name with a character the sheet
-- lacks, the words are drawn by Ui/Candy in its Roblox face with the same ink outline, so nothing waits on the upload.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Candy = require(script.Parent.Candy)
local LilitaSheet = require(ReplicatedStorage.Shared.Config.LilitaSheet)
local RoundHud = require(ReplicatedStorage.Shared.Core.RoundHud)

local SpriteText = {}

export type Words = {
	gui: Frame,
	set: (text: string, size: number, colour: Color3?) -> number, -- returns the drawn width
}

--- Is the sheet uploaded?
function SpriteText.live(): boolean
	return LilitaSheet.Image ~= ""
end

--- The width `text` takes at `size` px: from the sheet's table when it can draw it, else Candy's face's width.
function SpriteText.measure(text: string, size: number): number
	return RoundHud.sheetWidth(LilitaSheet.Glyphs, text, size)
end

--- A frame that draws one line of words, left-aligned at its left edge and centred on its height.
function SpriteText.new(parent: Instance, name: string): Words
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.BackgroundTransparency = 1
	frame.BorderSizePixel = 0
	frame.Parent = parent
	local fallback: TextLabel? = nil
	local function set(text: string, size: number, colour: Color3?): number
		for _, child in frame:GetChildren() do
			if child:IsA("ImageLabel") then
				child:Destroy()
			end
		end
		local width = SpriteText.measure(text, size)
		frame.Size = UDim2.fromOffset(width, size * 1.2)
		if not SpriteText.live() or not RoundHud.sheetCovers(LilitaSheet.Glyphs, text) then
			local label = fallback or Candy.words(frame, "Words", size)
			fallback = label
			label.TextSize = size
			label.Size = UDim2.fromScale(1, 1)
			label.TextXAlignment = Enum.TextXAlignment.Left
			label.TextTruncate = Enum.TextTruncate.None
			label.Text = text
			label.TextColor3 = colour or Color3.new(1, 1, 1)
			local stroke = label:FindFirstChildOfClass("UIStroke")
			if stroke then
				stroke.Thickness = Candy.Look.stroke(size)
			end
			label.Visible = true
			return width
		end
		if fallback then
			fallback.Visible = false
		end
		local scale = size / LilitaSheet.Em
		local baseline = size * 0.95
		local pen = 0
		for _, code in utf8.codes(text) do
			local g = LilitaSheet.Glyphs[code]
			if g and g.w > 0 then
				local img = Instance.new("ImageLabel")
				img.BackgroundTransparency = 1
				img.Image = LilitaSheet.Image
				img.ImageRectOffset = Vector2.new(g.x, g.y)
				img.ImageRectSize = Vector2.new(g.w, g.h)
				img.ImageColor3 = colour or Color3.new(1, 1, 1)
				img.Size = UDim2.fromOffset(g.w * scale, g.h * scale)
				img.Position = UDim2.fromOffset(pen + g.ox * size, baseline + g.oy * size)
				img.Parent = frame
			end
			pen += ((g and g.adv) or 0.6) * size + RoundHud.SPACING * size
		end
		return width
	end
	return { gui = frame, set = set }
end

return SpriteText
