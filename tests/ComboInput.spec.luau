--!strict
-- The key rules (design/flow-plan.md, agreed 2026-12-06): every move goes off on the press, and a combined move
-- is a second key upgrading the first key's young move. Spec files are required BY the runner: paths are
-- relative to tests/.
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
local PUNCHING: ComboInput.Context =
	{ grounded = true, moving = false, selfAir = false, canAct = true, upgradable = true }
local RUN_PUNCHING: ComboInput.Context =
	{ grounded = true, moving = true, selfAir = false, canAct = true, upgradable = true }
local DASHING: ComboInput.Context =
	{ grounded = true, moving = true, selfAir = false, canAct = true, dashing = true }

-- Plays a list of { key, "down" | "up" | "tick", time, context } and returns every move that went off, in order.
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
	["M1 is a punch on the press, and its release makes nothing"] = function()
		local fired = play({ { "M1", "down", 0 } })
		assert(names(fired) == "punch", names(fired))
		local held = play({ { "M1", "down", 0 }, { "M1", "up", 2 } })
		assert(
			names(held) == "punch",
			"a long hold is still one punch, on the press: " .. names(held)
		)
	end,

	["Space jumps on the press, at rest as on the run"] = function()
		for _, ctx in { REST, RUNNING } do
			local fired = play({ { "Space", "down", 0, ctx }, { "Space", "up", 0.7, ctx } })
			assert(names(fired) == "jump", names(fired))
		end
	end,

	["Shift (Q) is a dash on the press, at rest as on the run"] = function()
		for _, ctx in { REST, RUNNING } do
			local fired = play({ { "Q", "down", 0, ctx }, { "Q", "up", 0.4, ctx } })
			assert(names(fired) == "dash", names(fired))
		end
	end,

	["Space during a standing punch's startup turns it into the uppercut"] = function()
		local fired = play({ { "M1", "down", 0 }, { "Space", "down", 0.05, PUNCHING } })
		assert(names(fired) == "punch,uppercut", names(fired))
		assert(fired[2].upgrade == true, "the uppercut replaces the punch")
	end,

	["Space after the startup, or on the run, is a jump, not an uppercut"] = function()
		local late = play({ { "M1", "down", 0 }, { "Space", "down", 0.3, REST } })
		assert(names(late) == "punch,jump", names(late))
		local running =
			play({ { "M1", "down", 0, RUNNING }, { "Space", "down", 0.05, RUN_PUNCHING } })
		assert(names(running) == "punch,jump", names(running))
	end,

	["Shift during a punch's startup, or M1 during a dash, is the dash punch: both orders give it"] = function()
		local punchFirst = play({ { "M1", "down", 0 }, { "Q", "down", 0.05, PUNCHING } })
		assert(names(punchFirst) == "punch,dashPunch", names(punchFirst))
		assert(punchFirst[2].upgrade == true)
		local dashFirst = play({ { "Q", "down", 0, RUNNING }, { "M1", "down", 0.1, DASHING } })
		assert(names(dashFirst) == "dash,dashPunch", names(dashFirst))
		assert(dashFirst[2].upgrade == true)
	end,

	["a punch then a late dash is a punch then a dash: never a dash punch by accident"] = function()
		local fired = play({ { "M1", "down", 0 }, { "Q", "down", 0.3, REST } })
		assert(names(fired) == "punch,dash", names(fired))
		assert(fired[2].upgrade == nil)
	end,

	["there is no delayed strike: Shift then M1 is a dash then a punch"] = function()
		local fired = play({ { "Q", "down", 0 }, { "M1", "down", 0.4, REST } })
		assert(names(fired) == "dash,punch", names(fired))
		assert(not ComboInput.known("delayedStrike"), "the server no longer takes it")
	end,

	["Shift in a flight of your own is the propulsion; in the air otherwise it is a dash"] = function()
		local own = play({ { "Q", "down", 0, MY_AIR } })
		assert(names(own) == "propulsion", names(own))
		local launched = play({ { "Q", "down", 0, LAUNCHED } })
		assert(names(launched) == "dash", names(launched))
	end,

	["M1 in a jump you started is the slam; launched by someone else it is a punch"] = function()
		assert(names((play({ { "M1", "down", 0, MY_AIR } }))) == "slam")
		assert(names((play({ { "M1", "down", 0, LAUNCHED } }))) == "punch")
		local sniper: ComboInput.Context =
			{ grounded = false, moving = true, selfAir = true, canAct = true, noSlam = true }
		assert(
			names((play({ { "M1", "down", 0, sniper } }))) == "punch",
			"a class that never slams"
		)
	end,

	["Space in the air makes nothing"] = function()
		assert(#(play({ { "Space", "down", 0, MY_AIR } })) == 0)
		assert(#(play({ { "Space", "down", 0, LAUNCHED } })) == 0)
	end,

	["F blocks while held, M1 in a block is a counter, and nothing else fires"] = function()
		local fired = play({
			{ "F", "down", 0 },
			{ "M1", "down", 0.1 },
			{ "Space", "down", 0.2 },
			{ "Q", "down", 0.3 },
			{ "F", "up", 0.5 },
		})
		assert(names(fired) == "blockStart,counter,blockEnd", names(fired))
	end,

	["a locked body makes nothing, and a lock lowers the guard"] = function()
		assert(#(play({ { "M1", "down", 0, STUNNED }, { "Q", "down", 0.1, STUNNED } })) == 0)
		local fired = play({ { "F", "down", 0 }, { "F", "tick", 0.2, STUNNED } })
		assert(names(fired) == "blockStart,blockEnd", names(fired))
	end,

	["a key held down repeats nothing"] = function()
		local fired = play({ { "M1", "down", 0 }, { "M1", "down", 0.1 }, { "M1", "down", 0.2 } })
		assert(names(fired) == "punch", names(fired))
	end,

	["a new body leaves nothing pending"] = function()
		local _, state = play({ { "F", "down", 0 }, { "M1", "down", 0.1 } })
		ComboInput.clear(state)
		assert(next(state.down) == nil and not state.blocking)
		assert(#(play({ { "M1", "down", 0.2 } })) == 1, "the next press is a fresh punch")
	end,

	["the server knows each move a client may ask for, and nothing else"] = function()
		for _, move in { "jump", "dash", "propulsion", "uppercut", "dashPunch", "slam", "counter" } do
			assert(ComboInput.known(move), move)
		end
		assert(not ComboInput.known("punch"), "a punch has its own remote")
		assert(not ComboInput.known("charged"))
	end,
}
