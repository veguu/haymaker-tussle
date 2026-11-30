--!strict
-- The rework's key rules (design/combat-rework-prompt.md, section 6): which move four keys make, in which
-- order, exactly once. Spec files are required BY the runner: paths are relative to tests/.
local ComboInput = require("../src/shared/Core/ComboInput")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local CFG: ComboInput.Settings = CombatConfig.Input

local REST: ComboInput.Context = { grounded = true, moving = false, selfAir = false, canAct = true }
local RUNNING: ComboInput.Context =
	{ grounded = true, moving = true, selfAir = false, canAct = true }
local MY_AIR: ComboInput.Context =
	{ grounded = false, moving = true, selfAir = true, canAct = true }
local LAUNCHED: ComboInput.Context =
	{ grounded = false, moving = true, selfAir = false, canAct = true }
local STUNNED: ComboInput.Context =
	{ grounded = true, moving = false, selfAir = false, canAct = false }

-- Plays a list of { key, "down" | "up", time, context } and returns every move that went off, in order.
local function play(steps: { { any } }): ({ ComboInput.Action }, ComboInput.State)
	local state = ComboInput.new()
	local fired: { ComboInput.Action } = {}
	for _, step in steps do
		local key, edge, at, ctx = step[1], step[2], step[3], step[4] or REST
		local action = if edge == "down"
			then ComboInput.press(state, CFG, key, at, ctx)
			elseif edge == "up" then ComboInput.release(state, CFG, key, at, ctx)
			else ComboInput.tick(state, CFG, at, ctx)
		if action then
			table.insert(fired, action)
		end
	end
	return fired, state
end

local function names(fired: { ComboInput.Action }): string
	local list = {}
	for _, action in fired do
		table.insert(list, action.move)
	end
	return table.concat(list, ",")
end

