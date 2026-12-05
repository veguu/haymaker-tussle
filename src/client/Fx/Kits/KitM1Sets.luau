--!strict
-- KitM1Sets - the remade elemental kits' M1 effects (design/kits/elemental_kits_blueprint_v1.md, each kit's "M1
-- effects"). The same shape as Fx/M1/M1Boxer (a fist kit: unitSwing "palm"; swing sizes in studs, hit sizes in the
-- victim's torso heights), played by Fx/M1/M1Play for whoever wears the kit, on the boxer's clips today and on the
-- kit's own clips once they exist. Each kit is the shared skeleton (a windup tell, a strike glint, the kit's swing
-- body, a hit flash, star, body burst, its dark twin, sparks and smoke: the "ink + body + thin core + accent" rule of
-- the vault's field note "Ability Kits That Feel the Same") dressed in its own textures and palette, plus the layers
-- only that element has. Textures: Config/VfxLibrary only (the studied library and VFX Studio's).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

type Spec = {
	palette: { [string]: Color3 },
	glint: any, -- the windup tell on the fist
	swingBody: any, -- the element leaving the fist at the strike
	swingSquash: number?, -- negative: drawn long along the punch
	swingSpeed: { number },
	swingCount: number,
	hitBody: any, -- the element's burst on the torso
	hitBodySize: number,
	chunk: any, -- the solid-looking pop
	sparks: any,
	sparkCount: number,
	smoke: any,
	ring: any,
	extraSwing: { any }?,
	extraHit: { any }?,
}

local function build(spec: Spec): any
	local swing: { any } = {
		{
			name = "strike glint",
			tex = Lib.LensGlint,
			at = "fist",
			size = { { 0, 0.6 }, { 1, 0 } },
			life = { 0.07 },
			count = 1,
			colour = "hot",
			bright = 8,
			z = 0.8,
			hot = true,
		},
		{
			name = "element",
			tex = spec.swingBody,
			at = "fist",
			orient = "along",
			size = { { 0, 0.55 }, { 0.4, 0.8 }, { 1, 0.2 } },
			life = { 0.16, 0.22 },
			count = spec.swingCount,
			colour = "light",
			bright = 4,
			emit = 0.6,
			speed = spec.swingSpeed,
			drag = 10,
			spread = { 8, 8 },
			squash = if spec.swingSquash
				-- a spec gives it negative for "long"; Roblox stretches along the flight for POSITIVE (measured 2026-12-03)
				then { { 0, -spec.swingSquash }, { 1, -spec.swingSquash / 2 } }
				else nil,
			z = 0.6,
		},
		{
			name = "element dark",
			tex = spec.swingBody,
			at = "fist",
			orient = "along",
			size = { { 0, 0.6 }, { 0.4, 0.85 }, { 1, 0.2 } },
			life = { 0.16, 0.22 },
			count = math.max(1, spec.swingCount // 2),
			colour = "dark",
			bright = 0,
			emit = 0,
			speed = spec.swingSpeed,
			drag = 10,
			spread = { 8, 8 },
			z = 0.3,
		},
		{
			name = "pressure ring",
			tex = spec.ring,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.4 }, { 0.3, 1.0 }, { 1, 1.3 } },
			life = { 0.2 },
			count = 1,
			colour = "mid",
			bright = 2.5,
			emit = 0.3,
			transp = { { 0, 0.2 }, { 0.4, 0.2 }, { 1, 1 } },
			z = 0.5,
		},
		{
			name = "finisher burst",
			tex = spec.hitBody,
			at = "ahead",
			size = 1.1,
			life = { 0.26 },
			count = 1,
			colour = "light",
			bright = 3,
			emit = 0.5,
			z = 0.4,
			finisher = true,
			hot = true,
		},
	}
	local hit: { any } = {
		{
			name = "contact flash",
			tex = Lib.Flare134New,
			at = "torso",
			size = 1.3,
			life = { 0.04 },
			count = 1,
			colour = "white",
			bright = 4,
			emit = 1,
			z = 1.5,
		},
		{
			name = "star",
			tex = Lib.Impact34,
			at = "torso",
			size = { { 0, 1.1 }, { 1, 0 } },
			life = { 0.1 },
			count = 1,
			colour = "hot",
			bright = 6,
			emit = 1,
			rot = { 45, 45 },
			z = 1.4,
			hot = true,
		},
		{
			name = "element burst",
			tex = spec.hitBody,
			at = "torso",
			size = spec.hitBodySize,
			life = { 0.3 },
			count = 2,
			colour = "light",
			bright = 3,
			emit = 0.6,
			rot = { 0, 360 },
			z = 1.1,
		},
		{
			name = "element burst dark",
			tex = spec.hitBody,
			at = "behind",
			size = spec.hitBodySize * 1.08,
			life = { 0.3 },
			count = 1,
			colour = "dark",
			bright = 0,
			emit = 0,
			rot = { 0, 360 },
			z = -0.2,
		},
		{
			name = "chunk",
			tex = spec.chunk,
			at = "torso",
			size = 0.9,
			life = { 0.24 },
			count = 1,
			colour = "mid",
			bright = 2,
			emit = 0.4,
			z = 1.2,
		},
		{
			name = "ring",
			tex = spec.ring,
			at = "torso",
			orient = "flat",
			size = { { 0, 0.6 }, { 0.3, 1.4 }, { 1, 1.7 } },
			life = { 0.26 },
			count = 1,
			colour = "mid",
			bright = 2,
			emit = 0.4,
			transp = { { 0, 0.1 }, { 0.5, 0.2 }, { 1, 1 } },
			z = 1,
		},
		{
			name = "sparks",
			tex = spec.sparks,
			at = "torso",
			size = { { 0, 0.24 }, { 1, 0 } },
			life = { 0.15, 0.26 },
			count = spec.sparkCount,
			colour = "hot",
			bright = 8,
			emit = 1,
			speed = { 12, 22 },
			drag = 14,
			spread = { 60, 60 },
			squash = { { 0, -1 }, { 1, -0.6 } },
			z = 1.3,
			hot = true,
		},
		-- REDO v2 (design/kits/combat_research_v1.md section 1): GPO Kamishiki's hits throw 6-10 long, very thin bright
		-- rays out of the contact point past the body, each hit at new angles; the hit spark carries the impact while the
		-- animation carries the motion. Thin against soft (the vault's craft rules): a fraction of a torso wide, two
		-- torsos long, gone in a tenth of a second.
		{
			name = "impact rays",
			orient = "along", -- drawn along their flight, so the stretch reads as a ray out of the contact
			tex = Lib.CapsuleStreak,
			at = "torso",
			size = { { 0, 0.4 }, { 1, 0.1 } },
			life = { 0.08, 0.12 },
			count = 8,
			colour = "hot",
			bright = 10,
			emit = 1,
			speed = { 50, 75 },
			drag = 22,
			spread = { 180, 180 },
			squash = { { 0, 3 }, { 1, 2.5 } }, -- POSITIVE stretches along the flight (measured in Studio 2026-12-03: -3 gave short blobs); range -3..3
			z = 1.6,
			hot = true,
		},
		{
			name = "smoke",
			tex = spec.smoke,
			at = "behind",
			size = 1.0,
			life = { 0.4 },
			count = 1,
			colour = "deep",
			bright = 0.3,
			emit = 0,
			transp = { { 0, 0.2 }, { 0.5, 0.3 }, { 1, 1 } },
			speed = { 1, 1 },
			z = -0.3,
		},
		{
			name = "finisher shockwave",
			tex = Lib.LibShockFlip,
			at = "torso",
			orient = "flat",
			size = { { 0, 1.0 }, { 1, 2.6 } },
			life = { 0.3 },
			count = 1,
			colour = "white",
			bright = 2,
			emit = 1,
			z = 0.9,
			finisher = true,
		},
	}
	for _, layer in spec.extraSwing or {} do
		table.insert(swing, layer)
	end
	for _, layer in spec.extraHit or {} do
		table.insert(hit, layer)
	end
	return {
		unitSwing = "palm",
		palette = spec.palette,
		windup = {
			{
				name = "fist glint",
				tex = spec.glint,
				at = "hand",
				size = { { 0, 0.4 }, { 0.8, 0.55 }, { 1, 0 } },
				life = { 0.14 },
				count = 1,
				colour = "hot",
				bright = 6,
				z = 1,
				spin = { 90, 160 },
				rot = { 0, 90 },
			},
		},
		swing = swing,
		hit = hit,
	}
end

local Sets = {}

-- INFERNO: flame tongue off the fist and a puff with streaks shot through it (V23); a flame burst on the torso.
Sets.Inferno = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 235, 150),
		light = Color3.fromRGB(255, 140, 40),
		mid = Color3.fromRGB(235, 60, 30),
		deep = Color3.fromRGB(110, 25, 12),
		dark = Color3.fromRGB(60, 12, 8),
		smoke = Color3.fromRGB(88, 80, 78), -- charcoal, for the smoke after a blast
	},
	glint = Lib.SparkleBold,
	swingBody = Lib.VsFlamePuffs,
	swingSpeed = { 10, 16 },
	swingCount = 3,
	hitBody = Lib.VsFlameBurst,
	hitBodySize = 1.5,
	chunk = Lib.VsPuffExplosion,
	sparks = Lib.CapsuleStreak,
	sparkCount = 8,
	smoke = Lib.SmokeInkBurst,
	ring = Lib.RingBurstTwotone,
	extraSwing = {
		{
			name = "ember streaks",
			tex = Lib.CapsuleStreak,
			at = "fist",
			orient = "along",
			size = { { 0, 0.3 }, { 1, 0 } },
			life = { 0.14 },
			count = 3,
			colour = "hot",
			bright = 6,
			emit = 1,
			speed = { 18, 26 },
			drag = 8,
			spread = { 10, 10 },
			squash = { { 0, 2 }, { 1, 1 } }, -- positive = long along the flight (measured)
			z = 0.7,
		},
	},
	extraHit = {
		{
			name = "embers",
			tex = Lib.GlowingEmbers,
			at = "torso",
			size = { { 0, 0.3 }, { 1, 0 } },
			life = { 0.3, 0.45 },
			count = 6,
			colour = "hot",
			bright = 6,
			emit = 1,
			speed = { 6, 12 },
			drag = 6,
			spread = { 80, 80 },
			accel = Vector3.new(0, 8, 0),
			z = 1.2,
		},
	},
})

