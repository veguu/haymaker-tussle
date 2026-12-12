--!strict
-- HUD area 1's rules (design/hud-area1-plan.md): scale, names, the row, signs, calls, the callout.
local RoundHud = require("../src/shared/Core/RoundHud")
local LilitaSheet = require("../src/shared/Config/LilitaSheet")

local function measure(text: string, em: number): number
	return RoundHud.sheetWidth(LilitaSheet.Glyphs, text, em)
end

local SCREENS = {
	{ 667, 375, true },
	{ 844, 390, true },
	{ 1024, 768, true },
	{ 1280, 720, false },
	{ 1920, 1080, false },
	{ 1190, 536, false },
}

return {
	["phones are small touch screens; the scale has floors"] = function()
		assert(RoundHud.isPhone(667, 375, true) and RoundHud.isPhone(844, 390, true))
		assert(not RoundHud.isPhone(1024, 768, true), "a tablet is not a phone")
		assert(not RoundHud.isPhone(667, 375, false), "no touch, no phone")
		assert(RoundHud.scale(1920, 1080, false) == 1)
		assert(RoundHud.scale(1280, 720, false) == 0.8, "the 0.8 floor keeps 1280 x 720 readable")
		assert(RoundHud.scale(1190, 536, false) == 0.8)
		assert(RoundHud.scale(3840, 2160, false) == 1.5)
		assert(RoundHud.scale(844, 390, true) == 1)
		assert(RoundHud.scale(667, 375, true) == 0.9)
	end,

	["places read as English: 2nd, 3rd, 11th, 21st, 111th"] = function()
		local want = {
			[2] = "2nd",
			[3] = "3rd",
			[4] = "4th",
			[11] = "11th",
			[12] = "12th",
			[13] = "13th",
			[21] = "21st",
			[22] = "22nd",
			[23] = "23rd",
			[101] = "101st",
			[111] = "111th",
			[402] = "402nd",
		}
		for n, text in want do
			assert(RoundHud.ordinal(n) == text, `{n} -> {RoundHud.ordinal(n)}`)
		end
	end,

	["the letter sheet has every printable keyboard character, measured from the font"] = function()
		for code = 32, 126 do
			assert(LilitaSheet.Glyphs[code], `missing {string.char(code)}`)
		end
		assert(RoundHud.sheetCovers(LilitaSheet.Glyphs, "BOT Granite Junior 2"))
		assert(not RoundHud.sheetCovers(LilitaSheet.Glyphs, "Zoë"))
		-- "TUSSLE!" measured by the proof at 0.79 of Fredoka One; it is about 3.4 em wide in Lilita One
		local w = measure("TUSSLE!", 1)
		assert(w > 3 and w < 4, `TUSSLE! is {w} em`)
	end,

	["a name shrinks to the floor before it is cut, and a bot's name is never cut"] = function()
		local name, em = RoundHud.fitName("Kairo", 500, 20, 13, measure)
		assert(name == "Kairo" and em == 20)
		local long = string.rep("W", 20)
		name, em = RoundHud.fitName(long, measure(long, 16), 20, 13, measure)
		assert(name == long and em <= 16 and em >= 13, "shrinks first")
		name, em = RoundHud.fitName(long, 120, 20, 13, measure)
		assert(
			name and string.sub(name, -3) == "..." and em == 13,
			"then cut with three full stops"
		)
		name = RoundHud.fitName("BOT Granite Junior 2", 60, 20, 13, measure)
		assert(name == nil, "a bot's name goes to the picture form rather than lose a letter")
		name = RoundHud.fitName("Abcdef", 25, 20, 13, measure)
		assert(name == nil, "under three letters: the picture form")
	end,

	["a feed line between bots prints whole on every screen (plan 5.4's room)"] = function()
		-- the proof's room on the smallest wide screen (tablet, 323 px) at the feed's size
		local line = RoundHud.fitLine(
			"BOT Granite Junior 2",
			"KO",
			"BOT Champ Junior 2",
			323,
			19.8 * 0.8,
			4,
			13,
			measure
		)
		assert(line and line.a == "BOT Granite Junior 2" and line.b == "BOT Champ Junior 2")
		local long = string.rep("W", 20)
		local cut = RoundHud.fitLine(long, "KO", "BOT Rook", 323, 16, 4, 13, measure)
		assert(
			cut and cut.b == "BOT Rook" and string.sub(cut.a, -3) == "...",
			"the player's name is cut, not the bot's"
		)
		assert(cut.width <= 323 + 1e-6)
		assert(
			RoundHud.fitLine(
				"BOT Granite Junior 2",
				"KO",
				"BOT Granite Junior",
				120,
				16,
				4,
				13,
				measure
			) == nil
		)
	end,

	["the row: heads up to the pitch rule, cards at five, a +N tab past what fits"] = function()
		local r = RoundHud.row(25, 1920, 1, 164, 0, 0, false, 0, true, 58)
		assert(r.mode == "heads" and not r.under and r.shown == 25)
		assert(math.abs(r.size - 38.6) < 0.2, "about 38.6 px heads at 25 on 1920 x 1080")
		r = RoundHud.row(25, 1280, 0.8, 164, 0, 0, false, 0, true, 58)
		assert(r.under, "25 go under the bar on 1280 x 720")
		r = RoundHud.row(75, 1190, 0.8, 164, 0, 0, false, 0, true, 58)
		assert(r.more > 0 and r.shown + r.more == 75 and r.size >= 36 - 1e-6)
		r = RoundHud.row(
			5,
			1920,
			1,
			164,
			0,
			0,
			false,
			measure("BOT Granite Junior 2", 13),
			true,
			58
		)
		assert(r.mode == "cards" and r.cardWidth >= 186 and r.cardWidth <= 250)
		for _, s in SCREENS do
			local w, h, touch = s[1], s[2], s[3]
			local phone = RoundHud.isPhone(w, h, touch)
			local k = RoundHud.scale(w, h, phone)
			for n = 1, 75 do
				local row = RoundHud.row(n, w, k, 200, 0, 0, phone, 0, true, 58)
				if row.mode == "heads" or row.mode == "bigheads" then
					local floor = if phone and row.mode == "heads"
						then RoundHud.HEAD_FLOOR_PHONE
						else RoundHud.HEAD_FLOOR_WIDE
					assert(row.size >= floor - 0.05, `{w}x{h} n={n}: head {row.size}`)
				end
			end
		end
	end,

	["a phone shows the count until ten are left, and nothing in Starting"] = function()
		local r = RoundHud.row(25, 844, 1, 164, 59, 59, true, 0, true, 58)
		assert(r.mode == "count")
		r = RoundHud.row(25, 844, 1, 164, 59, 59, true, 0, false, 58)
		assert(r.mode == "none")
		r = RoundHud.row(8, 844, 1, 164, 59, 59, true, 0, true, 58)
		assert(r.mode == "heads")
		r = RoundHud.row(4, 844, 1, 164, 59, 59, true, 0, true, 58)
		assert(r.mode == "bigheads" and r.size >= 36)
	end,

	["your head is first and the crowned head is always shown"] = function()
		local order = RoundHud.rowOrder({ 1, 2, 3, 4, 5, 6, 7, 8 }, 6, 8, 4)
		assert(order[1] == 6 and #order == 4 and table.find(order, 8))
		order = RoundHud.rowOrder({ 3, 1, 2 }, nil, nil, 9)
		assert(order[1] == 1 and order[2] == 2 and order[3] == 3)
	end,

	["last-player calls: once each, only the newest when the count jumps, none at the start or at one"] = function()
		local said = {}
		assert(RoundHud.lastCall(6, 5, said) == 5)
		said[5] = true
		assert(RoundHud.lastCall(6, 5, said) == nil, "once per round")
		assert(RoundHud.lastCall(6, 3, {}) == 3, "6 to 3: only 3 LEFT")
		assert(RoundHud.lastCall(3, 1, {}) == nil, "no call at one: the round is over")
		assert(RoundHud.lastCall(5, 5, {}) == nil, "nothing fell")
		local n, word = RoundHud.callWords(2)
		assert(n == "2" and word == "FINAL")
	end,

	["two slots: the OUT card before PAUSED, the callout first, signs wait for a big call"] = function()
		local passing = {
			{ kind = "note", key = "afk", at = 1, life = 3 },
			{ kind = "call", key = "5", at = 2, life = 1.8 },
			{ kind = "callout", key = "ko", at = 3, life = 2 },
		}
		local state, pass = RoundHud.slots({ "paused", "out" }, passing, false, false)
		assert(state == "out" and pass and pass.kind == "callout")
		state, pass = RoundHud.slots({ "paused" }, passing, true, false)
		assert(state == "paused" and pass == nil, "a big call holds passing signs")
		state, pass = RoundHud.slots({ "paused" }, passing, false, true)
		assert(
			state == nil and pass and pass.kind == "callout",
			"one slot: the passing sign has it"
		)
		state, pass = RoundHud.slots({ "out" }, passing, false, true)
		assert(state == "out" and pass == nil, "but the OUT card keeps it")
	end,

	["the numbers are for held fighters in Starting only"] = function()
		assert(RoundHud.countFor(true, true, "Starting", false))
		assert(
			not RoundHud.countFor(false, false, "Starting", false),
			"a lobby player keeps their screen"
		)
		assert(not RoundHud.countFor(true, true, "Starting", true), "a held start shows PAUSED")
		assert(not RoundHud.countFor(true, false, "Fighting", false))
	end,

	["the end of a round: hold, the winner call for three seconds, then ROUND OVER"] = function()
		assert(RoundHud.endBeat(0.2, true) == "hold")
		assert(RoundHud.endBeat(1, true) == "call")
		assert(RoundHud.endBeat(3.79, true) == "call")
		assert(RoundHud.endBeat(3.81, true) == "over")
		assert(RoundHud.endBeat(1, false) == "over", "no winner: ROUND OVER from 0.8 s")
	end,

	["one callout per batch; a second batch turns it into the count form"] = function()
		local c, feed = RoundHud.calloutTake(nil, { 7 }, 10, true)
		assert(
			c and #c.victims == 1 and #feed == 0,
			"one victim: the callout names it, the feed holds it back"
		)
		c, feed = RoundHud.calloutTake(c, { 9 }, 11, true)
		assert(c and #c.victims == 2 and c.until_ == 13, "a streak: count form, life starts again")
		assert(table.find(feed, 7) and table.find(feed, 9), "the names go to the feed")
		local _, all = RoundHud.calloutTake(nil, { 1, 2 }, 0, true)
		assert(#all == 2, "the count form prints no names")
		local none, back = RoundHud.calloutTake(nil, { 4 }, 0, false)
		assert(none == nil and back[1] == 4, "when it cannot show, the feed has the line")
		assert(RoundHud.calloutWords(1, "BOT Rook") == "KO BOT Rook")
		assert(RoundHud.calloutWords(3, nil) == "KO x3")
	end,

	["a feed line is not pushed out before it can be read"] = function()
		assert(math.abs(RoundHud.readTime("BOT Rook KO Kairo") - 17 / 17) < 1e-9)
	end,
}
