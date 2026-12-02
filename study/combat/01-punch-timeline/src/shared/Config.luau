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
	Base = 24,
	SpeedScale = 2,
	Up = 0,
	MaxSpeed = 140,
	-- The slide: the pad's friction (studs/s lost per second is about friction x gravity) and bounce.
	SlideFriction = 0.3,
	Bounce = 0.5,
	-- Steering while sliding: A/D push SIDEWAYS to the slide (relative to the slide, not the camera) at this many
	-- studs/s^2. It bends the path without adding speed. The owner wanted "wayyy" more curve than 25 gave.
	SteerAccel = 60,
	-- Control comes back once the slide is below StopSpeed (studs/s), never before MinSeconds or after MaxSeconds.
	StopSpeed = 12,
	MinSeconds = 0.25,
	MaxSeconds = 2.5,
}

-- The feel switch: number keys in Studio. 1-3 pick the startup, 4-5 the trade grace, 6-8 the slide steering.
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

Config.Arena = {
	Size = 90,
	Height = 2,
}

return Config
