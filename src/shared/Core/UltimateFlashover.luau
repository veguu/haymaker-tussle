--!strict
-- UltimateFlashover - the Inferno's ultimate, as a timeline for Core/Ultimates (its axes and types are explained there).
--
-- ONE PUNCH. An open hand driven flat into the middle of the chest and held there while the fire works: a gold ring, a
-- blue second ignition, then white. The reference is Benimaru's finisher (Fire Force, Ux5899n3pek 2:13.5-2:18.5). The
-- owner on the first version, a combo of four hits over 4.3 s (2026-12-02): "i want the finisher to be very fast but
-- this one has a multi hit combo. i just want a finishing move thats all".
--
--   0.00 he stands lit; seen past the victim's shoulder                                      light
--   0.30 he vanishes                                                                         dash
--   0.68 he reappears already throwing: a close insert on the empty chest
--   0.78 the hand lands in the chest; the press, along his forearm                           hit
--   1.63 the blue builds; 1.68 it goes off, square on from the side                          heat, boom
--   1.98 he throws them, seen from behind him; 2.38 the wide shot                            throw
--   2.93 the flight, 1.3 s, then the dip                                                     launch
--
-- The bodies' poses are two whole-body clips on this clock: InfUlt (Blender, animations/flashover) and InfUltHit.

-- Roblox's own Vector3 in the game; Lune's copy of it when the tests run outside it.
local Vector3: any = Vector3
if Vector3 == nil then
	local outside = "@lune/roblox"
	Vector3 = (require :: any)(outside).Vector3
end
local V = Vector3.new

-- Re-staged 2026-12-11 to the attacker clip InfUlt v3 (design/kits/flashover_attacker_plan_v3.md, section 3): he
-- vanishes at GO, reappears already throwing, and his open hand lands flat in the middle of the chest at HIT, held there
-- through the press until the blue goes off (BOOM) and he throws (THROW). Frames are the clip's, at 60 a second.
local DASH = 18 / 60 -- GO: he vanishes
local APPEAR = 41 / 60 -- he reappears, the drive under way
local HIT = 47 / 60
local HEAT = 98 / 60 -- the blue builds into the second ignition
local BOOM = 101 / 60
local THROW = 119 / 60
local WIDE = 143 / 60 -- shot 5
local THROWN = 176 / 60 -- the cinematic ends; the flight is followed for FlightSeconds
local ATTACKER_FREE = 254 / 60 -- the end of InfUlt (the cinematic plus the 1.3 s flight hold)
-- Root to root with the fingertip on the sternum of an upright target: the tip lands 2.485 ahead of his root, the
-- chest face 0.03 beyond it, the torso half a stud deep (plan v3 section 3). InfUltHit must keep the chest upright
-- through 47-119, or this must be measured again from it.
local GAP = 3.015
local PUSH = 0.12 -- the target gives this much as the hand lands (47-52), then holds

