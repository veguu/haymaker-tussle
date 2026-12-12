--!strict
-- BotStyles - the numbers a round's fill bot fights by (Core/BotMind), in one row moved together (vault:
-- 09 Gameplay Systems/AI Difficulty Tuning, "move the whole row"). The owner, 2026-12-11: "all bots should be same
-- level", "they should be just as good as a regular player. not like a tryhard tho", "but enough for a challenge".
-- Starting values (design/bots/ai-rework-plan.md, section 9), tuned with `lune run lune/bot_ring mind`.

return {
	Level = {
		ReactionSeconds = 0.35, -- the vault's normal row (0.35 to 0.5)
		PressDelayMin = 0.03,
		PressDelayMax = 0.15,
		MisjudgeStuds = 2,
		Standoff = 5,
		AngleWithin = 90,
		EdgeMargin = 16,
		TensionPerSecond = 0.1,
		TensionMax = 1,
		TensionEdgeShare = 0.7,
		SwitchMargin = 0.25,
		CrowdCost = 0.45,
		GrudgeSeconds = 4,
		SecondBestChance = 0.2,
		RunInDistance = 12,
		EscapeWithin = 12,
		DashChance = 0.6,
		SlowDecay = 60, -- Movement.KnockbackDecay (the spec keeps them equal)
		StopDecel = 110, -- Movement.BrakeDeceleration (the spec keeps them equal)
		DashReach = 70, -- PropelSpeed 84 x PropelSeconds 0.65, and its coast
		NoticeDistance = 45,
		PunchLead = 0.1, -- Punch.Windup is 0.08
		CloseTurnDistance = 10,
		AirSteerShare = 1, -- thrown, it steers as hard as a player can (the test bot: TestBot.AirSteerShare)
		TrackingLag = 0.2, -- positions it sees are this old (BotService keeps the history)
		BlockChance = 0.33, -- the plan: blocks 1 in 3
		CounterChance = 0.12, -- and counters about 1 in 8
		GuardDistance = 14,
		GuardHoldSeconds = 1.2,
		GuardLowShare = 0.35,
		SpecialEvery = 2.5,
		SpecialChance = 0.08, -- per decision while a skill fits
		SkillFacing = 0.9,
		AttackReach = 9,
		MobilityMin = 14,
		MobilityMax = 32,
		JumpEvery = 5,
		JumpChance = 0.05, -- per decision (about 30 a second) while a slam is on
		SlamAfter = 0.3,
		SlamReachMin = 8,
		SlamReachMax = 30,
		SlamCrowdRadius = 6.5, -- Slam.Medium.Radius
	},
	TrackingLag = 0.2, -- the same, for the caller
	Kit = "Boxer", -- every bot fights as the Boxer until the bots' own simple kits exist (plan section 5)
}
