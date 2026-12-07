# The fight HUD: design plan, second version (2026-12-06, for the owner's review, nothing built)

The first version of this plan was failed by the independent reviewer and thrown away, not repaired. It failed as a
whole because it was written from the mock's summary and my own picture of a fight, without going board by board through
the mock or checking each claim against the code. It dropped about fifteen pieces you designed without saying so (the
clash bar, spectating, the last-players banners, the 0:08 countdown, the Fighter row switch, the lock-on marker, the
quest clipboard and more) and said things about the game the code contradicts (the tutorial is switched off, the payout's
words, bots have no kit). This version starts from a full inventory of the mock and of every live signal, places every
piece at the smallest phone window before describing it, and describes how every state looks.

## 1. What is wrong now, and how to tell

On 12-04 you had all the old UI removed ("delete ALL the ui currently in the game ... we're rebuilding it", pointing at the
mock). On 12-06 you asked for interim controls, and got the strip of KITS, SETTINGS and AFK, the kit and settings panels and
a speed bar. Nobody has rebuilt the fight's screens since. Start a round with bots in Studio and look: the only things on
screen are the strip, the speed bar and Roblox's own grey touch circles. Every one of these is sent by the server today and
drawn by nothing:

- the round's phase and countdown (`ReplicatedStorage.HT_RoundState`: Phase, Round, Alive, Total, CountdownEnd, Paused,
  Winner); the only reader left is the admin panel;
- who knocked out whom (the `RingOut` remote, fired to everyone with the victim, the attacker or nil, and "knocked",
  "fell" or "left");
- your Bloodlust toward each fighter (`BloodlustState`: a list of target, value 0 to 100 and seconds open), that your
  ultimate is earned (`HT_UltReady`), and that a finisher just opened (`UltimateWindow`). A new player can never find out
  that G exists;
- the clash contest you are in (`ClashStarted`, `HT_ClashScore`, `ClashEnded`); `ClashController` says in its header that
  the contest bar went with the old UI and "the new HUD brings its own". Clashes are switched on (`Clash.Enabled`), so
  today two players mash M1 with no bar, no seconds and no result;
- what a round paid you (`CoinsEarned`);
- that you are out and can watch (`HT_Eliminated`, the `HT_Fighter` tag; the rules in `Core/Spectate` survive, the
  SpectateController went);
- your lock-on target (`LockOnController` still selects; its header says the marker went with the old UI);
- your daily quests (`QuestState` arrives; the notice board's prompt opens nothing, because the NpcController went);
- the first-join tutorial (its screens went; see section 8 for why it is also switched off).

## 2. What it is based on

- **Your mock** (artifact S46N1hQY5WgjDMvTdzQrUk, source `design/style/hud_page/hud.src.html`), board by board: Fight,
  Pop-ups (its captions), Phone, Pieces and choices, Round change. Section 3 lists every piece on it. Your picks written on
  it are kept unless section 4 asks you otherwise.
- **The code** as it is on 12-06, read for every signal above, plus `Core/Payout`, `RewardService`, `QuestService`,
  `TutorialService`, `Core/Tutorial`, `Config/Abilities`, `Config/BotLooks`, `Core/PlayerSettings`, `Ui/HudMotion`,
  `Ui/InterimHud` and `UltimateController`.
- **The vault**: `05 UI and UX/HUD Design.md` (a zone map first, stackable pieces as slot rows, 0 overlaps at five
  window sizes), `Responsive UI for Phone Tablet Console and PC.md` (12 px text, 44 px taps, 8 px gaps; never use
  `TouchEnabled` to mean "phone"), `Onboarding and FTUE` and `Tutorial Step Design Patterns` (first action in 10 to 20
  seconds, one verb per step, 8 words or fewer, the server signals each step), `World-Space UI` and `Nametags and Overhead
  Bars` (tag cost and distance), and `56 Field Notes/Code-Built UI - Lay Out the Whole Screen at the Smallest Window
  First.md` (the interim HUD's six builds: everything placed together at the smallest window first, one meaning per colour,
  a state table with a look for every state, the pointer on a different channel from selection, nothing over your own
  character, every text slot written).
- **Nothing of my own invention is added without being marked.** Where the plan goes past the mock it says "my
  proposal" and asks.

## 3. The inventory: every piece on the mock and every live signal

Each line is kept, changed or dropped, with the reason. "Changed" lines are each a question in section 4.

| Piece (mock line) | Live data | Decision |
|---|---|---|
| Top strip: one banner, "NEXT ROUND 0:08" in purple, "LAST ONE", "ROUND OVER"; "18 / 25 STANDING" only with the row off | Phase, CountdownEnd, Paused, Alive, Total, Winner | Keep. Add "PAUSED 0:12" for the admin hold (new data since the mock) |
| Fighters' row: heads in a ring of their colour above 5, cards at 5 or fewer, the last 5 a quarter bigger with one pop; crown on the leader; your white edge; red cross and sink when out | `HT_Fighter`, Players, bot portraits | Keep. The size step is at **5** (the mock's code, its "all 25" caption and its phone caption say 5; one Pop-ups caption says 8): Question 1 |
| Knockout count on each piece | none published | Keep: needs one server attribute (section 9) |
| Last players: "5 LEFT" ... "FINAL 2" under the row in your colour, deeper at 3 and 2 | Alive | Keep |
| Countdown: white numbers from thin air, a bit over a third of the screen's height, then TUSSLE! white on red, letters slamming in | CountdownEnd, Phase | Keep |
| Small signs under the row, stacking: toast, TRAINING AREA, LOBBY AREA, ARENA CLOSING, SPECTATING | area, Spectate, ShrinkActive | Keep. ARENA CLOSING kept but dormant: the live game never sets ShrinkActive true (only the Studio HUD preview does) |
| Feed, top right: names in coloured lettering, no plates, "KO", "FELL", left; four rows at most | `RingOut` | Keep |
| Name tags over fighters; your lock-on target with a chevron, name and a bar shaded by their stagger | `LockOnController`, the target's `HT_Stagger` | Keep |
| Speed dial, bottom centre, with "STAGGER 12 · 1.7x" under it | the meter is gone (12-06); `HT_Stagger` remains | Changed: Question 2 |
| Q and R chips flanking the dial | the kit skills are Q and E since 12-06 | Keep, with today's keys |
| Punch (M1) and Jump (SPC) chips, bottom right | | Keep. Dash (Shift) and Block (F) got keys after the mock: Question 3 |
| ULTIMATE READY banner under the row, key printed in it | `HT_UltReady` | Keep |
| ULT READY badge over Jump and Punch; after a hit it says PRESS and a white line runs out with the window | `HT_UltReady`, `UltimateWindow`, `BloodlustState` | Keep, with two states the mock didn't have (several windows open; training) |
| Your class's name card, lower left, as you use the ultimate | `UltimateStarted` | Keep (it needs to be shown inside the cutscene's own screen, section 6.9) |
| Clash: "MASH M1!", a bar with you left and them right, the seconds between, above the dial; YOU WIN! | `ClashStarted`, `HT_ClashScore`, `ClashEnded` | Keep. Add YOU LOSE and TIE, which the mock named but didn't draw |
| Big-hit flash | already in the game, with its Hit flash setting | Keep as it is |
| CONTROLS chip on H and its see-through panel | | Keep, rows updated to today's keys |
| Spectate panel, bottom centre: MY VIEW / FIGHTER POV tabs, previous, who, next | `Core/Spectate`, `HT_Eliminated` | Keep |
| Round change S6 "rise and settle", clouds at three depths, about 0.8 s | the map-swap fade | Keep. Replaces the fade. Clouds from VFX Studio first (section 6.17) |
| Settings: the Fighter row switch | the saved `roster` id still exists | Keep: put the switch back in the interim settings panel |
| Reduced Motion switch | `HudMotion.reduced()` already follows Roblox's own Reduced Motion setting | Changed: Question 4 |
| Tutorial: one banner with the step and its count ("2 / 6"), a hint line, SKIP, CLICK NOW! | `Core/Tutorial` (steps and `advice`), `TutorialService` | Keep the look; the steps are rewritten (section 8); the tutorial is off today |
| Daily quests: your clipboard (board, clip, sheet), new lettering, tick boxes, CLAIM | `QuestState`, `QuestClaim`, the notice board | Keep |
| Payout | `CoinsEarned` | Not on the mock: my proposal (section 6.15) |
| Stats line in Roblox's top bar, the cog, the Bots button (F8) | | Cog kept (it is the interim SETTINGS); stats line and Bots button stay developer-only as today |
| Lobby: six menu bars (Shop, Classes, Inventory, Ranked, Moves, More), Gems, level sketch | no systems behind most of them | Not in this plan (Question 6) |
| Classes summon, rarities, Robux skip | kits are sold for Coins today | Not in this plan (Question 6) |
| Training panel | | Not in this plan: training's own screens are a separate job |