-- FROST (second rebuild, 2026-12-04), from the owner's own reference alone: Frigid Rush's rush hits (`2fwT64lFtao`
-- 5.15-5.77 s; close-ups in study/refs/vfx_m1/frost/fr_hit1_zoom.jpg and fr_hit2_zoom.jpg). The first rebuild mixed in
-- Heroes Battlegrounds' Split Ice and turned the glow off so dark shards would show on the pale floor; the owner: "why
-- the colors flat and no glow? also shards going random places ... focus more on frigid rush for this".
-- WHAT A FRIGID RUSH HIT IS, frame by frame: (1) a GLOWING white star as big as the body, many thin rays of uneven
-- length, wrapped in a cyan-blue halo, at full size on the contact frame; a third of that on the next frame; a sliver
-- on the third. (2) Five to ten thin white glowing needles thrown outward, every one pointing along its own flight,
-- seen flying for six to eight frames as they shrink. (3) Two or three small glowing cyan squares that hang by the
-- contact. (4) A soft white mist left for a few frames. Everything glows; nothing is dark or flat.
-- So every layer here is additive and bright, white-hot with a cyan twin. Nothing in the wind-up of hits one to
-- three; one glowing cold hairline on the swing; a thin ring closing onto the fist before the last hit.
do
	local ALONG = { 90 }
	local HAIR = { { 0, 2.5 }, { 1, 2 } }
	local NEEDLE_LIFE = { 0.13 }
	local NEEDLE_SPEED = { 20, 24 } -- into a drag of 12: seen travelling the whole time, about two and a half studs out
	local NEEDLE_DRAG = 12
	local POP = { { 0, 1 }, { 0.3, 1 }, { 0.36, 0.42 }, { 0.66, 0.36 }, { 0.7, 0.16 }, { 1, 0.1 } } -- full, a third, a sliver
	local function scaled(curve: { { number } }, by: number): { { number } }
		local out = {}
		for i, key in curve do
			out[i] = { key[1], key[2] * by }
		end
		return out
	end
	local function needles(name: string, colour: string, count: number, extra: any?): any
		local layer: any = {
			name = name,
			tex = Lib.LibLight,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.3 }, { 0.5, 0.24 }, { 1, 0 } },
			life = NEEDLE_LIFE,
			count = count,
			colour = colour,
			bright = if colour == "white" then 6 else 4,
			emit = 1,
			speed = NEEDLE_SPEED,
			drag = NEEDLE_DRAG,
			spread = { 180, 180 },
			squash = HAIR,
			z = if colour == "white" then 1.5 else 1.3,
			world = true,
			hot = colour == "white",
		}
		for key, value in extra or {} do
			layer[key] = value
		end
		return layer
	end
	Sets.Frost = {
		unitSwing = "palm",
		hitLift = 0.3,
		palette = {
			white = Color3.fromRGB(255, 255, 255),
			hot = Color3.fromRGB(230, 250, 255),
			light = Color3.fromRGB(170, 235, 255),
			mid = Color3.fromRGB(110, 190, 255),
			cyan = Color3.fromRGB(40, 170, 255), -- the halo and the twins: saturated so the glow keeps its colour
			deep = Color3.fromRGB(45, 80, 140),
			dark = Color3.fromRGB(20, 40, 80),
		},
		windup = {
			{
				name = "frost ring",
				tex = Lib.LibRing,
				at = "hand",
				size = { { 0, 0.8 }, { 1, 0.1 } },
				life = { 0.09 },
				count = 1,
				colour = "cyan",
				bright = 4,
				emit = 1,
				z = 1,
				finisher = true,
			},
		},
		swing = {
			{
				name = "cold line",
				tex = Lib.LibLight,
				at = "wake",
				orient = "along",
				rot = ALONG,
				size = { { 0, 0.5 }, { 1, 0.4 } },
				life = { 0.07 },
				count = 1,
				colour = "cyan",
				bright = 5,
				emit = 1,
				transp = { { 0, 0.1 }, { 1, 1 } },
				speed = { 3, 4 },
				squash = HAIR,
				z = 1,
				hot = true,
			},
			{
				name = "more line",
				tex = Lib.LibLight,
				at = "wake",
				orient = "along",
				rot = ALONG,
				size = { { 0, 0.6 }, { 1, 0.45 } },
				life = { 0.08 },
				count = 1,
				colour = "white",
				bright = 6,
				emit = 1,
				transp = { { 0, 0.1 }, { 1, 1 } },
				speed = { 4, 5 },
				squash = HAIR,
				z = 1,
				finisher = true,
			},
			{
				name = "more glint",
				tex = Lib.Star149,
				at = "fist",
				size = { { 0, 0.45 }, { 1, 0 } },
				life = { 0.06 },
				count = 1,
				colour = "light",
				bright = 6,
				emit = 1,
				z = 1.2,
				finisher = true,
			},
		},
		hit = {
			{
				-- the cyan-blue halo the star sits in
				name = "halo",
				tex = Lib.MxGlow,
				at = "torso",
				size = { { 0, 0.9 }, { 0.3, 0.9 }, { 0.4, 0.55 }, { 1, 0.35 } },
				life = { 0.066 },
				count = 1,
				colour = "cyan",
				bright = 3,
				emit = 0.8,
				transp = { { 0, 0.25 }, { 0.6, 0.45 }, { 1, 1 } },
				z = 1.6,
				world = true,
			},
			{
				-- the star's cyan twin, a little larger, so the rays have a blue edge
				name = "star cyan",
				tex = Lib.VsRayStar,
				at = "torso",
				size = scaled(POP, 1.0),
				life = { 0.05 },
				count = 1,
				colour = "cyan",
				bright = 6,
				emit = 0.8,
				rot = { -180, 180 },
				z = 1.8,
				world = true,
			},
			{
				-- the star: thin uneven rays, full size at once, a third a frame later, a sliver on the third
				name = "star",
				tex = Lib.VsRayStar,
				at = "torso",
				size = scaled(POP, 0.75),
				life = { 0.05 },
				count = 1,
				colour = "white",
				bright = 4, -- at 7 and twice this size it was a white-out that hid both fighters (seen in the game)
				emit = 1,
				rot = { -180, 180 },
				z = 2,
				world = true,
				hot = true,
			},
			needles("needles cyan", "cyan", 5),
			needles("needles", "white", 7),
			{
				-- small glowing squares that hang by the contact
				name = "chips",
				tex = Lib.Spec38,
				at = "torso",
				size = { { 0, 0.16 }, { 0.8, 0.14 }, { 1, 0 } },
				life = { 0.16 },
				count = 3,
				colour = "cyan",
				bright = 5,
				emit = 1,
				speed = { 4, 9 },
				drag = 10,
				spread = { 180, 180 },
				rot = { 45 },
				z = 1.4,
				world = true,
			},
			{
				-- the soft white mist left for a few frames
				name = "mist",
				tex = Lib.MxGlow,
				at = "torso",
				size = { { 0, 0.7 }, { 1, 1.1 } },
				life = { 0.15 },
				count = 1,
				colour = "hot",
				bright = 1.5,
				emit = 1,
				transp = { { 0, 0.6 }, { 1, 1 } },
				z = 1,
				world = true,
			},
			-- the last hit: more needles thrown a little further, and one long white blade along the knockback
			needles(
				"more needles",
				"white",
				6,
				{ speed = { 26, 30 }, life = { 0.15 }, finisher = true }
			),
			needles(
				"more needles cyan",
				"cyan",
				4,
				{ speed = { 26, 30 }, life = { 0.15 }, finisher = true }
			),
			{
				name = "launch blade",
				tex = Lib.VsSharpShard,
				at = "through",
				orient = "along",
				rot = ALONG,
				size = { { 0, 1 }, { 0.6, 0.8 }, { 1, 0 } },
				life = { 0.1 },
				count = 1,
				colour = "hot",
				bright = 6,
				emit = 1,
				speed = { 6, 8 },
				squash = { { 0, 0.6 }, { 1, 0.6 } },
				z = 1.6,
				world = true,
				finisher = true,
			},
		},
	}
