# The fight HUD: design plan (2026-12-06, for the owner's review, nothing built)

## Why this plan exists

On 12-04 you had all the old UI removed ("delete ALL the ui currently in the game ... we're rebuilding it"), and on 12-06 you
asked for the interim controls ("add back like some decent looking ui so that i can control stuff"). Those interim controls
are a strip of three buttons (KITS, SETTINGS, AFK), the kit and settings panels and a speed bar. They let you control
things. They do not show a fight. Today a player in a round cannot see:

- whether a round is starting, running or over, or how long until the next one;
- how many fighters are left, who they are, or who won;
- who knocked out whom (the server fires `RingOut` to everyone and nothing listens);
- their own Bloodlust toward each fighter, or that a finisher just opened (the server sends `BloodlustState` and
  `UltimateWindow`, and nothing draws them). A new player will never learn that G exists;
- what a round paid them (`CoinsEarned` arrives and nothing shows it);
- their daily quests, or any first-join guidance (the server halves work; the screens went with the old UI).

How to tell: start a round with bots in Studio. The only things on screen are the interim strip, the speed bar and
Roblox's own grey touch circles. The admin panel is the only code in the game that reads `ReplicatedStorage.HT_RoundState`.

This plan covers the screens a FIGHT needs, the round's change from lobby to arena and back, the phone layout, the
payout, the daily quests and the first-join tutorial. It does not cover the lobby's menu (Shop, Inventory, Ranked,
Moves and More in the mock have no system behind them yet) or the Classes summon (see Question 1).

## What it is based on

