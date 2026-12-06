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

-- INFERNO'S HIT (2026-12-05), built from a study: vault note "63 VFX Creation/M1 Hit Effects - Study of the Owner's
-- References and Four Opened Pro Files", section "Inferno". The owner: "add personalization to each hit, dont just
-- recolor it ... for inferno id wantt there to be like flames, embers, and such".
-- THE REFERENCES: Heroes Battlegrounds' Mastered Explosion Hero, the whole M1 string (study/refs/vfx_m1/inferno/): on
-- contact a CLUSTER of small chunky flame puffs bursts at the blow, each with a pale yellow centre and an orange rim,
-- and they age together to red, then to dark bits, within eight to ten frames. And the fire in the owner's favourite
-- download, redcube (gold/vfx/fire-slash/recipe.md): flame flipbooks ("Fire50") that GROW as they fly and run orange,
-- dark red, near-black over their life, half-additive; embers whose size goes up in the first fifth of life and then
-- down, drifting; a short hot star under it all.
-- So the body of this hit is flames, not lines: a drawn flame burst that plays once, a handful of flame puffs thrown
-- a short way that grow, rise and darken, and embers that outlive them. A few short hot lines keep the "shot out of
-- the centre" read the pro hits share. Everything rides the victim.
do
	local P = Sets.Inferno.palette
	local AGE = { P.light, P.light, P.mid, P.deep, P.dark } -- orange, red, deep red, dark: one clock for all flames
	local RISE = Vector3.new(0, 3, 0)
	-- THE SWING: fire on the hand before it lands, as Explosion Hero's fist trails a flame ribbon into every hit. A
	-- flame-coloured ribbon the fist draws along its own path, pale yellow at the knuckles through orange to red at the
	-- tail, and embers shed behind it that drift up. While this is set, the old `swing` layers are not played.
	Sets.Inferno.trail = {
		width = 0.7,
		life = 0.13,
		colours = { "hot", "light", "mid" },
		bright = 2.5,
		emit = 0.8,
		transp = 0.05,
		shed = {
			name = "swing embers",
			tex = Lib.OffCenteredSpec17,
			at = "hand",
			size = { { 0, 0.14 }, { 0.2, 0.36, 0.1 }, { 1, 0 } },
			life = { 0.25, 0.45 },
			count = 1,
			colour = "light",
			over = { P.light, P.light, P.mid },
			bright = 2.5,
			emit = 0.6,
			speed = { 1, 4 },
			drag = 4,
			accel = Vector3.new(0, 5, 0),
			spread = { 180, 180 },
			z = 1,
			rate = 45,
		},
	}
	Sets.Inferno.hit = {
		{
			-- the heat behind everything
			name = "glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.1 }, { 0.2, 1.6 }, { 1, 1.6 } },
			life = { 0.28 },
			count = 1,
			colour = "light",
			bright = 1.2,
			emit = 1,
			transp = { { 0, 0.7 }, { 0.3, 0.85 }, { 1, 1 } },
			z = 0.5,
		},
		{
			-- redcube's short hot star as a QUICKLY EXPANDING core: under half size to full in two frames, then it fades
			name = "pop",
			tex = Lib.PfChunkStar,
			at = "torso",
			size = { { 0, 0.45 }, { 0.12, 1 }, { 1, 0.8 } },
			life = { 0.17 },
			transp = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } },
			count = 1,
			colour = "light",
			bright = 2,
			emit = 0.3,
			rot = { -180, 180 },
			z = 2,
			hot = true,
		},
		{
			-- a drawn burst of flame that plays once and swells as it burns out
			name = "flame burst",
			tex = Lib.VsFlameBurst,
			at = "torso",
			size = { { 0, 0.9 }, { 0.25, 1.15 }, { 1, 1.15 } },
			life = { 0.26 },
			count = 1,
			colour = "light",
			over = AGE,
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 1.8,
		},
		{
			-- the cluster: flame puffs thrown a short way that grow, rise and darken together
			name = "flames",
			tex = Lib.PfFire50,
			at = "torso",
			size = { { 0, 0.45 }, { 0.25, 0.6, 0.08 }, { 1, 0.6, 0.1 } },
			life = { 0.3, 0.45 },
			count = 7,
			colour = "light",
			over = AGE,
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
			speed = { 14, 22 },
			drag = 25,
			accel = RISE,
			spread = { 180, 180 },
			rot = { -180, 180 },
			z = 1.6,
		},
		{
			-- a few short hot lines shot out of the centre
			name = "licks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = {
				{ 0, 0.45, 0.05 },
				{ 0.1, 1, 0.1 },
				{ 0.45, 0.5, 0.06 },
				{ 1, 0 },
			},
			life = { 0.2, 0.32 },
			count = 6,
			colour = "light",
			bright = 3,
			emit = 0.5,
			speed = { 16, 22 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		{
			-- embers: up in the first fifth of their life, then down, drifting upward, outliving the flames
			name = "embers",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.1 }, { 0.2, 0.24, 0.07 }, { 1, 0 } },
			life = { 0.35, 0.7 },
			count = 10,
			colour = "light",
			over = { P.light, P.light, P.mid },
			bright = 2.5,
			emit = 0.6,
			speed = { 14, 30 },
			drag = 25,
			accel = Vector3.new(0, 5, 0),
			spread = { 180, 180 },
			z = 1.5,
		},
		-- the last hit: one fireball that swells and burns dark, more flames thrown further, more embers
		{
			name = "fireball",
			tex = Lib.VsPuffExplosion,
			at = "torso",
			size = { { 0, 0.9 }, { 0.25, 1.1 }, { 1, 1.1 } },
			life = { 0.3 },
			count = 1,
			colour = "light",
			over = AGE,
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 1.7,
			finisher = true,
		},
		{
			name = "more flames",
			tex = Lib.PfFire50,
			at = "torso",
			size = { { 0, 0.55 }, { 0.25, 0.75, 0.1 }, { 1, 0.75, 0.12 } },
			life = { 0.3, 0.5 },
			count = 8,
			colour = "light",
			over = AGE,
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
			speed = { 18, 28 },
			drag = 25,
			accel = RISE,
			spread = { 180, 180 },
			rot = { -180, 180 },
			z = 1.6,
			finisher = true,
		},
		{
			name = "more embers",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.12 }, { 0.2, 0.28, 0.08 }, { 1, 0 } },
			life = { 0.45, 0.9 },
			count = 10,
			colour = "light",
			over = { P.light, P.light, P.mid },
			bright = 2.5,
			emit = 0.6,
			speed = { 18, 38 },
			drag = 25,
			accel = Vector3.new(0, 5, 0),
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
		},
	}
