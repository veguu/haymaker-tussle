--!strict
-- M1Boxer - the Boxer's M1 effects (design/kits/m1_vfx_blueprint_v1.md section 5). The starter: modest and well made,
-- clearly plainer than the three weapon kits. A glint and a crack of air on the swing (never a burst: a miss must look
-- like a miss), a compact warm spark on contact. Swing sizes are in studs (the palm is the unit), hit sizes in the
-- victim's torso heights. Library textures only (Config/VfxLibrary).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

-- THE HIT (second version, 2026-12-03). The first was a few glowing layers that came out as one white ball; a flat
-- comic burst tried in its place was turned down ("solid colors and no transparency, no glow, no sparks"). This one is
-- built the way the practice impact was (study/masterclass/tools/fx_impact.py, beats 4 and 5, after the Jaxelos hit):
-- ONE set of drawings laid down in white, orange, gold and black, spikes thrown out and stopped, specks that hang, and
-- see-through smoke left behind. Sized for a basic punch: about a torso across.
local C = Color3.fromRGB

-- size from a to b, most of the way early (the pros' soft curve), with a spread so no two are alike
local function soft(a: number, b: number, spread: number): { { number } }
	local d = b - a
	return {
		{ 0, a, spread },
		{ 0.2, a + 0.55 * d, spread },
		{ 0.5, a + 0.88 * d, spread },
		{ 1, b, spread },
	}
end
local DROP = { { 0, 0 }, { 0.85, 0 }, { 1, 1 } } -- solid, then gone: a burst does not fade

local hit: { any } = {
	{
		name = "flash",
		tex = Lib.MxGlow,
		at = "torso",
		size = { { 0, 0.5 }, { 1, 1.05 } },
		life = { 0.06 },
		count = 1,
		colour = "hot",
		bright = 3,
		emit = 1,
		z = 1.9,
		transp = { { 0, 0 }, { 0.4, 0.3 }, { 1, 1 } },
		world = true,
	},
}

-- each drawing in four tones: a small white heart in front, orange, gold, and black copies between them
local BURSTS = {
	{ tex = Lib.MxBurstA, life = { 0.1, 0.16 }, k = 1 },
	{ tex = Lib.MxBurstB, life = { 0.1, 0.15 }, k = 0.93 },
	{ tex = Lib.MxBurstC, life = { 0.08 }, k = 0.87 },
}
local TONES = {
	{ colour = "white", bright = 6, emit = 1, z = 2, k = 0.42, count = 1 },
	{ colour = "orange", bright = 7, emit = 1, z = 1, k = 1, count = 2 },
	{ colour = "gold", bright = 6, emit = 1, z = 1.1, k = 0.9, count = 1 },
	{ colour = "black", bright = 0, emit = 0, z = 1.5, k = 0.95, count = 2 },
}
for index, burst in BURSTS do
	for _, tone in TONES do
		local k = tone.k * burst.k
		table.insert(hit, {
			name = `burst {index} {tone.colour}`,
			tex = burst.tex,
			at = "torso",
			orient = "flat",
			size = soft(0.3 * k, 1.08 * k, 0.2 * k),
			life = burst.life,
			count = tone.count,
			colour = tone.colour,
			bright = tone.bright,
			emit = tone.emit,
			z = tone.z,
			rot = { -360, 360 },
			spread = { 180, 180 },
			transp = DROP,
			world = true,
			hot = tone.bright >= 5,
		})
	end
end

-- thrown fast and stopped by drag: the speed is kept from the big original, so it bursts and does not drift
local function thrown(
	name: string,
	colour: string,
	bright: number,
	count: number,
	finisher: boolean?
): any
	return {
		name = name,
		tex = Lib.MxSpikes,
		at = "torso",
		orient = "along",
		size = { { 0, 0.34, 0.08 }, { 1, 0.34, 0.08 } },
		life = { 0.12, 0.36 },
		count = count,
		colour = colour,
		bright = bright,
		emit = if bright == 0 then 0 else 1,
		speed = { 4, 22 },
		drag = 13,
		spread = { 180, 180 },
		squash = { { 0, 0.6 }, { 1, 0.6 } },
		z = 1.2,
		world = true,
		finisher = finisher,
	}
end
table.insert(hit, thrown("spikes orange", "orange", 4, 3))
table.insert(hit, thrown("spikes gold", "gold", 3, 2))
table.insert(hit, thrown("spikes black", "black", 0, 2))

local function specks(
	name: string,
	colour: string,
	bright: number,
	count: number,
	finisher: boolean?
): any
	return {
		name = name,
		tex = Lib.MxSpeck,
		at = "torso",
		size = { { 0, 0.42, 0.06 }, { 0.6, 0.38, 0.06 }, { 1, 0 } },
		life = { 0.3, 0.46 },
		count = count,
		colour = colour,
		bright = bright,
		emit = if bright == 0 then 0 else 1,
		speed = { 3, 20 },
		drag = 11,
		spread = { 90, 90 },
		rot = { -360, 360 },
		spin = { -250, 250 },
		accel = Vector3.new(0, -1, 0),
		z = 1,
		delay = 0.03,
		world = true,
		finisher = finisher,
	}
end
table.insert(hit, specks("specks orange", "orange", 10, 5))
table.insert(hit, specks("specks gold", "gold", 10, 5))
table.insert(hit, specks("specks black", "black", 0, 2))

for index, tex in { Lib.MxSmokeRollA, Lib.MxSmokeRollB } do
	table.insert(hit, {
		name = `smoke {index}`,
		tex = tex,
		at = "torso",
		size = soft(0.12, 0.6, 0.12),
		life = { 0.35, 0.46 },
		count = 2,
		colour = "smoke",
		over = { C(142, 90, 60), C(60, 32, 16) },
		bright = 0.8,
		emit = 0.3,
		speed = { 1.5, 9 },
		drag = 6,
		spread = { 80, 80 },
		rot = { -360, 360 },
		spin = { -20, 20 },
		transp = { { 0, 0.35 }, { 0.6, 0.5 }, { 1, 1 } },
		z = 0.4,
		delay = 0.03,
		world = true,
	})
end

-- the finisher, dash and charged punch: more thrown out
table.insert(hit, thrown("more spikes", "orange", 4, 3, true))
table.insert(hit, specks("more specks", "gold", 10, 5, true))

return {
	unitSwing = "palm",
	-- lifted so the attacker's own camera sees the hit over their glove (Fx/M1/M1Play)
	hitLift = 0.3,
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 244, 214), -- cream
		light = Color3.fromRGB(255, 214, 140), -- pale gold
		mid = Color3.fromRGB(240, 160, 70), -- amber
		deep = Color3.fromRGB(120, 70, 30),
		dark = Color3.fromRGB(40, 26, 18), -- deep brown
		-- the hit's four tones and its smoke
		orange = C(255, 96, 0),
		gold = C(255, 190, 30),
		black = C(0, 0, 0),
		smoke = C(142, 90, 60),
	},

	-- From the swing's start to its strike, on the punching hand.
	windup = {
		{
			name = "fist glint",
			tex = Lib.SparkleBold,
			at = "hand",
			size = { { 0, 0.35 }, { 0.8, 0.45 }, { 1, 0 } },
			life = { 0.14 },
			count = 1,
			colour = "hot",
			bright = 6,
			z = 1,
			spin = { 90, 140 },
			rot = { 0, 90 },
		},
	},

	-- At the strike, in the body's space where the fist reached.
	swing = {
		{
			-- camera-facing, so the swing reads from any angle; one point of light, never a burst (a miss stays a miss)
			name = "strike glint",
			tex = Lib.LensGlint,
			at = "fist",
			size = { { 0, 0.55 }, { 1, 0 } },
			life = { 0.07 },
			count = 1,
			colour = "hot",
			bright = 8,
			z = 0.8,
			hot = true,
		},
		{
			name = "air-crack streaks",
			tex = Lib.LibLight,
			at = "fist",
			orient = "along",
			size = { { 0, 0.35 }, { 1, 0 } },
			life = { 0.12 },
			count = 3,
			colour = "mid",
			bright = 4,
			speed = { 8, 12 },
			drag = 12,
			spread = { 6, 6 },
			squash = { { 0, -1.5 }, { 1, -1 } },
			z = 0.6,
			emit = 0.5,
		},
		{
			name = "pressure ring",
			tex = Lib.LibWindC,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.4 }, { 0.3, 0.95 }, { 1, 1.2 } },
			life = { 0.18 },
			count = 1,
			colour = "mid",
			bright = 2.5,
			transp = { { 0, 0.25 }, { 0.4, 0.25 }, { 1, 1 } },
			z = 0.5,
			emit = 0.2,
		},
		{
			name = "wind halo",
			tex = Lib.LibWindTorn,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.5 }, { 0.3, 1.0 }, { 1, 1.25 } },
			life = { 0.22 },
			count = 1,
			colour = "light",
			bright = 1.5,
			emit = 0.2,
			transp = { { 0, 0.55 }, { 0.4, 0.55 }, { 1, 1 } },
			delay = 0.02,
			z = 0.4,
		},
		-- the finisher, dash and charged punch: one notch up
		{
			name = "extra streaks",
			tex = Lib.LibLight,
			at = "fist",
			orient = "along",
			size = { { 0, 0.4 }, { 1, 0 } },
			life = { 0.14 },
			count = 2,
			colour = "mid",
			bright = 6,
			speed = { 10, 14 },
			drag = 12,
			spread = { 10, 10 },
			squash = { { 0, -2 }, { 1, -1.2 } },
			z = 0.6,
			finisher = true,
			hot = true,
			emit = 0.5,
		},
		{
			name = "air burst",
			tex = Lib.SmokePuffRing,
			at = "ahead",
			size = 0.8,
			life = { 0.3 },
			count = 1,
			colour = "light",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.15 }, { 0.5, 0.15 }, { 1, 1 } },
			z = 0.3,
			finisher = true,
		},
	},

	-- At the contact, turned along the hit. Sizes x the torso height (R6: 2 studs). Built above.
	hit = hit,
}
