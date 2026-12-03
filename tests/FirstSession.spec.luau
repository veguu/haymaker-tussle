--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- What a player's first minutes send to Analytics (release study, 2026-12-02).
local Config = require("../src/shared/Config/FirstSession")
local FirstSession = require("../src/shared/Core/FirstSession")

local STEPS = Config.Steps

-- Runs a visit that starts at 100 s and returns everything it logged, as short strings in order.
local function visit(phase: string, events: { any }): { string }
	local state, logs = FirstSession.new(STEPS, 100, phase)
	local out: { string } = {}
	local function note(list: { any })
		for _, log in list do
			table.insert(
				out,
				if log.kind == "step"
					then `{log.step}:{log.name}`
					else `{log.name}={log.value}/{log.field}`
			)
		end
	end
	note(logs)
	for _, event in events do
		local before = table.clone(state)
		local after, more = FirstSession.handle(state, STEPS, event)
		for key, value in before :: any do
			assert((state :: any)[key] == value, "the given state is never changed")
		end
		state = after
		note(more)
	end
	return out
end

local function same(got: { string }, want: { string })
	local a, b = table.concat(got, " | "), table.concat(want, " | ")
	assert(a == b, `got {a}`)
end

return {
	["a whole first visit: every step once, in order, and the two numbers"] = function()
		same(
			visit("Intermission", {
				{ kind = "lobby" },
				{ kind = "picked" },
				{ kind = "fight", now = 121, round = 1 },
				{ kind = "hit" },
				{ kind = "hit" },
				{ kind = "roundDone", out = true },
				{ kind = "lobby" },
				{ kind = "picked" },
				{ kind = "fight", now = 190, round = 2 },
				{ kind = "hit" },
				{ kind = "roundDone", out = false },
				{ kind = "left", now = 400 },
			}),
			{
				"1:Joined",
				"2:InLobby",
				"3:PickedForRound",
				"4:FirstFight",
				"SecondsToFirstFight=21/Intermission",
				"5:FirstRoundDone",
				"FirstRoundHits=2/RingedOut",
				"6:SecondFight",
			}
		)
	end,

	["someone who joins mid-fight and gives up waiting is counted, with how long they stayed"] = function()
		same(
			visit("Fighting", { { kind = "lobby" }, { kind = "left", now = 147.6 } }),
			{ "1:Joined", "2:InLobby", "LeftBeforeFirstFight=48/Fighting" }
		)
	end,

	["never landing a hit is a 0, not a missing step"] = function()
		same(
			visit("Intermission", {
				{ kind = "lobby" },
				{ kind = "picked" },
				{ kind = "fight", now = 119, round = 4 },
				{ kind = "roundDone", out = true },
			}),
			{
				"1:Joined",
				"2:InLobby",
				"3:PickedForRound",
				"4:FirstFight",
				"SecondsToFirstFight=19/Intermission",
				"5:FirstRoundDone",
				"FirstRoundHits=0/RingedOut",
			}
		)
	end,

	["leaving during the first round does not count as finishing it"] = function()
		local got = visit("RoundOver", {
			{ kind = "lobby" },
			{ kind = "picked" },
			{ kind = "fight", now = 130, round = 1 },
			{ kind = "hit" },
			{ kind = "left", now = 140 },
		})
		assert(got[#got] == "FirstRoundHits=1/Left")
		assert(not table.find(got, "5:FirstRoundDone"))
	end,

	["a countdown that is called off is not a first round"] = function()
		same(
			visit("Intermission", {
				{ kind = "lobby" },
				{ kind = "picked" },
				{ kind = "roundDone", out = false },
				{ kind = "left", now = 130 },
			}),
			{
				"1:Joined",
				"2:InLobby",
				"3:PickedForRound",
				"LeftBeforeFirstFight=30/Intermission",
			}
		)
	end,

	["AFK before the first fight marks the wait as their own; after it, nothing changes"] = function()
		local chose = visit("Fighting", {
			{ kind = "lobby" },
			{ kind = "afk" },
			{ kind = "picked" },
			{ kind = "fight", now = 700, round = 3 },
		})
		assert(chose[#chose] == "SecondsToFirstFight=600/AFK")
		local later = visit("Fighting", {
			{ kind = "picked" },
			{ kind = "fight", now = 160, round = 3 },
			{ kind = "afk" },
			{ kind = "roundDone", out = false },
		})
		assert(later[#later] == "FirstRoundHits=0/NotOut")
		assert(table.find(later, "SecondsToFirstFight=60/Fighting"))
	end,

	["the same round going to Fighting again is not a second fight"] = function()
		local got = visit("Intermission", {
			{ kind = "picked" },
			{ kind = "fight", now = 120, round = 1 },
			{ kind = "fight", now = 125, round = 1 },
			{ kind = "roundDone", out = true },
			{ kind = "fight", now = 126, round = 1 },
		})
		assert(not table.find(got, "6:SecondFight"))
	end,

	["hits before or after the first round are not counted, and the number is sent once"] = function()
		local got = visit("Intermission", {
			{ kind = "hit" },
			{ kind = "picked" },
			{ kind = "fight", now = 120, round = 1 },
			{ kind = "roundDone", out = false },
			{ kind = "hit" },
			{ kind = "left", now = 130 },
		})
		assert(got[#got] == "FirstRoundHits=0/NotOut")
		assert(got[#got - 1] == "5:FirstRoundDone")
	end,
}
