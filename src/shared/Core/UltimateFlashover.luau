--!strict
-- UltimateFlashover - the Inferno's ultimate, as a timeline for Core/Ultimates (its axes and types are explained there).
--
-- ONE PUNCH. A burning fist buried in the chest, it heats up, it goes off, they are gone. The order is Benimaru's Crimson
-- Moon (tTUEM9KdxfQ 3.75-8.4 s). The owner on the first version, a combo of four hits over 4.3 s (2026-12-02): "i want the
-- finisher to be very fast but this one has a multi hit combo. i just want a finishing move thats all".
-- 3.15 s from the press to the ring-out: 1.85 here and 1.3 of flight.
--
--   0.00 the fist lights; he is seen past the victim's shoulder, then comes at the lens     light, dash
--   0.52 the punch, and its hold: one shot from the side, both bodies whole                 hit
--   0.82 it heats up, white-blue                                                            heat
--   1.07 the boom: white, both black, for a quarter of a second                             boom
--   1.32 the throw, seen from behind him                                                    throw
--
-- The bodies' poses are two whole-body clips on this clock (design/kits/pose_kit_styles.luau, ULTS).

-- Roblox's own Vector3 in the game; Lune's copy of it when the tests run outside it.
local Vector3: any = Vector3
if Vector3 == nil then
	local outside = "@lune/roblox"
	Vector3 = (require :: any)(outside).Vector3
end
local V = Vector3.new

local DASH = 0.3
local HIT = 31 / 60
local HEAT = 0.82
local BOOM = 64 / 60
local THROW = BOOM + 0.25
local THROWN = 1.85
local GAP = 4.05 -- root to root with the fist in the middle of the chest (lune/flashover_gap)

return {
	name = "Flashover",
	cinematic = THROWN,
	attackerFree = THROWN + 0.05,
	grade = { tint = { 255, 246, 236 }, saturation = 0.1, contrast = 0.14, brightness = 0 },
	hit = HIT,
	boom = BOOM,
	keys = {
		{ t = 0, target = V(0, 0, 0) },
		{ t = DASH, target = V(0, 0, 0) },
		{ t = HIT, attacker = V(0, 0, GAP), target = V(0, 0, 0), ease = "launch" },
		-- the fist pushes them back a little and goes with them
		{
			t = HIT + 0.08,
			attacker = V(0, 0, GAP - 0.35),
			target = V(0, 0, -0.35),
			ease = "out",
		},
		{ t = BOOM, attacker = V(0, 0, GAP - 0.5), target = V(0, 0, -0.5) },
		-- off the fist, slowly while the world is white, then gone
		{ t = BOOM + 0.05, attacker = V(0, 0, GAP - 0.9), target = V(0, 0.4, -2.6), ease = "out" },
		{ t = THROW, attacker = V(0, 0, GAP - 1), target = V(0, 0.7, -3.6) },
		{
			t = THROWN,
			attacker = V(0, 0, GAP - 1),
			target = V(0, 4.2, -13),
			targetTilt = V(40, 0, 10),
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
			t = HIT - 0.01,
			cam = V(3.6, 0.5, -4.4),
			look = V(0, 0, -1),
			lookRel = "attacker",
			fov = 56,
			insert = true,
			ease = "in",
		},
		-- the punch: from the side, both whole, pushing in a little until it goes off
		{
			t = HIT,
			cam = V(7.6, 0.4, 1.9),
			look = V(0, 0.15, -0.3),
			fov = 50,
			rel = "pair",
			cut = true,
		},
		{
			t = BOOM - 0.01,
			cam = V(6.9, 0.3, 1.8),
			look = V(0, 0.15, -0.3),
			fov = 49,
			rel = "pair",
			ease = "smooth",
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