- **Your mock** (artifact S46N1hQY5WgjDMvTdzQrUk, source `design/style/hud_page/hud.src.html`), with every pick recorded
  on it: the Tinted Glass skin (dark pieces in their own colour with a bright edge, the Sky brawl print, blade titles),
  Lilita One lettering (11-25), white-on-red TUSSLE!, the arena pieces leaning forward like a fighting game's bars (Lean,
  11-24), the countdown as plain white numbers out of thin air, S6 "rise and settle" for the round change ("not THAT
  subtle and slightly cover the screen to make it smoothly transition", 11-26), "everything moves", "nothing just
  vanishes", the last five standing getting bigger with "no red and no beating", the big-hit flash as the only thing
  ever full-screen, and the phone fight (round head shots beside Roblox's buttons, Punch, Jump, Q, R and the ultimate as
  round buttons with no key and a name under each). This plan keeps all of it unless a line below says otherwise and why.
- **The vault**: `05 UI and UX/HUD Design.md` (a zone map agreed before building, stackable pieces as slot rows, 0
  overlaps at five window sizes), `Responsive UI for Phone Tablet Console and PC.md` (12 px text, 44 px taps, 8 px gaps,
  never `TouchEnabled` as "is a phone"), `Onboarding and FTUE` and `Tutorial Step Design Patterns` (first action within
  about 10 to 20 s, one verb and one goal per step, 8 words or fewer, the server signals a step done), and
  `56 Field Notes/Code-Built UI - Lay Out the Whole Screen at the Smallest Window First.md`, the interim HUD's six builds:
  every piece placed together at the smallest window first, one meaning per colour, a written table of every state,
  the pointer on a different channel from selection, nothing over the player's own character in the middle band.
- **The real data**, read on 12-06: `HT_RoundState` (Phase, Round, Alive, Total, CountdownEnd, ShrinkActive, ShrinkSeq,
  Winner, and the `RingOut` remote), `HT_Eliminated`, `HT_Ult` / `HT_UltReady`, `BloodlustState` (a list of target,
  value 0 to 100, seconds open), `UltimateWindow`, `CoinsEarned` (total and labelled lines), `QuestState` /
  `QuestClaim`, `TutorialDone`, `SettingSet`, `HT_Coins`, `HT_Kit`, `HT_Stagger`, and the kits' skill names in
  `Config/Abilities` (Gut Punch, Barrage, Gale Step, Cyclone ...).
- **Research from general knowledge, not studied footage** (said plainly, because your rule is that references I find
  myself are not approved): Brawlhalla and Smash show each fighter as a portrait card and keep the middle of the screen
  clear; Fall Guys shows only "players remaining" and lets the course speak; battlegrounds games on Roblox (The Strongest
  Battlegrounds, Heroes Battlegrounds) put the moveset in a numbered hotbar at the bottom with cooldown sweeps. I use these
  only to confirm the mock's choices, not to add anything new. If you want a reference studied properly before building,
  say which.

## What clashes with the mock (each needs your word, see Questions)

1. **Keys.** The mock was drawn when R and T were the kit skills and there was a gear dial. Since 12-06 the dash is
   Shift, the kit's mobility skill is Q, its attack skill is E, block is F, and there is no meter or dial
   (`design/run-and-keys-plan.md`). The plan uses today's keys.
2. **The speed dial.** The mock's centre piece is a speed dial with a ring and a number. The interim HUD shows a plain
   speed bar. Whether the fight screen shows speed at all is Question 3.
3. **The Classes summon.** The mock has a gacha roll with rarities and a Robux skip. The game today sells each kit for a
   fixed Coin price (`Config/Abilities`: 300 to 1000). They are different economies. Question 1.
4. **Lilita One.** It was never measured inside Roblox (the mock says so). Checking that the font exists in Roblox's
   font list is the first Studio step; if it doesn't, the fallback is Question 6.
5. **The tutorial's steps.** `Core/Tutorial` still teaches run, punch, fast, bump and propel. Propel and "fast" are gone.
   The steps must be rewritten for today's moves (below).

## The screen, zone by zone

The zones are decided before any piece is drawn, at the smallest window first: a phone at 844 x 390 with about 317 px
usable under Roblox's top bar. The middle band from about 35 % to 80 % of the height stays empty in a fight, because the
default camera holds your own character there (the interim speed bar had to move from 74 % to 92 % for this reason).

- **Top centre: the round.** The fighters' row and, during Starting and Intermission, the countdown.
- **Top right: the feed.** Knockouts, newest at the top, at most three lines.
- **Bottom centre, low: your own state.** Your stagger (if Question 3 says yes) and the ultimate prompt.
- **Bottom right: the moves.** Your kit's two skills with their cooldowns, the ultimate button and, on a phone, the
  touch buttons. On a computer these are small key-labelled chips; on a phone they are the buttons themselves.
- **Left edge: the interim strip** (KITS, SETTINGS, AFK) stays where it is until the lobby menu is designed.
- **Full screen: only two things ever** (the mock's rule): the big-hit flash for a tenth of a second under the HUD, and
  the round change's clouds.

## The pieces

### 1. The fighters' row (top centre)

What it is: one piece per fighter still in the round, the "who is left" of the game. The mock designed it in three
sizes, and they stay:

- **More than 8 standing:** each fighter is a round head shot in a ring of their kit's colour, with their knockouts in a
  small tab that is part of the ring. As fighters fall the rest slide together and grow, never past the size they reach
  at 17. With 25 fighters on a computer each head is about 34 px across; on a phone the knockout tab is dropped (it would
  be under 12 px) and the heads stand beside Roblox's top-bar buttons.
- **8 or fewer:** a card each in the fighter's colour: head shot, name, knockouts. The leader (most knockouts this round)
  wears the crown; yours has the white edge.
- **5 or fewer:** the same cards a quarter bigger and further apart, and the row pops in once as it gets there. No red,
  no glow, no beating (your rule from 11-24).

A fighter who is knocked out gets a red cross drawn over their piece, it sinks, and the row closes up (mock). Players show
their Roblox head shot; bots show the portraits already built on 12-03 (`Ui/BotPortrait`, the bot's own head and its look
piece, drawn once), which have had nowhere to show since the old roster went.

What it needs from the project: knockouts per fighter. **The server does not count them today.** `RingOut` tells every
client who knocked out whom, but a player who joins mid-round would see wrong counts. I'd add one attribute, `HT_KOs`, set
by RoundService on each fighter when it credits a ring-out and cleared at Starting. That is the only server change the row
needs.

Your Bloodlust toward each fighter (Question 2) would live here too: the plan's suggestion is that the ring around each
head fills with your Bloodlust toward that fighter, in your colour, so you can see at a glance who you can finish. When a
finisher opens on a fighter (`UltimateWindow`), their piece lifts and its ring flashes white for the seconds it stays open.

### 2. The countdown and the round change

Between rounds the row is replaced by the round's state: "Next round in 12" during Intermission (from `CountdownEnd`,
which is server time, so every screen counts together), and "Waiting for players" when there are too few. At Starting the
mock's countdown plays: plain white numbers out of thin air in the middle of the screen, big but not filling it, one at a
time, then the letters of TUSSLE! slam in one after another and settle, white on red. No lines, pills or confetti.

The round change between lobby and arena is your pick S6, rise and settle: the camera rises through painted clouds at
three depths, the clouds cover part of the screen at the change and the rest is softened, never all of it, about 0.8 s,
nothing stopping at the change. **This needs care**: the game already has a map-swap fade (kept on 12-04, "not a screen").
The plan replaces that fade with S6 rather than stacking the two. The clouds are the mock's painted clouds; making them is
art, so they would be painted in Blender as flat cut-out layers and rendered there, never drawn by a script. That is the
one piece of new art in this plan, and the Blender tool is the Blender MCP (`execute_blender_code` building the cloud
layers as meshes with a Blender-material paint, rendered to PNG with alpha).

At RoundOver the winner's banner slams in from the left, holds and slides out to the right, under a fifth of a second
each way (mock): "BOT Rook WINS", or "NO WINNER" when the server sends "". Then the payout (piece 6).

### 3. The knockout feed (top right)

One line per knockout: the attacker's head, a verb, the victim's head, in their colours. The server already says how:
"knocked" (a hit sent them out), "fell" (no one touched them) and "left" (they quit). The words would be "KO" for knocked,
"fell" and "left". At most three lines; the oldest slides out when a fourth arrives; each line leaves after 4 s, sinking
and fading (your "nothing just vanishes" rule). Your own knockouts and your own fall are drawn brighter so you notice them.

### 4. The ultimate: Bloodlust and the finisher prompt (bottom centre)

How the game works today (`UltimateService`): you build Bloodlust toward EACH fighter separately by hitting them. When it is
full toward someone and you land a strong launch, knockback or slam-down on them, the finisher opens on that fighter for a
few seconds, and G inside that window starts the ultimate on them. `HT_UltReady` says you have a full meter toward someone.

What the player sees:
- **Nothing is full:** no ultimate piece at all. Bloodlust shows only on the fighters' row (piece 1).
- **Full toward someone (`HT_UltReady`):** a small "ULT READY" chip at the bottom centre that breathes (mock), with the
  name of the fighter, or "2 fighters" when it is several. It tells you who to hit hard.
- **The finisher opens (`UltimateWindow`):** the chip becomes the big prompt "G  FINISH" (on a phone, the ultimate button
  lights instead), with a bar draining over the seconds the window is open, and that fighter's piece on the row lifts and
  flashes. When it closes unused, the prompt sinks back to the chip.

This is the piece that teaches new players the ultimate exists, so it must be readable in the half-second after a big hit.

### 5. Your moves (bottom right)

On a computer: two chips for the kit's skills, "Q  Gale Step" and "E  Cyclone" (the names from `Config/Abilities`), each
with a cooldown that drains round the chip's edge and a single pop when it comes ready (mock: "ability rings drain and
refill; a button that comes ready pops once"). No chips for M1, jump, dash or block: those are the same for everyone and the
tutorial teaches them.

On a phone the same two skills are round touch buttons with no key and their name under them, and the name becomes the
reason when the move can't be used (mock), for example "cooling" or "stunned". Beside them: Punch (the biggest), Jump,
Dash, Block and the ultimate. That is seven buttons, two more than the mock drew, because dash and block got their own keys
after it. They replace Roblox's grey default circles (each binding stops asking for one).

The phone layout, as a starting point to be checked at 844 x 390: Punch at the bottom right, 72 px; a quarter ring round
it, inside, of Jump, Dash and Block at 52 px; the two skills above that ring at 52 px; the ultimate at the top of the
cluster, hidden until `HT_UltReady`. Roblox's thumbstick stays under the left thumb. Every tap target at least 44 px, gaps
at least 8 px, no label under 12 px (vault). Holding Punch charges, as holding M1 does.

### 6. The payout (after the round)

`CoinsEarned` sends the total and labelled lines ("Played", "Knockouts x2", "Winner" ...). The plan shows them as a short
card that rises at the bottom centre after the winner banner: the lines one after another, each counting up, then the
total, then the card sinks after 3 s. Your Coins total in the corner of the KITS panel updates as it lands. Nothing to
press.

### 7. Daily quests

The server deals three quests a day (one Easy, one Medium, one Hard: rounds played, hits, ring-outs, wins, training time)
and pays Coins when one is claimed. The plan brings back a small "DAILY" button on the interim strip (a fourth button,
below AFK) that opens a panel like the kit panel: three rows, each with its goal, a progress bar and CLAIM when done, and
the hours until the new board. When a quest finishes mid-round, a one-line toast at the top right under the feed says so
("Quest done: 3 rounds") and nothing else interrupts the fight. The panel follows the interim panels' rules exactly (one
panel at a time, the world dims, press outside to close), so it looks like part of the same set.

