--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The fill bot's brain (Core/BotMind) on the game's real settings: the edge maths it judges ring-outs by, that it
-- never runs or dashes itself off, that it takes the angle, aims its string at the edge, hits what is in reach,
-- spreads out over open fighters and fights back from a throw.
local BotMind = require("../src/shared/Core/BotMind")
local BotStyles = require("../src/shared/Config/BotStyles")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local LEVEL: any = BotStyles.Level
local RULES: any = (CombatConfig :: any).Punch
local MOVE: any = (CombatConfig :: any).Movement
local ARENA: BotMind.Arena = { cx = 0, cz = 0, semiX = 97, semiZ = 97 }

local function near(a: number, b: number, within: number?): boolean
	return math.abs(a - b) <= (within or 1e-6)
end

local function view(id: string, x: number, z: number, fields: { [string]: any }?): BotMind.View
	local v: any = {
		id = id,
		x = x,
		z = z,
		vx = 0,
		vz = 0,
		facingX = 1,
		facingZ = 0,
		stunned = false,
		knocked = false,
		lockedBy = nil,
		swinging = false,
		crowd = 0,
	}
	for key, value in fields or {} do
		v[key] = value
	end
	return v
end

local function me(v: BotMind.View, fields: { [string]: any }?): BotMind.Me
	local m: any = {
		view = v,
		speed = math.sqrt(v.vx * v.vx + v.vz * v.vz),
		canSwing = true,
		nextIsFinisher = false,
		dashReady = false,
		hitstunOver = true,
	}
	for key, value in fields or {} do
		m[key] = value
	end
	return m
end

-- a plain reach check: within 6 studs ahead of the fist, in a 60-degree cone
local function hitbox(
	fx: number,
	fz: number,
	ax: number,
	az: number,
	tx: number,
	tz: number,
	extra: number
): boolean
	local dx, dz = tx - fx, tz - fz
	local d = math.sqrt(dx * dx + dz * dz)
	if d < 1e-6 then
		return true
	end
	return d <= 6 + extra and (dx * ax + dz * az) / d >= 0.5
end

local function decide(
	m: BotMind.Me,
	others: { BotMind.View },
	memory: BotMind.Memory?,
	now: number?
): BotMind.Decision
	local mem = memory or BotMind.newMemory(-10)
	return BotMind.decide(LEVEL, RULES, ARENA, m, others, mem, now or 0, hitbox)
end

