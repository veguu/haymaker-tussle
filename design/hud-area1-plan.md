# HUD area 1, the round's information: design plan (third attempt, 2026-12-07; for the owner's review, nothing built)

Area 1 is everything that tells a player where the round stands: the top strip, the fighters' row, the knockout
feed, the small signs, the countdown and TUSSLE!, and the end of a round. Your moves, the ultimate, the clash, name
tags, spectating, the payout and the settings panel are other areas and are only reserved room here.

## 0. How this version was made, and what it rests on

The first two attempts at this area failed independent review. This one was written from four sources and nothing
else: your words (quoted with their dates below, the later word winning where two disagree), the code as it is on
`combat-study` today (each fact names its file), the HUD mock you reviewed (`design/style/hud_page/hud.src.html`,
quoted by line), and a new layout proof, `design/hud/area1_check.py`, whose output is `design/hud/area1_check.txt`.
Neither failed file was open while this was written, and the second attempt's file was deleted before this one was
written in its place. I had read both earlier today, so some ideas may echo them; where this plan agrees with them
it is because a source says so, and every source is named.

Where this plan says **(mine)**, it is my invention or my reading, not something you said or the mock showed. Those
are the places to push back.

The layout proof is the backbone. It does not use hand-picked scenes. It builds every situation the game can put a
player in from what the server publishes, and checks every piece at its biggest against everything around it on six
screens. Section 4 says how, and what it found.

## 1. What is on screen now, and how to tell

Since the old UI was removed on 12-04, **no round information shows at all.** Play a round in Studio and you will
see the interim controls (the tool strip on the left, the speed bar at the bottom) and nothing else: no countdown,
no TUSSLE!, no count of who is standing, no knockout feed, no winner. A player cannot tell a round is about to start
or who won it.

The rules for most of it still exist but nothing calls them. `src/shared/Core/HudLogic.luau` has `strip` (the top
strip's words), `countBeat` and `countLate` (the 3, 2, 1, TUSSLE! beats from server time) and `feedLine`.
`src/shared/Core/RosterLogic.luau` has `fit`, `slot`, `leader` (who wears the crown) and `spring` (the smooth
slide). A search of `src/client` finds no controller that uses either. The saved setting `roster` still exists
(`Core/PlayerSettings.luau` line 12, `MenuController` line 18), but the interim panel left it out
(`Ui/InterimHud.luau` line 83: "the roster it hid is gone").

## 2. Your words this area rests on

These are every word of yours I found about these pieces, oldest first. A later word replaces an earlier one about
the same thing; I say where.

**The top strip.** 11-18, of a slanted ink plate with small capitals: "i HATE this style", and "why is it separate
like this ... just make it the same frame" (the words and the number were on separate plates). 11-18, of the GET
READY strip during the round's start: "remove that completely". 11-20: "the top ui can probably just be white or
black, like a non color". "There are no rounds": no round number anywhere. The mock (line 1304, which you reviewed)
follows all of these: "One banner; the words and the number together. In a fight the fighters' row takes its place;
the standing count shows only with Fighter row switched off. No round number (the seconds show as a clock, 0:08, so
they never read as one)".

**The arena's style.** 11-24, picking A of three arena styles: "lean is good, make sure its centered" (mock lines 480 to 482:
every plate leans forward about 13 degrees on the fight screens).

**The fighters' row.** 11-18: "all players' Roblox profile pictures ... the player with the most kills should stand
out ... red X being drawn ... animations NEED to be smooth", and then "the profiles are TOO small ... more
visible". 11-24, the last five: "when theres 5 ppl left, i kinda want the ui at the top to popout somehow"; the red
glow and heartbeat I tried were turned down the same day: "is overdoing it, its not like they're in danger or
anything" (mock lines 628 and 1109 to 1111). 11-24, "everything moves" (mock line 624, which includes "crowns bob").

**The feed.** 11-18, of the old feed (attacker in coin yellow, verbs coloured, your name in cyan): "i HATE this
style", "not cartoony / vibrant enough", "make the current one simpler". The mock's feed (line 1317) is lettering
only, no plates, top right, newest on top, four rows at most.

