--!strict
-- StaggerFeelController - what carrying stagger does to YOUR view: a blur and a camera shake, each in
-- proportion to how staggered you are (design/combat-rework-prompt.md, section 2). The slowdown itself is
-- gameplay and lives in MovementController; this only draws.
--
-- It reads the fighter's own HT_Stagger (0 to Stagger.Max, set by the server's StaggerService) and eases
-- toward it, so the view clears smoothly as the stagger fades and you can see when control is back.
-- Numbers: Config/CombatConfig.StaggerFeel. A first, plain version: the camera pass refines it.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local HudMotion = require(script.Parent.Parent.Ui.HudMotion)

local STEP_NAME = "HaymakerStaggerFeel"
local EASE = 10 -- how fast the view follows the stagger value, per second

local StaggerFeelController = Knit.CreateController({
	Name = "StaggerFeelController",
})

function StaggerFeelController:KnitStart()
	local player = Players.LocalPlayer
	local feel = CombatConfig.StaggerFeel
	local max = math.max(GameConfig.Stagger.Max, 1)

	local blur = Instance.new("BlurEffect")
	blur.Name = "HT_StaggerBlur"
	blur.Size = 0
	blur.Enabled = false
	blur.Parent = Lighting

	local shown = 0
	-- After the camera has been placed for this frame, so the shake sits on top of it and never builds up.
	RunService:BindToRenderStep(
		STEP_NAME,
		Enum.RenderPriority.Camera.Value + 1,
		function(dt: number)
			local character = player.Character
			local stagger = if character
				then (character:GetAttribute("HT_Stagger") or 0) :: number
				else 0
			local want = math.clamp((stagger / max - feel.From) / (1 - feel.From), 0, 1)
			shown += (want - shown) * math.min(EASE * dt, 1)
			if shown < 0.005 then
				shown = 0
				blur.Enabled = false
				return
			end
			blur.Enabled = true
			blur.Size = feel.BlurMax * shown
			local camera = workspace.CurrentCamera
			if
				camera
				and not HudMotion.reduced()
				and Knit.GetController("MenuController"):GetSetting("shake") ~= false
			then
				-- Sideways and up only. Turning the camera here moved the player's real aim: the stock camera reads the
				-- way it looks back next frame, so every turn stuck and the view wandered off.
				local t = os.clock() * feel.ShakeHz
				local size = feel.ShakeStuds * shown
				camera.CFrame *= CFrame.new(
					math.noise(t, 0.3) * 2 * size,
					math.noise(0.7, t) * 2 * size,
					0
				)
			end
		end
	)
end

return StaggerFeelController
