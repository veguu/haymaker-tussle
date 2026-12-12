--!strict
-- MapEnvironments - every arena's environment, as plain editable data. HAND-WRITTEN (not generated).
--
-- HOW IT'S USED: MapService (server) decides which map is active; EnvironmentController (client) reads the
-- active map's entry here, merges it over `Default` (Core/Environment.resolve) and applies it through
-- EnvironmentKit. The lobby shares the result, because Lighting is one per client.
--
-- ADDING A MAP: add an entry to `Maps` with its id (the same id used in GameConfig.Maps.Rotation), then
--   1. put its imported model at ServerStorage.HT_Maps.<id> (a Model, pivot = the arena's centre on the
--      surface); until then a coloured stand-in floor (`standIn`) is built instead;
--   2. optionally put cloud meshes at ReplicatedStorage.HT_MapAssets.<id>.Clouds (children named like the
--      cloud entries, e.g. "Cloud_1"); without them the clouds are built from rounded parts;
--   3. give it an `environment` holding only what differs from `Default`;
--   4. run `lune run test`: tests/Environment.spec checks every cloud's whole drift path stays clear of the
--      lobby's view of the arena, the fighting space and the sight lines to the landmarks, and that the
--      drifting leaves stay out of the fighting space.
--
-- UNITS: positions are studs RELATIVE TO THE ARENA'S CENTRE ON ITS SURFACE (Roblox axes: +Y up, the lobby
-- is on +Z). Colours are { r, g, b } 0-255. Angles in degrees. Times in seconds.
-- The sun's direction comes from `clockTime` + `latitude` (Roblox has no free azimuth): with these maps'
-- latitudes, noon puts the sun on +Z, behind the lobby; later in the day swings it toward -X.

export type Colour = { number }

local MapEnvironments = {}

