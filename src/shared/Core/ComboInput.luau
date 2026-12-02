--!strict
-- ComboInput - which move four keys make, as plain logic with no Roblox instances.
-- (design/combat-rework-prompt.md, sections 3 to 6. Numbers: Config/CombatConfig.Input.)
--
-- THE KEYS: M1 (punch), Space (jump), Q (dash), F (block). ORDER MATTERS: the key that went down first
-- says which combo a second key makes.
--   M1 alone          punch, on release (a tap is light, a hold is charged)
--   Space alone       moving: a jump at once. At rest: charges, and jumps on release
--   Q alone           a dash on release (at rest the hold charges it)
--   F                 block while held. M1 while blocking is a counter attempt
--   M1 then Space     at rest: the uppercut
--   M1 then Q         the dash punch
--   Q then M1         the delayed strike
--   Q with Space      the aimed propulsion (either order; or Q just after a running jump's Space)
--   M1 in a jump YOU started   the slam
--
-- A combo goes off ONCE, when the first of its two keys is let go, with how long each was held. Both
-- keys are then used up: letting go of the other fires nothing. Being stunned, blocking, or a new body
-- throws away everything pending, so nothing held before can fire afterwards.
--
-- The client runs this to act at once. The server keeps its own times for every key (Moves.holds) and
-- never takes the client's word for how long anything was held.

local ComboInput = {}

export type Key = "M1" | "Space" | "Q" | "F"

export type Settings = {
	MoveSpeed: number,
	TwoKeyWindow: number,
	MaxHoldSeconds: number,
}

-- What the body is doing at the moment of a press or release.
export type Context = {
	grounded: boolean, -- on the floor
	moving: boolean, -- real speed at or above Settings.MoveSpeed
	selfAir: boolean, -- in the air by a jump or propulsion of its own
	noSlam: boolean?, -- this class never slams (the Sniper): M1 in the air stays the plain punch's
	canAct: boolean, -- not stunned, held, in a cutscene or otherwise locked
}

export type Action = {
	move: string, -- punch, jump, dash, uppercut, dashPunch, delayedStrike, propulsion, slam, counter, blockStart, blockEnd
	holds: { [string]: number }, -- seconds each of its keys was held (this clock: for what the player sees)
}

export type State = {
	down: { [string]: number }, -- when each key went down; absent while it is up
	used: { [string]: boolean }, -- this key's release fires nothing
	combo: string?, -- the combo the held keys are charging
	first: string?, -- its two keys, in the order they went down
	second: string?,
	blocking: boolean,
	jumpedAt: number?, -- when a running jump's Space went down (for Q + Space as a two-key tap)
}

local COMBO_KEYS = { "M1", "Space", "Q" }

function ComboInput.new(): State
	return { down = {}, used = {}, blocking = false }
end

local function action(move: string, holds: { [string]: number }?): Action
	return { move = move, holds = holds or {} }
end

-- A key that is down, and still free to make something.
local function held(state: State, key: string): boolean
	return state.down[key] ~= nil and not state.used[key]
end

-- Everything pending is thrown away: the keys still down are used up.
local function drop(state: State)
	state.combo, state.first, state.second = nil, nil, nil
	state.jumpedAt = nil
	for _, key in COMBO_KEYS do
		if state.down[key] ~= nil then
			state.used[key] = true
		end
	end
end

local function claim(state: State, combo: string, first: string, second: string, now: number)
	state.combo, state.first, state.second = combo, first, second
	state.down[second] = now
end

-- The claimed combo goes off: both keys are used up, whichever was let go.
local function fire(state: State, now: number, released: string?, releasedAt: number?): Action
	local combo, first, second =
		state.combo :: string, state.first :: string, state.second :: string
	local holds: { [string]: number } = {}
	for _, key in { first, second } do
		local at = if key == released then releasedAt else state.down[key]
		holds[key] = math.max(now - (at or now), 0)
		if state.down[key] ~= nil then
			state.used[key] = true
		end
	end
	state.combo, state.first, state.second = nil, nil, nil
	return action(combo, holds)
end

--- A key went down. Returns the move that goes off at once, if any.
function ComboInput.press(state: State, cfg: Settings, key: Key, now: number, ctx: Context): Action?
	if state.down[key] ~= nil then
		return nil -- already down (a repeat): nothing new
	end
	state.down[key] = now
	state.used[key] = nil
	if not ctx.canAct then
		state.used[key] = true
		return nil
	end
	if key == "F" then
		drop(state)
		state.blocking = true
		return action("blockStart")
	end
	if state.blocking then
		state.used[key] = true
		return if key == "M1" then action("counter") else nil
	end

	if key == "M1" then
		if ctx.selfAir and not ctx.grounded and not ctx.noSlam then
			state.used.M1 = true
			return action("slam")
		elseif state.combo then
			state.used.M1 = true -- another combo is already charging: this press makes nothing
		elseif held(state, "Q") then
			claim(state, "delayedStrike", "Q", "M1", now)
		end
		return nil
	elseif key == "Space" then
		if held(state, "M1") and not state.combo and ctx.grounded and not ctx.moving then
			claim(state, "uppercut", "M1", "Space", now)
			return nil
		elseif held(state, "Q") and not state.combo and (ctx.grounded or ctx.selfAir) then
			claim(state, "propulsion", "Q", "Space", now)
			return nil
		elseif state.combo or not ctx.grounded then
			state.used.Space = true
			return nil
		elseif ctx.moving then
			-- A running jump goes at once.
			state.used.Space = true
			state.jumpedAt = now
			return action("jump", { Space = 0 })
		end
		return nil -- at rest: the hold charges the jump
	end
	-- Q
	if held(state, "M1") and not state.combo then
		claim(state, "dashPunch", "M1", "Q", now)
	elseif held(state, "Space") and not state.combo then
		claim(state, "propulsion", "Space", "Q", now)
	elseif state.combo then
		state.used.Q = true
	elseif state.jumpedAt and now - state.jumpedAt <= cfg.TwoKeyWindow then
		-- Space and Q tapped together on the run: the jump already went, and this makes it the propulsion.
		state.used.Q = true
		state.jumpedAt = nil
		return action("propulsion", { Q = 0, Space = 0 })
	end
	return nil
end

--- A key came up. Returns the move that goes off, if any.
function ComboInput.release(
	state: State,
	cfg: Settings,
	key: Key,
	now: number,
	ctx: Context
): Action?
	local _ = cfg
	local at = state.down[key]
	local used = state.used[key]
	state.down[key] = nil
	state.used[key] = nil
	if at == nil then
		return nil
	end
	if key == "F" then
		if state.blocking then
			state.blocking = false
			return action("blockEnd")
		end
		return nil
	end
	if state.combo and (key == state.first or key == state.second) and not used then
		if not ctx.canAct then
			drop(state)
			return nil
		end
		return fire(state, now, key, at)
	end
	if used or not ctx.canAct then
		return nil
	end
	local time = math.max(now - at, 0)
	if key == "M1" then
		if ctx.selfAir and not ctx.grounded and not ctx.noSlam then
			return action("slam")
		end
		return action("punch", { M1 = time })
	elseif key == "Space" then
		return if ctx.grounded then action("jump", { Space = time }) else nil
	end
	return action("dash", { Q = time })
end

--- Once a frame. A hold that has run past MaxHoldSeconds goes off by itself, and anything that locks the
--- body (a stun, a cutscene) throws away what was pending, the block included.
function ComboInput.tick(state: State, cfg: Settings, now: number, ctx: Context): Action?
	if not ctx.canAct then
		drop(state)
		if state.blocking then
			state.blocking = false
			state.used.F = true
			return action("blockEnd")
		end
		return nil
	end
	if state.combo then
		local at = state.down[state.second :: string]
		if at and now - at >= cfg.MaxHoldSeconds then
			return fire(state, now, nil, nil)
		end
		return nil
	end
	for _, key in COMBO_KEYS do
		local at = state.down[key]
		if at and not state.used[key] and now - at >= cfg.MaxHoldSeconds then
			state.used[key] = true
			if key == "M1" then
				return action("punch", { M1 = now - at })
			elseif key == "Space" then
				return if ctx.grounded then action("jump", { Space = now - at }) else nil
			end
			return action("dash", { Q = now - at })
		end
	end
	return nil
end

--- A new body, or anything else that must leave nothing behind.
function ComboInput.clear(state: State)
	table.clear(state.down)
	table.clear(state.used)
	state.combo, state.first, state.second = nil, nil, nil
	state.blocking = false
	state.jumpedAt = nil
end

--- Is this move being charged right now (for what the player sees)? Returns the move and how long its
--- newest key has been down.
function ComboInput.charging(state: State, now: number): (string?, number)
	if state.combo then
		return state.combo, math.max(now - (state.down[state.second :: string] or now), 0)
	end
	if held(state, "Q") then
		return "dash", now - state.down.Q
	elseif held(state, "Space") then
		return "jump", now - state.down.Space
	elseif held(state, "M1") then
		return "punch", now - state.down.M1
	end
	return nil, 0
end

-- THE SERVER'S SIDE. It records when it saw each key go down, and checks a requested move against that.

-- The keys a move needs down, in the order they must have gone down. A move with none takes no hold.
local NEEDS: { [string]: { string } } = {
	uppercut = { "M1", "Space" },
	dashPunch = { "M1", "Q" },
	delayedStrike = { "Q", "M1" },
}
-- Moves whose holds are read if the key is down, and are a tap if it is not.
local OPTIONAL: { [string]: { string } } = {
	jump = { "Space" },
	dash = { "Q" },
	propulsion = { "Q", "Space" },
	slam = {},
	counter = {},
}

--- May `move` go off, given when the server saw each key go down? Returns how long each of its keys was
--- held on the server's clock (nil when the move is refused), and the keys it uses up.
function ComboInput.holds(
	move: string,
	down: { [string]: number },
	now: number
): ({ [string]: number }?, { string })
	local needs = NEEDS[move]
	if needs then
		local a, b = down[needs[1]], down[needs[2]]
		if not a or not b or a > b then
			return nil, {}
		end
		return { [needs[1]] = math.max(now - a, 0), [needs[2]] = math.max(now - b, 0) }, needs
	end
	local optional = OPTIONAL[move]
	if not optional then
		return nil, {}
	end
	local holds: { [string]: number } = {}
	local all = true
	for _, key in optional do
		if not down[key] then
			all = false
		end
	end
	for _, key in optional do
		-- A two-key move with only one of its keys still down is the quick version: no charge on either.
		holds[key] = if all and down[key] then math.max(now - down[key], 0) else 0
	end
	return holds, optional
end

return ComboInput