return {
	name = "Flashover",
	-- hidden from GO to the reappearance on every screen (the controller does it, not an effect)
	vanish = { from = DASH, to = APPEAR },
	-- thrown upright and flies upright: no somersault in the flight ("why is he rolling", 2026-12-11)
	flightTurn = 0,
	cinematic = THROWN,
	attackerFree = ATTACKER_FREE,
	grade = { tint = { 255, 246, 236 }, saturation = 0.1, contrast = 0.14, brightness = 0 },
	hit = HIT,
	boom = BOOM,
	keys = {
		{ t = 0, target = V(0, 0, 0) },
		{ t = DASH, target = V(0, 0, 0) },
		-- hidden from GO, he is at his mark when he reappears, and his root does not move again: the weight shifts and
		-- the step are in the clip, on planted feet (a root drift under planted feet is a foot slide)
		{ t = APPEAR, attacker = V(0, 0, GAP), target = V(0, 0, 0), ease = "launch" },
		{ t = HIT, attacker = V(0, 0, GAP), target = V(0, 0, 0) },
		{ t = 52 / 60, attacker = V(0, 0, GAP), target = V(0, 0, -PUSH), ease = "out" },
		{ t = THROW, attacker = V(0, 0, GAP), target = V(0, 0, -PUSH) },
		-- off the hand, then gone
		{ t = THROW + 0.05, attacker = V(0, 0, GAP), target = V(0, 0.4, -2.6), ease = "out" },
		{ t = THROW + 0.3, attacker = V(0, 0, GAP), target = V(0, 0.7, -3.6) },
		{
			t = THROWN,
			attacker = V(0, 0, GAP),
			target = V(0, 4.2, -13),
			-- upright: no tumble (the owner, 2026-12-11: "why is he rolling")
			ease = "throw",
		},
	},
	shots = {
		-- past the victim's shoulder; the camera never moves, he does
		{
			t = 0,
			cam = V(3.6, 0.5, -4.4),
			look = V(0, 0.1, 0),
			lookRel = "attacker",
			fov = 30,
			insert = true,
			cut = true,
		},
		{
			t = DASH,
			cam = V(3.6, 0.5, -4.4),
			look = V(0, 0.1, 0),
			lookRel = "attacker",
			fov = 28,
			insert = true,
		},
		{
			t = APPEAR - 0.01,
			cam = V(3.6, 0.5, -4.4),
			look = V(0, 0, -1),
			lookRel = "attacker",
			fov = 56,
			insert = true,
			ease = "in",
		},
		-- the reappearance: past the victim's shoulder onto him, already throwing (refilm 2026-12-11: the plan's close
		-- insert on the chest showed only a tilted torso)
		{
			t = APPEAR,
			cam = V(-1.6, 1.2, -4.6),
			look = V(0, 0.6, -0.5),
			fov = 50,
			rel = "attacker",
			insert = true,
			cut = true,
		},
		-- the press: from his right side at chest height, the arm whole from shoulder to the hand on the chest (refilm
		-- 2026-12-11: the plan's camera behind his shoulder showed mostly his back)
		{
			t = HIT,
			cam = V(4.2, 0.7, 0.3),
			look = V(0, 0.3, -1.5),
			fov = 42,
			rel = "attacker",
			cut = true,
		},
		{
			t = BOOM - 0.01,
			cam = V(4.2, 0.7, 0.3),
			look = V(0, 0.3, -1.5),
			fov = 42,
			rel = "attacker",
		},
		-- the boom: square on, further back, two clear shapes
		{
			t = BOOM,
			cam = V(11, -0.6, 0),
			look = V(0, 0.3, 0),
			fov = 46,
			rel = "pair",
			cut = true,
		},
		{
			t = THROW,
			cam = V(11, -0.6, 0),
			look = V(0, 0.5, -0.2),
			fov = 48,
			rel = "pair",
			ease = "smooth",
		},
		-- the throw: low behind his right side, in line with it
		{
			t = THROW + 0.01,
			cam = V(5.4, -1.4, 6.6),
			look = V(0.6, 1, -6),
			fov = 62,
			rel = "attacker",
			cut = true,
		},
		{
			t = WIDE,
			cam = V(5.6, -1.5, 7.2),
			look = V(0.4, 3, -10),
			fov = 68,
			rel = "attacker",
			ease = "smooth",
		},
		{
			t = THROWN,
			cam = V(5.6, -1.5, 7.2),
			look = V(0.4, 3, -10),
			fov = 68,
			rel = "attacker",
			ease = "smooth",
		},
	},
	flightFov = 92,
	cues = {
		{ t = 0, name = "light" },
		{ t = DASH, name = "dash" },
		{ t = HIT, name = "hit" },
		{ t = HEAT, name = "heat" },
		{ t = BOOM, name = "boom" },
		{ t = THROW, name = "throw" },
		{ t = THROWN, name = "launch" },
	},
	kicks = {},
	jolts = {
		{ t = HIT, studs = 0.7, x = 1, y = 0.15, seconds = 0.2 },
		{ t = BOOM, studs = 0.6, x = 1, y = 0.4, seconds = 0.2 },
		{ t = THROW + 0.01, studs = 1.1, x = 0.4, y = 1, seconds = 0.26 },
	},
	holds = {},
	-- the whole-body clips do everything: no swings, no flinches
	swings = {},
	blows = {},
	clips = { { t = 0, name = "InfUlt" } },
	targetClips = { { t = 0, name = "InfUltHit" } },
} :: any
