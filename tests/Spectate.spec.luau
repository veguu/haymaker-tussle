--!strict
-- Check which fighter stays in view as the roster changes and how facing sets the camera.
local GameConfig = require("../src/shared/Config/GameConfig")
local Spectate = require("../src/shared/Core/Spectate")

local CAM = GameConfig.Lobby.Spectate

return {
	["standing still or stepping several laps wraps from the fighter being watched"] = function()
		local names = { "Ana", "Bo", "Cy" }
		assert(Spectate.pick(names, "Bo", 0) == "Bo")
		assert(Spectate.pick(names, "Bo", 2 * #names + 1) == "Cy")
		assert(Spectate.pick(names, "Bo", -2 * #names - 1) == "Ana")
		assert(Spectate.pick(names, nil, -1) == "Ana")
		assert(Spectate.pick({ "Cy" }, "Cy", -1) == "Cy")
	end,

	["losing a fighter before the first slot starts at the first survivor"] = function()
		local names = { "Ana", "Bo", "Cy" }
		assert(Spectate.afterLoss(names, 0) == "Ana")
		assert(Spectate.afterLoss(names, -1) == "Ana")
		assert(Spectate.afterLoss(names, 2 * #names + 2) == "Bo")
	end,

	["without a watched fighter the status follows the round and the remaining roster"] = function()
		assert(Spectate.status("pov", "Starting", nil, 1) == "my view")
		assert(Spectate.status("pov", "Starting", nil, 0) == "no active match")
		assert(Spectate.status("pov", nil, nil, 1) == "no active match")
		assert(Spectate.status("mine", "Starting", "Ana", 1) == "my view")
	end,

	["diagonal facing sets camera and look distances independently of its length"] = function()
		local x, y, z = -11, 7, 13
		local px, py, pz, lx, ly, lz = Spectate.camera(CAM, x, y, z, -3, 4)
		assert(math.abs(px - (x + 0.6 * CAM.Back)) < 1e-6)
		assert(math.abs(pz - (z - 0.8 * CAM.Back)) < 1e-6)
		assert(math.abs(lx - (x - 0.6 * CAM.LookAhead)) < 1e-6)
		assert(math.abs(lz - (z + 0.8 * CAM.LookAhead)) < 1e-6)
		assert(py == y + CAM.Up and ly == y + 1.5)
	end,

	["a tiny facing uses the default direction until it reaches the camera cutoff"] = function()
		for _, face in { 0.0009, 0.001, 0.0011 } do
			local px, _, pz, lx, _, lz = Spectate.camera(CAM, 0, 0, 0, face, 0)
			if face < 0.001 then
				assert(px == 0 and pz == CAM.Back and lx == 0 and lz == -CAM.LookAhead)
			else
				assert(px == -CAM.Back and pz == 0 and lx == CAM.LookAhead and lz == 0)
			end
		end
	end,
}
