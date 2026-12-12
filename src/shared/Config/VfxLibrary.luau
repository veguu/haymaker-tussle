--!strict
-- VfxLibrary - the library textures the game's effects may use, and nothing else (the owner, 2026-11-28: "no more
-- blender made vfx"; the art rules in CLAUDE.md: VFX only from the library). The tests refuse any M1 effect texture
-- that is not listed here (tests/M1Fx.spec.luau).
--
-- Each entry: its number in the library catalogue (design/kits/m1_vfx_blueprint_v1.md section 2; the picture wall
-- is rebuilt by tools/vfx_library_wall.md), where it comes from, the asset id, and its flipbook grid (cols x rows)
-- with the number of drawn frames. Sources: blue = slash blue place, fan = fancyslash, sav = ShapeAndValue, red =
-- redcube, sent = the owner's textures (assets/vfx_library/textures/README.md, uploaded at 1024 x 1024), lib = the
-- tutorial textures studied in the combat study (study/combat/03-speed-and-hitbox/src/shared/Config.luau, Lib*).

export type Texture = {
	n: number,
	source: string,
	name: string,
	id: string,
	cols: number,
	rows: number,
	frames: number,
}

local function t(
	n: number,
	source: string,
	name: string,
	id: number,
	cols: number,
	rows: number,
	frames: number
): Texture
	return {
		n = n,
		source = source,
		name = name,
		id = `rbxassetid://{id}`,
		cols = cols,
		rows = rows,
		frames = frames,
	}
end

