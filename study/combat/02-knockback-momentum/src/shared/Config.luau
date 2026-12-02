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
	HitboxSize = { x = 4.5, y = 5, z = 5 },
	HitboxOffset = { x = 0, y = 0, z = -3 },
	TargetRadius = 1,
	-- Sweep step inside the active window, seconds of interpolated time between checks.
	SweepStep = 1 / 240,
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
	SpeedScale = 0.8,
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
	Acceleration = 42,
	MaxSpeed = 50,
	TurnRateLowSpeed = 720,
	TurnRateHighSpeed = 540,
	TurnBlendLowSpeed = 8,
	CoastHoldSeconds = 0.4,
	CoastFallSeconds = 2,
	CoastFallCurve = 1.5,
	BrakeDeceleration = 60,
	BrakeTurnAngle = 135,
	OverSpeedDeceleration = 40,
	RestSnapSpeed = 1,
	InputDeadzone = 0.05,
	PushDecay = 60,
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

-- The feel switch, piece 2: E / R step through PAGES, number keys 1-4 pick a preset on the page shown.
-- Each option's `set` is written into the named Config table on the server AND every client.
export type Option = { label: string, set: { [string]: any } }
export type Page = { name: string, target: string, options: { Option }, default: number }
Config.Pages = {
	{
		name = "Run",
		target = "Run",
		default = 1,
		options = {
			{
				label = "old: accel 42, top 50, turn 720/540",
				set = {
					Acceleration = 42,
					MaxSpeed = 50,
					TurnRateLowSpeed = 720,
					TurnRateHighSpeed = 540,
				},
			},
			{
				label = "snappy: accel 70, top 40, turn 900/630",
				set = {
					Acceleration = 70,
					MaxSpeed = 40,
					TurnRateLowSpeed = 900,
					TurnRateHighSpeed = 630,
				},
			},
			{
				label = "heavy: accel 28, top 55, turn 540/300",
				set = {
					Acceleration = 28,
					MaxSpeed = 55,
					TurnRateLowSpeed = 540,
					TurnRateHighSpeed = 300,
				},
			},
			{
				label = "walky: accel 40, top 26, turn 720/540",
				set = {
					Acceleration = 40,
					MaxSpeed = 26,
					TurnRateLowSpeed = 720,
					TurnRateHighSpeed = 540,
				},
			},
		},
	},
	{
		name = "Coast",
		target = "Run",
		default = 1,
		options = {
			{
				label = "old: hold 0.4 s, fall 2 s; brake 60",
				set = { CoastHoldSeconds = 0.4, CoastFallSeconds = 2, BrakeDeceleration = 60 },
			},
			{
				label = "short: hold 0.2 s, fall 1 s; brake 90",
				set = { CoastHoldSeconds = 0.2, CoastFallSeconds = 1, BrakeDeceleration = 90 },
			},
			{
				label = "icy: hold 0.6 s, fall 3 s; brake 45",
				set = { CoastHoldSeconds = 0.6, CoastFallSeconds = 3, BrakeDeceleration = 45 },
			},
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
				label = "short: 16 + 0.5 x speed, cap 50, friction 0.45",
				set = { Base = 16, SpeedScale = 0.5, Cap = 50, SlideFriction = 0.45 },
			},
			{
				label = "moderate: 20 + 0.8 x speed, cap 70, friction 0.35",
				set = { Base = 20, SpeedScale = 0.8, Cap = 70, SlideFriction = 0.35 },
			},
			{
				label = "far: 24 + 1.2 x speed, cap 100, friction 0.3",
				set = { Base = 24, SpeedScale = 1.2, Cap = 100, SlideFriction = 0.3 },
			},
			{
				label = "piece 1: 24 + 2 x speed, cap 140, friction 0.3",
				set = { Base = 24, SpeedScale = 2, Cap = 140, SlideFriction = 0.3 },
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
		default = 3,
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
		default = 1,
		options = {
			{
				label = "startup 0.16, grace 0.10 (piece 1 pick)",
				set = { Startup = 0.16, TradeGrace = 0.10 },
			},
			{ label = "startup 0.12, grace 0.10", set = { Startup = 0.12, TradeGrace = 0.10 } },
			{ label = "startup 0.16, grace 0.05", set = { Startup = 0.16, TradeGrace = 0.05 } },
			{ label = "startup 0.22, grace 0.10", set = { Startup = 0.22, TradeGrace = 0.10 } },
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
