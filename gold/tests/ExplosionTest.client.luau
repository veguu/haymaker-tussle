-- ExplosionTest - the creator's explosion, untouched, beside copies of it with one thing changed at a time.
-- Runs as a LocalScript in StarterPlayerScripts of a copy of "slash blue.rbxl". It fires every version with the
-- creator's own EmitModule, timed as their script times it: the star first, the blast 0.3 s later.

local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local versions = ReplicatedStorage:WaitForChild("Versions")
local emitter = require(ReplicatedStorage:WaitForChild("VFX"):WaitForChild("EmitModule"))
emitter.init() -- safe to call again: the creator's own script also does

local SPOT = Vector3.new(0, 3, -90)
local APART = 62
local PRE_LEAD = 0.3

local function tween(item: Instance, seconds: number, style: Enum.EasingStyle, goal: any)
	TweenService:Create(item, TweenInfo.new(seconds, style, Enum.EasingDirection.Out), goal):Play()
end

-- the creator's screen pulse round the blast: zoom, blur and a tinted flash, in over 0.3 s and out over 1.2 s
local function pulse(tint: Color3, strength: number)
	local camera = workspace.CurrentCamera
	local blur = Instance.new("BlurEffect")
	blur.Size = 0
	blur.Parent = Lighting
	local flash = Instance.new("ColorCorrectionEffect")
	flash.Parent = Lighting
	tween(camera, 0.3, Enum.EasingStyle.Linear, { FieldOfView = 70 - 5 * strength })
	tween(blur, 0.3, Enum.EasingStyle.Linear, { Size = 10 * strength })
	tween(flash, 0.3, Enum.EasingStyle.Linear, {
		Brightness = 0.2 * strength,
		Contrast = 0.5 * strength,
		TintColor = Color3.new(1, 1, 1):Lerp(tint, strength),
	})
	task.wait(0.3)
	local out = Enum.EasingStyle.Circular
	tween(camera, 1.2, out, { FieldOfView = 70 })
	tween(blur, 1.2, out, { Size = 0 })
	tween(flash, 1.2, out, { Brightness = 0, Contrast = 0, TintColor = Color3.new(1, 1, 1) })
	Debris:AddItem(blur, 1.2)
	Debris:AddItem(flash, 1.2)
end

local function play(name: string, at: Vector3)
	local version = versions:WaitForChild(name)
	local function fire(partName: string)
		local part = version[partName]:Clone()
		part.Parent = workspace.VFX
		part.CFrame = CFrame.new(at)
		emitter.emit(part)
		local sound = part:FindFirstChild("explosion")
		if sound and sound:IsA("Sound") then
			sound:Play()
		end
		Debris:AddItem(part, 1)
	end
	task.spawn(pulse, version:GetAttribute("Tint"), version:GetAttribute("Pulse"))
	fire("PreExplosion")
	task.delay(PRE_LEAD, fire, "explosion")
end

-- the game's Map 1 light (Config/MapEnvironments.Default), against the creator's own
local gameLight = false
local saved = {
	Brightness = Lighting.Brightness,
	ExposureCompensation = Lighting.ExposureCompensation,
	ClockTime = Lighting.ClockTime,
	GeographicLatitude = Lighting.GeographicLatitude,
	Ambient = Lighting.Ambient,
	OutdoorAmbient = Lighting.OutdoorAmbient,
	EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale,
	EnvironmentSpecularScale = Lighting.EnvironmentSpecularScale,
}
local game1 = {
	Brightness = 2.2,
	ExposureCompensation = -0.15,
	ClockTime = 15,
	GeographicLatitude = 50,
	Ambient = Color3.fromRGB(88, 98, 122),
	OutdoorAmbient = Color3.fromRGB(114, 126, 154),
	EnvironmentDiffuseScale = 0.4,
	EnvironmentSpecularScale = 0.12,
}
local bloom = Lighting:WaitForChild("Bloom") :: BloomEffect
local grade = Lighting:WaitForChild("ColorCorrection") :: ColorCorrectionEffect
local creatorSky = Lighting:FindFirstChildOfClass("Sky")
local air = Lighting:WaitForChild("Atmosphere") :: Atmosphere
local floor = workspace:WaitForChild("Baseplate") :: BasePart
local savedFloor = { floor.Color, floor.Material }
local savedAir = { air.Density, air.Offset, air.Color, air.Decay, air.Glare, air.Haze }
local gameAir = { 0.22, 0.2, Color3.fromRGB(199, 222, 247), Color3.fromRGB(124, 164, 214), 0, 0.4 }
local gameSky = Instance.new("Sky")
for _, face in { "SkyboxBk", "SkyboxFt", "SkyboxLf", "SkyboxRt" } do
	(gameSky :: any)[face] = "rbxassetid://97101757266736"
