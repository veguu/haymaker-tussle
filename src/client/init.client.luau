--!strict
-- Haymaker Tussle - client entry point.
-- Boots Knit (Controllers). Keep this file to the boot only; logic lives in Controllers.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)

-- The combat rework's numbers go over the generated GameConfig before any controller reads it.
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
CombatConfig.applyOverrides(require(ReplicatedStorage.Shared.Config.GameConfig) :: any)

Knit.AddControllers(script.Controllers)

Knit.Start()
	:andThen(function()
		-- BUILD STAMP - see the note in the server boot.
		print("[Haymaker Tussle] Client started - BUILD kits-8h+lobby-4+ui-19d")
	end)
	:catch(warn)