return {
	["M1 alone is a punch on release, with how long it was held"] = function()
		local fired = play({ { "M1", "down", 0 }, { "M1", "up", 0.6 } })
		assert(names(fired) == "punch", names(fired))
		assert(math.abs(fired[1].holds.M1 - 0.6) < 1e-9)
	end,

	["Space jumps at once on the run, and charges at rest"] = function()
		local running = play({ { "Space", "down", 0, RUNNING }, { "Space", "up", 0.5, RUNNING } })
		assert(names(running) == "jump", "one jump, on the press: " .. names(running))
		assert(running[1].holds.Space == 0)
		local standing, state = play({ { "Space", "down", 0 } })
		assert(#standing == 0, "at rest the press only starts the charge")
		local up = ComboInput.release(state, CFG, "Space", 0.7, REST)
		assert(up and up.move == "jump" and math.abs(up.holds.Space - 0.7) < 1e-9)
	end,

	["Q alone is a dash on release"] = function()
		local fired = play({ { "Q", "down", 0 }, { "Q", "up", 0.4 } })
		assert(names(fired) == "dash" and math.abs(fired[1].holds.Q - 0.4) < 1e-9)
	end,

	["M1 then Space at rest is the uppercut, once, whichever key is let go first"] = function()
		local spaceFirst = play({
			{ "M1", "down", 0 },
			{ "Space", "down", 0.2 },
			{ "Space", "up", 0.3 },
			{ "M1", "up", 0.5 },
		})
		assert(names(spaceFirst) == "uppercut", names(spaceFirst))
		assert(math.abs(spaceFirst[1].holds.Space - 0.1) < 1e-9, "the quick one: Space was a tap")
		local m1First = play({
			{ "M1", "down", 0 },
			{ "Space", "down", 0.2 },
			{ "M1", "up", 1 },
			{ "Space", "up", 1.4 },
		})
		assert(names(m1First) == "uppercut", "exactly one move: " .. names(m1First))
		assert(math.abs(m1First[1].holds.Space - 0.8) < 1e-9, "charged by how long both were held")
	end,

	["on the run, M1 then Space is a jump, not an uppercut"] = function()
		local fired = play({ { "M1", "down", 0, RUNNING }, { "Space", "down", 0.1, RUNNING } })
		assert(names(fired) == "jump", names(fired))
	end,

	["swapping M1 and Q gives the two different dash attacks"] = function()
		local punchFirst = play({
			{ "M1", "down", 0 },
			{ "Q", "down", 0.1 },
			{ "Q", "up", 0.3 },
			{ "M1", "up", 0.4 },
		})
		assert(names(punchFirst) == "dashPunch", names(punchFirst))
		local dashFirst = play({
			{ "Q", "down", 0 },
			{ "M1", "down", 0.1 },
			{ "M1", "up", 0.3 },
			{ "Q", "up", 0.4 },
		})
		assert(names(dashFirst) == "delayedStrike", names(dashFirst))
	end,

	["each key of a combo is charged by its own hold: a late key earns nothing"] = function()
		local fired = play({ { "Q", "down", 0 }, { "M1", "down", 1.95 }, { "Q", "up", 2 } })
		assert(names(fired) == "delayedStrike")
		assert(math.abs(fired[1].holds.Q - 2) < 1e-9, "the dash was held two seconds")
		assert(math.abs(fired[1].holds.M1 - 0.05) < 1e-9, "the punch joined at the last moment")
	end,

	["Q with Space is the propulsion, in either order, and as a two-key tap on the run"] = function()
		assert(names(play({
			{ "Q", "down", 0 },
			{ "Space", "down", 0.1 },
			{ "Q", "up", 0.5 },
			{ "Space", "up", 0.6 },
		})) == "propulsion")
		assert(names(play({
			{ "Space", "down", 0 },
			{ "Q", "down", 0.1 },
			{ "Space", "up", 0.5 },
			{ "Q", "up", 0.6 },
		})) == "propulsion")
		local tapped = play({
			{ "Space", "down", 0, RUNNING },
			{ "Q", "down", CFG.TwoKeyWindow - 0.01, MY_AIR },
			{ "Q", "up", 0.3, MY_AIR },
			{ "Space", "up", 0.3, MY_AIR },
		})
		assert(names(tapped) == "jump,propulsion", names(tapped))
		local late = play({
			{ "Space", "down", 0, RUNNING },
			{ "Q", "down", CFG.TwoKeyWindow + 0.2, MY_AIR },
			{ "Q", "up", 1, MY_AIR },
		})
		assert(names(late) == "jump,dash", "outside the window Q is its own dash: " .. names(late))
	end,

	["M1 in a jump you started is the slam; launched by someone else it is not"] = function()
		assert(names(play({ { "M1", "down", 0, MY_AIR }, { "M1", "up", 0.1, MY_AIR } })) == "slam")
		local launched = play({ { "M1", "down", 0, LAUNCHED }, { "M1", "up", 0.1, LAUNCHED } })
		assert(
			names(launched) == "punch",
			"a victim in the air only gets the plain air punch: " .. names(launched)
		)
	end,

	["F blocks while held, M1 in a block is a counter, and nothing else fires"] = function()
		local fired = play({
			{ "F", "down", 0 },
			{ "M1", "down", 0.2 },
			{ "M1", "up", 0.3 },
			{ "Space", "down", 0.4 },
			{ "Space", "up", 0.5 },
			{ "Q", "down", 0.6 },
			{ "Q", "up", 0.7 },
			{ "F", "up", 1 },
		})
		assert(names(fired) == "blockStart,counter,blockEnd", names(fired))
	end,

	["blocking over a charge throws the charge away"] = function()
		local fired = play({
			{ "M1", "down", 0 },
			{ "F", "down", 0.5 },
			{ "M1", "up", 0.8 },
			{ "F", "up", 1 },
		})
		assert(names(fired) == "blockStart,blockEnd", names(fired))
		local combo = play({
			{ "M1", "down", 0 },
			{ "Q", "down", 0.2 },
			{ "F", "down", 0.5 },
			{ "Q", "up", 0.6 },
			{ "M1", "up", 0.7 },
			{ "F", "up", 1 },
		})
		assert(names(combo) == "blockStart,blockEnd", names(combo))
	end,

	["a stun over a held key throws it away: its release fires nothing"] = function()
		local solo =
			play({ { "M1", "down", 0 }, { "", "tick", 0.3, STUNNED }, { "M1", "up", 0.6 } })
		assert(#solo == 0, names(solo))
		local combo = play({
			{ "Q", "down", 0 },
			{ "M1", "down", 0.1 },
			{ "", "tick", 0.3, STUNNED },
			{ "Q", "up", 0.6 },
			{ "M1", "up", 0.7 },
		})
		assert(#combo == 0, names(combo))
		local pressed = play({ { "Q", "down", 0, STUNNED }, { "Q", "up", 0.5 } })
		assert(#pressed == 0, "a key pressed while stunned makes nothing either")
		local block = play({ { "F", "down", 0 }, { "", "tick", 0.3, STUNNED }, { "F", "up", 0.6 } })
		assert(
			names(block) == "blockStart,blockEnd",
			"a stun drops the block, once: " .. names(block)
		)
	end,

	["a hold goes off by itself at the longest hold, and its release then fires nothing"] = function()
		local fired = play({
			{ "M1", "down", 0 },
			{ "Q", "down", 0.5 },
			{ "", "tick", 0.5 + CFG.MaxHoldSeconds, REST },
			{ "Q", "up", 9 },
			{ "M1", "up", 9.1 },
		})
		assert(names(fired) == "dashPunch", names(fired))
	end,

	["a new body leaves nothing pending"] = function()
		local _, state =
			play({ { "M1", "down", 0 }, { "Space", "down", 0.1 }, { "F", "down", 0.2 } })
		ComboInput.clear(state)
		assert(not state.blocking and state.combo == nil and next(state.down) == nil)
		assert(ComboInput.release(state, CFG, "M1", 1, REST) == nil)
	end,

	["the server reads holds from its own key times, and refuses the wrong order"] = function()
		local holds = ComboInput.holds("dashPunch", { M1 = 10, Q = 10.5 }, 11)
		assert(holds and math.abs(holds.M1 - 1) < 1e-9 and math.abs(holds.Q - 0.5) < 1e-9)
		assert(
			ComboInput.holds("dashPunch", { M1 = 10.5, Q = 10 }, 11) == nil,
			"Q first is the other move"
		)
		assert(ComboInput.holds("delayedStrike", { M1 = 10.5, Q = 10 }, 11) ~= nil)
		assert(ComboInput.holds("uppercut", { M1 = 10 }, 11) == nil, "a combo needs both keys down")
		assert(ComboInput.holds("nonsense", {}, 11) == nil)
		local quick = ComboInput.holds("propulsion", { Q = 10 }, 11)
		assert(quick and quick.Q == 0 and quick.Space == 0, "one key of two is the quick version")
		local tap = ComboInput.holds("dash", {}, 11)
		assert(tap and tap.Q == 0, "a key the server never saw down is a tap")
	end,
}
