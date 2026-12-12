# Fill-bot AI rework: the plan (proposal, 2026-12-11)

**Status: v2, the owner's answers written in (2026-12-11). Nothing is built until the owner agrees this version.**
Written by a side session started from the HUD area 1 session, after the owner's answer to Q13 on 2026-12-11, "Let the
bots fight on", and their follow-up: "this might need a rework of the bot ai to make them actually good though".

**The owner's answers to v1 (2026-12-11), in their words, and what each changed:**
- Q1, which kit: "they can use a selection of basic kits, were probably gonna come up with some simple kits sorta like
  our previous samurai, greataxe, archer, but for melee instead with like punching ofc". So bots get their own small
  set of simple punching kits, still to be designed (section 5). Until those exist, bots fight with the Boxer.
- Q2, bots wear their kit's model: "yes" (section 5).
- Q3, how a stalled bots-only fight ends: "shrink the arena i think is better" (section 7).
- Q4, ultimates for bots: "always" (sections 7 and 8).
- Q5, going easier on new players: "ok no dont make it easier for specific ppl. however do try to spread out the bots so
  they all go after an open player instead of ganging up" (sections 6 and 9).
- Q6, the attacker limit: "no limit, but try to avoid ganging up" (section 6).
- Q7, tiers: "all bots should be same level"; then "they should be just as good as a regular player. not like a
  tryhard tho" and "but enough for a challenge" (section 9).
- Q8, jumps and slams: "for q8 include slams and jumps" (sections 4.3 and 8).
- Q9, the order of work, was not answered; I kept my suggestion (round rule with the hard limit first).
The questions left are in section 15.

**What it is based on.** The current code, read line by line: `src/server/Services/DummyService.luau` (the bots'
body and brain), `src/shared/Core/BotBrain.luau` (the stick and the punch button), `src/shared/Core/Round.luau` and
`src/server/Services/RoundService.luau` (who wins), `CombatService`, `MoveService`, `SpecialService`,
`UltimateService`, `KnockbackService`, `src/shared/Config/CombatConfig.luau` and `design/game.json`. The kits as they
stand in `CombatConfig.Specials` and the ring-out plan `design/kits/ringout_rework_plan_v1.md` (the owner's own
words on what skills are for). The bots' looks plan `design/bots/plan.md` (agreed 12-03). From the vault:
`09 Gameplay Systems/AI Difficulty Tuning - Reaction Time, Aim Error and Fair Misses.md` (reaction times, tracking
lag, fair misses, a difficulty row that moves together), `09 Gameplay Systems/Behaviour Trees Utility AI and State
Machines for NPCs.md` (section 5, hybrids: a state machine for the mode, a scored pick inside it, commitment and
hysteresis), `09 Gameplay Systems/Squad AI - Attack Tokens, Flanking and Attacker Limits.md` (a budget of attackers
per target, waiters), `09 Gameplay Systems/Combat Mastery 2 - Haymaker Running, Knockback and Momentum.md` (speed is
the weapon), and `56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test Artifacts.md` (bots flood the
trace, frozen bots never finish a round). No Session Review in `56 Field Notes` is about bots or AI; I found none to
follow. Which parts are research and which are my invention is said in each section.

**What it does not do.** It invents no move, kit, mechanic or control. Bots get the moves the kits already have, and
the owner plans those. Where a bot needs a server path to a move a player already has, that is plumbing, not design.

---

## 1. What bots do today, measured from the code

I did not open Studio for this step (two of the four windows were in use, one of them the owner's own, and the game
place is the shared Team Create place). Everything below is read from the code with file and line, plus the one
recorded test of bots fighting alone. Section 12, step 1 is a short Studio visit that measures the same things in a
real bots-only round, with the numbers this section can only predict.

**The brain is two buttons.** A fill bot's whole fight is `think` in `DummyService.luau:606-667`. Each frame it picks
the nearest other fighter still in the round at punching height (`nearestFighter`, `:579-599`), looks at where that
fighter was 0.2 s ago (`TestBot.TrackingLag`, through `SpeedAuditService:PositionAt`, `:614-617`), pushes the stick
toward that point with `BotBrain.steer` (`:622-630`), and presses punch through `CombatService:PunchAs` once the target
has been in notice range for 0.4 s and 1.1 s have passed since its last punch (`BotBrain.shouldPunch`,
`TestBot.ReactionSeconds` and `PunchCooldown`). Each swing guesses its reach up to 3 studs long
(`BotBrain.judgedPunch`) and 35 % of swings are thrown wide on purpose to hit nobody (`WildSwingChance 0.35`).
That is all. It was written as a test bot for the 1v1 arena and reused for the fill.

**So, to the owner's first question: do they use specials, dashes, blocks and the ledge?** No, none of them.
- **Dash:** never. The dash is moved by the player's own client (`MoveController`, Shift); the server only checks the
  cooldown (`MoveService:367`). Nothing moves a bot's body that way.
- **Block and counter:** never, and they could not even if told to. `MoveService:Defend` (`:232-249`) only looks up a
  *player's* record, so `HT_Blocking` on a bot would do nothing.
- **Specials (Q and E) and the kits:** never. A bot has no kit at all: every kit lookup takes a `Player`
  (`AbilityService:KitOf`, `:55`), and the client's animations and effects read `HT_Kit` from the Player
  (`AnimController:163`, `FxController:298`). Bots fight with the plain Brawler profile (`CombatService:186`, with
  no player) and wear the Boxer's red gloves (`Config/BotLooks`).
- **Uppercut, dash punch, momentum punch, air punch:** never. `PunchAs` (`CombatService:1355`) always throws a
  plain chain punch, with an extra 0.15 s of windup on top of the 0.16 (`TestBot.ExtraWindup`). The momentum punch,
  the game's signature hit (launch 45 + 0.45 x speed, from 45 studs/s up, `CombatConfig:118-119`), never happens,
  because the bot brakes as it arrives: inside 4.5 studs its stick drops to 0.1 (`StopDistance`, `CloseInput`).
- **Ultimate:** never. The Bloodlust meter is kept per Player, and `Gain` and `OpenWindow` return at once with no
  player (`UltimateService:119-121`, `:141-143`).