end

-- FROST (third build, 2026-12-05), built from a study like the Boxer's tenth hit: vault note "63 VFX Creation/M1 Hit
-- Effects - Study of the Owner's References and Four Opened Pro Files", section "Frost".
-- THE REFERENCE is the owner's own: Frigid Rush's rush hits (`2fwT64lFtao` 5.15-5.77 s; sheets and close-ups in
-- study/refs/vfx_m1/frost/). The owner on the first rebuild: "why the colors flat and no glow? also shards going random
-- places ... focus more on frigid rush for this". No opened file in the downloads holds an ice hit, so the STRUCTURE
-- (which layers, how each moves, how long) is the pro files' plain hit, proven on the Boxer, and the LOOK is Frigid Rush.
-- WHAT A FRIGID RUSH HIT IS, frame by frame at 60 a second:
--   1. a white star of many thin uneven rays inside a cyan-blue glow, full size on the contact frame, a third of that
--      on the next frame, gone on the third;
--   2. two or three solid pale blades left standing at the contact, each pointing away from it, for five frames or more;
--   3. three to six thin white needles seen flying up and out for six to ten frames, shrinking;
--   4. two or three small glowing cyan squares that hang near the contact for ten frames or more;
--   5. a thin cyan arc or ring opening round the hit, and a soft white mist for a few frames.
-- The pro files agree on every part but the blades: a short drawn core, lines that grow and then shrink as they fly, a
-- glow behind, small squares ("Specs") and four-point sparkles thrown into a heavy drag. Only the blades are ice alone.
-- Tried in play and dropped: the thin ring (a filled disc here, it read as a soap bubble) and a cross glint (washed out).
-- Brightness is set for this game's light, not copied: the core is part-additive so its rays survive the pale floor.
-- Everything rides the victim. Nothing in the wind-up of hits one to three; one cold hairline on the swing.
do
	local ALONG = { 90 }
	local HAIR = { { 0, 2.5 }, { 1, 2 } }
	-- A QUICKLY EXPANDING core (the owner's burst list, 2026-12-05): under half size to full in two frames, then it
	-- fades out. It was born full and shrank, as Frigid Rush's star does, and read as a swell-less blink.
	local POP = { { 0, 0.45 }, { 0.12, 1 }, { 1, 0.8 } }
	local POP_FADE = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } }
	local function scaled(curve: { { number } }, by: number): { { number } }
		local out = {}
		for i, key in curve do
			out[i] = { key[1], key[2] * by }
		end
		return out
	end
	-- thin lines shot out of the centre; their size goes up and then down, so they read as flying out (the files' "Shardes")
	local function needles(name: string, colour: string, count: number, extra: any?): any
		local layer: any = {
			name = name,
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = {
				{ 0, 0.45, 0.05 },
				{ 0.1, 1, 0.1 },
				{ 0.45, 0.5, 0.06 },
				{ 1, 0 },
			},
			life = { 0.2, 0.32 },
			count = count,
			colour = colour,
			bright = 4,
			emit = 1,
			speed = { 16, 22 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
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
				-- the cyan-blue glow the star sits in, opening behind everything
				name = "glow",
				tex = Lib.MxGlow,
				at = "torso",
				size = { { 0, 1.1 }, { 0.2, 1.6 }, { 1, 1.6 } },
				life = { 0.28 },
				count = 1,
				colour = "cyan",
				bright = 1.4,
				emit = 1,
				transp = { { 0, 0.7 }, { 0.3, 0.85 }, { 1, 1 } },
				z = 0.5,
			},
			{
				-- the star's cyan twin, a little larger, so the rays have a blue edge
				name = "star cyan",
				tex = Lib.VsRayStar,
				at = "torso",
				size = scaled(POP, 1.6),
				life = { 0.17 },
				transp = POP_FADE,
				count = 1,
				colour = "cyan",
				bright = 2.4,
				emit = 0.5,
				rot = { -180, 180 },
				z = 1.8,
			},
			{
				-- the star: thin uneven rays, full size at once, a third soon after, gone
				name = "star",
				tex = Lib.VsRayStar,
				at = "torso",
				size = scaled(POP, 1.25),
				life = { 0.17 },
				transp = POP_FADE,
				count = 1,
				colour = "hot",
				bright = 2.4,
				emit = 0.45,
				rot = { -180, 180 },
				z = 2,
				hot = true,
			},
			needles("needles", "white", 8),
			needles("needles cyan", "cyan", 5, { emit = 0.4, bright = 3 }),
			{
				-- the ice itself: a few solid pale blades left standing at the contact, each pointing away from it
				name = "blades",
				tex = Lib.VsSharpShard,
				at = "torso",
				orient = "along",
				rot = ALONG,
				size = { { 0, 0.6 }, { 0.1, 0.95, 0.1 }, { 0.7, 0.8, 0.1 }, { 1, 0 } },
				life = { 0.26, 0.34 },
				count = 4,
				colour = "mid",
				bright = 1.5,
				emit = 0.2,
				speed = { 10, 14 },
				drag = 25,
				spread = { 180, 180 },
				z = 1.6,
			},
			{
				-- small glowing squares thrown into a heavy drag, so they hang near the contact
				name = "chips",
				tex = Lib.Spec38,
				at = "torso",
				size = { { 0, 0.12 }, { 0.1, 0.22, 0.05 }, { 0.8, 0.18 }, { 1, 0 } },
				life = { 0.3, 0.45 },
				count = 3,
				colour = "cyan",
				bright = 3,
				emit = 0.3,
				speed = { 8, 16 },
				drag = 30,
				spread = { 180, 180 },
				rot = { -45, 45 },
				z = 1.5,
			},
			{
				-- a few four-point sparkles a moment after the hit, as after every strike in Frigid Rush
				name = "sparkles",
				tex = Lib.PfSparkle,
				at = "torso",
				size = { { 0, 0.12 }, { 0.093, 0.28, 0.13 }, { 1, 0 } },
				life = { 0.2, 0.4 },
				count = 5,
				colour = "white",
				bright = 5,
				emit = 1,
				speed = { 12.5, 32.5 },
				drag = 35,
				spread = { 180, 180 },
				rot = { -90, 90 },
				spin = { -100, 100 },
				z = 1.5,
			},
			-- the last hit: more needles thrown further, more blades, and one long blade along the knockback
			needles(
				"more needles",
				"light",
				10,
				{ speed = { 20, 28 }, life = { 0.24, 0.36 }, finisher = true }
			),
			{
				name = "more blades",
				tex = Lib.VsSharpShard,
				at = "torso",
				orient = "along",
				rot = ALONG,
				size = { { 0, 0.6 }, { 0.1, 0.95, 0.1 }, { 0.7, 0.8, 0.1 }, { 1, 0 } },
				life = { 0.24, 0.32 },
				count = 4,
				colour = "light",
				bright = 1.5,
				emit = 0.2,
				speed = { 13, 18 },
				drag = 25,
				spread = { 180, 180 },
				z = 1.6,
				finisher = true,
			},
			{
				name = "launch blade",
				tex = Lib.VsSharpShard,
				at = "through",
				orient = "along",
				rot = ALONG,
				size = { { 0, 0.8 }, { 0.3, 0.7 }, { 1, 0 } },
				life = { 0.14 },
				count = 1,
				colour = "light",
				bright = 1.5,
				emit = 0.2,
				speed = { 14, 20 },
				drag = 25,
				z = 1.6,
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

-- TEMPEST'S HIT (2026-12-05), built to the burst rules (vault: "M1 Hit Effects - Study ...", sections "Motion" and
-- "Tempest") with pieces only wind has. The owner: "each class needs something to show its style".
-- THE REFERENCES (study/refs/vfx_m1/tempest/): no battleground character is wind, so this reads two that move air.
-- Wild Psychic's M1: thin bright curved lines on the arm's arc; at the contact a white-green flare with thin curved
-- lines at full length on the first frame, then a soft pale green puff that fades over eight frames. Winged Assassin's
-- M1: on the contact frame big curved blades stand round the victim at FULL size, then turn along their own curve and
-- thin out over eight frames. The owner's downloaded wind blast (WindAndSmokeOS) gives the textures' handling: wind
-- arcs face the camera at any rotation, turn slowly, are half see-through and fully additive; but it is a 25-stud,
-- one-second swell, the opposite of a punch, so none of its motion is used.
-- So wind here is CURVED and it TURNS: three arcs born at full size as a broken ring round the blow that spins about
-- a third of a turn while it thins; thin slivers shot out of the centre.
-- The owner on the first build: "the ring things look weird cant really see the vfx", then "theres nothing wrong with
-- having rings on vfx its just that the impact must primarily read as a burst". So a drawn burst and the slivers are in
-- front and bright, and the arcs are fewer, fainter and behind them.
-- Tried in play and dropped: the round wind arc as the gust (three of them read as rings; the torn brush arc reads as
-- wind) and torn wisps (they sat on the body as coloured blobs).
do
	Sets.Tempest.hit = {
		{
			-- the contact frame's light: full size at once, gone in three frames
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.6 }, { 1, 1.1 } },
			life = { 0.05 },
			count = 1,
			colour = "hot",
			bright = 3,
			emit = 1,
			transp = { { 0, 0.55 }, { 1, 1 } },
			z = 1.9,
		},
		{
			-- the soft pale green puff left behind
			name = "glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.1 }, { 0.2, 1.6 }, { 1, 1.6 } },
			life = { 0.28 },
			count = 1,
			colour = "light",
			bright = 1.2,
			emit = 1,
			transp = { { 0, 0.7 }, { 0.3, 0.85 }, { 1, 1 } },
			z = 0.5,
		},
		{
			-- THE BURST, what the eye reads first: a drawn impact burst that plays once, pale green-white
			name = "burst",
			tex = Lib.PfHitBurst,
			at = "torso",
			size = { { 0, 0.8 }, { 0.12, 1.7 }, { 1, 1.7 } },
			life = { 0.2 },
			count = 1,
			colour = "hot",
			bright = 1.8,
			emit = 0.4,
			transp = { { 0, 0 }, { 0.75, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
		},
		{
			-- the gust, behind the burst: two green arcs at full size at once that turn as they thin
			name = "gust",
			tex = Lib.LibWindTorn,
			at = "torso",
			size = { { 0, 1.1 }, { 0.15, 1.35 }, { 1, 1.35 } },
			life = { 0.2, 0.26 },
			count = 2,
			colour = "light",
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0.25 }, { 0.4, 0.45 }, { 1, 1 } },
			rot = { -180, 180 },
			spin = { 450, 700 },
			z = 1.2,
		},
		{
			-- its white-hot inside: one thin arc turning with it
			name = "gust core",
			tex = Lib.LibWindC,
			at = "torso",
			size = { { 0, 0.85 }, { 0.15, 1 }, { 1, 1 } },
			life = { 0.14, 0.18 },
			count = 1,
			colour = "hot",
			bright = 3,
			emit = 0.8,
			transp = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
			rot = { -180, 180 },
			spin = { 500, 800 },
			z = 1.8,
			hot = true,
		},
		{
			-- thin slivers shot out of the centre: half their way in two frames, then they hang and thin
			name = "slivers",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.55, 0.05 }, { 0.1, 1.2, 0.1 }, { 0.45, 0.6, 0.06 }, { 1, 0 } },
			life = { 0.2, 0.32 },
			count = 14,
			colour = "hot",
			bright = 4,
			emit = 1,
			speed = { 16, 22 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		-- the last hit: one torn hoop wider than the gust, and more slivers thrown further
		{
			name = "hoop",
			tex = Lib.LibWindTorn,
			at = "torso",
			size = { { 0, 1.5 }, { 0.15, 1.8 }, { 1, 1.8 } },
			life = { 0.26, 0.32 },
			count = 2,
			colour = "light",
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.4, 0.25 }, { 1, 1 } },
			rot = { -180, 180 },
			spin = { 400, 600 },
			z = 1.5,
			finisher = true,
		},
		{
			name = "more slivers",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.5, 0.05 }, { 0.1, 1.15, 0.1 }, { 0.45, 0.6, 0.06 }, { 1, 0 } },
			life = { 0.24, 0.36 },
			count = 8,
			colour = "light",
			bright = 4,
			emit = 1,
			speed = { 20, 28 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
		},
	}