**The countdown and TUSSLE!.** 11-18: "remove the lines", no confetti, "less effects compared to the tussle, but
make each number unique", "MORE aggressive ... not ... a tea party". 11-20: random colours for the numbers. Both
replaced on 11-24: "just make it so its number on ur screen, a white number ... it should be frameless", then "i was
the 3 2 1 countdown to king popout of thin air, and it shuld take up the screen"; 700 px was "THAT big", and the
mock settled on 400 px of 1080, "a bit over a third" (mock lines 1163 to 1169). TUSSLE!: 11-18 "POPOUT ... the anims
are slow"; 11-25, picking its colour: "I like the white on red" (mock line 1173).

**The small signs.** 11-19, of the area signs: "you dont need text animations ... say TRAINING AREA / LOBBY AREA ...
make the popup quick". The mock's small-signs line (1320): "Toast, area signs, ARENA CLOSING, SPECTATING. Small,
under the top row, in from the left and out to the right; they stack and never cover each other." The mock's
last-player signs (lines 1312 to 1313) are in your kit colour, "deeper at 3 and 2".

**Voice.** 11-16 (`Config/VoiceLines.luau` lines 4 to 6): voice lines for two things only, "Ultimate ready!" and the
last-player calls at 5, 4, 3 and 2; the five recordings are your own voice.

**Your answers today (12-07).** Kit colours are dropped for the whole game UI ("yes drop kit colours"), and phones
name four buttons. For this area: a white edge marks your picture in the row and the leader wears a yellow crown;
the feed keeps the mock's word colours (a fall in orange #ffb46e, a leaving in pale cyan #9be8ee); Roblox's chat
window moves to the lower left so the row can stand centred; on a phone the feed shows two small head pictures with
KO between them, a bot's picture marked BOT.

What "drop kit colours" means here: no colour that stands for a kit or a fighter. The mock coloured every card,
ring, feed name and last-player sign by fighter; all of those take the interim colours instead (`Ui/InterimHud.luau`'s
tone table: yellow for "on", ivory for text, stone for quiet, red for out). Your picks keep three colours that are
not kit colours: the yellow crown, the orange fall and the cyan leaving.

## 3. What the game publishes, and its awkward edges

All of this was read from the server code, not from comments.

`ReplicatedStorage.HT_RoundState` carries the attributes `Phase` (Intermission, Starting, Fighting, RoundOver),
`Round`, `Alive`, `Total`, `CountdownEnd` (server time; set in Intermission, Starting and RoundOver, cleared while
an admin holds the clock), `Paused`, `FightEnd`, `Winner` (a name, or "" for no winner, nil during a round),
`ShrinkActive` and `ShrinkSeq`. A RemoteEvent inside it, `RingOut`, is fired to everyone with the victim's name, the
credited attacker's name or nil, and a cause: "knocked", "fell" or "left" (`RoundService.luau` line 341). "left"
also covers resets and deaths, not only players who quit. Each player has `HT_InRound`, `HT_Eliminated`, `HT_AFK`
and `HT_TrainingFree`; bots have `HT_Eliminated`.

Names come from the server's `nameOf`: a player's DisplayName, or a bot's name, "BOT Granite", "BOT Granite Junior",
"BOT Old Granite", numbered past 24 bots ("BOT Old Granite 2"). An admin can fill up to 50 bots (`MaxBots`), so a
round can hold 51 fighters. `StartingSeconds` is 4 and `RoundOverSeconds` is 6. `EndWhenOnlyBots` is on.

The edges a design has to survive, each seen in the code:

- **Outs come in batches.** The server settles knockouts about half a second after the first, so the standing count
  can jump from 6 to 4, or from 4 to 2, without passing the numbers between.