-- The shared sunny sky every map starts from. Keep overall brightness and the blue sky close to this on
-- every map, so the maps read as one world.
MapEnvironments.Default = {
	sun = {
		clockTime = 15.0,
		latitude = 50,
		colour = { 255, 234, 208 }, -- Lighting.ColorShift_Top: the sunlight's warmth
		brightness = 2.2,
	},
	ambient = {
		ambient = { 88, 98, 122 }, -- shade colour: a little cool, so shadows stay colourful
		outdoor = { 114, 126, 154 }, -- held at least as bright as `ambient`, per channel
		bottom = { 18, 22, 16 }, -- Lighting.ColorShift_Bottom: a faint bounce from below
		shadowSoftness = 0.32,
		diffuse = 0.4, -- EnvironmentDiffuseScale: sky light in the shade
		specular = 0.12,
	},
	exposure = -0.15,
	grade = { brightness = 0, contrast = 0.12, saturation = 0, tint = { 255, 253, 248 } },
	bloom = { intensity = 0.35, size = 24, threshold = 1.6 }, -- threshold above 1: white surfaces don't glow
	sunRays = { intensity = 0.015, spread = 0.12 },
	atmosphere = {
		density = 0.22,
		offset = 0.2,
		colour = { 199, 222, 247 },
		decay = { 124, 164, 214 },
		glare = 0,
		haze = 0.4,
	},
	-- THE SKY (owner 2026-11-26: "i dont like how the sky is splitn betwee two colors"): the place's photo sky had an
	-- ocean under the horizon; a plain gradient instead (design/maps/suite/sky_and_shadow_images.py: deep blue overhead,
	-- pale at the horizon, the same pale haze below it), so the horizon never splits. On every map.
	sky = {
		sunAngularSize = 11,
		textures = {
			side = "rbxassetid://97101757266736",
			up = "rbxassetid://117323388355592",
			down = "rbxassetid://130411038001935",
		},
	},
	-- THE DISTANCE BLUR (owner 2026-11-26: "some sort of blur in the distance so it makes the isaldns from far out hard
	-- to see, this should apply to everything"): sharp to `inFocusRadius` studs from the camera (the arena), softening
	-- past it (the islands). Off on phones (phone = false): a full-screen blur costs them most; the haze still softens
	-- the islands there.
	blur = { farIntensity = 0.4, focusDistance = 0, inFocusRadius = 220, phone = false },
	-- One wind per map: grass sways with it (gusts roll across the meadow along it), clouds sway along it,
	-- leaves drift with it, and Workspace.GlobalWind is set from it (particles, terrain decoration).
	wind = {
		direction = { 1, 0.3 }, -- flat x, z; normalised in code
		lean = 0.09, -- a blade tip's steady push downwind, studs per stud of blade height
		strength = 0.3, -- a gust's extra push, studs per stud of blade height
		gustLength = 40, -- studs between gust bands
		gustSeconds = 4, -- how long a gust band takes to pass a point
		flutter = 0.05, -- small fast shiver, studs per stud of height
		flutterSeconds = 1.2,
		global = 6, -- Workspace.GlobalWind speed
	},
	clouds = {
		top = { 252, 253, 255 },
		under = { 206, 224, 246 }, -- pale blue
		-- far clouds lose contrast: the underside is blended toward the top, both toward the sky haze
		fadeStart = 350,
		fadeEnd = 1100,
		fadeMost = 0.6,
		list = {},
	},
	motes = { list = {} },
	scenery = { bob = {} },
	-- What the cloud check protects from the gameplay camera, besides the fighting space.
	landmarks = {},
	standIn = { floor = { 110, 168, 92 }, ring = { 236, 236, 228 } },
}

-- Cloud entry: x, y, z (centre), length (studs), kind "compact" | "stretched", heading (degrees, from +X
-- toward +Z), sway (studs, each way along the wind), period (seconds per sway), phase (0-1).
-- Mote spot: x, y (top of the fall), z, radius, count, kind "leaf" | "petal", colours, fall (studs).
-- Wind: see Default.wind.
-- Bob: match (Lua pattern on part names in the map model; outline/twin names ending _Line follow their
-- owner), rise (studs, each way), period, sway (studs along the wind).

MapEnvironments.Maps = {
	kitestead = {
		name = "Kitestead",
		model = "Kitestead",
		environment = {
			-- a warmer, lower afternoon sun raking across the beams and painted plank ends
			sun = { clockTime = 15.6, latitude = 52, colour = { 255, 224, 184 }, brightness = 2.15 },
			ambient = {
				ambient = { 92, 90, 104 },
				outdoor = { 122, 118, 132 },
				bottom = { 28, 20, 12 },
				shadowSoftness = 0.3,
			},
			exposure = -0.12,
			grade = { saturation = 0, contrast = 0.13, tint = { 255, 250, 242 } },
			atmosphere = { colour = { 205, 222, 242 }, decay = { 140, 166, 206 } },
			wind = { direction = { -0.4, 1 } },
			clouds = {
				list = {
					{
						x = 520,
						y = 110,
						z = -300,
						length = 110,
						kind = "stretched",
						heading = 70,
						sway = 30,
						period = 170,
						phase = 0.3,
					},
					{
						x = -620,
						y = 140,
						z = -320,
						length = 130,
						kind = "compact",
						heading = 0,
						sway = 30,
						period = 150,
						phase = 0.7,
					},
					{
						x = 120,
						y = 280,
						z = -820,
						length = 140,
						kind = "stretched",
						heading = 80,
						sway = 40,
						period = 210,
						phase = 0.1,
					},
					{
						x = -520,
						y = 90,
						z = 300,
						length = 100,
						kind = "compact",
						heading = 0,
						sway = 25,
						period = 140,
						phase = 0.55,
					},
					{
						x = 420,
						y = 200,
						z = 540,
						length = 120,
						kind = "stretched",
						heading = 60,
						sway = 30,
						period = 180,
						phase = 0.9,
					},
				},
			},
			motes = { list = {} }, -- no vegetation on the raft: no leaves
			scenery = {
				bob = {
					{ match = "^Sight_KiteLoftKites", rise = 2, period = 7, sway = 3 },
					{ match = "^Kite", rise = 1.5, period = 6, sway = 2 },
				},
			},
			landmarks = {
				{ name = "Kite train", x = 760, y = 130, z = 90, radius = 120 },
				{ name = "Kite loft", x = -560, y = 60, z = -60, radius = 90 },
			},
			standIn = { floor = { 176, 128, 82 }, ring = { 236, 200, 92 } },
		},
	},
	saltcrest = {
		name = "Saltcrest",
		model = "Saltcrest",
		environment = {
			-- clear, cooler coastal light from a high sun, so the tiles' glaze and the stone stay crisp
			sun = { clockTime = 13.4, latitude = 45, colour = { 255, 246, 232 }, brightness = 2.2 },
			ambient = {
				ambient = { 88, 102, 124 },
				outdoor = { 116, 134, 160 },
				bottom = { 14, 22, 26 },
				shadowSoftness = 0.36,
			},
			exposure = -0.18,
			grade = { saturation = -0.02, contrast = 0.11, tint = { 250, 253, 255 } },
			atmosphere = {
				density = 0.2,
				haze = 0.3,
				colour = { 196, 224, 250 },
				decay = { 118, 166, 220 },
			},
			wind = { direction = { 1, -0.2 } },
			clouds = {
				list = {
					{
						x = -600,
						y = 130,
						z = -360,
						length = 120,
						kind = "stretched",
						heading = -5,
						sway = 35,
						period = 170,
						phase = 0.2,
					},
					{
						x = 560,
						y = 170,
						z = -520,
						length = 130,
						kind = "compact",
						heading = 0,
						sway = 30,
						period = 160,
						phase = 0.65,
					},
					{
						x = 650,
						y = 110,
						z = 200,
						length = 100,
						kind = "compact",
						heading = 0,
						sway = 25,
						period = 150,
						phase = 0.4,
					},
					{
						x = -240,
						y = 290,
						z = -880,
						length = 150,
						kind = "stretched",
						heading = 10,
						sway = 40,
						period = 220,
						phase = 0.85,
					},
				},
			},
			motes = { list = {} }, -- the plaza's only greenery is far below the view: no leaves
			scenery = { bob = {} },
			landmarks = {
				{ name = "Net rock", x = 30, y = -100, z = -380, radius = 60 },
			},
			standIn = { floor = { 120, 186, 176 }, ring = { 242, 236, 222 } },
		},
	},
	-- THE LOBBY'S OWN STATE (2026-11-13): not an arena. `lobby = true` means MapService shows no geometry for
	-- it; it is what's active between rounds (GameConfig.Maps.LobbyMap), so the cliffside courtyard gets its own
	-- golden-hour light once the finished arena has gone. Never put it in Maps.Rotation.
	lobby = {
		name = "Cliffside Courtyard",
		lobby = true,
		-- its music, the whole time it is up (2026-12-11; Config/LobbySounds, played by Shared/MapSounds)
		sounds = { data = "LobbySounds" },
		environment = {
			-- golden hour: a low, warm sun from the lobby's left (late clock time swings it toward -X), long
			-- readable shadows, shade that leans violet so lit and shaded stone separate by hue, a warm haze
			-- toward the horizon. Exposure near neutral: the pale paving must not blow out.
			-- ui-20f, later 2026-11-19 (owner: recolour the lobby with the UI's new palette, "not girlish", "flows
			-- well"): between the first golden hour and the pastel pass. A warm, slightly high sun, slate (not
			-- lavender) shade, a warm cream haze. The pastel pass had: sun 16.0 { 255, 236, 222 } 2.2; ambient
			-- { 166, 156, 180 } / { 194, 184, 204 } / { 84, 70, 92 }; haze { 250, 232, 238 } / { 252, 214, 226 }.
			-- The first golden hour: sun 16.55 { 255, 206, 150 } 2.6; ambient { 138, 126, 142 } / { 172, 158, 166 }.
			-- RETRO COMIC (ui-22a, 2026-11-20): a crisp bright day, whiter sun, cool navy shade, clearer air, a
			-- little more colour and contrast. The ui-20f values: sun 16.2 { 255, 222, 186 } 2.4; ambient
			-- { 150, 146, 160 } / { 184, 178, 184 } / { 62, 52, 50 }; grade 0.04 / 0.1; haze { 252, 234, 214 }.
			sun = { clockTime = 15.6, latitude = 50, colour = { 255, 238, 214 }, brightness = 2.6 },
			ambient = {
				ambient = { 146, 152, 172 },
				outdoor = { 180, 186, 200 },
				bottom = { 54, 56, 66 },
				shadowSoftness = 0.3,
				diffuse = 0.5,
				specular = 0.1,
			},
			exposure = -0.05,
			grade = {
				saturation = 0.1,
				contrast = 0.12,
				brightness = 0,
				tint = { 255, 250, 242 },
			},
			bloom = { intensity = 0.35, size = 28, threshold = 1.4 },
			sunRays = { intensity = 0.03, spread = 0.16 },
			atmosphere = {
				density = 0.2,
				offset = 0.25,
				colour = { 236, 240, 250 },
				decay = { 232, 222, 210 },
				glare = 0.1,
				haze = 0.7,
			},
			wind = {
				direction = { 1, 0.3 },
				lean = 0.07,
				strength = 0.22,
				gustLength = 42,
				gustSeconds = 5,
				flutter = 0.04,
			},
			clouds = {
				top = { 255, 236, 212 },
				under = { 238, 172, 150 }, -- lit from below the horizon: peach undersides
				list = {},
				drift = {
					span = 3000,
					speed = 4.5,
					edge = 0.14,
					acrossJitter = 60,
					yJitter = 25,
					sizeJitter = 0.15,
					headingJitter = 20,
					rise = 6,
					risePeriod = 90,
					lanes = {
						{
							across = -950,
							y = 300,
							length = 160,
							speed = 0.9,
							phase = 0.75,
							stretched = 0.7,
						},
						{
							across = 650,
							y = 185,
							length = 140,
							speed = 1.0,
							phase = 0.2,
							stretched = 0.6,
						},
						{
							across = 800,
							y = 210,
							length = 150,
							speed = 0.9,
							phase = 0.65,
							stretched = 0.7,
						},
						{
							across = 1100,
							y = 270,
							length = 150,
							speed = 0.85,
							phase = 0.4,
							stretched = 0.6,
						},
						{
							across = -600,
							y = 210,
							length = 140,
							speed = 1.0,
							phase = 0.05,
							stretched = 0.6,
						},
						{
							across = -600,
							y = 240,
							length = 130,
							speed = 1.0,
							phase = 0.55,
							stretched = 0.7,
						},
						{
							across = -800,
							y = 270,
							length = 150,
							speed = 0.85,
							phase = 0.3,
							stretched = 0.6,
						},
					},
				},
			},
		},
	},
}

-- MAP 1 OF THE ARENA SUITE, "Grassy Plains" (owner brief 2026-11-20; design/maps/suite/meadow.py): Gnomon revamped.
-- A CIRCLE of radius 180 since 2026-11-22 (owner: "more circle than oval"; his size), no obstacles, and since 2026-11-26
-- the old Gnomon pond in its middle (`pond` below),
-- floating in open sky with floating islands for a background. The ONLY map in the rotation since 2026-11-26 (owner: "Only Map 1",
-- until the other maps are rebuilt); until its model is at ServerStorage.HT_Maps.Meadow a stand-in floor is built.
-- Gnomon's light, but clearer air: the fresh review (2026-11-22) found the game milky and the floor pale next to the
-- Blender look, and the haze line under the arena reading as a sea.
-- Map 1's light, sky, clouds and wind. They were the old Gnomon map's (Map 1 is Gnomon revamped) and live here since the
-- old Gnomon was deleted from the game (owner 2026-11-26: "just delte the old one from everything too"): the values are
-- Gnomon's exactly, then Map 1's own clearer air below.
local meadowEnvironment = {
	-- fresh greens, gently warm sun low over the lobby's left shoulder (azimuth -55, elevation 38) so
	-- the cliff's layers, the islets and the tufts model in light and shade; soft cool shade.
	-- Tuned 2026-11-10 from the gameplay camera and lobby spawn on the reworked island (no outlines).
	-- Sunny grass pass (2026-11-11): modest saturation lift, clear greens, and a gentle
	-- sun, lighter and softer shade, a little more haze; the sky is kept blue (desaturating further
	-- turned it grey).
	-- LIGHTING PASS 2026-11-12 (user brief, five references: bright airy daylight with warm sun, cool readable
	-- shade and gentle distance haze). The sun is higher and warmer and the shade cooler and bluer, so lit and
	-- shaded sides separate by hue as well as value; a soft shadow edge; more sky light in the shade so it stays
	-- readable; exposure near neutral (no global brightening); the atmosphere's haze is raised and its offset
	-- pushed out, so the battlefield stays clear while the distant islets soften toward the sky colour; very
	-- light bloom with a threshold above 1, so white flowers, pale rocks and clouds keep their detail.
	sun = { clockTime = 14.6, latitude = 50, colour = { 255, 234, 204 }, brightness = 2.45 },
	ambient = {
		ambient = { 98, 114, 146 },
		outdoor = { 124, 142, 178 },
		bottom = { 26, 34, 20 },
		shadowSoftness = 0.38,
		diffuse = 0.55,
		specular = 0.08,
	},
	exposure = 0,
	grade = {
		saturation = 0.02,
		contrast = 0.16,
		brightness = 0,
		tint = { 255, 252, 246 },
	},
	bloom = { intensity = 0.3, size = 28, threshold = 1.35 },
	sunRays = { intensity = 0.02, spread = 0.12 },
	atmosphere = {
		density = 0.3,
		offset = 0.3,
		colour = { 206, 228, 250 },
		decay = { 150, 186, 232 },
		glare = 0.15,
		haze = 1.3,
	},
	-- a summer breeze across the meadow from the lobby's left. Raised 2026-11-10 (user: "too subtle",
	-- wanted "a teeny bit stronger"): about half again the lean and gusts, a livelier shiver, gust
	-- bands passing a little faster so the waves read across the meadow.
	wind = {
		direction = { 1, 0.3 },
		lean = 0.09,
		strength = 0.3,
		gustLength = 42,
		gustSeconds = 4,
		flutter = 0.05,
	},
	clouds = {
		-- 2026-11-12: the fixed swaying clouds became DRIFTING lanes (Environment.driftCloud): each lane's cloud
		-- crosses 3000 studs down-wind at about 5.5 studs/s (8-11 min a crossing), fades out at the far end and
		-- comes back up-wind as a new cloud (its own size, height, offset, shape, heading). `across` is the
		-- lane's side offset from the arena (+ = the lobby's side), `y` its height, `phase` where it starts.
		list = {},
		drift = {
			span = 3000,
			speed = 5.5,
			edge = 0.14,
			acrossJitter = 60,
			yJitter = 25,
			sizeJitter = 0.15,
			headingJitter = 20,
			rise = 6,
			risePeriod = 90,
			lanes = {
				{
					across = -600,
					y = 210,
					length = 140,
					speed = 1.0,
					phase = 0.05,
					stretched = 0.4,
				},
				{
					across = -600,
					y = 240,
					length = 130,
					speed = 1.0,
					phase = 0.55,
					stretched = 0.6,
				},
				{
					across = -800,
					y = 270,
					length = 150,
					speed = 0.85,
					phase = 0.3,
					stretched = 0.5,
				},
				{
					across = -950,
					y = 300,
					length = 160,
					speed = 1.15,
					phase = 0.78,
					stretched = 0.6,
				},
				{
					across = -1100,
					y = 330,
					length = 160,
					speed = 0.8,
					phase = 0.12,
					stretched = 0.7,
				},
				{
					across = -1250,
					y = 350,
					length = 150,
					speed = 1.05,
					phase = 0.95,
					stretched = 0.5,
				},
				{
					across = 600,
					y = 160,
					length = 130,
					speed = 0.9,
					phase = 0.85,
					stretched = 0.4,
				},
				{
					across = 650,
					y = 185,
					length = 140,
					speed = 0.9,
					phase = 0.35,
					stretched = 0.5,
				},
				{
					across = 800,
					y = 210,
					length = 150,
					speed = 1.1,
					phase = 0.18,
					stretched = 0.5,
				},
				{
					across = 950,
					y = 240,
					length = 160,
					speed = 0.95,
					phase = 0.62,
					stretched = 0.6,
				},
				{
					across = 1100,
					y = 270,
					length = 150,
					speed = 1.2,
					phase = 0.42,
					stretched = 0.6,
				},
			},
		},
	},
	motes = {
		list = {
			-- leaves off the grove and the tall pair, petals off the hollow log's flowers and the sundial's beds
			{
				x = 325,
				y = 30,
				z = -151,
				radius = 16,
				count = 6,
				kind = "leaf",
				fall = 26,
				colours = { { 92, 160, 70 }, { 150, 190, 74 } },
			},
			{
				x = -354,
				y = 34,
				z = -65,
				radius = 14,
				count = 5,
				kind = "leaf",
				fall = 26,
				colours = { { 70, 140, 74 }, { 120, 176, 70 } },
			},
			{
				x = -391,
				y = 18,
				z = 196,
				radius = 16,
				count = 5,
				kind = "petal",
				fall = 18,
				colours = { { 240, 120, 96 }, { 250, 214, 120 } },
			},
			{
				x = 478,
				y = -6,
				z = -28,
				radius = 18,
				count = 5,
				kind = "petal",
				fall = 18,
				colours = { { 250, 232, 196 }, { 240, 120, 96 } },
			},
		},
	},
	scenery = {
		bob = {
			{ match = "^Sight_BalloonNear", rise = 2.5, period = 11, sway = 4 },
			{ match = "^Sight_BalloonFar", rise = 3, period = 14, sway = 6 },
		},
	},
	landmarks = {
		-- moved out with the doubled rim (2026-11-10 b): each by how far the rim moved at its bearing
		{ name = "Sundial", x = 486, y = 60, z = -38, radius = 95 },
		{ name = "Launch isle", x = 378, y = -20, z = 290, radius = 95 },
		{ name = "Near balloon", x = -320, y = 78, z = -301, radius = 22 },
	},
	standIn = { floor = { 110, 168, 92 }, ring = { 240, 236, 214 } },
}
-- SUNNY (owner 2026-11-26: "change lighting to make it more like idk, sunny or smth"): a higher, brighter, warm midday
-- sun with crisper shadows, warmer lighter shade, a little more colour; and a hazier distance with the blur (the far
-- islands "hard to see"), the haze the sky's own pale horizon colour so the horizon line disappears. Tuned live in a
-- play test from a fighter's eye (2026-11-26, life-2).
-- LESS PLASTIC (owner 2026-11-26: "it kinda has that plastic vibe ... yes i want it to be sunny but add some realism";
-- he picked B, life-4): a stronger sun against a lower, cooler shade, no specular sheen on the smooth floor, calmer
-- colour and less glow. The ground's realism itself is the painted map under the studs (HT_GroundMap, HT_GrassGrain),
-- which draws the same at the lowest quality; this light only adds to it where the quality allows.
meadowEnvironment.sun =
	{ clockTime = 13.2, latitude = 50, colour = { 255, 238, 208 }, brightness = 3.1 }