end

-- SWING RIBBONS for the Frost and the Tempest (the Boxer's and the Inferno's came first; M1Play draws them along the
-- limb's own path, and while a kit has one its old one-instant `swing` layers are not played).
-- Frost: a thin cold ribbon, white at the fist through pale blue to cyan, leaving a few small cyan chips hanging on
-- the path, as Frigid Rush's hits leave squares in the air. Tempest: a green ribbon, pale at the limb to mid green
-- at the tail; on its round kicks the foot's own arc makes it a crescent, like the kick arcs in Frigid Rush.
Sets.Frost.trail = {
	width = 0.45,
	life = 0.1,
	colours = { "white", "light", "cyan" },
	bright = 2.2,
	emit = 0.9,
	transp = 0.1,
	shed = {
		name = "swing chips",
		tex = Lib.Spec38,
		at = "hand",
		size = { { 0, 0.12 }, { 0.15, 0.3, 0.06 }, { 0.8, 0.24 }, { 1, 0 } },
		life = { 0.2, 0.35 },
		count = 1,
		colour = "cyan",
		bright = 3,
		emit = 0.3,
		speed = { 0.5, 2 },
		drag = 3,
		spread = { 180, 180 },
		rot = { -45, 45 },
		z = 1,
		rate = 25,
	},
}
Sets.Tempest.trail = {
	width = 0.6,
	life = 0.12,
	colours = { "hot", "light", "mid" },
	bright = 2.2,
	emit = 0.8,
	transp = 0.15,
}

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

-- TRICKSTER'S HIT AND SWING (2026-12-05), designed whole, to the burst rules and the owner's burst list (vault: "M1 Hit
-- Effects - Study ...", sections "Motion", "The owner's burst list" and "Trickster").
-- THE REFERENCES (study/refs/vfx_m1/trickster/): Lovesick Killer's M1s: a pink ribbon rides the blade from before the
-- contact; on the contact a white-cored pink flash, then small sharp pink and dark red splinters thrown a short way
-- that hang and fade over eight frames. Line, not mass; one strong hue with white only at the centre. Warp Portal's
-- M1s: a bright magenta burst hugging the contact, a few small violet dashes flung out that hang, and behind it thin
-- DARK wisps: the foggy-wisp smoke of the owner's three stills (vault reference library, eleventh batch).
-- EVERY LAYER HAS A JOB:
--   flash      the contact frame's light, three frames
--   glow       the kit's colour behind everything
--   wisps      thin dark violet fog behind the core, barely there: contrast for the bright centre
--   star       the CORE: a long thin four-point star that expands in two frames and fades, with a magenta twin
--   needles    the flying lines every burst needs, half white and half magenta: half their way in two frames, then
--              they hang and fade
--   cards      what only the Trickster has: thin card-like slivers, magenta and violet, spinning as they fly
--   twinkles   the sparks: a few gold four-point stars
do
	local function cards(name: string, colour: string, count: number, extra: any?): any
		local layer: any = {
			name = name,
			tex = Lib.Spec38, -- a plain square, squashed to a card (the confetti texture is a field of specks, not a card)
			at = "torso",
			size = { { 0, 0.2 }, { 0.1, 0.38, 0.06 }, { 0.7, 0.32 }, { 1, 0.24 } },
			squash = { { 0, 0.35 }, { 1, 0.35 } },
			life = { 0.25, 0.4 },
			count = count,
			colour = colour,
			bright = 2.2,
			emit = 0.3,
			transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
			speed = { 14, 22 },
			drag = 25,
			spread = { 180, 180 },
			rot = { -180, 180 },
			spin = { 400, 900 },
			z = 1.5,
		}
		for key, value in extra or {} do
			layer[key] = value
		end
		return layer
	end
	Sets.Trickster.hit = {
		{
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.5 }, { 1, 1.1 } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 3,
			emit = 1,
			transp = { { 0, 0.55 }, { 1, 1 } },
			z = 1.9,
		},
		{
			name = "glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.1 }, { 0.2, 1.5 }, { 1, 1.5 } },
			life = { 0.28 },
			count = 1,
			colour = "light",
			bright = 1.2,
			emit = 1,
			transp = { { 0, 0.7 }, { 0.3, 0.85 }, { 1, 1 } },
			z = 0.5,
		},
		{
			-- thin dark fog behind the core, mostly see-through: there for contrast, not to be looked at
			name = "wisps",
			tex = Lib.WispTornGrey,
			at = "torso",
			size = { { 0, 0.6 }, { 0.15, 1, 0.15 }, { 1, 1, 0.15 } },
			life = { 0.3, 0.4 },
			count = 3,
			colour = "dark",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.6 }, { 0.5, 0.75 }, { 1, 1 } },
			speed = { 8, 12 },
			drag = 25,
			spread = { 180, 180 },
			rot = { -180, 180 },
			z = 0.3,
		},
		{
			name = "star twin",
			tex = Lib.VsLongStar,
			at = "torso",
			size = { { 0, 1 }, { 0.12, 2.2 }, { 1, 1.8 } },
			life = { 0.18 },
			count = 1,
			colour = "light",
			bright = 2,
			emit = 0.3,
			transp = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } },
			rot = { -40, 40 },
			z = 1.8,
		},
		{
			name = "star",
			tex = Lib.VsLongStar,
			at = "torso",
			size = { { 0, 0.65 }, { 0.12, 1.45 }, { 1, 1.2 } },
			life = { 0.18 },
			count = 1,
			colour = "white",
			bright = 2.6,
			emit = 0.6,
			transp = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } },
			rot = { -40, 40 },
			z = 2,
			hot = true,
		},
		{
			name = "needles",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.5, 0.05 }, { 0.1, 1.1, 0.1 }, { 0.45, 0.55, 0.06 }, { 1, 0 } },
			life = { 0.2, 0.32 },
			count = 6,
			colour = "white",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 16, 22 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		{
			-- the same lines in the kit's own magenta, so the burst is not all white
			name = "needles pink",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.5, 0.05 }, { 0.1, 1.1, 0.1 }, { 0.45, 0.55, 0.06 }, { 1, 0 } },
			life = { 0.2, 0.32 },
			count = 6,
			colour = "light",
			bright = 3,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 16, 22 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
		},
		cards("cards", "light", 5),
		cards("cards violet", "mid", 4),
		{
			name = "twinkles",
			tex = Lib.PfSparkle,
			at = "torso",
			size = { { 0, 0.14 }, { 0.093, 0.32, 0.13 }, { 1, 0 } },
			life = { 0.2, 0.4 },
			count = 5,
			colour = "hot",
			bright = 5,
			emit = 1,
			speed = { 12.5, 32.5 },
			drag = 35,
			spread = { 180, 180 },
			rot = { -90, 90 },
			spin = { -100, 100 },
			z = 1.6,
		},
		-- the last hit: a second star crossed through the first, and more cards thrown further
		{
			name = "cross star",
			tex = Lib.VsLongStar,
			at = "torso",
			size = { { 0, 0.9 }, { 0.12, 2 }, { 1, 1.7 } },
			life = { 0.2 },
			count = 1,
			colour = "hot",
			bright = 2.6,
			emit = 0.6,
			transp = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } },
			rot = { 50, 130 },
			z = 1.9,
			finisher = true,
		},
		cards(
			"more cards",
			"light",
			6,
			{ speed = { 20, 30 }, life = { 0.3, 0.45 }, finisher = true }
		),
	}
	-- THE SWING: a thin ribbon the fist draws on its own path, white at the knuckles through magenta to violet.
	Sets.Trickster.trail = {
		width = 0.4,
		life = 0.09,
		colours = { "white", "light", "mid" },
		bright = 2.2,
		emit = 0.9,
		transp = 0.1,
	}
