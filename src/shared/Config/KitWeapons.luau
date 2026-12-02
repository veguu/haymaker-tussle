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
				-- Animated: the clips move the katana in the hand (a Motor6D, not a weld), so the blade can run on
				-- from the arms' line. Its poses are exported with the clips (animations/export_hand_clips.py).
				{
					Model = "SamuraiKatana",
					Arm = "Right Arm",
					Grip = { 0, -0.022, 0.76 },
					Animated = true,
				},
			},
		},
		Greataxe = {
			Pieces = {
				-- Animated too since the v2 clips (animations/hand/axe_v2.py, 2026-12-01): two-handed swings turn the axe
				-- in the hand. A clip that does not pose it (the block) leaves it where the weld would hold it.
				{ Model = "GreataxeAxe", Arm = "Right Arm", Grip = { 0, 0, 1.7 }, Animated = true },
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

		-- Each bow clip's two moments, in the clip's own seconds (animations/hand/bow_v2.py prints them, as
		-- (frame - 1) / 60; v2, 2026-12-02: every release at or before the game's windup).
		-- Nock: the arrow shows on the string. Drawn: the last frame at full draw (it leaves on the next).
		-- Renock to Away: a quick shot ends with the next arrow back on the string, held until it goes home.
		-- The chain's later shots start from that re-nock, so their arrow is on the string from their first frame.
		Clips = {
			BowShot = { Nock = 0.0333, Drawn = 0.0833, Renock = 0.2333, Away = 0.6167 },
			BowShot2 = { Nock = 0, Drawn = 0.0833, Renock = 0.2333, Away = 0.6167 },
			BowShot3 = { Nock = 0, Drawn = 0.0833, Renock = 0.2333, Away = 0.6167 },
			BowShotFull = { Nock = 0, Drawn = 0.1833 },
			-- T: one beat a play (4 beats 0.12 s apart); drawn before the clip starts, so its Nock is negative
			BowRain = { Nock = -0.1, Drawn = 0.0167 },
			-- Follow: the arrow flies the way it leaves the string (its pitch), not level (WeaponController).
			BowSlam = { Nock = 0.0333, Drawn = 0.1167, Follow = true }, -- the slam: one arrow steeply down ahead
			BowRise = { Nock = 0.0333, Drawn = 0.1333, Follow = true }, -- M1 then Space: canted up on the legs' drive
		},
		CrossGrace = 0.06, -- a clip first seen this far past its draw still looses (a swing faster than a frame)
		NockGrace = 0.15, -- the re-nocked arrow stays this long after its clip stops: the next shot takes it over

		-- The flight arrow. R (PowerArrow) and T (ArrowRain) take their speed, drop and range from
		-- CombatConfig.Specials, so the arrow on screen is the server's arrow. An ordinary shot's arrow flies
		-- level the way the body faces and stops where its hit does (GameConfig.Punch.Range x the class's Reach).
		StuckSeconds = 0.12, -- an arrow that hit something stays this long
		RainSpread = 2.6, -- how far from under the archer the rain's arrows start, studs
	},
}
