--!strict
-- KitWeapons - what a kit wears on its hands (Client/Controllers/WeaponController). Looks only: reach, hitboxes and
-- every hit stay with the server's rules.
--
-- The models are made in Blender (design/kits/boxer_gloves.py), uploaded as group-owned models and kept in the place
-- under ReplicatedStorage.HT_KitModels (not in Rojo's tree). A kit whose model is missing simply wears nothing.
--   BoxerGlove 119572296963640 (group 2970443)
--   BeastClaws 70422630812641 (group 2970443; design/kits/beast_claws.py: a knuckle block, three blades out of its knuckle edge)
-- (The sword, axe and bow kits were taken out on 2026-12-02: their models and code are in the project's history.)

return {
	Folder = "HT_KitModels",

	Kits = {
		Boxer = {
			Pieces = {
				-- ArmEnd: where the arm's end face sits in the glove model (boxer_glove.json).
				{ Model = "BoxerGlove", Arm = "Left Arm", ArmEnd = 0.16 },
				{ Model = "BoxerGlove", Arm = "Right Arm", ArmEnd = 0.16 },
			},
		},
		Beast = {
			Pieces = {
				-- ArmEnd: the arm's end face is 1.9 studs up the claw model (beast_claws.json); the claws come out past it.
				{ Model = "BeastClaws", Arm = "Left Arm", ArmEnd = 1.9 },
				{ Model = "BeastClaws", Arm = "Right Arm", ArmEnd = 1.9 },
			},
		},
	},
}
