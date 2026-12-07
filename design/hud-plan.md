# The fight HUD: design plan, third version (2026-12-07, for the owner's review, nothing built)

## 0. Why there is a third version

Two versions of this plan were failed by the independent reviewer and thrown away, not repaired.

- **Version 1** was written from the mock's summary and my own picture of a fight. It dropped about fifteen pieces you
  designed without saying so, and said things about the game that the code contradicts.
- **Version 2** went through the mock board by board, but not through what changed in the game that same day. It
  built on the charged punch you had just removed, used the kit colours you had just dropped from the controls ("Drop
  kit colours"), and leaned on sounds that only ever existed as stand-ins in the mock's web page. It also placed the
  pieces one by one in prose, so its sums never closed: cards wider than their row, signs touching, a clash bar on the
  buttons, and a phone question to you that was a false choice.

What is different this time:
- Before any prose, I read every decision from the last two days that touches these screens, and checked every fact in
  the code (section 2).
- Every piece is a rectangle in a small script, `design/hud/layout_check.py`, that checks every pair of pieces in nine
  phone scenes and five computer scenes, at both phone sizes and both computer sizes. It reports **0 failures**. Its full
  table is `design/hud/layout_check.txt`. Every position in this plan comes from it, not from my arithmetic.

## 1. What is wrong now, and how to tell

On 12-04 you had all the old UI removed: "delete ALL the ui currently in the game ... we're rebuilding it". On 12-06 you
asked for interim controls, and got the strip (KITS, SETTINGS, AFK), the kit and settings panels and a speed bar.
Nobody has built the fight's own screens since.

How to tell: start a round with bots in Studio. The only things on screen are the strip, the speed bar and Roblox's
grey default touch circles. Each of the following is sent by the server today, and nothing draws it:

- **The round's phase and countdown.** `ReplicatedStorage.HT_RoundState` carries Phase, Round, Alive, Total,
  CountdownEnd, Paused and Winner. The only reader left is the admin panel.
- **Who knocked out whom.** The `RingOut` remote is fired to everyone with the victim, the attacker or nil, and
  "knocked", "fell" or "left". Nothing listens.
- **Your Bloodlust and the finisher.** `BloodlustState` lists your Bloodlust toward each fighter, `HT_UltReady` says one
  is full, and `UltimateWindow` says a finisher just opened. A new player can never find out that G exists.
- **The clash you are in.** `ClashStarted`, `HT_ClashScore` and `ClashEnded` arrive, and clashes are on
  (`Clash.Enabled`). `ClashController`'s header says the contest bar went with the old UI and "the new HUD brings its
  own". Today two players mash M1 with no bar, no seconds and no result.
- **What a round paid you.** `CoinsEarned` arrives and is not shown.
- **That you are out and can watch.** `HT_Eliminated` and the `HT_Fighter` tag still work, and the rules survive in
  `Core/Spectate`, but there is no Spectate button any more.
- **Your lock-on target.** `LockOnController` still selects one; its header says the marker went with the old UI.
- **Your daily quests.** `QuestState` arrives with its toast line, and the notice board's prompt opens nothing.
- **A tutorial.** It is switched off and out of date (section 6.18).

## 2. The facts this plan rests on (read on 2026-12-07)

**Your decisions from the last days that bind these screens:**
- **"Drop kit colours"** (12-06), said about the interim controls: no kit colours, no coloured emblems, and the coin
  drawn as an ivory ring. The interim look module, `Ui/InterimHud`, says so in its header. The session review of that
  piece, `56 Field Notes/Session Review - Haymaker interim controls UI (2026-12-06).md`, records it as decided for
  that piece.
- **Yellow (`coral.500`) is the one "on" colour.** That review records it as a rule for game UI in Haymaker.
- **The charge is gone** (`design/no-charge-plan.md`, 12-06): "remove the charging boost". A held punch is thrown on
  release, no stronger. What stays, in your words, is "the hold to combine keys": hold Punch, then press Space for the
  uppercut, or hold Punch and press Shift for the dash punch.
- **The UI's sounds.** You turned down the game's 18 round and menu sounds ("too retro", "not exciting"). The
  replacement set is a plan of its own, `design/ui-sounds-plan.md`, still waiting for your answers. The mock's "sound
  mix I" was made inside the web page as a stand-in for the feel, so it is not real sound in the game.
- **Eclipse is dropped** (12-06): anything animated or any camera move is keyed in Blender. Roblox plugins are only
  for pulling ready-made pictures and meshes.
- **The keys since 12-06** (`design/run-and-keys-plan.md`): Shift dashes, Q is the kit's mobility skill, E its attack
  skill, F blocks, G uses the ultimate, Space jumps.

**The code, as it is:**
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

  The longest names ("Claw Drag", "Frostbite", "Gale Step") are about 60 px at 12 px.
- **Kit colours.** The `Tokens` class colours cover seven kits and the base. The Boxer, the free starting kit, has none.
- **Bots have no kit.** Each wears a shirt dealt from eight colours, so that no colour reads as a team.
- **The rules already exist for most of this:**
  - `Core/HudLogic`: the top strip's words, the countdown's beats from server time (`countBeat`, `countLate`), a feed
    line's words, and a tile's state and cooldown.
  - `Core/RosterLogic`: the row's tile size and places (`fit`, `slot`), the crown (`leader`, with the same tie-break
    as before), and the eased and spring motion.
  - `Config/RosterFrames`: one frame style ("Poster"), whose coloured band is the fighter's class colour. That was your
    rule on 11-18, and it now meets "Drop kit colours" (Question 2).

  This plan reuses all of them. It writes no rule twice.
- **The payout** (`Core/Payout`, `Abilities.RoundPay`):
  - The lines: "Played" 5, "N hits" at 1 each up to 25, "N ring-outs" at 10 each, "Win" 30.
  - A round with fewer than 2 fighters, or a player who landed no hit, pays nothing, and no message is sent.
- **The quests** count only at a round's end (rounds, hits, ring-outs, wins), or in the lobby's free practice
  (training time). `QuestState` brings a line for the toast.
- **Rounds.** A round ends with no winner once no real player is left (`EndWhenOnlyBots`). It ends the moment one
  fighter is left standing, so the mock's "LAST ONE" never has a moment to show.
