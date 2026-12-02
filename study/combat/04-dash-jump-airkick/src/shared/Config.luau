--!strict
-- Config - every number the punch timeline study uses, in one table. Pure data: Lune specs require it too.
--
-- Rules agreed with the owner (2026-11-23), word for word in report.md:
--   * The windup (startup) can be cancelled by ANY hit, a punch or a hazard. Once the punch is being thrown
--     (active) it can't be cancelled. "if 2 ppl punch at the same time, both will land, but if there was a
--     clear faster person then they will cancel the other persons wind up".
--   * Near-ties get a grace (TradeGrace): a punch whose throw was due within the grace after the hit counts as
--     already thrown. Two sizes are on the feel switch.
--   * The server runs the windup from when the click ARRIVES (no back-dating by ping).

local Config = {}

Config.Punch = {
	-- Phases, seconds. Startup is the windup before the throw; Active is the throw's live hitbox window.
	Startup = 0.16,
	Active = 0.05,
	-- Recovery after the punch: from the hit moment when it lands, from the end of Active when it misses.
	HitRecovery = 0.1,
	MissRecovery = 0.2,
	-- Piece 2 (User rule, brief 2026-11-23): a cancelled windup leaves a punch lockout of about the miss
	-- recovery, so the faster hit wins the exchange. Slide steering still works during it.
	CancelLockout = 0.2,
	-- A press this close before the punch is ready is remembered and thrown the moment it is ready.
	Buffer = 0.1,
	-- A hit lands while the target's punch is still winding up, but its throw was due within this much time:
	-- it counts as thrown (not cancelled), so both can land: a trade.
	-- The owner picked 0.10 by feel in Studio (2026-11-23, keys "2 5 7": startup 0.16, grace 0.10, steering 60).
	TradeGrace = 0.10,
	-- On a trade each fighter is knocked back by the OTHER's horizontal speed at this share of SpeedScale.
	TradeSpeedShare = 0.5,
	-- The hitbox: a box in the puncher's own frame, centred Offset studs in front of the root (Z is back in
	-- Roblox, so forward is -Z). Size is X wide, Y tall, Z deep. The target is a point at its root, grown by
	-- TargetRadius.
	-- Piece 3, second round: the owner, "the hitbox is too small". Bigger default (Hitbox size page; piece 2's is
	-- option 1). The box starts at the root and reaches Offset + Size/2 forward.
	HitboxSize = { x = 6, y = 6, z = 7 },
	HitboxOffset = { x = 0, y = 0, z = -3.5 },
	TargetRadius = 1,
	-- Sweep step inside the active window, seconds of interpolated time between checks.
	SweepStep = 1 / 240,
	-- Piece 3: the hitbox at speed (Hitbox page). Mode "fixed" = lead the attacker + rewind the target + the speed
	-- reach; "noreach" = lead + rewind only; "piece2" = neither (what the owner found "kinda bad").
	HitMode = "fixed" :: "fixed" | "noreach" | "piece2",
	-- How late the server sees a client-moved attacker (its physics buffer). The vault measured 0.18 s; this study
	-- re-measured it in Studio: 0.177 and 0.206 s (data/studio_checks_speed1.txt). Capped by LeadCap.
	LeadSeconds = 0.19,
	-- Piece 3, second round: the owner, the box "gets left behind when i run" on a 12-15 fps PC, where the server sees
	-- the body far later than 0.19 s (piece 2 measured 0.35-0.83 s for a bump). LiveLead measures each player's own
	-- delay while they play (their position reports matched against the server's samples) and leads by that,
	-- falling back to LeadSeconds until there are LiveLeadMinSamples.
	LiveLead = true,
	LiveLeadMinSamples = 5,
	LeadCap = 0.6,
	LeadMaxSpeed = 110, -- a little over the fastest run option (90): a lead can't come from speed nobody can reach
	LeadMaxYawRate = math.rad(900),
	LeadWindow = 0.1, -- seconds of server samples the lead's velocity is measured over
	-- How late the attacker's screen shows other bodies. The vault measured 0.175 s; this study's position-matching
	-- measured 0.201 and 0.232 s, but with 0.21 the server put targets ~0.035 s too far back (build speed-5: 2 studs
	-- along a crossing path, 3.5 studs on a head-on pass) against what the client's own screen showed. 0.175 (+ the
	-- press travel, ~0.015 s here) matches the screen. Capped.
	DisplayDelay = 0.175,
	RewindCap = 0.3,
	-- The press's trip to the server (arrival - its clock stamp) is taken off the lead and added to the rewind, up to this.
	TravelCap = 0.15,
	-- The speed reach: the box's front grows by this many studs per stud/s of the attacker's speed, up to SpeedReachMax.
	SpeedReach = 0.03,
	SpeedReachMax = 4,
	-- Server rate limit on punch requests (token bucket, per player).
	RequestsPerSecond = 8,
	RequestBurst = 3,
}

