# HUD area 1: the round's information (design plan, second attempt, 2026-12-07, for the owner's review)

Nothing is built. This replaces `design/hud-round-info-plan.md`, which the reviewer failed because it was cut from the
failed whole-HUD plan and edited rather than written new. This document and its check (`design/hud/area1_check.py`)
were started from blank files. They take nothing from the failed texts and scripts.

## 1. The ask, and what this area covers

You chose "One area at a time" after four whole-HUD plans failed. Your answers so far hold here:
- "yes drop kit colours": no kit or fighter colours in the HUD's own pieces;
- "names on four buttons": a later area's.

This area is what a player sees about the round itself:
1. the top strip;
2. the fighters' row;
3. the knockout feed;
4. the small signs (this area builds the sign system later areas will add to);
5. the countdown and TUSSLE!;
6. the end of a round.

## 2. Everything you have said about these pieces, oldest first

From the old code's records (before 12-04) and your mock (`design/style/hud_page/hud.src.html`):

- **11-17, announcements** (old `Ui/Callouts`): "an announcement must be seen without covering the fight". It stands
  right under the top strip, and the middle of the screen stays clear. On how they move: "appears from the left, slowly
  goes right, then fades right" (later replaced, see 11-22 onward).
- **11-16, voice** (`Config/VoiceLines`): your rule is "voice lines for TWO things only, 'Ultimate ready!' and the
  last-players calls at 5, 4, 3 and 2 standing". The five recordings are your own, kept in the vault at
  `UI Research/voice/edited/`. They aren't uploaded yet, and each carries its length in seconds.
- **11-18, the row** (old `Ui/Roster`): "all players' Roblox profile pictures in a row across the top ... a border with
  the same colour as their class ... the player with the most kills should stand out ... when a player dies, a red X
  being drawn over their picture, then their box fading downward while the remaining players smoothly move toward the
  centre ... animations NEED to be smooth". Then: "the profiles are TOO small ... more visible".
- **11-18, frame styles** (`Config/RosterFrames`): "it will look all pretty ... there will be different styles". Players
  will one day choose a frame style for their picture.
- **11-18, the top strip** (old `HudController`), in order:
  - of a slanted ink plate with small capitals: "i HATE this style";
  - of a blue card beside a bare number: "i dont like the color blue here";
  - of the number apart from its words: "why is it separate like this ... just make it the same frame";
  - of a GET READY strip during a round's start: "remove that completely" (kept in `Core/HudLogic`).
