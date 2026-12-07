# The fight HUD, area 1: the round's information (design plan, 2026-12-07, for the owner's review, nothing built)

## 0. Where this comes from

Four whole-HUD plans failed review. On 2026-12-07 you chose "One area at a time". This is the first area: what a player
sees about the round itself. Your two answers so far hold for every area:
- "yes drop kit colours": no kit or fighter colours anywhere in the HUD;
- "names on four buttons": on a phone, the skills, the ultimate and lock-on are named.

**What is in this area:**
1. the top strip;
2. the fighters' row;
3. the knockout feed;
4. the small signs, the system the other areas' signs will also use;
5. the countdown and TUSSLE!;
6. the round's end (ROUND OVER and the winner).

**What isn't,** each left for its own area:
- your moves and the touch buttons;
- the ultimate;
- the clash;
- spectating;
- the payout;
- daily quests;
- the tutorial;
- CONTROLS;
- name tags and lock-on over the fighters;
- the round change (S6);
- the full-screen big-hit flash. Your mock's "yes, add it" (line 1322) was never built: today's hit flash is a white
  outline on the target for 0.12 s (`CombatController`). That belongs to the effects area.

**How it was made, after the lessons from the four failures:**
- **The facts come from the code that runs,** quoted with where they were read (section 1).
- **Every printed word is the word the code sends,** or a short form this plan defines and checks.
- **The layout is checked in every state the game's own signals can put a player in.** The check,
  `design/hud/round_info_check.py`, takes the states from `HT_RoundState` and the player's attributes, not from a list I
  made up. It reserves the exact places the later areas need: the phone's touch buttons, the strip, the computer's
  chips and speed bar, and Roblox's top-bar buttons, chat window and player list. It runs on six devices: two phones,
  a tablet, two computer windows and a short one, each in its real units. Result: 720 states, 0 failures (full output in
  `design/hud/round_info_check.txt`).
- **Every state below differs by more than motion,** so all of them still read with Reduced Motion on.

## 1. What the code sends, and where it was read

**`RoundService`** publishes a folder, `ReplicatedStorage.HT_RoundState`, with attributes:
- **Phase:** Intermission, Starting, Fighting or RoundOver.
- **Alive** and **Total:** how many are still standing and how many started.
- **CountdownEnd:** the server time a countdown ends, set only between rounds and during Starting.
- **Paused:** the seconds left while an admin holds the countdown. CountdownEnd is then not set.
- **FightEnd:** an admin's time limit for a fight. The HUD never shows it.
- **Winner:** the winner's name, or "" for no winner, or nothing during a round.

It also sends:
- a remote in that folder, **`RingOut`**, fired to everyone with `(victimName, attackerName or nil, cause)`. The cause
  is "knocked", "fell" or "left".
- on each body still in the round, the tag **`HT_Fighter`**;
- on players, **`HT_InRound`** (fighting), **`HT_Eliminated`** (knocked out and sent to the lobby, cleared when the
  round ends) and **`HT_AFK`**;
- on a fighter held still during Starting, **`HT_RoundHold`**.

**Names** (`RoundService.nameOf`):
- A player's name is their Roblox display name, up to 20 characters.
- A bot's is its own name from `Config/BotLooks`: "BOT %s", "BOT %s Junior" or "BOT Old %s" for the eight looks
  (Rook, Spike, Dock, Granite, Hush, Cloud, Ace, Champ), and numbered past 24 ("BOT Rook 2").

**Timing** (`design/game.json`): Starting lasts 4 s and RoundOver 6 s. A round ends the moment one fighter is left, and
ends with no winner once no real player is left (`EndWhenOnlyBots`).

**Knockouts.** `RewardService` counts each fighter's ring-outs but doesn't publish them (section 8).

