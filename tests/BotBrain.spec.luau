--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
local BotBrain = require("../src/shared/Core/BotBrain")
local GameConfig = require("../src/shared/Config/GameConfig")

local CFG: any = GameConfig.TestBot
local PUNCH: any = GameConfig.Punch
local RADIUS = GameConfig.Arena.StartRadius

return {
	["runs straight at a target that's far away"] = function()
		local x, z = BotBrain.steer(CFG, RADIUS, 0, 0, 30, 0)
		assert(x == 1 and z == 0)
	end,

	["eases off when close, still facing the target"] = function()
		local x, z = BotBrain.steer(CFG, RADIUS, 0, 0, CFG.StopDistance - 0.5, 0)
		assert(math.abs(x - CFG.CloseInput) < 1e-9 and z == 0)
	end,

	["turns back at the edge instead of following you off it"] = function()
		local at = RADIUS - CFG.EdgeMargin + 2
		local x = BotBrain.steer(CFG, RADIUS, at, 0, at + 10, 0)
		assert(x < 0, "should head back in")
	end,

	["near the edge it still chases you inward"] = function()
		local at = RADIUS - CFG.EdgeMargin + 2
		local x = BotBrain.steer(CFG, RADIUS, at, 0, 0, 0)
		assert(x < 0)
	end,

	["with nobody to fight it stands, or walks back from the edge"] = function()
		local x, z = BotBrain.steer(CFG, RADIUS, 0, 0, nil, nil)
		assert(x == 0 and z == 0)
		x = BotBrain.steer(CFG, RADIUS, RADIUS - 2, 0, nil, nil)
		assert(x < 0)
	end,

	["waits for its reaction time, then its cooldown"] = function()
		assert(not BotBrain.shouldPunch(CFG, 10, nil, nil))
		assert(not BotBrain.shouldPunch(CFG, 10, 10 - CFG.ReactionSeconds / 2, nil))
		assert(BotBrain.shouldPunch(CFG, 10, 10 - CFG.ReactionSeconds - 0.001, nil))
		assert(not BotBrain.shouldPunch(CFG, 10, 0, 10 - CFG.PunchCooldown / 2))
		assert(BotBrain.shouldPunch(CFG, 10, 0, 10 - CFG.PunchCooldown - 0.001))
	end,

	["it only ever overestimates its reach, by up to the setting"] = function()
		assert(BotBrain.judgedPunch(PUNCH, CFG.MisjudgeStuds, 0).Range == PUNCH.Range)
		assert(
			BotBrain.judgedPunch(PUNCH, CFG.MisjudgeStuds, 1).Range
				== PUNCH.Range + CFG.MisjudgeStuds
		)
		assert(PUNCH.Range == GameConfig.Punch.Range, "the real settings are left alone")
	end,

	["some swings go wide"] = function()
		assert(BotBrain.isWildSwing(CFG, 0))
		assert(not BotBrain.isWildSwing(CFG, 0.999))
	end,

	-- THE LINKS (design/bot-links-plan.md, agreed 2026-12-06) ---------------------------------------------------

	["the arena and fill bots play Normal; the Spar trainer stays plain"] = function()
		assert(BotBrain.level(GameConfig.BotLinks, CFG.Links) == GameConfig.BotLinks.Normal)
		local spar: any = (GameConfig :: any).Lobby.Training.Bots.Spar
		assert(
			BotBrain.level(GameConfig.BotLinks, spar.Links) == nil,
			"the Spar trainer has no links"
		)
		assert(BotBrain.withLinks(spar, nil) == spar, "plain leaves its settings alone")
	end,

	["Sharp moves the whole dial: faster, surer and more links than Normal"] = function()
		local normal: any, sharp: any = GameConfig.BotLinks.Normal, GameConfig.BotLinks.Sharp
		assert(sharp.ReactionSeconds < normal.ReactionSeconds)
		assert(sharp.ReactionSeconds >= 0.15, "never under the vault's floor for a reaction")
		assert(sharp.MisjudgeStuds < normal.MisjudgeStuds)
		assert(sharp.WildSwingChance < normal.WildSwingChance)
		assert(sharp.DashInPerSecond > normal.DashInPerSecond)
		assert(sharp.UppercutChance > normal.UppercutChance)
		local merged = BotBrain.withLinks(CFG, sharp)
		assert(merged.ReactionSeconds == sharp.ReactionSeconds and CFG.ReactionSeconds == 0.4)
	end,

	["a chance per second does not depend on how often the bot thinks"] = function()
		local once = BotBrain.chanceIn(0.35, 1)
		local tenths = 1 - (1 - BotBrain.chanceIn(0.35, 0.1)) ^ 10
		assert(math.abs(once - 0.35) < 1e-9 and math.abs(tenths - 0.35) < 1e-9)
		assert(BotBrain.chanceIn(0.35, 0) == 0)
	end,

	["a dash that would carry it out of the ring is never taken"] = function()
		assert(BotBrain.landsInside(CFG.EdgeMargin, RADIUS, 0, 0, 1, 0, 20))
		assert(not BotBrain.landsInside(CFG.EdgeMargin, RADIUS, RADIUS - 20, 0, 1, 0, 20))
		local oval = { semiX = 100, semiZ = 50 }
		assert(
			BotBrain.landsInside(CFG.EdgeMargin, 0, 0, 0, 1, 0, 60, oval),
			"the long way is room"
		)
		assert(
			not BotBrain.landsInside(CFG.EdgeMargin, 0, 0, 0, 0, 1, 60, oval),
			"the short way is not"
		)
	end,

	["it dashes in from the gap, sometimes as the dash punch, never from too near or too far"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local facts: any = {
			now = 10,
			distance = 20,
			reach = 6,
			dashReach = 24,
			dashSafe = true,
			grounded = true,
			dashReady = true,
			jumpReady = true,
			justLanded = false,
			nearEdge = false,
		}
		local always = function()
			return 0
		end
		local never = function()
			return 0.999
		end
		local move = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, always)
		assert(move == "dashPunch", tostring(move))
		local rolls = { 0, 0.999 }
		local plain = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, function()
			return table.remove(rolls, 1) :: number
		end)
		assert(plain == "dash", tostring(plain))
		assert(BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, never) == nil)
		for _, d in { 5, 40 } do
			local f = table.clone(facts)
			f.distance = d
			assert(BotBrain.think(links, BotBrain.newMind(0), f, 0.1, 0.4, always) ~= "dash")
		end
		local unsafe = table.clone(facts)
		unsafe.dashSafe = false
		assert(BotBrain.think(links, BotBrain.newMind(0), unsafe, 0.1, 0.4, always) == nil)
		local busy = table.clone(facts)
		busy.dashReady = false
		assert(BotBrain.think(links, BotBrain.newMind(0), busy, 0.1, 0.4, always) == nil)
	end,

	["a landed punch is answered only after the reaction time, once"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local facts: any = {
			now = 10.2,
			distance = 4,
			reach = 6,
			dashReach = 24,
			dashSafe = true,
			grounded = true,
			dashReady = true,
			jumpReady = true,
			landedAt = 10,
			justLanded = false,
			nearEdge = false,
		}
		local first = function()
			return 0
		end
		local early, mind = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, first)
		assert(early == nil and mind.mode == "Confirm", "it hasn't seen the hit land yet")
		facts.now = 10.45
		local move, after = BotBrain.think(links, mind, facts, 0.1, 0.4, first)
		assert(move == "string", tostring(move))
		assert(after.confirmed == 10)
		facts.now = 10.6
		local again = BotBrain.think(links, after, facts, 0.1, 0.4, first)
		assert(again == nil, "one answer per landing")
	end,

	["a close target is never dashed after; a missed punch opens nothing"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local facts: any = {
			now = 11,
			distance = 4,
			reach = 6,
			dashReach = 24,
			dashSafe = true,
			grounded = true,
			dashReady = true,
			jumpReady = true,
			landedAt = 10,
			justLanded = false,
			nearEdge = false,
		}
		-- a roll at the dash's place in the list: with the target close the dash weighs nothing
		local total = links.ConfirmString + links.ConfirmJump + links.ConfirmWait
		local at = (links.ConfirmString + 0.001) / total
		local move = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, function()
			return at
		end)
		assert(move ~= "dash", tostring(move))
		facts.landedAt = nil
		local _, mind = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, function()
			return 0
		end)
		assert(mind.mode ~= "Confirm", "a miss is waited out like a player's")
	end,

	["landing near the edge after a launch, it may dash back toward the middle"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local facts: any = {
			now = 5,
			distance = nil,
			reach = 6,
			dashReach = 24,
			dashSafe = false,
			grounded = true,
			dashReady = true,
			jumpReady = true,
			justLanded = true,
			nearEdge = true,
		}
		local move = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, function()
			return 0
		end)
		assert(move == "edgeDash", tostring(move))
		local none = BotBrain.think(links, BotBrain.newMind(0), facts, 0.1, 0.4, function()
			return 0.999
		end)
		assert(none == nil)
	end,

	["it does not flicker between going in and backing off at the line"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local facts: any = {
			now = 1,
			distance = 5.9,
			reach = 6,
			dashReach = 24,
			dashSafe = true,
			grounded = true,
			dashReady = false,
			jumpReady = true,
			justLanded = false,
			nearEdge = false,
		}
		local mind = BotBrain.newMind(0)
		mind.mode = "Pressure"
		-- just past the reach, inside the gap: it stays
		facts.distance = 6.5
		assert(BotBrain.mode(links, mind, facts, 0.4) == "Pressure")
		-- past the gap, but too soon after entering: it stays
		mind.since = 0.9
		facts.distance = 9
		assert(BotBrain.mode(links, mind, facts, 0.4) == "Pressure")
		-- past the gap, and settled: it goes
		mind.since = 0
		assert(BotBrain.mode(links, mind, facts, 0.4) == "Approach")
	end,

	["the uppercut only standing close, never twice in a row, likelier on the string's last hit"] = function()
		local links: any = GameConfig.BotLinks.Normal
		local mind = BotBrain.newMind(0)
		local between = (links.UppercutChance + links.UppercutLastChance) / 2
		assert(BotBrain.upgrade(links, mind, true, true, true, false, 0) == "uppercut")
		assert(BotBrain.upgrade(links, mind, true, true, true, false, between) == nil)
		assert(BotBrain.upgrade(links, mind, true, true, true, true, between) == "uppercut")
		assert(BotBrain.upgrade(links, mind, false, true, true, true, 0) == nil, "running: no")
		assert(BotBrain.upgrade(links, mind, true, true, false, true, 0) == nil, "on cooldown: no")
		mind.lastUpgrade = "uppercut"
		assert(
			BotBrain.upgrade(links, mind, true, true, true, true, 0) == nil,
			"never two in a row"
		)
	end,

	["the weighted pick follows the weights and skips the empty ones"] = function()
		local options = { { "a", 1 }, { "b", 0 }, { "c", 3 } }
		assert(BotBrain.pick(options, 0) == "a")
		assert(BotBrain.pick(options, 0.3) == "c")
		assert(BotBrain.pick(options, 0.999) == "c")
		assert(BotBrain.pick({ { "a", 0 } }, 0.5) == nil)
	end,
}