- **11-20, the top strip:** "the top ui can probably just be white or black, like a non color".
- **11-22 to 11-26, your mock** (the picks written on it):
  - **Top strip (line 1304):** "One banner; the words and the number together ... the standing count shows only with
    Fighter row switched off. No round number (the seconds show as a clock, 0:08 ...)".
  - **The row (lines 1308, 1307, 628):** heads "in a ring", "the knockouts in a tab that is part of the ring", growing
    as fighters fall "never past the size they reach at 17"; at 5 the cards, "a quarter bigger and further apart", "no
    red, no glow, no beating".
  - **On a phone (line 1423):** "round head shots without the knockout count ... cards with counts come at 5 or fewer".
  - **Last players (line 1313):** "Under the fighters' row ... Deeper at 3 and 2. The number is part of the banner".
  - **Countdown (lines 1311, 1163-1175):** "A plain white number appears out of thin air in the middle of the screen, a
    bit over a third of its height ... then TUSSLE!"; TUSSLE! "PICKED A, white on red".
  - **Feed (lines 1317-1318):** names with KO between them, FELL in orange (#ffb46e), someone leaving in pale cyan
    (#9be8ee), newest on top, four rows.
  - **Small signs (line 1320):** "under the top row, in from the left and out to the right; they stack and never cover
    each other".
  - **Banners and signs** (the mock's motion page): "slam in from the left, hold, and slide out to the right. Fast:
    under a fifth of a second". This later word replaces the 11-17 drift.
  - **The arena (line 480):** "lean is good, make sure its centered".
  - **Everything moves (line 625):** "the dots drift on every plate ... a shine crosses only the IMPORTANT pieces ...
    crowns bob".
  - **Closing (line 627):** "nothing just vanishes".
- **12-06 and 12-07:** "Drop kit colours", then "yes drop kit colours" for the whole HUD.

Two of these pull against each other, and I won't choose quietly:
- **The lean.** On 11-18 you hated a slanted ink plate with small capitals; on 11-24 you picked the lean for the arena.
  That's Question 2.
- **The row's border.** The class-colour border of 11-18 is replaced by "drop kit colours". The frame-style plan stays,
  with one plain style today.

## 3. What the game sends, read in the code that runs, and what is missing

**What exists** (`RoundService`, the client can read all of it):
- The folder `ReplicatedStorage.HT_RoundState` with Phase (Intermission, Starting, Fighting, RoundOver), Round, Alive,
  Total, Winner (a name, "" for none), ShrinkActive, ShrinkSeq, and these clocks:
  - **CountdownEnd:** set between rounds, in Starting and in RoundOver, cleared while held;
  - **Paused:** the seconds left while an admin holds any of those three;
  - **FightEnd:** an admin's fight limit, never shown.
- On each body in the round, the tag `HT_Fighter`. On players, `HT_InRound`, `HT_Eliminated` (until the round ends)
  and `HT_AFK`. On a fighter held during Starting, `HT_RoundHold`.
- The remote `RingOut`: `(victimName, attackerName or nil, cause)`. Names are display names for players and bot names
  ("BOT Rook", "BOT Rook Junior", "BOT Old Rook", "BOT Rook 2"). Cause is "knocked", "fell" or "left".

**What the code does that the HUD must cope with:**

1. **Knockouts land in batches.** Outs settle every 0.5 s, so the standing count can jump (7 to 4, 3 to 1).
2. **The last knockout and the round's end come in the same frame.**
3. **"left" means more than leaving the game.** It also covers a reset or a death outside the arena with no hitter
   (`Round.cause`).
4. **The intermission can stand at its last second.** While the map is swapped or bots are built, it is pushed back one
   second at a time (`RoundService` around line 484).
5. **An admin can hold Starting or RoundOver,** as well as the intermission.
6. **An admin can add fighters mid-round** (`AdminSpawn`).
7. **In Studio a test bot (`TestBot1`) can be in the round.** It has no BOT name and no look.
8. **The Fighter row switch (`roster`) is saved for every player, but no panel shows it** today (`Ui/InterimHud`
   dropped it).

**What is missing, and has to be added (section 9):**
- **Knockouts per fighter.** `RewardService` counts them and doesn't publish them. The crown also needs the time each
  count was reached: `RosterLogic.leader` breaks ties by it.
- **Who RingOut is about.** Display names aren't unique, and the row must know which piece to cross out. The feed's
  pictures on a phone need the fighter too.

## 4. The look of this area

**Plates.** The interim controls' plates (an `ink.800` face with a 2-unit `line.300` outline), with no colour on the
top strip ("white or black, like a non color"). Whether they lean is Question 2. If they lean, Roblox can't skew a frame,
so each leaning plate is a 9-slice picture of a parallelogram, made in Blender (the Blender MCP renders the flat shape
to a PNG with alpha) and stretched to size, with its contents centred ("make sure its centered").

**Motion** ("everything moves"):
- banners and signs slam in from the left and slide out to the right, under a fifth of a second each way;
- the crown bobs slowly, 2 units over 2 s;
- a shine (a moving light gradient) crosses the top strip and the signs once every 11 to 17 s, each on its own clock;
- the mock's drifting dots need its printed pattern, which isn't in the game. That pattern is art, made in Blender,
  and waits on your word on the plates (Question 2);
- under Reduced Motion every piece is still, and no state is told apart by motion alone (section 6).

**Colour.** Each colour has one meaning in this area:

| Colour | Meaning |
|---|---|
| Ivory `ivory.50` | text, and the countdown's numbers |
| Red `danger.600` (and the tokens of the same value: `stop.400`, `class.Beast`, `meter.red`) | a fighter knocked out (the drawn X), ARENA CLOSING |
| Orange `#ffb46e` | FELL in the feed (the mock's word colour, not a kit colour) |
| Pale cyan `#9be8ee` | someone gone without a hitter (the mock's colour for leaving) |
| Stone `stone.300` | NO WINNER, and a grey-out |
| Ink and `line.300` | faces and edges |

Yellow isn't used here, since nothing in this area is "on". TUSSLE!'s red block shadow is your 11-25 pick, on lettering
only. **What marks YOU:** your own piece in the row and your own feed lines carry a small ivory "YOU" tab. No outline
thickness carries a meaning, so nothing collides with the interim panels, where an ivory outline means "picked".

**Pictures.** Players' head shots and the bots' portraits (`Ui/BotPortrait`) are pictures of the fighters. They show as
they are, a bot's shirt included (Question 6).

**Text roles** (`Tokens.type`). Roles starting `numeral`, `display` or `poster` keep their size whatever the player's
text setting; the rest grow up to 1.5x (`TypeRoles`). Every width below was measured in the role's real font, read from
Roblox's own font files:

| Piece | Role (face) | Larger-text setting |
|---|---|---|
| Top strip words and clock | `poster.label` 23 (Oswald Bold) | fixed |
| Knockout numbers on the row | `numeral.m` at the floor, 15 (Oswald Bold) | fixed |
| Names on the cards and in the feed | `label` 15 (Oswald Bold) | grows; measured at 1.5x |
| Small signs | `poster.label` 23 | fixed |
| Countdown numbers and TUSSLE! | `display.xl`'s face (Oswald Bold), sized to the screen as below | fixed |

## 5. Where everything stands (from `area1_check.py`)

The check takes its states from the game's signals:
- the phase and its clocks;
- whether a countdown runs or is held;
- whether the player is fighting, knocked out, AFK, waiting or in practice;
- how many stand (25, 18, 17, 10, 9, 6, 5, 3, 2);
- the row switch;
- whether Roblox's player list shows.

It checks six screens:
- a 667 x 375 phone;
- an 844 x 390 phone with a notch;
- a 1024 x 768 touch tablet;
- 1280 x 720 and 1920 x 1080 computers;
- a short 1280 x 600 window.

Every piece is in its biggest state: the leader 15 % larger with its crown, the "deeper" signs 15 % larger, the cards
with the longest names, and names at 1.5x text where they grow. Other areas' places are kept free by rule, not copied
from any design:
- your character's box (35 to 65 % across, 35 to 80 % down);
- on touch screens, the thumbstick quarter and the bottom-right corner below the top band;
- on a computer, the bottom fifth (moves and the interim speed bar) and the interim strip where it really stands (left
  edge, top at 36 % of the height);
- Roblox's top bar, its chat window and its player list.

The result is 1,656 states and 0 failures (`design/hud/area1_check.txt`).

**Phone, 667 x 375 (px):**

| Piece | x | y | Notes |
|---|---|---|---|
| Top strip | 312 to 505 | 11 to 47 | in Roblox's top bar, beside its buttons |
| The row, 6 to 25 standing | 236 to 581 | 10 to 48 | ten heads of 28 px, the leader's 15 % bigger, the crown overlapping its head |
| The row, 5 or fewer | 280 to 537 | 4 to 54 | heads of 36 px with their knockouts on the ring |
| Feed | 562 to 659 | 66 to 93 | one line |
| Small signs | from the strip's right edge | 66 to 107 | the one row under the top bar, one at a time |
| Countdown number | 290 to 377 | 147 to 286 | 37 % of the height |
| TUSSLE! | 241 to 426 | 130 to 185 | size 47, the most the room beside the moves area allows |

**Computer, 1280 x 720 (units; 1920 x 1080 is the same plan at 1422 x 800 units):**

| Piece | x | y | Notes |
|---|---|---|---|
| Top strip | 536 to 744 | 66 to 105 | just under Roblox's top bar |
| The row, 25 standing | 416 to 1272 | 66 to 117 | heads of 29 |
| The row, 17 or fewer | 416 to 1272 | 66 to 126 | heads of 36 (the mock's rule: 0.84 of the spacing, never past its size at 17) |
| The row, 5 or fewer | 416 to 1272 | 66 to 129 | cards of 163 |
| Feed | 938 to 1272 | 126 to 266 | four lines, under the row's right end |
| Small signs | 534 to 746, centred | under the row | as many slots as fit above your character's box: two at 1280 x 720, one on the short window |
| Countdown number | 564 to 716 | 256 to 522 | |
| TUSSLE! | 390 to 890 | 280 to 440 | size 140 |

The row stands right of Roblox's chat window (x 8 to 408), so it is off centre on a computer. Your mock drew it centred.
Roblox lets a game move its chat window (`TextChatService`'s chat window settings), which would let the row centre:
Question 1.

**Stated exceptions:** the countdown number and TUSSLE! stand in your character's box, and on a phone the number crosses
the thumbstick quarter. Both show only while the fighters are held, or in TUSSLE!'s case for its first moment.

## 6. The pieces

### 6.1 The top strip

**Purpose.** The round's state in one banner: the words and the number together, in `poster.label` ivory on a plain ink
plate. It sits in Roblox's top bar on a phone and just under it on a computer. `Core/HudLogic.strip` decides what it
says, with the changes listed below.

**What it shows, and how:**
- **Counting down to a round:** "NEXT ROUND 0:12", the seconds written as a clock (your mock). HudLogic writes a bare
  number today; it changes.
- **The intermission at its last second while the server pushes it back:** "NEXT ROUND" with no clock, until Starting.
  It never stands on "0:01". This is a new HudLogic rule: under a second left, the clock goes.
- **Nothing counting down** (too few ready players): nothing, as HudLogic does.
- **An admin's hold, in any phase:** "PAUSED" in stone lettering on the same plate. Not shown as a sign, since the
  strip is what a held round is about.
- **Starting:** nothing ("remove that completely").
- **The fight, with the row switched off:** "18 / 25 STANDING" (your mock's order). At 2, "FINAL TWO"; at 1, "LAST
  ONE".
- **The round's end:** "ROUND OVER" from 1.2 s into RoundOver (section 6.6), and from 2.7 s the winner's line.
  - A player wins: "KAIRO WINS", the name cut to fit with "...".
  - A bot wins: "OLD GRANITE WINS" with a small ivory "BOT" tab before the name.
  - No winner: "NO WINNER" in stone.

  The winner's line is my own addition; your mock showed only ROUND OVER. Question 7.

**Moving.** A new word slams in from the left and the old one slides out right; the clock's digits change in place.

**Needs.** The clock, the push-back rule, PAUSED, the winner line and its spec, all in `HudLogic`.

**Judging it.** Two players' strips show the same seconds. A held round says PAUSED. The end reads ROUND OVER, then
the winner.

### 6.2 The fighters' row

**Purpose.** Your 11-18 ask: everyone still in the round, visible, the leader standing out, a knockout drawn as a red X
before the box sinks away and the rest close up, all of it smooth. Everyone sees it while a round is fought: fighters,
the knocked-out and lobby players.

**Pieces.**
- **A player's piece** is their Roblox head shot.
- **A bot's** is its portrait from `Ui/BotPortrait`.
- **A body with no picture** (a portrait not yet made, or the Studio test bot) is a grey head-and-shoulders silhouette,
  a flat picture made in Blender.

Every piece sits in a plain ink ring: the frame style "Plain", which replaces "Poster" in `Config/RosterFrames`, with no
class colour. The style list stays for the choosable frames you planned.

**Sizes, by your mock and your "TOO small":**
- **Computer:** your mock's rule. Each head is 0.84 of the spacing, the spacing growing as fighters fall, never past
  its size at 17. At 1280 x 720 that is 29 units with 25 standing and 36 units at 17 or fewer.
- **Computer, at 5 or fewer:** cards of up to 163 units: the head, the short name and the knockouts. As the count
  reaches 5 the row pops once and settles bigger and further apart.
- **Phone:** heads of 28 px, as your mock's phone row drew them, inside the top bar. With more than ten standing it
  shows nine and a "+N" piece (Question 3).
- **Phone, at 5 or fewer:** the heads grow to 36 px and their knockouts appear on the ring, which is your mock's "cards
  with counts" at a phone's size.

**The knockout tab.** As your mock has it, the count sits in a tab that is part of the ring, at the ring's foot, in
`numeral.m` at the floor. On a phone it shows only at 5 or fewer.

**States, each told apart without motion:**

| State | How it looks |
|---|---|
| In the round | the picture in its ink ring |
| Yours | the same, with the ivory "YOU" tab on the ring's foot beside the count |
| Leader | 15 % larger, with an ivory crown overlapping the ring's top. The crown also bobs. Nobody wears it before the first knockout; a tie goes to whoever reached the count first |
| Knocked out | two red strokes drawn corner to corner over the picture in 0.15 s, the picture greyed, then the piece sinks and fades in 0.3 s while the rest move together on a spring (`RosterLogic.spring`). Under Reduced Motion the X and grey hold 0.6 s, then it's gone |
| Out with no hitter (fell, reset, or left) | the picture greyed with a small pale-cyan bar across its foot instead of an X, then it sinks the same way |
| Added mid-round | it pops in at the row's right end and the rest make room on the spring |

**The round's end.** The row stays 1.2 s into RoundOver, so the last knockout's X is seen. Then it slides up out of the
screen and fades ("nothing just vanishes"), and ROUND OVER takes its place.

**Which nine on a phone** (my proposal, Question 3): you, the leader, then the fighters nearest your character (or your
camera when you are out), chosen again whenever someone is knocked out. Leaving the nine, a piece slides away and the
"+N" counts it.

**Needs.**
- The knockout counts and times (section 9).
- The RingOut identities, so the right piece is crossed out. Until they exist, the piece is matched by name within
  0.6 s, as the old row did. With two players of the same display name that can cross the wrong one.

**Judging it.**
- In a round with bots, knock them out one by one: each gets its X, sinks, and the row closes smoothly.
- The crown follows the leader. At 5 the row pops once.
- At the end the last X is seen before the row leaves.

### 6.3 The knockout feed

**Purpose.** Who knocked out whom, newest on top (your mock), each line leaving after 6 s by sinking and fading.

**Computer:** four lines under the row's right end, names in `label` with no plates:
- **A knock:** "KAIRO KO OLD ROOK": the names ivory, KO ivory and heavier. A bot's name is its short form (`Rook`,
  `Rook Jr.`, `Old Rook`, `Rook 2`, from a new rule `Core/BotNames.short`, checked against every look) with the small
  ivory BOT tab before it, so no one thinks they beat a person.
- **A fall:** "OLD ROOK FELL", FELL in the mock's orange.
- **Out with no hitter** (cause "left"): "ZED LEFT" in pale cyan, as your mock drew a leaving. Because "left" also
  covers resets and deaths, the word is Question 5.
- **Your lines** carry the YOU tab.

**Phone:** one line. Two names, at the largest text setting, need more room than the top band has beside the shared row.
So the line is the two fighters' 24 px pictures with KO between them, a bot's picture marked with the BOT tab. A fall is
one picture with an orange falling-arrow icon (a flat icon made in Blender); a leaving is one picture with the pale-cyan
bar. This changes your mock's names: Question 4.

**Batches.** Several outs arriving together are all written, newest on top. On a phone's single line they show one after
another, 1.2 s each.

**Needs.** The KO wording in `HudLogic.feedLine`, and `Core/BotNames.short`, with specs.

**Judging it.** Every knockout shows with who did it. A fall and a leaving look different from a knock and from each
other.

### 6.4 The small signs

**Purpose.** Short signs under the top bar: in from the left, held, out to the right. Later areas add their own; this
area sets how they share the space.
- **Computer:** they stack in slots under the row, as many as fit above your character's box.
- **Phone:** one at a time in the row under the top bar.
- **When several wait:** last players first, then the later areas' (ULTIMATE READY, the tutorial, area signs and
  toasts), then ARENA CLOSING.

**This area's signs:**
- **The last players:** "5 LEFT", "4 LEFT", "3 LEFT" and "FINAL 2", the number part of the banner, ivory on an ink
  plate. "Deeper at 3 and 2" (your mock) is drawn as a plate 15 % larger with heavier lettering, never a darker face.
  - **Your voice:** each holds on screen until your own recorded line for that count has finished (`VoiceLines`: 1.52,
    1.2, 1.16, 1.51 s).
  - **Skipped counts:** when outs land in a batch and the count skips (7 to 4), only the count it lands on is shown and
    spoken.
- **ARENA CLOSING:** red plate, ivory "!" and lettering, for when `ShrinkActive` turns on. The live round never shrinks
  today, so it stays dormant.

**Needs.** The sign queue and its order as a rule with a spec.

**Judging it.** Knocking bots out shows 5, 4, 3 LEFT and FINAL 2 once each, or the count a batch lands on. On a phone, a
second sign waits.

### 6.5 The countdown and TUSSLE!

**Purpose.** Your drawing: a plain white number out of thin air in the middle of the screen, 37 % of the screen's height,
one at a time. Each settles, then swells and is gone. Then TUSSLE!, white with a red block shadow, its letters slamming
in one after another, the word tilted 4 degrees.

**Timing.**
- **The numbers:** 3, 2 and 1, one a second up to CountdownEnd (`HudLogic.countBeat`; a number first seen late is
  skipped, `countLate`). Each lands over 0.12 s, holds, and swells 20 % as it fades in its last 0.25 s.
- **TUSSLE!:** shows the moment Phase turns Fighting, when the server lets go of the hold, so it never says go before
  you can move. Each letter lands 45 ms after the last; the word holds 0.8 s, then slides out to the right.
- **A held Starting:** the number on screen stays, greyed to stone, until the hold ends.

**Size.**
- **Computer:** TUSSLE! at size 140.
- **Phone:** the most the room beside the moves area allows (47 on a 667 x 375 phone).

**Who sees it.** The fighters only. Everyone else sees the row arrive as the fight starts.

**Over a bright map.** The numbers and TUSSLE! carry a 3-unit ink text outline, so they read on snow.

**Sound.** No sound in this area: the UI sound plan is waiting for your answers.

**Judging it.** On two clients the numbers land together, and TUSSLE! appears exactly as movement comes back.

### 6.6 The end of a round

| Time into RoundOver | What happens |
|---|---|
| 0 to 1.2 s | the row stays, so the final knockout's X is seen |
| 1.2 s | the row slides up and away, and ROUND OVER slams in |
| 2.7 s | the winner's line replaces it until the phase ends |

The later areas (payout, quests) will add their pieces from 2.7 s on, in the slots and the shared row.

## 7. What stays as it is

- The interim controls, except one addition: the Fighter row switch goes back into their settings panel. Today the
  saved setting can't be changed, so the row-off states would never be seen.
- The admin panel and spicycaik's pieces.
- Roblox's chat, unless you choose otherwise (Question 1).
- Cutscenes hide the HUD and give it back. If the HUD hides Roblox's player list (Question 8), it sets the list again
  after any cutscene ends, since the ultimate's cutscene restores Roblox's UI as it found it.

## 8. Studio time

1. **No Studio:**
   - the pieces and their rules with specs: `HudLogic`'s changes, `BotNames.short`, the sign queue, the phone's nine,
     and the row's end timing;
   - the server's additions with specs;
   - the art in Blender: the silhouette, the crown, the BOT tab's frame, the falling-arrow icon, and the leaning plate if
     you keep the lean;
   - `area1_check.py` re-run after any size changes.
2. **Your voice lines.** Your rule lets me upload finished sounds, so I upload the five recordings as part of this build
   unless you say otherwise (Question 9).
3. **Studio, one visit of about 30 minutes:**
   - measure Roblox's top bar (`GuiService.TopbarInset`), its chat window and its player list, and re-run the check if
     they differ;
   - a round with 24 bots at 667 x 375, 844 x 390 and 1920 x 1080, capturing every state above;
   - a second player, for the knocked-out and lobby views;
   - the row's frame cost.

   Then the window closes, and you get the shots and the area to try.

## 9. What the server needs

- **Knockout counts.** `HT_KOs` and `HT_KOsAt` on each fighter's body, set by `RewardService` when it credits a
  ring-out, and cleared at Starting.
- **Who RingOut is about.** RingOut gains two arguments: the victim's and the attacker's player UserId, or nil for a bot.
  Bots' names are unique in a round (`Core/BotLooks.deal`), so a name with no UserId is a bot.

## 10. Questions for you

1. **The row on a computer:** right of Roblox's chat window and off centre, or move the chat window (Roblox allows it)
   so the row stands centred as your mock drew it?
2. **The lean:** on 11-18 you hated a slanted ink plate with small capitals; on 11-24 you picked the arena lean. Keep the
   lean (a leaning plate drawn in Blender, contents centred), or flat plates like the interim controls?
3. **The phone row past ten:** nine (you, the leader, the nearest) and "+N", or "18 / 25 STANDING" until ten are left?
4. **The phone feed:** pictures with KO between them, or names as your mock has them? Names don't fit at the largest
   text setting.
5. **A knockout with no hitter** is also a reset or a death, not only someone leaving. Write it "LEFT", as your mock
   had for leaving, or "OUT"?
6. **Bot portraits:** shown as they are, shirts included?
7. **The winner's line** after ROUND OVER: "KAIRO WINS" / "NO WINNER". Your mock had only ROUND OVER. Add it?
8. **Roblox's player list on a computer:** hidden while a round runs, so it doesn't cover the feed? It comes back
   between rounds.
9. **Your five voice lines:** upload them with this build (your rule allows sound uploads), or wait?
10. **The cards at 5 standing,** as your mock's code and two captions say (one caption says 8)?

## 11. How to judge the area (your acceptance check)

Play a round with bots, on a computer and on a phone if you can.

1. Between rounds the next round's seconds show as a clock, the same on every screen. The start has only the countdown.
2. TUSSLE! slams in the moment you can move.
3. The row shows everyone, big enough to read, with the crown on the leader. Each knockout is a red X, the box sinks,
   and the row closes up smoothly. At 5 it pops once.
4. 5, 4, 3 LEFT and FINAL 2 show and speak in your voice, once each.
5. The feed tells you who knocked out whom; a fall and a leaving look different.
6. At the end you see the last X, then ROUND OVER, then the winner.
7. Nothing covers your character in the middle, Roblox's buttons, or its chat.

## 12. Unsure, and not checked

- **Roblox's own UI:** its sizes are taken from notes until Studio measures them.
- **Readability in daylight:** whether 28 px heads read on a phone on the snowy map.
- **Names at the largest text setting:** cut on the computer's cards and feed. Every name is measured and cut at run
  time, so nothing overflows.
- **The ultimate's mark:** how the ultimate's area will mark a fighter in the row is left to it. The row reserves no
  lift for it.