end

-- TEMPEST: wind crescents peeling off the fist; a wind ring and a torn puff on the torso.
Sets.Tempest = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		-- green wind (owner 2026-12-02: "i want the wind to be green")
		hot = Color3.fromRGB(235, 255, 205),
		light = Color3.fromRGB(160, 245, 110),
		mid = Color3.fromRGB(60, 190, 95),
		deep = Color3.fromRGB(20, 95, 60),
		dark = Color3.fromRGB(10, 45, 32),
	},
	glint = Lib.SparkleThin,
	swingBody = Lib.VsCrescents,
	swingSpeed = { 8, 14 },
	swingCount = 2,
	hitBody = Lib.VsSmokeRings,
	hitBodySize = 1.5,
	chunk = Lib.SmokePuffRing,
	sparks = Lib.LibLight,
	sparkCount = 7,
	smoke = Lib.WispTornGrey,
	ring = Lib.LibWindC,
	extraSwing = {
		{
			name = "wind halo",
			tex = Lib.LibWindTorn,
			at = "ahead",
			orient = "flat",
			size = { { 0, 0.6 }, { 0.3, 1.2 }, { 1, 1.5 } },
			life = { 0.22 },
			count = 1,
			colour = "hot",
			bright = 1.5,
			emit = 0.4,
			transp = { { 0, 0.4 }, { 0.4, 0.5 }, { 1, 1 } },
			delay = 0.02,
			z = 0.4,
		},
	},
})