## 4. What clashes, and needs your word (also in section 12)

1. **The row's size step:** 5 or 8 (above).
2. **The speed dial:** it showed the gear meter, which is gone. Speed and stagger in a fight, or nothing there.
3. **Dash and Block:** two keys the mock never drew.
4. **Reduced Motion:** Roblox's own setting, or a switch of ours too.
5. **The look:** your mock picked Tinted Glass (dark pieces with a bright edge, the Sky brawl print), Lilita One and the
   arena lean. The interim controls you use today are flat plates with a lighter outline in Oswald and Titillium Web,
   and passed review on 12-06. The fight HUD and the interim controls must match each other.
6. **The lobby menu and the Classes summon:** later, in their own plan.
7. **The interim strip on a phone:** folded in a fight, two columns between rounds (my proposal).
8. **Your Bloodlust toward each fighter on the row:** my proposal, not on the mock.
9. **Seven buttons on a phone:** they don't all fit beside your character with names under them (section 5).

## 5. The layout, decided before any piece

### Units, windows and zones

Every size is in the interim HUD's design units, through its one scale: 1280 x 720 design units, scale = the smaller of
width / 1280 and height / 720, kept between 0.92 and 1.35. On every phone the scale is at its floor of 0.92, so one unit
is 0.92 px there. On a 1920 x 1080 window it is 1.35 (one unit = 1.35 px). The numbers below give units first and phone
pixels in brackets.

The windows every check runs at: a small phone at 667 x 375 (the smallest), a wide phone at 844 x 390 (the mock's
phone), a tablet at 1024 x 768, a computer at 1280 x 720 and one at 1920 x 1080. Roblox's top bar takes about 58 px on a
phone, which leaves about 317 px of the 375.

The zones:

- **Top band, 0 to 22 % of the height.** The top strip or the fighters' row, the feed at the right, and the small signs
  stacking down from under the row.
- **Your character's box: 35 to 65 % of the width, 35 to 80 % of the height: empty in a fight.** The default camera
  holds your own character here, a little off centre with its margin (the interim speed bar had to leave 74 % for this
  reason). On a 667 x 375 phone the box is x 233 to 433, y 131 to 300. Nothing is placed in it except two short moments
  where your character is held still and the piece IS the moment: the countdown numbers and TUSSLE! (before control is
  given) and the clash bar (both fighters locked face to face). Both are stated exceptions.
