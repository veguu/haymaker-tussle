--!strict
-- RoundHud - the rules of HUD area 1, the round's information (design/hud-area1-plan.md), as plain functions so they
-- are tested without Studio. Ui/RoundHud* only draws what these return.
--
-- What is here, each with the plan section it comes from:
--   * the scale rule and the phone test (5.1), the room beside Roblox's buttons (2)
--   * the one name rule: shrink to the floor, then cut whole characters with three full stops, a bot's name never
--     cut (5.1); a feed line fitted as one (5.4)
--   * the fighters' row: heads, the "+N" tab, the last five as cards whose width follows the names, the phone's
--     count plate and big heads (5.3); the crown is RosterLogic.leader
--   * the last-player calls (5.5), the two sign slots and their order (5.5, 5.9, 5.10)
--   * the countdown and TUSSLE! for fighters only (5.6, 5.8), the end of a round (5.7)
--   * the place's English ending (5.9) and the knockout callout's one-per-batch and count rules (5.10)
-- Sizes are the layout proof's (design/hud/area1_check.py), which ends with 0 faults over every situation.

local RoundHud = {}

RoundHud.TOPBAR = 58 -- Roblox's top bar when GuiService.TopbarInset cannot be read yet
RoundHud.EM_FLOOR_WIDE = 13
RoundHud.EM_FLOOR_PHONE = 12
RoundHud.HEAD_FLOOR_WIDE = 36
RoundHud.HEAD_FLOOR_PHONE = 24
RoundHud.TAB_FLOOR = 20
RoundHud.SPACING = 0.01 -- the mock's letter spacing, in em
RoundHud.FIGHTER_TOP = 0.46 -- ASSUMED top of your fighter's head, as a share of the height (plan 8)

RoundHud.FEED_LIFE = 6
RoundHud.FEED_MAX = 4
RoundHud.READ_RATE = 17 -- characters a second, a child's reading speed (research.md)
RoundHud.CALL_LIFE = 1.8
RoundHud.AREA_LIFE = 1.4
RoundHud.OUT_LIFE = 3
RoundHud.CALLOUT_LIFE = 2
RoundHud.CALLOUT_LATE = 0.5
RoundHud.WINNER_AT = 0.8
RoundHud.WINNER_LIFE = 3
RoundHud.TUSSLE_LATE = 0.4