end
gameSky.SkyboxUp = "rbxassetid://117323388355592"
gameSky.SkyboxDn = "rbxassetid://130411038001935"

local function setLight(on: boolean)
	gameLight = on
	for property, value in if on then game1 else saved do
		(Lighting :: any)[property] = value
	end
	bloom.Intensity = if on then 0.35 else 1
	bloom.Threshold = if on then 1.6 else 2
	grade.Contrast = if on then 0.12 else 0
	local a = if on then gameAir else savedAir
	air.Density, air.Offset, air.Color, air.Decay, air.Glare, air.Haze =
		a[1] :: any, a[2] :: any, a[3] :: any, a[4] :: any, a[5] :: any, a[6] :: any
	floor.Color = if on then Color3.fromRGB(110, 168, 92) else savedFloor[1] :: any
	floor.Material = if on then Enum.Material.SmoothPlastic else savedFloor[2] :: any
	for _, texture in floor:GetChildren() do
		if texture:IsA("Texture") then
			texture.Transparency = if on then 1 else 0.8
		end
	end
	gameSky.Parent = if on then Lighting else nil
	if creatorSky then
		creatorSky.Parent = if on then nil else Lighting
	end
end

-- a fixed view of the blast, so every version is seen the same way; C gives the normal camera back
local close = true
local FAR = Vector3.new(0, 14, 105) -- the whole original
local NEAR = Vector3.new(0, 9, 32) -- about where a player's camera sits
local from = FAR
RunService:BindToRenderStep("ExplosionView", Enum.RenderPriority.Camera.Value + 1, function()
	if close then
		local target = SPOT + Vector3.new(0, if from == FAR then 7 else 1, 0)
		workspace.CurrentCamera.CFrame = CFrame.lookAt(target + from, target)
	end
end)

local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
local label = Instance.new("TextLabel")
label.AnchorPoint = Vector2.new(0.5, 0)
label.Position = UDim2.new(0.5, 0, 0, 8)
label.Size = UDim2.new(0.9, 0, 0, 52)
label.BackgroundColor3 = Color3.new(0, 0, 0)
label.BackgroundTransparency = 0.35
label.TextColor3 = Color3.new(1, 1, 1)
label.TextScaled = true
label.Font = Enum.Font.GothamMedium
label.Parent = gui

label.Text = "Loading the effect's textures..."
ContentProvider:PreloadAsync({ versions })
-- Downloaded is not drawn: until a texture has been on screen at full size, its first blast shows as hard squares. So
-- every particle is drawn once, almost invisible, while the label covers the wait.
do
	for _, name in { "Original", "Inferno" } do
		local copy = versions[name]:Clone()
		for _, part in copy:GetChildren() do
			part.CFrame = CFrame.new(SPOT)
		end
		for _, item in copy:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Transparency = NumberSequence.new(0.985)
				item.Size = NumberSequence.new(30)
				item.Speed = NumberRange.new(0)
				item.Lifetime = NumberRange.new(1.5)
			end
		end
		copy.Parent = workspace
		for _, item in copy:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item:Emit(1)
			end
		end
		Debris:AddItem(copy, 2.5)
	end
	task.wait(2)
end

local last = "press a number"
local function show()
	label.Text = "1 original   2 fire colours   3 fire, blast size   4 + embers   5 side by side   L light: "
		.. (if gameLight then "your game" else "creator's")
		.. "   C camera\nShowing: "
		.. last
end
show()

local ACTIONS: { [Enum.KeyCode]: () -> () } = {
	[Enum.KeyCode.One] = function()
		last = "the original, untouched"
		from = FAR
		play("Original", SPOT)
	end,
	[Enum.KeyCode.Two] = function()
		last = "original with fire colours"
		from = FAR
		play("Fire", SPOT)
	end,
	[Enum.KeyCode.Three] = function()
		last = "fire colours at the Inferno's blast size (red circle = who it hits)"
		from = NEAR
		play("FireSmall", SPOT)
	end,
	[Enum.KeyCode.Four] = function()
		last = "butterflies swapped for embers: ready for the Inferno"
		from = NEAR
		play("Inferno", SPOT)
	end,
	[Enum.KeyCode.Five] = function()
		last = "original on the left, Inferno version on the right"
		from = FAR
		play("Original", SPOT - Vector3.new(APART / 2, 0, 0))
		play("Inferno", SPOT + Vector3.new(APART / 2, 0, 0))
	end,
	[Enum.KeyCode.L] = function()
		setLight(not gameLight)
	end,
	[Enum.KeyCode.C] = function()
		close = not close
	end,
}

UserInputService.InputBegan:Connect(function(input, processed)
	local action = ACTIONS[input.KeyCode]
	if action and not processed then
		action()
		show()
	end
end)