- **The last knockout and RoundOver arrive in the same frame.** The count never rests at 1 during a fight: by the
  time it is 1 the round is over. So "LAST ONE" (on the mock's strip) would never be seen.
- **The fighter tag goes first.** `finishRound` removes the `HT_Fighter` tag from every body before the phase
  changes, so the client cannot use the tag to know who fought once RoundOver begins.
- **The intermission can stretch.** During a map swap or a bot build the countdown is pushed back one second at a
  time (`RoundService.luau` about line 484), so "0:01" can show more than once.
- **Admins.** AdminStart (the countdown jumps forward), AdminStop (straight from Fighting to Intermission, with no
  RoundOver), AdminPause (sets `Paused` in any phase, including Fighting, where it is 0, and clears `CountdownEnd`),
  AdminSpawn (bots added mid-round, so `Alive` and `Total` go up; they are not tallied for rewards).
- **Starting can end the round at once** (Starting straight to RoundOver) if the fighters leave.
- **No knockout counts are published.** `RewardService` counts ring-outs per fighter (`tally.ringOuts`, line 62) but
  never shares them, so the row's knockout tab and the crown have nothing to read yet.
- **`RingOut` breaks a project rule.** `AGENTS.md` says every remote is declared in `src/shared/Net.luau`; this one is
  made by `RoundService` itself (line 688).
- **A stale preview service.** `HudPreviewService` (Studio only) still says the round service "doesn't exist yet"
  and writes the same `HT_RoundState`. If it runs next to the real `RoundService` in Studio the two will fight over
  the same attributes. It has to be checked, and probably retired, before the Studio visit.

## 4. The layout, and how it was proven

The proof (`design/hud/area1_check.py`) works like this.

**Situations.** Every combination of: the phase, split where the screen differs (Intermission; Starting; the first
moment of the fight, while TUSSLE! shows; the rest of the fight; the first 1.2 seconds of RoundOver, while the row
still shows; the rest of RoundOver); the clock (counting, held by an admin, none); you (fighting, knocked out, AFK,
waiting in the lobby, practising); how many stand (51, 25, 18, 17, 10, 9, 6, 5, 3, 2, 1, so every switch-over is
crossed); the Fighter row switch (on, off); and Roblox's player list (open or closed, computers only). That is 702
situations on each touch screen and 1,404 on each computer.

**Screens.** A small phone (667 x 375), a phone with a notch (844 x 390, 47 px cut each side and 21 px under), a
touch tablet (1024 x 768), computers at 1280 x 720 and 1920 x 1080, and a short window (1280 x 600). Touch screens
are measured in pixels at the interim HUD's smallest scale (0.92); computers in design units (the interim HUD's
scale, `min(w/1280, h/720)` held between 0.92 and 1.35).

**Words.** Every string a piece prints, measured with the advance widths in Roblox's own Oswald Bold file at the
role's size, in upper case where the role draws upper case, and at one and a half times for roles that follow
Roblox's larger-text setting. The strings are the real ones: all 72 short bot names (8 looks, three forms each,
numbered 2 and 3), "NEXT ROUND 0:15", "PAUSED", "51 / 51 STANDING", "FINAL TWO", the longest winner line, the eight
sign words, and the AFK sentences.

**What is kept clear.** Roblox's top-bar buttons (the left 150 px of the 58 px bar on touch, 200 on a computer); the
interim tool strip where its code puts it (48 x 160 units, its middle at 36 % of the height below the top bar, 12
from the left); the moves area, reserved for a later area in every phase (on touch: right of 65 % of the width and
below 35 % of the height; on a computer: the bottom fifth of the right half) and the interim speed bar; on a
computer the chat window, moved to the lower left (400 x 200 px, 8 from the edges), and the player list when open
(200 px wide at the top right).

**What is checked.** For every piece at its biggest moment (pops counted at their overshoot, the leader 15 % bigger):
it keeps 8 away from every other piece and every kept-clear place; it stays out of the character box (the middle
30 % of the width, from 35 % to 80 % of the height) except the countdown and TUSSLE!, which show while the fighters
are held still; it stays out of the thumbstick quarter on touch (left 45 %, bottom 45 %) except the countdown; it
stays on the safe area (inside a notch); and on touch the row and the strip stay inside Roblox's top bar.

**Result: 0 faults on all six screens.** It took six rounds of fixing to get there, and each fix became a rule in this
plan: the last-five heads on a phone carry their knockout count as a badge on the picture's corner (a tab hanging
below made the row 4 px deeper than the top bar); the feed holds its lines until TUSSLE! is gone; the strip waits
for the row to leave at a round's end; the computer's feed drops under the signs where they would meet; the moves
area is reserved in every phase (my earlier assumption that it hides at a round's end was not in the code); and a
second AFK sentence of my own was too long for a small phone and was shortened.

The proof also measured the last-five cards (section 5.2): at normal text every one of the 72 bot names fits whole
on every computer screen; at the largest text setting only 30 fit at 1280 x 720 with the player list open.

What the proof cannot see: how anything looks or moves, players' own display names (up to 20 characters, longer than
any bot name), gamepad, and real phones. It works with rectangles; the Studio visit (section 8) checks the real
thing.

