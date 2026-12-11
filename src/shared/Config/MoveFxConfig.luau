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
	-- THE HARD LANDING (Fx/LandingFx, rebuilt 2026-12-07 from mI8kcuIM4zA 2:10.7 and ox-UqSuAV4w 3:55.7): a thin
	-- white ring flat on the floor and the stone smoke rolled out low and wide. Light = a fall at
	-- Movement.HardLandFallSpeed, Heavy = twice that or more (the heavy end is the version filmed and kept).
	HardLandRingLight = 3.5, -- the ring's size when it has opened (a particle size, so about twice that across)
	HardLandRingHeavy = 6,
	HardLandDustSizeLight = 4.5, -- each cloud's size at the end of its life
	HardLandDustSizeHeavy = 7,
	HardLandDustSpeedLight = 18, -- studs/s outward at most; drag stops them a few body widths out
	HardLandDustSpeedHeavy = 30,
	HardLandDustLight = 12, -- clouds thrown
	HardLandDustHeavy = 24,

	-- THE PUSH DASH ON THE FLOOR (Fx/PushFloorFx, rebuilt 2026-12-11 from mI8kcuIM4zA 0:59.6, IQxr7-rXtUk 3:32.08 and
	-- 3:35.40; design/push-dash-restart/dash-floor-plan-draft.md). Each look has its own switch (1 on, 0 off), apart
	-- from CombatConfig.Dash.MoveFxOn. Light = the weakest push or turn, Heavy = the strongest.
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
	-- shade under it so it reads on pale stone, and a thin remnant stroke after it. Its own switches (1 on, 0 off),
	-- apart from CombatConfig.Dash.MoveFxOn. STARTING VALUES: the Studio visit measures size, turn and brightness.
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
}