local VfxLibrary: { [string]: Texture } = {
	-- crescents and slashes (flipbooks sweep through their own arc)
	Slash31 = t(26, "blue", "Slash31", 91842381194398, 4, 4, 16),
	Slash18 = t(28, "blue", "Slash18", 17069553571, 4, 4, 16),
	ShadedSlash43 = t(29, "blue", "Shaded Slash 43", 136470222168949, 4, 4, 16),
	ShadedSlash33 = t(30, "blue", "Shaded Slash 33", 95407544631692, 4, 4, 16),
	SmokeySlash1 = t(32, "blue", "Smokey Slash 1", 115519129367487, 4, 4, 16),
	Slash9 = t(34, "blue", "Slash9", 17069519875, 4, 4, 16),
	Slash28 = t(40, "blue", "Slash28", 99925185052573, 4, 4, 16),
	ShadedSlash50 = t(63, "blue", "Shaded Slash 50", 104817409304094, 4, 4, 16),
	ShadedSlash24 = t(75, "fan", "Shaded Slash 24", 104528372666221, 4, 4, 16),
	StylizedFireSlash = t(76, "fan", "Stylized Fire Slash", 124528317992705, 4, 4, 16),
	GlowingSlash = t(77, "fan", "Glowing Slash", 13580352351, 4, 4, 16),
	MediumGlowingDarkSlash = t(100, "fan", "Medium Glowing Dark Slash", 107491452097107, 4, 4, 16),
	ThickFlameSlash = t(209, "red", "Thick Flame Slash", 114761326987204, 4, 4, 16),
	CrescentOutlineFaint = t(
		263,
		"sent",
		"crescent_outline_faint_5x5_17f",
		127810472135500,
		5,
		5,
		17
	),
	CrescentArcGradient = t(
		276,
		"sent",
		"crescent_arc_gradient_4x3_12f",
		102828808511049,
		4,
		3,
		12
	),
	CrescentSplatInk = t(284, "sent", "crescent_splat_ink_4x4_16f", 138819274257146, 4, 4, 16),
	SlashCrescentCyan = t(302, "sent", "slash_crescent_cyan_3x4_12f", 118040694963763, 3, 4, 12),
	-- single-image crescents and wind arcs
	Crescent19 = t(14, "blue", "Crescent19", 17388365582, 1, 1, 1),
	Wind5 = t(31, "blue", "Wind5", 102374151967894, 1, 1, 1),
	Wind7 = t(37, "blue", "Wind7", 115178122155246, 1, 1, 1),
	Wind2 = t(39, "blue", "Wind2", 82525068951507, 1, 1, 1),
	Wind34 = t(98, "fan", "Wind34", 100113424383392, 1, 1, 1),
	-- specks, sparks, streaks
	Spec7 = t(1, "blue", "Spec7", 16879578139, 8, 8, 64),
	Spec38 = t(16, "blue", "Spec38", 16879836402, 1, 1, 1),
	OffCenteredSpec17 = t(41, "blue", "OffCentered Spec 17", 13887114225, 1, 1, 1),
	GlowingEmbers = t(154, "sav", "glowing embers 4x4", 80656721027970, 4, 4, 16),
	SmallEmberSpecs = t(158, "sav", "small ember specs", 88848729824097, 1, 1, 1),
	CapsuleStreak = t(291, "sent", "capsule_streak_white_4x5_20f", 133347955337048, 4, 5, 20),
	LibLight = t(312, "lib", "Ampro Light", 16010390262, 1, 1, 1),
	LibSpark = t(317, "lib", "Yona Sparks", 6763809313, 1, 1, 1),
	SpeedLines = t(141, "sav", "Speed lines", 73607860120690, 4, 4, 16),
	-- stars, flares, glints, lines
	Flare134New = t(18, "blue", "Flare134New", 90246218106752, 1, 1, 1),
	Impact34 = t(46, "blue", "Impact34", 16892294888, 1, 1, 1),
	Star149 = t(69, "blue", "Star149", 13908198788, 1, 1, 1),
	Impact40 = t(89, "fan", "Impact40", 16892332741, 1, 1, 1),
	Star113 = t(124, "Jax", "Star113", 14590086212, 1, 1, 1),
	OdinOs8 = t(148, "sav", "OdinOs_8", 136040076370041, 1, 1, 1),
	Impact46 = t(157, "sav", "Impact46", 16997072742, 1, 1, 1),
	Flare141New = t(169, "sav", "Flare141New", 17230437889, 1, 1, 1),
	SparkleThin = t(295, "sent", "sparkle_thin_4x4_16f", 72742883693295, 4, 4, 16),
	SparkleBold = t(296, "sent", "sparkle_bold_4x4_14f", 72032077443586, 4, 4, 14),
	LensGlint = t(297, "sent", "lens_glint_white", 110378744826949, 1, 1, 1),
	LibLensLine = t(315, "lib", "Yona Lines", 7845168136, 1, 1, 1),
	LibGlow = t(321, "lib", "Twist glow", 187823474, 1, 1, 1),
	-- bursts and impacts
	CartoonyShardsImpact = t(228, "red", "Cartoony Shards Impact", 131725470525741, 4, 4, 16),
	StrangeOverlayShards = t(48, "blue", "Strange Overlay Shards", 16015157826, 4, 4, 16),
	StarChunkShaded = t(282, "sent", "star_chunk_shaded_4x4_15f", 110318649239439, 4, 4, 15),
	SplashPetals = t(306, "sent", "splash_petals_white_5x5_24f", 127982287339205, 5, 5, 24),
	-- rings
	RingBurstTwotone = t(266, "sent", "ring_burst_twotone_4x4_14f", 87771390887876, 4, 4, 14),
	RingBurstInk = t(267, "sent", "ring_burst_ink_4x4_14f", 135549114403954, 4, 4, 14),
	RingGlowWhite = t(287, "sent", "ring_glow_white", 133262637356604, 1, 1, 1),
	LibWindC = t(309, "lib", "Ampro Wind1", 13832097149, 1, 1, 1),
	LibWindTorn = t(311, "lib", "Ampro Wind2", 14858385745, 1, 1, 1),
	LibRing = t(316, "lib", "Yona Ring", 7919579655, 1, 1, 1),
	LibShockFlip = t(319, "lib", "Yona ShockWave", 16477162837, 4, 4, 16),
	-- smoke, dust, debris, fire
	SmokeInkBurst = t(261, "sent", "smoke_ink_burst_5x5_22f", 118323392249646, 5, 5, 22),
	SmokeSwirlPale = t(262, "sent", "smoke_swirl_pale_5x5_21f", 127346842015788, 5, 5, 21),
	GroundDustWide = t(271, "sent", "ground_dust_wide_5x5_24f", 112811213614302, 5, 5, 24),
	WispTornGrey = t(280, "sent", "wisp_torn_grey_4x4_10f", 139731261840959, 4, 4, 10),
	WispTinyDark = t(289, "sent", "wisp_tiny_dark_8x8_55f", 105652371201474, 8, 8, 55),
	SmokePuffRing = t(300, "sent", "smoke_puff_ring_white_6x3_18f", 91310776341435, 6, 3, 18),
	FlameTongue = t(265, "sent", "flame_tongue_4x4_11f", 139800898359414, 4, 4, 11),
	Rock6 = t(167, "sav", "Rock6", 85403020583447, 2, 2, 4),
	-- trails (Trail textures)
	TrailFullWind2 = t(68, "blue", "BeamFull wind 2", 14050906710, 1, 1, 1),
	TrailSideways2 = t(144, "sav", "BeamSideways Trail 2", 6203493685, 1, 1, 1),

	-- VFX STUDIO's library (the owner's plugin, 2026-12-02: "eclipse and vfx studio probably have all that covered"),
	-- picked for the remade elemental kits from a picture board in Studio (design/kits/elemental_kits_blueprint_v1.md).
	-- Numbered from 1001 so they never meet the old catalogue. Grids as VFX Studio reports them (4 = 4x4, 8 = 8x8).
	VsFlamePuffs = t(
		1001,
		"vfxstudio",
		"Constant flame [Flipbook Particle]",
		12360893247,
		4,
		4,
		16
	),
	VsFlameBurst = t(1002, "vfxstudio", "Flame burst flipbook particle", 12360899465, 4, 4, 16),
	VsPuffExplosion = t(1003, "vfxstudio", "Images/explosion", 124269383519639, 4, 4, 16),
	VsFlameWisps = t(1004, "vfxstudio", "Images/Flame Aura8", 72365776684661, 1, 1, 1),
	VsFireTrail = t(1005, "vfxstudio", "Images/Fire_Stylized_Trail_01", 15938018250, 1, 1, 1),
	VsShardBurst = t(1006, "vfxstudio", "Images/ShardFB22", 97706064767433, 4, 4, 16),
	VsShardBurst2 = t(
		1007,
		"vfxstudio",
		"Images/diff_angle_fire_shard_nice_00000",
		15730376453,
		4,
		4,
		16
	),
	VsSharpShard = t(1008, "vfxstudio", "Images/Shard with sharp edge", 7483357409, 1, 1, 1),
	VsSnowflake = t(1009, "vfxstudio", "PARTICE Snowflake", 242837894, 1, 1, 1),
	VsSpikeBurst = t(1010, "vfxstudio", "Images/WindImpact2", 18326080169, 4, 4, 16),
	VsCrescents = t(1011, "vfxstudio", "Images/Wind3 (2)", 14129982189, 4, 4, 16),
	VsGroundWind = t(1012, "vfxstudio", "Images/GroundWind", 13131393513, 1, 1, 1),
	VsCloud = t(1013, "vfxstudio", "Tornado particle", 3318493505, 1, 1, 1),
	VsSmokeRings = t(1014, "vfxstudio", "CircularSmoke", 13494950328, 4, 4, 16),
	VsScratch = t(1015, "vfxstudio", "Images/scratch_01", 7216852545, 1, 1, 1),
	VsDiamondStreak = t(1016, "vfxstudio", "Claw trail", 11636552631, 1, 1, 1),
	VsCartoonSmoke = t(
		1017,
		"vfxstudio",
		"Cartoony smoke [Flipbook Particle]",
		11632052078,
		8,
		8,
		64 -- 8x8: VFX Studio lists grid 8 and the sheet shows 8 puffs a row (was 4, 4, 16)
	),
	VsDust = t(1018, "vfxstudio", "Images/Dust", 105131408419595, 8, 8, 64),
	VsSparkles = t(1019, "vfxstudio", "Images/sparkle_flip", 115317702570755, 4, 4, 16),
	VsLongStar = t(1020, "vfxstudio", "Images/SparkLong", 15785273325, 1, 1, 1),
	VsConfetti = t(1021, "vfxstudio", "Images/confetti", 16031549988, 1, 1, 1),
	VsFeathers = t(1022, "vfxstudio", "Images/Feathers_01 (1)", 15810941644, 2, 2, 4),
	VsRocks = t(1023, "vfxstudio", "Images/rocks", 12181028481, 2, 2, 4),
	VsDebris = t(1024, "vfxstudio", "Debris1", 15553173363, 4, 4, 16),
	VsCrack = t(1025, "vfxstudio", "Images/Crack (2)", 70529348714314, 4, 4, 16),
	VsRingShock = t(1026, "vfxstudio", "Images/RingShockwave4x4", 17612131224, 4, 4, 16),
	-- Redo v2 (2026-12-03), picked by sight from a Studio board against the ground-slam references (HBG's crater,
	-- the "Ground Slam" showcase jLa_4IxpUxc: puffy shaded smoke and glowing floor cracks).
	VsCloudPuffs = t(1027, "vfxstudio", "Images/cloudsdust", 12447064407, 4, 4, 16), -- shaded cartoon cloud puffs
	UniqueFire = t(1030, "blue", "Unique Fire Explosion", 86644934246125, 4, 4, 16), -- flames that break apart
	VsCrackWeb = t(1029, "vfxstudio", "Images/Crack_16_Big_01", 93520831389146, 1, 1, 1), -- bright spider-web cracks
	-- The drawings of the practice impact (study/masterclass/tools/fx_impact.py, after the Jaxelos hit in the owner's
	-- downloads), used by the Boxer's M1 hit. Numbered from 1101.
	-- The Boxer's simple hit (2026-12-04): the centre the owner picked from the board of sixteen (number 10), number
	-- 932 on the vault's VFX Studio sheets: four drawings of a spiky burst that fills, thins to lines and ends as dust.
	VsNeedleBurst = t(1032, "vfxstudio", "932", 16504055084, 2, 2, 4),
	-- Frost's star (2026-12-04): a star of many thin uneven rays, like the one-frame star of Frigid Rush's hits.
	VsRayStar = t(1033, "vfxstudio", "pureblast", 2512988643, 1, 1, 1),
	-- The Boxer's burst (2026-12-05): four chunky, blunt, spiky blast drawings (the owner's pick 9 from the board).
	ImpactPow = t(1034, "blue", "Impact15", 12800351103, 2, 2, 4),
	-- The dizzy stars of a broken guard (2026-12-05): one solid five-point star, the cartoon kind. Number 2169 on the
	-- vault's VFX Studio sheets. The owner, of the four-point star used first: "i dont think the star texture is right".
	VsStarFive = t(1035, "vfxstudio", "Images/shape_star_1", 12362715122, 1, 1, 1),
	-- The push dash's wake (2026-12-11, design/push-dash-restart/dash-floor-plan-draft.md, layer 3): a soft see-through
	-- smoke band on a clear ground, its length along the picture's height as a trail wants it. Number 3387 on the
	-- vault's VFX Studio sheets; picked from the sheets (3387, 3388, 3464, 1990, 4020) before the Studio board.
	VsSmokeTrail = t(1036, "vfxstudio", "Images/Smoke_Trail_04_centerfade", 15488087736, 1, 1, 1),
	-- The wall stick (2026-12-11, design/push-dash-restart/wall-stick-plan-draft.md, from ox-UqSuAV4w 3:51.767), picked by
	-- picture from the whole VFX Studio catalogue (the sheet numbers are 4092, 4368, 108, 4283; fallbacks 4700, 3474).
	VsWallHole = t(1037, "vfxstudio", "Images/Abyss_Ground_01", 71146205854637, 1, 1, 1), -- black disc, ragged rim
	VsWallLip = t(1038, "vfxstudio", "Images/Crater", 8172249266, 1, 1, 1), -- white jagged ring of points
	VsWallShards = t(
		1039,
		"vfxstudio",
		"Images/4x4_Hand_Drawn_Shards (1)",
		106607960731042,
		4,
		4,
		16
	), -- crisp shards
	VsWallChips = t(1040, "vfxstudio", "Images/debris6alt", 79288171292319, 1, 1, 1), -- two or three small slivers
	VsWallLipRubble = t(1041, "vfxstudio", "Images/Wavy_Ground_Crack_1", 96277359307961, 1, 1, 1), -- fallback lip
	VsWallSlabQuad = t(1042, "vfxstudio", "Images/OffsetDebris", 16411214655, 1, 1, 1), -- fallback slab
	-- From the pro M1 hit effects in the owner's downloads (2026-12-05; vault "M1 Hit Effects - Study of the Owner's
	-- References and Four Opened Pro Files"). Numbered from 1201.
	PfHitBurst = t(1201, "downloads", "TSBG HitEffect1 hit", 10198439352, 4, 4, 16), -- a small star burst, played once
	PfStreak = t(1202, "downloads", "TSBG HitEffect1 Shardes", 7994629137, 1, 1, 1), -- one thin streak, lying along X
	PfChunkStar = t(1203, "downloads", "battlegrounds MainHit Smol", 10310285221, 1, 1, 1), -- chunky eight-point star
	PfThinRing = t(1204, "downloads", "battlegrounds MainHit Ring", 1084991215, 1, 1, 1), -- thin ring, fine radial texture
	PfSparkle = t(1205, "downloads", "battlegrounds MainHit Sparkles", 10310289435, 1, 1, 1), -- small four-point star
	PfCrack = t(1206, "downloads", "battlegrounds MainHit Crack", 10516131606, 1, 1, 1), -- spiky burst with crack tendrils
	PfFire50 = t(1207, "downloads", "redcube Fire50", 16860461660, 4, 4, 16), -- a flame that plays once
	-- The artists' own fire, from the originals in Fx/Pack (2026-12-11), numbered from 1301: the flame of "flame spell
	-- os" (FirePillar.rbxm, emitter "Fire9"), already shipped there; the body of Flashover's burning fist
	-- (design/kits/plans_v2/flashover_fist_fire_plan.md, section 5). Grid as the artist's emitter sets it.
	PackFire9 = t(1301, "pack", "FlameSpell Fire9", 16845480590, 4, 4, 16),
	MxGlow = t(1101, "masterclass", "soft glow", 284205403, 1, 1, 1),
	MxBurstA = t(1102, "masterclass", "impact burst A", 115257157082446, 4, 4, 16),
	MxBurstB = t(1103, "masterclass", "impact burst B", 13736993818, 4, 4, 16),
	MxBurstC = t(1104, "masterclass", "impact burst C", 12385813444, 1, 1, 1),
	MxSpikes = t(1105, "masterclass", "thrown spikes", 129378836572027, 4, 4, 16),
	MxSpeck = t(1106, "masterclass", "speck", 13047163430, 1, 1, 1),
	MxSmokeRollA = t(1107, "masterclass", "rolling smoke A", 16867375106, 4, 4, 16),
	MxSmokeRollB = t(1108, "masterclass", "rolling smoke B", 135225004857852, 4, 4, 16),
	-- The Trickster bombs' blast (design/kits/plans_v2/research/trickster_bomb_studio_prep.md: VFX Studio pictures,
	-- none used by another piece). Numbers are the catalogue's.
	BombFireLobes = t(1253, "vfxstudio", "fire_push_out_explode", 82201938834946, 4, 4, 16),
	BombFireCore = t(983, "vfxstudio", "explosionfire", 16924518099, 2, 2, 4),
	BombHaze = t(335, "vfxstudio", "realistic smoke that tears apart", 11989899750, 4, 4, 16),
	BombArc = t(3331, "vfxstudio", "brush arc, black with white hairs", 15149886056, 1, 1, 1),
	BombEmbers = t(1244, "vfxstudio", "scattered red-orange dots", 81341549421996, 4, 4, 16),
	BombScorch = t(
		610,
		"vfxstudio",
		"crater-dissolve, cracked crater mark that dissolves",
		13452217224,
		4,
		4,
		16
	),
}

return VfxLibrary
