--!strict
-- KitWeapons - which models each kit wears and where they sit on the R6 arm (Client/Controllers/WeaponController).
-- Looks only: reach, hitboxes and every hit stay with the server's rules.
--
-- THE MODELS are made in Blender (design/kits/weapons.py, boxer_gloves.py), uploaded as group-owned models and
-- kept in the place under ReplicatedStorage.HT_KitModels (not in Rojo's tree). A kit whose model is missing
-- simply wears nothing.
--   GreataxeAxe 116221125896281, SamuraiKatana 126311500993359, ArcherBow 133603162768634,
--   ArcherBowDrawn 76950971629291, ArcherArrow 78311602958463, BoxerGlove 119572296963640 (group 2970443)
--
-- EVERY NUMBER HERE IS IN THE MODEL'S OWN BLENDER STUDS (x across, y toward the archer / away from the cutting
-- edge, z up the weapon from its bottom), exactly as the builders print them, so a rebuilt model only needs its
-- printed numbers copied in. WeaponController turns them into the arm's space the same way the Blender check
-- renders do (animations/hand/punch_clip.py add_weapon): the weapon's length runs along the arm's own front, its
-- cutting edge down, with `Grip` in the hand.

return {
	Folder = "HT_KitModels",
	Hand = 0.3, -- the hand's point, studs up from the arm's end

	Kits = {
		Boxer = {
			Pieces = {
				-- ArmEnd: where the arm's end face sits in the glove model (boxer_glove.json).
				{ Model = "BoxerGlove", Arm = "Left Arm", ArmEnd = 0.16 },
				{ Model = "BoxerGlove", Arm = "Right Arm", ArmEnd = 0.16 },
			},
		},
		Samurai = {
			Pieces = {
				{ Model = "SamuraiKatana", Arm = "Right Arm", Grip = { 0, -0.022, 0.76 } },
			},
		},
		Greataxe = {
			Pieces = {
				{ Model = "GreataxeAxe", Arm = "Right Arm", Grip = { 0, 0, 1.7 } },
			},
		},
		Archer = {
			Bow = true, -- the bow below, in the left hand
		},
	},

	-- The Archer's bow is two models, because one rigid mesh cannot flex: at rest, and at full draw. Both sit
	-- with their grip at the same place; the game shows one or the other.
	Bow = {
		Rest = "ArcherBow",
		Drawn = "ArcherBowDrawn",
		Arrow = "ArcherArrow",
		Arm = "Left Arm",
		Beside = 0.58, -- the bow is held BESIDE the block fist (arm's +X: toward the body), so the arrow clears the arm
		RestGrip = { 0, -0.277, 2.381 }, -- printed by weapons.py bow
		DrawnGrip = { 0, -0.979, 2.209 }, -- printed by weapons.py bow_drawn
		RestString = 0.636, -- grip to the string at rest
		Draw = 2.057, -- grip to the string's hand point at full draw (weapons.GRIP_TO_STRING_HAND)
		ArrowAxis = { 0, -0.0382 }, -- the shaft's axis in the arrow model (printed by weapons.py arrow)
		ArrowPass = -0.135, -- the shaft passes the grip this far to the side (model x): the bow's outer side
		SwapAt = 0.5, -- the drawn model shows once this share of the pull is done

		-- Each bow clip's two moments, in the clip's own seconds (animations/hand/bow_shots.py, (frame - 1) / 60).
		Clips = {
			BowShot = { Nock = 0.0667, Drawn = 0.1167 },
			BowShotFull = { Nock = 0.1, Drawn = 0.2167 },
			BowRain = { Nock = 0.0667, Drawn = 0.1167 }, -- T: the snap shot tipped down
		},
		CrossGrace = 0.06, -- a clip first seen this far past its draw still looses (a swing faster than a frame)

		-- The flight arrow. R (PowerArrow) and T (ArrowRain) take their speed, drop and range from
		-- CombatConfig.Specials, so the arrow on screen is the server's arrow. An ordinary shot has no arrow in
		-- the rules (it is a punch at bow's length), so its arrow is a short straight one.
		TapRange = 30,
		StuckSeconds = 0.12, -- an arrow that hit something stays this long
		RainSpread = 2.6, -- how far from under the archer the rain's arrows start, studs
	},
}
