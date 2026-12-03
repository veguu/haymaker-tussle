-- make_versions - run in Studio's Edit mode, in a copy of "slash blue.rbxl". Copies the creator's explosion and edits ONE
-- thing per copy: Original (nothing), Fire (colours), FireSmall (Fire, scaled), Inferno (FireSmall, embers for butterflies). It never loads the EmitModule.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local vfx = ReplicatedStorage.VFX
local SMALL = 0.25 -- the blast's share of the original's size

local old = ReplicatedStorage:FindFirstChild("Versions")
if old then
	old:Destroy()
end
local versions = Instance.new("Folder")
versions.Name = "Versions"

-- The Inferno's colours by how bright the creator's colour is, so light stays light and dark stays dark.
local RAMP = {
	{ 0, Color3.fromRGB(40, 10, 8) },
	{ 0.15, Color3.fromRGB(70, 18, 10) },
	{ 0.3, Color3.fromRGB(190, 40, 20) },
	{ 0.45, Color3.fromRGB(255, 95, 28) },
	{ 0.62, Color3.fromRGB(255, 160, 50) },
	{ 0.8, Color3.fromRGB(255, 225, 140) },
	{ 1, Color3.fromRGB(255, 255, 255) },
}
local function fire(c: Color3): Color3
	local light = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
	for i = 2, #RAMP do
		local a, b = RAMP[i - 1], RAMP[i]
		if light <= b[1] then
			return a[2]:Lerp(b[2], (light - a[1]) / (b[1] - a[1]))
		end
	end
	return Color3.new(1, 1, 1)
end

local function recolour(root: Instance)
	for _, item in root:GetDescendants() do
		if item:IsA("ParticleEmitter") or item:IsA("Trail") or item:IsA("Beam") then
			local keys = {}
			for _, key in item.Color.Keypoints do
				table.insert(keys, ColorSequenceKeypoint.new(key.Time, fire(key.Value)))
			end
			item.Color = ColorSequence.new(keys)
		end
	end
end

local function add(name: string, tint: Color3, pulse: number): Model
	local model = Instance.new("Model")
	model.Name = name
	vfx.PreExplosion:Clone().Parent = model
	vfx.explosion:Clone().Parent = model
	model:SetAttribute("Tint", tint)
	model:SetAttribute("Pulse", pulse)
	model.Parent = versions
	return model
end

add("Original", Color3.fromRGB(255, 223, 246), 1)
recolour(add("Fire", Color3.fromRGB(255, 232, 214), 1))
local small = add("FireSmall", Color3.fromRGB(255, 232, 214), 0.4)
recolour(small)
for _, part in small:GetChildren() do
	(part :: BasePart).CFrame = CFrame.new()
end
small:ScaleTo(SMALL)
for _, item in small:GetDescendants() do
	if item:IsA("ParticleEmitter") then
		item.ZOffset *= SMALL -- ScaleTo leaves it: 35 studs toward the camera can put a small effect behind it
	end
end
local shake = small.explosion:FindFirstChild("explosionshake")
if shake then
	shake:SetAttribute("PositionInfluence", shake:GetAttribute("PositionInfluence") * 0.3)
end

local inferno = small:Clone()
inferno.Name = "Inferno"
inferno.Parent = versions
for _, item in inferno:GetDescendants() do
	if item:IsA("ParticleEmitter") and item.Name:lower():find("butterfly") then
		item.Texture = "rbxassetid://16860461660" -- redcube's Fire50, also a 4 x 4 flipbook
		item.LightEmission = 0.3
		item.Brightness = 3 -- the butterflies' 10 turns embers pale yellow on bright grass
	end
end
versions.Parent = ReplicatedStorage

local before: ParticleEmitter = vfx.explosion.Explosion["light ray"]
local after: ParticleEmitter = small.explosion.Explosion["light ray"]
return string.format(
	"light ray size %.1f -> %.1f, ZOffset %.1f -> %.1f, part %.1f -> %.1f",
	before.Size.Keypoints[1].Value,
	after.Size.Keypoints[1].Value,
	before.ZOffset,
	after.ZOffset,
	vfx.explosion.Size.X,
	small.explosion.Size.X
)