end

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

-- BEAST'S CLAWS, THIRD BUILD (2026-12-05), made by putting each render NEXT TO the owner's reference still and
-- changing it until the two matched (the comparison: study/refs/vfx_m1/beast/claws/compare_v3_ref_left_ours_right.jpg).
-- The owner on the second build (ribbons off the claw tips): "super glowy like a glow stick and it looks like weird
-- line trails following the fist rather than a claw attack. please please please follow the references whenever you
-- make something, dont just make it based off pure word advice or calculations".
-- WHAT THE REFERENCE IS (the owner's first still, the pink set): three marks side by side, each VERY thin (its
-- thickest point about a twenty-fifth of its length), white-hot only along its middle half, a saturated hue outside
-- that, and dark hairline tails at both ends; the three are staggered along the cut and the middle one is longest.
-- HOW EACH MARK IS BUILT: one crisp tapered streak drawn three times on the same spot at three lengths: a long deep-red
-- one (the tails), a shorter one in the claws' hue, and a short white one (the centre). A fourth, fat and nearly
-- see-through, is the halo. Each mark lies along the cut in the world (it points the way the cut travels), so it is
-- aligned from every camera, and the three sit side by side across the cut.
-- It does not depend on the swing clip: the marks stand across the victim at the contact, as in the references.
-- EVERY LAYER HAS A JOB: tail, hue, core and halo are the mark; the flash is the contact; the sparks fly along the cut;
-- the embers (last hit) drift up out of the cross. Nothing on the swing: a bare hand shows nothing in the references,
-- and ribbons on a punch read as lines following the fist.
-- Still different from the reference: its marks bow gently and these are straight (a particle cannot bend).
do
	local P = Sets.Beast.palette
	P.claw = Color3.fromRGB(255, 70, 40) -- the one hue round the white centre
	P.clawDeep = Color3.fromRGB(150, 16, 10) -- the dark tails
	P.ember = Color3.fromRGB(255, 150, 60)
	P.speck = Color3.fromRGB(40, 8, 6) -- dark bits among the sparks
	P.smoke = Color3.fromRGB(60, 50, 52) -- the ghost of the sweep
	local THIN = { { 0, -0.15 }, { 1, -0.15 } } -- a little thinner and longer than the streak is drawn
	local FAT = { { 0, 0.9 }, { 1, 0.9 } } -- the halo: the same streak, short and fat
	-- one streak of a mark: `long` in torso heights; it snaps from just over half length to full in two frames, holds,
	-- then fades
	local function streak(name: string, at: string, colour: string, long: number, extra: any): any
		local layer: any = {
			name = name,
			tex = Lib.PfStreak,
			at = at,
			orient = "along",
			size = { { 0, long * 0.55 }, { 0.085, long }, { 1, long } },
			life = { 0.38 },
			count = 1,
			colour = colour,
			bright = 2.4,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.45, 0 }, { 1, 1 } },
			speed = { 0.02 }, -- only so the streak has a direction to lie along
			spread = { 0, 0 },
			squash = THIN,
			z = 1.8,
		}
		for key, value in extra do
			layer[key] = value
		end
		return layer
	end
	-- the three marks of one set (`set` is 1 or 2: M1Play places anchors "mark<set><1..3>" side by side across the cut)
	local function marks(set: number, scale: number): { any }
		local layers = {}
		for i = 1, 3 do
			local at = "mark" .. set .. i
			local tag = " " .. set .. i
			local k = scale * (if i == 2 then 1 else 0.9) -- the middle mark is the longest
			table.insert(
				layers,
				streak("halo" .. tag, at, "claw", 2 * k, {
					bright = 2,
					emit = 1,
					transp = { { 0, 0.8 }, { 0.45, 0.8 }, { 1, 1 } },
					squash = FAT,
					z = 1.4,
				})
			)
			table.insert(
				layers,
				streak(
					"tail" .. tag,
					at,
					"clawDeep",
					2.75 * k,
					{ bright = 1.4, emit = 0.1, z = 1.6 }
				)
			)
			table.insert(layers, streak("hue" .. tag, at, "claw", 2.1 * k, {}))
			table.insert(
				layers,
				streak(
					"core" .. tag,
					at,
					"white",
					1.4 * k,
					{ bright = 4, emit = 1, z = 2, hot = true }
				)
			)
		end
		return layers
	end
	local function sparks(name: string, colour: string, count: number, cone: number): any
		return {
			name = name,
			tex = Lib.PfStreak,
			at = "cut",
			orient = "along",
			size = { { 0, 0.3, 0.04 }, { 0.1, 0.6, 0.08 }, { 0.45, 0.3, 0.05 }, { 1, 0 } },
			life = { 0.2, 0.34 },
			count = count,
			colour = colour,
			bright = if colour == "white" then 4 else 3,
			emit = if colour == "white" then 1 else 0.6,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 18, 30 },
			drag = 25,
			spread = { cone, cone },
			z = 1.5,
			hot = colour == "white",
		}
	end
	local function flash(scale: number): any
		return {
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.2 * scale }, { 1, 0.9 * scale } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 3,
			emit = 1,
			transp = { { 0, 0.5 }, { 1, 1 } },
			z = 1.9,
		}
	end
	-- WHAT SURROUNDS THE MARKS, from MilkCup-VFX's "Claw Slash VFX" read frame by frame (the owner on the marks alone:
	-- "the claws look nice but as vfx as a whole its a bit plain"). In that video a slash is: the thin lines through
	-- the target; a bright white spiky burst where the claws LEAVE it, two or three frames; a spray of thin sparks and
	-- small bits thrown onward from there, along the cut, for about six frames; dark specks among them; and a faint
	-- grey ghost of the sweep left hanging. Compared side by side: study/refs/vfx_m1/beast/claws/
	-- compare_full_milkcup_left_ours_right.jpg. M1Play gives the `exit` anchor: the far end of the cut.
	local function spray(name: string, colour: string, count: number, long: number): any
		return {
			name = name,
			tex = Lib.PfStreak,
			at = "exit",
			orient = "along",
			size = {
				{ 0, long * 0.5, 0.05 },
				{ 0.1, long, 0.12 },
				{ 0.5, long * 0.5, 0.06 },
				{ 1, 0 },
			},
			life = { 0.18, 0.36 },
			count = count,
			colour = colour,
			bright = if colour == "white" then 4 else 3,
			emit = if colour == "white" then 1 else 0.7,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 22, 46 },
			drag = 25,
			spread = { 30, 30 },
			squash = { { 0, -0.3 }, { 1, -0.3 } },
			z = 1.5,
			hot = colour == "white",
		}
	end
	local function bits(name: string, colour: string, count: number, emit: number): any
		return {
			name = name,
			tex = Lib.OffCenteredSpec17,
			at = "exit",
			size = { { 0, 0.08 }, { 0.2, 0.14, 0.05 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			count = count,
			colour = colour,
			bright = if emit > 0 then 3 else 1,
			emit = emit,
			speed = { 14, 36 },
			drag = 25,
			spread = { 35, 35 },
			z = 1.4,
		}
	end
	local function slash(): { any }
		local layers = marks(1, 1)
		table.insert(layers, flash(1))
		table.insert(layers, {
			-- the burst where the claws leave the body: under half size to full in a frame, gone in six
			name = "exit burst",
			tex = Lib.PfHitBurst,
			at = "exit",
			size = { { 0, 0.7 }, { 0.15, 1.5 }, { 1, 1.4 } },
			life = { 0.1 },
			count = 1,
			colour = "hot",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 0.6, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			hot = true,
		})
		table.insert(layers, spray("spray", "claw", 14, 0.7))
		table.insert(layers, spray("spray white", "white", 10, 0.6))
		table.insert(layers, bits("bits", "ember", 10, 0.7))
		table.insert(layers, bits("specks", "speck", 8, 0))
		table.insert(layers, {
			-- the grey ghost of the sweep: faint torn fog behind the marks, mostly see-through
			name = "ghost",
			tex = Lib.WispTornGrey,
			at = "cut",
			size = { { 0, 0.8 }, { 0.15, 1.3, 0.2 }, { 1, 1.3, 0.2 } },
			life = { 0.4, 0.55 },
			count = 3,
			colour = "smoke",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.55 }, { 0.5, 0.7 }, { 1, 1 } },
			speed = { 8, 12 },
			drag = 25,
			spread = { 40, 40 },
			rot = { -180, 180 },
			z = 0.3,
		})
		return layers
	end
	-- the last hit: two sets crossed, a quarter bigger, sparks all round, a few embers
	local function cross(): { any }
		local layers = marks(1, 1.25)
		for _, layer in marks(2, 1.25) do
			table.insert(layers, layer)
		end
		table.insert(layers, flash(1.4))
		table.insert(layers, {
			-- where the two cuts cross: the same spiky burst, bigger
			name = "cross burst",
			tex = Lib.PfHitBurst,
			at = "torso",
			size = { { 0, 0.9 }, { 0.15, 1.9 }, { 1, 1.8 } },
			life = { 0.12 },
			count = 1,
			colour = "hot",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 0.6, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			hot = true,
		})
		table.insert(layers, sparks("sparks", "white", 10, 180))
		table.insert(layers, sparks("sparks hot", "claw", 10, 180))
		table.insert(layers, {
			name = "specks",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.08 }, { 0.2, 0.14, 0.05 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			count = 10,
			colour = "speck",
			bright = 1,
			emit = 0,
			speed = { 14, 36 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.4,
		})
		table.insert(layers, {
			name = "embers",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.1 }, { 0.2, 0.22, 0.07 }, { 1, 0 } },
			life = { 0.4, 0.7 },
			count = 8,
			colour = "ember",
			bright = 2.5,
			emit = 0.6,
			speed = { 14, 30 },
			drag = 25,
			accel = Vector3.new(0, 5, 0),
			spread = { 180, 180 },
			z = 1.5,
		})
		return layers
	end
	-- The string agreed in the other session's plan ("11 Beast claw string"): left hand falling, right hand rising,
	-- left hand falling flatter; hit 4 was both hands in an X, and is now ONE right-hand overhead cut with more power
	-- (the owner, 2026-12-05: "just make it a regular one handed one but give it more power"), from upper right down to
	-- lower left, keeping the heavier layers. `angles`: the way each set's cut travels as the attacker sees it,
	-- degrees anticlockwise from their right (315 = from upper left down to lower right). `gap` and `lead` (torso
	-- heights): how far apart the three marks sit across the cut, and how far each is shifted along it.
	-- ONE list for every single cut: M1Fx keeps a pool of emitters per layer list, so a list each would keep four
	-- identical pools. Only the direction differs from hit to hit, and that is on the entry, not in the layers.
	local slashLayers = slash()
	Sets.Beast.cuts = {
		BstHit1 = { angles = { 315 }, gap = 0.32, lead = 0.2, layers = slashLayers },
		BstHit2 = { angles = { 135 }, gap = 0.32, lead = 0.2, layers = slashLayers },
		BstHit3 = { angles = { 340 }, gap = 0.32, lead = 0.2, layers = slashLayers },
		BstHit4 = { angles = { 225 }, gap = 0.36, lead = 0.2, layers = cross() },
	}
	-- any other M1 of the kit (the counter, the dash punch): M1Play gives it one cut straight across
	Sets.Beast.cuts.default = { angles = { 0 }, gap = 0.32, lead = 0.2, layers = slashLayers }
	Sets.Beast.hit = Sets.Beast.cuts.default.layers
	Sets.Beast.trail = nil
	Sets.Beast.swing = {}
