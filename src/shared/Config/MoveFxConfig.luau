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
}