- **The bottom-right corner: your controls.** On a phone, the touch buttons; on a computer, the chips. The phone cluster
  keeps out of the box: its buttons beside the box are all right of x 433, and those left of it are all below 80 %.
- **The bottom-left quarter (x under 300, y over 55 %) on a phone: Roblox's thumbstick.** Nothing is placed there.
- **The top band, 0 to about 35 %:** the top strip or the row, the feed at the top right, the small-sign stack under the
  row, and on a phone the payout card and the spectate panel (they go to the bottom centre on a computer, as the mock has
  them, but on a phone the bottom is the buttons').

### Every piece at the smallest window (667 x 375), together

All positions are centres in phone pixels at 667 x 375, anchored to the edge named.

- Roblox's top bar: 0 to 58 px, its buttons at the left (about 0 to 150) and right (about 600 to 667).
- The fighters' row (or the top strip): centre x 333, y 30, at most 300 px wide (x 183 to 483), so it sits beside
  Roblox's buttons in the top bar. Heads 28 px across (Question 1 covers more than 10). Cards at 5 or fewer: 84 x 32 px.
- The feed: right edge 8 px in, top 64 px (under Roblox's right buttons), 12 px lettering, rows 16 px apart: one row
  at 667 x 375 (64 to 80), two at 844 x 390 (64 to 96), so it always ends at least 8 px above the ultimate button.
- The small-sign stack: centre x 333, first slot y 72, each slot 30 px further down, three slots at most (y 72, 102,
  132: inside the top 35 %).
- The touch buttons, on a grid anchored to the bottom-right corner (centres as x from the right edge, y from the bottom
  edge, phone px). Each button's name is 12 px lettering 4 px under it, so a small button and its name take 76 px of
  height (28 above its centre, 48 below), Punch 80 px across takes 64 below its centre.
  - Bottom row, centres 72 px up (y 303 from the top; the small buttons reach from y 275 to 331): Punch (56, 72), Jump
    (140, 72), Dash (220, 72), Block (300, 72).
  - Second row, centres 168 px up (y 207 from the top, inside the box's height, so right of x 433 only): E (56, 168),
    Q (136, 168). Q's left edge is x 503.
  - Top: the ultimate, 52 px, at (56, 260): its top is 89 px from the top of the screen, its name 214 px up.
  - The checks, worked by hand and to be proven by the layout checker: between rows, the second row's names end 120 px
    up and Punch's top is 112 up (8 px); the ultimate's name ends 214 up and the second row's tops are 196 up (18 px);
    across the bottom row the gaps are 16, 24 and 24 px; across the second row 24 px; the cluster's leftmost edge is Block
    at x 339, clear of the thumbstick quarter (x under 300). **One conflict I can't remove at 667 x 375 with seven
    buttons, names under them and 8 px gaps:** Block (x 339 to 395) and the left part of Dash (x 419 to 433) are inside the
    box's width, and their tops at y 275 are 25 px above the box's bottom edge (300), over where your character's feet are.
    Making them smaller doesn't fix it (a 48 px Block still reaches y 279), and lowering the row pushes the names off the
    screen. Question 9 offers the ways out. At 844 x 390 the box is x 295 to 549 and Block sits at x 516 to 572: the same
    conflict is 33 px across, still there.
- The interim strip: on a phone in a fight it folds to its SETTINGS cog alone, 44 px, top left under Roblox's buttons at
  (30, 80); the full strip (KITS, SETTINGS, AFK, DAILY) shows between rounds only, standing at the left edge from y 80,
  four buttons of 44 px with 8 px gaps (to y 284). That is inside the thumbstick quarter's top edge (y 206 is 55 %), so
  between rounds, when you walk the lobby, the strip's lower two buttons would be under the thumb. My proposal: between
  rounds the strip stands in two columns of two at the top left (x 8 to 104, y 80 to 176) instead. Question 7.
- The payout card: under the top strip after a round, centre (333, 96), 300 x 44 px (the small-sign stack's first two
  slots, which are free then). The spectate panel: the same place, 300 x 44 px, while you are out; the SPECTATING sign
  takes the third slot under it.
- The countdown numbers: centre (333, 190), 130 px tall. TUSSLE!: centre (333, 190), 300 px wide. The middle band, by the
  exception above.
- The clash bar: centre (333, 270), 320 x 28 px (x 173 to 493, 10 px clear of Q's name), MASH M1! 20 px above it: the
  exception above.
- The tutorial banner: the small-sign stack's first slot (y 72), 300 x 30 px, its hint under it in the second slot.

At 844 x 390 everything keeps its edge anchors and the row may run to 380 px wide. On a computer the mock's own
placements are used (section 6, in 1920 x 1080 mock pixels, which are the mock's coordinates).

The layout checker (the `roblox-ui-pipeline` skill's checker) runs this list at all five windows before any piece is
drawn, with a fake data feed for 25, 8, 5 and 2 fighters, a clash, a payout and the spectate panel all on at once.

## 6. The pieces

### 6.1 The top strip

**What it is.** One banner at the top centre with the words and the number together, as the mock drew it: between rounds
"NEXT ROUND 0:08" in purple; while a round is being fought the fighters' row takes its place; at the end "ROUND OVER" and
then the winner's line; with the Fighter row switched off, "18 / 25 STANDING" stays here through the fight. The seconds
are always written as a clock (0:08), "so they never read as one [round number]" (your note on the mock).

**States and how each looks.** *Waiting for players* (fewer than `MinPlayers`, no CountdownEnd): the purple banner says
"WAITING FOR PLAYERS" with no number. *Next round in N* (Intermission, CountdownEnd set): "NEXT ROUND 0:12", the seconds
ticking down from the server's clock, so every screen counts together. *Paused* (an admin hold: Paused set, no
CountdownEnd): the banner turns stone grey and says "PAUSED 0:12", the number frozen at the seconds left. This state is new
since the mock: without it a paused countdown would read as "waiting for players". *Starting* (4 seconds): the banner
slides out to the right as the countdown begins. *Fighting*: the fighters' row (6.2), or "18 / 25 STANDING" with the row
off. *Last one standing*: "LAST ONE" slams in for 1.5 s. *Round over*: "ROUND OVER" slams in, holds 1.5 s, then the
winner's line takes its place: "KAIRO WINS" in the winner's colour, or "NO WINNER" in stone when the server's Winner is
"". *FightEnd* (an admin's time limit) is never shown, as the server intends.

**Motion.** Banners slam in from the left, hold and slide out to the right, each move under a fifth of a second (mock).

**How to tell it works.** In Studio with two players or with bots, the banner's seconds on two clients differ by no
more than one tick; an admin pause turns it grey with the number held.

### 6.2 The fighters' row

**What it is.** The "who is left" of the game, in the top strip's place while a round is fought. Every fighter still in
the round (`HT_Fighter`) has one piece. Players show their Roblox head shot. Bots show their own portrait, already built
on 12-03 (`Ui/BotPortrait`: the bot's head with its look piece, drawn once in a ViewportFrame). If a portrait can't be
made (its head hasn't arrived) the piece shows the plain grey head-and-shoulders silhouette the old roster used.

**Sizes.** Above 5 standing (or above 8: Question 1): round head shots, each in a ring of the fighter's colour, the
knockouts in a small tab that is part of the ring. As fighters fall the rest slide together and grow, never past the
size they reach at 17. On a computer at 1920 x 1080 the row may run 1150 mock px wide, so 25 heads are 46 px apart and 39
px across; at 17 they reach 54 px across and stop growing. On a phone the knockout tab is left off (it would be under 12
px) and the heads are 28 px across, so ten fit in 300 px; with more than ten standing, Question 1 decides. At 5 or
fewer: a card each in the fighter's colour with the head shot, the name and the knockouts, a quarter bigger and further
apart, and the row pops in once as it gets there. "No red, no glow, no beating" (your rule, 11-24).

**Colour of a fighter.** A player's colour is their kit's colour (Tokens class colours). A bot's colour is its shirt's
colour (`HT_Shirt`, one of the eight in `Config/BotLooks`, dealt so no colour reads as a team). This is the fix for the
first version's mistake: bots have no kit, so a kit ring would have painted 24 bots one Boxer colour.

**States and how each looks.** *Alive*: head in its coloured ring. *Yours*: the same with a 3-unit white edge outside
the ring (mock). *Leader* (most knockouts this round, ties broken by who got there first; nobody until the first
knockout): a gold crown sitting on the ring's top, bobbing slowly (mock). *Bloodlust toward them* (my proposal, Question
8): a second, thin inner ring in your colour fills clockwise from the top with your Bloodlust toward that fighter;
empty is no ring; full is a closed ring that glows softly. *Finisher open on them*: the piece lifts 6 units and its outer
ring flashes white twice a second for the window's seconds. *Knocked out*: a red cross is drawn over the piece in about
0.15 s, it sinks and fades in 0.3 s, and the row closes up (mock). *Left the game*: the piece fades out without a cross,
so "left" never reads as a knockout. *Portrait missing*: the grey silhouette in the same ring.

**Data it needs.** Knockouts per fighter: `RewardService` already counts them (each fighter's tally of ring-outs) but
doesn't publish them. Section 9 adds one attribute.

**How to tell it works.** In a 24-bot round every bot's piece is its own shirt colour and no two look the same; the
crown moves to whoever leads; the row turns into cards at the step, bigger and with one pop; a knocked-out fighter is
crossed out and the row closes up; a bot that left (removed by an admin) fades without a cross.

### 6.3 The last players

**What it is.** When the number standing reaches 5, then 4 and 3, a banner slams in under the row for 1.8 s: "5 LEFT",
"4 LEFT", "3 LEFT", and at 2 "FINAL 2", in YOUR colour's palette, deeper at 3 and 2 (mock). The number is part of the
banner's lettering. It takes the first slot of the small-sign stack, so it never covers a sign.

**How to tell.** Knock bots out one by one with the admin panel: each count from 5 to 2 shows once, never twice.

### 6.4 The countdown and TUSSLE!

**What it is.** At Starting (4 seconds, `StartingSeconds`), as you drew it: a plain white number appears out of thin air
in the middle of the screen, a bit over a third of the screen's height (about 130 phone px, 400 mock px on a computer),
one at a time, settles, then swells and is gone. Then TUSSLE!, white on red, each letter slamming in 45 ms after the
last and settling, the word a little tilted. No frame, no lines, no pills, no confetti.

**Timing against the server.** Starting lasts 4 seconds and the fight starts at its end (CountdownEnd). So: nothing for
the first second (the round change's clouds are still settling, 6.17), then 3, 2 and 1 a second each from CountdownEnd
minus 3, and TUSSLE! the moment Phase turns Fighting, which is the moment the server releases the hold. TUSSLE! is never
shown early, so it never lies about when you can move.

**Sound.** One sound per number and one for TUSSLE! from the UI sound mix you picked (I: Heavy clicks, Mallet for big
moments); your note on menu and round sounds asks for the clean feel of Brawlhalla or similar simple fighting games, not
retro or arcade. No new sounds in this plan; if the mix's sounds don't fit the countdown, that is a sound job of its own.

### 6.5 The small signs

**What it is.** Short signs under the top row, sliding in from the left and out to the right, stacking without covering
each other (mock): the last players (6.3), ARENA CLOSING (red plate, a yellow "!"; dormant today, as the live round never
shrinks the arena), SPECTATING (6.13), the area signs TRAINING AREA and LOBBY AREA when you walk into one, the AFK toast
("AFK: you'll sit out the next round") and the quest toast (6.16). Each takes the first free slot; at most three show; a
fourth waits.

**Looks.** A leaning plate (the arena lean) 300 x 30 phone px in the sign's colour: the last players in yours, ARENA
CLOSING red, SPECTATING and area signs stone, toasts ivory text on the dark plate.

### 6.6 The feed

**What it is.** Top right, as the mock drew it: one line per knockout, names in their colour's lettering (a lighter tint
so they read on the sky), the verb in white between them, no plates. "KAIRO KO BOT ROOK" for a knock, "BOT DOCK FELL" in
orange for a fall with no attacker, "ZED LEFT" in stone for someone quitting. Four rows on a computer (19 mock px
lettering), two on a phone (12 px). The newest slides in at the top; the oldest slides out; each line leaves after 6 s,
sinking and fading ("nothing just vanishes").

**Yours.** A line where you are the attacker or the victim gets your white edge round the line's lettering (a 2-unit
dark outline turned white), so your own knockouts and your own fall stand out without a new colour.

### 6.7 Name tags and your lock-on target

**What it is.** Over other fighters near you, their name in their colour's lettering, small (12 px on a phone, 15 on a
computer), as the mock drew it. My proposal for cost: only fighters within 60 studs and on screen get a tag, at most six
at once, nearest first, plus your lock-on target always (the vault's tag note: tags cost per frame).

**Your lock-on target** (`LockOnController`): over them a white chevron pointing down, their name and under it a thin
leaning bar shaded by THEIR stagger (`HT_Stagger` on their body, 0 to 100), from empty to full in their colour (mock).
The candidate (the fighter you are looking toward, not yet selected) gets only a faint chevron outline, so "looked at"
and "locked" are different shapes.

### 6.8 Your moves

**On a computer** (mock positions, 1920 x 1080): Q at (780, 976) and E at (1140, 976), round 92 mock px across, each
with its key in a tab and the skill's name under it (from `Config/Abilities`: the Boxer's Gut Punch and Barrage, the
Tempest's Gale Step and Cyclone, and so on). Jump at (1700, 976) and Punch at (1808, 976), with Dash and Block if you
say yes (Question 3) at (1484, 976) and (1592, 976). The CONTROLS chip at (1754, 890).

**On a phone** the same moves are the touch buttons placed in section 5, with no key and their name under them. They
replace Roblox's grey default circles (each action stops asking Roblox for one). Holding Punch charges, as holding the
mouse does.

**States and how each looks** (mock: "Ability buttons"). *Ready*: a bright ring in the kit's colour round a dark disc with
the icon. *Cooling*: the ring drains clockwise and the seconds left show in the disc in white. *Ready again*: one pop (a
little past full size and back) and one soft click. *Can't use* (stunned, held in a cutscene, out of the round): the disc
goes dark, a red slash crosses the icon, and the name under it becomes the reason in red ("STUNNED", "HELD"). *Pressed*:
the button squashes and a bright stripe slides across it (mock). *Punch held*: Punch's ring fills white as the charge
builds and pulses once when full.

### 6.9 The ultimate

How it works today (`UltimateService`): you build Bloodlust toward each fighter separately; when it is full toward
someone, `HT_UltReady` turns on; when you then land a strong launch, knockback or slam-down on a fighter you are full
toward, a finisher window opens on them for a few seconds (`UltimateWindow`), and G inside it starts the ultimate. Several
windows can be open at once; G takes the fighter the camera is aimed at (`Bloodlust.aimed`). In training, everyone's
meter counts as full (`HT_TrainingFree`).

The pieces, as the mock drew them:

1. **ULTIMATE READY**: the moment `HT_UltReady` turns on, a banner slams into the small-sign stack under the row in your
   palette, with the key G printed in it, for 1.6 s (mock). Not shown in training, where it is always on.
2. **ULT READY badge**: then, while it waits, a gold badge "ULT READY  G" breathes over Jump and Punch at the bottom
   right (computer: (1754, 844); phone: the ultimate button appears at its place in the cluster, gold, breathing). With
   the names known (from `BloodlustState`, the fighters at 100), the badge's small second line says who: "ROOK", or "2
   FIGHTERS". In training it says "TRAINING".
3. **PRESS**: when a window opens, the badge says "PRESS  G" and a white line runs out along its bottom edge over the
   window's seconds (mock). If several windows are open, it says the aimed fighter's name, and the row lifts that
   fighter's piece (6.2) higher than the others, so you can see which one G will take; turning the camera moves it.
4. **Your class's name card**: as your ultimate starts, a dark glass card with a bright edge in your colour slides in at
   the lower left (computer (300, 780); phone (130, 300)): "ULTIMATE" small over the kit's name big, for 1.7 s (mock).
   `UltimateController` hides every screen except the cutscene's own while it plays, so this card must be drawn inside the
   cutscene's own screen (its list of guis it leaves on) or it would never be seen. That is one name added to that list.

**States and how each looks.** *Nothing full*: no ultimate piece anywhere. *Ready, one name*: the gold badge, breathing,
with the name. *Ready, several*: the same with "2 FIGHTERS". *Ready in training*: "TRAINING", no banner. *Window open*:
"PRESS G" and the white line running out. *Several open*: "PRESS G" with the aimed name; the aimed row piece lifted
highest. *Window closed unused*: the line reaches the end, the badge sinks back to "ULT READY". *Used*: the badge pops
out, the name card slides in, and the cutscene takes the screen.

### 6.10 The clash

**What it is** (mock, "Clash"): for the two fighters in a clash only, centre (960, 800) on a computer and (333, 270) on a
phone, "MASH M1!" over a leaning bar 560 mock px wide (320 phone px): you on the left in your colour, them on the right in
theirs, the split moving with `HT_ClashScore`, and a round disc in the middle with the seconds left. At the end (`ClashEnded`)
one banner for 1.2 s: "YOU WIN!" in gold, "YOU LOSE" in stone, "TIE" in white. Bystanders see nothing on screen (the
clash's effects in the world already show it).

**Why it sits in the middle band.** During a clash both fighters are locked face to face and mashing; the bar is the
whole moment. It is one of the two stated exceptions to the middle-band rule.

### 6.11 Speed and stagger (Question 2)

The mock's dial showed the gear meter, which is gone since 12-06. The interim HUD shows a plain speed bar at 92 % of the
height. Your stagger (`HT_Stagger`) is also felt as blur, a slowdown and camera shake. Until you answer, the plan keeps the
interim speed bar exactly as it is and adds nothing in the dial's place. If you want the dial back for speed, or a
stagger tag, it goes at bottom centre as the mock drew it.

### 6.12 CONTROLS

**What it is** (mock): a chip "H  CONTROLS" on a computer at (1754, 890); pressing H opens a small see-through panel of
rows, the key in its tab and what it does: Click, Punch (hold to charge); Space, Jump; Shift, Dash; F, Block; Q, the kit's
move by name; E, the kit's attack by name; G, Ultimate (when it says PRESS); Ctrl, Shift lock; Alt, Lock on; H, Controls.
H again closes it. Not on a phone (the buttons are labelled) or a gamepad (6.18).

### 6.13 When you are out: spectating

**What it is.** When you are knocked out (`HT_Eliminated`) or sit out on AFK while a round is fought, a SPECTATING sign
shows in the small-sign stack, and the spectate panel rises at the bottom centre (mock): two tabs, MY VIEW and FIGHTER POV
(the one that is on is gold and says ON), then previous, the name of who you watch in their colour, next. The rules are
the ones in `Core/Spectate` (Fighter POV only exists while a round is fought; previous and next go round the fighters
still in). On a computer the panel sits at the bottom centre as the mock has it; on a phone it sits under the top strip
(section 5), because the bottom is the buttons'. The row stays at the top as for everyone. When the round ends, the panel sinks and you are back in the lobby
view.

**States.** *Out, MY VIEW* (your own avatar, free): the MY VIEW tab gold, the arrows dimmed. *Out, FIGHTER POV*: that tab
gold, the arrows lit, the name shown. *The watched fighter is knocked out*: the view moves to the next one and the name
changes with one pop. *AFK during a round*: the same panel, and the sign says "AFK · SPECTATING".

### 6.14 The round's end

`RoundOver` lasts 6 seconds (`RoundOverSeconds`). In order: "ROUND OVER" (6.1), then the winner's line in the top strip
for the rest of the phase. Your payout card (6.15) rises 1.2 s after "ROUND OVER". When the phase turns to Intermission
the round change (6.17) carries everyone back to the lobby.

### 6.15 The payout (my proposal; not on the mock)

**What it is.** The server sends `CoinsEarned` only to a player it paid, with the total and its lines in its own words:
"Played", "N hits" (capped at the payout's hit cap), "N ring-outs", "Win". A player who landed no hit, or a round with too
few fighters, gets nothing and no message. The card, at the bottom centre on a computer (mock-sized, 560 x 90 mock px at
(960, 960)) and under the top strip on a phone (300 x 44 px at (333, 96), section 5): a dark plate with the gold coin and
the lines one after another in a single row ("Played 10 · 12 hits 24 · 1 ring-out 20 · Win 50"), each counting up from 0
in 0.25 s with a soft tick, then the total "+104" in gold, held 2.5 s, then the card sinks. The KITS panel's Coins number
updates as the total lands. When nothing is paid, no card.

**Quests done this round** ride on the same moment (6.16).

### 6.16 Daily quests

**What it is.** Your clipboard, as the mock keeps it ("the owner's own idea of 2026-11-20, kept"): a board with a clip at
the top and a sheet, three rows (one Easy, one Medium, one Hard: rounds played, hits, ring-outs, wins, training time),
each with its words, a tick box, a count ("2 / 3") and, when done, a green CLAIM button; claimed rows show CLAIMED faded;
a line at the foot says when the new board comes ("New quests in 6 h"). It opens from the notice board's prompt in the
lobby (which today opens nothing) and from a DAILY button on the interim strip; it follows the interim panels' rules
(one open at a time, the world dims, press outside to close, the mouse freed).

**When a quest finishes.** Progress is counted only at the round's end (rounds, hits, ring-outs and wins in
`QuestService:RoundDone`) and in training (training time). So the toast "QUEST DONE: PLAY 3 ROUNDS" shows in the
small-sign stack at the round's end, just after the payout card, or in training the moment the time is reached; never in
the middle of a fight. The DAILY button carries a small gold dot while a quest waits to be claimed.

**States.** *Not started*: the count at 0, tick box empty. *In progress*: the count, tick box empty. *Done*: tick box
ticked, CLAIM green. *Claimed*: the row faded, "CLAIMED". *All claimed*: the foot line only. *Board unavailable* (no
`QuestState` yet): the sheet says "Loading quests" in stone.

### 6.17 The round change (S6)

**What it is** (your pick, 11-26): at the round's start and end, the camera rises through painted clouds at three depths
(far ones small and slow, near ones big, soft and fast); at the change the clouds cover part of the screen and the rest is
softened, never all of it; about 0.8 s; nothing stops at the change. It replaces the map-swap fade rather than stacking on
it, and the 4 seconds of Starting begin after it.

**The clouds, by your VFX rule.** VFX Studio's catalogue lists 28 cloud pictures, among them a volumetric storm cloud (an
8 x 8 flipbook). I'd put the likely ones on one sheet for you to pick from first. If none is right, I write you a request
for the painted cloud layers (shape, soft edge, alpha, three sizes for the three depths, about 1024 px each) instead of
making them. No cloud is drawn by a script.

### 6.18 Gamepad

Every action already has a gamepad button (block on R1, the ultimate on D-pad up, and so on). On a gamepad the chips show
the gamepad's button glyphs instead of keyboard keys, the CONTROLS chip says "CONTROLS" with the gamepad's view button,
and no touch buttons show. A device is chosen by the last input used, never by `TouchEnabled` (vault).

### 6.19 Settings additions

The interim settings panel gets back the **Fighter row** switch (the `roster` setting is still saved for every player,
on unless switched off); off, the top strip shows "18 / 25 STANDING" through the fight instead of the row. Reduced Motion:
Question 4.

## 7. The look

**Kept from the mock regardless of Question 5:** the arena lean (plates and cards lean forward, round buttons stay round),
banners slamming in and sliding out, one spring for arrivals, one hover, one press squash, "nothing just vanishes", the
last five with no red, the big-hit flash as the only thing under the HUD that fills the screen, the countdown as lettering
only.

**The colour meanings, decided before drawing** (the field note's rule), and how each is used:

- **A fighter's own colour** (a player's kit colour; a bot's shirt colour): only ever on that fighter's own pieces (their
  ring or card, their name in the feed and on tags, their side of a clash bar). Never on a control, never as "on" or
  "refused". Your own banners (last players, ULTIMATE READY, the name card) are in your colour, as the mock draws them.
- **White**: two jobs told apart by shape: the 3-unit edge that marks YOURS (a static outline), and the line that runs out
  with a finisher window (a moving line). Countdown numbers are white lettering.
- **Gold**: "ready to use": the ULT READY badge, CLAIM's tick dot, the ON tab, the leader's crown, the Coins total.
- **Red**: "out or can't": the knocked-out cross, the can't-use slash, ARENA CLOSING, refused panels.
- **Purple**: round timing (NEXT ROUND).
- **Stone**: quiet (paused, NO WINNER, a fighter who left, area signs).
- **Ivory**: text and Coins on the dark plates, as in the interim panels.

Where a fighter's colour is the same as a meaning colour (the Crimson shirt is close to the "out" red, the Lemon shirt to
the gold), it only ever appears as a ring or lettering on that fighter's own piece, never as a filled plate, so it can't
be read as a meaning.

## 8. The tutorial, rewritten

**Today.** `GameConfig.Tutorial.Enabled` is false, so nobody gets a tutorial. `TutorialService` keeps "done" in memory
only, so even switched on it would come back every session. Its steps (run, punch, fast, bump, propel) teach moves that no
longer exist. And bots leave a player alone until that player finishes the tutorial, and the training area's dummies never
attack, so a step that needs to be hit can't happen without a server change.

**The new steps**, each one verb, 8 words or fewer, finished only by the system that knows (the vault's rule), in the
training area:

1. "Walk to the dummy" (MoveService: within 8 studs).
2. "Punch the dummy three times" (CombatService: three confirmed hits).
3. "Hold punch, then let go" (CombatService: a charged punch lands).
4. "Dash with Shift" (MoveService: a dash). On a phone: "Tap Dash".
5. "Block the dummy's punch with F" (CombatService: a confirmed block). The tutorial's dummy throws one slow punch at you,
   every 3 s, during this step only.
6. "Use your move: Q" (AbilityService: any use of the kit's mobility skill).
7. "Knock the dummy out of the ring" (RoundService's training ring-out), or "Launch the dummy" if the training area has no
   edge to knock it from (checked in the Studio visit).

Then "Join the next round" and the strip's KITS button pulses once.

**The look** (mock): one banner with the step and its count, "3 / 7  HOLD PUNCH, THEN LET GO", in the small-sign stack's
first slot; under it the hint from `Tutorial.advice` (click, closer, turn, wait: "Get closer", "Face the dummy"); SKIP at
the banner's right end; and on a step that waits for a click, the "CLICK NOW!" prompt (on a phone "TAP PUNCH!") over the
Punch button. A finished step ticks off with one pop and the next slides in.

**What it needs.** The steps rewritten in `Core/Tutorial` with its spec; "done" saved in the player's profile; the dummy's
punch for step 5; the server's signals above; then the switch turned on in `design/game.json`. The whole loop takes about
a minute, inside the vault's "first reward within 60 s". The ultimate isn't taught: 6.9's banner and badge teach it in the
first real fight.

## 9. What the server needs (small)

- **Knockouts per fighter:** RewardService already counts each fighter's ring-outs; it would also set them on the fighter
  as `HT_KOs` and clear it at Starting, so a late joiner and a spectator see the same numbers.
- **The tutorial:** section 8's steps, the saved "done", the dummy's punch, the signals.
- **Nothing for the clash, the ultimate, the payout or the quests:** their data already arrives.
- **The quest board's prompt** opens the clipboard (client only).

## 10. What must be preserved

- The interim strip, kit panel and settings panel and their rules (one panel at a time, the dim, press outside to close,
  the mouse freed through the shift lock's `FreeMouse`), apart from the fold on a phone (Question 7) and the DAILY button.
- The admin panel and spicycaik's pieces (the class list, the sound picker, the shift-lock dot).
- The big-hit flash and its setting; the screen shake setting.
- Cutscenes hiding the fighters' HUD and giving it back (built as ordinary ScreenGuis, so `UltimateController` keeps
  doing that); bystanders keep theirs.
- Roblox's own chat and player list.

## 11. Studio time

1. **No Studio:** the pure rules and their specs (the row's size steps and growth; the feed's queue; the sign stack's
   slots; the countdown from server time; the phone cluster's placement at each window; the tutorial's steps); every piece
   built against a fake data feed; the layout checker at the five windows with every piece on at once; the server's
   `HT_KOs` and the tutorial's signals with specs.
2. **No Studio:** the cloud sheet from VFX Studio's catalogue for your pick.
3. **Studio, one visit, about 30 minutes,** after the first complete example (section 13) is built: check the font
   (Question 5); play a full round with 24 bots at 667 x 375 and 1920 x 1080 and capture every state in this plan (the
   round's own flow gives most; the rest by setting attributes on a test bot); a clash; spectating after a knockout; the
   tutorial from a fresh profile; the frame cost of the HUD in a full round, shown and hidden, as was done for the bot
   looks. Then the window is closed.

## 12. Questions for you

1. **The row's size step:** cards at 5 or fewer (the mock's code and two captions) or at 8 or fewer (one caption)? And on
   a phone, where ten 28 px heads fit beside Roblox's buttons: with more than ten standing, show the ten nearest you and a
   "+15" tab, or "25 STANDING" until ten are left? My suggestion: "25 STANDING" until ten are left.
2. **Speed and stagger in a fight:** keep the interim speed bar as it is, bring back the mock's dial for speed with the
   stagger tag under it, or show neither? My suggestion: neither, so the bottom centre stays clear for the clash and the
   payout; the blur and the slowdown already say it.
3. **Dash and Block:** chips on a computer like Punch and Jump? (On a phone they need buttons either way.) My suggestion:
   yes, so the four everyone has are all shown.
4. **Reduced Motion:** follow Roblox's own Reduced Motion setting only (the HUD already reads it, nothing to save), or also
   a switch in our settings panel (a new saved setting)? My suggestion: Roblox's own only.
5. **The look:** the fight HUD in your mock's Tinted Glass with Lilita One (and the interim controls changed to match),
   or in the interim controls' flat plates with Oswald and Titillium Web (and the mock's lean and motion on top)? This
   decides every plate in the plan.
6. **The lobby menu and the Classes summon:** later, in their own plan? (The mock's summon and the game's Coin shop are
   different economies; that decision belongs there.)
7. **The interim strip on a phone:** in a fight, fold it to the SETTINGS cog; between rounds, stand it in two columns of
   two at the top left, clear of the thumbstick?
8. **Your Bloodlust on the row:** the inner ring in your colour filling toward each fighter (my proposal, not on the mock),
   or nothing on the row and only the ULT READY badge's name?
9. **Seven buttons on a phone:** with Punch, Jump, Dash, Block, Q, E and the ultimate all labelled, Block and part of Dash
   sit 25 px into the bottom of your character's box (over the feet). Two ways out (changing the controls themselves is
   yours to plan, not mine): (a) accept it: the box's bottom margin is mine, and the feet are the least important part of
   the character; (b) put the names inside the buttons instead of under them on a phone (the icon with a short word,
   still 12 px or more), which lets the bottom row drop below the box. This departs from your mock ("each with its name
   under it"). My suggestion: (b), and I'll show you a shot of (a) and (b) side by side in the Studio visit.

## 13. My suggestions

- Show you one complete example first, as your rule says for a new kind of thing: the top strip, the fighters' row, the
  feed and the countdown, working in a real round at the phone's size and a computer's. Then the rest without stopping.
- Count knockouts on the server, not in each client.
- Keep the interim panels exactly as they are apart from the two changes asked about.

## 14. How to judge it (your acceptance check)

Play a round with bots on a computer, and on a phone if you can.

1. Between rounds you can see how long until the next one, as a clock; an admin pause reads as paused.
2. At the start the white numbers count down from 3 and TUSSLE! slams in, white on red, the moment you can move.
3. In the fight you can see who is left: every bot in its own shirt colour, nobody looking like a team; the crown on the
   leader; the row turning into cards at the step you chose, bigger, with one pop.
4. 5 LEFT, 4 LEFT, 3 LEFT and FINAL 2 each show once, in your colour.
5. Every knockout appears in the feed with who did it; a fall says FELL; your own are marked with the white edge; a
   knocked-out fighter is crossed out on the row.
6. When your ultimate is earned the banner tells you, and the badge says who; after a strong hit on them it says PRESS G
   with the line running out, and with two windows open you can see which one G takes.
7. In a clash you see MASH M1!, who is winning and the seconds, then YOU WIN!, YOU LOSE or TIE.
8. Knocked out, you see SPECTATING and can switch views and fighters.
9. At the end, the winner's line, then your payout counting up; and a finished quest's toast.
10. Nothing covers your character in the middle of the screen, nothing overlaps anything, at any of the five windows.
11. On a phone every action has a labelled button you can hit with your thumb, and none sits where your left thumb moves.
12. A new account in training is told what to do within 20 seconds, and within about a minute has punched, charged,
    dashed, blocked, used its move and knocked the dummy out.

## 15. What I'm unsure of

- Whether 28 px head shots read on a phone in daylight on the snow map. The first Studio visit shows it.
- Whether seven buttons around the right thumb are comfortable on a small phone; the layout checker proves they fit, not
  that they feel right. A real phone is the only judge.
- Whether the training area has an edge for tutorial step 7.
- Whether VFX Studio's clouds can look painted enough for S6, or whether it needs your request.
- How the arena lean looks on the interim's flat plates (if Question 5 keeps them): the mock only drew it on Tinted Glass.