-- TRICKSTER: a twinkle on the fist and card-thin streaks; a sparkle and confetti pop on the torso.
Sets.Trickster = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 225, 120),
		light = Color3.fromRGB(230, 80, 200),
		mid = Color3.fromRGB(150, 100, 255),
		deep = Color3.fromRGB(80, 30, 100),
		dark = Color3.fromRGB(45, 15, 60),
	},
	glint = Lib.VsSparkles,
	swingBody = Lib.LibLight,
	swingSquash = -1.8,
	swingSpeed = { 12, 18 },
	swingCount = 2,
	hitBody = Lib.VsSparkles,
	hitBodySize = 1.4,
	chunk = Lib.Star149,
	sparks = Lib.VsConfetti,
	sparkCount = 8,
	smoke = Lib.SmokePuffRing,
	ring = Lib.LibRing,
	extraHit = {
		{
			name = "long star",
			tex = Lib.VsLongStar,
			at = "torso",
			size = { { 0, 1.4 }, { 1, 0 } },
			life = { 0.14 },
			count = 1,
			colour = "hot",
			bright = 6,
			emit = 1,
			spin = { 180, 240 },
			z = 1.45,
		},
	},
})

-- BEAST: bare-knuckle. A heavy burst, chips and dust on the torso; no claw marks (its hits are fists and a knee).
Sets.Beast = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 240, 215),
		light = Color3.fromRGB(235, 215, 180),
		mid = Color3.fromRGB(190, 80, 40),
		deep = Color3.fromRGB(90, 50, 25),
		dark = Color3.fromRGB(40, 25, 15),
	},
	glint = Lib.SparkleBold,
	swingBody = Lib.VsDiamondStreak,
	swingSquash = -1.2,
	swingSpeed = { 6, 10 },
	swingCount = 3,
	hitBody = Lib.VsPuffExplosion,
	hitBodySize = 1.8,
	chunk = Lib.StarChunkShaded,
	sparks = Lib.LibSpark,
	sparkCount = 6,
	smoke = Lib.VsDust,
	ring = Lib.RingBurstInk,
})