meadowEnvironment.ambient = {
	ambient = { 96, 104, 124 },
	outdoor = { 118, 128, 152 },
	bottom = { 26, 34, 20 },
	shadowSoftness = 0.12,
	diffuse = 0.9,
	specular = 0,
}
meadowEnvironment.exposure = -0.05
meadowEnvironment.grade =
	{ saturation = -0.04, contrast = 0.14, brightness = 0, tint = { 255, 248, 236 } }
meadowEnvironment.bloom = { intensity = 0.2, size = 28, threshold = 1.6 }
meadowEnvironment.sunRays = { intensity = 0.05, spread = 0.15 }
-- (offset 0.35, not more: with the pale gradient sky a high offset pulls the far islands into the sky's colour and the
-- windmill, which he wants seen turning, went ghostly; measured from a fighter's eye 2026-11-26)
-- (haze 0: at the LOWEST graphics quality the Atmosphere's haze paints a blue band under the horizon, the split he
-- disliked, MEASURED 2026-11-26 at quality 1; the gradient sky blends the horizon by itself, and density still hazes
-- the far islands at every quality)
-- (density 0.34, was 0.28: THE FAR ISLANDS HARD TO SEE AT EVERY GRAPHICS SETTING, his pick B, 2026-11-28, for EVERY
-- map: Roblox draws the distance blur only at the top settings (measured: Studio Level17 and up), so for most players
-- the haze is what softens the far islands; a little more of it, the blur still adds on top where it draws)
meadowEnvironment.atmosphere = {
	density = 0.34,
	offset = 0.35,
	colour = { 196, 225, 251 },
	decay = { 150, 196, 246 },
	glare = 0,
	haze = 0,
}
MapEnvironments.Maps.meadow = {
	name = "Grassy Plains",
	model = "Meadow",
	codeObstacles = false,
	-- THE CIRCLE (owner 2026-11-22): both semi-axes are its radius, 180 studs (design/maps/suite/meadow.py RADIUS,
	-- the floor's collider in the map model). 180, not the mock's 194: the ring-out line is this plus
	-- Arena.PlayAreaMargin (60), and at 240 the whole lobby (its rock front 242 out, its edge Lobby.ViewEdgeZ 250)
	-- stays past it, so nobody knocked that way lands on the lobby still in the round (tests/ArenaShape.spec).
	arena = {
		semiX = 180,
		semiZ = 180,
		-- the spawns ALMOST AT THE EDGE (owner 2026-11-26: "make it so they're almost a thte edge of the arena"): a ring
		-- at 0.9 of the radius, 162 studs out, 18 studs (about a dash) in from the drop, every fighter facing the middle
		spawnShare = 0.9,
	},
	-- THE POND (owner 2026-11-26, his idea; the lily pond look picked from a sheet): the old Gnomon map's wading pond,
	-- the same shape, in the middle of the circle (Core/Pond: wading in it slows you by GameConfig.Pond). The numbers
	-- are design/maps/suite/meadow.py POND's in Roblox axes (z = -Blender y); the basin, the water, the lily pads and
	-- the reeds are in the map's model (Map_Meadow_Floor_Pond*, Map_Meadow_Pond_*), the bowl's collider in HT_Collision.
	pond = {
		x = 0,
		z = 0,
		semiX = 24,
		semiZ = 18,
		wobble = { { 3, 0.08, 0.6 }, { 5, 0.05, 2.1 } },
		depth = 1.6,
		inner = 0.68,
		water = 0.55,
	},
	environment = meadowEnvironment,
	-- its fight music (2026-12-11; Config/MeadowSounds, played by Shared/MapSounds)
	sounds = { data = "MeadowSounds" },
	-- Shared/MapExtras: the windmill's sails turn about their hub (arena-local; design/maps/out/suite/meadow_r3/
	-- landmarks.json; the axis points at the arena), at 9 turns a minute: noticeably moving from the arena (owner
	-- 2026-11-26: "it should be notiacble that its moving tho, dont make it slow"; it was 3; MapMotion allows up to 12)
	spinners = {
		{
			-- with the lowest-quality copy of the sails (backdrop_extras.py, map2s-3: drawn at quality 1, where the real
			-- sails are dropped; 1.5% smaller and just behind them, so it hides wherever they draw)
			parts = {
				"Map_Meadow_WindmillSails_Timber_N",
				"Map_Meadow_WindmillSails_Cream_N",
				"Map_Meadow_Backdrop_Sails",
			},
			-- the 1.7x mill on its lifted island, at its NEW place (M4, 2026-12-11: the islands moved in to his distance
			-- rule; meadow.py --next turns the mill to face the arena; design/maps/suite/meadow_sharp_studio.py prints it)
			hub = { -319.07, 292.69, -510.68 },
			axis = { 0.5299, 0, 0.8481 },
			rpm = 9,
		},
		-- M4 (2026-12-11), the six new islands' moving pieces (design/maps/suite/meadow_more.py; hubs from
		-- out/suite/meadow_sharp/more.json, read back in the place). The watermill's wheel turns on its axle the way its
		-- race drives it (the bottom of the wheel runs toward the arena with the water).
		{
			parts = { "Map_Meadow_Wheel" },
			hub = { -360.62, 103.15, 409.49 },
			axis = { 0.766, 0, 0.6428 },
			rpm = 4,
		},
		-- the maypole's twelve ribbons and their tassels go round the pole
		{
			parts = { "Map_Meadow_Ribbons" },
			hub = { 279.22, 76.71, -446.91 },
			axis = { 0, 1, 0 },
			rpm = 2,
		},
		-- the six kites lean from side to side on their strings, each about its own peg on the hill (the hub). The axis
		-- runs from the peg to the kite's anchor triangle under the arena (-150, -40, 0: meadow_sharp_game.py), so the
		-- anchor never moves and the kite still draws at the lowest graphics; from the arena that is a sway left and
		-- right. Each its own reach, pace and start so they never move together.
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_01" },
			hub = { -539.55, 87.18, -8.87 },
			axis = { 0.9504, -0.3103, 0.0216 },
			amp = 4,
			period = 9,
			phase = 0,
		},
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_02" },
			hub = { -542.33, 87.18, -20.97 },
			axis = { 0.95, -0.308, 0.0508 },
			amp = 3,
			period = 12,
			phase = 0.35,
		},
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_03" },
			hub = { -537.55, 87.18, -31.81 },
			axis = { 0.9473, -0.3109, 0.0778 },
			amp = 5,
			period = 7.5,
			phase = 0.6,
		},
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_04" },
			hub = { -534.46, 87.18, -17.19 },
			axis = { 0.9485, -0.3138, 0.0424 },
			amp = 5,
			period = 8.5,
			phase = 0.15,
		},
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_05" },
			hub = { -542.47, 87.18, -39.99 },
			axis = { 0.9469, -0.3068, 0.0965 },
			amp = 3.5,
			period = 10.5,
			phase = 0.8,
		},
		{
			mode = "swing",
			parts = { "Map_Meadow_Kite_06" },
			hub = { -544.73, 87.18, 1.96 },
			axis = { 0.9518, -0.3067, -0.0047 },
			amp = 4.5,
			period = 11,
			phase = 0.5,
		},
	},
	-- the phone path: far islands and small far detail come out of a phone's copy of the map, and so does the floor
	-- flowers' B layer (meadow.py floor_flowers: phones keep layer A, 40% of the flowers), and the grass grain under
	-- the studs (life-4: a second see-through layer over most of the screen, about 0.35 ms of GPU on a PC at quality
	-- 10, measured 2026-11-26; phones keep the painted ground map, which carries the look); and the waterfall's
	-- spray, splash drops and ripples (its parts named "..._PhoneOff", HT_Waterfalls, design/maps/suite/studio_falls.py:
	-- phones keep the sheets, the lip foam and the landing foam and mist)
	phoneHide = {
		"_FarN",
		"_FarNE",
		"_FarNW",
		"_Trees_",
		"_Crops_",
		"_Hedges_",
		"_FarHouse_",
		"_FloorFlowers_B_",
		"HT_GrassGrain",
		"_PhoneOff",
	},
	-- FULL OF LIFE (owner 2026-11-26, his picks from a list; every model and motion checked by him in the Blender
	-- preview, design/maps/suite/meadow_life.py): the pieces are in the map's model under HT_Life (Studio:
	-- design/maps/suite/studio_life.py from the game build meadow_life_game.py), moved on each client by
	-- Shared/MapLife with Core/MapLife's rules. Cosmetic only: nothing collides, is hit or is sent anywhere.
	-- PHONES: `phone` = how many are kept; the vines and roots under the rim are left out (rimOnPhones).
	life = {
		near = 260, -- studs from the camera: past this the floor's creatures and the vines freeze
		far = 1600, -- studs: past this the birds and the animals freeze
		-- "you'll NEVER be able to hit the butterfly, if u dash towards a butterfly they'll move out the way while
		-- making their wings flap faster": a fighter within `reach` coming AT one at `speed` or more (a dash, a charge),
		-- or anyone closer than `close`, makes it dart `dart` studs aside and `rise` up, wings 4 -> 12 beats a second;
		-- `lead`: a fighter coming at it is seen that much sooner (a 60-stud dash is within 8 studs for ~0.13 s).
		-- `see`: farther from the camera than this it stands still (a 1-stud butterfly, a 0.3-stud bee: too small)
		-- MORE (owner 2026-11-26, life-5: "subtle yes, but at least noticeable"), then FEWER AND FLYING (life-6: "you
		-- kinda overdid it with the butterflies, also they should smoothly move out the way. not instantly teleport. they
		-- also like fly around, not just fly in cricles in one spot"): the model's 14 plus copies made on each client up
		-- to `count` (Core.extraHomes: a companion beside each in turn); `scale` 1.4 = a 1.4-stud wingspan. Each FLIES
		-- from stop to stop up to `wander.range` studs round its home (and `lift` up), at most `speed` studs a second,
		-- lingering `linger` seconds at each; a dodge is a quicker glide (`flee`: `quick`, `speed`, for `time` s) to a
		-- point `dart` aside and `rise` up, so it starts and stops smoothly, never jumps. `flutter`: the little loop laid
		-- on the flight. `lead` 0.25: seen sooner, so the smooth swerve is ~3 studs aside by the time a dash arrives.
		butterflies = {
			calm = 4,
			fast = 12,
			reach = 8,
			close = 2.5,
			speed = 18,
			lead = 0.25,
			dart = 4.2,
			rise = 2,
			phone = 8,
			see = 80, -- (120 before life-5: past 80 studs a 1.4-stud butterfly is a 10-pixel dot)
			count = 24,
			scale = 1.4,
			flutter = 0.3,
			wander = {
				range = 28,
				lift = 2.5,
				speed = 5,
				quick = 1.2,
				linger = { 0.6, 2.5 },
				edge = 165,
			},
			flee = { quick = 7, speed = 14, time = 0.9 },
			spread = { pair = { 3, 6 }, ring = { 35, 160 }, apart = 14, lift = 1.2 },
		},
		bees = { phone = 3, see = 60 },
		-- birds (the preview's loops, arena-local): two gull flocks round the north and east islands, swallows under
		-- the rim; a lap every 20 s
		flocks = {
			{
				kind = "Gull",
				-- (M4: was -150, 70, -420 / 170, 110, which now cuts the mill island's edge; both loops checked against
				-- the islands' new places, 1.2 island-radii clear and more)
				centre = { -120, 75, -400 },
				radii = { 150, 100 },
				dir = 1,
				period = 20,
				count = 6,
				spread = 14,
				flap = 3,
				amp = 0.55,
			},
			{
				kind = "Gull",
				centre = { 400, 60, -150 }, -- (M4: was 420, 55, -120 / 150, 120: through the new sunflower rise)
				radii = { 140, 110 },
				dir = -1,
				period = 20,
				count = 5,
				spread = 14,
				flap = 3,
				amp = 0.55,
				phone = false,
			},
			{
				kind = "Swallow",
				centre = { 0, -24, 0 },
				radii = { 198, 198 },
				dir = 1,
				period = 20,
				count = 6,
				spread = 5.6,
				flap = 5,
				amp = 0.7,
				phone = false,
			},
		},
		balloons = { loop = 120, speed = 2.5 }, -- studs across their slow loop, studs a second
		rimOnPhones = false,
		rimSee = 150, -- studs: the vines and roots sway only this near the camera (at the arena's edge, looking over)
		-- "dandelion puffs that burst when run through": within `reach` at `least` studs a second; back after `regrow` s
		dandelions = { reach = 1.2, least = 2, regrow = 25, grow = 2, seeds = 8 },
		splashes = { moving = 0.4, standing = 0.9, drops = 4, above = 4.5 }, -- seconds apart; `above`: root height wading
		petals = { every = 4, count = 28, phone = 10 }, -- a gust every 4 s (the wind's gustSeconds)
		-- NO CLOUD SHADOWS (owner 2026-11-26, after two tries: "remove the shadow shade i dont like it ... it kinda just
		-- makes like the map isn't fully rendered"): no `shadows` entry, so MapLife hides any HT_CloudShadow it finds
		-- and slides nothing. The ground's light and dark now come from the painted ground map (still, under the studs).
		-- A map that wants them back gives `shadows = { tile, speed, transparency }` (Core/MapLife.problems checks it).
		smoke = { phone = 10, phoneRate = 1.2 }, -- chimneys a phone keeps (the nearest), and their puffs a second
	},
	-- THE FLOOR (owner 2026-11-22, the stud style): one flat green with dirt patches and small stud flowers, all in
	-- the map's own meshes (Map_Meadow_Floor_*, Map_Meadow_FloorFlowers_*), the studs a Texture on the floor
	-- (HT_FloorStuds). The grass blades of the old style are gone; no `fieldGrass` entry, no per-frame cost.
}

-- PARKED, used by no map (2026-11-22): the moving grass ring round the fighter (Shared/FieldGrassField,
-- Core/FieldGrass, ReplicatedStorage.HT_FieldGrass; design/maps/suite/field_grass.py). Map 1's static grass, which
-- replaced it, was itself replaced by the stud floor on 2026-11-22, so nothing waits on this any more: it and its
-- code can be removed when the owner says. To bring it back on a map, set that map's entry
-- `fieldGrass = MapEnvironments.FieldGrassRing`.
-- Owner, 2026-11-20: "that feel of you running through a grass field, shouldn't be taller than the character, wind
-- should also blow on it": knee-to-thigh clumps in a ring round the camera.
MapEnvironments.FieldGrassRing = {
	cell = 6, -- studs between clump roots (big, full clumps: fewer parts to move; field_grass.py v2)
	-- MEASURED 2026-11-22 in Studio Play on this PC (a second field timed on its own): ring 66, these tiers: 0.48 ms
	-- a frame median, 0.58 average, 410 clumps; the phone ring 36: 0.27 ms median here, 131 clumps
	radius = 66, -- drawn this far round the camera
	radiusTouch = 36, -- phones
	fade = 24, -- the ring's last studs: clumps sink into the floor (long and soft, so no line shows)
	fadeTouch = 14,
	margin = 2.5, -- kept clear inside the edge
	variants = 4,
	scale = { 0.6, 0.9 }, -- 1 to 2.3 studs: knee to hip, so feet and landings still show (fresh review)
	-- the tips' greens: the meshes shade from 0.62 at the root to 1 at the tip, so a root sits just under the painted
	-- floor (92, 154, 76) and a tip a little lighter
	colours = { { 124, 194, 98 }, { 112, 182, 92 }, { 138, 198, 102 }, { 118, 188, 108 } },
	gustBoost = 2.2, -- tall grass waves harder than the map's wind numbers
	-- how often clumps move (MEASURED 2026-11-22 in Studio: moving a clump costs about 3 microseconds, so the
	-- frame cost is the number moved each frame): within tierNear of the camera every frame, out to tierMid every
	-- midEvery-th frame, beyond that every farEvery-th (their sway is slow; the ring's edge still sinks smoothly).
	-- Any clump being parted moves every frame. Phones (touch) use the *Touch numbers.
	tierNear = 14,
	tierMid = 30,
	midEvery = 6,
	farEvery = 16,
	tierNearTouch = 10,
	tierMidTouch = 22,
	bendRadius = 4.2, -- studs round a character that part the grass
	bendMax = 55, -- degrees at a character's feet
	sink = 0.15,
	height = 2.6, -- the tallest clump at scale 1 (field_grass.py), under a fighter's 5
}

-- MAP 2 OF THE ARENA SUITE, "The Old Quarry" (rebuilt 2026-11-26/27 to Map 1's bar, the owner's pick C, every piece
-- approved in Blender: design/maps/suite/quarry.py, quarry_game.py; HANDOFF map2-1 .. map2-16, map2s-1, map2s-2): a
-- circle of blue-grey flagstones with orange sand drifts, high in the sky, the old quarry's ruined islands round it and
-- the Great Derrick swinging on its island to the north. Golden afternoon light (his pick "A + D", 2026-11-26).
-- NOT IN THE ROTATION until the owner approves it (game.json Maps.Rotation).
-- A DEEP copy: Quarry owns every table in it, so tuning Map 1's air (meadowEnvironment) never changes Map 2's.
local function deepCopy(t: any): any
	local out = {}
	for k, v in t do
		out[k] = if type(v) == "table" then deepCopy(v) else v
	end
	return out
end
local quarryEnvironment = deepCopy(meadowEnvironment)
-- THE GOLDEN AFTERNOON (his pick "A + D", design/maps/suite/quarry_look.py LIGHTS["A"]): the sun low in the west of
-- the afternoon, warm on the sandstone, the flags blue-grey. TUNED ON SCREEN (map2s-2, 2026-11-28; LESSONS: measure
-- the pixels): LIGHTS["A"]'s own numbers came out about 1.3x too bright and orange all over (floor 180,157,146 against
-- the painted preview's 133,136,144 from the same camera, work/map2s-2/); a less orange sun, cooler shade light, a
-- milder grade and exposure -0.4 bring the floor, sand and derrick within a few levels of the preview. The
-- atmosphere takes the preview's mid-sky blue instead of peach (peach over a sky that is already peach at the horizon
-- washed everything out). Haze 0 for the same reason as Map 1 (the band under the horizon at the lowest quality);
-- density softens the far islands: 0.27, a little more than the 0.2 tuned against the preview (his pick B, 2026-11-28,
-- for every map: the blur only draws at the top graphics settings, so the haze does that job for most players); then
-- 0.34, Map 1's (his pick from a quality-1 sheet, map2s-3, 2026-11-28: at the lowest quality Map 2's islands are still
-- the real full-colour models, so 0.27 read as no haze there; work/map2s-3/q1_mock_sheet.jpg).
quarryEnvironment.sun =
	{ clockTime = 16.4, latitude = 40, colour = { 255, 214, 172 }, brightness = 2.6 }
quarryEnvironment.ambient = {
	ambient = { 100, 100, 112 },
	outdoor = { 132, 136, 150 },
	bottom = { 40, 28, 16 },
	shadowSoftness = 0.18,
	diffuse = 0.7,
	specular = 0,
}
quarryEnvironment.exposure = -0.4
quarryEnvironment.grade =
	{ saturation = 0.08, contrast = 0.14, brightness = 0, tint = { 255, 248, 238 } }
quarryEnvironment.bloom = { intensity = 0.3, size = 24, threshold = 1.5 }
quarryEnvironment.sunRays = { intensity = 0.06, spread = 0.2 }
quarryEnvironment.atmosphere = {
	density = 0.34,
	offset = 0.3,
	colour = { 164, 176, 194 },
	decay = { 190, 160, 130 },
	glare = 0,
	haze = 0,
}
-- the preview's own sky (design/maps/suite/quarry_sky.py): deep blue overhead, pale blue, peach at the horizon, one
-- gradient with no line (no sky split, ever)
quarryEnvironment.sky = {
	textures = {
		side = "rbxassetid://87534065196624",
		up = "rbxassetid://102905826084723",
		down = "rbxassetid://75181086120460",
	},
}
-- Map 1's leaves and petals fall from Map 1's trees and beds: none of them are here (the quarry's own leaves in gusts
-- come with its life, piece 3)
quarryEnvironment.motes = { list = {} }
-- the clouds keep out of the view to the Great Derrick: its island top at +50, the mast to 458 up, and the boom with its
-- block swinging 25 degrees each way round the mast. Two boxes from the painted build's own vertices (map2s-2,
-- work/map2s-2/derrick_bounds.py): the mast and its island (x 489..725, y 45..458, z -899..-671) and everything the
-- boom sweeps over the whole swing (x 173..561, y 22..430, z -865..-468). Map 1's landmarks don't exist here.
-- M3 (2026-12-11): those boxes are the OLD place's; both centres below took the derrick's move with the islands (about
-- the old mast 560, -760 turned 30 degrees clockwise seen from above, to the new mast 298.1, -560.7), the radii kept.
quarryEnvironment.landmarks = {
	{ name = "Great Derrick", x = 351, y = 251, z = -559, radius = 207 },
	{ name = "Derrick boom", x = 84, y = 226, z = -576, radius = 204 },
}
-- so the north side's drift lanes fly HIGH, over the derrick's head (Map 1's six north lanes at 210-350 studs all
-- crossed its view); the lobby side's lanes are Map 1's
do
	local lanes = {}
	for _, lane in quarryEnvironment.clouds.drift.lanes do
		if lane.across > 0 then
			-- M3 (2026-12-11): the islands moved in and six new ones stand 110 to 170 up: the three lowest lanes (160,
			-- 185, 210) drifted through the western ones (tops to 234); at these heights they clear every island
			-- (work/m3/lanes_q.luau: the build's own vertices as a height field)
			local raised = ({ [160] = 285, [185] = 260, [210] = 235 })[lane.y]
			if raised then
				lane = table.clone(lane)
				lane.y = raised
			end
			table.insert(lanes, lane)
		end
	end
	for _, high in
		{
			-- high over the derrick (a scan of across x height on 2026-11-21: on this side only lanes about 700+ studs up
			-- clear its view, which the check sweeps as a box out to twice its distance; re-scanned 2026-11-27 for the
			-- rebuilt derrick and its wider swing, map2s-2: the middle lane 800 -> 850, the others still clear)
			-- M3 (2026-12-11): the derrick now stands 467 out instead of 764, so its view from the floor climbs steeper:
			-- the first two lanes 700 -> 900 and 850 -> 950 (the same scan)
			{ across = -650, y = 900, length = 150, speed = 1.0, phase = 0.15, stretched = 0.5 },
			{ across = -900, y = 950, length = 160, speed = 0.9, phase = 0.6, stretched = 0.6 },
			{ across = -1300, y = 950, length = 150, speed = 1.1, phase = 0.85, stretched = 0.5 },
		}
	do
		table.insert(lanes, high)
	end
	quarryEnvironment.clouds.drift.lanes = lanes
end
MapEnvironments.Maps.quarry = {
	name = "The Old Quarry",
	model = "Quarry",
	codeObstacles = false,
	-- THE CIRCLE, Map 1's: radius 180 (design/maps/suite/quarry.py RADIUS, the floor's collider in the map model), the
	-- spawns at 0.9 of it, almost at the edge (Map 1's ruling, 2026-11-26)
	arena = {
		semiX = 180,
		semiZ = 180,
		spawnShare = 0.9,
	},
	environment = quarryEnvironment,
	-- its fight music (2026-12-11; Config/QuarrySounds, played by Shared/MapSounds)
	sounds = { data = "QuarrySounds" },
	-- Shared/MapExtras: the derrick's boom, its ropes and its hanging block swing round the mast (5 parts), and the
	-- lowest-quality backdrop's boom with them (Map_Quarry_Backdrop_Boom sits inside the real one: quarry_backdrop.py),
	-- 25 degrees each way, a full swing every 16 s, as in his preview. The hub is the mast's foot on its island
	-- (landmarks.json "derrick" mast, arena-local), so the stay from the mast head stays on the mast. M3 (2026-12-11): the
	-- islands moved in to his 470 / 580 rule, the derrick with them (its mast was at 560, -760) and turned 30 degrees.
	spinners = {
		{
			mode = "swing",
			parts = {
				"Map_Quarry_DerrickBoom_Crane_Derrick",
				"Map_Quarry_DerrickBoom_Honey_Derrick",
				"Map_Quarry_DerrickBoom_Lantern_Derrick",
				"Map_Quarry_DerrickBoom_Rope_Derrick",
				"Map_Quarry_DerrickBoom_Rose_Derrick",
				"Map_Quarry_Backdrop_Boom",
			},
			hub = { 298.1, 50, -560.7 },
			axis = { 0, 1, 0 },
			amp = 25, -- degrees each way: the hanging block sweeps about 290 studs
			period = 16, -- seconds a full swing
		},
	},
	-- the phone path: the three far islands (_FarN, _FarNE, _FarNW) and the far ledge come out of a phone's copy of
	-- the map, and so does the stone grain over the painted ground (Map 1's HT_GrassGrain rule, life-4), and the
	-- waterfalls' spray, splash drops and ripples (parts named "..._PhoneOff": Map 1's rule above), and the joint
	-- moss's B layer (phones keep layer A, about a third of the moss spots: design/maps/suite/quarry_life_game.py)
	phoneHide = { "_FarN", "_Ledge", "HT_StoneGrain", "_PhoneOff", "_JointMoss_B" },
	-- THE OLD QUARRY's LIFE (owner 2026-11-26/27, every model and motion approved in his Blender preview:
	-- design/maps/suite/quarry_life.py, tumbleweed_kit.py, quarry_details.py, HANDOFF map2-10 .. map2-16; the game
	-- build map2s-4: quarry_life_game.py -> studio_quarry_life.py builds HT_Life). Moved on each client by Shared/MapLife
	-- (the jackdaws, as flocks) and Shared/MapLifeKinds (the rest), Core/MapLifeKinds' rules. Cosmetic only: nothing
	-- collides, is hit or is sent anywhere. NO lizards (owner 2026-11-26). The joint moss and its tiny flowers are a
	-- still mesh (HT_Life.Static). NOT here: chalk dust on landings and slides (it overlaps floor effects the owner has
	-- given to someone else: his word first).
	life = {
		near = 260,
		far = 1600,
		-- six jackdaws wheeling round the derrick's mast head (its top: 298.1, 410, -560.7), each on its own circle as in
		-- his preview (radius, height, way round, 2 or 3 laps in 16 s, where it starts), flapping then gliding
		flocks = {
			{
				kind = "Jackdaw",
				centre = { 298.1, 411.7, -560.7 },
				radii = { 80.6, 68.5 },
				dir = -1,
				period = 8,
				phase = 0,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
			{
				kind = "Jackdaw",
				centre = { 298.1, 423.4, -560.7 },
				radii = { 65.1, 55.4 },
				dir = -1,
				period = 8,
				phase = 0.155,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
			{
				kind = "Jackdaw",
				centre = { 298.1, 407.5, -560.7 },
				radii = { 89.4, 76 },
				dir = 1,
				period = 5.333,
				phase = 0.345,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
			{
				kind = "Jackdaw",
				centre = { 298.1, 427.3, -560.7 },
				radii = { 81.6, 69.4 },
				dir = 1,
				period = 8,
				phase = 0.5,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
			{
				kind = "Jackdaw",
				centre = { 298.1, 414.5, -560.7 },
				radii = { 93.5, 79.4 },
				dir = 1,
				period = 8,
				phase = 0.655,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
			{
				kind = "Jackdaw",
				centre = { 298.1, 422.7, -560.7 },
				radii = { 79, 67.2 },
				dir = 1,
				period = 8,
				phase = 0.845,
				count = 1,
				spread = 0,
				flap = 4,
				amp = 0.7,
			},
		},
		-- two jackdaws perched ON the boom, swinging with it (the swing above), bobbing their heads
		perches = { bob = 0.18, period = 1.6 },
		-- three old ropes hanging from the boom (they swing with it): each of 4 segments sways (radians, more down the
		-- rope) and twists a little, each a beat behind the one above
		ropes = { swing = { 0.16, 0.04 }, period = 4, twist = 0.08, twistPeriod = 16 / 3 },
		-- two torn banners on poles, 4 strips each waving out from the pole
		banners = { wave = { 0.35, 0.08 }, period = 16 / 6, lag = 0.9 },
		-- the twelve mossy cut blocks drifting in the sky (the map's own Map_Quarry_Loose_* meshes, HT_Block): each
		-- bobbing 2.5-5 studs once or twice in 16 s, turning a quarter turn every 16 s, tilting a little
		blocks = { bob = { 2.5, 5 }, period = 16, turn = 0.25, tilt = 0.05 },
		-- the kestrel hovering over the tumbled yard: a little sway, a dive of 18 studs twice in 16 s, fast wings
		kestrel = { sway = 2, swayPeriod = 4, dive = 18, divePeriod = 8, flap = 6, amp = 0.45 },
		-- dragonflies over the flooded pit (4) and the cliff lake (3): hover 0.6-1.5 s, dart at 40 studs/s to another
		-- spot 1.5-5 studs over the water, wings a blur; they move only within `see` studs of the camera
		dragonflies = {
			hover = { 0.6, 1.5 },
			speed = 40,
			lift = { 1.5, 5 },
			flap = 7.5,
			amp = 0.35,
			see = 300,
			lakes = {
				{ centre = { -390.7, 118.1, -698.6 }, radius = 60 },
				{ centre = { 678.4, 98.2, -423.9 }, radius = 28 },
			},
		},
		-- TUMBLEWEEDS (his picks, map2-15: "1-2 in random positions ... appear randomly ... subtle but noticable most of
		-- the time", "it shouildnt just stop midway", "1-4 ALL randomly ... both A and D"): a scene effect each client
		-- rolls itself (no collision, not a map model): at most `most` at once, the next `gap` seconds after the last,
		-- each on its own line (arena z in `lines`) at up to `spread` radians to the wind, the wicker ball (A) or the
		-- branching one (D), in a motion from a shuffled bag (1 steady roll, 2 gusty bounds, 3 wander, 4 skip), over the
		-- upwind rim and off the downwind edge. DETAIL 3 (map2-16): a fighter within `touch` studs of its edge bats it
		-- off its path, `push` of his speed (a run or a dash: `moving` studs/s or more) and a hop of `hop` studs/s, and
		-- it rolls on; a fighter standing in its way, it bounces off him. The same on phones (2 balls, 2,360 triangles).
		tumbleweeds = {
			most = 2,
			gap = { 5, 13 },
			lines = { -150, 150 },
			spread = 0.2,
			edge = 178,
			radius = 1.6,
			gravity = 45,
			motions = { 1, 2, 3, 4 },
			touch = 1,
			push = 0.7,
			moving = 8,
			hop = { 6, 12 },
		},
		-- DETAIL 7 (map2-16, "scatter them like the flowers in map 1", "REMEMBER ABOUT OPTIMIZATION"): 1,517 dry tufts in
		-- the floor's cracks; a fighter's feet within `reach` lean them away up to `bend`, and they spring back with a
		-- small overshoot (`spring`, `damping`). Only tufts at feet within `see` studs of the camera move, at most `pool`
		-- at once (`phonePool` on phones); phones keep `phone` of the tufts (Map 1's flower share)
		tufts = {
			reach = 3,
			bend = math.rad(50),
			spring = 140,
			damping = 0.38,
			pool = 160,
			phonePool = 40,
			see = 120,
			phone = 0.4,
		},
		-- GUSTS (his "make the desert particle more subtle, it feels like its too consistent ... higher too ... almost
		-- everywhere"): three gusts in each 16 s, the middle one weaker, calm between; the blown sand's emitters follow
		-- the gust (HT_Life.Gusts, phones half), and leaves fly as each gust comes in (`count` a full gust, `phone` on
		-- phones). The wind's way: +x, as in his preview. FIXED FIELDS (owner 2026-11-30, his Map 3 ruling "it should
		-- already be scattered around the map", then "Yes, change Map 2"): the sand's and leaves' boxes no longer
		-- follow the camera; they cover the whole floor and 130 studs upwind of it (a grain's flight), with the rates
		-- and the leaves' counts raised by the area (x 7.9), so near the eye they are as thick as his approved look.
		gusts = {
			cycle = 16,
			list = { { 0.4, 4.4, 1 }, { 6.2, 9.2, 0.55 }, { 10.8, 14.8, 0.9 } },
			ramp = 0.6,
			way = { 1, 0 },
			sand = { phone = 0.5 },
			leaves = { count = 71, phone = 31 },
		},
	},
}

-- MAP 3 OF THE ARENA SUITE, "The Frozen Harbour" (owner 2026-11-28/29; design/maps/suite/harbour.py, HANDOFF map3-1 ..
-- map3-6, map3s-1): a sky fishing town frozen in for winter round a HUGE lighthouse to the north, islands all round, the
-- same circle as Maps 1 and 2. LIGHT B, the snowy grey afternoon (his pick, design/maps/suite/harbour_look.py LIGHTS["B"]):
-- a soft grey-white overcast, a cool sun 32 degrees up from the north-west (clock 15.39 at latitude -9.5 puts Roblox's
-- sun exactly on the preview's, found in Studio with Lighting:GetSunDirection, map3s-1), soft shadows, far islands hazy.
-- NOT IN THE ROTATION until the owner approves it (game.json Maps.Rotation); his admin panel can switch to it.
local harbourEnvironment = deepCopy(meadowEnvironment)
-- TUNED ON SCREEN (map3s-1, 2026-11-29; LESSONS: measure the pixels): from the approved preview's own camera (arena-local
-- eye 0, 22, 165 to 0, 40, -640; work/map3s-1/measure.py vs ref_north.png) light B's raw numbers came out 30-45 levels
-- brighter and bluer all over; a warmer grade, greyer shade light and a darker blue-grey haze colour bring the snow within
-- about 6-12 levels of the preview (letter A of his sheet). Then HIS PICK C (out/suite/harbour_env/game_mood_sheet.jpg:
-- "C darker still, STILL SHOULD BE SEEABLE THO", after "greyish blueish, SLIGHTLY dark, but still able to see everybody"):
-- exposure -1.1, a step and a half darker than the preview, the fighters and the lighthouse still reading.
harbourEnvironment.sun =
	{ clockTime = 15.39, latitude = -9.5, colour = { 244, 246, 255 }, brightness = 1.6 }
harbourEnvironment.ambient = {
	ambient = { 118, 120, 130 },
	outdoor = { 150, 154, 166 },
	bottom = { 70, 74, 84 },
	shadowSoftness = 0.6,
	diffuse = 0.8,
	specular = 0,
}
harbourEnvironment.exposure = -1.1
harbourEnvironment.grade =
	{ saturation = -0.04, contrast = 0.1, brightness = 0, tint = { 255, 252, 246 } }
harbourEnvironment.bloom = { intensity = 0.2, size = 24, threshold = 1.6 }
harbourEnvironment.sunRays = { intensity = 0.02, spread = 0.12 }
-- haze 0 (Map 1's rule: at the lowest quality the Atmosphere's haze paints a band under the horizon); density 0.34 as
-- Maps 1 and 2 (his C kept it; at 0.42 the lighthouse all but vanished, at 0.28 the islands read clearest); the haze's
-- colour a darker blue-grey than light B's fog (214, 220, 228 washed the far islands white)
-- HAZY AT GRAPHICS 1 TOO (his pick C from out/suite/harbour_env/q1_haze_sheet.jpg, 2026-11-29: "prob c"): where the
-- distance blur can't draw (phones; a graphics slider set at 8 or lower: `lowBelow` 9) the haze thickens to 0.40, so the
-- islands soften there as the blur softens them at the top settings (Core/Environment.hazeDensity). Players on
-- Automatic keep 0.34 (the game can't tell the level then running). The far islands' backdrop is also faded 45% toward
-- the haze (design/maps/suite/backdrop_haze.py harbour 0.45): it draws only where Roblox drops the far islands.
harbourEnvironment.atmosphere = {
	density = 0.34,
	lowDensity = 0.40,
	lowBelow = 9,
	offset = 0.3,
	colour = { 176, 188, 204 },
	decay = { 150, 164, 186 },
	glare = 0,
	haze = 0,
}
-- HIS SKY C (owner 2026-11-29, map3s-1, from out/suite/harbour_env/sky_sheet.jpg: design/maps/suite/harbour_sky.py
-- OPTIONS["C"]): pale grey at the horizon easing to a clearer cool blue-grey overhead, one gradient with no line (no sky
-- split, ever)
harbourEnvironment.sky = {
	textures = {
		side = "rbxassetid://118851641774375",
		up = "rbxassetid://71035072414595",
		down = "rbxassetid://133005407985057",
	},
}
-- Map 1's leaves and petals fall from Map 1's trees and beds: none here (the falling snow comes with the life, piece 3)
harbourEnvironment.motes = { list = {} }
-- the clouds keep out of the view to the LIGHTHOUSE (the landmark): its rock's top at +46, the tower, gallery, lantern
-- (the lamp at 418) and dome to about 455 up, on the axis (0, -640)
harbourEnvironment.landmarks = {
	{ name = "Lighthouse", x = 0, y = 250, z = -640, radius = 210 },
}
-- the north side's drift lanes fly HIGH, over the lighthouse (Map 2's way round its derrick); the lobby side's are Map 1's.
-- Heights from a scan of Environment.problems (work/map3s-1/lane_scan.luau): on this side only 900+ studs clear the
-- lighthouse's view (Map 2's 700 and 850 crossed it)
do
	local lanes = {}
	for _, lane in harbourEnvironment.clouds.drift.lanes do
		if lane.across > 0 then
			-- sharp-3 (2026-12-03): the two lowest (160 and 185) drifted through the ice carvers' bear, whose head stands
			-- 175 up beyond the fishing huts; at 235 and 240 they clear every island (work/sharp-3/lanes2.luau)
			local raised = ({ [160] = 235, [185] = 240 })[lane.y]
			if raised then
				lane = table.clone(lane)
				lane.y = raised
			end
			table.insert(lanes, lane)
		end
	end
	for _, high in
		{
			{ across = -650, y = 900, length = 150, speed = 1.0, phase = 0.15, stretched = 0.5 },
			{ across = -900, y = 1000, length = 160, speed = 0.9, phase = 0.6, stretched = 0.6 },
			{ across = -1300, y = 950, length = 150, speed = 1.1, phase = 0.85, stretched = 0.5 },
		}
	do
		table.insert(lanes, high)
	end
	harbourEnvironment.clouds.drift.lanes = lanes
end
MapEnvironments.Maps.harbour = {
	name = "The Frozen Harbour",
	model = "Harbour",
	codeObstacles = false,
	-- THE CIRCLE, Map 1's: radius 180 (design/maps/suite/harbour.py RADIUS, the floor's collider in the map model), the
	-- spawns at 0.9 of it, almost at the edge (Map 1's ruling, 2026-11-26)
	arena = {
		semiX = 180,
		semiZ = 180,
		spawnShare = 0.9,
	},
	environment = harbourEnvironment,
	-- its fight music (2026-12-11; Config/HarbourSounds, played by Shared/MapSounds)
	sounds = { data = "HarbourSounds" },
	-- the phone path: the ring of far peaks (_Far0 .. _Far11: 1,200-1,540 studs out, hazed) and the snow grain over the
	-- painted ground (Map 1's HT_GrassGrain rule, life-4) come out of a phone's copy of the map
	phoneHide = { "_Far", "HT_SnowGrain" },
	-- THE LIGHTHOUSE'S ROAMING LIGHT (owner 2026-11-28/29: "make it so the lighthouse makes it so moves around teh arena
	-- randomly"; "light from light tower will light up the arena HUGELY"): Shared/MapBeam on each client, the path by
	-- Core/RoamLight. HIS PICK B ("B for sure", 2026-11-29, map3s-2, work/map3s-2/map3s2_light_sheet.jpg): COOL WHITE,
	-- the shaft from the lantern and a 45-stud patch, exactly as the sheet showed it.
	beam = {
		lamp = { 0, 418, -640 }, -- arena-local: the lantern (harbour landmarks.json `lamp`)
		every = { 1.8, 3.6 }, -- seconds between the random spots it steers toward
		reach = 120, -- the spots fall within this of the centre
		edge = 122, -- the patch's centre never passes this, so even the 58-stud no-light disc stays on the 180 floor
		hop = 60, -- neighbouring spots at least this far apart: it always travels
		-- a STEADY GLIDE (owner 2026-11-29: "i dont want the light to be like, glitching, it should be smooth
		-- conisistently"): one speed, the heading turning at most `turn` degrees a second, that turn easing in and out
		speed = 45,
		turn = 100,
		turnAccel = 300,
		arrive = 25, -- this close to its spot it holds its heading until the next
		colour = { 226, 238, 255 },
		-- 32 rings (16 showed bands once brightened); `noLight`: where the spotlight is off (phones, the lowest graphics
		-- setting) the disc alone carries the light, bigger and brighter (map3s-2: 0.9 / 3 read clearly at quality 1)
		patch = {
			radius = 45,
			peak = 0.5,
			brightness = 1.6,
			rings = 32,
			noLight = { radius = 58, peak = 0.85, brightness = 3 },
		},
		-- NO SPOTLIGHT (owner 2026-11-29, map3s-3a, after A was in: "THE LIGHT ITSELF STILL FEELS TOOOOO GLITCHY",
		-- "some parts of the light doesn't follow the rest of the lights", "like it lags behind"): the moving SpotLight's
		-- glow on the floor came a fraction of a second late in blocky steps at EVERY graphics level in this place (it
		-- was put down to the lowest level in map3s-2), trailing the disc. The soft disc alone carries the light
		-- everywhere now, bigger and brighter (`patch.noLight`, the look phones and graphics 1 already had). The table
		-- was: light = { brightness = 8, height = 60, angle = 110, phone = false, minSlider = 2 }.
		-- { width at the lamp, width on the floor as a share of the patch's radius, transparency }; phones the 2 widest
		shaft = {
			layers = {
				{ 16, 1.5, 0.82 },
				{ 11, 1.05, 0.78 },
				{ 7, 0.65, 0.73 },
				{ 3.5, 0.3, 0.66 },
			},
			phoneLayers = 2,
		},
		-- life D: the lantern's halo, brighter as the beam turns toward this player (full within 0 degrees, none past 12)
		glow = {
			size = 50,
			peak = 0.8,
			low = 0.12,
			high = 0.87,
			wide = 12,
			power = 2,
			brightness = 2,
			rings = 10,
		},
		-- life D: a few glints a second on the ice the patch crosses (Config/HarbourIce), fewer on phones
		glint = { mask = "HarbourIce", rate = 6, phoneRate = 3, radius = 22 },
		-- IT PICKS OUT FIGHTERS (owner 2026-11-29, map3s-3a: "the watch tower thing should also stagger or like hold on
		-- 1-2 people for a couple seconds ... make it creative"; HIS PICK A, LOCK-ON, from work/map3s-3a/
		-- light_letters_sheet.jpg): about one aim in three is a fighter (the same one on every client); it glides to
		-- them, slows (speed eased, 60 studs/s/s), follows them 2.5 s, then roams on to its next spot before it may
		-- pick again (Core/RoamLight). Fighters out by the rim are lit from the floor's edge (its disc still covers them).
		focus = { share = 0.35, hold = 2.5 },
	},
	-- MAP 3's LIFE, piece 3a (owner 2026-11-28: "why not just do all of it", then "yeah its good" after watching it play
	-- in his Blender, map3-4): the swinging crates, cod and flags (I), the ice fishers and tip-ups (G), windows and
	-- lamps (H), roof snow (J), the dog sled (L), gulls (E), seals (F), penguins (P), foxes (Q), owls (R), puffins (S),
	-- reindeer (T), polar bears (U), townsfolk (V). Played from his preview's OWN KEYS (Config/HarbourLife, generated by
	-- design/maps/suite/harbour_life_game.py + harbour_life_luau.py), Shared/MapLifeTracks in Shared/MapLife's loop. Its
	-- snaps (turnarounds in 2 frames, a cub jumping 10 studs) are eased over 0.67 s: his ruling, steady and smooth.
	life = {
		-- THE ARENA SNOWMEN (owner 2026-11-28 and 2026-12-04, m2; Core/Snowmen has his words): hero snowmen at random
		-- spots on the snow, EACH CLIENT ITS OWN set, new each map load; a fighter who runs into one smashes it (chunks,
		-- powder, sparkles, a snow ring, the hat, arms and scarf thrown, the carrot spinning up and sticking point-first
		-- at a random tilt), and a new one rises elsewhere a few seconds later. Shared/MapSnowmen, in MapLife's loop.
		snowmen = {
			count = 5,
			phone = 3,
			ice = "HarbourIce", -- the module in Config: the floor's ice cells to keep off
			within = { 24, 150 }, -- studs from the arena's centre (spawns are at about 162: never on a spawn)
			gap = 32,
			iceClear = 3,
			reach = 3,
			height = 4,
			rebuild = { 4, 8 },
			rise = 1.1,
			depth = 6.5, -- a snowman is 5.8 studs tall: it starts wholly under the floor
			wrecks = 6,
			melt = 2.5,
			carrot = {
				up = { 15, 20 },
				out = { 5, 10 },
				spread = 40,
				gravity = 48,
				turns = { 1, 3 },
				tilt = { 10, 32 }, -- his rule: always a random lean, never dead straight
				bury = 0.35,
				wobble = { 14, 5, 2.6 }, -- degrees at first, decay a second, swings a second
			},
			chunks = {
				count = 8,
				phone = 5,
				up = { 7, 15 },
				out = { 6, 14 },
				size = { 0.45, 0.9 },
				gravity = 60,
				bounce = 0.28,
				poof = 0.45, -- his rule (2026-12-04): "there shouldn't be any white stuff left, it should just poof"
			},
			moundPoof = 0.35, -- the mound goes too: only the carrot, hat, arms, scarf and coal stay
			-- and they go too (his rule, 2026-12-04: "the items from the snowman should dissapear after 1 second"):
			-- each 1 s after it has landed and settled (so the carrot's stuck tilt is still seen), shrinking away
			vanish = 1,
			vanishTime = 0.25,
			toss = { up = { 9, 14 }, out = { 4, 9 } },
			coal = 5,
			ring = { grow = 0.5, size = { 1.5, 8 } },
			powder = 56, -- the poof carries the whole snowman's snow now
			sparkles = 18,
			see = 300,
		},
		tracks = {
			data = "HarbourLife", -- the module in Config
			-- a rig moves every Nth frame by its distance from the camera ({ up to studs, every }): all of the life is
			-- 380+ studs out, small and slow. `tiers` for rigs that TRAVEL (gulls, the sled, walkers: their path shows
			-- from afar, so smoother), `standTiers` for those that STAND (only limbs and swings move: under a pixel far
			-- off). Measured in map3s-3a: 0.5-0.6 ms (about 59 parts a frame, ~6.4 microseconds each) with standing
			-- rigs moving out to 650 studs; the vault's rule for tiny things is "only near".
			tiers = { { 250, 1 }, { 400, 2 }, { 800, 3 }, { 100000, 4 } },
			standTiers = { { 200, 1 }, { 300, 2 }, { 100000, 4 } },
			phoneTiers = { { 250, 2 }, { 500, 3 }, { 100000, 5 } },
			phoneStandTiers = { { 250, 3 }, { 100000, 5 } },
			-- a STANDING rig (a seal, a perched gull, a fisher, a swing) farther than this keeps still: a 0.7-stud head
			-- turn is under 1.5 px at 400 studs
			detail = 400,
			phoneDetail = 300,
			-- phones: how many of a piece's rigs move (travelling ones first; the rest keep still, or leave when they
			-- travel); the HANDOFF map3-4 game plan: gulls 6, seals still, the swings half
			pieces = {
				Gulls = { phone = 6 },
				Seals = { phone = 0 },
				Swings = { phone = 16 },
				-- m1 (2026-12-03, the owner's "Keep all of it"): the six NEW islands' life. They stand 420 to 640 studs from the
				-- floor's edge, past `detail`: what must be seen moving from the floor gets its own (the wheel and its cabins,
				-- the lights' swell, the bear's hoist block, the new flags). The carvers and bathers keep the rule: up close
				-- only (measured, a play test: the carvers' mallets cost 0.1 ms from the floor for 2 pixels). Skaters, the
				-- jumper and the ship's gulls travel (`tiers`); a piece's own `tiers` / `standTiers` (every 6th frame for the
				-- skaters: half a stud a step at 540 studs; every 8th for a 5 to 7 s swell of light) cut the work far off.
				Wheel = { detail = 1600, phoneDetail = 1600 },
				Lanterns = { detail = 1600, phoneDetail = 900, standTiers = { { 100000, 8 } } },
				Block = { detail = 1600, phoneDetail = 900 },
				NewFlags = { detail = 1100, phone = 8 },
				Carvers = { phone = 0, tiers = { { 250, 2 }, { 100000, 12 } } }, -- (their ice chips travel: far off, 5 a second)
				Bathers = { phone = 0 },
				Skaters = { phone = 3, tiers = { { 250, 2 }, { 100000, 6 } } },
				ShipGulls = { phone = 2 },
			},
		},
		-- C, the chimney smoke (27 sources in HT_Life.Fx, Smoke_<nn>): Shared/MapLife's own rule, phones keep the 8
		-- nearest the arena (the HANDOFF map3-4 game plan), each at its own rate
		smoke = { phone = 8 },
		-- MAP 3's PARTICLES, piece 3b (map3s-3b; the preview's pieces A, B, C, K, M, design/maps/suite/harbour_life.py):
		-- Shared/MapParticles in Shared/MapLife's loop. The emitters' looks are in the map's model (design/maps/suite/
		-- studio_harbour_particles.py, from the preview's numbers via harbour_particles_game.py); here how they behave.
		particles = {
			data = "HarbourParticles", -- K's sparkle paths (Config, generated by harbour_particles_luau.py)
			-- A: a FIXED field of snow over the arena and round it (600 x 600), born through its height from the floor to
			-- 100 up, so it is there from the first frame and thickest near the ground (owner 2026-11-29: "the snow
			-- shouldn't only render where you move and see ... it should already be scattered around the map and it should
			-- also be towards the ground more"; then "a little more falling snow" than his preview); phones 25% of it
			-- `prewarm`: seconds of flakes made at once when the map appears, so it is already snowing everywhere
			snow = { phone = 0.25, prewarm = 6 },
			-- B: the preview's three gusts in its 30 s loop (strength 1, 0.6, 0.9); the streaks skim the whole floor (a
			-- fixed field like the snow), phones 60% of them; the cornice puffs (in Fx) blow off the islands' lips at the
			-- preview's own moments, none on phones
			gusts = {
				cycle = 30,
				list = { { 1.5, 6.5, 1 }, { 11, 14.5, 0.6 }, { 19, 25, 0.9 } },
				ramp = 0.6,
			},
			-- (the spindrift STREAKS are OUT: owner 2026-12-01, "i don't like the snow effect that appears in a line,
			-- remove that"; no `streaks` entry and no Spindrift part in the model: the gusts now only time the cornice puffs)
			-- K: the glints run down the frozen fall only within `see` studs and in view; phones keep 4 of the 8
			fall = { phone = 4, see = 2000 },
			-- M: a faint puff at the heads of the fighters nearest the camera (within `reach`), each on its own beat;
			-- the look from the preview (a puff 0.36 -> 1.5-1.8 studs across, alpha 0.42, 1.8 forward and 0.7 up in 2.5 s)
			breath = {
				every = 2.5,
				count = 8,
				phone = 4,
				puffs = 2,
				reach = 150,
				mouth = { 0, -0.15, -0.75 }, -- from the head's centre (its front is -z)
				tilt = 21, -- degrees up from straight ahead
				speed = { 0.8, 1.2 },
				spread = 8,
				-- a runner's puff starts at their speed and slows behind them (Drag) instead of hanging where they were
				inherit = 0.8,
				drag = 1.2,
				life = 2.5,
				texture = "rbxassetid://119052464621710", -- FxKit Glow
				colour = { 244, 247, 252 },
				-- (the preview's alpha on the soft Glow image hardly showed; at 0.35 it hid a face seen from the front:
				-- between, less dimmed by the grey light)
				light = 0.3,
				size = { { 0, 0.7 }, { 1, 2.5, 0.3 } },
				transparency = { { 0, 1 }, { 0.1, 0.45 }, { 0.6, 0.68 }, { 1, 1 } },
			},
		},
	},
}

-- MAP 4 OF THE ARENA SUITE, the medieval map, "The King's Colosseum" (owner 2026-12-01/02; design/maps/suite/castle.py,
-- HANDOFF map4-1 .. map4-6, map4s-1): a colosseum's broken ring of stands round the circle, the king's castle to the north,
-- islands in the gaps. LIGHT A, a clear tournament day (his pick): a warm sun 46 degrees up over the lobby's left shoulder
-- (clock 13.7 at latitude 61 puts Roblox's sun on the preview's, found in a play test with Lighting:GetSunDirection).
-- HIS RULING 2026-12-02: the same blur and haze as the other maps, the stadium included (the blur is Map 1's, the density 0.34;
-- only the haze's COLOUR is this map's). THE DISTANCE RULE, his pick A 2026-12-02 ("this will apply to every map now"): the
-- nearest scenery about 470 studs from the middle, the islands in the gaps about 580.
-- NO LOW-GRAPHICS COPY of the islands: each real mesh carries an anchor near the middle (castle_game.py says why).
-- NOT IN THE ROTATION until the owner approves it (game.json Maps.Rotation); his admin panel can switch to it.
local castleEnvironment = deepCopy(meadowEnvironment)
castleEnvironment.sun =
	{ clockTime = 13.7, latitude = 61, colour = { 255, 240, 214 }, brightness = 3 }
castleEnvironment.ambient = {
	ambient = { 96, 104, 124 },
	outdoor = { 118, 128, 152 },
	bottom = { 40, 34, 26 },
	shadowSoftness = 0.2,
	diffuse = 0.8,
	specular = 0,
}
castleEnvironment.exposure = -0.15
castleEnvironment.grade =
	{ saturation = 0, contrast = 0.12, brightness = 0, tint = { 255, 252, 246 } }
castleEnvironment.atmosphere = {
	density = 0.34,
	offset = 0.35,
	colour = { 186, 218, 252 },
	decay = { 150, 196, 246 },
	glare = 0,
	haze = 0,
}
-- light A's own sky (design/maps/suite/castle_sky.py): one gradient with no line (the first one turned from white to blue within
-- 10 degrees and read as a band over the horizon: the same colours over twice the height now, map4s-1)
castleEnvironment.sky = {
	textures = {
		side = "rbxassetid://107128454640569",
		up = "rbxassetid://86734815859043",
		down = "rbxassetid://103354332092204",
	},
}
-- Map 1's leaves and petals fall from Map 1's trees: none here (doves, smoke and sparks come with the life)
castleEnvironment.motes = { list = {} }
-- the clouds keep out of the view to THE CASTLE (its tallest tower's top at +488)
castleEnvironment.landmarks = {
	{ name = "Castle", x = 0, y = 250, z = -820, radius = 250 },
}
-- every drift lane flies over this map's towers: Map 1's fly at 160 to 350, through the castle, the abbey and the trebuchet
do
	local lanes = {}
	for _, high in
		{
			{ across = -700, y = 900, length = 150, speed = 1.0, phase = 0.15, stretched = 0.5 },
			{ across = -950, y = 1080, length = 160, speed = 0.9, phase = 0.6, stretched = 0.6 },
			{ across = -1300, y = 1120, length = 150, speed = 1.1, phase = 0.85, stretched = 0.5 },
			{ across = 700, y = 560, length = 140, speed = 1.0, phase = 0.3, stretched = 0.5 },
			{ across = 900, y = 620, length = 150, speed = 0.9, phase = 0.72, stretched = 0.6 },
			{ across = 1150, y = 680, length = 150, speed = 1.1, phase = 0.5, stretched = 0.5 },
		}
	do
		table.insert(lanes, high)
	end
	castleEnvironment.clouds.drift.lanes = lanes
end
MapEnvironments.Maps.castle = {
	name = "The King's Colosseum",
	model = "Castle",
	codeObstacles = false,
	-- THE CIRCLE, Map 1's: radius 180 (castle_floor.py R, the floor's collider in the map model), the spawns at 0.9 of it
	arena = {
		semiX = 180,
		semiZ = 180,
		spawnShare = 0.9,
	},
	environment = castleEnvironment,
	-- the phone path: the far ring (1,100 to 1,550 studs out, hazed) and the grain over the painted floor come out of a
	-- phone's copy of the map
	phoneHide = { "_Far_", "HT_StoneGrain" },
	-- MAP 4's LIFE (owner 2026-12-02: "can make the stuff on the castles animate, like the flag, and everything else
	-- aswell", then "its good" watching it in his Blender; design/maps/suite/castle_life.py, map4-5, and the king's dragon,
	-- "yes this dragon is really good"): flags, the crowd's wave as the dragon passes, the joust, the maypole, the castle's
	-- gate and watch, the stands' sails and gates, the yards, the dragon on its 24 s lap. Their OWN KEYS (Config/CastleLife,
	-- castle_life_game.py + castle_life_luau.py) on the map's own parts in HT_Life, by Shared/MapLifeTracks.
	-- the map's sound (map4s-6, his pick "Sound for this map now"): Config/CastleSounds, played by Shared/MapSounds
	sounds = { data = "CastleSounds" },
	life = {
		near = 260,
		far = 2000,
		tracks = {
			data = "CastleLife",
			-- by the SCREEN (Core/LifeTracks.pace): a step of at most `px` pixels, so a rig moves every frame when its
			-- pixels need it and up to every `most` frames when they do not; a whole movement under `still` pixels keeps
			-- still (folk turning on the spot at 600 studs)
			-- (1.2, not 2: at 2 one third of the joust's gallery and two villagers stood still; owner 2026-12-03: "Make it
			-- so they're all cherring")
			screen = { px = 1.5, most = 6, still = 1.2 },
			phoneScreen = { px = 3, most = 6, still = 4 }, -- untested: phones come at the very end
			pieces = {
				Flags = { phone = 24 },
				Village = { phone = 12 },
				Stands = { phone = 10 },
			},
		},
		-- doves round the abbey's spire, ravens round the roost (castle_life.py's flocks: a lap in 12 s)
		flocks = {
			{
				kind = "Gull",
				centre = { 551.6, 390, -644 },
				radii = { 104, 84 },
				dir = 1,
				period = 12,
				phase = 0,
				count = 3,
				spread = 22,
				flap = 1.5,
				amp = 0.75,
			},
			{
				kind = "Gull",
				centre = { 551.6, 390, -644 },
				radii = { 92, 74 },
				dir = 1,
				period = 12,
				phase = 0.36,
				count = 3,
				spread = 22,
				flap = 1.5,
				amp = 0.75,
				phone = false,
			},
			{
				kind = "Gull",
				centre = { 551.6, 390, -644 },
				radii = { 80, 64 },
				dir = 1,
				period = 12,
				phase = 0.7,
				count = 3,
				spread = 22,
				flap = 1.5,
				amp = 0.75,
				phone = false,
			},
			{
				kind = "Jackdaw",
				centre = { -507.3, 320, -618.2 },
				radii = { 84, 67 },
				dir = -1,
				period = 12,
				phase = 0.1,
				count = 3,
				spread = 22,
				flap = 1.4,
				amp = 0.75,
			},
			{
				kind = "Jackdaw",
				centre = { -507.3, 320, -618.2 },
				radii = { 68, 54 },
				dir = -1,
				period = 12,
				phase = 0.6,
				count = 3,
				spread = 22,
				flap = 1.4,
				amp = 0.75,
				phone = false,
			},
		},
		smoke = { phone = 5 },
		particles = {}, -- nothing of its own: the smoke's and the sparks' pace for Reduced Motion (Shared/MapParticles)
	},
}

return MapEnvironments
