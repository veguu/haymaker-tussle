--!strict
-- Haymaker Tussle - server entry point.
-- Boots Knit (Services). Keep this file to the boot only; logic lives in Services.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)

-- The combat rework's numbers go over the generated GameConfig before any service reads it.
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
CombatConfig.applyOverrides(require(ReplicatedStorage.Shared.Config.GameConfig) :: any)

Knit.AddServices(script.Services)

Knit.Start()
	:andThen(function()
		-- BUILD STAMP. If this exact line is not in Output on Play, Studio is NOT
		-- running the code on disk. Check the Rojo plugin is actually CONNECTED
		-- and syncing before debugging anything else - an established connection
		-- is not the same as an accepted one.
		print(
			"[Haymaker Tussle] Server started - BUILD cam-1+ice-17+jab-3+keys-1+kits-8t+melt-1+puff-1+village-4+ui-20e+rework-55"
		)
	end)
	:catch(warn)
