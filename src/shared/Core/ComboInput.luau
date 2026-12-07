--!strict
-- ComboInput - which move four keys make, as plain logic with no Roblox instances.
-- (design/flow-plan.md, agreed by the owner 2026-12-06: "yes for combinign keys". It fired every move on a
-- key's RELEASE and read combined moves from which key went down first, until then: design/combat-rework-prompt.md.)
--
-- THE KEYS: M1 (punch), Space (jump), Q (the dash: Shift on the keyboard), F (block).
-- EVERY MOVE GOES OFF ON THE PRESS. Letting a key go does nothing, except F, whose release lowers the guard.
-- A COMBINED MOVE IS AN UPGRADE: the first key has already done its own move, and the second key, pressed while
-- that move is still young, turns it into the combined one. Which key came first no longer matters by itself.
--   M1                punch
--   Space             jump (on the floor, or just off an edge: the caller says so in `grounded`)
--   Q                 dash
--   F                 block while held. M1 while blocking is a counter
--   Space during a standing punch's startup   the punch turns into the uppercut
--   Q during a punch's startup                the punch turns into the dash punch
--   M1 during a dash of your own              the dash turns into the dash punch
--   Q in the air in a flight of your own      the aimed propulsion
--   M1 in the air in a flight of your own     the slam
-- (The delayed strike, Q then M1, was removed: the owner, 2026-12-06, "we should jusst remove the delayed strike".)
--
-- The client runs this to act at once. The server checks every move against its own state (a punch it is still
-- winding up, a dash it saw start) and never takes the client's word for either.

local ComboInput = {}

export type Key = "M1" | "Space" | "Q" | "F"

export type Settings = {
	MoveSpeed: number,
}

-- What the body is doing at the moment of a press.
export type Context = {
	grounded: boolean, -- on the floor (or just off an edge, for a jump)
	moving: boolean, -- real speed at or above Settings.MoveSpeed
	selfAir: boolean, -- in the air by a jump or propulsion of its own
	noSlam: boolean?, -- this class never slams: M1 in the air stays the plain punch
	canAct: boolean, -- not stunned, held, in a cutscene or otherwise locked
	upgradable: boolean?, -- a punch of its own on the floor is still in its startup: it can become another move
	dashing: boolean?, -- a plain dash of its own is still flying: M1 turns it into the dash punch
}

export type Action = {
	move: string, -- punch, jump, dash, uppercut, dashPunch, propulsion, slam, counter, blockStart, blockEnd
	holds: { [string]: number }, -- always empty now (nothing is charged); kept so callers need not change shape
	upgrade: boolean?, -- this move replaces the one its first key started (a punch, or a dash)
}

export type State = {
	down: { [string]: number }, -- when each key went down; absent while it is up
	blocking: boolean,
}

-- The moves a client may ask the server for. Anything else is refused.
local MOVES = {
	jump = true,
	dash = true,
	propulsion = true,
	uppercut = true,
	dashPunch = true,
	slam = true,
	counter = true,
}

function ComboInput.new(): State
	return { down = {}, blocking = false }
end

local function action(move: string, upgrade: boolean?): Action
	return { move = move, holds = {}, upgrade = upgrade }
end

--- A key went down. Returns the move that goes off at once, if any.
function ComboInput.press(state: State, cfg: Settings, key: Key, now: number, ctx: Context): Action?
	local _ = cfg
	if state.down[key] ~= nil then
		return nil -- already down (a repeat): nothing new
	end
	state.down[key] = now
	if not ctx.canAct then
		return nil
	end
	if key == "F" then
		state.blocking = true
		return action("blockStart")
	end
	if state.blocking then
		return if key == "M1" then action("counter") else nil
	end
	local ownFlight = ctx.selfAir and not ctx.grounded
	if key == "M1" then
		if ownFlight and not ctx.noSlam then
			return action("slam")
		elseif ctx.dashing and ctx.grounded then
			return action("dashPunch", true)
		end
		return action("punch")
	elseif key == "Space" then
		if ctx.upgradable and ctx.grounded and not ctx.moving then
			return action("uppercut", true)
		elseif ctx.grounded then
			return action("jump")
		end
		return nil -- in the air: the caller may keep it a moment for a landing
	end
	-- Q
	if ctx.upgradable and ctx.grounded then
		return action("dashPunch", true)
	elseif ownFlight then
		return action("propulsion")
	end
	return action("dash")
end

--- A key came up. Only F's release makes something: the guard comes down.
function ComboInput.release(
	state: State,
	cfg: Settings,
	key: Key,
	now: number,
	ctx: Context
): Action?
	local _ = cfg
	local _now, _ctx = now, ctx
	local was = state.down[key]
	state.down[key] = nil
	if was ~= nil and key == "F" and state.blocking then
		state.blocking = false
		return action("blockEnd")
	end
	return nil
end

--- Once a frame. Anything that locks the body (a stun, a cutscene) lowers the guard.
function ComboInput.tick(state: State, cfg: Settings, now: number, ctx: Context): Action?
	local _, _now = cfg, now
	if not ctx.canAct and state.blocking then
		state.blocking = false
		return action("blockEnd")
	end
	return nil
end

--- A new body, or anything else that must leave nothing behind.
function ComboInput.clear(state: State)
	table.clear(state.down)
	state.blocking = false
end

--- THE SERVER'S SIDE: may a client ask for `move` at all? (Whether it can go off NOW is the move's own check.)
function ComboInput.known(move: string): boolean
	return MOVES[move] == true
end

return ComboInput
