-- FX STAGE: a way to LOOK at the kit effects in a Studio play test (paste into execute_luau, data model Client).
-- A client-only concrete floor and dummy high over the lobby: no bots, no cooldowns, no round moving you, the HUD
-- hidden, and FxKit.studySlow so a half-second effect can be captured. The CAMERA is parked on the stage, because
-- Roblox does not simulate particles no camera can see (an empty capture then looks like a broken effect).
--   _G.Stage.look(from, at)            parks the camera
--   _G.Stage.play("Twister", 8, 5.5)   skill id, how many times slower, seconds to wait before returning
-- Before trusting a test, check that Studio has the code on disk: compare each ModuleScript's Source length with the
-- file's (Rojo missed the last of several quick edits on 2026-12-03). Nothing here is shipped with the game.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local P = Players.LocalPlayer
local fx = P:WaitForChild("PlayerScripts"):WaitForChild("Client"):WaitForChild("Fx")
local FxKit, KitFx = require(fx.FxKit), require(fx.Kits.KitFx)
local base = Vector3.new(3000, 550, 300)

local old = workspace:FindFirstChild("HT_FxStage")
if old then
	old:Destroy()
end
local stage = Instance.new("Folder")
stage.Name = "HT_FxStage"
stage.Parent = workspace
local floor = Instance.new("Part")
floor.Anchored, floor.Size = true, Vector3.new(180, 4, 180)
floor.Position = base - Vector3.yAxis * 2
floor.Color, floor.Material = Color3.fromRGB(128, 130, 138), Enum.Material.Concrete
floor.Parent = stage

-- `at` studs from the middle of the stage, facing -Z
local function dummy(name: string, at: Vector3, colour: Color3): Model
	local model = Players:CreateHumanoidModelFromDescription(
		Instance.new("HumanoidDescription"),
		Enum.HumanoidRigType.R6
	)
	model.Name = name
	model.Parent = stage
	local root = model:WaitForChild("HumanoidRootPart") :: BasePart
	root.Anchored = true
	root.CFrame = CFrame.new(base + at + Vector3.yAxis * 3)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Color = colour
		end
	end
	return model
end
local caster = dummy("HT_FxCaster", Vector3.zero, Color3.fromRGB(235, 150, 60))
game:GetService("CollectionService"):AddTag(caster, "HT_Combatant") -- or the floor ray lands on its head
caster:SetAttribute("HT_Casting", "study") -- held effects (the Breath) stop without it

for _, gui in P:WaitForChild("PlayerGui"):GetChildren() do
	if gui:IsA("ScreenGui") then
		gui.Enabled = false
	end
end

local parked: RBXScriptConnection? = nil
local function look(from: Vector3, at: Vector3)
	if parked then
		parked:Disconnect()
	end
	parked = RunService.RenderStepped:Connect(function()
		local camera = workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = CFrame.lookAt(base + from, base + at)
	end)
end
look(Vector3.new(5, 10, 14), Vector3.new(0, 4, -14))

_G.Stage = {
	base = base,
	caster = caster,
	dummy = dummy,
	look = look,
	play = function(skill: string, slow: number, wait: number)
		FxKit.studySlow(slow)
		KitFx.play(caster, skill, Vector3.new(0, 0, -1))
		task.wait(wait)
	end,
}
return "stage ready"
