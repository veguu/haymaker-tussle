--!nocheck
-- beta_fire_board - builds a training place for the Studio particle beta's Warp on Flashover's fist fire:
-- three stands (A as in the game, B warp on, C warp flowing up), one burning at a time with the camera on it.
-- Plan: study/vfx_places/beta_fire/PLAN.md. Run: lune run lune/beta_fire_board
-- Lune does not know the beta properties: a Script sets them when the place runs.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance
local Vector3, CFrame, Color3 = roblox.Vector3, roblox.CFrame, roblox.Color3
local NumberSequence, NumberSequenceKeypoint = roblox.NumberSequence, roblox.NumberSequenceKeypoint
local NumberRange, ColorSequence, ColorSequenceKeypoint = roblox.NumberRange, roblox.ColorSequence, roblox.ColorSequenceKeypoint
local Enum = roblox.Enum

local OUT = "study/vfx_places/beta_fire/beta_fire.rbxl"
local HOT, ORANGE, RED = Color3.fromRGB(255, 236, 170), Color3.fromRGB(255, 130, 36), Color3.fromRGB(190, 34, 10)

local game = Instance.new("DataModel")
local workspace = game:GetService("Workspace")
workspace.StreamingEnabled = false
game:GetService("Lighting").ClockTime = 14

local floor = Instance.new("Part")
floor.Name = "Floor"
floor.Anchored = true
floor.Size = Vector3.new(120, 1, 60)
floor.CFrame = CFrame.new(0, -0.5, 0)
floor.Color = Color3.fromRGB(120, 124, 130)
floor.Parent = workspace

local spawn = Instance.new("SpawnLocation")
spawn.Anchored = true
spawn.Size = Vector3.new(4, 1, 4)
spawn.CFrame = CFrame.new(0, 0.5, 26)
spawn.Parent = workspace

local board = Instance.new("Folder")
board.Name = "BetaFireBoard"
board.Parent = workspace

for letter, x in { A = -30, B = 0, C = 30 } do
	local fist = Instance.new("Part")
	fist.Name = letter
	fist.Anchored = true
	fist.CanCollide = false
	fist.Transparency = 1
	fist.Size = Vector3.new(1, 1, 1)
	fist.CFrame = CFrame.new(x, 3, 0)
	fist.Parent = board

	-- FlashoverFx flames(2, 60) through M1Fx.emitter (unit 1, hot 1).
	local e = Instance.new("ParticleEmitter")
	e.Name = "flames"
	e.Texture = "rbxassetid://12360893247"
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 2),
		NumberSequenceKeypoint.new(1, 0.6),
	})
	e.Lifetime = NumberRange.new(0.22, 0.34)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.7, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, HOT),
		ColorSequenceKeypoint.new(0.5, ORANGE),
		ColorSequenceKeypoint.new(1, RED),
	})
	e.Brightness = 2.4
	e.LightEmission = 0.6
	e.LightInfluence = 0
	e.EmissionDirection = Enum.NormalId.Top
	e.Speed = NumberRange.new(2, 4)
	e.Acceleration = Vector3.new(0, 14, 0)
	e.SpreadAngle = roblox.Vector2.new(25, 25)
	e.Rotation = NumberRange.new(-30, 30)
	e.Rate = 60
	e.Enabled = false
	e.Parent = fist
end

local runner = Instance.new("Script")
runner.Name = "BetaFireRunner"
runner.Source = [=[
local board = workspace:WaitForChild("BetaFireBoard")
local function try(e, name, value)
	local ok, err = pcall(function() e[name] = value end)
	print(("[beta_fire] %s.%s %s"):format(e.Parent.Name, name, ok and "set" or ("FAILED: " .. tostring(err))))
end
local A, B, C = board.A.flames, board.B.flames, board.C.flames
try(B, "WarpEnabled", true)
try(C, "WarpEnabled", true)
try(C, "WarpScrollSpeedY", NumberSequence.new(1))
for _, e in { A, B, C } do e.TimeScale = 0.1 end
task.wait(1.5)
local order = { "A", "B", "C" }
local i = 0
while true do
	i = i % 3 + 1
	local name = order[i]
	for _, other in order do board[other].flames.Enabled = false end
	workspace:SetAttribute("Focus", name)
	task.wait(0.5)
	board[name].flames.Enabled = true
	print("[beta_fire] burning " .. name)
	task.wait(8)
end
]=]
runner.Parent = game:GetService("ServerScriptService")

local cam = Instance.new("LocalScript")
cam.Name = "BetaFireCamera"
cam.Source = [=[
local RunService = game:GetService("RunService")
local cam = workspace.CurrentCamera
local X = { A = -30, B = 0, C = 30 }
RunService:BindToRenderStep("BetaFireView", Enum.RenderPriority.Last.Value, function()
	local x = X[workspace:GetAttribute("Focus") or "A"]
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = 50
	cam.CFrame = CFrame.lookAt(Vector3.new(x, 4, 9), Vector3.new(x, 4.2, 0))
end)
]=]
local sps = Instance.new("StarterPlayerScripts")
sps.Parent = game:GetService("StarterPlayer")
cam.Parent = sps

fs.writeFile(OUT, roblox.serializePlace(game))
print("wrote " .. OUT)
