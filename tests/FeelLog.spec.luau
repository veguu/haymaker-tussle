--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The feel recorder's rules (design/combat-feel-plan.md): the rolling memory forgets by time and by count, a mark
-- keeps the right stretch, the two sides join in time order, and what a client may send is checked.
local FeelLog = require("../src/shared/Core/FeelLog")
local FeelLogConfig = require("../src/shared/Config/FeelLog")

local CFG: any = FeelLogConfig

local function times(entries: { FeelLog.Entry }): string
	local out = {}
	for _, entry in entries do
		out[#out + 1] = `{entry.t}{entry.s or ""}`
	end
	return table.concat(out, " ")
end

return {
	["the memory forgets what is older than it keeps"] = function()
		local log = FeelLog.new(2, 1000)
		for t = 0, 5 do
			FeelLog.push(log, t, "e", nil)
		end
		assert(times(FeelLog.slice(log, -1, 99)) == "3 4 5", times(FeelLog.slice(log, -1, 99)))
		assert(FeelLog.count(log) == 3)
	end,

	["the memory never holds more than its most, whatever the times"] = function()
		local log = FeelLog.new(1000, 4)
		for t = 1, 10 do
			FeelLog.push(log, t, "e", nil)
		end
		assert(FeelLog.count(log) == 4)
		assert(times(FeelLog.slice(log, 0, 99)) == "7 8 9 10")
	end,

	["a long run keeps working after the list is packed down"] = function()
		local log = FeelLog.new(1, 100000)
		for i = 1, 5000 do
			FeelLog.push(log, i / 100, "f", { 0.01 })
		end
		-- 1 second at 100 entries a second, both ends included
		assert(FeelLog.count(log) == 101, tostring(FeelLog.count(log)))
		assert(#log.list < 400, "the dead entries were never dropped")
		local got = FeelLog.slice(log, 49.5, 50)
		assert(#got == 51 and got[1].t == 49.5 and got[#got].t == 50)
	end,

	["a time that is not a number is refused and changes nothing"] = function()
		local log = FeelLog.new(5, 10)
		assert(FeelLog.push(log, 1, "e", nil) == true)
		assert(FeelLog.push(log, 0 / 0, "e", nil) == false)
		assert(FeelLog.push(log, math.huge, "e", nil) == false)
		assert(FeelLog.push(log, "2" :: any, "e", nil) == false)
		assert(FeelLog.count(log) == 1)
	end,

	["a slice is a copy in order with both ends included"] = function()
		local log = FeelLog.new(100, 100)
		for t = 1, 6 do
			FeelLog.push(log, t, "e", t)
		end
		local got = FeelLog.slice(log, 2, 4)
		assert(times(got) == "2 3 4")
		table.clear(got)
		assert(FeelLog.count(log) == 6, "clearing the copy touched the memory")
		FeelLog.clear(log)
		assert(FeelLog.count(log) == 0 and #FeelLog.slice(log, 0, 99) == 0)
	end,

	["a mark keeps the configured time before and after the tap"] = function()
		local from, to = FeelLog.window(CFG, 100)
		assert(from == 100 - CFG.BeforeSeconds and to == 100 + CFG.AfterSeconds)
		assert(
			CFG.BeforeSeconds + CFG.AfterSeconds <= CFG.KeepSeconds,
			"a mark is longer than the memory"
		)
	end,

	["the server reaches further than the client at both ends, inside what it remembers"] = function()
		local from, to = FeelLog.window(CFG, 100)
		local sFrom, sTo = FeelLog.serverWindow(CFG, 100)
		assert(sFrom < from and sTo > to)
		-- it answers AfterSeconds late, so that wait must still be inside its memory
		assert(
			CFG.BeforeSeconds + 2 * CFG.AfterSeconds + 2 * CFG.ServerSlackSeconds
				<= CFG.ServerKeepSeconds,
			"the server forgets the start of a mark before it answers"
		)
	end,

	["marks stop at the most allowed and two quick taps are one"] = function()
		assert(FeelLog.canMark(CFG, 0, nil, 10) == true)
		local ok, why = FeelLog.canMark(CFG, CFG.MaxMarks, nil, 10)
		assert(ok == false and why == "full")
		ok, why = FeelLog.canMark(CFG, 1, 10, 10 + CFG.MarkGapSeconds / 2)
		assert(ok == false and why == "too soon")
		assert(FeelLog.canMark(CFG, 1, 10, 10 + CFG.MarkGapSeconds) == true)
	end,

	["only a whole number from 1 to the most is a mark's number"] = function()
		assert(FeelLog.markId(CFG, 1) == 1)
		assert(FeelLog.markId(CFG, CFG.MaxMarks) == CFG.MaxMarks)
		for _, bad in { 0, -1, 1.5, CFG.MaxMarks + 1, 0 / 0, math.huge, "3", {}, true } :: { any } do
			assert(FeelLog.markId(CFG, bad) == nil, `accepted {tostring(bad)}`)
		end
		assert(FeelLog.markId(CFG, nil) == nil)
	end,

	["the two sides join in time order, the client first on a tie"] = function()
		local client: { FeelLog.Entry } = {
			{ t = 1, k = "a", d = nil },
			{ t = 3, k = "b", d = nil },
			{ t = 3, k = "c", d = nil },
		}
		local server: { FeelLog.Entry } =
			{ { t = 2, k = "x", d = nil }, { t = 3, k = "y", d = nil } }
		local got = FeelLog.merge(client, server)
		assert(times(got) == "1c 2s 3c 3c 3s", times(got))
		assert(got[3].k == "b" and got[4].k == "c", "one side's own order changed")
		assert(client[1].s == nil, "the join wrote on the entries it was given")
		assert(#FeelLog.merge({}, {}) == 0)
		assert(times(FeelLog.merge({}, server)) == "2s 3s")
	end,

	["numbers are cut short, and what is not a number is 0"] = function()
		assert(FeelLog.round(1.23456, 2) == 1.23)
		assert(FeelLog.round(-1.235, 2) == -1.24 or FeelLog.round(-1.235, 2) == -1.23)
		assert(FeelLog.round(12.5, 0) == 13)
		assert(FeelLog.round(0 / 0, 2) == 0 and FeelLog.round(nil, 2) == 0)
	end,

	["frame figures tell a stuttering PC from a smooth one"] = function()
		local entries: { FeelLog.Entry } = {}
		for i = 1, 60 do
			entries[#entries + 1] = { t = i / 60, k = "f", d = { 1 / 60 } }
		end
		entries[#entries + 1] = { t = 1.2, k = "key", d = { key = "Q" } }
		entries[#entries + 1] = { t = 1.3, k = "f", d = { 0.1 } }
		local got = FeelLog.frameStats(CFG, entries)
		assert(got.frames == 61 and got.slow == 1 and got.longest == 0.1)
		assert(math.abs(got.fps - 61 / 1.1) < 0.01, tostring(got.fps))
		local none = FeelLog.frameStats(CFG, {})
		assert(none.frames == 0 and none.fps == 0 and none.drawFps == 0)
	end,

	["a window drawn slowly shows as that, even when the steps are quick"] = function()
		local draw = table.find(FeelLog.FRAME, "draw") :: number
		local entries: { FeelLog.Entry } = {}
		for i = 1, 60 do
			local d = table.create(#FeelLog.FRAME, 0)
			d[1] = 1 / 60
			d[draw] = 1 / 15 -- not in front: drawn at a quarter of the rate
			entries[#entries + 1] = { t = i / 60, k = "f", d = d }
		end
		local got = FeelLog.frameStats(CFG, entries)
		assert(math.abs(got.fps - 60) < 0.01 and got.slow == 0)
		assert(math.abs(got.drawFps - 15) < 0.01 and got.drawSlow == 60, tostring(got.drawFps))
	end,

	["a frame entry has one number for each named place"] = function()
		local seen = {}
		for _, name in FeelLog.FRAME do
			assert(not seen[name], `{name} is listed twice`)
			seen[name] = true
		end
		assert(FeelLog.FRAME[1] == "dt", "frameStats reads the frame's length from the first place")
	end,

	["a long text is cut into pieces that join back to it"] = function()
		local text = string.rep("abcdefghij", 7) .. "xyz"
		local parts = FeelLog.chunks(text, 10)
		assert(#parts == 8 and parts[8] == "xyz")
		assert(table.concat(parts) == text)
		assert(#FeelLog.chunks("", 10) == 0)
		assert(table.concat(FeelLog.chunks("abc", 0)) == "abc")
	end,
}