- **The ledge:** there is no ledge mechanic in the game (the only match is a steering cap after walking off an edge,
  `MovementController:1856`). What exists is the air: a launched bot steers toward the arena's centre at 0.3 of a
  player's launch steer, at most about 7.8 studs/s (`DummyService:1050-1075`). It never holds against a knock (a
  player who holds against it adds 72 studs/s/s of decay once hitstun ends) and has no air punch lift.

**The second question: do they ever push a rival off, or only trade punches?** They do ring people out, but only
by accident. Since stagger stopped adding distance (`Overrides.Stagger.MaxKnockbackMultiplier = 1`,
`CombatConfig:1107`), the only thing that decides how far a hit carries is the hit itself. A bot's only real sender is
the fourth punch of its string, the finisher, launching 80, which slides about 53 studs on the floor (knock decays at
60 studs/s/s, so a slide is about v squared over 120). Nothing aims it: the bot faces whoever it is chasing, so the
finisher flies in whatever direction the chase happened to point. A target is rung out only when it happens to stand
within about 53 studs of the edge in that line. On the round 97-stud arenas that happens now and then; on Gnomon's
oval (semi-axes 213 by 176) almost never, because most of its floor is more than 53 studs from any edge. And the bot
itself keeps 14 studs back from the edge even while chasing (`EdgeMargin`), so it never follows a fight to where
ring-outs happen. Bots trade punches in the middle and wait for luck.

**The third question: can a bots-only fight stall?** Yes, and it already did. The header of `RoundService.luau`
(lines 27-29) records the only test of bots left alone: "14 bots were still at it after 338 s in a test,
2026-12-02". That is why the rule "bots never fight on alone" (`Round.EndWhenOnlyBots`) exists. Nothing else ends
such a fight today. The arena never shrinks (the shrink numbers are in `design/game.json`, `Arena.Shrink*`,
`Inactivity*`, `FinalStage*`, but no code runs them, and `RoundService:697` only ever writes `ShrinkActive = false`).
The fight time limit only exists when the owner sets one in the admin panel (`AdminLength`, sent as `FightEnd`), and
when it runs out nobody wins (`RoundService.luau:499-502`). So with today's brain, the owner's "let the bots fight
on" would leave players watching a fight that may never end.

**Why it stalls, in one paragraph.** Three things add up. The bots cannot send far on purpose (no aimed finisher, no
momentum punch, no skill). They are slow to finish (a string, then 0.9 s of string rest plus a 1.1 s cooldown, with
a third of swings thrown away), so many strings are broken before the fourth punch. And they refuse to go near the
edge, which is the one place a finisher kills. Two bots in the middle of Gnomon can trade forever.

---

## 2. What "fighting well" means here (the goals)

Four goals, from the task and the owner's own words. Each has an acceptance check in section 11.

1. **They fight for ring-outs.** The owner's rule for the kits is "the main point of the game is to send ppl off the
   map so the skills should either work to send ppl off the map, or to prevent yourself from getting sent off"
   (`ringout_rework_plan_v1.md`). Bots play by the same rule: every choice is about putting someone off the edge or
   keeping themselves on. Damage does not exist in this game; distance does.
2. **They read as different fighters, one per kit's martial art.** A Kyokushin Bruiser bot and a Jeet Kune Do
   Trickster bot should be told apart from across the arena by how they move and choose, not only by their hats.
3. **A 2-5 bot endgame is worth watching.** It has moments (a chase to the edge, a save in the air, a skill that
   lands), it does not stall, and it ends within about a minute.
4. **Players can still beat them.** Bots must never feel like aimbots, never gang up three at once on one person,
   and always show what they are about to do.

---

## 3. The shape of the new brain (architecture)

**Research, not invention:** the vault's hybrid shape (Behaviour Trees note, section 5): a small state machine for
the *mode*, a scored pick for the *play* inside it, a committed sequence for the *action*, and a shared service for
*group rules*. **My invention:** how that maps onto this game's moves and ring-outs.

The new brain is four parts. The first three are pure Luau in `src/shared/Core/` with specs in `tests/`, the way the
project wants every rule; only the hands touch Roblox.

**Eyes (`Core/BotSense`, pure).** Once per think it builds a picture of the fight from positions the server already
has, delayed the way a person sees: every other fighter's position 0.2 s ago (the same `SpeedAuditService` history
the bot uses today), their speed and heading, whether they are mid-swing (a swing is visible from its windup, read
after the bot's reaction time, never from the server's knowledge of the button), whether they are in the air or
being launched, and, the new part, two edge numbers for every fighter: its **runway** (how far it stands from the
edge along a given line) and the **threat line** (the line along which it would be hit if the nearest attacker
struck now). The arena's oval and obstacles come from `ActiveArena`, as today. The eyes never read another bot's
mind or a player's keys: they read only what a person on the arena could see.

