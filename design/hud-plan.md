# The fight HUD: design plan, fourth version (2026-12-07, for the owner's review, nothing built)

## 0. Why there is a fourth version

Three versions were failed by the independent reviewer and thrown away, not repaired. Each failed as a whole for the same
two reasons:

- **It rested on facts it hadn't checked.**
  - Version 1 worked from the mock's summary.
  - Version 2 missed the charge's removal and "Drop kit colours".
  - Version 3 missed the press-based combos you agreed in `design/flow-plan.md`, which are built in `Core/ComboInput`.
- **Its layout was checked only in scenes I chose.** That let pieces the plan kept on screen (the speed bar, the lobby
  strip when you're out, Roblox's player list) collide unseen, with text under the project's own minimum size.

You asked for the whole plan rebuilt. What is different now:

- **The facts come from the code module that owns each behaviour,** not only from plans. Every one is listed in
  section 2 with where it was read.
- **The layout is checked in every state.** `design/hud/layout_check.py` doesn't list scenes by hand. It generates every
  combination that can happen (round phase, your role, the Fighter row switch, how many are standing, an open panel,
  watching in Fighter POV, the CONTROLS panel), 222 states on each of five devices. Each piece says by itself when it
  shows. Roblox's own UI is in every scene: the top bar's buttons, the chat window, and the player list on a computer.
- **Text is sized from the real strings** (the longest skill name, the server's own quest toast, the worst payout line)
  at the project's floor, `Tokens.textFloor` = 15 units, which is 13.8 px on a phone.
- **The result is 1,110 states and 0 failures.** It started at 1,966 failures. Each fix is a decision stated in this
  plan (section 5).

## 1. What is wrong now, and how to tell

On 12-04 you had all the old UI removed: "delete ALL the ui currently in the game ... we're rebuilding it". On 12-06 you
asked for interim controls, and got the strip (KITS, SETTINGS, AFK), the kit and settings panels and the speed bar. No
one has built the fight's own screens since.

How to tell: start a round with bots in Studio. On screen are the interim strip, the speed bar and Roblox's grey default
touch circles, and nothing else. What the server already sends and nothing draws:

- **The round.** `ReplicatedStorage.HT_RoundState` carries Phase, Alive, Total, CountdownEnd, Paused and Winner. Only
  the admin panel reads it.
- **Who knocked out whom.** The `RingOut` remote: victim, attacker or nil, and "knocked", "fell" or "left".
- **The ultimate.** Your Bloodlust toward each fighter (`BloodlustState`), that your ultimate is earned
  (`HT_UltReady`), and that a finisher just opened (`UltimateWindow`). A new player can never find out G exists.
- **A clash.** `ClashStarted`, `HT_ClashScore` and `ClashEnded`, with clashes switched on. `ClashController`'s header:
  "the contest bar ... went with the old UI ... the new HUD brings its own". Today two players mash with no bar, no
  seconds and no result.
- **What a round paid you** (`CoinsEarned`).
- **That you are out and can watch.** The rules are still in `Core/Spectate`, but the Spectate button went.
- **Your lock-on.** `LockOnController` still locks on, but its reticle went with the old UI.
- **Your daily quests.** `QuestState` arrives with a line for a toast, and the notice board's prompt opens nothing.
- **A first-join tutorial.** It is switched off and out of date (6.18).

## 2. The facts this plan rests on, and where each was read

**Your decisions from the last days:**

- **"Drop kit colours"** (12-06). Said while building the interim controls: no kit colours, no coloured emblems, and the
  coin drawn as an ivory ring. Read in `Ui/InterimHud` and the session review of that piece
  (`56 Field Notes/Session Review - Haymaker interim controls UI (2026-12-06).md`). The review records it, and
  "yellow is the one on colour", as said about that UI and not widened by you. So carrying them to the fight HUD is
  Question 1, not something I assume.
- **The combos** (`design/flow-plan.md`, agreed 12-06: "yes for combinign keys"; built in `Core/ComboInput`, read in its
  header):
  - every move goes off on the press, and letting a key go does nothing (except F, whose release lowers the guard);
  - a combined move is an upgrade, a second key pressed while the first move is still young:

  | You press | When | It becomes |
  |---|---|---|
  | Space | during a standing punch's startup | the uppercut |
  | Shift | during a punch's startup | the dash punch |
  | M1 | during your own dash | the dash punch |
  | Shift | in the air in your own flight | the aimed propulsion |
  | M1 | in the air in your own flight | the slam |
  | M1 | while blocking | a counter |

  The delayed strike is gone.
- **No charge** (`design/no-charge-plan.md`, 12-06): "remove the charging boost". A held punch is no stronger.
- **The keys** (`design/run-and-keys-plan.md`): Shift dashes, Q is the kit's mobility skill, E its attack, F blocks,
  G the ultimate, Space jumps.
- **The UI's sounds.** You turned down the game's 18 menu and round sounds ("too retro", "not exciting"). Their
  replacement waits for your answers in `design/ui-sounds-plan.md`.
- **Eclipse is dropped** (12-06). Anything animated, a camera included, is keyed in Blender. Roblox plugins are only for
  pulling ready-made pictures and meshes.
- **On 11-18** you had the strip removed during a round's start: "remove that completely" (recorded in
  `Core/HudLogic.strip`).

**The code:**

- **`Core/HudLogic` already decides:**
  - **The strip:** hidden while nothing counts down; "NEXT ROUND" and the seconds between rounds; hidden during Starting;
    in a fight "STANDING" with the count and total, "FINAL TWO" at 2 and "LAST ONE" at 1; "ROUND OVER".
  - **The countdown's beats:** 3, 2, 1 and TUSSLE! from server time (`countBeat`), with a late number skipped
    (`countLate`).
  - **A feed line:** "X knocked out Y", "Y fell", "Y left".
  - **A move tile's state and cooldown:** `actionState`, `cooldownLeft`.
- **`Core/RosterLogic`** places the row's tiles (`fit`, `slot`), chooses the crown (`leader`: the most ring-outs, ties to
  whoever got there first), and moves things on eased and spring curves.
- **`Config/RosterFrames`** holds the row's one frame style, "Poster". Its band is the fighter's class colour: your rule of
  11-18, which now meets "Drop kit colours" (Question 2).
- **`Core/LockOn`** holds the lock-on reticle's rules. Your mock (line 1369) says "The round reticle on the body stays as
  it is".
- **The kits' skills** (`Config/Abilities`):

  | Kit | Q | E |
  |---|---|---|
  | Boxer | Gut Punch | Barrage |
  | Tempest | Gale Step | Cyclone |
  | Bruiser | Charge | Quake |
  | Inferno | Jet Dash | Fireball |
  | Frost | Frostbite | Glacier |
  | Trickster | Roll | Mirage |
  | Beast | Claw Drag | Frenzy |
  | Dragon | Wingbeat | Breath |

  The longest names are nine letters: about 68 px at the floor on a phone.
