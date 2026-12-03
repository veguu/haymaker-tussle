--!strict
-- What kits wear on their hands (Config/KitWeapons).
local KitWeapons = require("../src/shared/Config/KitWeapons")

return {
	["every kit names pieces for an arm the R6 body has"] = function()
		for kit, entry in KitWeapons.Kits :: any do
			for _, piece in entry.Pieces or {} do
				assert(piece.Arm == "Left Arm" or piece.Arm == "Right Arm", kit)
				assert(type(piece.Model) == "string" and type(piece.ArmEnd) == "number", kit)
			end
		end
	end,
}
