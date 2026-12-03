--!strict
-- FirstSession - what one player's visit tells us about getting into the game, as plain rules with no Roblox
-- instances: how far they got, how long they waited for their first fight, and whether they landed anything in
-- their first round. FirstSessionService feeds it what really happened and sends what comes back.
--
-- THE FUNNEL is Config/FirstSession.Steps. Each step is logged once, in order.
-- THE NUMBERS are custom events, because they are about things a player may never do:
--   SecondsToFirstFight   joining to the moment their first fight is under way; the field is the phase they joined in
--   LeftBeforeFirstFight  how long they stayed, for someone who left without ever fighting; the same field
--   FirstRoundHits        hits landed in their first round (0 is the one to watch); the field is how it ended
-- The field is "AFK" for anyone who switched AFK on before their first fight: their wait was their own choice.

local FirstSession = {}

export type Event = {
	kind: "lobby" | "picked" | "fight" | "hit" | "roundDone" | "afk" | "left",
	now: number?,
	round: number?,
	out: boolean?,
}

export type Log = {
	kind: "step" | "value",
	name: string,
	step: number?,
	value: number?,
	field: string?,
}

export type State = {
	joinedAt: number,
	joinedIn: string,
	step: number,
	afk: boolean,
	firstRound: number?,
	firstDone: boolean,
	hits: number,
}

-- Forward only, and one at a time: every step up to this one is logged, in order.
local function reach(state: State, steps: { string }, step: number, logs: { Log })
	while state.step < step do
		state.step += 1
		table.insert(logs, { kind = "step", step = state.step, name = steps[state.step] })
	end
end

local function waitField(state: State): string
	return if state.afk then "AFK" else state.joinedIn
end

local function seconds(state: State, now: number?): number
	return math.max(math.floor((now or state.joinedAt) - state.joinedAt + 0.5), 0)
end

--- A player has just joined, in this round phase. The state, and the funnel's first step to log.
function FirstSession.new(steps: { string }, now: number, phase: string): (State, { Log })
	local state: State = {
		joinedAt = now,
		joinedIn = phase,
		step = 0,
		afk = false,
		firstRound = nil,
		firstDone = false,
		hits = 0,
	}
	local logs: { Log } = {}
	reach(state, steps, 1, logs)
	return state, logs
end

--- What this event adds. Returns a new state and whatever should be logged; never mutates the state given.
function FirstSession.handle(given: State, steps: { string }, event: Event): (State, { Log })
	local state = table.clone(given)
	local logs: { Log } = {}
	local kind = event.kind
	if kind == "lobby" then
		reach(state, steps, 2, logs)
	elseif kind == "picked" then
		reach(state, steps, 3, logs)
	elseif kind == "afk" then
		if not state.firstRound then
			state.afk = true
		end
	elseif kind == "fight" then
		if not state.firstRound then
			state.firstRound = event.round or 0
			reach(state, steps, 4, logs)
			table.insert(logs, {
				kind = "value",
				name = "SecondsToFirstFight",
				value = seconds(state, event.now),
				field = waitField(state),
			})
		elseif state.firstDone and event.round ~= state.firstRound then
			reach(state, steps, 6, logs)
		end
	elseif kind == "hit" then
		if state.firstRound and not state.firstDone then
			state.hits += 1
		end
	elseif kind == "roundDone" or kind == "left" then
		if state.firstRound and not state.firstDone then
			state.firstDone = true
			if kind == "roundDone" then
				reach(state, steps, 5, logs)
			end
			table.insert(logs, {
				kind = "value",
				name = "FirstRoundHits",
				value = state.hits,
				field = if kind == "left"
					then "Left"
					elseif event.out then "RingedOut"
					else "NotOut",
			})
		elseif kind == "left" and not state.firstRound then
			table.insert(logs, {
				kind = "value",
				name = "LeftBeforeFirstFight",
				value = seconds(state, event.now),
				field = waitField(state),
			})
		end
	end
	return state, logs
end

return FirstSession