## 5. The pieces

### 5.1 The top strip

**Now:** nothing. `HudLogic.strip` already decides the words but nothing draws them.

**What it is.** One leaning plate, centred, the words and the number in the same plate (your 11-18 "same frame"),
ink black with ivory lettering (your 11-20 "white or black, like a non color"), leaning like every arena plate
(11-24). The words are in the poster face (Oswald Bold, 23 units, upper case); the number is part of the same line.
On a computer it stands just under Roblox's top bar, centred (at 1280 x 720 about 274 units wide, from x 503 to
777, y 66 to 107). On a touch screen it stands inside Roblox's top bar, centred in the part right of Roblox's buttons
(on the small phone x 282 to 535, y 10 to 48), because a phone has no height to spare.

**What it says, phase by phase.**
- Intermission, counting: "NEXT ROUND 0:08", the seconds as a clock so they never read as a round number (mock line
  1304). The code says "NEXT ROUND" with a bare number today; the build changes it to the clock form. Hidden when
  nothing is counting (too few players ready), as the code already does.
- Intermission or Starting with the clock held by an admin: "PAUSED" **(mine)**. Without it a held countdown just
  freezes and looks broken.
- Starting: hidden, by your 11-18 "remove that completely". The countdown is the round's start.
- The fight, with the Fighter row on: hidden; the row takes its place (mock line 1304).
- The fight, with the Fighter row off: "18 / 25 STANDING", and "FINAL TWO" at 2 (the mock's words). "LAST ONE"
  is dropped: section 3 shows the count never rests at 1 during a fight.
- The round's end: after the row has had its 1.2 seconds (5.6), "GRANITE WINS" (a bot's name without its "BOT",
  which shows as a small tab) or "<DisplayName> WINS", or "ROUND OVER" when `Winner` is "" (no winner, or only bots
  left) **(the winner line is mine; the mock only showed ROUND OVER)**.

**Motion.** It arrives the mock's way (one spring: a little past, then settles) and leaves the way your 11-24 rule
says everything leaves (mock line 627): sinks a little, shrinks a little and fades in under a fifth of a second. A
change of words swaps the lettering inside the plate without the plate leaving. Reduced Motion (Roblox's
`GuiService.ReducedMotionEnabled`, already used by `AdminController`): it appears and goes without moving.

**Preserved:** the `HudLogic.strip` rules and their tests (only the clock form, PAUSED, the winner line and dropping
LAST ONE change, each with a test).

**Unsure:** whether the winner line should name the winner at all (question 3).

**Acceptance:** in Studio, count down from 0:15 and watch the clock form; hold it with AdminPause and see PAUSED;
switch the row off mid-fight and see the count; finish a round with a winner and with none.

### 5.2 The fighters' row

**Now:** nothing. `RosterLogic` has the sizes, the crown and the slide, unused.

**What it is.** Everyone in the round, as their Roblox head shot, in one row centred at the top (your 11-18 "all
players' Roblox profile pictures", and today's "row centred", which is why Roblox's chat window moves to the lower
left). It shows for everyone while a round is fought, fighters and lobby alike, as long as the Fighter row switch is
on, and stays 1.2 seconds into RoundOver.

**Above five standing,** each fighter is a round head shot in a ring; their knockouts sit in a small tab that is part
of the ring's foot (mock line 1308). The ring is ink with a thin stone edge **(mine: the mock's rings were in each
fighter's colour, now dropped)**; yours has the white edge (your pick today). The tab shows the number in ivory on
ink, and is hidden at 0 knockouts **(mine, to keep 25 rings quiet at the start)**.