**Mind (`Core/BotMind`, pure).** Takes the eyes' picture, the bot's style (section 5), its own state (cooldowns,
stagger, air) and the director's word (section 6), and returns a decision: a mode, a target, a stick direction and
at most one action to start ("punch", "dash toward x,z", "block", "Q toward x,z", "E", "hold against the knock").
The mode is one of five, with a minimum time in each (0.3 s) and a gap on every distance threshold (enter at 15,
leave at 18, the vault's hysteresis rule) so a bot never flickers between two:
- **Hunt**: pick a target and get to a good angle on it (section 4.1).
- **Strike**: committed to a play, from the approach to the hit's end (sections 4.2-4.4). Only a hit on the bot breaks it.
- **Escape**: it is the one in danger near the edge; get back in, block or slip away (section 4.5).
- **Recover**: launched; fight the throw in the air (section 4.6).
- **Finisher**: its ultimate's window is open (section 7); take it after its reaction time.
(v1 had a Wait mode and a Showcase mode; the owner's answers removed the attacker limit and the tiers they served.)
Inside Hunt and Strike the play is chosen by a small scored pick: each play the bot's kit allows gets a score from two
or three things (does the throw reach the edge from here, how close am I, is it off cooldown as a gate), and the bot
picks at random among plays within 10 % of the best, weighted by score. That keeps bots varied without being silly.

**Hands (server, `BotService`, new).** Today the bot's brain lives inside `DummyService` (1,462 lines), which is also
the body for training dummies, trainers and the 1v1 bot. I propose splitting the fill bots' thinking and actions into
a new `src/server/Services/BotService.luau`. `DummyService` keeps the body (movement, knockback, the lock, clips)
and exposes a few calls (`SetStick`, `Burst`, `Fly`, `HoldAgainstKnock`). `BotService` runs the eyes and the mind,
and then performs the decision through the **same server rules a player's request goes through**, so a bot can never
do what a player cannot (section 8 lists what each move needs). The trainers and the 1v1 test bot keep the old
`BotBrain` untouched; they are a different job.

**Director (`Core/BotDirector`, pure, run by `BotService`).** The round-level rules: who may attack each player now
(attack tokens), which bots fight each other meanwhile, and the bots-only endgame's pace (section 7). One director
for the round, not one per bot.

**How often it thinks.** At 10 times a second, not every frame, with the 24 bots spread over the ten slots so a
frame thinks for two or three bots at most. The body still moves every frame from the last stick. One shared
snapshot of everyone's delayed positions per think tick, not one per bot. Reaction times sit on top of this (a bot
acts about 0.35 s after it could have seen something, section 9), so 10 Hz loses nothing a person would notice.

**Watching it think.** Each bot writes its mode and play to an attribute (`HT_BotThought`, for example "Strike:
momentum punch on Ace, runway 31"), and an admin-panel toggle shows it over the bot's head in Studio, the vault's
"state labels" method. The server's trace logs only a bot's decisions when a debug attribute is set on that bot, never
all 24 (the Field Notes warning: 20+ bots flood the console in seconds).

---

## 4. The plays: how a bot fights for ring-outs

These are the behaviours. **Research:** the throw distances are measured from the code (`CombatConfig`); the "get on
the centre side" idea is how ring-out fighting games are played (in Smash Bros terms, edge-guarding and stage
position), and my own reading of this game's rules. **My invention:** every rule as written for these bots.

### 4.1 Hunting: choosing a target and an angle

**Choosing the target.** Today it is "the nearest". The new pick scores every fighter the bot can see by four things,
and takes the best, then keeps it (a new target must beat the current one by a clear margin, about 25 %, to take
over, so a bot does not turn away mid-chase):
- **How close the kill is.** The fighter's runway along the line the bot would hit it from, against the bot's best
  throw available now. A target 40 studs from the edge, in front of a bot whose finisher slides 53, scores high; one in
  the middle of Gnomon scores low.
- **How near it is.** Closer is cheaper, but no longer the only thing.
- **Opportunity.** A fighter already in a fight with someone else, landing from a launch, sliding, or in its recovery
  after a whiff, scores higher: this is the third-party play that makes big rounds lively.
- **A grudge.** The last fighter who hit this bot gets a lift for a few seconds. Watchers see rivalries; a player who
  hits a bot knows it will come back for them.
- **Crowding.** Each bot already on a fighter lowers that fighter's score for the others, so bots spread over open
  fighters instead of ganging up (section 6).

**Choosing the angle.** This is the heart of the rework. A hit sends its target away from the puncher. So the bot does
not run straight at its target: it runs to a **spot on the centre side of the target**, so that when it hits, the
target is thrown toward the nearest edge. The spot is the target's position moved a few studs back along the line from
the nearest edge through the target. The approach curves round to that spot (a person running a curve, as the
owner's movement rule wants: "paths curve ... never linear"), and gives up the angle when it would take too long: a
target 70 studs from any edge is simply chased the short way, because the angle only matters where a throw can
reach the edge. On the oval arenas "nearest edge" is measured along the oval's normal, the way `BotBrain.steer`
already measures it.

**Speed is the weapon.** The approach is a run, not a walk-up. The bot keeps its speed up to the moment of contact
where its play wants a momentum punch (section 4.2), instead of braking to 0.1 at 4.5 studs as it does now.

### 4.2 Striking: the punches

**The momentum punch.** From 45 studs/s up the punch becomes the momentum hit, launching 45 + 0.45 x speed, so at the
run's top speed of 50 it launches about 67 and slides about 37 studs; with a dash's exit speed it is near the cap of
95 (about 75 studs). The bot's favourite sender on open ground: run on the angle, swing at the measured moment so the
contact comes as it arrives (the hitbox check already exists, `Combat.inHitbox`, with the bot's misjudged reach
kept). A missed momentum punch costs 0.45 s of recovery (`CombatConfig:159`): a whiff is a real opening for whoever
is near. That is what makes it fair and watchable.

**The string, aimed.** Close in, the bot throws the four-hit chain. The change is that it steers during the string so
the finisher points along the target's shortest line to the edge. The lock already carries the target in front of the
puncher and turns with them (`Combat.lockSpot`, `lockFollow`), so turning the puncher turns the line. How much a body
may turn during a string, and whether the finisher's direction comes from the puncher's facing or from the line
between them, I have not checked to the line: it is the first thing the simulator (section 10) and the build
measure. If the finisher's line cannot be turned, the bot aims by the approach angle alone (section 4.1), which already
does most of the work.

**Fewer wasted swings.** The 35 % of swings thrown wide on purpose go. Misses come from honest causes instead: the
0.2 s tracking lag (a sidestep still dodges), the misjudged reach (a swing too early whiffs), and the reaction time.
The vault's note is plain that thrown-away attacks read as a broken enemy, and its "fair miss" is one the player can
see coming and dodge, not a coin flip. The extra 0.15 s of windup a bot has today (`TestBot.ExtraWindup`) goes, so a
bot's punch is exactly a player's (the owner: "just as good as a regular player").

**Uppercut and dash punch.** Both are upgrades a player can do (Space during a punch's startup; M1 during a dash).
The bot uses the uppercut against a target whose runway is short and who is in front of it, because lift carries
further than a flat hit in the air (the ring-out plan: knock fades three times slower in the air). It uses the dash
punch as its long-range closer. Both need the server path in section 8.

### 4.3 Dashing

The dash (Shift: a burst of 70 + 0.9 x speed for 0.22 s, cooldown 1.8, `CombatConfig:214-241`) is the bot's most
important new tool, for three jobs: **closing** (dash in, then the dash punch or a momentum punch at the dash's exit
speed), **escaping** (dash back toward the centre when its own runway is short and an attacker is winding up), and
**dodging** (a sideways dash out of a seen windup, only after its reaction time, so a player's fast punch still
lands). A bot never dashes off the edge: every dash is checked against the oval first.

**Jumps and slams (the owner: "include slams and jumps").** Checked in the code: the Humanoid's own jump is off for
everyone (`Movement.JumpEnabled = false`, `MovementController:287`); the game's jump is its own move on Space
(`MoveController:762`, `ComboInput`), moved by the player's client, with a standing jump of 110 up and a running jump
of 50 + 0.5 x speed up to 105 (`CombatConfig:195`, `:1099-1101`). After a jump of their own, a player can slam down;
the landing stuns everyone around it, in three sizes by how high it came from (light: radius 4, stun 0.3; medium: 6.5,
0.5; heavy: 10, 0.9, its centre breaking a block; `CombatConfig:346-374`). The slam sends nobody far: it stuns, which
sets up a string or a skill. So a bot uses them for:
- **The slam into a crowd or onto a blocker**: jump in from a few studs away and slam onto two or more fighters, or onto
  one who is blocking near the edge (the heavy slam's centre breaks the guard), then string the stunned body edgewards.
- **Never off the edge**: a jump's landing spot is checked against the oval, as every dash is.
Bots do not jump for no reason: a person who hops all the time is the "tryhard" the owner does not want, and a jump
gives up the floor for a moment. The jump and the slam need server paths (section 8).

### 4.4 Skills (Q and E)

Every bot fights with a kit (section 5): the Boxer until the bots' own simple kits exist, so today its Q is Gut punch
(a run that ends in a launching punch, 65) and its E is Barrage (beats that walk the target along a lane, the last
launching 85, cooldown 6). The owner's rule for every kit's moves is that the mobility move "travels first and also
does something to the fighters it reaches" and the attack is "the sending move" (2026-12-06).
Each move gets a **bot card** in a new config file, `src/shared/Config/BotCards.luau`: what it is for (send, set up,
close, escape, recover), its reach and shape (a lane, a cone, a ring, a projectile), how far it throws (estimated with
the balance sheet's own model, `lune/balance_sheet.luau`), its startup, and when a bot should use it. A card is data,
so when the owner's kit rework changes a move (the Jet dash, Claw drag, Roll and Wingbeat plans are in progress), only
its card changes. The examples below are written for the big kits as they are today in `CombatConfig.Specials`,
only to show what a card has to say; the bots' simple kits get theirs when they are planned:
- **Bruiser E, Quake** (a ring of 16 that launches 80 out and 50 up): used when two or more fighters stand inside 16
  studs and at least one is near the edge, or as a shove-out when crowded. Its hyperarmour makes it the Bruiser's
  answer to being swarmed.
- **Inferno E, Fireball** (a projectile to 40, blast 9, launches 85): thrown at a fighter whose runway is shorter
  than the throw and who is not moving across the line, leading slightly by its delayed speed; never through a crowd
  that would catch it early.
- **Frost Q, Frost dash** (a skate that freezes everyone within 6 for 1 s, the next hit x1.25): run through a target
  to freeze it, then a momentum punch or the E on the frozen body. The freeze-then-send pair is the Frost bot's whole
  identity.
- **Tempest E, Twister**: thrown where fighters are bunched, with the bot standing so the fling points edgewards.
- **Beast E, Maul** (four rakes dragging at 52, the last launches 95): the Beast bot's kill move; it waits for a
  target within about 60 studs of the edge in front of it.
- **Every Q in the air** where the kit allows it (the ring-out plan wants every Q usable mid-air for coming back):
  the Recover mode's best tool (section 4.6).
A skill is never used on cooldown, never at nobody (no "E into the air" filler), and never more often than a person
could press it. Skills have no extra limit for bots beyond the kit's own cooldowns.

### 4.5 Staying on: defence and escape

This is what makes bots hard to ring out and what makes the endgame dramatic. The bot watches its own runway along
the threat line. When a seen attacker's best throw would carry it off, it goes into **Escape** and picks one of:
- **Get back in**: move toward the centre side of its attacker, so that the next hit throws it inward. This is the
  same angle rule as section 4.1, turned round.
- **Block** (F) against a seen windup, if its guard is up, then let go after the hit; a counter (the 0.19 s window,
  `CombatConfig:290-316`) only rarely and only by reading the windup after its reaction time (section 9), so it is
  a real read and can be baited.
- **Dash or Q away**, toward the centre.
A bot with a long runway does not panic; it fights. A bot that is low on guard does not block. These choices are
scored like the plays, so a cornered Bruiser armours through with Quake and a cornered Trickster rolls out.

### 4.6 In the air: fighting the throw

Today a launched bot steers at 0.3 of a player's strength and does nothing else. A player can do three things in the
air: steer the launch (A/D, `Kick.LaunchSteerSpeed`), hold against the knock once hitstun ends (72 more decay), and
air-punch for a small lift (twice a fall). The rework gives bots the same three, through server-side copies that use
the player's own numbers (section 8), and the Q mid-air where the kit allows it. **Recover** steers for the nearest
safe floor, not always the centre, holds against the knock as soon as it may, and spends its lifts and its Q only when
it would otherwise land off the arena. That gives the endgame its best moments: a bot thrown toward the edge, clawing
back in the air, landing on the rim, while the thrower runs out to finish it. A bot gets a player's full steer (section 9), not
today's hidden 0.3.

### 4.7 Patience and pressure (why it does not stall)

Every bot has a **tension** value that rises while nothing happens to it or near it (no hit landed or taken for some
seconds) and falls when it lands a hit. High tension lowers the bar for risky plays: it takes angles closer to the
edge, follows targets further out, accepts trades. Low tension lets it bait and wait. It is the same idea as the game's
own shelved inactivity shrink (`Arena.InactivitySeconds 20`), but inside the bots' heads. Combined with the edge-seeking
target pick (4.1), two bots facing off in the middle of Gnomon will drift toward an edge within seconds, because the
target worth hitting is the one with a short runway and each bot is trying to make the other's runway short.

---

## 5. Fighters, not copies: the bots' own simple kits

**The owner's answer (Q1):** "they can use a selection of basic kits, were probably gonna come up with some simple kits
sorta like our previous samurai, greataxe, archer, but for melee instead with like punching ofc". And (Q2) bots wear
their kit's model: "yes".

**What that means, checked against the project.** The old Samurai, Greataxe and Archer were *classes*, not the big
elemental kits: each was a stance, an M1 string of four, a charged M1, an uppercut and one R move, with a class profile
that set its timings and launch (the archived entries in `src/shared/Config/Abilities.luau:265-300`; the blueprints
`design/kits/samurai_moves_blueprint_v1.md`, `greataxe_string_blueprint_v1.md`, `archer_blueprint_v2.md`). The bots' new
kits are to be that size, but every one of them punches. They do not exist yet, and the owner plans moves and movesets,
so this plan does not invent them. It does three things instead:

1. **The bots' brain is built kit-agnostic.** Everything a bot knows about a move comes from its **bot card** (section
   4.4): what it is for, its reach and shape, how far it throws, its startup. A new simple kit needs a stance, its moves
   and one card per move; the brain needs no change. Until the simple kits exist, every bot fights with the **Boxer**,
   the game's basic kit, with its Q (Gut punch) and E (Barrage), so the rework can be built, tuned and judged now.
2. **The simple kits get their own plan**, after this one is agreed: a short blueprint per kit (its martial art, its
   string's character, its one or two moves, what each does for ring-outs) for the owner to plan and agree, following
   "one martial art per kit" and "every skill sends people off or keeps you on". I will propose a starting set there
   (for example four to six kits, each a different punching style so the bots read as different fighters), and the
   owner decides. Their animations, effects and sounds follow the owner's usual art rules and are not part of this plan.
3. **Each simple kit carries a fighting style**, a handful of numbers on the same brain in
   `src/shared/Config/BotStyles.luau`: preferred range, patience (how fast tension rises, section 4.7), how much risk it
   takes near the edge, how much it blocks versus dodges, how often it opens with its move, and which plays it scores
   higher. Same brain, different taste, and the style is written with the kit, so the martial art shows in how the bot
   fights, not only in its clips. Examples of how styles differ (written for the Boxer today and for whatever kits are
   agreed later): a pocket boxer walks in on the angle, throws the string and blocks a lot; a pressure fighter walks
   forward and trades; an in-and-out fighter waits at mid range and bursts in; a baiter invites a swing and punishes the
   whiff. Which style goes with which kit is decided in the kits' plan.

**Looks.** Bots wear their kit's model (the owner's "yes" to Q2). For the Boxer that is today's red gloves, so nothing
changes until the simple kits arrive; each simple kit's model is made in Blender with the kit. The regulars' head shapes
and shirts (`design/bots/plan.md`) stay as they are: the head says who, the hands say which kit. The looks plan's line
"all of them wear the red Boxer gloves ... because bots fight with the Boxer's moves" becomes "each wears its kit's
model"; I will update that plan's text when the simple kits are built, not now.

**Kits for players too?** The owner's words say bots "can use a selection of basic kits". Whether players can also pick
these simple kits, or they are bots only, is not said: Q10 in section 15.

**One level for every bot.** The owner: "all bots should be same level", "just as good as a regular player. not like a
tryhard tho", "but enough for a challenge". So there are no tiers; the names "Rook Junior" and "Old Rook" stay as names
only. The one level is set in section 9.

---

## 6. Many fighters at once: spreading out, not ganging up

**The owner's answers:** "dont make it easier for specific ppl. however do try to spread out the bots so they all go
after an open player instead of ganging up" (Q5) and "no limit, but try to avoid ganging up" (Q6). So there is no hard
cap on how many bots may attack one player, no easier treatment for anyone, and the bots spread themselves out.

**Research:** the vault's Squad AI note describes attack tokens with a budget per target; the owner chose against a
hard budget, so I take only its *spreading* idea, as a soft score. **My invention:** the scores.

**How bots spread out.** Every fighter carries a **crowding** count: how many bots are currently hunting or striking
it. In the target pick (section 4.1) crowding is a cost: each bot already on a target lowers that target's score for
everyone else, steeply after the first. So a bot looking for a fight prefers an **open** fighter, one nobody is on, over
one who is already fighting two bots, even if the crowded one is a little nearer. The owner's words are about players,
and the same rule spreads bots across bots too, which keeps the whole arena busy instead of one pile.

**What "open" means.** A fighter nobody is hunting or striking, who is not mid-launch and not already in a string. A
player standing alone at the side of the arena is open; a player trading with one bot is not, and other bots look
elsewhere first.

**When it does pile up.** It still can: a third bot whose only reachable target is in a fight will join, because there
is no hard limit. That bot does not wait in line; it plays the opportunist (section 4.1) and strikes when the target is
launched or near the edge, which is what a person would do. Over a whole round the crowding cost should keep the share of
time any player spends with three or more bots on them small (the acceptance check in section 11 measures it).

**No special treatment.** A player is never preferred or avoided because they are a player, and nobody gets easier
bots, the owner's "dont make it easier for specific ppl".

**Bookkeeping.** The crowding counts are kept by `Core/BotDirector`, updated on every way in or out of Hunt and Strike
(the hit lands, misses, the bot is hit, launched or out) and rebuilt from scratch each second so a missed update can never
leave a fighter looking crowded forever (the vault's "leaked tokens" mistake).

---

## 7. The bots-only endgame: worth watching, and always ending

When the last player goes out and two or more bots stand, the round goes on (the owner's Q13 answer). Everyone left in
the server is watching through the spectate view and the HUD's watcher state (`design/hud-area1-plan.md` 5.7-5.8,
owned by the HUD session; this plan does not touch it).

**No separate "show mode".** v1 proposed lifting brakes that existed only for players' sake. With one level for every
bot and no attacker limit (section 9, section 6), there are no such brakes, so bots fight each other exactly as they
fight in a full round. The endgame is watchable because the brain fights for ring-outs, recovers in the air and uses
its whole kit, ultimate included (below), not because of a special mode.

**Ultimates (the owner's "always").** Bots fill the Bloodlust meter and use the ultimate like a player, against players
and bots alike, through the server path in section 8. A bot takes its finisher window when it opens, after its reaction
time, as a regular player would. In the endgame this gives watchers the biggest moments; in a round with players a bot's
ultimate on a player plays that player's cutscene exactly as a player's ultimate does.

**Three layers so it always ends.** A fight that never ends is worse than one that ends abruptly, so there are three
layers, each a backstop for the one before:
1. **The brain (section 4.7).** Tension, the edge-seeking target pick and the aimed sends make bots ring each other out
   on their own. The goal is that layers 2 and 3 rarely fire. The simulator (section 10) measures how often they would.
2. **The arena shrinks (the owner's pick for Q3: "shrink the arena i think is better").** After about 30 s of a
   bots-only fight with no ring-out, the arena starts to shrink: the out line `Round.isOut` measures against closes in at
   about 3 studs a second, down to a small final ring of about 18 studs (the game's own `Arena.FinalStageRadius`), and
   every ring-out pauses it for another 30 s. This is the game's original design (the pitch: "punch up to 14 rivals off
   a shrinking floating arena"; `final_stage`: "every remaining player must eventually fall"), and the HUD already
   carries `ShrinkActive` and `ShrinkSeq` for it. **What players see** matters as much as the rule: a fighter must know
   where the floor ends. The visible part (the floor's edge crumbling away, or a ring of danger closing in) is an art
   piece made the owner's way, in Blender and from the effects library, so it is not designed here; it gets its own plan
   with references. Until it exists, the shrink stays behind a switch and only layer 3 runs, so no round can hang.
   Whether the shrink should also come back for every round, not only bots-only fights, is Q11.
3. **A hard limit.** If a bots-only fight still runs at 120 s, it ends, and the winner is the bot with the most ring-outs
   this round, then the one nearest the centre. It should never be reached; it exists so no server ever hangs.

---

## 8. What each move needs before a bot can use it

The server checks every move a player makes, but the *body motion* of many moves is done by the player's own
client. A bot's body is the server's, so each move needs a server path that reuses the same rules and numbers. The
rule for all of them: **one rule, two callers**. The bot path calls the same functions the player path calls after it
has unpacked the remote; nothing about how a move looks, its timing or its numbers changes, and the player path is not
touched except to split it at that seam.

- **Chain punch:** works today (`PunchAs`). Change: let it throw the momentum punch when the bot's own measured speed
  is high enough (`HitRules.kind`, the same test players pass), and start the bot's endlag through `EndlagService` as
  a player's punch does (today it skips it, which is unfair in the bot's favour).
- **Uppercut, dash punch:** `CombatService:ThrowMove` needs a Player only for its per-player record and ping. Make the
  record keyed by the body and the ping 0 for a bot.
- **Dash:** a `MoveService:DashAs(model, aim)` that runs the same cooldown, endlag and knock-lock checks and the same
  `MoveStarted` broadcast (so every client plays the dash's animation and effects), and a `DummyService:Burst` that
  moves the bot's body with the dash's own burst numbers through `Momentum`.
- **Block and counter:** `MoveService:Defend` looks up a player record; give bodies records too, set by
  `BlockAs(model, on)` and `CounterAs(model)`.
- **Holding against the knock and the air punch lift:** server-side copies in `DummyService` with the player's numbers
  (`MovementController:1636-1660`, `AirRecovery`), applied to the bot's own momentum.
- **Kits on bots:** a body attribute `HT_Kit` (and `HT_Class`) set by `BotService`; `AbilityService:KitOf` and the
  class profile read the body's attribute when there is no player; `AnimController` and `FxController` read the
  model's attribute when the model has no player. This is a code-path change in two effect-side controllers that must
  leave every effect, animation and sound exactly as it is for players: listed for review in the build report.
- **Specials (Q and E):** `SpecialService`'s remote handler needs a Player, but its `run.*` functions already take the
  character. Split the handler at that seam into `CastAs(model, slot, aim)` with the same cooldowns; fix `strike()`,
  which reads `cast.player:GetAttribute` and would error with no player. The E moves that are rooted, projectiles or
  areas need nothing more. The Q moves (and the Maul lunge and the Feint blink) are moved by the client today, through
  the movement controller's travel (`Fly` in the ring-out plan); a bot needs `DummyService:Fly(dir, speed, distance)`
  that moves its body along the same path with the same numbers, and the server's existing "who did the path pass"
  check runs on that path. Because the kit rework is moving all Q moves onto one shared travel, this server copy is
  written once for all of them.
- **Jump and slam** (the owner's "include slams and jumps"): a `MoveService:JumpAs(model)` that records the bot's own
  takeoff exactly as `moves.jump` does for a player (`MoveService:340`), so the slam is allowed only after a jump of
  its own, and a `DummyService:Jump` that lifts the bot's body with the jump's own numbers (standing 110 up, running
  50 + 0.5 x speed up to 105). The slam goes through `moves.slam` and `slamLand` (`MoveService:423`, `:578`), which
  already hit through `MoveHit` on models; the bot's dive down is a server copy of the client's dive with its numbers.
  The `MoveStarted` broadcast makes every client play the jump and slam clips and effects as for a player.
- **Ultimate** (the owner's "always"): today the Bloodlust meter is per Player and `Gain` and `OpenWindow` return with
  no player (`UltimateService:119-121`, `:141-143`). The meter is keyed by the body instead, so a bot fills it by the
  same gains; a bot's window opens the same way, and `BotService` answers it in place of the client's G press
  (`UltimateRequest`, `UltimateService:263`). The harder part: the attacker's own body is posed by its own client
  through the cutscene, and a bot has no client. `DummyService` already poses a bot *target* on the ultimate's
  timeline (`DummyService:896-927`, `Ultimates.pose`); the same is done for a bot *attacker*, from the same baked
  tracks, so every watcher's screen shows the same performance a player's ultimate shows. The target player's
  cutscene camera plays as it does when a player is the attacker. Which kit's ultimate a bot uses follows its kit;
  a bot on the Boxer uses whatever ultimate the Boxer has (checked when the hands are built).
- **Not in this plan:** clashes (switched off in the game), bumps (switched off) and the archived kit moves.

None of these give a bot anything a player lacks, and none trust anything new from a client: they are server-to-server.

---

## 9. One level: as good as a regular player, not a tryhard

**The owner's answers:** "all bots should be same level", "they should be just as good as a regular player. not like a
tryhard tho", "but enough for a challenge". **Research:** the vault's difficulty note (reaction never under about
0.15 s, tracking lag from a history, move the whole row together, tells for melee) and its normal row (reaction 0.35 to
0.5 s, tracking lag 0.2 s). **My invention:** reading "a regular player" in this game's terms, and the numbers, which
are starting values for the simulator and the play test, not facts.

**What a regular player does, and so what a bot does.** A regular player has a normal reaction time, runs and punches at
speed, steers out of a launch, blocks sometimes, uses their moves when they come off cooldown, and makes ordinary
mistakes: swings a little early, chases too far toward the edge now and then, misses a read. They do not frame-perfect
counter, never miss a block, or punish every whiff. So the one level is:
- **Seeing and reacting:** reaction 0.35 s, tracking lag 0.2 s (today's value), the vault's normal row. No extra windup:
  a bot's punch is exactly a player's punch (today's extra 0.15 s goes), so it is "as good as a regular player".
- **Aim:** reach misjudged by up to 2 studs, so some swings come early and whiff, as a person's do.
- **Defence:** blocks about one seen windup in three, counters rarely (about one read in eight, never the first swing it
  sees from someone, so a counter is a read and not a reflex).
- **In the air:** a player's full launch steer and the hold against the knock (a regular player does both), one air lift
  a fall where two are allowed.
- **Choices:** picks among the plays within 10 % of the best (section 3), so it does not always pick the optimal one, and
  about one choice in five is the second-best play on purpose. It also has ordinary slips: now and then (about once a
  fight) it chases a target a few studs too close to the edge. These are what keep it from being a tryhard.
- **Challenge:** within those limits it plays to win: it takes the angle, aims its finisher, uses its kit and its
  ultimate, and recovers. "Enough for a challenge" is checked in play by the owner, and in the simulator against the
  player stand-in (section 11).

**The fairness rules (for every bot, always):**
- A bot sees only what a person could see, late: delayed positions, visible windups after its reaction time, never
  another fighter's keys or the server's knowledge of a swing before it shows.
- No bot punishes a player's landing frame-perfectly: its first swing after a target lands waits its reaction time.
- Every bot attack has the same windup and animation a player's has, so it can be read.
- Bots spread out over open fighters rather than ganging up (section 6).

All of these numbers live in one row in `Config/BotStyles.luau` (one row, moved together, as the vault says), so if the
owner finds bots too easy or too hard in play the whole row moves a third to half of the way, never one value alone.

---

## 10. The bot ring: tuning without Studio

The owner's PC pays for every Studio window, and tuning a brain needs thousands of fights, not a few. So the first
thing built is a **headless simulator in Lune**, `lune/bot_ring.luau`: a flat 2D arena (the real ovals and obstacles
from the maps' config), bodies moved by the real `Core/Momentum`, hits judged by the real `Core/Combat` hitboxes and
launch numbers from `CombatConfig`, knock decay and slides as the game has them, the real `BotSense`, `BotMind`,
`BotDirector` and the bot cards. It skips what it cannot copy (animation, Roblox physics, the air's exact arc), so its
numbers are estimates; the Studio step checks them.

What it reports for a batch of fights (for example 500 bots-only endgames per map and bot count):
- how long fights last (median and the slowest 5 %), and how often layer 2 and layer 3 of section 7 had to fire;
- how ring-outs happen: credited sends versus falls on their own, and which move sent them;
- each style's win rate against the others, once there is more than one kit (so one kit's bots do not win everything:
  a kit balance signal for the owner, too);
- how often bots use each of their moves, so a bot that never uses its E is caught;
- a **player stand-in**: a scripted "decent player" (runs, momentum punches, steers out of launches, no prediction) fought
  against a bot, to estimate before a person ever plays them whether the one level is "a challenge" without being a
  "tryhard".

It is also where the open rule questions are settled cheaply: whether a finisher can be aimed by turning (4.2), which
tension rate keeps fights short without making bots suicidal, and where the closing ring should start.

---

## 11. Acceptance checks (how to judge it)

In the simulator, then in Studio at real speed from the game camera (the owner cannot judge slowed takes):
1. **Bots-only endgames end.** With 2 to 5 bots left, the median fight ends within 45 s and 95 % within 90 s, on every
   map, Gnomon included; the hard limit (120 s) fires in fewer than 1 in 100 fights; the shrink in fewer than 1 in 5.
2. **They fight for ring-outs.** At least 7 in 10 ring-outs in a bots-only fight are credited sends ("knocked"), not
   falls; in a watched Studio endgame you can point at a bot taking the centre-side angle before it hits.
3. **They use their whole kit.** Every bot uses its Q and its E at least once a minute when it has had the chance,
   jumps into a slam when a crowd or a blocker invites it, and uses its ultimate when the window opens. Once the simple
   kits exist, each kit's bots are recognisable from a short real-speed film with the names hidden (the owner's call).
4. **They stay on when they can.** A launched bot that a player would save (steering in, holding against the knock)
   saves itself at about the same rate in the simulator.
5. **A challenge, not a tryhard.** One on one, the simulator's player stand-in wins about half its fights against a
   bot (not much more: then it is no challenge; not much less: then it is a tryhard). In a full Studio round, players
   are rarely fought by three or more bots at once (under about 1 second in 10 of a player's fight time), and the owner,
   playing a round, finds the bots a fair challenge and not ganging up or aimbotting (the owner's call).
6. **Nothing regresses.** Trainers, the 1v1 test bot and training dummies behave exactly as before; the four checks pass
   (`rojo build`, `lune run test` with no fewer tests, `selene src`, `stylua --check`); a full round of 24 bots runs no
   slower than now (server heartbeat time with 24 bots, measured before and after).

---

## 12. Order of work, Studio marked

All the no-Studio steps come first, and the Studio steps are one visit at the start (measuring) and one at the end
(judging), each closed as soon as it is done, through `studio.ps1`.

1. **Baseline (Studio, one short visit, prepared first with no Studio).** A Luau script for `execute_luau` that,
   in a Play session of the game place, turns off `EndWhenOnlyBots` for that session only, takes the tester out of the
   round, and logs for three bots-only rounds: fight length, every out with its cause and credit, punches thrown and
   landed per bot, finishers thrown, and the bots' positions every second. It answers section 1's predictions with
   numbers and gives the simulator something to match. Run on a copy of the place built from Rojo if the maps and bot
   models are in it, otherwise in the game place only with the owner's word (the place is shared).
2. **The round rule (no Studio).** Section 13. Small, done first because the HUD's watcher state depends on it.
3. **The simulator (no Studio).** Section 10, built against today's bot first and matched to step 1's numbers.
4. **Eyes, mind and director (no Studio).** `Core/BotSense`, `Core/BotMind`, `Core/BotDirector`, `Config/BotStyles`,
   `Config/BotCards`, with specs; tuned in the simulator until checks 1, 2, 4 and 5 pass there.
5. **The hands (no Studio).** Section 8's server paths (punches, dash, block and counter, air control, jump and slam,
   specials, the ultimate with its server-posed attacker), each with the player path left behaving exactly as before,
   and `BotService` split out of `DummyService`.
6. **Kits on bots (no Studio for the code).** The model attribute and the two controllers' reads; every bot on the
   Boxer, wearing its gloves.
7. **The shrinking arena (no Studio for the rule).** The rule in `Core/Round`, with its spec, behind a switch. Its
   visible edge is a separate art plan, made the owner's way; the switch is turned on only once that art exists.
8. **One example first (Studio).** Because this is a new kind of thing, one complete example goes to the owner before
   the rest: a real-speed film of a bots-only endgame of three bots on one map, and a round where the owner plays
   against the new bots. The owner judges; then the other maps are finished without stopping.
9. **The final visit (Studio).** All maps, filmed at real speed, a full 25-fighter round, the timing check, and the
   window closed.
10. **After this plan: the bots' simple kits.** Their own plan (section 5), for the owner to plan the moves; each kit
    then needs only its clips, effects, sounds, model and bot cards to join the bots.

---

## 13. `Round.settle` and its spec

**Today.** `Round.settle(standing, players)` returns "none" when two or more stand and `players == 0`
(`Round.luau:143-150`); `RoundService` passes `playersStanding()`, which is nil when `Round.EndWhenOnlyBots` is
false. The spec checks this at `tests/Round.spec.luau:118-127`.

**The change.** `Round.settle(standing)` takes only the count: two or more is "fight", one is "winner", none is "none",
whoever they are. The `players` argument goes, and so does the setting `Round.EndWhenOnlyBots` (from
`design/game.json`, regenerated through `tools/gen_config.py`, never by hand); `playersStanding()` in `RoundService`
is no longer needed for settling. Its two calls (`RoundService.luau:408` and `:504`) pass one argument. The header comment
at `RoundService.luau:27-29` is rewritten to say bots fight on to a winner, keeping the 2026-12-02 stall as the reason
for the anti-stall layers.

**The spec.** The block at `tests/Round.spec.luau:118-127` is replaced by one that says the new rule: `settle(14)` and
`settle(2)` are "fight" with or without players left, `settle(1)` is "winner" whether the last one is a bot or not, and
`settle(0)` is "none"; the check `ROUND.EndWhenOnlyBots == true` goes. New rules get their own spec cases in the same
file: `Round.botsOnly` (is anyone left a player), the closing ring (`Round.closingAt`, how far the out line has closed
given the seconds since the last ring-out, never below the final ring, reset by a ring-out) and the hard limit's
winner pick (most ring-outs, then nearest the centre, never a fighter who is out). The test count only goes up.

**Before the bots are good.** If the round rule lands before the new brain (step 2 before step 4), a bots-only fight
could stall as it did on 12-02. So step 2 also brings the hard limit (layer 3) at once, so no round can hang while the
rest is built.

---

## 14. What I am unsure of

- Whether a finisher's direction can be turned during the string (section 4.2). The simulator and the build measure it
  first; the plan works without it, a little less sharply.
- How well a server-moved body copies a client's Q travel and dash (section 8): the server's body has no client to
  smooth it, and a fast server-moved body can look stepped to watchers. The one-example film (step 8) is where it shows.
- The simulator's accuracy. It is 2D and skips Roblox's physics; its fight lengths may be off. Step 1 and step 8 are
  there to calibrate it.
- The server cost of 24 smarter brains. The 10 Hz think and the shared snapshot should keep it below today's
  every-frame think, but it is measured, not assumed.
- The bots' simple kits do not exist yet, so the brain is first built and judged on the Boxer alone. How distinct the
  bots feel from each other before those kits arrive rests on the regulars' looks and small differences in style.
- How a server-posed bot attacker looks in its ultimate next to a player's own (section 8). It uses the same baked
  tracks, so it should match; the one-example film checks it.

---

## 15. Questions for the owner (v2)

v1's Q1 to Q8 are answered (the list at the top). What is left:

- **Q9. Order.** I would land the round rule (with the 120 s hard limit so no round can hang) first, then the simulator,
  then the brain, with every bot on the Boxer, and plan the simple kits right after. Agree? (Not answered in v1; I kept
  this order.)
- **Q10. The simple kits: bots only, or for players too?** You said bots "can use a selection of basic kits". Should
  players also be able to pick them, or are they the bots' own? *(My suggestion: build them so either works, and decide
  when they are planned.)*
- **Q11. The shrinking arena for every round?** You picked the shrink for stalled bots-only fights. The game's original
  design shrank the arena in every round. Should it come back for all rounds, or only for bots-only endgames? *(My
  suggestion: bots-only first, since it needs its visible edge either way; decide all rounds after you have seen it.)*

**What Q8 was (it was unclear in v1).** Players can jump (Space) and, after a jump of their own, slam down on whoever
is below; bots cannot do either today (jumping is switched off on their bodies). The question was whether bots should
learn those too in this rework. Your answer, "include slams and jumps", is in sections 4.3 and 8.