-- DRAGON: an ember flare and a short fire arc; a gold flame burst and feathers of fire on the torso.
Sets.Dragon = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 235, 170),
		light = Color3.fromRGB(255, 170, 60),
		mid = Color3.fromRGB(40, 180, 110),
		deep = Color3.fromRGB(25, 70, 45),
		dust = Color3.fromRGB(190, 180, 160), -- plain floor dust under the wings
		dark = Color3.fromRGB(15, 35, 25),
	},
	glint = Lib.SparkleBold,
	swingBody = Lib.StylizedFireSlash,
	swingSpeed = { 4, 8 },
	swingCount = 1,
	hitBody = Lib.VsFlamePuffs,
	hitBodySize = 1.6,
	chunk = Lib.VsPuffExplosion,
	sparks = Lib.GlowingEmbers,
	sparkCount = 7,
	smoke = Lib.SmokeInkBurst,
	ring = Lib.RingBurstTwotone,
	extraHit = {
		{
			name = "scales",
			tex = Lib.VsFeathers,
			at = "torso",
			size = { { 0, 0.45 }, { 1, 0.2 } },
			life = { 0.3, 0.4 },
			count = 4,
			colour = "mid",
			bright = 2,
			emit = 0.3,
			speed = { 8, 12 },
			drag = 8,
			spread = { 70, 70 },
			static = true,
			spin = { 120, 240 },
			z = 1.2,
		},
	},
})

-- BRUISER: a heavy air smear and dust off the shoulder; a big chunk, rock chips and a ground ring on the torso.
Sets.Bruiser = build({
	palette = {
		white = Color3.fromRGB(255, 255, 255),
		hot = Color3.fromRGB(255, 200, 130),
		light = Color3.fromRGB(220, 150, 60),
		mid = Color3.fromRGB(170, 160, 150),
		deep = Color3.fromRGB(70, 65, 60),
		dark = Color3.fromRGB(30, 30, 35),
	},
	glint = Lib.SparkleBold,
	swingBody = Lib.LibWindTorn,
	swingSpeed = { 4, 8 },
	swingCount = 1,
	hitBody = Lib.StarChunkShaded,
	hitBodySize = 1.7,
	chunk = Lib.VsPuffExplosion,
	sparks = Lib.VsRocks,
	sparkCount = 5,
	smoke = Lib.VsDust,
	ring = Lib.RingBurstInk,
	extraHit = {
		{
			name = "crack",
			tex = Lib.VsCrack,
			at = "torso",
			size = 1.6,
			life = { 0.24 },
			count = 1,
			colour = "hot",
			bright = 3,
			emit = 0.5,
			z = 1.35,
		},
	},
})

return Sets
