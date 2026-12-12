--!nocheck
-- beta_dust_board - builds a training place for the 2026-12-04 Studio particle beta: three copies of the
-- Bruiser's floor dust side by side (A original, B alpha erosion, C scrolling detail), bursting together
-- every 2.5 s. Plan: study/vfx_places/beta_dust/PLAN.md. Run: lune run lune/beta_dust_board
--
-- Lune's Roblox library does not know the beta properties, and they once broke Rojo sync (Field Notes),
-- so the place holds three plain emitters and a Script sets the beta settings when the place runs.
-- The saved beta_dust.rbxl was changed further in Studio after this first build (stands 30 studs apart,
-- one burst at a time at TimeScale 0.1, a camera LocalScript, a spawn): the .rbxl is the version filmed.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance
local Vector3, CFrame, Color3 = roblox.Vector3, roblox.CFrame, roblox.Color3
local NumberSequence, NumberSequenceKeypoint = roblox.NumberSequence, roblox.NumberSequenceKeypoint
local NumberRange, ColorSequence, Enum = roblox.NumberRange, roblox.ColorSequence, roblox.Enum
local UDim2 = roblox.UDim2

local OUT = "study/vfx_places/beta_dust/beta_dust.rbxl"
local SMOKE = "rbxassetid://97818702295807" -- FxKit.Tex.Smoke
local BIG = 2 -- the slam's dust(add, onFloor, 10, 1, 2)
local GAP = 8

local game = Instance.new("DataModel")
local workspace = game:GetService("Workspace")
local lighting = game:GetService("Lighting")
lighting.ClockTime = 14
lighting.Brightness = 2

local floor = Instance.new("Part")
floor.Name = "Floor"
floor.Anchored = true
floor.Size = Vector3.new(80, 1, 60)
floor.CFrame = CFrame.new(0, -0.5, 0)
floor.Color = Color3.fromRGB(120, 124, 130)
floor.Material = Enum.Material.SmoothPlastic
floor.Parent = workspace

local camera = Instance.new("Camera")
camera.Name = "Camera"
camera.FieldOfView = 70
camera.CFrame = CFrame.lookAt(Vector3.new(0, 7, 22), Vector3.new(0, 3, 0))
camera.Parent = workspace
workspace.CurrentCamera = camera

local board = Instance.new("Folder")
board.Name = "BetaDustBoard"
board.Parent = workspace

local function stand(letter: string, label: string, x: number)
	local pad = Instance.new("Part")
	pad.Name = letter
	pad.Anchored = true
	pad.CanCollide = false
	pad.Transparency = 1
	pad.Size = Vector3.new(1, 0.2, 1)
	pad.CFrame = CFrame.new(x, 0.1, 0)
	pad.Parent = board

	local at = Instance.new("Attachment")
	at.Name = "At"
	at.Parent = pad

	-- The Bruiser dust as the game builds it (BruiserFx dust() + KitFxCommon.smoke).
	local e = Instance.new("ParticleEmitter")
	e.Name = "Dust"
	e.Texture = SMOKE
	e.Rate = 0
	e.Enabled = false
	e.LightEmission = 0.25
	e.LightInfluence = 0
	e.Color = ColorSequence.new(Color3.fromRGB(156, 144, 126))
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-40, 40)
	e.Drag = 3
	e.Lifetime = NumberRange.new(0.5, 0.8)
	e.Speed = NumberRange.new(BIG * 4, BIG * 9)
	e.SpreadAngle = roblox.Vector2.new(85, 85)
	e.EmissionDirection = Enum.NormalId.Top
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, BIG, BIG * 0.3),
		NumberSequenceKeypoint.new(1, BIG * 2.2, BIG * 0.5),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(0.6, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Parent = at

	local gui = Instance.new("BillboardGui")
	gui.Name = "Label"
	gui.Size = UDim2.fromOffset(160, 40)
	gui.StudsOffset = Vector3.new(0, -1.2, 0)
	gui.AlwaysOnTop = true
	gui.Parent = pad
	local text = Instance.new("TextLabel")
	text.Size = UDim2.fromScale(1, 1)
	text.BackgroundTransparency = 1
	text.TextColor3 = Color3.fromRGB(255, 255, 255)
	text.TextStrokeTransparency = 0.3
	text.TextScaled = true
	text.Text = letter .. "  " .. label
	text.Parent = gui
end

stand("A", "original", -GAP)
stand("B", "erosion", 0)
stand("C", "detail", GAP)

local runner = Instance.new("Script")
runner.Name = "BetaDustRunner"
runner.Source = [[
-- Sets the beta settings (Studio only, File > Beta Features > Particle Emitter Detail & Warp Effects)
-- and bursts all three stands together every 2.5 s. Prints which settings took.
local board = workspace:WaitForChild("BetaDustBoard")
local A = board.A.At.Dust
local B = board.B.At.Dust
local C = board.C.At.Dust

local function try(emitter, name, value)
	local ok, err = pcall(function()
		emitter[name] = value
	end)
	print(("[beta_dust] %s.%s %s"):format(emitter.Parent.Parent.Name, name, ok and "set" or ("FAILED: " .. tostring(err))))
end

-- B: the fade moves from Transparency into AlphaErosion, same shape mapped to 0-1.
B.Transparency = NumberSequence.new(0.35)
try(B, "AlphaErosion", NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.6, 0.31),
	NumberSequenceKeypoint.new(1, 1),
}))

-- C: the original plus a scrolling detail texture (built-in cloud), 0.1 / 0.1 as in the video.
try(C, "DetailEnabled", true)
try(C, "DetailScrollSpeedX", NumberSequence.new(0.1))
try(C, "DetailScrollSpeedY", NumberSequence.new(0.1))

while true do
	for _, e in { A, B, C } do
		e:Emit(10)
	end
	task.wait(2.5)
end
]]
runner.Parent = game:GetService("ServerScriptService")

fs.writeFile(OUT, roblox.serializePlace(game))
print("wrote " .. OUT)
