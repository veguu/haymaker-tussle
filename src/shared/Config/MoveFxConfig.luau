--!strict
-- MoveFxConfig - how the movement effects (the floor burst, the air gust, the bump, the drift puff) grow with
-- the movement that makes them. The owner, 2026-12-05: "the scale and visibility of the movement effects will
-- depend on the power and speed of the player's movement". Read by Core/MoveFxScale.
-- STARTING VALUES, to be tuned in play.

return {
	SlowSpeed = 16, -- studs a second: at or under this an effect is at its smallest and faintest
	FastSpeed = 84, -- at or over this it is at its biggest and plain to see (a full dash is 84)
	SmallSize = 0.6, -- the effect's size at SlowSpeed, against its built size
	BigSize = 1.25, -- and at FastSpeed
	FaintShow = 0.45, -- how visible it is at SlowSpeed (1 = as built)
	FullShow = 1, -- and at FastSpeed
	BoomFromCharge = 0.5, -- a dash charged at least this much (0 to 1) sets off with a shockwave
	-- THE HARD LANDING (Fx/HardLandFx, restarted 2026-12-11 from mI8kcuIM4zA 2:10.5-2:15.5, the slam;
	-- design/push-dash-restart/hard-landing-plan.md): a soft white ring flat on the floor, a pale splash under it, and a
	-- ring of grey-white cloud PLACED on even spokes at the ring's edge that rolls out a little and hangs. Size and
	-- visibility from the fall (Core/MoveFxScale.ofShare): lightest at Movement.HardLandFallSpeed, heaviest at FullFall.
	-- Distances are at size 1. STARTING VALUES: the Studio visit (plan section 6) measures them.
	HardLand = {
		On = 1, -- the look's switch (1 on, 0 off)
		FullFall = 150, -- studs/s of fall for the heaviest landing
		SmallSize = 0.7,
		BigSize = 1,
		FaintShow = 0.75,
		FullShow = 1,
		-- The ring: DustBlast's brighter "Transparenct Blast 5" under "Main", flat on the floor.
		RingSize = 5, -- particle Size when open: about 10 studs across, one body height of radius
		RingStart = 0.45, -- share of the open size it is born at (the reference's first drawing)
		RingSeconds = 0.35,
		RingBright = 1, -- Brightness; with RingBirth 0.5 it adds about 0.5 over the floor, under the bloom
		RingBirth = 0.5, -- transparency at birth, rising steadily to 1
		RingLift = 0.15, -- studs off the floor
		-- The splash: DustBlast's "Transparenct Blast 1" under "Wind", flat, matte grey-white, under the ring.
		SplashGrows = 1.25, -- its open size against the ring's
		SplashSeconds = 0.9,
		SplashBirth = 0.45, -- transparency at birth, held to SplashHold of its life, then gone
		SplashHold = 0.3,
		SplashLift = 0.08,
		SplashRGB = { 200, 199, 198 },
		-- The cloud ring: DustBlast's realistic smokes under "Smoke", one puff per spoke.
		-- Studio visit 66bdc80: 22 single puffs of Size 1.7 filmed as about 8 separate clumps a ring. A soft smoke
		-- fills only about 0.6 of its drawn square (dark cores about 2 studs across against 3.4 to 4.1 drawn), so
		-- neighbours 1.9 studs apart only touched, and one of the three textures draws as a pale thin wisp, which
		-- opened a gap at every third spoke. Now each spoke throws CloudPerSpoke puffs fanned CloudSpread each way,
		-- on more spokes, each bigger: about three visible puffs over every point of the band, wisp or not.
		CloudCount = 28, -- spokes per ring (was 22)
		CloudPerSpoke = 2, -- puffs thrown from each spoke
		CloudSpread = 9, -- degrees each way the puffs of one spoke fan round (and up and down) the band
		CloudSize = 2.1, -- particle Size (drawn about twice that across; was 1.7)
		CloudGrowFrom = 0.75, -- size at birth and at death, against CloudSize ...
		CloudGrowTo = 1.2, -- ... so it starts CloudGrowTo x Size up: never cut by the floor
		CloudFrom = 0.9, -- ring radii out where each puff leaves (the ring's open edge)
		CloudTo = 1.35, -- ring radii out where it stops (the reference's cloud band)
		CloudJitter = 0.08, -- share of the radius each spoke may sit in or out
		CloudDrag = 4, -- speed halves every 1/Drag s: distance = speed / (Drag x ln 2)
		CloudRise = 0.4, -- studs/s per second upward as it billows
		CloudSpin = 12, -- degrees/s each way
		CloudLife = { 2.6, 3 }, -- (was 2.4 to 3: a narrow range so the band fades as one, not puff by puff)
		CloudBirth = 0.5, -- transparency at birth, held to CloudHold of its life, then gone (was 0.3: puffs now
		-- lie about three deep, so each is thinner and the band keeps the reference's see-through grey)
		CloudHold = 0.55,
		CloudDelay = 0.08, -- seconds after the ring: when the ring reaches its edge
		CloudRGB = { 188, 186, 187 },
		-- The second cloud ring: heavy landings at good quality only, half a step round and further out.
		SecondFrom = 0.5, -- share of the heaviest fall it needs
		SecondQuality = 0.75, -- FxKit.QUALITY it needs
		SecondOut = 0.6, -- times CloudSize further out
		Far = 150, -- studs from the camera past which the look is skipped
		Rigs = 4, -- landings that can show at once; past that one is skipped, never cut short
	},

	-- THE PUSH DASH ON THE FLOOR (Fx/PushFloorFx, rebuilt 2026-12-11 from mI8kcuIM4zA 0:59.6, IQxr7-rXtUk 3:32.08 and
	-- 3:35.40; design/push-dash-restart/dash-floor-plan-draft.md). Each look has its own switch (1 on, 0 off), apart
	-- and switched apart. Light = the weakest push or turn, Heavy = the strongest.
	-- The kick-off dust: DustBlast's own smoke kicked back low along the floor from the heel.
	KickDustOn = 1, -- the kick-off dust's switch
	KickDustHidesPuff = 1, -- a push skips DashFx's old drawn puff while the new dust plays (owner question 3)
	KickDustLeastAdd = 20, -- studs/s the push added for the lightest dust ...
	KickDustFullAdd = 100, -- ... and for the heaviest (a standing push adds 100, one from a run 80)
	KickDustScaleLight = 0.2, -- size and throw against the artist's DustBlast
	KickDustScaleHeavy = 0.25,
	-- Times the scaled throw, so the far clouds stop 3 (light) and 4 (heavy) studs behind the heel. From Roblox's
	-- documented drag (speed halves every 1/Drag s: distance = speed / (Drag x ln 2)); board M1 checks it.
	KickDustSpeedLight = 0.7,
	KickDustSpeedHeavy = 0.75,
	KickDustLifeLight = 0.45, -- share of the artist's 1 to 1.5 s life
	KickDustLifeHeavy = 0.6,
	KickDustCountLight = 0.25, -- share of the artist's particle counts
	KickDustCountHeavy = 0.35,
	KickDustLeast = 8, -- never fewer clouds than this in all, so the wedge still merges on a phone
	KickDustLift = 0.7, -- studs above the floor the dust leaves from (the floor-seam rule; board M2 sets it)
	KickDustBack = 0.8, -- studs behind the root's middle: the heel
	KickDustFan = 10, -- degrees to each side
	KickDustTilt = 6, -- degrees the fan is lifted, and its spread up and down: level to 12 degrees up
	KickDustRise = 1, -- studs/s per second upward in place of the artist's fall, so clouds rise as they grow
	KickDustOpacity = 1, -- times how visible the artist's curve is (the turn ring's too: the dash has one dust)
	DustBigLayer = 0.6, -- the artist's Size-11 layer is this much smaller again
	DashDustRGB = { 205, 203, 199 }, -- the dash's floor dust colour (three numbers: Lune has no Color3)
	-- The line: ONE textured trail lying flat on the floor under the middle of the body for the push's fast part
	-- (down to CombatConfig.Dash.PushFastShare x Movement.RunSpeed, "the fast floor").
	StreakOn = 1, -- the line's switch
	StreakFullSpeed = 130, -- full width at this speed
	StreakWidth = 1.2, -- studs at full speed
	StreakSeconds = 0.45, -- life of each stretch
	StreakWaitSeconds = 0.25, -- how long it waits for the body to reach the fast floor
	StreakMaxSeconds = 0.9, -- the most it draws
	StreakLift = 0.15, -- studs off the floor
	StreakLight = 0.6, -- glow (set by eye)
	StreakBrightness = 2.5,
	-- The wake: a faint grey smoke trail along the same path, hidden until the line has died.
	WakeOn = 1, -- the wake's switch
	WakeWidth = 1.4, -- studs at full speed (70 % of it at the fast floor)
	WakeSeconds = 1.15, -- life of each stretch
	WakeTextureLength = 6, -- studs per tile of the smoke texture
	-- The turn burst: thin white rays along the floor and dust thrown flat round the feet into a ragged ring.
	TurnBurstOn = 1, -- the turn burst's switch
	TurnFullSpeed = 110, -- the heaviest turn at this speed (the lightest at CombatConfig.Dash.TurnBurstSpeed)
	TurnAfterPushSeconds = 1, -- only within this long after a push starts
	TurnWallReach = 5, -- a wall this close along the old heading means a bounce: no burst
	TurnDustScaleLight = 0.2, -- the ring 7.5 to 10.5 studs across
	TurnDustScaleHeavy = 0.27,
	TurnDustSpeedLight = 0.67, -- times the scaled throw (the same drag sum as the kick-off)
	TurnDustSpeedHeavy = 0.72,
	TurnDustCountLight = 0.5, -- share of the artist's counts
	TurnDustCountHeavy = 0.8,
	TurnDustLeast = 15, -- never fewer clouds than this in all
	TurnDustLifeLight = 0.55, -- share of the artist's life
	TurnDustLifeHeavy = 0.7,
	TurnDustLift = 0.7, -- studs above the floor
	TurnDustSpread = 10, -- degrees up and down (the artist's 50 would throw half of it into the floor)
	TurnRaysLight = 3, -- rays per burst
	TurnRaysHeavy = 5,
	-- Ray Size as it leaves. AirFx's lines of the same texture read about 4 studs long at 0.75, so these start
	-- about 8 to 10 studs long (board B4 measures it).
	TurnRaySizeLight = 1.5,
	TurnRaySizeHeavy = 1.9,
	TurnRayBrightness = 4,
	TurnRayLift = 0.45, -- studs above the floor: ankle height, never a punch's torso height

	-- THE WALL PUSH-OFF (Fx/WallPushFx, rebuilt 2026-12-11 from IQxr7-rXtUk 3:37.884-3:38.301, Jinwoo's pillar kick;
	-- design/push-dash-restart/wall-push-off-plan-draft.md). A soft pale ring of wind lying flat on the wall where the
	-- body kicked off, made of the WindAndSmokeOS original's six "Main" layers (PackFx WallRing), with a faint matte
	-- shade under it so it reads on pale stone, and a thin remnant stroke after it. Its own switches (1 on, 0 off).
	-- STARTING VALUES: the Studio visit measures size, turn and brightness.
	WallPushRingOn = 1, -- the ring's switch
	WallPushShadeOn = 1, -- the matte shade under it (not in the reference: the pale-stone necessity, owner question 1)
	WallPushRemnantOn = 0, -- the remnant stroke: off until the owner has seen the ring alone (owner question 9)
	-- Arrival speed (studs/s) for the biggest, plainest ring; the smallest is at the slowest a push-off can happen,
	-- Movement.RunSpeed x Dash.PushFastShare (75). The reference size (multiplier 1) falls at about 100.
	WallPushFullSpeed = 115,
	WallPushRingSize = 3.75, -- particle Size of the full ring at the reference size: drawn 7.5 studs across
	WallPushRingStart = 0.6, -- share of the full size the ring is born at (the reference's first frame)
	WallPushRingSpread = 0.5, -- times the artist's size envelope: strokes within +-20 % of the radius, one band
	WallPushRingSeconds = 0.16, -- the ring's life, +-0.02 (the reference's is gone by 0.15 s)
	WallPushRingBright = 1, -- times the artist's own Brightness
	WallPushRingGap = 0.4, -- studs off the wall's face
	WallPushShadeOpacity = 0.3, -- the shade's opacity at birth (0.2 if it greys the white on dark walls)
	WallPushRemnantSize = 1.8, -- particle Size of the remnant stroke at the reference size (about 2.35 studs tall)
	WallPushRemnantSeconds = 0.35,
	WallPushRemnantTurn = 0, -- degrees: the texture's own lean, so the stroke opens toward the leave side (measured)
	WallPushFaintBelow = 0.75, -- under this FxKit.QUALITY the two faintest ring layers are skipped
	WallPushHoldsTurn = 0.35, -- seconds after a push-off in which no turn burst fires for the same body
	-- Fitting the ring so no floor, side wall or ceiling cuts it (Core/WallRingFit): clearance, most lift, most
	-- sideways shift (studs), and the smallest it may be shrunk to (share of its size).
	WallPushFit = { Clear = 0.3, MaxLift = 2, MaxShift = 1.5, Least = 0.6 },

	-- THE WALL STICK (Fx/WallStickFx, Core/WallStickLook, rebuilt 2026-12-11 from ox-UqSuAV4w 3:50.867-3:55.833;
	-- design/push-dash-restart/wall-stick-plan-draft.md). A knocked body held in a wall: the wall itself broken round
	-- it (a dark round hole with a ragged lip, the wall's own colour darkened, full size on its first frame, lasting),
	-- and thin near-black flakes of that wall thrown from the hole's upper rim that slow at once and hang, tumbling.
	-- No dust and no glow. Its own switch. STARTING VALUES: the Studio visit
	-- (plan section 7, B1-B7) measures the textures' visible share, the drag law and the card's plane.
	WallStick = {
		On = 1, -- the look's switch (1 on, 0 off)
		-- Size and visibility from the knock's speed at the wall: smallest and faintest at CombatConfig.Knock.
		-- WallStickSpeed (55), biggest and plainest at CombatConfig.Punch.LaunchCeiling (95): Core/WallStickLook.band.
		SmallSize = 0.75,
		BigSize = 1,
		FaintShow = 0.8,
		FullShow = 1,
		-- The crater: visible diameter (studs, spikes included) at size 1, never under MinDiameter; its lowest point
		-- clears the floor by FloorClear (the floor-cut rule), so a grounded body's crater is about 7.4.
		Diameter = 10,
		MinDiameter = 5,
		FloorClear = 0.3,
		Lift = 1, -- studs the crater's middle sits above the body's root: the clip's held torso lift (plan 5)
		HoleShade = 0.45, -- the hole's transparency at full show: the wall seen through it at 45 % of its brightness
		LipShade = 0.1, -- the lip's transparency at full show
		LipScale = 1.04, -- the lip's size against the hole's, so its inner edge meets the hole's dark edge
		CardOut = 0.06, -- studs the hole lies off the wall's face
		LipOut = 0.03, -- the lip that much further out, so it always draws over the hole
		HoleShare = 0.85, -- share of the hole texture's width its drawn hole fills (board B1 measures it)
		LipShare = 0.85, -- the same for the lip texture
		Linger = 1, -- seconds the crater stays at full darkness after the body drops ...
		Fade = 0.9, -- ... and then fades over this long
		-- Rim probes: 8 short rays into the wall round the crater's edge. Past RimMissMax misses (a pillar, a wall's end,
		-- a window) it shrinks by ShrinkStep and looks once more; still missing, the hole and lip are skipped.
		RimProbeOut = 0.6,
		RimProbeDepth = 1.4,
		RimMissMax = 1,
		ShrinkStep = 0.7,
		-- The flakes: slabs (one shard each) and chips (a chain of two or three slivers each), at size 1 and QUALITY 1.
		Slabs = 8,
		SlabStuds = { 1, 2.6 }, -- visible size range
		SlabSpeed = { 16, 26 },
		SlabLife = { 1.4, 1.9 },
		SlabShare = 0.8, -- share of a shard frame its shard fills (board B1)
		SlabFrameRate = 0, -- 0: each slab keeps one random shard; 8 to 12 if the sheet is one shard turning (board B1)
		Chips = 4,
		ChipStuds = { 1.8, 3.6 }, -- the whole chain's span
		ChipSpeed = { 20, 32 },
		ChipLife = { 1.2, 1.6 },
		ChipShare = 0.9,
		Drag = 6, -- speed halves every 1/Drag s: they slow within 0.2 s, then hang (board B3 measures it)
		Sink = 4, -- studs/s per second downward: about 1 stud/s of sink once they hang
		UpTilt = 0.45, -- each rim point throws along normal + UpTilt x up + OutTilt x outward, about 24 degrees up ...
		OutTilt = 0.35, -- ... and 19 degrees away from the crater's middle
		Spread = 20, -- degrees
		RimAt = 0.85, -- the throw points sit at this share of the crater's visible radius
		CameraClear = 2.5, -- studs: a flake whose flight passes this close to the camera is not thrown
		-- The colour rule (Core/WallStickLook.colours): the wall's colour darkened, lighter broken stone on a dark wall.
		DarkWall = 0.35, -- brightness (0 to 1) under which a wall counts as dark
		LipDark = 0.3, -- the lip's share of the wall's colour
		FlakeDark = 0.18, -- the flakes' share
		LightStoneRGB = { 172, 166, 158 }, -- a dark wall's lip
		LightFlakeRGB = { 150, 145, 138 }, -- a dark wall's flakes
		RockRGB = { 120, 112, 104 }, -- a white textured wall with no painted colour counts as this
		MaxRigs = 6,
		-- THE BODY CLIP: the pressed-in pose (AnimController:WallStuck, plan section 5), a Blender clip named WallStuck.
		-- Until it has an id (Config/AnimAssetIds) or a Studio-registered clip, nothing plays and the knocked clip holds.
		ClipSnap = 0.1, -- seconds of the clip played at its own speed (contact and overshoot) ...
		ClipHoldEnd = 0.4, -- ... then stretched to fill the hold until this point of the clip, then the peel at speed 1
	},
}