--- A phone: a touch screen under 500 px tall or 700 px wide (Roblox's own small-touch-screen test).
function RoundHud.isPhone(w: number, h: number, touch: boolean): boolean
	return touch and (h < 500 or w < 700)
end

--- Every size is the mock's (the 1920 x 1080 stage, or the 844 x 390 phone page) times this.
function RoundHud.scale(w: number, h: number, phone: boolean): number
	if phone then
		return math.clamp(math.min(w / 844, h / 390), 0.9, 1.15)
	end
	return math.clamp(math.min(w / 1920, h / 1080), 0.8, 1.5)
end

--- Width free in Roblox's top bar for a piece centred on the screen, beside Roblox's own buttons.
function RoundHud.bandRoom(w: number, safeLeft: number, buttons: number): number
	return math.max(0, 2 * (w / 2 - (safeLeft + buttons + 12)))
end

--- English ordinals: 1st 2nd 3rd 4th, 11th 12th 13th, 21st, 101st, 111th.
function RoundHud.ordinal(n: number): string
	local tens = n % 100
	if tens >= 10 and tens <= 20 then
		return `{n}th`
	end
	local one = n % 10
	return `{n}{if one == 1 then "st" elseif one == 2 then "nd" elseif one == 3 then "rd" else "th"}`
end

--- A name the game built itself (a bot's, or the test bot's): it never loses a letter anywhere.
function RoundHud.isBotName(name: string): boolean
	return string.sub(name, 1, 4) == "BOT " or name == "TestBot1"
end

export type Measure = (text: string, em: number) -> number

--- Width of `text` at `em` px drawn from a letter sheet's spacing table (Config/LilitaSheet), with the mock's spacing.
--- A character the sheet lacks counts as an "M".
function RoundHud.sheetWidth(
	glyphs: { [number]: { adv: number } },
	text: string,
	em: number
): number
	local total = 0
	local fallback = glyphs[77]
	for _, code in utf8.codes(text) do
		local g = glyphs[code] or fallback
		total += (if g then g.adv else 0.8) + RoundHud.SPACING
	end
	return total * em
end

--- Does the sheet have every character of `text`? If not, the name is drawn in the Roblox fallback face.
function RoundHud.sheetCovers(glyphs: { [number]: any }, text: string): boolean
	for _, code in utf8.codes(text) do
		if not glyphs[code] then
			return false
		end
	end
	return true
end

--- The one name rule: shrink half a pixel at a time to `floor`; then cut whole characters and end in "...".
--- Nil when fewer than three characters would be left (the piece then uses its picture form). A bot's name is
--- never cut: nil instead.
function RoundHud.fitName(
	name: string,
	room: number,
	em: number,
	floor: number,
	measure: Measure
): (string?, number)
	local e = em
	while e > floor and measure(name, e) > room do
		e = math.max(floor, e - 0.5)
	end
	if measure(name, e) <= room then
		return name, e
	end
	if RoundHud.isBotName(name) then
		return nil, e
	end
	local cut = name
	while #cut > 1 and measure(cut .. "...", e) > room do
		cut = string.sub(cut, 1, #cut - 1)
	end
	if measure(cut .. "...", e) > room or #cut < 3 then
		return nil, e
	end
	return cut .. "...", e
end

export type Line = { a: string, verb: string, b: string?, width: number, em: number }

--- One feed line, fitted as one (plan 5.4): the whole line shrinks together to the floor; then a bot's name keeps
--- every letter and a player's name is cut into what is left (of two players, the shorter takes what it needs).
--- Nil when the line must be drawn in its picture form.
function RoundHud.fitLine(
	a: string,
	verb: string,
	b: string?,
	room: number,
	em: number,
	gap: number,
	floor: number,
	measure: Measure
): Line?
	local e = em
	local vw = 0
	while true do
		vw = measure(verb, e)
		local need = measure(a, e) + gap + vw + (if b then gap + measure(b, e) else 0)
		if need <= room then
			return { a = a, verb = verb, b = b, width = need, em = e }
		end
		if e <= floor then
			break
		end
		e = math.max(floor, e - 0.5)
	end
	local names = { a }
	if b then
		table.insert(names, b)
	end
	local fixed = 0
	local loose = {}
	for _, n in names do
		if RoundHud.isBotName(n) then
			fixed += measure(n, e)
		else
			table.insert(loose, n)
		end
	end
	local rest = room - vw - gap * #names - fixed
	if #loose == 0 or rest <= 0 then
		return nil
	end
	local fitted: { [string]: string } = {}
	local used = 0
	if #loose == 2 then
		local w1, w2 = measure(loose[1], e), measure(loose[2], e)
		local short = math.min(w1, w2)
		local longShare = rest - math.min(short, rest / 2)
		for i, n in loose do
			local w = if i == 1 then w1 else w2
			local f = RoundHud.fitName(n, if w > short then longShare else rest / 2, e, e, measure)
			if not f then
				return nil
			end
			fitted[n] = f
			used += measure(f, e)
		end
	else
		local f = RoundHud.fitName(loose[1], rest, e, e, measure)
		if not f then
			return nil
		end
		fitted[loose[1]] = f
		used = measure(f, e)
	end
	return {
		a = fitted[a] or a,
		verb = verb,
		b = if b then fitted[b] or b else nil,
		width = fixed + used + vw + gap * #names,
		em = e,
	}
end

export type Row = {
	mode: "heads" | "cards" | "bigheads" | "count" | "none",
	under: boolean, -- under Roblox's bar instead of in it
	pitch: number, -- centre to centre (heads) or card width + gap (cards)
	size: number, -- a head's side, or a card's height
	cardWidth: number,
	shown: number,
	more: number, -- the "+N" tab
	centreY: number,
	crown: number, -- room above for the crown
	bottom: number,
}

--- The fighters' row (plan 5.3). `cardNeed` is the width the longest name on the cards needs at the 13 px floor
--- (only read for five or fewer, on a wide screen); `counting` is false during Starting, when a phone that cannot
--- show heads shows nothing rather than the count.
function RoundHud.row(
	n: number,
	w: number,
	k: number,
	buttons: number,
	safeLeft: number,
	safeRight: number,
	phone: boolean,
	cardNeed: number,
	counting: boolean,
	topbar: number
): Row
	local room = RoundHud.bandRoom(w, safeLeft, buttons)
	if phone then
		if n <= 5 then
			local pitch = math.min(56 * k, room / math.max(n, 1))
			if 0.84 * pitch >= RoundHud.HEAD_FLOOR_WIDE then
				local rad = 0.42 * pitch
				local tab = math.max(0.8 * rad, RoundHud.TAB_FLOOR)
				local crown = 0.62 * rad + 3
				local cy = math.max(26, rad + crown + 2)
				return {
					mode = "bigheads",
					under = false,
					pitch = pitch,
					size = 2 * rad,
					cardWidth = 0,
					shown = n,
					more = 0,
					centreY = cy,
					crown = crown,
					bottom = cy + 0.72 * rad + tab / 2,
				}
			end
		end
		local pitch = 33 * k
		local fits = math.floor(math.min(330 * k, room) / pitch)
		if n <= fits then
			local rad = 0.42 * pitch
			local crown = 0.62 * rad + 3
			local cy = math.max(26, rad + crown + 2)
			return {
				mode = "heads",
				under = false,
				pitch = pitch,
				size = 2 * rad,
				cardWidth = 0,
				shown = n,
				more = 0,
				centreY = cy,
				crown = crown,
				bottom = cy + rad + 2,
			}
		end
		return {
			mode = if counting then "count" else "none",
			under = false,
			pitch = 0,
			size = 0,
			cardWidth = 0,
			shown = 0,
			more = 0,
			centreY = 0,
			crown = 0,
			bottom = topbar,
		}
	end
	local outline = 4.5 * k
	local roomIn = math.min(math.max(1150 * k, 0.6 * w), room)
	local roomUnder = w - safeLeft - safeRight - 48
	if n <= 5 then
		local h = math.max(62 * k, 51)
		local gap = 16 * k
		local head = 0.72 * h
		local inner = 24 * k + head
		local cw = math.min(math.max(186 * k, cardNeed + 1 + inner), 250 * k)
		local total = n * cw + (n - 1) * gap
		local crown = 13 * k + 3
		local under = total + 2 * outline > roomIn
		local cy
		if under then
			cy = topbar + 6 + crown + h / 2
			if total + 2 * outline > roomUnder then
				total = roomUnder - 2 * outline
				cw = (total - (n - 1) * gap) / n
			end
		else
			cy = math.max(48 * k, h / 2 + crown + 2)
		end
		return {
			mode = "cards",
			under = under,
			pitch = cw + gap,
			size = h,
			cardWidth = cw,
			shown = n,
			more = 0,
			centreY = cy,
			crown = crown,
			bottom = cy + h / 2 + outline,
		}
	end
	local floorPitch = RoundHud.HEAD_FLOOR_WIDE / 0.84
	local maxPitch = math.max(64 * k, floorPitch)
	local shown, more = n, 0
	local pitch, under
	if n * floorPitch <= roomIn then
		pitch, under = math.min(maxPitch, roomIn / n), false
	elseif n * floorPitch <= roomUnder then
		pitch, under = math.min(maxPitch, roomUnder / n), true
	else
		pitch, under = floorPitch, true
		shown = math.floor(roomUnder / floorPitch) - 1
		more = n - shown
	end
	local rad = 0.42 * pitch
	local tab = math.max(0.8 * rad, RoundHud.TAB_FLOOR)
	local crown = 0.62 * rad + 3
	local cy = if under then topbar + 6 + crown + rad else math.max(43 * k, rad + crown + 2)
	return {
		mode = "heads",
		under = under,
		pitch = pitch,
		size = 2 * rad,
		cardWidth = 0,
		shown = shown,
		more = more,
		centreY = cy,
		crown = crown,
		bottom = cy + 0.72 * rad + tab / 2,
	}
end

--- Which fighters the row shows, in order, when `shown` of them fit: your own head first, the rest in seat order,
--- and the crowned one always among those shown.
function RoundHud.rowOrder(
	seats: { number },
	you: number?,
	crowned: number?,
	shown: number
): { number }
	local out: { number } = {}
	local others: { number } = {}
	for _, s in seats do
		if s == you then
			table.insert(out, s)
		else
			table.insert(others, s)
		end
	end
	table.sort(others)
	local room = math.max(shown - #out, 0)
	local keep = table.move(others, 1, math.min(room, #others), 1, {})
	if
		crowned
		and crowned ~= you
		and room > 0
		and table.find(others, crowned)
		and not table.find(keep, crowned)
	then
		keep[#keep] = crowned
		table.sort(keep)
	end
	table.move(keep, 1, #keep, #out + 1, out)
	return out
end

--- The last-player call due when the standing count drops from `before` to `after` during Fighting: 5, 4, 3 or 2
--- (FINAL 2), once each per round (`said`), only the newest when several are skipped; nil for none.
function RoundHud.lastCall(before: number, after: number, said: { [number]: boolean }): number?
	if after >= before or after < 2 or after > 5 or said[after] then
		return nil
	end
	return after
end

--- The words of a last-player call: the number in its block and the word.
function RoundHud.callWords(count: number): (string, string)
	if count == 2 then
		return "2", "FINAL"
	end
	return tostring(count), "LEFT"
end

export type Sign = { kind: string, key: string, at: number, life: number }

-- Passing signs' order: the callout never waits, then the last-player call, an area sign, a note.
RoundHud.PASSING_ORDER = { callout = 1, call = 2, area = 3, note = 4 }
-- The state slot's order: the OUT card for its three seconds, then PAUSED, then ENDS IN.
RoundHud.STATE_ORDER = { out = 1, paused = 2, ends = 3 }

--- What the two slots show (plan 5.5): one state sign, and one passing sign at a time in order; passing signs
--- wait while a big call is up. On a one-slot phone the passing sign has the slot, unless it is the OUT card's.
function RoundHud.slots(
	states: { string },
	passing: { Sign },
	calling: boolean,
	oneSlot: boolean
): (string?, Sign?)
	local state: string? = nil
	for _, s in states do
		if
			not state
			or (RoundHud.STATE_ORDER[s] or 9) < (RoundHud.STATE_ORDER[state :: string] or 9)
		then
			state = s
		end
	end
	local pass: Sign? = nil
	if not calling then
		for _, p in passing do
			local cur = pass
			if
				not cur
				or (RoundHud.PASSING_ORDER[p.kind] or 9) < (RoundHud.PASSING_ORDER[cur.kind] or 9)
				or (p.kind == cur.kind and p.at < cur.at)
			then
				pass = p
			end
		end
	end
	if oneSlot and state and pass then
		if state == "out" then
			return state, nil
		end
		return nil, pass
	end
	return state, pass
end

--- The countdown number or TUSSLE! is for this player: a fighter (HT_InRound) — the numbers also need their own
--- body held (HT_RoundHold) in Starting (plan 5.6, the owner's "Fighters only").
function RoundHud.countFor(
	inRound: boolean,
	held: boolean,
	phase: string?,
	paused: boolean
): boolean
	return inRound and held and phase == "Starting" and not paused
end

--- The end of a round at `t` seconds into RoundOver (plan 5.7): "hold" (the row stays), "call" (the winner call),
--- or "over" (the slate ROUND OVER strip).
function RoundHud.endBeat(t: number, hasWinner: boolean): string
	if t < RoundHud.WINNER_AT then
		return "hold"
	elseif hasWinner and t < RoundHud.WINNER_AT + RoundHud.WINNER_LIFE then
		return "call"
	end
	return "over"
end

--- How long a feed line must have been up before a newer one may push it out: its length at reading speed.
function RoundHud.readTime(text: string): number
	return #text / RoundHud.READ_RATE
end

export type Callout = { victims: { number }, until_: number }

--- The knockout callout (plan 5.10) when a batch credits you with `victims` (seats) at `now`. One callout per batch;
--- a second credited batch while one is up turns it into the count form for all so far and starts its life again.
--- Returns the new callout (nil when it cannot show) and the seats whose lines go to your feed instead: all of
--- them when it cannot show, the one it was naming when it turns to the count form, none otherwise.
function RoundHud.calloutTake(
	current: Callout?,
	victims: { number },
	now: number,
	canShow: boolean
): (Callout?, { number })
	if #victims == 0 then
		return current, {}
	end
	if not canShow then
		return current, table.clone(victims)
	end
	local live = current ~= nil and now < current.until_
	if live then
		local was = (current :: Callout).victims
		local all = table.clone(was)
		for _, v in victims do
			table.insert(all, v)
		end
		local toFeed = if #was == 1 then { was[1] } else {}
		-- the new victims are in the count form: their names go to the feed too
		for _, v in victims do
			table.insert(toFeed, v)
		end
		return { victims = all, until_ = now + RoundHud.CALLOUT_LIFE }, toFeed
	end
	local toFeed = if #victims > 1 then table.clone(victims) else {}
	return { victims = table.clone(victims), until_ = now + RoundHud.CALLOUT_LIFE }, toFeed
end

--- The callout's words: "KO NAME" for one, "KO xN" for several.
function RoundHud.calloutWords(count: number, name: string?): string
	if count > 1 or not name then
		return `KO x{count}`
	end
	return `KO {name}`
end

return RoundHud