end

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

-- DRAGON'S HIT (2026-12-05), from ONE reference, matched side by side: the owner's own still of an orange impact
-- (study/refs/vfx_m1/owner_stills/wisp_ref_1_orange_cracks.png; the comparison is kept beside the Dragon's references,
-- study/refs/vfx_m1/dragon/compare_dragon_v2_ref_left_ours_right.jpg).
-- The first try mixed that still with Azure Flames' last hit. The owner: "it looks pretty messy, some are so glowy
-- while the others just look like full plain colors ... its better to focus on just 1 at a time. when u start
-- combining them i notice that the result gets worse probably because the guidance gets blurry. restart!!"
-- WHAT THE STILL IS: a compact web of glowing orange cracks, brightest at its middle knot; a soft dark haze behind it
-- about twice as wide; two thin bright crescent arcs hugging it, one above and a doubled one at the lower left; small
-- orange spark dashes flung far outside. Every bright piece glows the same way; the haze is the only dark thing.
-- EVERY LAYER HAS A JOB: haze = the dark the glow sits on (without it the cracks wash out on the pale floor);
-- core glow and cracks = the core; the arcs = the rim; sparks = the flying pieces.
-- Still different from the still: its cracks are thicker with a hotter knot, and its top arc is shorter.
do
	local P = Sets.Dragon.palette
	P.ember = Color3.fromRGB(255, 96, 16) -- the deep orange of the arcs and sparks
	P.crack = Color3.fromRGB(255, 140, 30) -- the cracks: a little yellower, so the web reads brighter than the rim
	P.haze = Color3.fromRGB(26, 22, 22)
	local function arc(name: string, turn: number, wide: number, extra: any?): any
		local layer: any = {
			name = name,
			tex = Lib.Crescent19,
			at = "torso",
			size = { { 0, wide * 0.55 }, { 0.12, wide }, { 1, wide * 1.02 } },
			life = { 0.3 },
			count = 2,
			colour = "ember",
			bright = 2.4,
			emit = 0.9,
			transp = { { 0, 0 }, { 0.5, 0.05 }, { 1, 1 } },
			rot = { turn },
			z = 1.8,
		}
		for key, value in extra or {} do
			layer[key] = value
		end
		return layer
	end
	Sets.Dragon.hit = {
		{
			name = "haze",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.3 }, { 0.12, 2.1 }, { 1, 2.15 } },
			life = { 0.4 },
			count = 2,
			colour = "haze",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.2 }, { 0.5, 0.35 }, { 1, 1 } },
			z = 0.2,
		},
		{
			name = "core glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.5 }, { 0.12, 1 }, { 1, 1 } },
			life = { 0.3 },
			count = 1,
			colour = "ember",
			bright = 1.6,
			emit = 1,
			transp = { { 0, 0.35 }, { 0.5, 0.5 }, { 1, 1 } },
			z = 1.6,
		},
		{
			name = "cracks",
			tex = Lib.VsCrackWeb,
			at = "torso",
			size = { { 0, 0.45 }, { 0.12, 0.95 }, { 1, 0.95 } },
			life = { 0.3 },
			count = 2,
			colour = "crack",
			bright = 2.4,
			emit = 0.9,
			transp = { { 0, 0 }, { 0.5, 0.05 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			hot = true,
		},
		arc("arc top", 180, 1.5),
		arc("arc low", -55, 1.7),
		arc("arc low inner", -62, 1.5),
		{
			name = "sparks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.1, 0.02 }, { 0.1, 0.18, 0.05 }, { 0.6, 0.12, 0.03 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			count = 20,
			colour = "ember",
			bright = 3,
			emit = 0.9,
			speed = { 26, 70 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
		},
		-- the last hit (M1Fx also makes the whole hit a quarter bigger): a third arc on the right, and more sparks
		arc("arc right", 70, 1.9, { finisher = true }),
		{
			name = "more sparks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.12, 0.02 }, { 0.1, 0.22, 0.05 }, { 0.6, 0.14, 0.03 }, { 1, 0 } },
			life = { 0.35, 0.55 },
			count = 14,
			colour = "crack",
			bright = 3,
			emit = 0.9,
			speed = { 34, 80 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
		},
	}
end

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

-- BRUISER'S HIT (2026-12-05), from ONE reference: Heroes Battlegrounds' Human Architect, the only true stone M1 found
-- (study/refs/vfx_m1/bruiser/sheets/arch_h1..h4a; the comparison is kept there too).
-- WHAT THAT REFERENCE DOES: hits one to three are plain. The victim flashes white, a few thin white dashes fly out,
-- a thin arc opens round the body and small pale bits scatter; nothing says stone yet. THE LAST HIT is where the stone
-- is: dark, solid, sharp spikes burst out of the floor just behind the victim, leaning away from the blow, the tallest
-- about the victim's height; they stand for about a third of a second on a low skirt of dust and then go.
-- So the plain hit here is small and pale, and the kit's own piece is the spikes on the last hit. They are SOLID
-- (KitModels' erupt: Blender-made pieces that burst from the floor), placed by M1Play from `spikes` below.
-- A STAND-IN, said plainly: there is no stone spike piece yet, so these are the ice kit's spike meshes with their ice
-- skin taken off, in dark slate. A proper stone spike with its own Blender texture should replace them.
do
	local P = Sets.Bruiser.palette
	P.stone = Color3.fromRGB(52, 48, 52)
	P.dustSoft = Color3.fromRGB(150, 140, 130)
	-- the Quake's colours (Kits/KitFx): the warm wash over the floor, the glowing cracks and their hot middle, and
	-- the cream of its smoke
	P.wash = Color3.fromRGB(255, 120, 60)
	P.crack = Color3.fromRGB(255, 150, 30)
	P.crackHot = Color3.fromRGB(255, 225, 150)
	P.cream = Color3.fromRGB(245, 228, 196)
	Sets.Bruiser.hit = {
		{
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.5 }, { 1, 1.1 } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 3,
			emit = 1,
			transp = { { 0, 0.55 }, { 1, 1 } },
			z = 1.9,
		},
		{
			-- the small pale burst at the contact
			name = "pop",
			tex = Lib.PfHitBurst,
			at = "torso",
			size = { { 0, 0.6 }, { 0.12, 1.4 }, { 1, 1.4 } },
			life = { 0.18 },
			count = 1,
			colour = "hot",
			bright = 2.2,
			emit = 0.5,
			transp = { { 0, 0 }, { 0.6, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			hot = true,
		},
		{
			-- the thin arc round the body: two tapered arcs at their own turns, not a ring
			name = "arcs",
			tex = Lib.Crescent19,
			at = "torso",
			size = { { 0, 0.95 }, { 0.12, 1.7 }, { 1, 1.72 } },
			life = { 0.24 },
			count = 2,
			colour = "hot",
			bright = 2.4,
			emit = 0.8,
			transp = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 1.6,
		},
		{
			name = "dashes",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.4, 0.05 }, { 0.1, 0.85, 0.1 }, { 0.5, 0.45, 0.06 }, { 1, 0 } },
			life = { 0.2, 0.32 },
			count = 10,
			colour = "white",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 16, 24 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		{
			-- small sandy bits scattered with the dashes
			name = "grit",
			tex = Lib.OffCenteredSpec17,
			at = "torso",
			size = { { 0, 0.08 }, { 0.2, 0.16, 0.05 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			count = 8,
			colour = "light",
			bright = 2,
			emit = 0.4,
			speed = { 14, 30 },
			drag = 25,
			accel = Vector3.new(0, -6, 0),
			spread = { 180, 180 },
			z = 1.4,
		},
		-- the last hit: the dust skirt the spikes stand on (the spikes themselves are `spikes`, below)
		{
			name = "skirt",
			tex = Lib.WispTornGrey,
			at = "feet",
			size = { { 0, 0.8 }, { 0.15, 1.4, 0.2 }, { 1, 1.4, 0.2 } },
			life = { 0.45, 0.6 },
			count = 4,
			colour = "dustSoft",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.45 }, { 0.5, 0.6 }, { 1, 1 } },
			speed = { 8, 14 },
			drag = 25,
			spread = { 80, 80 },
			rot = { -180, 180 },
			z = 0.3,
			finisher = true,
		},
	}
	-- The spikes of the last hit. Each: which piece, how tall (studs), how far behind the victim and to the side
	-- (studs), how far it leans away from the blow (degrees), its turn, and its delay (seconds).
	Sets.Bruiser.spikes = {
		hold = 0.34,
		colour = P.stone,
		material = Enum.Material.Slate,
		pieces = {
			{
				name = "Ice_SpikeTall",
				tall = 5.2,
				back = 2.6,
				side = 0,
				lean = 26,
				yaw = 10,
				delay = 0,
			},
			{
				name = "Ice_SpikeThick",
				tall = 4,
				back = 1.7,
				side = 1.2,
				lean = 30,
				yaw = 70,
				delay = 0.02,
			},
			{
				name = "Ice_SpikeTall",
				tall = 3.4,
				back = 3.7,
				side = -1,
				lean = 34,
				yaw = 140,
				delay = 0.03,
			},
			{
				name = "Ice_SpikeThick",
				tall = 2.6,
				back = 1.3,
				side = -1.3,
				lean = 38,
				yaw = 200,
				delay = 0.05,
			},
		},
	}
end

return Sets