-- PLACEHOLDER knockback (piece 2 tunes it): Base + horizontal travel speed x SpeedScale, along the line from
-- the puncher to the target. BUMPER-CAR feel (the owner, 2026-11-23: "i want a sorta bumper car feel where you
-- just get bounced away and slide in the direction you were knocked instead of like actual knockback youd see in
-- a fighting game"): no hop, the body stays upright on a low-friction pad and slides until friction slows it.
-- Second round, same day: "the knockback shouldnt be that far, the distance and velocity should depend on how
-- fast the other person is going while punching", "the slide shouldnt be that slow", and "you should be able to
-- redirect it a little, with some resistance". So: a small Base, most of it from the puncher's speed, a
-- quicker stop, and a little steering.
--   Slide distance until StopSpeed is about (v^2 - StopSpeed^2) / (2 x SlideFriction x 196.2):
--   standing punch v = 24: about 3.7 studs; punch at walk speed 16: v = 56, about 25.4 studs.
Config.Knockback = {
	-- Piece 2 (the Knockback page; default "moderate"): launch = min(Base + puncher speed x SpeedScale, Cap) x the
	-- target's stagger multiplier, never above MaxSpeed. The aim is "moderate": a fast punch must not send the
	-- target too far to keep the combo going.
	Base = 20,
	-- Piece 3: re-scaled for the new speeds (one config change, brief): a punch at the top speed 55 (the owner's pick)
	-- launches 20 + 0.73 x 55 = 60, what piece 2's top speed 50 gave (20 + 0.8 x 50 = 60).
	SpeedScale = 0.73,
	Cap = 70,
	Up = 0,
	MaxSpeed = 250,
	-- The slide: the pad's friction (studs/s lost per second is about friction x gravity) and bounce.
	SlideFriction = 0.35,
	-- The pad's bounce. 0 since piece 2: it also bounced off the FLOOR (a hop). Fighters bump through the server
	-- now, and the wall's own (weighted) elasticity decides wall bounces.
	Bounce = 0,
	-- Steering while sliding: A/D push SIDEWAYS to the slide (relative to the slide, not the camera) at this many
	-- studs/s^2. It bends the path without adding speed. The owner wanted "wayyy" more curve than 25 gave.
	-- Piece 2: the owner, 2026-11-23: "the strength of the slide steer should start minimal and become more free as
	-- the knockback fades, because right now when you get punched you can just curve right back to the player who
	-- punched you". Strength = SteerAccel x (SteerMin + (1 - SteerMin) x (1 - speed / launch) ^ SteerPower).
	SteerAccel = 80,
	SteerMin = 0,
	SteerPower = 1,
	-- Control comes back once the slide is below StopSpeed (studs/s), never before MinSeconds or after MaxSeconds.
	StopSpeed = 12,
	MinSeconds = 0.25,
	MaxSeconds = 2.5,
}

-- Piece 2: the puncher's recoil on a landed hit (Recoil page). A push of Push studs/s straight back from the
-- target (fades at Run.PushDecay), the run speed cut by Damp at once, and the top speed held down by Damp,
-- recovering over Seconds along Curve ("easeOut" fast then settles, "smooth", "easeIn" late).
Config.Recoil = {
	Push = 8,
	Damp = 0.3,
	Seconds = 1,
	Curve = "easeOut",
}

-- Piece 2: stagger (User rule: studied here). A meter that rises with hits TAKEN and multiplies knockback:
-- multiplier = 1 + (MaxMultiplier - 1) x meter / Max, using the meter BEFORE this hit (as the old game). It
-- recovers RecoverPerSecond after RecoverDelay seconds without a hit. Shown on the HUD.
-- The owner picked "gentle" (2026-11-23).
Config.Stagger = {
	PerHit = 10,
	Max = 100,
	MaxMultiplier = 2.5,
	RecoverDelay = 2,
	RecoverPerSecond = 15,
}

-- Piece 2: bumper-car collisions between fighters (Bump page). Fighters never physically collide with each
-- other (a collision group); the server decides bumps instead. When a SLIDING fighter comes within Distance of
-- another and they close faster than MinClosing, along the line between them (n) the slider's speed vn splits:
-- the other gets n x vn x Transfer, the slider keeps its sideways part plus n x vn x (Keep - Rebound).
-- The owner picked "bounce" (2026-11-23), "for now, i might change the bump mechanic in the future".
Config.Bump = {
	Enabled = true,
	Transfer = 0.6,
	Keep = 0,
	Rebound = 0.4,
	Distance = 3.5,
	MinClosing = 10,
	PairCooldown = 0.5,
}

-- Piece 2: the wall block's bounce (Wall page). The owner on the physics bounce: "bouncy is not enough i just
-- rapidly bounce back slightly into the wall repeatedly". Now scripted (WallBounce.luau): a body moving at least
-- MinImpact into the wall leaves as a slide at max(impact x Restitution, MinRebound). Elasticity is the wall part's
-- own physics bounce, used only when Scripted is off.
Config.Wall = {
	Scripted = true,
	Elasticity = 0,
	Restitution = 1.3,
	MinRebound = 35,
	MinImpact = 8,
	Reach = 1.6,
	Cooldown = 0.3,
}

-- Piece 2: combos. After a hit, the attacker "catches" the target when it can punch again (ready) and the
-- target's root is within Reach studs. Hits on the same target less than ChainGap apart are one chain.
Config.Combo = {
	Reach = 6,
	Window = 3,
	ChainGap = 2.5,
}

-- Piece 2: car-like running (Momentum.luau). The owner picked camera-relative keys (2026-11-23). Starting point:
-- the old game's numbers (acceleration 42, top speed 50, turn 720 deg/s slow and 540 deg/s fast, coast hold
-- 0.4 s then a 2 s fall). The presets on the Run page replace the first block.
Config.Run = {
	-- The owner first picked "heavy" ("the heavy seems to be most similar to a car"), then after the stage B tries:
	-- "please put the run to old, i think heavy is too much". Old: accel 42, top 50, turn 720 slow / 540 fast.
	-- Piece 3 (brief, owner's picks from the boost-game reference): much higher speed reached quickly, tight carving
	-- at speed, a short stop on release. Default "fast": 0 -> 90 in 0.56 s; turn radius at top speed 90 / 400 deg/s
	-- = 12.9 studs; stop from top speed in ~23 studs. Piece 2's "old" is option 4 on the Run and Coast pages.
	-- Second round (the owner: "the max speed is way to high", "give more curve friction to the run ... some of them
	-- have a more curved turn"): top 65, a wider arc at speed (220 deg/s: radius ~14 studs once the curve friction
	-- has slowed it) and TurnDrag. The first round's "fast" (90, 400 deg/s, no drag) is option 4 on each page.
	-- Third round, the owner's picks: "run speed 55 (2), turn inbetween (3)".
	Acceleration = 120,
	MaxSpeed = 55,
	TurnRateLowSpeed = 900,
	TurnRateHighSpeed = 300,
	TurnDrag = 0.1,
	-- The at-speed turn rate applies from 40 studs/s up (see Momentum.turnRate).
	TurnBlendHighSpeed = 40,
	TurnBlendLowSpeed = 8,
	CoastHoldSeconds = 0.05,
	CoastFallSeconds = 0.35,
	CoastFallCurve = 1.5,
	BrakeDeceleration = 300,
	BrakeTurnAngle = 135,
	OverSpeedDeceleration = 150,
	RestSnapSpeed = 1,
	InputDeadzone = 0.05,
	PushDecay = 60,
	-- The held boost (Left Shift / gamepad L2): top speed 140, reached in ~0.15 s from 90, turning at most 300 deg/s
	-- (radius 26.7 at 140). Meter numbers are in Config.Boost.
	-- Second round: the owner, "i think we should remove the boost actually". Off (0); the code stays dormant.
	BoostSpeed = 0,
	BoostAcceleration = 350,
	BoostTurnRate = 300,
}

-- Piece 4: the Q dash (Dash.luau). User rule: tap only, a sudden fast burst along the FACING, strength scaled by the
-- running speed, 4 s cooldown with a clear not-ready cue, server-checked cooldown. Starting numbers (Dash page):
-- at rest +45 studs/s, at top speed 55 +45+0.8x55 = +89, capped at 100; full for 0.12 s then a smooth fade over
-- 0.18 s. Extra distance from the burst alone = strength x (Hold + Fade/2): 9.5 studs at rest, 18.7 at top speed.
-- First try (owner): "more forward-directional, so itll be stronger, more brief". Now +80 + 1.1 x speed (cap 150), full for
-- 0.08 s then a 0.12 s fade: rest +80 (11.2 studs extra), top speed +140 (19.6). The first numbers are "medium".
Config.Dash = {
	Base = 80,
	SpeedScale = 1.1,
	Max = 150,
	HoldSeconds = 0.08,
	FadeSeconds = 0.12,
	-- "you cannot turn very easily because theres a LOT of friction. dont make it so you cant turn at all though"
	-- (Dash turning page): 25% of the run's turn rate while the burst is on; each radian turned costs 1.5 of the burst
	-- (a 20 deg turn keeps ~48%).
	TurnFactor = 0.25,
	TurnBleed = 1.5,
	Cooldown = 4,
	-- The server accepts a dash up to this much before its cooldown ends (arrival jitter between two presses).
	ServerSlack = 0.15,
	RequestsPerSecond = 4,
	RequestBurst = 2,
	-- Proposal (the owner decides, "Dash + punch" page): false = a dash moves you and leaves the punch timeline
	-- alone; true = a dash also ends a MISSED punch's recovery at once (dash-cancel).
	CancelMissRecovery = false,
	Keys = { "Q", "ButtonB" },
}

-- Piece 4: the arc jump (Air.luau). User rule: Space is the arc jump only, a LOW forward arc like a car briefly
-- leaving the ground; height and distance scale with speed; extra downward velocity while falling. Starting
-- numbers (Jump page): up 40 + 0.25 x speed (rest: apex 4.1 studs, top speed: 7.5), forward +6 + 0.15 x speed;
-- falling gains 150 studs/s^2 on top of gravity (196.2). Air time about 0.37 s at rest, 0.5 s at top speed.
-- First try (owner): "the jump is too weak right now, doesnt go as high or as far as it should". Now up 55 + 0.35 x speed
-- (cap 90): apex 7.7 studs at rest, 14 at top speed; forward +15 + 0.35 x speed (top speed leaves at 89). The first
-- numbers are "low arc" on the Jump page.
Config.Jump = {
	-- Second try (owner): "the jump is too strong right now, should be more like a bounce so it shoundt be so fast". Now
	-- "bounce": up 45 + 0.25 x speed (apex 5.2 at rest, 8.8 at top speed), forward +5 + 0.1 x speed (top speed leaves at
	-- 65.5, not 89), and a lighter extra fall (80) so it floats a little. "stronger" stays on the Jump page.
	UpBase = 45,
	UpScale = 0.25,
	UpMax = 70,
	ForwardBase = 5,
	ForwardScale = 0.1,
	FallExtra = 80,
	-- Second try (owner): "you should be able to control the direction mid air" (changes the brief: no air control).
	-- In the air the heading turns toward the keys at AirTurnRate deg/s; the AirController pushes the flat velocity
	-- round to it with at most AirSteerAccel studs/s^2, keeping its speed (Air control page).
	AirTurnRate = 240,
	AirSteerAccel = 250,
	-- 2026-11-27 (owner): "the legs and torso should sink down in like a crouch-like pose, and then spring up". Space
	-- starts a crouch on the ground this long; the impulse fires at its end (Jump crouch page; 0 = instant).
	-- Was 0.5 after the v3 video ("at least 0.5s"); back to 0.1 after trying it (owner: "lets revert the crouch length
	-- wayy too long").
	SquatSeconds = 0.1,
	-- The old game: 3 s in a round, none in the lobby (Jump cooldown page).
	Cooldown = 3,
	Buffer = 0.12,
	Coyote = 0.1,
	MinAirSeconds = 0.12,
	ServerSlack = 0.15,
	RequestsPerSecond = 4,
	RequestBurst = 2,
	Keys = { "Space", "ButtonA" },
}

-- Piece 4: the air kick (Air.luau). User rule: left click in the air = a kick (on the ground it stays the jab).
-- Part 1's timeline with its own phases; Buffer, TradeGrace and CancelLockout are the punch's (trades and cancels
-- work the same). The box is in the KICK's frame: at the root, along the facing (or travel), pitched down by Pitch;
-- 5 wide, 7 tall, 7 deep, from the root out to 7 studs along that line. No auto aim (User rule).
-- The owner's answer (2026-11-26): the kick also lunges the body down along its line ("Lunge down").
-- Landing bonus: a hit within BonusWindow s before touchdown adds downward speed x BonusScale knockback, capped.
Config.Kick = {
	Startup = 0.08,
	Active = 0.18,
	HitRecovery = 0.15,
	MissRecovery = 0.3,
	Buffer = 0.1,
	TradeGrace = 0.10,
	CancelLockout = 0.2,
	-- 7 tall (was 5, build move-4): the lunge drops a low hop to the floor in about 0.1 s, so most kicks finish at
	-- ground level, where a 5-tall box tilted 40 deg down passed under a standing target 6 studs ahead (server log:
	-- target 3.84 up the box, edge 3.5).
	HitboxSize = { x = 5, y = 7, z = 7 },
	HitboxOffset = { x = 0, y = 0, z = -3.5 },
	TargetRadius = 1,
	Pitch = 40,
	Aim = "facing" :: "facing" | "travel",
	Lunge = 45,
	BonusWindow = 0.15,
	BonusScale = 0.5,
	BonusCap = 25,
}

-- Piece 3: the boost meter (BoostMeter.luau), owned by the server. Default: 100 drains in 2.9 s, refills in 5 s
-- after a 0.6 s wait; a start needs at least 15.
Config.Boost = {
	-- Second round: boost removed by the owner. Off: no key, no meter on the HUD, the server refuses every start.
	Enabled = false,
	Max = 100,
	MinStart = 15,
	DrainPerSecond = 35,
	RefillPerSecond = 20,
	RefillDelay = 0.6,
	-- The server logs (never punishes, in the study) a player whose server-measured speed is over
	-- MaxSpeed x OverSpeedSlack while not boosting or sliding: how a free boost would show up.
	OverSpeedSlack = 1.15,
	Keys = { "LeftShift", "ButtonL2" },
}

-- Piece 3: the speed camera (SpeedCam.luau), layered on the default camera. Default "chase".
Config.Camera = {
	Enabled = true,
	StartSpeed = 20,
	FovBase = 70,
	-- Second round: the owner, "the zoom out is too much, should only be slight".
	FovTop = 76,
	FovBoost = 0,
	PullBack = 2,
	BoostPullBack = 0,
	Drop = 1.5,
	PitchDown = 4,
	LinesFrom = 0.6,
	Smooth = 6,
	Follow = true,
	FollowRate = 3,
	FollowPause = 0.8,
}

-- How the run reaches physics (Drive.luau). "humanoid": Humanoid:Move + WalkSpeed set to the model's speed each
-- frame, facing by an AlignOrientation. "controller": a ControllerManager + GroundController (Humanoid state
-- machine off), BaseMoveSpeed and MovingDirection set each frame. Neither writes the root's CFrame or velocity.
Config.Drive = {
	-- The owner picked ControllerManager (2026-11-23).
	Mode = "controller" :: "humanoid" | "controller",
	-- GroundController: how quickly physics catches the model's speed. Small = it follows the model closely.
	-- 0.05 made the speed after a slide flicker 5.5 / 8.3 frame to frame (the controller overshooting); 0.1 is the
	-- try.
	AccelerationTime = 0.1,
	DecelerationTime = 0.1,
	-- Measured 2026-11-23: GroundOffset is to the root's BOTTOM, not its centre. 3 held the R6 root at y 3.97 (a
	-- Humanoid stands it at 3.00), so every knock dropped the body ~1 stud onto the pad and it bounced, losing
	-- a third of its slide speed per landing (43.5 -> 28.9 -> 20.8 -> 13.9). 2 = the root's centre at 3.
	GroundOffset = 2,
	Friction = 2,
	FacingResponsiveness = 60,
	-- Measured 2026-11-23: a body standing still under ControllerManager can fall ASLEEP (a Humanoid never does), and
	-- a knock on a sleeping body sometimes never moves it (3 of 6 bump-test knocks vs 0 of 6 with this on). A tiny
	-- upward impulse every frame keeps the assembly awake.
	KeepAwake = true,
}

-- Piece 3: VFX textures (made in Blender, art/punch_wind; uploaded with the Studio MCP).
Config.Vfx = {
	Streak = "rbxassetid://109549492544349",
	Haze = "rbxassetid://102628459937709",
	-- v2 (all made in Blender): the cone mesh surface, the ring band, the wind trail, the sparkle shard. The meshes are
	-- ReplicatedStorage.StudyVfxAssets.PunchCone (asset 131195938342845) and PunchRing (89577748603876), kept in the
	-- place file (not Rojo).
	Cone = "rbxassetid://93852864680933",
	Ring = "rbxassetid://115672444808961",
	Trail = "rbxassetid://109014223427549",
	Spark = "rbxassetid://113738053494067",
	-- A wind band that fills its width (for beams and trails; the needle streak was too thin on them, build vfx-3).
	Band = "rbxassetid://110047891421161",
	-- v3: a soft glow puff, a thin curved slash (true points, soft glow), a hook-shaped wind wisp. The rounded front is
	-- ReplicatedStorage.StudyVfxAssets.PunchDome (asset 79904934338431).
	Glow = "rbxassetid://101602701184517",
	Slash = "rbxassetid://133310049877210",
	Hook = "rbxassetid://90114916402756",
	-- The punch burst is drawn this many times the hitbox (the owner: "2x the box").
	PunchScale = 2,
	-- v4 (look A): the cel wind sheet drawn in Blender. A beam lays a texture's VERTICAL axis along its length (measured
	-- with a straight test beam, build vfx-8: the sideways drawing stood across the beam as an oval), so this is the
	-- drawing turned a quarter turn (art/punch_wind/sheet_tex_v.png): tail at Attachment0, head at Attachment1.
	Sheet = "rbxassetid://132864184458684",
	-- v8 (swing; art/punch_wind/v8_*.png, source swing_v8_textures.blend): the older textures were flat white ("a bit
	-- plain", owner 2026-11-24). Each has a white-hot core and pale-cyan edges baked in. Comet: a streak tapering to a
	-- true point, length along the image's vertical. RingBand: a band that fills its width, core off-centre.
	Comet = "rbxassetid://131560068272743",
	Star = "rbxassetid://72900126491077",
	Core = "rbxassetid://134571049227557",
	RingBand = "rbxassetid://95208891304088",
	-- v9 (art/punch_wind/v9_*.png): two cel cloud puffs (white on top, pale blue underneath, thinner in the middle)
	-- and a curling wisp that tapers to a point. Single frames; the emitters swell, spin and fade them.
	PuffA = "rbxassetid://110439429809415",
	PuffB = "rbxassetid://106991967312798",
	Wisp = "rbxassetid://122718937410810",
	-- v10 (art/punch_wind/v10_*.png): several textures per job, after the owner's "a combination of textures for each
	-- one". Smoke (dull): two soft billows, strands, breaking-up flecks. RingBand10: a beam band with a bright rim near
	-- one edge and streaks fading to the other. Hair3 / Hair2: hair-thin strands for hoop beams. SoftCore: a white-hot
	-- streak core pointed at both ends. Beam textures have their length along the image's vertical.
	SmokeA = "rbxassetid://106695497519994",
	SmokeB = "rbxassetid://78988971111705",
	SmokeStrands = "rbxassetid://102895513566217",
	SmokeFleck = "rbxassetid://70441001319672",
	RingBand10 = "rbxassetid://76341585387907",
	Hair3 = "rbxassetid://103825777771936",
	Hair2 = "rbxassetid://108846753706760",
	SoftCore = "rbxassetid://78250069556848",
	-- v11 (art/punch_wind/v11_*.png), from the effect tables of V20 and V22 (vault "Punch Swing References V20 and
	-- V22 - Every Layer Measured"). HoopBrush: V22's grey brushed hoop band with dark streaks (dull). Needle: thin
	-- white-hot line pointed at both ends. Dash: slim diamond spark. Disc: milky ring fill with motion streaks.
	-- InkWisp: dark smoky wisp. Shard: glassy blade with a forked tip. Length along the image's vertical.
	HoopBrush = "rbxassetid://134940453442869",
	Needle = "rbxassetid://101086131542228",
	Dash = "rbxassetid://85386021122744",
	Disc = "rbxassetid://112281459450821",
	InkWisp = "rbxassetid://99431165423292",
	Shard = "rbxassetid://78805674029250",
	-- v12 (test punch, 2026-11-24): LIBRARY textures, allowed for study builds only ("Library ok for study", owner).
	-- Picked from the vault tutorial study (63 VFX Creation/How Roblox VFX Is Built - From 18 Tutorials); white
	-- crisp silhouettes, coloured by the emitter. What ships is still made in Blender.
	LibWindC = "rbxassetid://13832097149", -- Ampro Wind1: thin C-ring, one gap
	LibSlashWind = "rbxassetid://16009567511", -- Ampro SlashWind: thin uneven ring with darker streaks
	LibWindTorn = "rbxassetid://14858385745", -- Ampro Wind2: ring with torn puffs on one side
	LibLight = "rbxassetid://16010390262", -- Ampro Light: soft vertical lozenge (flash line, streak core)
	LibDot = "rbxassetid://14111878332", -- Ampro Dots1: one off-centre dot (orbiting embers)
	LibSpike = "rbxassetid://13802469635", -- Ampro Shards1: thin 4-point vertical spike (glass shard)
	LibLensLine = "rbxassetid://7845168136", -- Yona Lines: thin horizontal lens line (needles, edge streaks)
	LibRing = "rbxassetid://7919579655", -- Yona Ring: thin ring with a soft inner glow
	LibSpark = "rbxassetid://6763809313", -- Yona Sparks: vertical lozenge spark
	LibStarFlip = "rbxassetid://15442057794", -- Yona Hit-01: small 4-point stars, 4x4 flipbook
	LibShockFlip = "rbxassetid://16477162837", -- Yona ShockWave: 4x4 ring sweep flipbook
	LibHairline = "rbxassetid://7994629137", -- OneBeams Shards: hairline
	LibGlow = "rbxassetid://187823474", -- Twist glow: soft blob
	LibGlowHot = "rbxassetid://9973574373", -- Yona Glow1: hot round glow
	LibSmokeFlip = "rbxassetid://70915577071628", -- xulvil smoke5: 4x4 puff flipbook
	-- v13: beam strips (length along the image's vertical), library, study only.
	LibBeamWisp = "rbxassetid://12781821406", -- Jam Pro beam sphere (T19): wispy multi-strand streak
	LibBeamTorn = "rbxassetid://128022764849916", -- Twist VFX slash (T15): torn beam strip
	-- v16 (2026-11-24): look C's wind cone. The mesh is ReplicatedStorage.StudyVfxModels.WindCone (asset
	-- 111396606363513, made in Blender: art/punch_wind/wind_sheet_v16.blend, v16_wind_cone.glb); these are its texture
	-- flipbook, made in Blender too. v17 (wind_sheet_v17.blend, material v17_wind_cone, v17_cone_f00-15.png): PURE
	-- WHITE, shaped by alpha only. Bands of wind round the contour lines of one slow noise, so the gaps are ovals INSIDE
	-- the wind that stay put and grow: a few streaks sweep in from behind and build the cone (f00-03), the fullest
	-- frame still has gaps (f04), the bands thin quickly (f05-07), then thin and fade slowly (f08-15). Even spacing
	-- over the cone's life. (v16's ten frames were 131328950604060 ... 119830810021350.)
	-- v24 (owner on vfx-46: "too stringy rather than a fluctuating gust of wind ... the gaps need to be circular"):
	-- v24_cone_f00-15.png, material v24_wind_gust in wind_sheet_v17.blend: strands only in f00-01 (fading out by f03),
	-- then a gusting sheet = bands on the contour lines of one slow noise, so its gaps are ROUND holes that stay put and
	-- grow; soft see-through cone f02-05, bloom f06-07, holes grow f08-11, fade f12-15 (40 ms each, reference-timed).
	-- Drawn from ReplicatedStorage.StudyVfxModels.WindConeV24Frames; this list preloads.
	WindConeFrames = {
		"rbxassetid://110487206110578",
		"rbxassetid://140568312904128",
		"rbxassetid://76617828488263",
		"rbxassetid://114707487865708",
		"rbxassetid://88364854764144",
		"rbxassetid://110793263804108",
		"rbxassetid://72269500231817",
		"rbxassetid://128817762463425",
		"rbxassetid://134262303508166",
		"rbxassetid://71204023365921",
		"rbxassetid://133908210214556",
		"rbxassetid://79524309094785",
		"rbxassetid://119737931865648",
		"rbxassetid://73028886284227",
		"rbxassetid://117995431921339",
		"rbxassetid://81820864924437",
	},
}

-- The feel switch, piece 2: E / R step through PAGES, number keys 1-4 pick a preset on the page shown.
-- Each option's `set` is written into the named Config table on the server AND every client.
export type Option = { label: string, set: { [string]: any } }
export type Page = { name: string, target: string, options: { Option }, default: number }
Config.Pages = {
	{
		name = "Run",
		target = "Run",
		default = 2,
		options = {
			{ label = "top 65, accel 130", set = { Acceleration = 130, MaxSpeed = 65 } },
			{ label = "top 55, accel 120", set = { Acceleration = 120, MaxSpeed = 55 } },
			{ label = "top 75, accel 140", set = { Acceleration = 140, MaxSpeed = 75 } },
			{
				label = "top 90, accel 160 (first try)",
				set = { Acceleration = 160, MaxSpeed = 90 },
			},
		},
	},
	{
		name = "Turn",
		target = "Run",
		default = 3,
		options = {
			{
				label = "curved: 220 deg/s at speed, curve friction 20%",
				set = { TurnRateLowSpeed = 900, TurnRateHighSpeed = 220, TurnDrag = 0.2 },
			},
			{
				label = "wider: 170 deg/s at speed, curve friction 25%",
				set = { TurnRateLowSpeed = 900, TurnRateHighSpeed = 170, TurnDrag = 0.25 },
			},
			{
				label = "in between: 300 deg/s at speed, curve friction 10%",
				set = { TurnRateLowSpeed = 900, TurnRateHighSpeed = 300, TurnDrag = 0.1 },
			},
			{
				label = "tight (first try): 400 deg/s, no curve friction",
				set = { TurnRateLowSpeed = 900, TurnRateHighSpeed = 400, TurnDrag = 0 },
			},
		},
	},
	{
		name = "Coast",
		target = "Run",
		default = 1,
		options = {
			{
				label = "short stop: hold 0.05 s, fall 0.35 s; brake 300",
				set = { CoastHoldSeconds = 0.05, CoastFallSeconds = 0.35, BrakeDeceleration = 300 },
			},
			{
				label = "dead stop: hold 0, fall 0.2 s; brake 400",
				set = { CoastHoldSeconds = 0, CoastFallSeconds = 0.2, BrakeDeceleration = 400 },
			},
			{
				label = "slide a bit: hold 0.15 s, fall 0.7 s; brake 220",
				set = { CoastHoldSeconds = 0.15, CoastFallSeconds = 0.7, BrakeDeceleration = 220 },
			},
			{
				label = "piece 2: hold 0.4 s, fall 2 s; brake 60",
				set = { CoastHoldSeconds = 0.4, CoastFallSeconds = 2, BrakeDeceleration = 60 },
			},
		},
	},
	{
		name = "Camera",
		target = "Camera",
		default = 1,
		options = {
			{
				label = "slight: FOV 70 -> 76, back +2, follows behind",
				set = { Enabled = true, FovTop = 76, PullBack = 2, Drop = 1.5, Follow = true },
			},
			{
				label = "very slight: FOV 70 -> 73, back +1, follows behind",
				set = { Enabled = true, FovTop = 73, PullBack = 1, Drop = 1, Follow = true },
			},
			{
				label = "slight, no follow (mouse only)",
				set = { Enabled = true, FovTop = 76, PullBack = 2, Drop = 1.5, Follow = false },
			},
			{ label = "off (default camera)", set = { Enabled = false } },
		},
	},
	{
		name = "Hitbox size",
		target = "Punch",
		default = 2,
		options = {
			{
				label = "piece 2: 4.5 wide, 5 deep, reaches 5.5",
				set = {
					HitboxSize = { x = 4.5, y = 5, z = 5 },
					HitboxOffset = { x = 0, y = 0, z = -3 },
				},
			},
			{
				label = "bigger: 6 wide, 7 deep, reaches 7",
				set = {
					HitboxSize = { x = 6, y = 6, z = 7 },
					HitboxOffset = { x = 0, y = 0, z = -3.5 },
				},
			},
			{
				label = "big: 7.5 wide, 9 deep, reaches 9",
				set = {
					HitboxSize = { x = 7.5, y = 6, z = 9 },
					HitboxOffset = { x = 0, y = 0, z = -4.5 },
				},
			},
		},
	},
	{
		name = "Hitbox",
		target = "Punch",
		default = 1,
		options = {
			{ label = "fixed: lead + rewind + speed reach", set = { HitMode = "fixed" } },
			{ label = "lead + rewind, no speed reach", set = { HitMode = "noreach" } },
			{ label = "piece 2 (no lead, no rewind)", set = { HitMode = "piece2" } },
		},
	},
	{
		name = "Arena",
		target = "Arena",
		default = 2,
		options = {
			{ label = "radius 70 (piece 2)", set = { Radius = 70 } },
			{ label = "radius 160", set = { Radius = 160 } },
			{ label = "radius 250", set = { Radius = 250 } },
		},
	},
	{
		name = "Drive",
		target = "Drive",
		default = 2,
		options = {
			{ label = "Humanoid: Move + WalkSpeed", set = { Mode = "humanoid" } },
			{ label = "ControllerManager: GroundController", set = { Mode = "controller" } },
		},
	},
	{
		name = "Knockback",
		target = "Knockback",
		default = 2,
		options = {
			{
				label = "short: 16 + 0.38 x speed, cap 50, friction 0.45",
				set = { Base = 16, SpeedScale = 0.38, Cap = 50, SlideFriction = 0.45 },
			},
			{
				label = "moderate (re-scaled): 20 + 0.73 x speed, cap 70, friction 0.35",
				set = { Base = 20, SpeedScale = 0.73, Cap = 70, SlideFriction = 0.35 },
			},
			{
				label = "far: 24 + 0.92 x speed, cap 100, friction 0.3",
				set = { Base = 24, SpeedScale = 0.92, Cap = 100, SlideFriction = 0.3 },
			},
			{
				label = "piece 2 moderate: 20 + 0.8 x speed, cap 70, friction 0.35",
				set = { Base = 20, SpeedScale = 0.8, Cap = 70, SlideFriction = 0.35 },
			},
		},
	},
	{
		name = "Recoil",
		target = "Recoil",
		default = 2,
		options = {
			{ label = "none", set = { Push = 0, Damp = 0, Seconds = 1, Curve = "smooth" } },
			{
				label = "light: push 8, damp 30%, eases out over 1 s",
				set = { Push = 8, Damp = 0.3, Seconds = 1, Curve = "easeOut" },
			},
			{
				label = "medium: push 14, damp 50%, smooth over 1 s",
				set = { Push = 14, Damp = 0.5, Seconds = 1, Curve = "smooth" },
			},
			{
				label = "heavy: push 20, damp 70%, late (ease in) over 1 s",
				set = { Push = 20, Damp = 0.7, Seconds = 1, Curve = "easeIn" },
			},
		},
	},
	{
		name = "Stagger",
		target = "Stagger",
		default = 2,
		options = {
			{
				label = "off",
				set = {
					PerHit = 0,
					Max = 100,
					MaxMultiplier = 1,
					RecoverDelay = 3,
					RecoverPerSecond = 10,
				},
			},
			{
				label = "gentle: 10/hit, up to 2.5x, recovers 15/s after 2 s",
				set = {
					PerHit = 10,
					Max = 100,
					MaxMultiplier = 2.5,
					RecoverDelay = 2,
					RecoverPerSecond = 15,
				},
			},
			{
				label = "old: 7.2/hit, up to 6x, recovers 10/s after 3 s",
				set = {
					PerHit = 7.2,
					Max = 100,
					MaxMultiplier = 6,
					RecoverDelay = 3,
					RecoverPerSecond = 10,
				},
			},
		},
	},
	{
		name = "Bump",
		target = "Bump",
		default = 4,
		options = {
			{ label = "pass through (no bumps)", set = { Enabled = false } },
			{
				label = "billiard: hit body takes 80%, slider keeps 20%",
				set = { Enabled = true, Transfer = 0.8, Keep = 0.2, Rebound = 0 },
			},
			{
				label = "split: both slide on at 50%",
				set = { Enabled = true, Transfer = 0.5, Keep = 0.5, Rebound = 0 },
			},
			{
				label = "bounce: hit body takes 60%, slider bounces back 40%",
				set = { Enabled = true, Transfer = 0.6, Keep = 0, Rebound = 0.4 },
			},
		},
	},
	{
		name = "Wall",
		target = "Wall",
		default = 2,
		options = {
			{
				label = "physics bounce 0.9 (what you tried)",
				set = { Scripted = false, Elasticity = 0.9 },
			},
			{
				label = "bumper 1.0: leave at impact speed, at least 25",
				set = { Scripted = true, Elasticity = 0, Restitution = 1.0, MinRebound = 25 },
			},
			{
				label = "bumper 1.3: leave at 1.3 x impact, at least 35",
				set = { Scripted = true, Elasticity = 0, Restitution = 1.3, MinRebound = 35 },
			},
			{
				label = "bumper 1.6: leave at 1.6 x impact, at least 45",
				set = { Scripted = true, Elasticity = 0, Restitution = 1.6, MinRebound = 45 },
			},
		},
	},
	{
		name = "Slide steer",
		target = "Knockback",
		default = 2,
		options = {
			{
				label = "fades in: 60, starts at 10%",
				set = { SteerAccel = 60, SteerMin = 0.1, SteerPower = 1 },
			},
			{
				label = "fades in: 80, starts at 0%",
				set = { SteerAccel = 80, SteerMin = 0, SteerPower = 1 },
			},
			{
				label = "fades in late: 80, starts at 0%, squared",
				set = { SteerAccel = 80, SteerMin = 0, SteerPower = 2 },
			},
			{
				label = "flat 60 (piece 1: full from the start)",
				set = { SteerAccel = 60, SteerMin = 1, SteerPower = 1 },
			},
		},
	},
	{
		name = "Punch",
		target = "Punch",
		-- 5 (startup 0.30) while the swing VFX is built: owner, 2026-11-24, "might be a good idea to set the windup to the
		-- longer version", then "make the windup even longer". The piece 1 pick is still option 1 (startup 0.16).
		-- 4 (startup 0.22) again since v54 (= v46, owner: "revert to v46 for now"); 5 (0.30) and 6 (0.45) stay as options.
		-- 7 (startup 0.27) since 2026-11-25: the heavy CrossRight punch (owner: "somewhere ebtween 0.25-0.3, whichever
		-- seems good for you"); the clip's own strike is at 0.267 s, so it plays at about 1x.
		-- 4 again since 2026-11-26: back to the practice JabRight (owner: "go back to the original jab"), its v54 timing.
		default = 4,
		options = {
			{
				label = "startup 0.16, grace 0.10 (piece 1 pick)",
				set = { Startup = 0.16, TradeGrace = 0.10 },
			},
			{ label = "startup 0.12, grace 0.10", set = { Startup = 0.12, TradeGrace = 0.10 } },
			{ label = "startup 0.16, grace 0.05", set = { Startup = 0.16, TradeGrace = 0.05 } },
			{ label = "startup 0.22, grace 0.10", set = { Startup = 0.22, TradeGrace = 0.10 } },
			-- 5: added 2026-11-24 for the swing VFX (owner: "make the windup even longer")
			{ label = "startup 0.30, grace 0.10", set = { Startup = 0.30, TradeGrace = 0.10 } },
			-- 6: added 2026-11-24 so the windup streaks' smooth 0.36 s draw-out (staggered to 0.44 s) is done by the release
			{ label = "startup 0.45, grace 0.10", set = { Startup = 0.45, TradeGrace = 0.10 } },
			-- 7: added 2026-11-25 for the heavy cross
			{
				label = "startup 0.27, grace 0.10 (heavy cross)",
				set = { Startup = 0.27, TradeGrace = 0.10 },
			},
		},
	},
	-- Piece 4 pages.
	{
		name = "Dash",
		target = "Dash",
		-- 4 since the first try (owner: "stronger, more brief").
		default = 4,
		options = {
			{
				label = "short: +35 + 0.6 x speed, 0.10 s + 0.15 fade",
				set = {
					Base = 35,
					SpeedScale = 0.6,
					Max = 80,
					HoldSeconds = 0.10,
					FadeSeconds = 0.15,
				},
			},
			{
				label = "medium: +45 + 0.8 x speed, 0.12 s + 0.18 fade",
				set = {
					Base = 45,
					SpeedScale = 0.8,
					Max = 100,
					HoldSeconds = 0.12,
					FadeSeconds = 0.18,
				},
			},
			{
				label = "long: +55 + 1.0 x speed, 0.15 s + 0.22 fade",
				set = {
					Base = 55,
					SpeedScale = 1.0,
					Max = 120,
					HoldSeconds = 0.15,
					FadeSeconds = 0.22,
				},
			},
			{
				label = "sharp: +80 + 1.1 x speed, 0.08 s + 0.12 fade",
				set = {
					Base = 80,
					SpeedScale = 1.1,
					Max = 150,
					HoldSeconds = 0.08,
					FadeSeconds = 0.12,
				},
			},
		},
	},
	{
		name = "Dash turning",
		target = "Dash",
		default = 2,
		options = {
			{
				label = "light friction: 50% turn rate, 0.8 of the burst per radian",
				set = { TurnFactor = 0.5, TurnBleed = 0.8 },
			},
			{
				label = "a LOT of friction: 25% turn rate, 1.5 per radian",
				set = { TurnFactor = 0.25, TurnBleed = 1.5 },
			},
			{
				label = "heavier: 15% turn rate, 2.5 per radian",
				set = { TurnFactor = 0.15, TurnBleed = 2.5 },
			},
			{
				label = "first try: free turning, no friction",
				set = { TurnFactor = 1, TurnBleed = 0 },
			},
		},
	},
	{
		name = "Dash + punch",
		target = "Dash",
		default = 1,
		options = {
			{ label = "dash leaves the punch alone", set = { CancelMissRecovery = false } },
			{ label = "dash ends a missed punch's recovery", set = { CancelMissRecovery = true } },
		},
	},
	{
		name = "Jump",
		target = "Jump",
		-- 4 after the first try (owner: "too weak"), 5 after the second (owner: "more like a bounce").
		default = 5,
		options = {
			{
				label = "flat hop: up 32 + 0.2 x speed, fwd +4",
				set = {
					UpBase = 32,
					UpScale = 0.2,
					UpMax = 70,
					ForwardBase = 4,
					ForwardScale = 0.1,
				},
			},
			{
				label = "low arc: up 40 + 0.25 x speed, fwd +6 + 0.15 x speed",
				set = {
					UpBase = 40,
					UpScale = 0.25,
					UpMax = 70,
					ForwardBase = 6,
					ForwardScale = 0.15,
				},
			},
			{
				label = "bigger arc: up 50 + 0.3 x speed, fwd +8 + 0.2 x speed",
				set = {
					UpBase = 50,
					UpScale = 0.3,
					UpMax = 70,
					ForwardBase = 8,
					ForwardScale = 0.2,
				},
			},
			{
				label = "stronger: up 55 + 0.35 x speed, fwd +15 + 0.35 x speed",
				set = {
					UpBase = 55,
					UpScale = 0.35,
					UpMax = 90,
					ForwardBase = 15,
					ForwardScale = 0.35,
				},
			},
			{
				label = "bounce: up 45 + 0.25 x speed, fwd +5 + 0.1 x speed",
				set = {
					UpBase = 45,
					UpScale = 0.25,
					UpMax = 70,
					ForwardBase = 5,
					ForwardScale = 0.1,
				},
			},
		},
	},
	{
		name = "Jump cooldown",
		target = "Jump",
		default = 1,
		options = {
			{ label = "round: 3 s", set = { Cooldown = 3 } },
			{ label = "lobby: none", set = { Cooldown = 0 } },
		},
	},
	{
		name = "Fall",
		target = "Jump",
		-- 4 since the second try ("more like a bounce").
		default = 4,
		options = {
			{ label = "plain gravity (no extra)", set = { FallExtra = 0 } },
			{ label = "heavy: +150 while falling", set = { FallExtra = 150 } },
			{ label = "heavier: +300 while falling", set = { FallExtra = 300 } },
			{ label = "bouncy: +80 while falling", set = { FallExtra = 80 } },
		},
	},
	{
		name = "Jump crouch",
		target = "Jump",
		default = 4,
		options = {
			{ label = "crouch 0.5 s", set = { SquatSeconds = 0.5 } },
			{ label = "crouch 0.65 s", set = { SquatSeconds = 0.65 } },
			{ label = "crouch 0.8 s", set = { SquatSeconds = 0.8 } },
			{ label = "crouch 0.1 s (the first crouch)", set = { SquatSeconds = 0.1 } },
		},
	},
	{
		name = "Air control",
		target = "Jump",
		default = 3,
		options = {
			{ label = "none (the arc carries on)", set = { AirTurnRate = 0, AirSteerAccel = 0 } },
			{
				label = "light: turn 120 deg/s, push 150",
				set = { AirTurnRate = 120, AirSteerAccel = 150 },
			},
			{
				label = "medium: turn 240 deg/s, push 250",
				set = { AirTurnRate = 240, AirSteerAccel = 250 },
			},
			{
				label = "strong: turn 400 deg/s, push 400",
				set = { AirTurnRate = 400, AirSteerAccel = 400 },
			},
		},
	},
	{
		name = "Air kick",
		target = "Kick",
		default = 1,
		options = {
			{
				label = "lunge 45 along a 40 deg line, aim = facing",
				set = { Lunge = 45, Pitch = 40, Aim = "facing" },
			},
			{
				label = "lunge 45 along a 40 deg line, aim = travel",
				set = { Lunge = 45, Pitch = 40, Aim = "travel" },
			},
			{
				label = "steeper: lunge 60 along 55 deg, aim = facing",
				set = { Lunge = 60, Pitch = 55, Aim = "facing" },
			},
			{
				label = "no lunge (box points down only), 40 deg",
				set = { Lunge = 0, Pitch = 40, Aim = "facing" },
			},
		},
	},
	{
		name = "Kick bonus",
		target = "Kick",
		default = 2,
		options = {
			{
				label = "window 0.10 s, 0.4 x down speed, cap 15",
				set = { BonusWindow = 0.10, BonusScale = 0.4, BonusCap = 15 },
			},
			{
				label = "window 0.15 s, 0.5 x down speed, cap 25",
				set = { BonusWindow = 0.15, BonusScale = 0.5, BonusCap = 25 },
			},
			{
				label = "window 0.25 s, 0.7 x down speed, cap 40",
				set = { BonusWindow = 0.25, BonusScale = 0.7, BonusCap = 40 },
			},
			{ label = "off", set = { BonusWindow = 0, BonusScale = 0, BonusCap = 0 } },
		},
	},
} :: { Page }

--- Writes the chosen option of every page into the Config tables. `choices[i]` is page i's option index.
function Config.apply(choices: { number })
	for i, page in Config.Pages do
		local option = page.options[choices[i] or page.default] or page.options[page.default]
		local target = (Config :: any)[page.target]
		for k, v in option.set do
			target[k] = v
		end
	end
end

function Config.defaultChoices(): { number }
	local out = {}
	for i, page in Config.Pages do
		out[i] = page.default
	end
	return out
end

-- Piece 1's feel switch (kept for its specs and numbers).
Config.Presets = {
	Startup = { 0.12, 0.16, 0.22 },
	TradeGrace = { 0.05, 0.10 },
	-- Steering while sliding (client keys 6/7/8). Full slide at 56 studs/s with D held the whole way (Lune sim):
	-- 40 turns it about 60 deg (7 studs sideways), 60 about 90 deg (10), 80 about 125 deg (12.6). Above 80
	-- the slide curls back on itself.
	Steer = { 40, 60, 80 },
}

-- Default punch binding. Rebind at runtime by setting the LocalPlayer attribute "PunchBinding" to a comma list
-- of Enum.UserInputType or Enum.KeyCode names, e.g. "MouseButton1,ButtonR2" or "F,ButtonX".
Config.Binding = {
	Punch = { "MouseButton1", "ButtonR2" },
}

-- Test fixtures.
Config.Bot = {
	Enabled = true,
	-- The bot presses on this rhythm. Offset shifts its press inside the period (server clock).
	Period = 1.2,
	Offset = 0,
	OffsetStep = 0.02,
	-- It turns to face the nearest player each frame, and walks back to its post after a knock.
	Post = { x = 0, y = 3, z = -6 },
}

Config.Hazard = {
	-- A cannon on the arena's edge throws a block at the nearest fighter on this rhythm.
	Enabled = false,
	Period = 2.5,
	Speed = 45,
	Size = 2,
	-- Hazard knockback (placeholder): fixed.
	Knock = 45,
	Up = 0,
	Cannon = { x = 30, y = 5, z = 0 },
}

-- Piece 2: a raised round arena with open edges over a void; falling below KillY respawns (a ring-out).
-- A separate flat RunTrack far away is for the automated running tests (big enough for a full coast).
Config.Arena = {
	Radius = 70,
	Height = 4,
	KillY = -30,
	RunTrack = { x = 1000, z = 0, size = 600 },
}

-- Piece 2 bot modes (key B cycles): stand, rhythm (piece 1's punches), flee (runs from the nearest player,
-- keeping off the edge), chase (runs at the nearest player and punches in reach), lap (runs a circle so its
-- running can be watched).
Config.BotRun = {
	Modes = { "stand", "rhythm", "flee", "chase", "lap" },
	EdgeMargin = 35, -- flee eases off and turns along the rim inside this distance from the edge
	LapRadius = 35,
	ChaseReach = 5.5,
}

return Config
