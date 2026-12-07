--!strict
-- Feel - the admin panel's Feel tab: which numbers it can change while the game runs, and how far each may go.
-- (design/feel-panel-plan.md. Rules: Core/Feel. The numbers themselves live in Config/CombatConfig, as always.)
--
-- `path` is where the number lives inside CombatConfig, and the name it has in a copied set, so a set can be written
-- into the config as it is. `also` names numbers that must move with it: { path, what is added to it }.

local Feel = {
	SwapKey = "V", -- an Enum.KeyCode name: swaps between the saved sets A and B
	MaxText = 1000, -- the longest set the server reads, in characters
	-- Seconds a string loses on top of its own timing (measured on one real four-hit string, 2026-12-03: 0.46 s from
	-- hit 3 to hit 4 at the numbers of that day; CombatConfig.Punch.ChainHitstun).
	StringSlack = 0.07,

	Groups = {
		{
			name = "Punch (combo hits 1 to 3)",
			items = {
				{
					path = "Timing.Light.Startup",
					name = "Startup",
					unit = "s",
					min = 0.06,
					max = 0.25,
					step = 0.01,
				},
				{
					path = "Timing.Light.Active",
					name = "Active time",
					unit = "s",
					min = 0.04,
					max = 0.15,
					step = 0.01,
				},
				{
					path = "Timing.Light.Recovery",
					name = "Recovery",
					unit = "s",
					min = 0.06,
					max = 0.35,
					step = 0.01,
				},
				{
					-- (a swing that hits nobody: design/cooldowns-plan.md piece 2)
					path = "Timing.Light.RecoveryMiss",
					name = "Recovery after a miss",
					unit = "s",
					min = 0.06,
					max = 0.5,
					step = 0.01,
				},
				{
					path = "Overrides.Punch.BufferSeconds",
					name = "Input buffer",
					unit = "s",
					min = 0,
					max = 0.3,
					step = 0.01,
					also = { { "Timing.QueueSeconds", 0 } },
				},
				{
					path = "Punch.FistSpeedMax",
					name = "Fist speed",
					unit = "x",
					min = 1,
					max = 2,
					step = 0.05,
				},
			},
		},
		{
			-- design/cooldowns-plan.md (the owner, 2026-12-06: "we need cooldowns, endlag, startup")
			name = "Last hit and the string rest",
			items = {
				{
					path = "Timing.Finisher.Startup",
					name = "Last hit startup",
					unit = "s",
					min = 0.1,
					max = 0.4,
					step = 0.01,
				},
				{
					path = "Timing.Finisher.Recovery",
					name = "Last hit recovery",
					unit = "s",
					min = 0.1,
					max = 0.7,
					step = 0.01,
				},
				{
					-- (M1 waits this long after the last hit's recovery: CombatConfig.Overrides.Punch.StringRestSeconds)
					path = "Overrides.Punch.StringRestSeconds",
					name = "String rest",
					unit = "s",
					min = 0,
					max = 2.5,
					step = 0.05,
				},
			},
		},
		{
			name = "Impact",
			items = {
				{
					path = "Overrides.Animation.HitStopMin",
					name = "Hit-stop",
					unit = "s",
					min = 0,
					max = 0.15,
					step = 0.01,
					also = { { "Overrides.Animation.HitStopMax", 0.04 } },
				},
				{
					path = "Punch.HitShake",
					name = "Punch shake",
					unit = "",
					min = 0,
					max = 1,
					step = 0.05,
				},
			},
		},
		{
			name = "Knockback",
			items = {
				{
					path = "Punch.FinisherLaunch",
					name = "Last hit",
					unit = "studs/s",
					min = 30,
					max = 130,
					step = 5,
				},
				{
					path = "Punch.MomentumLaunchPerSpeed",
					name = "Running punch",
					unit = "x speed",
					min = 0.2,
					max = 1.5,
					step = 0.05,
				},
				{
					path = "Movement.KnockbackDecay",
					name = "Slide grip",
					unit = "",
					min = 25,
					max = 150,
					step = 5,
				},
			},
		},
		{
			name = "Running",
			items = {
				{
					-- (the one running speed holding W builds to: design/run-and-keys-plan.md)
					path = "Movement.RunSpeed",
					name = "Running speed",
					unit = "studs/s",
					min = 30,
					max = 80,
					step = 5,
				},
				{
					-- (the speed a dash leaves you at, as a multiple of running speed; it fades back down)
					path = "Dash.BoostExit",
					name = "Boost after a dash",
					unit = "x",
					min = 1,
					max = 2,
					step = 0.1,
				},
				{
					path = "Movement.Acceleration",
					name = "Acceleration",
					unit = "",
					min = 20,
					max = 200,
					step = 5,
				},
				{
					path = "Movement.CoastDeceleration",
					name = "Stopping",
					unit = "",
					min = 15,
					max = 200,
					step = 5,
				},
				{
					path = "Movement.BrakeDeceleration",
					name = "Turning back",
					unit = "",
					min = 40,
					max = 300,
					step = 10,
				},
			},
		},
		{
			name = "Running dash",
			items = {
				{
					-- (seconds between dashes of any kind: CombatConfig.Dash.Cooldown)
					path = "Dash.Cooldown",
					name = "Dash cooldown",
					unit = "s",
					min = 0.3,
					max = 4,
					step = 0.05,
				},
				{
					path = "Overrides.Endlag.Dash",
					name = "Dash endlag",
					unit = "s",
					min = 0,
					max = 0.6,
					step = 0.01,
				},
				{
					-- (CombatConfig.Training.NoCooldowns says what it is)
					path = "Training.NoCooldowns",
					name = "Training area: no cooldowns (0 no, 1 yes)",
					unit = "",
					min = 0,
					max = 1,
					step = 1,
				},
				{
					-- (design/push-dash-plan.md: 1 the push, 0 the old burst along a line)
					path = "Dash.PushOn",
					name = "Push dash (1 push, 0 old burst)",
					unit = "",
					min = 0,
					max = 1,
					step = 1,
				},
				{
					path = "Dash.Push",
					name = "Push: speed added",
					unit = "studs/s",
					min = 30,
					max = 150,
					step = 5,
				},
				{
					path = "Dash.PushMax",
					name = "Push: top speed",
					unit = "studs/s",
					min = 80,
					max = 220,
					step = 5,
				},
				{
					path = "Dash.StandingPush",
					name = "Push from rest",
					unit = "studs/s",
					min = 40,
					max = 180,
					step = 5,
				},
				{
					path = "Dash.Drag",
					name = "Push: drag",
					unit = "",
					min = 0,
					max = 150,
					step = 5,
				},
				{
					path = "Dash.DragPerSpeed",
					name = "Push: extra drag at speed",
					unit = "",
					min = 0,
					max = 6,
					step = 0.25,
				},
				{
					path = "Dash.BurstBase",
					name = "Dash speed (old burst)",
					unit = "studs/s",
					min = 30,
					max = 110,
					step = 5,
				},
				{
					path = "Dash.BurstSeconds",
					name = "Dash time",
					unit = "s",
					min = 0.1,
					max = 0.45,
					step = 0.01,
				},
				{
					-- (how long a fighter holds their place after a launching punch lands: CombatConfig.Punch)
					path = "Punch.LaunchHoldSeconds",
					name = "Beat before a launch",
					unit = "s",
					min = 0,
					max = 0.25,
					step = 0.01,
				},
				{
					-- (Config/CombatConfig.Input.PunchHoldsJumpBlock says what it is)
					path = "Input.PunchHoldsJumpBlock",
					name = "Jump and block wait for a punch (0 no, 1 yes)",
					unit = "",
					min = 0,
					max = 1,
					step = 1,
				},
				{
					-- (how much knock is left when dash and jump come back to a knocked fighter: CombatConfig.Knock)
					path = "Knock.FreeSpeed",
					name = "Knock lock ends below",
					unit = "studs/s",
					min = 0,
					max = 80,
					step = 2,
				},
				{
					-- (every dash, the standing one too: Config/CombatConfig.Dash.OnTheClock says what it is)
					path = "Dash.OnTheClock",
					name = "Dash on the clock (0 old, 1 new)",
					unit = "",
					min = 0,
					max = 1,
					step = 1,
				},
				{
					-- (Config/CombatConfig.AirPunch says what each is)
					path = "AirPunch.Arc",
					name = "Air punch flies an arc (0 old glide, 1 arc)",
					unit = "",
					min = 0,
					max = 1,
					step = 1,
				},
			},
		},
	},
}

return Feel