- **Training.** The old training arena is switched off (`Training.Enabled` false). Practice happens in the lobby's
  four zones (`LobbyService`): the dummy row, the clash dummy, the 1v1 bot arena, which scores ring-outs
  (`watchRing`), and the recovery cliff.
- **The tutorial.** It is switched off (`Tutorial.Enabled` false). "Done" is kept in memory only. Its steps still
  teach "propel" and "fast". The bots leave a player alone until that player is done.
- **Lock-on** has a touch button today (Roblox's grey circle).
- **The dash** has a cooldown since 12-06.
- **The ultimate's name card.** `UltimateController` hides every screen except its own during a finisher, and its
  comment records that the "ULTIMATE" banners over the cutscene were taken out because every reference hides its HUD
  (kits-7f).

## 3. The inventory: every piece on the mock, and what happens to it

| Mock piece | Decision |
|---|---|
| Top strip: "NEXT ROUND 0:08"; the standing count with the row switched off | Keep. Add "PAUSED 0:12" (admin hold, new since the mock) |
| "LAST ONE", "ROUND OVER" in the top strip | ROUND OVER kept. LAST ONE dropped: the round ends the moment one is left (code) |
| Fighters' row: heads, then cards at 5 or fewer, the last 5 bigger with one pop, the crown, your white edge, the red cross | Keep. The step is at 5, as the mock's code and two captions say (one caption says 8: Question 6) |
| Knockouts on each piece | Keep (needs one server attribute, section 7) |
| "5 LEFT" to "FINAL 2" under the row in your colour; FINAL TWO red in the top strip | Under-row banners kept, without colour (Question 1). The top-strip FINAL TWO dropped: the same news twice |
| The countdown, white numbers, TUSSLE! white on red | Keep |
| Small signs under the row: toast, TRAINING AREA, LOBBY AREA, ARENA CLOSING, SPECTATING | Keep. ARENA CLOSING kept but dormant (the live round never shrinks) |
| Feed, top right, names in their colour, four rows | Keep, without colour (Question 1); two rows on a large phone, one on a small one |
| Name tags (white lettering, a dot in the fighter's colour) and lock-on (chevron, name, an orange stagger bar) | Keep, without the dot and the orange (Question 1) |
| Speed dial with the stagger tag | The meter it showed is gone (Question 7) |
| Ability buttons: ready, cooling, can't use (red slash, the name becomes the reason) | Keep, all states |
| Punch, Jump, Q, R and the ultimate on a phone, each named under it | Keep the buttons; add Dash, Block and Lock-on; names under all eight do not fit (Question 3) |
| ULTIMATE READY banner; the ULT READY badge; PRESS and the running line | Keep |
| Your class's name card as the ultimate starts | Dropped: later decision kits-7f (Question 8) |
| Clash: MASH M1!, the bar, the seconds, YOU WIN! / YOU LOSE / TIE | Keep, without colour; "MASH PUNCH!" on a phone |
| Big-hit flash | Already in the game: keep as it is |
| CONTROLS chip and panel | Keep, today's keys |
| Spectate: a lobby tool button; the panel with MY VIEW / FIGHTER POV, previous, who, next | Keep both |
| Round change S6 | Keep; replaces the map-swap fade (section 6.17) |
| Settings: Fighter row switch; Reduced Motion | Fighter row kept; Reduced Motion: Question 9 |
| Tutorial banner, hint, SKIP, CLICK NOW! | Keep the look; steps rewritten (6.18) |
| Daily quests clipboard | Keep |
| Lobby menu bars, Gems, level, the Classes summon, Shop, Inventory, Ranked | Not in this plan (Question 10) |
| Stats line, the Bots button (F8) | Developer-only, as today |

## 4. The look

Two of your decisions decide the look between them: the mock's picks (11-22 to 11-26) and the interim controls'
(12-06), which are later and which you use today. This plan follows the later ones, and keeps from the mock everything
that doesn't clash with them. If you want the mock's look instead, that is Question 1, and only the colours and fonts
in this section change. The layout and the states don't.

**From the interim controls, as they are:**
- the plates: a flat dark face and a 2-unit lighter outline;
- the tokens and the one meaning each colour has;
- the dim, and press outside to close;
- the fonts, Oswald for the big words and Titillium Web for the rest (Question 1 asks about Lilita One);
- no kit colours anywhere.

**From the mock:**
- the arena lean: plates and cards lean forward like a fighting game's bars, and round buttons stay round;
- banners slam in from the left, hold, and slide out to the right, each move under a fifth of a second;
- "one spring, one hover, one press";
- "nothing just vanishes": everything sinks a little, shrinks a little and fades;
- "everything moves": a slow drift inside each plate, and a shine across the important pieces once every 11 to 17 s,
  each on its own clock;
- the countdown as lettering only;
- the last five getting bigger, with no red and no beating;
- the big-hit flash as the only thing under the HUD that fills the screen.

The mock's printed Sky brawl pattern isn't in the game. A slow drift of the plate's own outline tone stands in for it
until you decide on the print (Question 1).

**What each colour means.** These are the interim table's meanings, extended to the fight. Nothing else may use them,
and the build searches the code for every token name to prove it:

- **Yellow `coral.500` is "on, ready":**
  - the ULT READY badge;
  - a skill's ring flashing once as it comes ready;
  - your full Bloodlust ring toward a fighter;
  - a finisher open on someone;
  - the ON tab of the spectate panel;
  - a quest ready to claim.
- **Ivory `ivory.50` is text and icons.** As an outline it marks the picked or the open piece, and YOURS: your piece on
  the row, your feed lines and your side of a clash.
- **Red `danger.600` is "no, or out":**
  - the cross over a knocked-out fighter;
  - the slash over a move you can't use, and its reason;
  - the server refusing something;
  - ARENA CLOSING.

  TUSSLE!'s red block shadow is the one decoration in red. It is lettering, never on a control, and it is your 11-25
  pick.
- **Stone `stone.300` is quiet:** hints, a fighter who left, FELL, YOU LOSE and TIE, and filling Bloodlust.
  **`stone.500`** is locked.
- **Ink `ink.600` to `ink.950` and `line.300`** are the faces, edges, dim and dark text, as in the interim table.

**Not used:** kit colours, bots' shirt colours on the HUD, the gold coin, the mock's purple, orange, teal, pink and the
"your colour" banners. Every one of those fails "Drop kit colours", or a colour meaning above.

## 5. The layout

### Units, windows and zones

- **Phones are in pixels.** At the interim scale's floor (0.92), one design unit is 0.92 px on every phone.
- **Computers are in the interim HUD's design units**, 1280 x 720. The scale is 1.0 at 1280 x 720 and 1.35 at
  1920 x 1080, where the screen is 1422 x 800 units. A tablet at 1024 x 768 sits at the floor, 1113 x 835 units.
- **The windows checked:**
  - a small phone at 667 x 375, the smallest, with no notch;
  - a large phone at 844 x 390, with a notch: 47 px safe insets on each side and 21 px under;
  - a computer at 1280 x 720 and at 1920 x 1080.

  The tablet is laid out by the same edge anchors and is shot in the Studio visit.
- **Roblox's top bar** is taken as 58 px tall on a phone. That number is measured first in the Studio visit; if it is
  wrong, the script is re-run before anything is built.

The zones the script enforces:
- **Your character's box:** 35 to 65 % across and 35 to 80 % down. On the small phone that is x 233 to 433, y 131 to
  300; on the large phone x 295 to 549, y 137 to 312; on a computer x 448 to 832, y 252 to 576 units. Nothing is placed
  in it except three stated exceptions, all moments when you are held or locked: the countdown numbers, TUSSLE!, and the
  clash bar.
- **The thumbstick quarter on a phone:** x under 45 %, y over 55 %. Nothing is placed there except the countdown number,
  shown only while you are held still.
- **The safe area:** nothing outside it.
- **Roblox's top bar:** nothing under it except what is meant to sit there (the row or the top strip, beside Roblox's
  buttons, as the mock drew them).

### The phone, piece by piece (small phone 667 x 375; the large phone is the same anchors in its safe area)

| Piece | Where (px) | Notes |
|---|---|---|
| Fighters' row, 6 to 25 standing | centre x 333, y 15 to 43, 300 wide | in the top bar, heads 28 px |
| Top strip banner | centre x 333, y 14 to 44, 260 wide | in the top bar, instead of the row |
| Fighters' row, 5 or fewer | x 124 to 481, y 62 to 96 | five cards of 65 x 34, 8 apart (75 wide on the large phone) |
| Folded strip (the SETTINGS cog) | x 8 to 52, y 62 to 106 | in a fight |
| Full strip | 3 columns of 44 px at x 8 to 156, y 62 to 158 | KITS, SETTINGS, AFK, DAILY, SPECTATE; in the lobby |
| Feed | x 489 to 659, y 62 to 78 (one line); large phone two lines | names cut to fit 170 px |
| Small sign | centre x 333, y 104 to 130, 260 wide | one at a time; more wait their turn |
| Payout card | x 185 to 481, y 62 to 96 | after a round |
| Spectate panel | x 64 to 372, y 62 to 106 | when you are out and press SPECTATE |
| Tutorial banner, SKIP 44 x 44 at its right | x 164 to 464, y 62 to 106 | in the lobby |
| Tutorial hint | x 164 to 424, y 114 to 130 | under the banner |
| Countdown number | centre (333, 170), 90 x 110 | exception: you are held |
| TUSSLE! | centre (333, 168), 200 x 66 | exception |
| Clash bar with MASH PUNCH! | centre (305, 175), 244 x 56 | exception |
| Touch buttons | see below | |

**The touch buttons** sit in three columns, all right of your character's box, anchored to the safe area's
bottom-right corner. Centres are given as (px from the right edge, px from the bottom edge):

| Button | Centre | Size | Name under it |
|---|---|---|---|
| Punch | (52, 56) | 76 | none |
| Jump | (124, 48) | 52 | none |
| Dash | (190, 48) | 52 | none |
| E skill | (52, 148) | 52 | named |
| Q skill | (124, 148) | 52 | named |
| Block | (190, 148) | 52 | none |
| Ultimate | (52, 228) | 52 | named |
| Lock on | (124, 228) | 48 | named |

The cluster's leftmost edge is x 451 on the small phone and x 581 on the large one. The ultimate's top is 43 px below
the feed on the small phone (one feed line) and 17 px below it on the large one (two lines). A named button's name is 12 px lettering 4 px under it, in a box 64 px wide.

**Why the four universal buttons have no name.** A name under every button doesn't fit. I searched every grid with
names under all eight buttons, 8 px gaps, 12 px names, and nothing beside your character: none passes on the small
phone. So Punch, Jump, Dash and Block, which are the same for everyone, carry only their icons. The kit's two skills,
the ultimate and lock-on, which change and need learning, carry their names. Your mock said "each with its name under
it", so this is Question 3, with the other way out (names inside the buttons) beside it.

**What shows when.** The buttons show while you control a body: in a fight, in the lobby and in practice. They hide
during Starting until TUSSLE!, while you watch in FIGHTER POV, and during a finisher's cutscene.

### The computer (1280 x 720 units; anchored to the edges, so 1920 x 1080 is the same layout in 1422 x 800)

| Piece | Where (units) |
|---|---|
| Fighters' row, 25 heads | centre x 640, y 13 to 46, 767 wide |
| Five cards | 132 x 41 each, y 12 to 53 |
| Small-sign slots | centre x 640, centres at y 79, 121 and 163, 200 x 33 each |
| Feed | 200 wide, x 1067 to 1267, y 15 to 83, four lines |
| Q chip | centre (520, 651), 62 |
| E chip | centre (760, 651), 62 |
| Dash chip | (989, 651), 50 |
| Block chip | (1061, 651), 50 |
| Jump chip | (1133, 651), 50 |
| Punch chip | (1205, 651), 62 |
| CONTROLS chip | (1169, 593), 117 x 20 |
| ULT READY badge | (1169, 557), 153 x 27 |
| Clash bar | centre (640, 533), 373 x 60 (exception) |
| Spectate panel | centre (640, 648), 297 x 64 |
| Payout card | centre (640, 648), 373 x 60 |
| Strip | left edge, five buttons of 48 from y 259 |

The spectate panel and the payout card share the bottom centre with the Q and E chips. So the chips hide while you are
out of a round, and during Round over. Those are the only times those pieces show.

## 6. The pieces

### 6.1 The top strip

**What it is.** One banner across the top, with the words and the number together, as the mock drew it. It shows the
round's state whenever the fighters' row isn't there:
- between rounds;
- during Starting;
- through the fight when you have switched the row off;
- at the end.

`HudLogic.strip` already turns the round state into its words. The seconds are always written as a clock, 0:08, "so
they never read as one [round number]" (your note on the mock).

**States, and how each looks.** Every one is an ink plate with a lighter outline, leaning forward, with ivory lettering
unless said otherwise.
- **Waiting:** fewer than `MinPlayers`, no CountdownEnd. "WAITING FOR PLAYERS", no number.
- **Next round:** Intermission, CountdownEnd set. "NEXT ROUND 0:12". The seconds tick from the server's clock, so every
  screen counts together.
- **Paused:** an admin hold, so Paused is set and CountdownEnd is not. The plate turns to the locked stone face
  (`stone.500`) and reads "PAUSED 0:12", the number held still. Without this state, a held countdown would read as
  "waiting".
- **Starting:** the banner slides out to the right as the round change ends (6.17).
- **Fighting, row on:** no banner; the fighters' row is in its place.
- **Fighting, row off:** "18 / 25 STANDING".
- **Round over:** "ROUND OVER" slams in and holds 1.5 s, then the winner's line takes its place: "KAIRO WINS" in ivory,
  or "NO WINNER" in stone when the server's Winner is "" (no winner, or the round ended with only bots left).
- **FightEnd** (an admin's time limit) is never shown, as the server intends.

**What must be preserved.** The interim strip and its panels keep their own places.

**Unsure.** Whether "WAITING FOR PLAYERS" ever shows in a live game: bots fill a round as soon as one player is ready.
It shows in Studio's empty test.

**How to judge it.**
- Two clients in Studio show the same seconds, within one tick.
- An admin pause turns the plate grey with the number held.
- A round's end shows ROUND OVER, then the winner.

### 6.2 The fighters' row

**What it is.** The "who is left" of the game. It takes the top strip's place while a round is fought, with one piece
for every fighter still in (`HT_Fighter`):
- **Players** show their Roblox head shot.
- **Bots** show their own portrait, built on 12-03 (`Ui/BotPortrait`: the bot's head and its look piece, drawn once in
  a ViewportFrame). It has had nowhere to show since the roster went.
- **A portrait that can't be made** (its head hasn't arrived) shows the plain grey head-and-shoulders silhouette the
  old roster used.

Sizes and places come from `RosterLogic.fit` and `slot`, the crown from `RosterLogic.leader`, and every move from its
spring, exactly as the old row did.

**Sizes, with 6 to 25 standing.** Round head shots in an ink ring with the lighter outline.
- **Computer:** the row may be 767 units wide (the mock's 1150 at 1920). At 25 fighters each head is about 30 units
  across. As fighters fall the rest slide together and grow, never past their size at 17. The knockouts sit in a small
  tab that is part of the ring.
- **Phone:** the row is 300 px wide inside the top bar. Ten heads of 28 px fit. With 11 to 25 standing the row shows
  the ten fighters nearest you, plus a tab "+15" in the same shape as a head, which grows smaller as the others fall
  (Question 6 offers "25 STANDING" instead). There is no knockout tab on a phone: it would be under 12 px.

**At 5 or fewer:** a card each. On a computer, 132 x 41 units with the head shot, the name and the knockouts; on a
phone, 65 x 34 px (75 on the large phone) with the head and the name cut to fit, under the top bar. As the step is reached, the row pops in
once and settles a quarter bigger and further apart (your rule: "no red, no glow, no beating").

**States, and how each looks.**
- **In the round:** the head in its ink ring, with a `line.300` outline.
- **Yours:** the same with a 3-unit ivory outline.
- **Leader:** an ivory crown sitting on the ring's top and bobbing slowly. Nobody wears it until the first knockout of
  the round; a tie goes to whoever got there first (RosterLogic's rule). The crown is ivory, not gold, because gold
  would be a second yellow.
- **Your Bloodlust toward them** (my proposal: Question 4): a thin second ring inside the outline fills clockwise from
  the top. It is stone while filling, and yellow and closed when full. With none there is no inner ring.
- **A finisher open on them:** the piece lifts 6 units and its inner ring pulses yellow twice a second while the
  window lasts. If several are open, the one G would take (`Bloodlust.aimed`) lifts 10 units instead of 6.
- **Knocked out:** a red cross is drawn over it in about 0.15 s, it sinks and fades in 0.3 s, and the row closes up.
- **Left the game:** it fades out without a cross, so "left" never reads as a knockout.
- **Portrait missing:** the grey silhouette in the same ring.
- **Cards:** the same states, with the outline and crown on the card's edge.

**What it needs.** Knockouts per fighter (section 7).

**Unsure.** Whether 28 px head shots read on a phone in daylight on the snowy map. The Studio visit shows it.

**How to judge it.**
- In a round with bots, the row changes to cards at the step.
- The crown moves to whoever leads.
- A knocked-out fighter is crossed out and the row closes up.
- A bot removed by an admin fades without a cross.
- With the Fighter row switched off, the strip says how many are standing instead.

### 6.3 The last players

**What it is.** A banner in the first small-sign slot each time the count reaches 5, 4 and 3, then "FINAL 2" at 2.
Each holds 1.8 s and slams in and out.

**Looks.** An ink plate with ivory lettering and the number inside the word ("5 LEFT"). At 3 and at 2 the plate is one
step darker (`ink.950` face), "deeper" as the mock asked, without your colour (Question 1).

**How to judge it.** Knock bots out one at a time with the admin panel: each of 5, 4, 3 and FINAL 2 shows once.

### 6.4 The countdown and TUSSLE!

**What it is.** As you drew it.
- At Starting, a plain white number appears out of thin air in the middle of the screen: on a computer a bit over a
  third of the height (about 270 units), on a phone 110 px.
- It settles, then swells and is gone.
- Then TUSSLE!, white with a red block shadow (your 11-25 pick), each letter slamming in 45 ms after the last and
  settling, the word a little tilted.
- No frame, no lines, no pills, no confetti.

On a phone TUSSLE! is 200 px wide, so it stays clear of the buttons and the thumbstick.

**Timing.** Starting lasts 4 s (`StartingSeconds`) and the fight starts at CountdownEnd. `HudLogic.countBeat` and
`countLate` give the beats:
- the round change (6.17) fills the first 0.8 s;
- 3, 2 and 1 come a second apart, from CountdownEnd minus 3;
- TUSSLE! shows the moment Phase turns Fighting, when the server lets go of the hold. It never says "go" before you
  can move.

**States.** Number (3, 2, 1), TUSSLE!, nothing. A number first seen late is skipped, never shown for a sliver
(`countLate`).

**Sound.** None in this plan: the countdown's sound comes from the UI sound plan, which waits for your answers. The
HUD plays the SoundBank's countdown roles, so filling them later changes no code.

**How to judge it.** On two clients the numbers land together, and TUSSLE! appears exactly as movement comes back.

### 6.5 The small signs

**What they are.** Short signs that slide in from the left and out to the right, holding about 2 s:
- the last-players banners (6.3);
- ARENA CLOSING: dormant, since the live round never shrinks;
- the area signs TRAINING AREA and LOBBY AREA, when you walk into one;
- the AFK toast, "AFK: you'll sit out the next round";
- the quest toasts (6.16);
- "Press SPECTATE to watch", when you are knocked out.

**Where.**
- **Computer:** three slots stack under the row and never cover each other.
- **Phone:** one sign at a time, in its slot under the row (the top band is too short for more). The others queue in
  this order: last players, the tutorial hint, the quest toast, area signs and toasts.

**Looks.** A leaning ink plate with ivory lettering. ARENA CLOSING is a red plate with ivory lettering and a "!".
Toasts are stone lettering on the ink plate.

**How to judge it.** Two signs at once never overlap; on a phone the second waits for the first to leave.

### 6.6 The feed

**What it is.** One line per knockout at the top right, with no plates, as the mock drew it, but without the colours
(Question 1). `HudLogic` already writes the words.
- **A knock:** "KAIRO  KO  BOT ROOK", the names ivory and KO in ivory bold.
- **A fall:** "BOT DOCK  FELL", FELL in stone.
- **Someone leaving:** "ZED  LEFT", LEFT in stone.

How much shows:
- **Computer:** four lines in a 200-unit column.
- **Large phone:** two lines; **small phone:** one line, in a 170 px column.

Names are cut with "..." to fit their share of the column, so a 20-character display name never pushes the line past it.
The newest slides in at the top and the oldest slides out. Each line leaves after 6 s, sinking and fading.

**Yours.** A line where you are the attacker or the victim gets the ivory outline round its lettering. That uses the
"yours" channel, not a colour.

**How to judge it.** Every ring-out shows with who did it, falls say FELL, your own are outlined, and the longest
names stay inside the column.

### 6.7 Name tags and lock-on

**Name tags.** Over other fighters near you, the name in ivory lettering, small: 12 px on a phone, 15 units on a
computer.
- The mock's dot in the fighter's colour is left out (Question 1).
- My proposal, for cost: tags only on fighters within 60 studs and on screen, at most six at once, nearest first. That
  follows the vault's note on overhead tags, which cost per frame. Your lock-on target always has one.

**Your lock-on target.** Above them:
- an ivory chevron pointing down;
- their name;
- a thin leaning bar filled with their stagger (`HT_Stagger` on their body, 0 to 100): stone fill on an ink track. The
  mock filled it orange (Question 1).

The candidate, the fighter you are looking toward but haven't locked, gets only a faint chevron outline, so "looked at"
and "locked" are different shapes.

**On a phone,** lock-on is the "Lock" button in the cluster, replacing Roblox's grey circle.

**How to judge it.**
- Tags never pass six.
- The locked target's bar rises as you hit them.
- The candidate's outline and the locked chevron look different.

### 6.8 Your moves

**On a computer:** chips at the bottom, from section 5.
- Q and E flank the centre. Each is a round ink face with the skill's icon, the key in a small ivory cap with ink
  lettering (as the interim KEY CAP), and the skill's name under it.
- Dash (Shift), Block (F), Jump (Space) and Punch (M1) sit at the bottom right, with their keys.
- The CONTROLS chip sits above them.

**On a phone:** the touch buttons from section 5, with no keys. They replace Roblox's grey circles: each action stops
asking Roblox for one.

**States, and how each looks.** The same for chips and buttons.
- **Ready:** an ink face, an ivory ring, the ivory icon.
- **Cooling** (a skill, the dash): the ring drains clockwise in stone, and the seconds left show in the disc in ivory
  (`HudLogic.cooldownLeft`).
- **Ready again:** the ring flashes yellow once, the button pops a little past full size and back.
- **Can't use** (stunned, held at the start, in a cutscene): the face goes to `ink.950`, a red slash crosses the icon,
  and the name under it, where there is one, becomes the reason in red ("STUNNED", "HELD"). `HudLogic.actionState`
  decides this; a cooldown always shows over "can't use".
- **Pressed:** the button squashes and an ivory stripe slides across it.
- **Held (Block, and Punch held to combine):** the ring stays solid ivory for as long as it is held.

**The held Punch on a phone.** "The hold to combine keys" needs Punch held while Jump or Shift is pressed. On a phone
both are under the right thumb, and the left thumb is on the stick, so the uppercut and the dash punch can't be done.
How phones get them is a controls decision, so it's yours (Question 5).

**How to judge it.**
- Each skill's cooldown is readable at a glance.
- Coming ready is noticed without looking.
- A stunned player sees why they can't act.

### 6.9 The ultimate

**How it works today** (`UltimateService`):
- You build Bloodlust toward each fighter separately. When it is full toward someone, `HT_UltReady` turns on.
- Landing a strong launch, knockback or slam-down on a fighter you are full toward opens a finisher window on them for
  a few seconds (`UltimateWindow`). G inside the window starts the ultimate.
- Several windows can be open at once; G takes the one the camera aims at.
- In the lobby's free practice every meter counts as full (`HT_TrainingFree`).

The pieces, as the mock drew them, without colour:

1. **ULTIMATE READY:** when `HT_UltReady` turns on, a banner slams into the first small-sign slot for 1.6 s, with the
   key printed in it (G, or the button's icon on a phone). It is not shown in practice, where it is always on.
2. **The ULT READY badge:** while you wait, a yellow badge "ULT READY  G" breathes slowly.
   - **Computer:** above CONTROLS.
   - **Phone:** the ultimate button turns yellow and breathes, with "ULT" under it.

   Its small second line says whom, from `BloodlustState` (the fighters at 100):
   - "ROOK", or "2 FIGHTERS";
   - "PRACTICE" in the lobby.
3. **PRESS:** when a window opens, the badge's word becomes "PRESS G" (on a phone the button's name becomes "NOW"). An
   ivory line runs out along its bottom edge over the window's seconds.
   - **Several windows open:** the second line names the fighter G will take, and the row lifts that one highest
     (6.2). Turning the camera changes it.

**States, and how each looks.**
- **Nothing full:** no ultimate piece; on a phone the button is hidden and its place stays empty.
- **Ready, one:** the yellow badge, breathing, with the name.
- **Ready, several:** the same, "2 FIGHTERS".
- **Ready, practice:** "PRACTICE", and no banner.
- **Window open:** "PRESS G" or "NOW", and the line running out.
- **Several open:** the same, with the aimed name.
- **Closed unused:** the line reaches the end and the badge goes back to ULT READY.
- **Used:** the badge pops out, and the cutscene takes the screen (it hides the HUD and gives it back).

**What it needs.** Nothing new from the server.

**How to judge it.**
- In a round, earning the ultimate shows the banner, then the badge with the name.
- A strong hit on that fighter turns it to PRESS with the line.
- With two open, the name and the lifted piece follow the camera.

### 6.10 The clash

**What it is.** For the two fighters in a clash only:
- "MASH M1!" over a leaning bar (on a phone "MASH PUNCH!"), at the size and place in section 5;
- the split of the bar moves with `HT_ClashScore`: your share filled ivory, theirs stone;
- a round ink disc in the middle with the seconds left in ivory.

**At the end** (`ClashEnded`), one banner for 1.2 s:
- "YOU WIN!" in big ivory lettering;
- "YOU LOSE" in stone;
- "TIE" in stone, smaller.

They are told apart by their words and size: the mock's gold, slate and purple are left out (Question 1).

A clash ended any other way (cancelled, or the other fighter gone) shows no banner: the bar sinks.

Bystanders see nothing on screen; the clash's effects in the world already show it.

**Why it is in your character's box.** During a clash both fighters are locked face to face and mashing, so the bar is
the moment. It is a stated exception.

**How to judge it.** In a clash you can see who is ahead and how long is left, and the result reads at once.

### 6.11 Speed and stagger (Question 7)

The mock's dial showed the gear meter, which went on 12-06. The interim HUD shows a plain speed bar at 92 % of the height
on a computer. On a phone that bar would sit in the thumbstick quarter and under the buttons (section 5), so it is
hidden on a phone. Nothing is added in the dial's place until you answer.

### 6.12 CONTROLS

A chip "H  CONTROLS" on a computer. H opens a small see-through panel; H again, or a press outside, closes it.

Its rows, each with the key in an ivory cap and what it does:

| Key | Does |
|---|---|
| Click | Punch (hold to combine) |
| Space | Jump |
| Shift | Dash |
| F | Block |
| Q | the kit's move, by its name |
| E | the kit's attack, by its name |
| Click + Space | Uppercut |
| Click + Shift | Dash punch |
| G | Ultimate (when it says PRESS) |
| Ctrl | Shift lock |
| Alt | Lock on |
| H | Controls |

It isn't on a phone, where the buttons carry their icons and names. On a gamepad (6.19) the caps show the gamepad's
buttons.

### 6.13 Spectating

**What it is.**
- **The SPECTATE button.** It sits on the strip, between rounds and for anyone not fighting, as the mock drew it: a
  lobby tool, not something that happens to you. When you are knocked out (`HT_Eliminated`), the sign "Press SPECTATE
  to watch" shows once.
- **The panel**, once SPECTATE is pressed:
  - the SPECTATING word;
  - one tab button that switches between MY VIEW and FIGHTER POV, with the one that is on marked ON in yellow;
  - previous, the name of whom you watch, and next.

  It sits at the bottom centre on a computer, as the mock has it, with the Q and E chips hidden while you are out. On a
  phone it sits under the top bar.
- **The rules** are `Core/Spectate`'s: Fighter POV only exists while a round is fought, and previous and next go round
  the fighters still in.

**States, and how each looks.**
- **MY VIEW:** you control your own avatar. The tab says "MY VIEW  ON", the arrows are dimmed to stone, and the name
  slot says "YOU".
- **FIGHTER POV:** the tab says "FIGHTER POV  ON", the arrows are ivory, and the name slot is the fighter's name. The
  touch buttons hide.
- **The watched fighter is knocked out:** the view moves to the next fighter, and the name changes with one pop.
- **The round ends:** the panel sinks and you are back in MY VIEW.
- **AFK during a round:** the same panel. The SPECTATE button is there from the start.

**How to judge it.** Knocked out with another player still fighting, you can press SPECTATE, switch to their view, step
through the fighters, and come back.

### 6.14 The round's end

`RoundOver` lasts 6 s (`RoundOverSeconds`). In order:
1. "ROUND OVER";
2. the winner's line, for the rest of the phase;
3. your payout card, 1.2 s after ROUND OVER, if you were paid;
4. the quest toasts, after the card;
5. at Intermission, the round change (6.17) carries everyone back to the lobby.

During RoundOver the chips and buttons for moves hide: nobody can fight.

### 6.15 The payout (my proposal; it isn't on the mock)

**What it is.** `CoinsEarned` arrives only for a player who was paid, with the server's own lines. The card is an ink
plate with an ivory coin ring (the interim's drawing), as section 5 places it.

**Computer:** the lines in one row, each counting up from 0 in 0.25 s:

> Played 5 · 12 hits 12 · 1 ring-out 10 · Win 30

then the total, "+57", in large ivory lettering, held 2.5 s, then the card sinks.

**Phone:** the row doesn't fit, so the lines take turns in the same place ("Played +5", then "12 hits +12" ...), 0.4 s
each, then the total.

The KITS panel's Coins number updates as the total lands. No message, no card.

**How to judge it.** A paid round shows every line and the right total. A round with no hit shows nothing.

### 6.16 Daily quests

**What it is.** Your clipboard, as the mock keeps it ("the owner's own idea of 2026-11-20, kept"):
- a board, a clip and a sheet;
- three rows, one Easy, one Medium and one Hard;
- each row has its words, a tick box and its count. The count is "2 / 3" for rounds, hits, ring-outs and wins, and
  "1:20 / 3:00" for practice time.

It opens from the DAILY button on the strip, and from the notice board's prompt in the lobby, which opens nothing today.
It follows the interim panels' rules: one open at a time, the world dims, press outside to close, the mouse freed.

**States, and how each looks.**
- **Not started:** count 0, tick box an empty ivory outline.
- **In progress:** the count in ivory, box empty.
- **Done:** the box ticked yellow and a CLAIM button with a yellow face and ink lettering.
- **Claimed:** the row in stone with "CLAIMED".
- **All claimed:** only the foot line, "New quests in 6 h".
- **Not loaded yet:** "Loading quests" in stone.
- **The DAILY button:** a small yellow dot while a quest waits to be claimed.
- **The server's own toast line** (yesterday's quests paid, a new board): shown as a small-sign toast.

**When a quest finishes.** Only at a round's end or in practice (section 2). The toast "QUEST DONE: PLAY 3 ROUNDS"
follows the payout card, never mid-fight.

**On a phone** the clipboard is the dimmed panel's size at the smallest window: about 300 x 240 px, its CLAIM buttons
44 px tall. It is shot in the Studio visit.

**How to judge it.**
- Finishing a quest's round shows the toast after the payout.
- The dot appears.
- CLAIM pays and turns the row grey.

### 6.17 The round change (S6)

**What it is.** Your pick of 11-26, "rise and settle", for the round's start and its end. Clouds at three depths pass
the screen: far ones small and slow, near ones big, soft and fast. At the change they cover part of the screen and the
rest is softened, never all of it. It lasts about 0.8 s, and nothing stops at the change. It replaces the map-swap fade
rather than stacking on it, and fills the first 0.8 s of Starting.

**How it is made.** My reading: the clouds are three layers of pictures sliding on the screen at their own speeds,
over the world softened, while the map is swapped underneath. The 3D camera itself doesn't move, so nothing needs
keying. If you want a real camera rise, it is keyed in Blender and carried into the game as a camera track (your art
rule). That's part of Question 11.

**The clouds, by your VFX rule.**
- **First, VFX Studio's catalogue.** It lists 28 cloud pictures, among them a volumetric storm cloud (an 8 x 8
  flipbook, 11355845008). I'd put the likely ones on one sheet for you to pick from.
- **Taste evidence to follow.** Your note "clouds realistic, not cartoon" was said about smoke and dust, not this
  piece, so it is only an example of your taste: the clouds should merge into soft masses, not round cartoon puffs.
- **If none fits,** I write you a request rather than make them: three soft-edged cloud layers with alpha, about
  1024 px each, one for each depth.

**How to judge it.** At the start and end of a round the clouds pass and the world changes behind them in under a
second, never going fully dark.

### 6.18 The tutorial, rewritten

**Today.** It is off, its "done" is forgotten each session, and its steps teach "propel" and "fast", which are gone.
While it is unfinished, the bots in a round leave the new player alone (`CombatService`).

**The new steps**, in the lobby's own practice zones (the training arena is off). Each step is one verb in 8 words or
fewer, and is finished only by the server system that knows:

| # | Words | Finished by |
|---|---|---|
| 1 | "Walk to the dummies" | LobbyService: you enter the dummy row |
| 2 | "Punch a dummy three times" | CombatService: three confirmed hits |
| 3 | "Hold punch, press Space: uppercut" | CombatService: an uppercut lands |
| 4 | "Dash with Shift" (phone: "Tap Dash") | MoveService: a dash |
| 5 | "Block a punch with F" | CombatService: a confirmed block |
| 6 | "Use your move: Q" | AbilityService: any use of the kit's mobility skill |
| 7 | "Knock the bot out of the ring" | LobbyService: the 1v1 bot arena's ring-out |

Then "Join the next round", and the strip's KITS button pulses once.

- **Step 5 needs a punch to block.** The dummy row's dummies don't attack, so during this step only, one dummy throws a
  slow punch at you every 3 s.
- **Step 3 on a phone** depends on Question 5.

**The look** (mock):
- **The banner:** "3 / 7  HOLD PUNCH, PRESS SPACE", with SKIP, a 44 x 44 button, at its right end.
- **The hint under it:** from `Tutorial.advice`, "Get closer" or "Face the dummy", in stone.
- **CLICK NOW!** on a step that waits for a press (on a phone "TAP PUNCH!"), over the Punch chip or button.
- **A finished step** ticks off with one pop, and the next slides in.

**What it needs.**
- the steps rewritten in `Core/Tutorial`, with its spec;
- "done" saved in the player's profile;
- the dummy's punch for step 5;
- the signals above;
- then the switch turned on.

**How to judge it.** A fresh profile is told what to do within 20 s, and within about a minute has punched, uppercut,
dashed, blocked, used its move and knocked the bot out. Skipping at any step works and is remembered.

### 6.19 Gamepad

Every action already has a gamepad button: R1 blocks, D-pad up is the ultimate, and so on. On a gamepad the computer
layout is used:
- the caps show the gamepad's button glyphs instead of keys;
- the CONTROLS chip uses the view button;
- no touch buttons show.

The device is chosen by the last input used, never by `TouchEnabled` (vault rule).

### 6.20 Settings

The interim settings panel gets the **Fighter row** switch back. The `roster` setting is still saved for every player,
on unless switched off. Reduced Motion: Question 9.

## 7. What the server needs (small)

- **Knockouts per fighter.** RewardService already counts each fighter's ring-outs. It would also set them on the
  fighter as `HT_KOs`, cleared at Starting, so a late joiner and a spectator see the same numbers.
- **The tutorial.** The rewritten steps, the saved "done", the dummy's punch for step 5, and the signals in 6.18.
- **Nothing else.** The clash, the ultimate, the payout, the quests and the round state already send what is needed.

## 8. What must be preserved

- **The interim controls.** The strip, kit panel and settings panel, and their rules: one panel at a time, the dim,
  press outside to close, the mouse freed through `ShiftLockController:FreeMouse`. The changes are:
  - on a phone, the strip folds to the cog in a fight and stands in three columns in the lobby;
  - DAILY and SPECTATE are added;
  - the Fighter row switch comes back.
- **Other people's pieces:** the admin panel, and spicycaik's class list, sound picker and shift-lock dot.
- **Effects and their settings:** the big-hit flash and its setting; the screen-shake setting.
- **Cutscenes.** They hide the fighters' HUD and give it back. The new HUD is built as ordinary ScreenGuis so that keeps
  working, and bystanders keep theirs.
- **Roblox's own** chat and player list.

## 9. Studio time

1. **No Studio:**
   - the pieces and the controller, built on `HudLogic`, `RosterLogic` and the interim look module;
   - new pure rules with specs: the phone row's "+N" tab, the sign queue's order, and the phone payout's turns;
   - the server's `HT_KOs` and the tutorial, with specs;
   - `layout_check.py` re-run after any change of size.
2. **No Studio:** the cloud sheet from VFX Studio's catalogue for your pick (read from the vault's texture sheets).
3. **Studio, one visit, about 40 minutes**, after the first complete example (section 11) is built:
   - measure Roblox's top bar on a phone emulator, and re-run the script if it isn't 58 px;
   - check the fonts;
   - run the `roblox-ui-pipeline` checker at five window sizes (it runs inside Studio);
   - play a round with bots at 667 x 375, 844 x 390 and 1920 x 1080, capturing every state in this plan;
   - a local server with **two players**, because `EndWhenOnlyBots` ends a round once no player is left, for
     spectating and a clash between players;
   - the tutorial from a fresh profile;
   - the HUD's frame cost in a full round, shown and hidden, as was done for the bot looks.

   Then the window is closed.

## 10. Questions for you

1. **The look.** Follow the interim controls: their plates, fonts and meanings, and no kit colours, as this plan does.
   Or your mock's: Tinted Glass, Lilita One, fighter colours on the row and the feed, your colour on your banners. This
   plan drops the mock's colours by your later "Drop kit colours", which you said about the controls. Does it hold for
   the fight HUD too?
2. **The row's frames.** On 11-18 your rule for the row was that each frame's band is the fighter's class colour
   (`Config/RosterFrames`). With question 1's answer it either stays (and bots, which have no class, need a colour) or
   goes (an ink ring for everyone).
3. **Names on the phone's buttons.** Names under all eight don't fit at 667 x 375 (section 5). This plan names the four
   that change (the two skills, the ultimate, lock-on) and gives the four everyone shares only their icons. The other
   way out: every button with its icon and a short word inside it.
4. **Your Bloodlust on the row** (my proposal): the inner ring filling toward each fighter, or nothing on the row and
   only the badge's name?
5. **The combined moves on a phone.** Holding Punch while pressing Jump or Dash can't be done with one right thumb.
   Phones could get an uppercut and a dash-punch button of their own, a drag from Punch, or go without. That's yours to
   design. Which way?
6. **The row on a phone with more than ten standing:** the ten nearest you with a "+15" tab, or "25 STANDING" until ten
   are left? And is the cards step at 5 (the mock's code) or 8 (one caption)?
7. **Speed and stagger in a fight:** nothing, as now on a phone; the interim speed bar on a computer only, as now; or
   the mock's dial back for speed with the stagger tag under it?
8. **The ultimate's name card:** the mock's "ULTIMATE / class" card as yours starts was later taken out with the other
   cutscene banners (kits-7f). Leave it out?
9. **Reduced Motion:** the HUD already follows Roblox's own Reduced Motion setting. Is that enough, or do you want a
   switch in our settings too (a new saved setting)?
10. **The lobby menu, the Classes summon and the Coin shop:** later, in their own plan?
11. **S6:** screen layers only, as I read it, or a real camera rise keyed in Blender?

## 11. My suggestions

- **Show you one complete example first,** as your rule says for a new kind of thing: the top strip, the fighters' row,
  the feed and the countdown, working in a real round on a small phone and on a computer. Then the rest without
  stopping.
- **Answer questions 1 and 3 first:** they decide the most.
- **Count knockouts on the server,** not in each client.

## 12. How to judge it (your acceptance check)

Play a round with bots, and with a second player if you can, on a computer and on a phone if you can.

1. Between rounds you can see how long until the next one, as a clock, and an admin pause reads as paused.
2. At the start the white numbers count down from 3, and TUSSLE! slams in the moment you can move.
3. In the fight you can see who is left, the crown on the leader, and the row turning into cards at the step, bigger,
   with one pop.
4. 5 LEFT, 4 LEFT, 3 LEFT and FINAL 2 each show once.
5. Every knockout appears in the feed with who did it, a fall says FELL, your own are outlined, and a knocked-out
   fighter is crossed out.
6. Earning your ultimate shows the banner and the badge with the name. A strong hit turns it to PRESS with the line,
   and with two open you can see which one G takes.
7. In a clash you see the bar, who is ahead and the seconds, then the result.
8. Knocked out, you see "Press SPECTATE to watch", and can watch and step through the fighters.
9. At the end: ROUND OVER, the winner, your payout counting up, and a finished quest's toast.
10. Nothing covers your character, and nothing overlaps anything, at the sizes in section 5.
11. On a phone every action has a button your right thumb can reach, and none sits where your left thumb moves.
12. A new account is told what to do within 20 s, and within about a minute has punched, uppercut, dashed, blocked,
    used its move and knocked the bot out.

## 13. What I'm unsure of, and what I couldn't check

- **Roblox's top bar.** The 58 px is from an earlier note, not measured. Everything at the top of a phone moves if it
  is different.
- **Text widths.** The widths of names and lines are estimates at about 0.55 em a character, in a font not yet chosen.
  The script uses the widest estimates.
- **Readability and comfort:** whether 28 px heads read in daylight, and whether eight buttons are comfortable under
  the thumb. The script proves they fit, not that they feel right; a real phone is the only judge.
- **The clouds:** whether VFX Studio's pictures can look like painted clouds.
- **The tablet window** is laid out by anchors but not in the script.