On a computer the row spans at most 767 units (the mock's 1150 of 1920). The heads grow as fighters fall and stop
growing at 17 (mock line 1308: "never past the size they reach at 17"): 36-unit heads, 43 apart. At 25 they are 26
units; at 31 or more they are 21 units and the row shows 31 of them with a "+N" piece at the end for the rest
**(the 31 cut is mine, to keep heads at 20 units or more)**. At 1280 x 720 the row stands from x 256 to 1024, y 66 to
114, with the crown and the tab inside that.

On a touch screen the row sits inside Roblox's top bar, right of its buttons, as the mock's phone page did (line
1423): heads of 28 px, without the knockout tab (the mock: "it would be under 12 px"), at most nine heads and a "+N"
piece **(nine is what fits: on the small phone the row runs from x 236 to 581, y 9 to 49)**.

**Who is shown when not everyone fits (mine):** the order is stable, the order fighters entered the round, so
nobody's picture jumps around. When there is not room for all, the row keeps you, the leader, and then the most
knockouts, still in entry order, and "+N" counts the rest.

**The crown.** The leader is whoever has the most knockouts, at least one, ties going to whoever got there first
(`RosterLogic.leader`, which needs `HT_KOs` and `HT_KOsAt`, section 7). The leader's picture is 15 % bigger and wears
a yellow crown above it (your pick today; the interim "on" yellow, `coral.500` #FFD23F, where the mock had
#FFCF00). The crown bobs gently (mock line 624,
"crowns bob"; the mock's bob, lines 268 to 269, lifts it 2 units and tips it 7 degrees and back over 2.2 seconds). When the lead changes, the crown lifts off one
head and drops onto the other on the same spring as everything else.

**Someone is knocked out.** When a `RingOut` names a fighter, a red cross is drawn over their picture stroke by
stroke (your 11-18 "red X being drawn"; about 0.1 s a stroke), the picture turns grey, holds about half a second, then
sinks away, and the others slide together and grow on `RosterLogic.spring`, each from where it was (mock lines 1113
to 1122: 0.38 s, or 0.46 s with a small overshoot when heads turn into cards). The timings are starting values
**(mine)**. A picture is only crossed when a `RingOut` names it; a fighter who disconnects (no event) just sinks
without a cross. Several outs in one batch cross together and slide once. Bots an admin adds mid-round slide in at
the end.

**The last five.** At 5 or fewer standing, the heads stretch into cards, a quarter bigger and further apart, and the
row pops in once (your 11-24 "popout somehow"; mock lines 1307 and 628). No red, no glow, no beating (your same-day
"is overdoing it"). A card is the head shot on the left and, beside it, the name on the top line and the knockouts
under it **(the two-line card is mine: the mock's one-line card had room for names like "Kairo", not "Old Granite
2")**. On a computer the cards may be wider than the heads' row, up to 1000 units, but never reach the player list:
at 1280 x 720 they are 182 units wide with the list closed and 152 with it open. At normal text every bot name fits
whole; a name too long (a long display name, or the largest text setting) shrinks to the text floor (15) and then
ends in "...". On a phone, cards with names do not fit beside Roblox's buttons (about 28 px of room per name), so the
last five on a phone are 36 px heads with the knockouts on a small badge over the picture's lower right corner
**(mine; the mock's phone page promised cards here, which the measurements rule out)**.

**What it needs:** each player's UserId for `Players:GetUserThumbnailAsync` head shots, fetched once per fighter per
round and cached; `HT_KOs` and `HT_KOsAt` on every fighter, players and bot models alike; and a bot picture. Bots
have no Roblox head shot. For now a bot shows a plain stone disc with "BOT" across it **(mine)**; real bot portraits
would be art, rendered from the bot models in Blender, and would get their own plan (question 4).

**Preserved:** `RosterLogic` and its tests; the `roster` saved setting, whose switch comes back to the interim panel
as "Fighter row".

**Unsure:** whether 21-unit heads at 51 fighters are big enough (your 11-18 "TOO small" was said of the old row). A
51-fighter round only happens when an admin fills bots, but it has to work.

**Acceptance:** with 25 fighters, the row centred and clear of chat; knock fighters out one at a time and in a batch
and watch each cross, grey, sink and slide; reach 5 and see the one pop into cards; the crown moves when the lead
changes; your own picture has the white edge.

### 5.3 The knockout feed

**Now:** nothing.

**What it is on a computer.** Top right, newest on top, four lines at most, lettering only with no plates (mock line
1317). A knockout reads "NOVA KO GRANITE": the names in ivory, KO in white; your own name in yellow **(mine: the mock
gave every name its fighter's colour, now dropped, and your name needs to stand out somehow)**. A bot's name carries a
small "BOT" tab before it instead of the word. A fall reads "GRANITE FELL", FELL in orange #ffb46e; a leaving reads
"GRANITE LEFT", LEFT in pale cyan #9be8ee (your pick today). Lines are in the label face, upper case, 15 units
(22.5 at the largest text setting). A line stays 6 seconds and leaves the common way **(6 s is mine)**.

It sits under Roblox's player list when that is open (at 1280 x 720, y 314 to 442), otherwise under the row. Where
the small signs' column would meet it (only on narrow computer windows at the largest text setting, as at 1280 x 720)
it starts under the last sign slot instead (y 232 to 360 there). At its widest, two of the longest bot names at the
largest text, it is 422 units wide.

**What it is on a phone (your pick today).** One line under Roblox's top bar at the right (the small phone: x 519 to
659, y 66 to 97): the attacker's head picture, "KO", the victim's head picture; a fall is one picture and FELL, a
leaving one picture and LEFT. A bot's picture is the stone disc marked BOT. The phone shows the newest line; when a
batch brings several at once, each shows for 0.8 seconds in turn and the last stays **(mine)**.

**When.** The feed is cleared when a round starts and holds any line until TUSSLE! is gone, so nothing of it covers
the start. It shows through the fight and the round's end, and clears when the next round starts.

**What it needs:** the `RingOut` event to carry the victim's and the attacker's UserIds (0 for a bot), so pictures do
not have to be found by name, and to be declared in `Net.luau` like every other remote.

**Unsure:** "LEFT" for someone who reset or died is not quite true (section 3). Your 11-18 words asked for a feed
"vibrant enough", and dropping kit colours makes it plainer than the mock (questions 5 and 6).

**Acceptance:** knock out, fall and reset in Studio and read each line on a computer and in the phone simulator;
batch three outs and watch them arrive in order.

### 5.4 The small signs

**Now:** nothing.

**What they are.** Short words on a small leaning plate, under the top row, in from the left and out to the right;
they stack and never cover each other (mock line 1320). On a computer they stand centred in up to three slots, 8
apart, down to 35 % of the height (at 1280 x 720: x 400 to 880, from just under the row). On a phone there is one
slot, right of the interim tool strip (x 63 to 504, y 66 to 109), one sign at a time, the next waiting its turn.

**Which signs.**
- **The last players: "5 LEFT", "4 LEFT", "3 LEFT", "FINAL 2"** (mock lines 1312 to 1313), each with your recorded voice line
  (`Config/VoiceLines`); a sign stays on screen until its line has finished (the config says so already). The plate
  is ink with ivory lettering. At 3 and 2 the mock made the sign "deeper" in your kit colour, which is gone; I propose
  turning it over, an ivory plate with ink lettering, so it reads as more urgent without a new colour **(mine)**.
  When outs are batched and the count skips, only the sign for the count reached shows (6 to 4 shows "4 LEFT" and
  plays "four-left"; it never replays the skipped ones). With the Fighter row off, the strip already says "FINAL
  TWO", so the "FINAL 2" sign does not show; its voice line still plays **(mine)**.
- **ARENA CLOSING** (the mock's words), when `ShrinkActive` turns on.
- **SPECTATING** (the mock's words) is reserved room here; it belongs to the spectating area and shows only once that
  is built.
- **TRAINING AREA and LOBBY AREA,** as you asked on 11-19, when you walk into each: quick, with no text animation.
- **The AFK toast:** the mock's sentence "AFK on. You'll sit out the next round.", and "AFK off. You'll fight next
  round." when switched off **(the second sentence is mine)**. It shows when you press the interim strip's AFK button.

**Timing.** A sign comes in fast and holds 2 seconds (or until its voice line ends) and leaves the common way
**(2 s is mine)**. None shows during TUSSLE!; one that comes due waits for it to go.

**Voice lines.** The four last-player recordings get uploaded in the build (the standing rule lets me upload finished
sounds for Haymaker without asking; they are your own recordings, cleaned on 11-16; the 11-16 comment in
`VoiceLines.luau` that says they wait for your word predates that rule). "ultimate-ready" stays unuploaded: with
`UltimateLineReplacesSound` on it would replace the ultimate's sound, which belongs to the ultimate's area.

**Acceptance:** run a round down from 6 with batched outs and listen and watch: each sign and line once, none wrongly
skipped, none overlapping; walk into the training area and the lobby; press AFK on and off.

### 5.5 The countdown and TUSSLE!

**Now:** nothing. `HudLogic.countBeat` already gives the beats from server time, so a player who joins mid-count sees
the right number.

**The countdown.** For the fighters only, during Starting. A plain white number, frameless, no lines, no effects,
appears out of thin air in the middle of the screen a touch too big, settles, then swells and is gone (your 11-24
words and mock lines 1167 to 1169). It is 37 % of the screen's height (the mock's 400 of 1080, "a bit over a third"): on the
small phone 139 px tall, at 1280 x 720 266 units. The three numbers move the same way; your 11-18 "make each number
unique" was replaced by the 11-24 "just a white number".

**TUSSLE!.** At the moment the fight starts: white letters on a hard red block shadow (your 11-25 pick), slamming in
one after another 0.045 s apart, each a touch too big, then settling, the word a little tilted (mock lines 1165 to 1166), then
leaving the common way. It shows for 1 second in all **(mine; `countBeat` takes this as `goSeconds` and no value is
set anywhere yet)**. Its letters are half the number's height, as the mock drew them: 133 units at 1280 x 720. On a
phone the word must stay left of the moves area, which limits its letters to 43 px on the small phone where the
mock's share would be 69 px (question 2).

**Who sees them:** the fighters, who are held still while they show, so both may cross the character box. Players
in the lobby see neither; the strip has told them the round is starting.

**Preserved:** `countBeat`, `countLate` and their tests.

**Acceptance:** start rounds on a computer and in the phone simulator, filmed at real speed from the player camera:
each number pops and swells away, TUSSLE! slams in letter by letter, nothing lingers.

### 5.6 The end of a round

The last knockout and RoundOver come in the same frame. For the first 1.2 seconds of RoundOver the row stays so the
last cross is seen; then the row leaves and the strip shows the winner line (5.1). The feed stays to the end of
RoundOver. At the next Intermission the strip turns to "NEXT ROUND 0:15" and the feed clears.

If an admin stops a fight (AdminStop goes straight to Intermission, with no RoundOver), the row and the feed leave at
once and the strip shows NEXT ROUND. If Starting goes straight to RoundOver, the countdown is dropped mid-beat and the
strip shows ROUND OVER.

### 5.7 The other edge states

- **An admin holds a fight** (`Paused` set during Fighting): nothing in this area changes **(mine)**.
- **A held intermission or start:** the strip says PAUSED; nothing else counts.
- **The countdown pushed back** at a map swap: the clock may show 0:01 more than once. That is the server's honest
  time; the strip just shows it.
- **AdminStart:** the clock jumps; the strip follows.
- **You are knocked out:** you see the same row, feed and signs as everyone; your picture is crossed like anyone's.
- **You are AFK or practising:** you see the row and the feed during a fight (they are the round's news), and the
  area signs as you move about.

## 6. The look, in one place

Plates come from the interim kit (`Ui/Look`), leaning on the fight screens. Colours come only from the interim tone
table: ink plates, ivory lettering, yellow (`coral.500`) for the crown and your own name in the feed, red
(`danger.600`) only for the out cross, stone for quiet edges and the bot disc. The two feed colours you picked
(#ffb46e and #9be8ee) are the only colours outside the table. Lettering: the poster face (Oswald Bold, 23, upper case)
for the strip and signs, the label face (15, upper case, growing with Roblox's larger-text setting up to one and a
half times) for names and the feed, the numeral face for counts, the display face for the countdown and TUSSLE!.
Oswald has no weight above Bold, so "heavier" can only ever mean bigger or turned over, never bolder. Motion: one
spring for arrivals, the common leaving (sink, shrink, fade, under a fifth of a second), the crown's bob, and nothing
moving at all under Reduced Motion.

## 7. What the server needs

1. `HT_KOs` (knockouts this round) and `HT_KOsAt` (when the fighter reached that number) on every fighter, players and
   bot models alike, reset when a round starts. A pure rule in `Core` with a spec decides the credit, the same credit
   `RewardService` already gives for coins.
2. `RingOut` declared in `Net.luau` and carrying the victim's and the attacker's UserIds (0 for bots) besides the
   names and the cause.
3. Nothing for "who fought" once RoundOver has removed the fighter tag: the client keeps its own roster from the start
   of the fight (noted so nobody adds a remote for it).

## 8. Building it, in order

1. **No Studio.** The server pieces of section 7, with specs.
2. **No Studio.** The `HudLogic` changes (clock form, PAUSED, winner line, LAST ONE dropped) and the rules for signs
   (the skip rule, waiting for TUSSLE!) and the feed queue, each in `Core` with a spec.
3. **No Studio.** The client: one controller for this area and its pieces under `Ui/`, reading only the published
   signals; the "Fighter row" switch back in the interim panel; Roblox's chat window moved to the lower left through
   `TextChatService`'s chat window settings (the property names checked against the current Roblox docs before they
   are written). Gate: `rojo build`, `lune run test`, `selene src`, `stylua --check`.
4. **No Studio.** Upload the four last-player voice lines and put their ids in `VoiceLines`.
5. **Studio, one visit.** Retire or silence `HudPreviewService` first; run `tools/sync_guard.py` and sync; then one
   play session with bots: a round from countdown to winner at 25, a batched knockout, the last five, a held clock,
   AdminStop, and the phone simulator at 667 x 375 and 844 x 390. Capture stills at every switch-over and real-speed
   film of the countdown, TUSSLE!, a knockout and the last-five pop. Close the window.
6. **Review.** Each piece goes to the piece reviewer, one at a time, with the captures, this plan and the mock, and
   only then to you.

## 9. What must be preserved

The interim controls exactly as they are (this area only keeps clear of them). `HudLogic`'s and `RosterLogic`'s
current tests (they can grow, not shrink). The settled dropping of kit colours. The lean. Your voice recordings as
recorded. The server deciding everything: the client only reads.

## 10. Questions for you

1. **Bot names.** On the winner line, in the cards and in the feed, a bot shows its name without "BOT" and with a
   small BOT tab instead. Is that right, or should the word stay part of the name?
2. **TUSSLE! on a phone** is limited to 43 px letters on the small phone by the moves buttons. Keep it small and clear
   of the buttons, or let it run full size (about 69 px) across them for its one second? It would not block a press.
3. **The winner line.** "GRANITE WINS" for the rest of the round's end, or just "ROUND OVER" as the mock had it?
4. **Bot pictures.** The stone disc marked BOT for now, or bot portraits rendered from the bot models in Blender (a
   separate art piece with its own plan)?
5. **"LEFT" for resets.** The server says "left" for quitting, resetting and dying alike. Keep LEFT for all, or a
   different word for those who did not quit (that needs the server to tell them apart)?
6. **The feed's colour.** With kit colours dropped the names are ivory, plainer than your 11-18 "vibrant enough". Is
   that acceptable, given the yellow on your own name and the orange and cyan words?

## 11. My suggestions

- Turn the last-player signs over at 3 and 2 instead of darkening them (5.4), since there is no kit colour to deepen
  and no bolder weight.
- Hide the knockout tab at 0, so the row reads calm at the start and the first knockout stands out.
- Keep the order fighters entered in the row, so pictures never jump; let the cross and the slide carry the news.
- Retire `HudPreviewService`: it predates the round service and will fight it in Studio.

## 12. How to judge it

In one Studio play session with bots, on a computer at 1280 x 720 and in the phone simulator at 667 x 375:

- Nothing in this area covers Roblox's buttons, the chat window (now lower left), the player list, the interim tool
  strip, the speed bar or the moves area, at any moment.
- The countdown is a third of the screen tall, white and frameless; TUSSLE! slams in white on red and is gone within a
  second; nothing else shows while it does.
- The row is centred, every fighter's head shot is there, yours has the white edge, the leader has the yellow crown,
  and each knockout is crossed, greyed, sunk and closed up smoothly.
- At five standing the row pops once into cards with whole names; no red, no glow.
- The feed tells knockouts, falls and leavings in the right colours, four lines on a computer, pictures on the phone.
- Each last-player sign shows once, in order, with your voice, even when outs are batched.
- The round's end shows the last cross, then the winner; the next intermission shows NEXT ROUND as a clock.
- Rerun `design/hud/area1_check.py` after any layout change: it must still print 0 faults.