- **Cooldowns** (`CombatConfig`): the dash 1.8 s, the uppercut 2.5 s, a counter 0.9 s, and the skills 6 to 9 s.
- **The payout** (`Core/Payout`, `Abilities.RoundPay`): "Played" 5, "N hits" at 1 each up to 25, "N ring-outs" at 10,
  "Win" 30. A round with fewer than 2 fighters, or a player who landed no hit, pays nothing and sends nothing.
- **The quests.**
  - They are counted only at a round's end (rounds, hits, ring-outs, wins), and in the lobby's free practice (training
    time).
  - The server's toast lines are, word for word, "Quest done: {quest}  ·  claim it at the board" and
    "+{N} Coins from yesterday's quests".
- **Rounds** (`RoundService`, `design/game.json`):
  - Every player who isn't AFK is put in the next round after a 15 s intermission.
  - A round ends the moment one fighter is left, and ends with no winner once no real player is left
    (`EndWhenOnlyBots`).
  - Starting lasts 4 s and RoundOver 6 s.
- **Training.** The old training arena is switched off. Practice is the lobby's four zones (`LobbyService`): the dummy
  row, the clash dummy, the 1v1 bot arena, which scores ring-outs (`watchRing`), and the recovery cliff.
- **The tutorial.**
  - It is switched off (`Tutorial.Enabled` false), its "done" is kept in memory only, and its steps teach "propel" and
    "fast".
  - The bots leave a player alone until that player is done (`CombatService`).
  - A saved profile has Coins, owned kits and a quest board, and nothing for the tutorial.
- **The fighters.**
  - Bots have no kit: each wears one of eight shirts, dealt so that no colour reads as a team.
  - The Boxer, the free kit, has no `Tokens` class colour.
- **Roblox's own UI.** The game leaves the player list and chat on (only the admin panel and a finisher's cutscene
  switch them off for a while). On a computer the
  player list stands at the top right and the chat window at the top left.
- **The icons that exist** (`Ui/Icons`): settings, spectate, AFK, coin, dash, punch, jump, the kit emblems and lobby
  icons. They are coloured placeholder pictures. There are none for Block, lock-on, the ultimate or any of the 16 skills.
- **The interim look** (`Ui/InterimHud`):
  - flat dark plates with a 2-unit lighter outline;
  - fonts Oswald and Titillium Web;
  - every colour through one table: yellow `coral.500` is on, ivory `ivory.50` is text and picked, red `danger.600` is
    the server saying no, `stone.300` quiet, `stone.500` locked, `teal.400` a full meter.

## 3. The inventory: every piece on the mock, with the line it is read from

Line numbers are in `design/style/hud_page/hud.src.html`.

| Mock piece (line) | What the mock says | Decision |
|---|---|---|
| Top strip (1304) | "One banner; the words and the number together ... No round number (the seconds show as a clock, 0:08 ...)" | Keep. HudLogic writes a bare "8": it changes to the clock, your pick |
| Strip during a start (HudLogic, 11-18) | "remove that completely" | Hidden, as your 11-18 word |
| Fighters' row, all 25 (1308) | "Above 5 each fighter is a round head shot in a ring of their colour ... at 5 they stretch into the cards" | Keep the step at 5 (its code and this caption). Ring colour: Question 1 |
| Fighters' row, 8 or fewer (1306) | "A card each in the fighter's colour ... The leader wears the crown; yours has the white edge" | The one caption saying 8: Question 6 |
| The last five (1307, 628) | "a quarter bigger and further apart ... Nothing else: no red, no glow, no beating" | Keep |
| Last players (1313) | "Under the fighters' row, in YOUR colour's palette ... Deeper at 3 and 2" | Keep; colour: Question 1 |
| Countdown (1311, 1163-1175) | "A plain white number appears out of thin air ... a bit over a third of its height ... then TUSSLE!"; "PICKED A, white on red" | Keep |
| Ultimate earned (1314) | "Pops under the row in your palette; the key is printed in it" | Keep |
| ULT READY badge (1315) | "over Jump and Punch while it waits; after a hit it says PRESS and a white line runs out with the window" | Keep |
| Your class's name (1316) | "as you use your ultimate: a dark glass card" | Dropped by the later kits-7f decision (`UltimateController`: banners over the cutscene removed): Question 8 |
| Feed (1318) | "A knockout, a fall, someone leaving"; drawn with names in their colour and "KO" | Keep, the mock's words (HudLogic's "knocked out" changes to "KO"); colour: Question 1 |
| Small signs (1320) | "Toast, area signs, ARENA CLOSING, SPECTATING. Small, under the top row ... they stack and never cover each other" | Keep; on a phone they take turns (section 5) |
| Big-hit flash (1322) | already in the game | Keep as it is |
| Clash (1324) | "You on the left in your colour, them on the right in theirs, the seconds in the middle"; YOU WIN! gold, YOU LOSE slate, TIE purple | Keep; colours: Question 1 |
| Ability buttons (1366) | "Ready (bright ring, icon), cooling (the ring drains, seconds in the disc), can't use (dark, a red slash, the name becomes the reason)" | Keep |
| Speed dial (1368) | showed the meter, gone since 12-06 | Not built: Question 7 |
| Over the fighters (1369) | name tags; "your lock-on target, with their stagger. The round reticle on the body stays as it is" | Keep both, the reticle too |
| Spectate panel (1372) | "two tabs ... previous, who you watch, next"; the Spectate button is a lobby tool (1407) | Keep |
| CONTROLS chip (1373) | "(the key is part of it) and its small see-through panel" | Keep the chip; the panel becomes a dimmed panel (section 6.12 says why) |
| Tutorial (1375) | "The step and its count in one banner, a hint under it, Skip, and the CLICK NOW! prompt" | Keep; on a phone the hint is the banner's second line |
| Daily quests (1337) | "Your clipboard stays (board, clip, sheet)" | Keep |
| Fight on a phone (1423) | "Punch, Jump, Q, R and the ultimate as round touch buttons with no key, each with its name under it" | Buttons kept; Dash, Block and Lock-on added; names: Question 3 |
| Lobby on a phone (1424) | tools on the right; menu bars top left | The interim strip stands at the top left (section 5) |
| S6 (606) | "the camera rises through a layer of painted clouds at three depths ... About 0.8 seconds" | Keep, the camera rise too |
| The arena lean (480) | "lean is good, make sure its centered" | Keep, with every plate's content centred |
| Everything moves (624), one spring (626), closing (627) | "the dots drift on every plate ... a shine crosses only the IMPORTANT pieces ... once every 11 to 17 seconds"; "nothing just vanishes" | Keep |
| Lobby menu, Classes summon, Shop, Inventory, Ranked, Gems, level | no systems behind most of them | Not in this plan: Question 10 |

## 4. The look

