-- Practice - shows each version of an effect in ReplicatedStorage.Practice, in order: 1 is the creator's original, each next
-- one has one more change. 0 plays the first and last side by side, L swaps the creator's light for the game's.
-- Runs as a LocalScript in a copy of the creator's place and fires everything with the creator's own player.
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local Debris = game:GetService("Debris")
local folder = RS:WaitForChild("Practice")
local SPOT = Vector3.new(0, 504, 0)
local apart = folder:GetAttribute("Apart") or 26

local forge = RS:FindFirstChild("ForgeVFX") or RS:FindFirstChild("EmitModule")
local icles = RS:FindFirstChild("Part_Icles")
local engine = require(forge or icles) :: any
if forge then
	engine.init()
elseif engine.Activate then
	engine:Activate()
end

local versions = folder:GetChildren()
table.sort(versions, function(a, b)
	return a.Name < b.Name
end)

local function play(version: Instance, at: Vector3)
	local copy = version:Clone()
	local model = copy :: Model
	model:PivotTo(CFrame.new(at + (version:GetAttribute("Offset") or Vector3.zero)))
	copy.Parent = workspace
	if forge then
		for _, piece in copy:GetChildren() do
			engine.emit(piece)
		end
	else
		engine:AbsoluteEmit(copy)
	end
	Debris:AddItem(copy, 5)
end

local gameLight = false
local extras: { Instance } = {}
local saved = {
	Lighting.Brightness,
	Lighting.Ambient,
	Lighting.OutdoorAmbient,
	Lighting.ClockTime,
	Lighting.ExposureCompensation,
}
local function light(on: boolean)
	gameLight = on
	local v = if on
		then { 2.2, Color3.fromRGB(88, 98, 122), Color3.fromRGB(114, 126, 154), 15, -0.15 }
		else saved
	Lighting.Brightness, Lighting.Ambient, Lighting.OutdoorAmbient =
		v[1] :: any, v[2] :: any, v[3] :: any
	Lighting.ClockTime, Lighting.ExposureCompensation = v[4] :: any, v[5] :: any
	for _, item in Lighting:GetChildren() do
		if item:IsA("PostEffect") or item:IsA("Sky") or item:IsA("Atmosphere") then
			table.insert(extras, item)
		end
	end
	for _, item in extras do
		item.Parent = if on then nil else Lighting
	end
	local mine = Lighting:FindFirstChild("GameBloom")
	if mine then
		mine:Destroy()
	end
	if on then
		local bloom = Instance.new("BloomEffect")
		bloom.Name, bloom.Intensity, bloom.Size, bloom.Threshold = "GameBloom", 0.35, 24, 1.6
		bloom.Parent = Lighting
	end
	workspace.PracticeFloor.Color = if on
		then Color3.fromRGB(110, 168, 92)
		else Color3.fromRGB(70, 70, 74)
end

local view = folder:GetAttribute("View") or 30
game:GetService("RunService")
	:BindToRenderStep("Practice", Enum.RenderPriority.Last.Value, function()
		local target = SPOT + Vector3.new(0, 1, 0)
		workspace.CurrentCamera.CFrame =
			CFrame.lookAt(target + Vector3.new(0, view * 0.3, view), target)
	end)

local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
local label = Instance.new("TextLabel")
label.Size, label.Position = UDim2.new(1, 0, 0, 36), UDim2.new(0, 0, 0, 4)
label.BackgroundTransparency, label.BackgroundColor3 = 0.4, Color3.new(0, 0, 0)
label.TextColor3, label.TextScaled, label.Text = Color3.new(1, 1, 1), true, "Loading..."
label.Parent = gui
gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")

game:GetService("ContentProvider"):PreloadAsync({ folder })
for _, version in { versions[1], versions[#versions] } do -- draw every texture once, or the first play shows squares
	local copy = version:Clone() :: Model
	copy:PivotTo(CFrame.new(SPOT))
	for _, item in copy:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Transparency, item.Size = NumberSequence.new(0.985), NumberSequence.new(14)
			item.Speed, item.Lifetime = NumberRange.new(0), NumberRange.new(1.2)
		end
	end
	copy.Parent = workspace
	for _, item in copy:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item:Emit(1)
		end
	end
	Debris:AddItem(copy, 2)
end
task.wait(2)

local function show(text: string)
	label.Text = text
		.. "   |   keys 1-"
		.. #versions
		.. ", 0 side by side, L light: "
		.. (if gameLight then "game" else "creator's")
end
show("ready")

game:GetService("UserInputService").InputBegan:Connect(function(input, processed)
	local number = input.KeyCode.Value - Enum.KeyCode.Zero.Value
	if processed then
		return
	elseif input.KeyCode == Enum.KeyCode.L then
		light(not gameLight)
		show("light changed")
	elseif number == 0 then
		show("original left, ours right")
		play(versions[1], SPOT - Vector3.new(apart / 2, 0, 0))
		play(versions[#versions], SPOT + Vector3.new(apart / 2, 0, 0))
	elseif versions[number] then
		show(versions[number].Name)
		play(versions[number], SPOT)
	end
end)