### 8. The first-join tutorial (rewritten)

Today's `Core/Tutorial` teaches moves that no longer exist. The plan rewrites its steps for today's game, each one verb, one
goal, 8 words or fewer, finished only by the server's own signal (vault rule), shown as one line at the top centre in the
lobby's training area, with a small arrow to the target when there is one:

1. "Walk to the dummy" (WASD, or the thumbstick).
2. "Punch the dummy three times" (the server's confirmed hits).
3. "Hold punch, then let go" (a charged punch lands).
4. "Dash with Shift" (on a phone, "Tap Dash").
5. "Block a punch with F" (the dummy throws one; a confirmed block).
6. "Use your skill: Q" (any confirmed use of the kit's mobility skill).
7. "Knock the dummy off the edge" (a confirmed ring-out on the training ring).

Then "Join the next round" and the strip's KITS button pulses once. The whole loop takes about a minute, inside the vault's
"first reward within 60 s". It is skippable at any step (a small "Skip" at the top right), and `TutorialDone` is sent once,
as today. The ultimate is not in the tutorial: piece 4 teaches it in the first real fight when it first opens. Your words on
which moves to teach decide the list (Question 5).

### 9. Settings: Reduced Motion and the rest

The interim settings panel stays. The mock's Reduced Motion switch is added: everything appears and leaves without moving,
and the big-hit flash does not show. It uses the same `SettingSet` and is saved with the profile.

## The look (no new choices)

Everything takes the mock's picks: Tinted Glass, the Sky brawl print drifting inside each piece, Lilita One, the arena
pieces leaning forward, one spring for arrivals, one hover, one press squash, sound on each (your sound mix I: Heavy clicks,
Mallet for big moments). The interim HUD's `Ui/HudTheme` and its one `Tone` meaning table carry over: yellow = on, ivory =
text and the picked outline, red = refused, stone = quiet. New meanings the fight adds, decided now so nothing collides:

- **Kit colours** belong to fighters only (the row, the feed). They are never used for "on" or "refused". Where a kit's
  colour shares a hex with a meaning colour (the interim build found `class.Base` = the "on" yellow and `class.Beast` = the
  "refused" red), the fighter's piece gets its colour as a ring or stripe and never as a filled button.
- **Your own** pieces get the white edge (mock), never a colour.
- **The finisher** is white (its flash and the prompt's bar), the one thing that is never a kit colour.

## Every state, before any colour (the field note's rule)

A row per state; each must look different from every other row of the same piece.

| Piece | States |
|---|---|
| Row piece | alive, alive and yours, leader (crown), Bloodlust part-full, Bloodlust full, finisher open on them, knocked out (cross, sinking), left the game |
| Row as a whole | 9 to 25 heads, 6 to 8 cards, 5 or fewer cards, between rounds (replaced by the countdown) |
| Countdown | waiting for players, next round in N, 3-2-1, TUSSLE!, winner banner, no winner |
| Feed line | someone knocked someone, you knocked someone, you were knocked, someone fell, someone left |
| Ultimate | nothing full, ULT READY (one name), ULT READY (several), finisher open (draining), closed unused, used |
| Skill chip / button | ready, cooling (draining), ready again (one pop), can't use (stunned, in a cutscene), pressed |
| Phone buttons | normal, pressed, held (Punch charging), unavailable with its reason |
| Payout | lines counting, total, leaving |
| Quests | not started, in progress, done (CLAIM), claimed, new board in N hours, toast |
| Tutorial line | step shown, step done (ticks off), skipped, finished |

Each of these is put on screen at the smallest window before the review, including the states a player sees and a
developer in Studio normally doesn't (every kit owned hides prices; the interim HUD's `HT_UiAsPlayer` switch shows them).

## What must be preserved

- The interim strip, kit panel, settings panel and their rules (one panel at a time, dim, press outside to close, the
  mouse freed through the shift lock's own `FreeMouse`).
- The admin panel and spicycaik's pieces (the class list, the sound picker, the shift-lock dot).
- The big-hit flash's behaviour and its Hit flash setting; screen shake's setting.
- Cutscenes: during an ultimate the fighters' screens hide the HUD (`UltimateController` already does this for every
  ScreenGui except its own) and give it back at the end. The new HUD must be built as ordinary ScreenGuis so that keeps
  working, and the bystanders keep theirs.
- Roblox's own chat and player list.

## How it would be built

- **Code:** one controller for the fight HUD reading the server's data, one module per piece, every placement computed by
  one layout function the checks also call (vault: "checks with their own copy of positions drift from the game"), all
  through the interim HUD's single scale. Pure rules in `src/shared/Core` with specs: the row's size steps (25 to 17 to 8
  to 5), the feed's queue, the countdown from server time, the tutorial's steps, the phone cluster's placement.
- **Server, small:** `HT_KOs` per fighter (RoundService); the tutorial's steps signalled from the systems that know
  (CombatService for hits, blocks and charged punches, MoveService for the dash, AbilityService for the skill,
  RoundService for the training ring-out), as the vault's tutorial note requires.
- **Art, one piece:** the S6 clouds, in Blender (above). Icons from the interim set; the head shots are Roblox's and the
  bots' own portraits.
- **The checks:** the `roblox-ui-pipeline` skill's checker at five window sizes (tap size, gaps, overlaps, off-screen,
  centring, text size), plus the field note's checklist line by line.

## Studio time

Every step is marked. The no-Studio ones come first; the Studio ones are one visit.

1. No Studio: the pure rules and their specs; the controllers and pieces; the server's `HT_KOs` and tutorial signals; the
   layout checked by the checker at five sizes with a fake data feed (Lune), including 25, 8 and 5 fighters and every
   state in the table.
2. No Studio: the clouds painted and rendered in Blender.
3. **Studio, one visit, about 30 minutes:** check Lilita One exists in Roblox; play a full round with 24 bots at the
   smallest window and at 1920 x 1080 and capture every state (the round's own flow gives most of them; the rest by
   setting attributes on a test bot); a phone view at 844 x 390 with the touch buttons; measure the frame cost of the HUD
   during a full round, shown and hidden, as was done for the bot looks. Then the window is closed.

## What I'm unsure of

- How readable 25 head shots are at the phone's width. The mock drew it; it has never been seen in the game with the real
  bot portraits. If 34 px heads don't read, the row could show only the 8 nearest you plus a "+17" count.
- Whether seven phone buttons fit around the thumb without covering the character. I'll check it in the Studio visit and
  show you the shot before building the rest of the phone layout.
- Whether S6's clouds hide the jump from the lobby to the arena well enough. The mock only showed it as a drawing.
- The tutorial's training ring-out: the training area may not have an edge to knock the dummy off. If not, step 7 becomes
  "Launch the dummy" (a confirmed launch).

## How to judge it (your acceptance check)

Play a round with bots, on a computer and on a phone if you can.

1. Before the round you can see how long until it starts, without asking anyone.
2. At the start the countdown plays and TUSSLE! slams in, white on red.
3. During the fight you can count who is left and see who is winning, and the row changes size at 8 and at 5.
4. When anyone is knocked out, the feed tells you who did it, and the row crosses them out.
5. When your Bloodlust fills toward someone you can see who, and when the finisher opens the G prompt is the first thing
   you notice.
6. Your skills' cooldowns are readable without looking away from the fight.
7. At the end the winner's banner shows and your payout counts up.
8. Nothing ever covers your own character in the middle of the screen, and nothing overlaps anything else, at any size.
9. On a phone every action has a labelled button you can hit with a thumb, and none sits on the thumbstick.
10. A brand-new account in the training area is told what to do in its first 20 seconds and has thrown a punch, dashed,
    blocked and knocked something off within about a minute.

## Questions for you

1. **Kits: Coin shop or summon?** The mock has a Classes screen with a gacha summon, rarities and a Robux skip. The game
   sells each kit for a fixed Coin price. Which one is the plan? (This plan builds neither; it decides what the lobby
   menu becomes later.)
2. **Bloodlust on the row:** is the ring round each fighter's head filling with your Bloodlust toward them the right way
   to show it, or do you want one meter for "your best" only?
3. **Speed and stagger in a fight:** the mock's speed dial is gone with the meter. Should the fight screen show your speed
   at all (the interim bar does), your stagger, both, or neither? My suggestion: neither during a fight, since the blur,
   the slowdown and the camera already say it, and the middle-bottom space goes to the ultimate prompt.
4. **The lobby menu:** leave it to a separate plan once its systems exist, with the interim strip plus DAILY standing in
   until then? That is my suggestion.
5. **The tutorial's list:** punch, charged punch, dash, block, one skill, a knockout. Anything to add or drop?
6. **If Lilita One is not in Roblox:** the closest built-in Roblox fonts are Fredoka One and Luckiest Guy. Pick one now
   so the Studio visit doesn't stop on it?

## My suggestions

- Build in this order and show you one complete example first, as your rule says for a new kind of thing: the fighters'
  row with the feed and the countdown, working in a real round. Then the ultimate prompt, the moves, the phone layout, the
  payout, quests and the tutorial, without stopping.
- Keep the interim strip and its panels exactly as they are: they passed review two days ago and you use them.
- Count knockouts on the server (`HT_KOs`) rather than in each client, so a late joiner and a spectator see the same
  numbers.