**`Core/HudLogic`** (written for the old HUD, kept):
- **`strip`:**
  - hidden while nothing counts down (no CountdownEnd, which covers too few players and an admin's pause);
  - "NEXT ROUND" and the seconds between rounds;
  - hidden during Starting, your word on 11-18, "remove that completely";
  - "STANDING" with the count and the total during a fight;
  - "FINAL TWO" at 2 and "LAST ONE" at 1;
  - "ROUND OVER".
- **`countBeat` and `countLate`:** 3, 2, 1 and TUSSLE! from server time, with a number first seen late skipped.
- **`feedLine`:** "X knocked out Y", "Y fell", "Y left".

**`Core/RosterLogic`:**
- `fit` and `slot`: the row's tile sizes and places;
- `leader`: the crown goes to the most ring-outs, at least one; a tie goes to whoever reached the number first, by a
  time each fighter carries;
- `spring`: a critically damped motion that never overshoots.

**Your words on these pieces before 12-04:**
- **The row, 11-18** (kept in the old `Ui/Roster`): "all players' Roblox profile pictures in a row across the top ...
  the player with the most kills should stand out ... when a player dies, a red X being drawn over their picture, then
  their box fading downward while the remaining players smoothly move toward the centre ... animations NEED to be
  smooth". The class-colour border you asked for then is dropped by your newer word.
- **Announcements, 11-17** (the old `Ui/Callouts`): "an announcement must be seen without covering the fight". It
  stands right under the top strip, and the middle of the screen stays clear. Your mock later changed how they come and
  go: "slam in from the left, hold, and slide out to the right. Fast: under a fifth of a second". The later word is used.

**Your mock,** line numbers in `design/style/hud_page/hud.src.html`:

| Line | Piece | What it says |
|---|---|---|
| 1304 | Top strip | "One banner; the words and the number together. In a fight the fighters' row takes its place; the standing count shows only with Fighter row switched off. No round number (the seconds show as a clock, 0:08, so they never read as one), no blue" |
| 1307, 1308, 628 | Fighters' row | "Above 5 each fighter is a round head shot in a ring ... the knockouts in a tab that is part of the ring. As fighters fall the rest slide together and grow (never past the size they reach at 17), and at 5 they stretch into the cards"; the last 5 "a quarter bigger and further apart, and the row pops in once ... no red, no glow, no beating" |
| 1423 | Phone row | "The row beside Roblox's buttons, as round head shots without the knockout count (it would be under 12 px; cards with counts come at 5 or fewer)" |
| 1313 | Last players | "Under the fighters' row ... Deeper at 3 and 2. The number is part of the banner" |
| 1311, 1163-1175 | Countdown | "A plain white number appears out of thin air in the middle of the screen, a bit over a third of its height, one at a time, then swells and is gone; then TUSSLE! big across the middle ... its letters slamming in one after another and settling, a little tilted"; TUSSLE! "PICKED A, white on red" |
| 1318 | Feed | "A knockout, a fall, someone leaving"; drawn as names with KO between them, newest on top, four rows at most |
| 1320 | Small signs | "Small, under the top row, in from the left and out to the right; they stack and never cover each other" |

## 2. The look in this area

**Plates.** The interim controls' plates: a flat face (`ink.800`) with a 2-unit lighter outline (`line.300`), leaning
forward like a fighting game's bars in the arena. Each plate's content stays centred, your word on the lean (mock line
480): "make sure its centered".

**Text.** In the display roles of `Tokens.type` (`display.xl`, `display.l` and the rest). Display text doesn't follow
Roblox's larger-text setting (`TypeRoles`: "not numerals or display calls"), so this area keeps its size at every text
setting. Nothing is under the floor, 15 units (13.8 px on a phone).

**Colours.** Every colour in this area means one thing:

| Colour | Means here |
|---|---|
| Ivory `ivory.50` | text and outlines, and what is yours |
| Red `danger.600` | out: the cross over a knocked-out fighter; ARENA CLOSING |
| Stone `stone.300` | quiet: FELL, LEFT, NO WINNER |
| Ink (`ink.800` faces, `line.300` edges) | everything else |

TUSSLE!'s red block shadow is the one red decoration, your 11-25 pick, never on a control. Yellow (`coral.500`) isn't
used in this area: nothing here is "on". The red list counts every token with the same value (`danger.600`,
`stop.400`, `class.Beast`, `meter.red`), and the build searches for all of them.

**Pictures.** Players' Roblox head shots and the bots' portraits (`Ui/BotPortrait`) show as they are. A bot's portrait
has its shirt's colour. That is part of the picture, not a colour meaning: your "Drop kit colours" was about the HUD's own
colours. If you want bot portraits greyed out, that is Question 4.

## 3. The layout (from `round_info_check.py`)

**Phone, 667 x 375 px** (the large phone is the same, anchored to its safe area):
- **Top bar:** the row and the top strip stand in Roblox's top bar, beside Roblox's buttons, in its free part. At run
  time the free part is `GuiService.TopbarInset`; the check takes 58 px tall with the buttons over the left 150 px.
- **The feed** is under the top bar at the right.
- **The shared row** is the one row under the top bar. The small signs use it; later the payout, the spectate panel and
  the tutorial will too, taking turns. The check keeps 300 px of it for the spectate panel.

**Computer:**
- **Top bar:** the row and the strip stand inside the top bar. That bar is 58 px, which is only 43 of the HUD's units at
  1920 x 1080, so every piece in it is checked against its height at each scale.
- **The feed** is under the top bar at the right. Roblox's player list is hidden while a round runs (Question 3).
- **The small signs** stack in three slots under the top bar, at the centre.

| Piece | Phone 667 x 375 (px) | Computer 1280 x 720 (units) |
|---|---|---|
| Fighters' row, 6 to 25 standing | up to 10 pieces of 30, heads 24, x 258 to 558, y 14 to 44 | up to 25 heads of 26 with a corner plate, 767 wide, centred in the top bar's free part, y 13 to 45 |
| Fighters' row, 5 or fewer | heads 32 with a knockout tab under each, x 282 to 534, y 1 to 57 | cards (head, short name, knockouts), each up to 175 wide, y 11 to 47 |
| Top strip | about 200 wide, centred in the top bar's free part, y 16 to 48 | about 210 wide, centred, y 15 to 49 |
| Feed | one line, x 565 to 659, y 66 to 90 | four lines, about 300 wide at the right edge, y 66 to 160 |
| Small signs | the shared row, from the strip's right edge, y 66 to 98 | three slots of about 180 x 33, centred, from y 66, 8 apart |
| Countdown number | centred, 87 x 139 (37 % of the height), y 147 to 286 | centred, 166 x 266 |
| TUSSLE! | 194 x 66, centred, y 135 to 201 | 440 x 130, centred |

**Two stated exceptions,** both shown only while the fighters are held still by the round:
- the countdown number and TUSSLE! may stand in your character's box (35 to 65 % across, 35 to 80 % down);
- on a phone the countdown number may cross the top of the thumbstick quarter, which is idle while you are held.

## 4. The pieces

### 4.1 The top strip

**What is wrong now.** It isn't drawn: between rounds nobody can see when the next one starts.

**What it is.** One banner: a leaning ink plate with ivory lettering in a large display role, the words and the number
together (mock line 1304). It stands in the top bar's free part. `HudLogic.strip` decides when it shows and what it
says. The one change: the seconds are written as a clock, "0:08", where HudLogic writes "8", because your mock says "so
they never read as one".

**When it shows, and how each state looks.**
- **Between rounds, counting down:** "NEXT ROUND 0:12". The seconds come from the server's CountdownEnd, so every
  screen shows the same number.
- **Between rounds, nothing counting down** (too few players, or an admin's pause): nothing. That is HudLogic's rule,
  and it avoids standing on "NEXT ROUND 0:00".
- **During Starting:** nothing. Your 11-18 word: the countdown is that moment.
- **During a fight, with the Fighter row switched on:** nothing; the row is there instead.
- **During a fight, with the row switched off:**
  - "18 / 25 STANDING", in the mock's order (HudLogic's title is STANDING with the count and total);
  - at 2 standing, "FINAL TWO", in a plate with a 3-unit ivory outline instead of the usual 2-unit `line.300`, so it
    differs by its edge, not only its words;
  - at 1, "LAST ONE", for the instant before the round ends.
- **The round's end:** "ROUND OVER" slams in and holds 1.5 s, then the winner's line takes its place.
  - **A winner:** "[name] WINS", the name in ivory. A player's display name is cut to fit if it must. A bot's is its
    short form in capitals ("OLD GRANITE WINS"), with a small ivory BOT tag before it.
  - **No winner** (the server's Winner is ""): "NO WINNER" in stone, on the same plate.

**Motion.**
- Each change slams in from the left and slides out to the right, under a fifth of a second each way.
- The seconds change in place, with no motion.
- Under Reduced Motion every change is instant.

**Needs.** The clock format, a winner line, and FINAL TWO's edge in `HudLogic`, each with a spec.

**How to judge it.**
- Two clients show the same seconds.
- An admin's pause shows nothing.
- A round's end reads ROUND OVER, then the winner, or NO WINNER after a round that ended with only bots.

### 4.2 The fighters' row

**What is wrong now.** It doesn't exist. Nobody can see who is still in the round, and the bot portraits made on 12-03
have nowhere to show.

**What it is.** Everyone still in the round (`HT_Fighter`), shown to everyone while it is fought: fighters, the knocked
out and the lobby alike.
- **Players** show their Roblox head shot.
- **Bots** show their own portrait (`Ui/BotPortrait`: the bot's head and its look, drawn once).
- **A portrait that can't be made** (the head hasn't arrived) shows the plain grey head-and-shoulders silhouette the old
  row used.

Places and sizes come from `RosterLogic.fit` and `slot`, every move from `RosterLogic.spring`, and the crown from
`RosterLogic.leader`.

**Sizes.**
- **Computer, 6 to 25 standing:** round heads of 26 units with a 2-unit `line.300` ring. Each fighter's knockouts are on
  a small ink plate over the head's lower-right corner, as your old row had them, in ivory numerals at the floor.
  - With fewer fighters the heads slide together and grow, never past their size at 17 (mock 1308).
  - They stay inside the top bar at every scale.
- **Computer, 5 or fewer:** cards of up to 175 units, each with:
  - the head;
  - the short name: a player's display name cut to fit, a bot's short form ("Rook", "Rook Jr.", "Old Rook", "Rook 2")
    with a small BOT tag;
  - the knockouts.

  As the row reaches 5 it pops in once and settles a quarter bigger (mock 628, "no red, no glow, no beating"). On a
  narrow tablet the cards are 168 wide, and the longest bot name ("Old Granite") may be cut.
- **Phone, 6 to 25 standing:** heads of 24 px, 30 apart, with no knockout count (it would be under the floor; mock
  1423). Up to nine heads show; with more standing, the row shows nine and a tenth piece of the same size, "+N", with
  the count of the rest (Question 2).
- **Phone, 5 or fewer:** the heads grow to 32 px, each with its knockouts in a tab under it, popping in once. This is
  the mock's "cards with counts come at 5 or fewer" at a phone's size. There is no room for names.

**Which nine on a phone** (my proposal, Question 2): always the leader and you if you are in, then the fighters nearest
your character (or your camera when you are out), re-chosen when someone is knocked out and otherwise every 3 s. A
fighter who leaves the nine slides out and the "+N" grows. Their place is taken on the same spring.

**States, and how each looks.** Each differs by more than motion:
- **In the round:** the head in its ring.
- **Yours:** the head in a 3-unit ivory ring instead of the 2-unit `line.300` one.
- **Leader:** an ivory crown overlapping the head's top edge, and the piece 15 % bigger. It stays still; the old row's
  bobbing would read only as motion. Nobody wears it before the first knockout. A tie goes to whoever got there first,
  which needs the time each fighter reached their count (section 8).
- **Knocked out:** two red strokes are drawn corner to corner over the head and the head goes grey. Then the piece sinks
  and fades in 0.3 s, and the others close the gap (your 11-18 words). Under Reduced Motion the red cross and grey head
  show for 0.6 s, then the piece is gone.
- **Left the game:** the head goes grey without the cross, then fades. Grey with no cross is the "left" look.
- **Portrait missing:** the grey silhouette in the same ring. It never shows a cross unless knocked out.

**Room for later areas.** The ultimate's area will need to mark a fighter a finisher is open on. That will be shown on
the ring itself (yellow, "ready"), not by lifting the piece: a lifted piece wouldn't fit in the top bar at 1920 x 1080.

**Needs.** `HT_KOs` and the time it was reached (section 8).

**Unsure.** Whether 24 px heads read on a phone in daylight on the snowy map. The Studio visit shows it first.

**How to judge it.**
- In a round with bots, every fighter is there.
- The crown sits on the leader.
- Knock bots out one at a time with the admin panel: each is crossed out, goes grey, sinks, and the rest close the gap
  smoothly.
- At 5 the row grows once.
- A bot removed by an admin goes grey without a cross.

### 4.3 The knockout feed

**What is wrong now.** `RingOut` is fired to every client, and nothing listens.

**What it is.** One line per knockout under the top bar at the right, the newest on top, each leaving after 6 s
(sinking and fading; under Reduced Motion, gone).

**Computer:** four lines in the mock's words, with no plates (line 1318). HudLogic's "knocked out" becomes the mock's
"KO".
- **A knock:** "KAIRO KO OLD ROOK": the names in ivory and KO in ivory bold. A bot's name is its short form with a small
  ivory BOT tag before it, so nobody thinks they beat a person.
- **A fall:** "OLD ROOK FELL": the name in ivory and FELL in stone.
- **Someone leaving:** "ZED LEFT": the whole line in stone.

  So FELL and LEFT differ by more than their word.

**Phone:** one line. Two names don't fit beside the shared row: two bot names need 282 px, which would leave the shared
row too narrow for the spectate panel. So my proposal (Question 1) is the two fighters' 20 px head pictures with KO
between them, about 94 px:
- a bot's picture carries a tiny BOT mark;
- a fall is one picture with a small falling-arrow icon;
- someone leaving is one grey picture.

**Yours.** A line where you are the attacker or the victim gets an ivory outline round its lettering, or round your
picture on a phone.

**Needs.** The KO wording in `HudLogic.feedLine` with its spec. The BOT tag and the short bot names come from one new
rule, `Core/BotNames.short`, with a spec covering every look and form.

**How to judge it.** Every ring-out shows with who did it. FELL and LEFT look different, yours is outlined, and the
longest names stay inside the column.

### 4.4 The small signs

**What they are.** Short signs under the top bar that slam in from the left, hold, and slide out to the right (mock 1320
and the later wording). They are the system every area's signs use. This area adds its own and the order they all take.

**Where.**
- **Computer:** up to three stack in their slots and never cover each other.
- **Phone:** they take turns in the shared row, one at a time, because the top band is too short for more.

**The order, when several wait** (later areas add theirs where marked):
1. the last players;
2. ULTIMATE READY (the ultimate's area);
3. the tutorial (its area);
4. area signs and toasts (their areas);
5. ARENA CLOSING (dormant: the live round never shrinks the arena).

**This area's signs, and how each looks.**
- **The last players:** "5 LEFT", "4 LEFT", "3 LEFT" and "FINAL 2", each holding 1.8 s. An ink plate with ivory
  lettering, the number part of the word (mock 1313). "Deeper at 3 and 2" is drawn as a plate 15 % bigger with a 3-unit
  ivory outline, so it differs by size and edge, not by a darker face (the interim build found `ink.950` beside
  `ink.900` doesn't read).
- **ARENA CLOSING:** a red plate with an ivory "!" and ivory lettering. It is kept so the round's shrink can use it.

**How to judge it.**
- Knock bots out one at a time: 5, 4, 3 LEFT and FINAL 2 each show once.
- On a phone, a sign that arrives while another shows waits its turn.

### 4.5 The countdown and TUSSLE!

**What is wrong now.** It isn't drawn: the fighters stand held through Starting with nothing on screen.

**What it is.** As you drew it (mock 1311, 1163-1175).
- During Starting, a plain white number (`ivory.50`) appears out of thin air in the middle of the screen, 37 % of the
  screen's height ("a bit over a third"): 139 px on the small phone, 266 units on a computer.
- It settles, then swells and is gone, one number at a time.
- Then TUSSLE!, white with its red block shadow, each letter slamming in 45 ms after the last and settling, the word a
  little tilted.
- On a phone it is 194 x 66 px, so it stays clear of the touch buttons, which come back as the fight starts.
- No frame, lines, pills or confetti.

**Timing.** Starting is 4 s, and the fight begins at CountdownEnd.
- The first second is left to the round change (a later area).
- 3, 2 and 1 come a second apart (`countBeat`), and a number first seen late is skipped (`countLate`).
- TUSSLE! shows the moment the phase turns Fighting, when the server lets go of the hold. It never says go before you
  can move.

**Who sees it.** Only the fighters, who are held. Others see the row appear as the fight begins.

**Reduced Motion.** Each number and TUSSLE! appear and leave without moving.

**Sound.** None in this area: the UI sound plan, still waiting for your answers, will give these their sounds.

**How to judge it.** On two clients the numbers land together, and TUSSLE! appears exactly as movement comes back.

### 4.6 The round's end

The first 1.5 s of RoundOver are "ROUND OVER", then the winner's line until the phase ends (4.1). Later areas will put
the payout and a quest toast into those 6 s, in the shared row or the sign slots, so this area leaves them free.

## 5. What must be preserved

- The interim controls, the admin panel and spicycaik's pieces, untouched.
- The places the later areas need, reserved in the check.
- Roblox's own chat.
- Cutscenes hiding the fighters' HUD and giving it back. The new pieces are ordinary ScreenGuis, so that keeps working.

## 6. Studio time

1. **No Studio:**
   - the pieces and their controller, on `HudLogic` and `RosterLogic`, with the new rules and their specs: the clock,
     the winner line, the KO wording, `BotNames.short`, the phone's nine, and the sign queue's order;
   - `HT_KOs` with its time (section 8), with specs;
   - `round_info_check.py` re-run after any change of size.
2. **Studio, one visit of about 30 minutes:**
   - measure `GuiService.TopbarInset`, the chat window and the player list on a phone emulator and a computer, and
     re-run the check if they differ;
   - play a round with 24 bots at 667 x 375, 844 x 390 and 1920 x 1080, and capture every state in section 4;
   - with a second player, the knocked-out and lobby views;
   - the frame cost of the row in a full round, shown and hidden.

   Then the window is closed, and you get the shots and the area to try.

## 7. How to judge it (your acceptance check)

Play a round with bots, on a computer, and on a phone if you can.

1. Between rounds the strip shows the next round's seconds as a clock. During the start there is no strip, only the
   countdown.
2. The numbers count down in the middle, and TUSSLE! slams in the moment you can move.
3. The row shows everyone still in, with the crown on the leader and your own ring brighter. As fighters are knocked
   out, each is crossed out, sinks, and the rest close the gap smoothly. At 5 the row grows once.
4. 5, 4, 3 LEFT and FINAL 2 each show once, under the top bar.
5. Every knockout shows in the feed with who did it, and FELL and LEFT look different.
6. At the end, ROUND OVER, then the winner, or NO WINNER.
7. Nothing covers your character in the middle of the screen, and nothing overlaps Roblox's own buttons or chat.

## 8. What the server needs

**Knockouts, published.** RewardService already counts each fighter's ring-outs. It would set two attributes on each
fighter's body:
- `HT_KOs`, the count;
- `HT_KOsAt`, the server time that count was reached.

Both are cleared at Starting, so everyone (a late joiner, a spectator) sees the same counts and the same crown.

## 9. Questions for you

1. **The phone's feed:** the two fighters' small pictures with KO between them (my proposal), or the names as your mock
   has them? Names need 282 px on a small phone, which would leave too little room in the shared row for the spectate
   panel a later area needs.
2. **The phone's row past nine:** nine heads (the leader, you, and the nearest) and a "+N", or "18 / 25 STANDING"
   until nine are left?
3. **Roblox's player list on a computer:** hidden while a round runs, so the feed has the top right? It comes back
   between rounds.
4. **Bot portraits in the row:** as they are, with their shirts, or greyed toward the HUD's colours? My suggestion: as
   they are. They are pictures, and the shirts are how bots are told apart.
5. **The cards' step:** at 5 standing, as your mock's code and two of its captions say (one caption says 8)?

## 10. What I'm unsure of, and couldn't check

- **Roblox's own UI** (top bar, chat window, player list) is taken from notes and general knowledge until the Studio
  visit measures it.
- **Text widths** are estimates at 0.62 em a character. At run time every name is measured and cut, so the boxes only
  have to hold the short forms, which they do in the check.
- **Readability at a phone's size,** in daylight.
- **The tablet** shows the longest bot name cut on a card.