Your mock (11-22 to 11-26) and the interim controls (12-06, which you use today) disagree on colour and fonts. This plan
follows the interim controls, because they are later and the fight HUD has to sit beside them. The mock's motion, shapes
and every pick that doesn't clash stay. Question 1 lets you choose the mock's colours instead; only this section would
change.

**From the interim controls:**
- flat dark plates with a 2-unit lighter outline;
- the dim, and one panel at a time;
- Oswald for big words and Titillium Web for the rest (Lilita One, the mock's pick, is in Question 1);
- every colour through the one meaning table.

**From the mock:**
- the arena lean, with each plate's content centred ("make sure its centered");
- banners slamming in from the left and sliding out to the right, under a fifth of a second each way;
- one spring for arrivals, one hover, one press squash;
- "nothing just vanishes": a piece sinks a little, shrinks a little and fades;
- "everything moves": a slow drift inside each plate, and a shine across the pieces you act with every 11 to 17 s, each
  on its own clock;
- the countdown as lettering only;
- the big-hit flash as the only thing under the HUD that fills the screen.

The mock's printed "Sky brawl" pattern isn't in the game; the plates' drift is of their own outline tone until you
choose (Question 1).

**What each colour means.** Nothing else may use these, and tokens with the same value count as the same colour.
`coral.500`, `gold.400`, `class.Base` and `meter.yellow` are one yellow; `danger.600`, `stop.400` and `class.Beast` are
one red. The build searches for all of them.

- **Yellow `coral.500`: on, or ready.**
  - the ULT READY badge;
  - a move's ring flashing once as it comes ready;
  - your full Bloodlust ring toward a fighter;
  - the ring of a fighter a finisher is open on;
  - lock-on switched on;
  - the spectate panel's ON;
  - a quest's tick box and its CLAIM;
  - the DAILY button's dot.
- **Ivory `ivory.50`: text and icons.** As an outline it marks the picked or open piece, and YOURS: your piece on the
  row, your feed lines, your side of a clash, your last-players banner.
- **Red `danger.600`: no, or out.**
  - the cross over a knocked-out fighter;
  - the slash over a move you can't use, and its reason;
  - the server refusing;
  - ARENA CLOSING.

  TUSSLE!'s red block shadow is the one red decoration: your 11-25 pick, lettering only, never on a control.
- **`teal.400`: a full meter.** This is the interim speed bar's own meaning and stays as it is.
- **Stone `stone.300`: quiet.** Hints, FELL, LEFT, YOU LOSE, TIE, the drained part of a cooldown ring, Bloodlust while
  filling. **`stone.500`** is locked.
- **Ink `ink.600` to `ink.950` and `line.300`:** faces, edges, the dim and dark text. As in the interim table, `ink.950`
  is only the dim and dark text: it is never used to make one plate look "deeper" than another (the interim build found
  that `ink.950` beside `ink.900` doesn't read).

**Pictures.** A fighter's head shot (Roblox's picture of a player, or a bot's own portrait with its shirt) is a picture
of that fighter, not a colour meaning, and shows as it is. Every icon is a single-colour silhouette drawn in ivory, so
no icon carries a colour. The coin is the interim's ivory ring, not the gold picture.

## 5. The layout

### How it was decided

Every size and position below comes from `design/hud/layout_check.py`, whose full output is
`design/hud/layout_check.txt`.

**What it checks, for every pair of pieces showing together:**
- 8 px (on a phone) or 8 units (on a computer) apart;
- taps 44 px on a phone (30 units on a computer);
- no text under the floor, and every text box as wide as its longest real string at 0.55 em a character, the widest
  estimate;
- nothing in your character's box, 35 to 65 % across and 35 to 80 % down, except the stated exceptions;
- nothing in the thumbstick quarter on a phone, under 45 % across and over 55 % down;
- nothing outside the safe area.

**The devices:**
- a small phone, 667 x 375;
- a large phone with a notch, 844 x 390: 47 px safe insets each side and 21 px under;
- computers at 1280 x 720, 1920 x 1080 (1422 x 800 units) and a short 1280 x 600 window.

**Units.** Phones are in pixels: the interim scale's floor makes one unit 0.92 px. Computers are in the interim's design
units: 1280 x 720 at scale 1.0, and 1.35 at 1920 x 1080.

**Roblox's top bar** is taken as 58 tall, with its buttons across the left 150 px on a phone and 200 units on a computer.
Both are measured first in the Studio visit, and the script is re-run if they differ.

**The decisions the check forced, each now part of the design:**

1. **On a phone there is room for only one row under Roblox's top bar before your character's box** (y 66 to 110 on the
   small phone). The five cards, the payout, the spectate panel, the tutorial banner and the small signs share that row
   and take turns, in that order.
2. **The phone feed is one line,** with names cut to 6 letters. The computer feed is four lines with names cut to 8, and
   shows only while Roblox's player list is hidden.
3. **On a computer the player list is hidden while you are in a round or watching one,** so the feed can stand in its
   place. It shows in the lobby between rounds (Question 11).
4. **The computer's Q and E chips join the row of chips at the bottom right.** The dial they flanked in the mock is gone,
   and in the middle they met the interim speed bar.
5. **The speed bar hides while you are knocked out,** so the spectate panel fits at the bottom left.
6. **The payout card on a computer is two lines** beside its total. One line ran into Roblox's chat window.
7. **CONTROLS is a dimmed panel like KITS.** Fifteen rows of keys are too tall to float beside the fight without
   covering the feed, the row or the player list.
8. **Three small signs can stack on a computer,** two after a round. On a phone one shows at a time.

### What shows when (the rules the script follows)

- **The fighters' row:** while a round is fought, for its fighters (with the row switch on) and for spectators. Spectators
  always get the heads.
- **The top strip:** between rounds while counting down; at the end; and through the fight when the row is switched off.
  Never during Starting.
- **The feed:** while a round is fought and at its end.
- **The interim strip:**
  - On a phone, for a fighter in a round it folds to its SETTINGS cog. Everywhere else it stands whole: KITS, SETTINGS,
    AFK, DAILY and SPECTATE, in three columns at the top left.
  - On a computer it is always whole, down the left edge.
- **The moves (buttons on a phone, chips on a computer):** whenever you control a body. They hide during Starting, at the
  round's end, while you watch in FIGHTER POV, and during a finisher.
- **The speed bar (computer):** always, except while you are out of a round.
- **A panel** (KITS, SETTINGS, DAILY, CONTROLS): the world dims and it is the only thing open, besides the strip.

### The phone (small phone, 667 x 375)

| Piece | x | y | Notes |
|---|---|---|---|
| Fighters' row, 6 to 25 standing | 184 to 484 | 2 to 54 | 10 pieces 30 apart: up to 9 heads of 24 px and a "+N" tab; crown and lift inside |
| Top strip | 238 to 429 | 16 to 48 | |
| Folded strip (SETTINGS cog) | 8 to 52 | 66 to 110 | in a fight |
| Whole strip | 8 to 156 | 66 to 162 | three columns of 44 |
| Feed | 484 to 659 | 66 to 88 | one line |
| The shared row: five cards | 60 to 476 | 66 to 106 | 77 x 40 each |
| The shared row: small sign | from 60 | 66 to 92 | |
| The shared row: payout card | 60 to 244 | 66 to 97 | the lines take turns |
| The shared row: spectate panel | 164 to 464 | 66 to 110 | |
| The shared row: tutorial banner | 164 to 445 | 66 to 110 | step and hint, SKIP 44 x 44 |
| Countdown number | 288 to 378 | 152 to 262 | exception: you are held |
| TUSSLE! | 238 to 428 | 135 to 201 | exception |
| Clash bar with MASH PUNCH! | 184 to 428 | 148 to 204 | exception |
| A panel | 184 to 484 | 106 to 346 | world dimmed |

**The touch buttons.** Three columns, all right of your character's box, anchored to the safe area's bottom-right
corner. Centres are (px from the right edge, px from the bottom edge). A named button's name is 4 px under it, at the
floor, in a box 72 px wide (the longest skill name and 4 px):

| Button | Centre | Size | Named |
|---|---|---|---|
| Punch | (52, 56) | 76 | no |
| Jump | (132, 48) | 52 | no |
| Dash | (202, 48) | 52 | no |
| E skill | (52, 150) | 52 | yes |
| Q skill | (132, 150) | 52 | yes |
| Block | (202, 150) | 52 | no |
| Ultimate | (52, 232) | 52 | yes |
| Lock on | (132, 232) | 48 | yes |

The cluster's leftmost edge is x 439 on the small phone (x 569 on the large one), and its top is y 117 (y 111). On the
large phone everything keeps its edge anchors inside the notch's safe area.

**Why four buttons have no names.** Names under all eight, at the floor, with 8 px gaps and nothing beside your
character, don't fit on the small phone in any arrangement I searched. So the four that are the same for everyone
(Punch, Jump, Dash, Block) carry their icons only, and the four that change by kit or need learning carry their names.
Your mock had a name under each: Question 3.

### The computer (1280 x 720 units; the same anchors at 1920 x 1080 and in a short window)

| Piece | x | y | Notes |
|---|---|---|---|
| Fighters' row, 25 heads | 256 to 1024 | 4 to 54 | crown and lift included |
| Fighters' row, 5 cards | 290 to 990 | 4 to 58 | 132 x 41 each |
| Top strip | about 537 to 743 | 15 to 49 | |
| Feed | 1050 to 1272 | 66 to 160 | four lines |
| Small-sign slots | 430 to 850 | from 66, 36 apart | three; after a round two, from 126 |
| Payout card | 494 to 786 | 66 to 117 | after a round |
| Tutorial banner, then its hint | 490 to 790, and 558 to 722 | 66 to 110, and 126 to 154 | |
| Strip | 13 to 61 | 290 to 562 | five buttons of 48 |
| Q chip | 821 to 883 | 620 to 682 | |
| E chip | 905 to 967 | 620 to 682 | |
| Their names | 807 to 981 | 690 to 714 | |
| Dash chip | 989 to 1039 | 626 to 676 | |
| Block chip | 1061 to 1111 | 626 to 676 | |
| Jump chip | 1133 to 1183 | 626 to 676 | |
| Punch chip | 1205 to 1267 | 620 to 682 | |
| CONTROLS chip | 1107 to 1213 | 584 to 612 | |
| ULT READY badge | 1102 to 1218 | 528 to 576 | two lines |
| Interim speed bar | 530 to 750 | 647 to 667 | as it is |
| Spectate panel | 75 to 548 | 640 to 704 | bottom left |
| Countdown number | 555 to 725 | 244 to 514 | exception |
| TUSSLE! | 420 to 860 | 259 to 389 | exception |
| Clash bar | 454 to 826 | 474 to 534 | exception |
| A panel | 420 to 860 | 209 to 589 | |

Roblox's chat window is taken as x 8 to 408, y 66 to 266, and the player list as the 200 units at the right edge from
y 66 to 306. Both are measured in the Studio visit.

## 6. The pieces

For each: what it is, how each state looks, what it needs, what is unsure, and how to judge it.

### 6.1 The top strip

**What it is.** One banner at the top centre: an ink plate leaning forward with ivory lettering, the words and the
number together. `HudLogic.strip` already decides its words. The one change is your mock's clock: the seconds are written
"0:08", not "8", "so they never read as one [round number]" (line 1304).

**States, and how each looks.**
- **Nothing counting down** (fewer players ready, or an admin pause): hidden, as HudLogic does today.
- **Next round:** "NEXT ROUND 0:12". The seconds tick from the server's clock, so every screen counts together.
- **Starting:** hidden, by your 11-18 word. The countdown fills the moment.
- **Fighting, row switched off:** "STANDING 18 / 25". At 2 left "FINAL TWO", at 1 "LAST ONE" (for the instant before
  the round ends).
- **Round over:** "ROUND OVER" slams in and holds 1.5 s. Then the winner's line takes its place: "KAIRO WINS", or
  "NO WINNER" in stone when the server's Winner is "" (no one left, or only bots).

**Needs.** Only the clock format in `HudLogic`.

**Unsure.** Nothing beyond the font.

**How to judge it.** Two clients show the same seconds within one tick. A round's end shows ROUND OVER, then the winner.

### 6.2 The fighters' row

**What it is.** Who is left in the round, in the top bar while it is fought, one piece per fighter still in
(`HT_Fighter`):
- **Players** show their Roblox head shot.
- **Bots** show their portrait, built on 12-03 (`Ui/BotPortrait`: the bot's head and its look, drawn once in a
  ViewportFrame). It has had nowhere to show since the old roster went.
- **A portrait that can't be made** shows the plain grey head-and-shoulders silhouette the old roster used.

Places and sizes come from `RosterLogic.fit` and `slot`, the crown from `RosterLogic.leader`, and every move from its
spring.

**Sizes.**
- **Computer:** up to 25 round heads in 767 units, as the mock's row (1150 px at 1920). They slide together and grow
  as fighters fall, never past their size at 17. The knockouts sit in a tab that is part of the ring.
- **Phone:** heads of 24 px, 30 apart, with no knockout tab (it would be under the text floor). Up to nine heads show;
  past nine the row shows the nine nearest you and a "+N" tab of the same size with the rest's count (Question 6 offers
  "STANDING 18 / 25" instead).
- **At 5 or fewer** (the mock's code and line 1308): cards.
  - On a computer: 132 x 41 units with the head, the name and the knockouts.
  - On a phone: 77 x 40 px in the shared row, with the head and the name cut to fit.
  - The row pops in once as it reaches the step and settles a quarter bigger and further apart: "no red, no glow, no
    beating".

**States, and how each looks.** The ring is a 2-unit `line.300` outline round an ink disc.
- **In the round:** the head in its ring.
- **Yours:** a 3-unit ivory outline instead.
- **Leader:** an ivory crown sitting on the ring's top, bobbing slowly. Nobody wears it before the first knockout; a tie
  goes to whoever got there first.
- **Your Bloodlust toward them** (my proposal, Question 4): a thin inner ring fills clockwise from the top, stone while
  filling and yellow when full.
- **A finisher open on them:** the piece lifts 6 units and its inner ring pulses yellow twice a second. If several are
  open, the one G would take lifts 10.
- **Knocked out:** a red cross is drawn over it in 0.15 s; it sinks and fades in 0.3 s, and the row closes up.
- **Left the game:** it fades without a cross.
- **Spectators' row:** the same heads; your piece isn't there, because you are out.

The crown and the lift are inside the row's measured reach (y 2 to 54 on a phone), so neither leaves the screen.

**Needs.** Knockouts per fighter (section 8).

**Unsure.** Whether 24 px heads read on a phone in daylight on the snowy map. That is the first thing the Studio visit
shows.

**How to judge it.**
- In a round with bots, the row turns into cards at 5.
- The crown follows the leader.
- A knocked-out fighter is crossed out and the row closes up.
- A bot removed by an admin fades without a cross.

### 6.3 The last players

**What it is.** When the count reaches 5, 4, 3 and 2, a banner: "5 LEFT", "4 LEFT", "3 LEFT", "FINAL 2". It sits in
the first small-sign slot on a computer and in the shared row on a phone, before the cards take that row. It holds
1.8 s and slams in and out.

**Looks.** An ink plate with ivory lettering, the number part of the word. "Deeper at 3 and 2" (line 1313) is drawn as
a 3-unit ivory outline instead of 2, never as a darker face.

**How to judge it.** Knock bots out one by one with the admin panel: each shows once.

### 6.4 The countdown and TUSSLE!

**What it is.** As you drew it (lines 1163-1175, 1311).
- During Starting, a plain white number appears out of thin air in the middle of the screen: 270 units tall on a
  computer (a bit over a third of the height), 110 px on a phone. It settles, then swells and is gone.
- Then TUSSLE!, white with its red block shadow (your 11-25 pick), each letter slamming in 45 ms after the last, the
  word a little tilted.
- No frame, lines, pills or confetti.
- TUSSLE! is 440 x 130 units on a computer and 190 x 66 px on a phone, which keeps it off the buttons.

**Timing.** Starting is 4 s and the fight begins at CountdownEnd.
- The round change (6.17) fills the first 0.8 s.
- 3, 2 and 1 come a second apart from CountdownEnd minus 3 (`countBeat`; a number first seen late is skipped,
  `countLate`).
- TUSSLE! shows the moment the phase turns Fighting, when the server lets go of the hold. It never says go before you
  can move.

**Sound.** None until the UI sound plan is answered (section 7).

**How to judge it.** On two clients the numbers land together, and TUSSLE! appears exactly as movement comes back.

### 6.5 The small signs

**What they are.** Short signs that slide in from the left, hold about 2 s and slide out:
- the last players (6.3);
- ULTIMATE READY (6.9);
- ARENA CLOSING: kept but dormant, since the live round never shrinks;
- TRAINING AREA and LOBBY AREA, when you walk into one;
- the AFK toast, "AFK: you'll sit out the next round" (on a phone "AFK: you'll sit out a round");
- the quest toasts (6.16);
- "Press SPECTATE to watch" once, when you are knocked out.

**Where.** On a computer up to three stack, two after a round. On a phone they take their turn in the shared row, one
at a time, after anything with a higher place in its order.

**Looks.** A leaning ink plate with ivory lettering. ARENA CLOSING is a red plate with an ivory "!". Toasts are stone
lettering.

**How to judge it.** Two signs at once never overlap, and on a phone the second waits.

### 6.6 The feed

**What it is.** One line per knockout, top right, with no plates (line 1318), in the mock's words; HudLogic's
"knocked out" becomes the mock's "KO".
- **A knock:** "KAIRO KO BOT ROOK", the names ivory and KO ivory bold.
- **A fall:** "BOT DOCK FELL", FELL in stone.
- **Someone leaving:** "ZED LEFT", LEFT in stone.

**How much shows.** Four lines on a computer, names cut to 8 letters and "...". One line on a phone, names cut to 6.
Each line leaves after 6 s, sinking and fading; a new one pushes the oldest out.

**Yours.** A line where you are the attacker or the victim gets the ivory outline round its lettering.

**How to judge it.** Every ring-out appears with who did it, and the longest names stay inside the column.

### 6.7 Name tags, and lock-on

**Name tags** (line 1369). Over other fighters near you, the name in ivory lettering at the floor. The mock's dot in the
fighter's colour waits on Question 1. My proposal for cost, from the vault's note on overhead tags: only fighters within
60 studs and on screen, at most six, nearest first, plus your lock-on target.

**Lock-on.**
- **The round reticle on the target's body,** whose rules are in `Core/LockOn`, comes back as it was: "stays as it is".
- **Above the target:** an ivory chevron, their name, and a thin leaning bar filled by their stagger (`HT_Stagger`,
  0 to 100): ivory fill on an ink track. The mock's orange waits on Question 1.
- **The candidate** you are looking toward but haven't locked gets only a faint chevron outline.
- **On a phone,** the "Lock on" button in the cluster replaces Roblox's grey circle. Its ring is yellow while you are
  locked on.

**How to judge it.** Locking shows the reticle, chevron and bar. Hitting the target fills the bar. The candidate and
the locked target look different.

### 6.8 Your moves

**Computer.** Six chips in one row at the bottom right (section 5), each a round ink face with its icon and its key in an
ivory cap with ink lettering. Q and E have the skill's name under them. CONTROLS sits above Punch.

**Phone.** The eight buttons in section 5, with no keys. They replace Roblox's grey circles: each action stops asking
Roblox for one.

**How combos work on them** (`Core/ComboInput`): every move fires on the press, and a combined move is a second press
while the first is young. So on a phone:
- the uppercut is Punch then Jump, two taps of one thumb;
- the dash punch is Punch then Dash, or Dash then Punch;
- the slam is Jump then Punch in the air;
- the propulsion is Dash in the air.

Only **the counter** (M1 while blocking) needs two buttons held together: Block, then Punch while Block is still down.
Both are under the right thumb (Question 5).

**States, and how each looks.**
- **Ready:** the interim plate face `ink.800`, an ivory ring, the icon ivory.
- **Cooling** (the dash, a skill): the ring's remaining part is ivory and its drained part stone, draining clockwise.
  The icon dims to stone and the seconds left show over it in ivory (`HudLogic.cooldownLeft`).
- **A combined move cooling:** the uppercut (2.5 s) drains a thin inner arc on Jump, a counter (0.9 s) one on Block.
  Jump and Block themselves stay ready.
- **Ready again:** the ring flashes yellow once, and the piece pops a little past full size and back.
- **Can't use** (stunned): the face goes to the panel tone `ink.900`, the icon to locked `stone.500`, a red slash
  crosses it, and a named button's name becomes the reason in red, "STUNNED". The red slash and the grey icon are
  what tell it apart; the face alone would not. `HudLogic.actionState` decides this; a cooldown always shows over it.
- **Pressed:** the piece squashes, and an ivory stripe slides across it.
- **Held** (Block): the face turns ivory and the icon ink, for as long as it is held.

**How to judge it.**
- Every cooldown is readable at a glance, coming ready is noticed without looking, and a stunned player sees why.
- On a phone every combo except the counter can be done with one thumb.

### 6.9 The ultimate

**How it works** (`UltimateService`):
- Bloodlust builds toward each fighter separately. When it is full toward someone, `HT_UltReady` turns on.
- A strong launch, knockback or slam-down on a fighter you are full toward opens a finisher window on them
  (`UltimateWindow`). G inside the window starts the ultimate.
- With several open, G takes the one the camera aims at.
- In the lobby's free practice every meter counts as full.

**The pieces,** as lines 1314 and 1315 draw them:

1. **ULTIMATE READY:** when `HT_UltReady` turns on, a sign slams in with the key in it ("ULTIMATE READY  G"; on a phone
   the button's icon in place of G). It isn't shown in practice.
2. **The badge:** while it waits.
   - **Computer:** a yellow badge "ULT READY  G" breathes slowly above CONTROLS. Its second line says whom, from
     `BloodlustState`: "ROOK", "2 FIGHTERS", or "PRACTICE" in the lobby.
   - **Phone:** the ultimate button appears with a yellow ring and breathes. Its name says whom: the name cut to 8
     letters, "2 READY", or "PRACTICE".
3. **PRESS:** when a window opens, the badge reads "PRESS  G" (on a phone the name reads "NOW"). A white line runs out
   along the badge's bottom edge, or round the button's ring, over the window's seconds. With several open, the second
   line names the fighter G will take, and the row lifts that one highest. Turning the camera changes it.

**States, and how each looks.**
- **Nothing full:** nothing. On a phone the button's place is empty.
- **Ready, one:** the yellow badge or ring, breathing, with the name.
- **Ready, several:** the same, with "2 FIGHTERS" or "2 READY".
- **Ready, practice:** "PRACTICE", no sign.
- **Window open:** PRESS or NOW, and the line running out.
- **Several open:** the same, with the aimed name.
- **Closed unused:** the line reaches its end, and it goes back to ready.
- **Used:** it pops out, and the cutscene takes the screen (it hides the HUD and gives it back).

**How to judge it.** Earning it shows the sign, then the badge with the name. A strong hit turns it to PRESS with the
line. With two open, the name follows the camera.

### 6.10 The clash

**What it is,** for the two fighters in it only (line 1324):
- "MASH M1!" (on a phone "MASH PUNCH!") over a leaning bar, at the size and place in section 5;
- your share of the bar, from `HT_ClashScore`, is ivory and theirs `ink.700`, so the split is ivory against dark;
- an ink disc in the middle with the seconds left in ivory.

**At the end** (`ClashEnded`), one banner for 1.2 s, the three told apart by word and size:
- "YOU WIN!" in big ivory lettering;
- "YOU LOSE" in stone;
- "TIE" in stone, smaller.

A clash ended any other way (cancelled, or the other fighter gone) shows no banner: the bar sinks. Bystanders see nothing
on screen; the clash's effects in the world show it. The mock's gold, slate and purple wait on Question 1.

**Why in your character's box.** Both fighters are locked face to face, mashing. It is a stated exception.

**How to judge it.** You can see who is ahead and how long is left, and the result reads at once.

### 6.11 Speed and stagger (Question 7)

The mock's dial showed the meter that went on 12-06. The interim speed bar stays on a computer, exactly as it is, and
hides while you are out. On a phone there is no room for it (section 5). Nothing more until you answer.

### 6.12 CONTROLS

**Where.** A chip "H  CONTROLS" on a computer, above Punch.

**What H does.** It opens CONTROLS as a panel like KITS: the world dims, it's the only thing open, and H, Escape or a
press outside closes it. The mock drew a small see-through panel. Fifteen rows at the floor are too tall to float beside
the fight without covering the feed, the row or the player list, and a press outside to close would punch.

**Its rows,** each with the key in an ivory cap and what it does:

| Key | Does |
|---|---|
| Click | Punch |
| Space | Jump |
| Shift | Dash |
| F | Block |
| Q | your move, by its name |
| E | your attack, by its name |
| Space in a punch | Uppercut |
| Shift in a punch | Dash punch |
| F, then Click | Counter |
| Click in the air | Slam |
| Shift in the air | Propulsion |
| G | Ultimate, when it says PRESS |
| Ctrl | Shift lock |
| Alt | Lock on |
| H | Controls |

**Not shown** on a phone or a gamepad (6.19).

### 6.13 Spectating

**The button.** SPECTATE is on the strip (line 1407: a lobby tool), there for anyone not fighting. When you are knocked
out, "Press SPECTATE to watch" shows once.

**The panel.** Pressing SPECTATE opens it: at the bottom left on a computer, in the shared row on a phone. It holds:
- one mode button showing the current view, "MY VIEW" or "FIGHTER POV", with ON in yellow;
- previous;
- the name of whom you watch;
- next.

The rules are `Core/Spectate`'s: FIGHTER POV only exists while a round is fought, and previous and next go round those
still in.

**States, and how each looks.**
- **MY VIEW:** you control your own avatar in the lobby. The name slot says "YOU", the arrows are stone.
- **FIGHTER POV:** the arrows are ivory, the name is the fighter's, the moves hide.
- **The watched fighter is knocked out:** the view moves on, and the name pops.
- **The round ends:** the panel sinks and you are in MY VIEW.

**How to judge it.** This needs two players (section 10). Knocked out while the other still fights, you can press
SPECTATE, watch them, step through the fighters and come back.

### 6.14 The round's end, inside its 6 seconds

- **0 s:** "ROUND OVER". At 1.5 s the winner's line takes its place.
- **Payout, if you were paid:** it shows from 1.5 s. Its lines count up from 0, 0.25 s each (on a phone they take turns,
  0.3 s each). The total holds until 4.0 s, and the card sinks by 4.2 s.
- **4.2 to 5.8 s:** at most one quest toast.
- **6.0 s:** the round change (6.17) carries everyone to the lobby. Any further toasts follow there, after the change.
- **The moves hide** from the round's end.

### 6.15 The payout (my proposal; not on the mock)

**What it is.** `CoinsEarned` arrives only for a player who was paid, with the server's own lines. The card is an ink
plate with the interim's ivory coin ring.
- **Computer:** the lines in two rows beside the total, e.g. "Played 5 · 12 hits 12" over "1 ring-out 10 · Win 30",
  and "+57" in large ivory lettering.
- **Phone:** the lines take turns in one place ("Played +5", "12 hits +12" ...), then the total.

The KITS panel's Coins number changes as the total lands. No payment, no card.

**How to judge it.** A paid round shows every line and the right total. A round with no hit shows nothing.

### 6.16 Daily quests

**What it is.** Your clipboard (line 1337): a board, a clip and a sheet. It holds three rows, Easy, Medium and Hard, each
with its words, a tick box and its count: "2 / 3" for rounds, hits, ring-outs and wins, "1:20 / 3:00" for practice time.
- It opens from the DAILY button, and from the notice board's prompt in the lobby.
- It follows the interim panels' rules: the world dims, one open at a time, press outside to close, the mouse freed.
- On a phone it is 300 x 240 px, with its CLAIM buttons 44 tall.

**States, and how each looks.**
- **Not started:** count 0, an empty ivory tick box.
- **In progress:** the count, box empty.
- **Done:** the box ticked yellow, and a CLAIM button with a yellow face and ink lettering.
- **Claimed:** the row in stone, "CLAIMED".
- **All claimed:** only the foot line, "New quests in 6 h".
- **Not loaded yet:** "Loading quests" in stone.
- **The DAILY button:** a yellow dot while a quest waits to be claimed.

**The toasts.** A quest finishes only at a round's end or in practice. On a computer the server's own line shows in a
sign: "Quest done: Win a round  ·  claim it at the board", and "+60 Coins from yesterday's quests" on joining. On a phone,
whose row is narrower, the client writes the short form from the board, "QUEST DONE: PLAY 3 ROUNDS". Never mid-fight.

**How to judge it.** Finishing a quest shows the toast after the payout, then the dot. CLAIM pays and greys the row.

### 6.17 The round change (S6)

**What it is.** Your pick of 11-26 (line 606): "the camera rises through a layer of painted clouds at three depths (far
ones small and slow, near ones big, soft and fast). At the change the clouds cover part of the screen and the rest is
softened, never all of it. About 0.8 seconds, and nothing stops at the change." It is used at the round's start and its
end, and replaces the map-swap fade.

**How it is made.**
- **The camera's rise** is keyed in Blender on a timeline, pose by pose with curves, and carried into the game as a
  camera track, by your art rule. Nothing about the camera is typed in a script.
- **The clouds** are three layers of pictures passing the screen at their own speeds while the map changes behind them.
  - **First choice:** VFX Studio's catalogue lists 28 cloud pictures, among them a volumetric storm cloud (an 8 x 8
    flipbook, 11355845008). I'd put the likely ones on one sheet for you to pick from.
  - **If none fits:** I write you a request (three soft-edged cloud layers with alpha, about 1024 px each, one per
    depth) rather than make them.
  - **Taste evidence:** your "clouds realistic, not cartoon" was said about smoke and dust, not this piece, so it is
    only a hint: soft masses, not round puffs.

**How to judge it.** At the start and end of a round, the camera rises, the clouds pass, and the world changes behind
them in under a second, never fully dark.

### 6.18 The tutorial

**Today.** Off. Its "done" is forgotten every session, and its steps teach moves that are gone.

**The steps,** in the lobby's own zones. Each step is one verb, finished only by the server system that knows it:

| # | Computer | Phone | Finished by |
|---|---|---|---|
| 1 | "WALK TO THE DUMMIES" | same | LobbyService: you enter the dummy row |
| 2 | "PUNCH A DUMMY 3 TIMES" | "TAP PUNCH 3 TIMES" | CombatService: three confirmed hits |
| 3 | "PUNCH, THEN SPACE" | "TAP PUNCH, THEN JUMP" | CombatService: an uppercut |
| 4 | "DASH WITH SHIFT" | "TAP DASH" | MoveService: a dash |
| 5 | "BLOCK ITS PUNCH" | "HOLD BLOCK" | CombatService: a confirmed block. During this step only, one dummy throws a slow punch at you every 3 s |
| 6 | "USE YOUR MOVE: Q" | "TAP YOUR MOVE" | AbilityService: the kit's mobility skill |
| 7 | "KNOCK THE BOT OUT" | same | LobbyService: the 1v1 bot arena's ring-out |

**The rounds while you learn.** A player in the tutorial sits out rounds, as AFK does, until they finish or skip. Then
they are simply in the next one, and the strip shows "NEXT ROUND 0:12". Without this, the 15 s intermission would pull a
new player into a fight mid-lesson.

**Existing players.** "Done" is saved in the profile. A profile that already has a quest board, or Coins other than the
starting 1000, counts as done, so nobody who has played is sent through it, and the bots don't ignore them.

**The look** (line 1375):
- **The banner:** "3 / 7  PUNCH, THEN SPACE", with SKIP, a 44 x 44 button, at its right end. On a phone its second line
  is the hint.
- **The hint:** from `Tutorial.advice`, "Get closer", "Face the dummy" or "Wait for the dummy", in stone.
- **CLICK NOW!:** on a computer it takes the CONTROLS chip's place while the tutorial runs. On a phone, the button to
  press pulses with a yellow ring, since there is no room for the words beside it.
- **A finished step** ticks off with one pop.

**Needs.** The steps rewritten in `Core/Tutorial` with its spec, "done" in the profile, the sitting-out rule, the step-5
punch and the signals, then the switch turned on.

**How to judge it.**
- A fresh profile is told what to do within 20 s, and within about a minute has punched, uppercut, dashed, blocked, used
  its move and knocked the bot out, without being pulled into a round.
- SKIP works and is remembered.
- An old profile never sees the tutorial.

### 6.19 Gamepad

The computer layout, with the caps showing the gamepad's own button glyphs and no CONTROLS chip. The device is chosen by
the last input used, never by `TouchEnabled` (vault rule).

### 6.20 Settings

The interim settings panel gets the **Fighter row** switch back. The `roster` setting is still saved for every player.
Off, the strip shows "STANDING" through the fight. Reduced Motion: Question 9.

## 7. Icons, art and sound

**Icons.** Every icon is a flat single-colour silhouette drawn in ivory: Punch, Jump, Dash, Block, Lock on, the ultimate,
the 16 skills, the crown, the chevron and the clipboard.
- **Made in Blender,** with the Blender MCP: each drawn as a Grease Pencil stroke drawing or a flat mesh, rendered at
  256 px as white on transparent. None is drawn by a script.
- **The existing coloured punch, dash and jump pictures** are replaced the same way, so no icon carries a colour.

**The clouds.** From VFX Studio's catalogue first, or a request to you (6.17). **The camera rise** is keyed in Blender
(6.17).

**Sound.** The HUD calls sound roles of its own (a countdown beat, TUSSLE!, a knockout, ULT READY, PRESS, a clash's end,
the payout's ticks, a quest done, a press). These stay empty until the UI sound plan is answered. The rejected
synthesised sounds are never played by the HUD.

## 8. What the server needs

- **Knockouts per fighter.** RewardService already counts each fighter's ring-outs. It would also set them on the fighter
  as `HT_KOs`, cleared at Starting, so a late joiner and a spectator see the same numbers.
- **The tutorial** (6.18): the steps, "done" in the profile and its rule for existing players, sitting out while
  learning, the step-5 punch, and the signals.
- **The player list on a computer:** hidden by the client while you are in a round or watching one. That is client only.
- **Nothing else.** The clash, the ultimate, the payout, the quests and the round state already send what is needed.

## 9. What must be preserved

- **The interim controls.** The strip, kit panel and settings panel, and their rules: one panel at a time, the dim, press
  outside to close, the mouse freed through `ShiftLockController:FreeMouse`. The changes are:
  - on a phone, the strip folds in a fight and stands in three columns in the lobby;
  - DAILY and SPECTATE are added;
  - the Fighter row switch comes back.
- **Other people's pieces:** the admin panel, and spicycaik's class list, sound picker and shift-lock dot.
- **The interim speed bar,** exactly, on a computer.
- **Effects and their settings:** the big-hit flash and its setting; screen shake's setting.
- **Cutscenes.** They hide the fighters' HUD and give it back, so the new HUD is ordinary ScreenGuis.
- **Roblox's chat.**

## 10. Studio time

1. **No Studio:**
   - the pieces and controller, on `HudLogic`, `RosterLogic`, `Core/LockOn` and the interim look module;
   - new pure rules with specs: the phone row's "+N", the shared row's order, the round-end timeline, and the clock
     format;
   - `HT_KOs` and the tutorial with their specs;
   - the icons in Blender;
   - the cloud sheet;
   - the camera rise keyed in Blender;
   - `layout_check.py` re-run after any change of size.
2. **Studio, one visit of about 45 minutes,** after the first complete example (section 12):
   - measure Roblox's top bar, chat window and player list, and re-run the script if they differ;
   - check the fonts;
   - run the `roblox-ui-pipeline` checker, which runs inside Studio, at five sizes;
   - capture every state of this plan at 667 x 375, 844 x 390 and 1920 x 1080 in a round with bots;
   - a local server with two players, because a round ends when no player is left, for spectating and a clash between
     players;
   - the tutorial from a fresh profile and from an old one;
   - the HUD's frame cost in a full round, shown and hidden.

   Then the window is closed.

## 11. Questions for you

1. **The look.** "Drop kit colours" and "yellow is the one on colour" were said about the interim controls. Do they hold
   for the fight HUD too, as this plan assumes (no fighter colours on the row, feed, clash or banners)? Or do you want
   your mock's colours here: fighter colours, your colour on your banners, gold YOU WIN!, the mock's Lilita One and its
   printed plates?
2. **The row's frame.** Your 11-18 rule gave each frame's band the fighter's class colour (`Config/RosterFrames`).
   With question 1 it either stays (and bots, which have no class, need one) or becomes the plain ink ring.
3. **Names on the phone's buttons.** All eight can't be named under at 667 x 375. This plan names the four that change
   (the two skills, the ultimate, lock-on). Or every button with an icon only, and the skills named in CONTROLS?
4. **Your Bloodlust on the row** (my proposal): the inner ring filling toward each fighter, or only the badge's name?
5. **The counter on a phone.** It needs Block held while Punch is pressed, both under the right thumb. Is that fine (some
   players will use two fingers), or do you want something else for phones? The controls are yours to design.
6. **The phone row past nine fighters:** the nine nearest you and a "+N" tab, or "STANDING 18 / 25" until nine are left?
   And is the cards' step 5 (the mock's code) or 8 (one caption)?
7. **Speed and stagger in a fight:** the interim speed bar on a computer only, as now; or the mock's dial for speed with
   the stagger tag?
8. **The ultimate's name card:** left out, as kits-7f took the cutscene banners out?
9. **Reduced Motion:** the HUD already follows Roblox's own setting (`HudMotion.reduced`). Enough, or a switch in our
   settings too?
10. **The lobby menu, the Classes summon and the Coin shop:** later, in their own plan?
11. **Roblox's player list on a computer:** hidden while you are in or watching a round, so the feed has its place, and
    back in the lobby?

### Your answers (2026-12-07)

- **Question 1:** "yes drop kit colours". No fighter or kit colours anywhere in the fight HUD; the look and the colour
  meanings are section 4's as written. My reading, which follows from it: Question 2 is answered too, so the row's frame
  loses its class-colour band and every fighter gets the plain ink ring with the `line.300` outline.
- **Question 3:** "names on four buttons". On a phone the two skills, the ultimate and lock-on carry their names; Punch,
  Jump, Dash and Block carry their icons only, as section 5 has it.

## 12. My suggestions

- **Show you one complete example first:** the top strip, the fighters' row, the feed, the small signs and the
  countdown, working in a real round on a small phone and a computer. Then the rest without stopping.
- **Questions 1 and 3 decide the most.**
- **Count knockouts on the server.**

## 13. How to judge it (your acceptance check)

Play a round with bots, and with a second player if you can, on a computer and on a phone if you can.

1. Between rounds the strip shows the next round's seconds as a clock, and nothing during the start.
2. The white numbers count down and TUSSLE! slams in the moment you can move.
3. You can see who is left, the crown on the leader, and cards at 5 with one pop.
4. 5, 4, 3 LEFT and FINAL 2 each show once.
5. Every knockout appears in the feed with who did it. FELL and LEFT read differently, and yours are outlined.
6. Earning your ultimate shows the sign and the badge with the name. A strong hit turns it to PRESS with the line, and
   with two open you can see which one G takes.
7. In a clash you see who is ahead and the seconds, then the result.
8. Knocked out, you are told to press SPECTATE, and can watch and step through the fighters.
9. At the end: ROUND OVER, the winner, your payout, a quest's toast, all inside the six seconds.
10. Nothing covers your character or anything else, at the sizes in section 5.
11. On a phone every move has a button for your right thumb, every combo but the counter is one thumb, and nothing sits
    where your left thumb moves.
12. A new account is taught in about a minute without being pulled into a round, and an old account never sees the
    tutorial.

## 14. What I'm unsure of, and what I couldn't check

- **Roblox's own UI.** The top bar's height and buttons, the chat window and the player list are taken from notes and
  general knowledge, not measured. The script is re-run when they are.
- **Text widths** are estimates at 0.55 em a character, the widest likely, in fonts not yet chosen.
- **Readability and comfort:** whether 24 px heads read in daylight, and whether eight buttons are comfortable. The
  script proves fit, not comfort; a real phone judges that.
- **The tablet** (1024 x 768) is laid out by the same anchors but isn't in the script.
- **Whether VFX Studio's clouds look painted.**
- **Whether hiding Roblox's player list in a round is acceptable to players** (Question 11).