return {
	["its numbers follow the game's movement"] = function()
		assert(LEVEL.SlowDecay == MOVE.KnockbackDecay, "SlowDecay is Movement.KnockbackDecay")
		assert(LEVEL.StopDecel == MOVE.BrakeDeceleration, "StopDecel is Movement.BrakeDeceleration")
		assert(LEVEL.TrackingLag == BotStyles.TrackingLag)
		assert(LEVEL.ReactionSeconds >= 0.3, "a person's reaction, not a machine's")
	end,

	["the edge maths: distance to the edge, and the runway along a line"] = function()
		local nx, nz, edge = BotMind.outward(ARENA, 60, 0)
		assert(near(nx, 1) and near(nz, 0) and near(edge, 37), "60 out on a radius 97: 37 to go")
		assert(near(BotMind.runway(ARENA, 60, 0, 1, 0), 37, 1e-3))
		assert(near(BotMind.runway(ARENA, 60, 0, -1, 0), 157, 1e-3), "the far side")
		assert(BotMind.runway(ARENA, 120, 0, 1, 0) == 0, "already off")
		local oval: BotMind.Arena = { cx = 0, cz = 0, semiX = 213, semiZ = 176 }
		assert(near(BotMind.runway(oval, 0, 0, 0, 1), 176, 1e-3), "an oval's short way")
		assert(
			near(BotMind.slide(LEVEL, 80), 80 * 80 / (2 * LEVEL.SlowDecay)),
			"a slide is v squared over twice the decay"
		)
	end,

	["a dash is only judged along the way it would really go"] = function()
		local running = view("me", 0, 0, { vx = 50, vz = 0 })
		assert(BotMind.dashRunway(ARENA, running, 1, 0) > 90, "with the travel: room")
		assert(
			BotMind.dashRunway(ARENA, running, 0, 1) == 0,
			"across the travel: the dash would not go there"
		)
		local still = view("me", 0, 0)
		assert(
			near(BotMind.dashRunway(ARENA, still, 0, 1), 97, 1e-3),
			"from a standstill: the stick's way"
		)
	end,

	["it brakes and turns in before it would run off"] = function()
		local edge = view("me", 80, 0, { vx = 50, vz = 0, facingX = 1 })
		local target = view("t", 95, 0) -- right at the edge, past where it can stop
		local d = decide(me(edge), { target }, BotMind.newMemory(0), 0) -- fresh, so not bold
		assert(d.stickX < 0, "the stick turns back in")
		assert(not d.dash)
	end,

	["it never dashes toward an edge it could not stop before"] = function()
		local m = me(view("me", 40, 0, { vx = 50, vz = 0 }), { dashReady = true })
		local target = view("t", 85, 0)
		for seed = 0, 9 do
			local memory = BotMind.newMemory(-10)
			memory.slip = seed / 10
			local d = decide(m, { target }, memory)
			assert(not d.dash, "no dash out")
		end
	end,

	["it goes round to the target's centre side when the target is near an edge"] = function()
		-- target 37 from the +X edge, the bot on its outer side: it must not hit it inward from there
		local m = me(view("me", 75, 30))
		local target = view("t", 60, 0)
		local d = decide(m, { target }, BotMind.newMemory(0), 0)
		assert(d.target == "t")
		-- the spot is at x = 60 - Standoff, behind the target from the edge, so it heads in past it
		assert(d.stickX < 0 and d.note:find("angle") ~= nil, d.note)
	end,

	["in its string it aims the hits that are left at the edge"] = function()
		local m = me(view("me", 50, 0, { facingX = 1 }))
		local held = view("t", 54, 0, { stunned = true, lockedBy = "me" })
		local d = decide(m, { held })
		assert(d.mode == "strike")
		assert(d.stickX > 0, "it steers the hold toward the near edge")
	end,

	["it punches what is in reach once it has had its reaction time"] = function()
		local m = me(view("me", 0, 0, { facingX = 1 }))
		local target = view("t", 4, 0)
		local memory = BotMind.newMemory(0)
		local early = decide(m, { target }, memory, 0.1)
		assert(not early.punch, "too soon after choosing them")
		local later = decide(m, { target }, memory, 1)
		assert(later.punch, "in reach and seen long enough")
		local busy = decide(
			me(view("me", 0, 0, { facingX = 1 }), { canSwing = false }),
			{ target },
			memory,
			2
		)
		assert(not busy.punch, "not while it cannot swing")
	end,

	["a free hit on someone else in reach is taken"] = function()
		local m = me(view("me", 0, 0, { facingX = 1 }))
		local far = view("far", -60, 0)
		local passer = view("passer", 4, 0, { crowd = 9 }) -- crowded, so it is not the pick
		local memory = BotMind.newMemory(-10)
		local first = decide(m, { far, passer }, memory, 0)
		assert(not first.punch, "not the moment they appear")
		local d = decide(m, { far, passer }, memory, 0.5)
		assert(d.punch, "it swings at whoever walked into reach")
	end,

	["bots spread out: a crowded fighter scores lower than an open one"] = function()
		local m = me(view("me", 0, 0))
		local memory = BotMind.newMemory(0)
		local open = view("open", 20, 0)
		local crowded = view("crowded", -20, 0, { crowd = 2 })
		assert(
			BotMind.score(LEVEL, RULES, ARENA, m, open, memory, 0)
				> BotMind.score(LEVEL, RULES, ARENA, m, crowded, memory, 0)
		)
	end,

	["it keeps its target unless another is clearly better"] = function()
		local m = me(view("me", 0, 0))
		local memory = BotMind.newMemory(-10)
		memory.slip = 0.99 -- never the second-best on purpose here
		local a = view("a", 20, 0)
		local b = view("b", -19, 0)
		local first = decide(m, { a, b }, memory, 0)
		local again = decide(m, { a, b }, memory, 0.1)
		assert(first.target == again.target, "no flicking between two nearly equal targets")
	end,

	["thrown, it fights the throw toward the middle once its hitstun lets go"] = function()
		local flying = view("me", 70, 0, { vx = 60, vz = 0, knocked = true })
		local stunned = decide(me(flying, { hitstunOver = false }), {})
		assert(stunned.mode == "recover" and stunned.stickX == 0 and stunned.stickZ == 0)
		local free = decide(me(flying), {})
		assert(free.mode == "recover" and free.stickX < -0.9, "against the throw, inward")
	end,

	["tension: doing nothing for long lets it closer to the edge"] = function()
		local memory = BotMind.newMemory(0)
		decide(me(view("me", 0, 0)), {}, memory, 30)
		assert(memory.tension == LEVEL.TensionMax)
		BotMind.noteHit(memory, 30, "x")
		decide(me(view("me", 0, 0)), {}, memory, 30)
		assert(memory.tension == 0 and memory.grudge == "x")
	end,

	["the guard: one roll per approach, up after its reaction, never with a low guard"] = function()
		-- someone 8 studs away, facing it and running at it
		local function coming(): BotMind.View
			return view("a", 8, 0, { facingX = -1, facingZ = 0, vx = -40 })
		end
		local function run(roll: number, guardShare: number?): (BotMind.Decision, BotMind.Decision)
			local memory = BotMind.newMemory(-10)
			memory.slip = roll
			local m = me(view("me", 0, 0, { facingX = 1 }), { guardShare = guardShare })
			local first = decide(m, { coming() }, memory, 0)
			memory.slip = 0.99 -- the roll is kept for the whole approach
			local later = decide(m, { coming() }, memory, LEVEL.ReactionSeconds + 0.05)
			return first, later
		end
		local first, later = run(0.2)
		assert(not first.block, "not before its reaction time")
		assert(later.block and not later.punch, "then up, and no swing while blocking")
		local _, none = run(0.9)
		assert(not none.block, "most approaches are not blocked")
		local _, low = run(0.2, 0.1)
		assert(not low.block, "a low guard is not used")
	end,

	["the counter: only on a seen swing, once per approach"] = function()
		local memory = BotMind.newMemory(-10)
		memory.slip = 0.05 -- inside CounterChance
		local m = me(view("me", 0, 0, { facingX = 1 }))
		local swinging = view("a", 5, 0, { facingX = -1, swinging = true })
		decide(m, { swinging }, memory, 0)
		local d = decide(m, { swinging }, memory, LEVEL.ReactionSeconds + 0.05)
		assert(d.block and d.counter)
		local again = decide(m, { swinging }, memory, LEVEL.ReactionSeconds + 0.1)
		assert(again.block and not again.counter, "one counter per approach")
	end,

	["it jumps to slam only onto a bunch or a blocker, then dives at them"] = function()
		local function chance(others: { BotMind.View }): BotMind.Decision
			local memory = BotMind.newMemory(-10)
			memory.slip = 0 -- takes any chance it has
			return decide(me(view("me", 0, 0), { jumpReady = true }), others, memory, 0)
		end
		local lone = chance({ view("a", 20, 0) })
		assert(not lone.jump, "no jump for one fighter standing in the open")
		local pair = chance({ view("a", 20, 0), view("b", 22, 2) })
		assert(pair.jump, "two bunched together: jump in")
		local far = chance({ view("a", 60, 0), view("b", 62, 2) })
		assert(not far.jump, "out of a jump's reach")
		local edge = chance({ view("a", 88, 0), view("b", 90, 2) })
		assert(not edge.jump, "never to a landing near the edge")

		local memory = BotMind.newMemory(-10)
		memory.slip = 0
		decide(
			me(view("me", 0, 0), { jumpReady = true }),
			{ view("a", 20, 0), view("b", 22, 2) },
			memory,
			0
		)
		local early = decide(me(view("me", 0, 0), { airborne = true }), {}, memory, 0.1)
		assert(not early.slam, "not before SlamAfter")
		local dive =
			decide(me(view("me", 0, 0), { airborne = true }), {}, memory, LEVEL.SlamAfter + 0.01)
		assert(dive.slam and dive.aimX > 15, "dives at the bunch")
		local again = decide(
			me(view("me", 0, 0), { jumpReady = true }),
			{ view("a", 20, 0), view("b", 22, 2) },
			memory,
			1
		)
		assert(not again.jump, "not again before JumpEvery")
	end,

	["it uses its kit's skills for what they are for, not on cooldown"] = function()
		local function skill(
			mine: BotMind.View,
			other: BotMind.View,
			fields: { [string]: any }?
		): BotMind.Decision
			local memory = BotMind.newMemory(-10)
			memory.slip = 0
			local all: { [string]: any } = { attackReady = true, mobilityReady = true }
			for key, value in fields or {} do
				all[key] = value
			end
			return decide(me(mine, all), { other }, memory, 0)
		end
		local lane = skill(view("me", 62, 0), view("a", 70, 0))
		assert(
			lane.special == "attack" and lane.aimX == 70,
			"a target close in front: the attack skill"
		)
		local spent = skill(
			view("me", 62, 0),
			view("a", 70, 0),
			{ attackReady = false, mobilityReady = false }
		)
		assert(spent.special == nil, "nothing on cooldown")
		local guarded = skill(view("me", 62, 0), view("a", 70, 0, { blocking = true }))
		assert(guarded.special == nil, "never into a guard")
		local gap = skill(view("me", 0, 0), view("a", 24, 0))
		assert(gap.special == "mobility", "a gap straight ahead: the run")
		local behind = skill(view("me", 0, 0, { facingX = -1 }), view("a", 24, 0))
		assert(behind.special == nil, "not while facing away")
		local cliff = skill(view("me", 60, 0), view("a", 84, 0))
		assert(cliff.special ~= "mobility", "no run with no floor past them to stop on")
	end,
}
