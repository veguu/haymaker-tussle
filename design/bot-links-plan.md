# Bots that use the links: a plan for the owner's review (2026-12-06)

You asked for this after the flow pass (`design/flow-plan.md`). That pass gave players press-fired moves, key upgrades
(the uppercut and the dash punch) and hit-confirm cancels. This plan is about the bots learning the same things.
Nothing here is built. Every point is a proposal for you to accept, change or reject, and the questions at the end are
the ones I can't settle myself.

What the plan is based on: the game's own code, read line by line for this (everything under "What the bots are
today" is checked, not remembered), and two vault notes, `09 Gameplay Systems/AI Difficulty Tuning - Reaction Time,
Aim Error and Fair Misses.md` and `09 Gameplay Systems/Behaviour Trees Utility AI and State Machines for NPCs.md`.
No past session review covers bots. I haven't studied how bots behave in TSB or other Roblox battlegrounds games for
this plan, so where I describe how a bot should play, it's my invention, built on the vault's general rules. If you
have a game whose bots you like, that would be the reference to study before building.

## What the bots are today (checked in the code)

There are three kinds of bot, all made and moved by `DummyService` on the server.

The **1v1 arena test bot** is made when exactly one player is in the server, and only fights players who've finished
the tutorial. **Fill bots** fill a round up to `Round.BotFill`, which is 25 fighters today, so a round can have 23
bots in it at once. They fight the nearest fighter still in the round, player or bot. Both use `GameConfig.TestBot`
(from `design/game.json`): reaction 0.4 s, 1.1 s between punches, they see you where you were 0.2 s ago, they guess
their reach up to 3 studs too long, and a third of their swings (0.35) go wide on purpose. Top speed is 45 studs/s.
**Trainers** stand in the lobby's training sections. The Spar trainer walks at you with its own copy of those numbers
(`Lobby.Training.Bots.Spar`). The Clash dummy stands still and punches on a steady 1.5 s beat with a 0.45 s warning
flash, so you can practise timing against it.

The brain is very small. `Core/BotBrain` has two decisions: `steer` (a stick direction: run at the target, ease off
when close, keep away from the edge, go round rocks) and `shouldPunch` (noticed you for the reaction time and the
punch gap has passed). When it punches, `CombatService:PunchAs` throws a chain punch for it directly, always the
plain M1 string, with 0.15 s more windup than a player's (`ExtraWindup`). That's everything a bot can do. **It has
never dashed, jumped, uppercut, dash-punched, blocked or used a skill.** It does steer itself back toward the middle
while it's launched (`AirSteers`), which is the closest it comes to a recovery.

Why this matters for the build: every move other than the punch is tied to a *player*. `MoveService` keeps its dash,
jump and uppercut records per Player, and the dash itself is moved by the player's own client (the server only checks
and records it; there's no server code that pushes a body along a dash). `AbilityService` gives kits and skills per
Player too, and bots have no kit or class. A bot moves on the server through `Momentum.step` inside `DummyService`,
the same movement maths players use but run on the server. So the bot moves can't be "press the key for the bot".
Each needs a server-side version that runs the **same rules and the same numbers** as the player's, the way
`PunchAs` already does for the punch.

## The goal, in one paragraph

A bot should fight the way a decent new player fights after a few minutes with the new controls. It closes distance
with a dash instead of only running. It sometimes turns a punch into a dash punch or an uppercut. When its punch lands,
it often uses the opening: it keeps the string going, dashes after you, or jumps in. When it misses, it waits like
anyone else. It's still beatable the way it is now: it sees you late, misjudges reach and telegraphs every attack
through the normal startups. The bots in a full round should make the round look like a real fight between people,
not 23 bodies walking at each other and tapping M1, because the fill bots are your test of what a full round feels
like.

## Piece 1: the bot's moves (the body)

Today `PunchAs` is the bot's only move. I'd add one server function per move, all in the same family and all going
through the same checks a player's request goes through: cooldowns, endlag (`EndlagService` is keyed by the body, so a
bot's lock already exists for its punch), the hit-confirm cancel table (`Input.HitCancels`) and the stun and
round-hold checks. The first four are **dash, jump, dash punch and uppercut**.

**The dash** for a bot is a burst along its facing on its `Momentum` state: the same burst speed rule a player gets
(`Dash.BurstBase` 70 + 0.9 x its real speed, up to 190, for 0.22 s, or the standing dash when it's still), the same
cooldown and endlag, and the same "a hit ends it" rule. Everyone's screen has to show it: the server already tells
every client when a player's move starts (`MoveStarted`), and I'd send the same message for the bot's body. I haven't
checked yet whether other clients animate that message for a body that isn't a player (they do for a bot's punch,
through `PunchStarted`). If they don't, that's a small client change, listed in "Unsure".

**The jump** is the standing or running jump on the bot's own body, the same lift (`Jump.StandingUp` 110 standing,
`UpBase` 50 + 0.5 per stud/s running, up to 105) and the same 0.35 s cooldown. Bots have their jumping turned off
today (`JumpPower 0`, Jumping state disabled), because nothing ever asked them to jump. The bot's jump would be a
velocity set on its root, the same way its knockback is, not the Humanoid's own jump, so the numbers match a player's.

**The dash punch** and **the uppercut** are the punch's two upgrades. For a player they're "Shift or Space during the
punch's startup". A bot doesn't need to fake the second key press. When it decides on one, it throws the upgraded move
at once, through the same server code that runs a player's upgrade (`MoveService`'s uppercut and dash punch, started
from a model instead of a player record). This is honest: a player who presses the two keys together gets the same
move with the same startup, and the bot's 0.15 s extra windup stays on top of it, so you can see it coming.

Each move gets a spec in `tests/` for the parts that are pure rules (which moves a bot may use at a moment, given its
cooldowns, endlag and whether its last punch landed), and the test count goes up.

What I'd leave out of the bodies for now: the slam (needs the bot to be in its own jump and decide to come down, which
is fine to add once jumps work), the propulsion and blocking. Blocking is a defence, not a link, and how often a bot
blocks is its own difficulty question (the vault note says a bot that can block "everything" feels unfair, so it needs
a chance and a cooldown). Kit skills are Question 2.

## Piece 2: the bot's choices (the brain)

The vault's advice, which I agree with: a small **state machine for what the bot is doing**, with a **weighted pick for
which move** inside the fighting state. Both rules matter. A state machine with no gap between "go in" and "back off"
makes a bot flicker between the two when you stand at the line, so each distance has a gap of 10 to 20% and a bot
stays in a state at least 0.2 to 0.5 s. A move, once picked, is finished unless the bot is hit.

The states:

- **Approach.** The target is noticed (14 studs, as now) but out of punch reach. Today the bot only runs. Now, when
  the gap is between about 10 and 30 studs and its dash is ready, it may **dash in** instead, with a chance per
  difficulty (starting at 0.35 a second of being in that gap). Within punch reach plus a dash's length it may throw
  the **dash punch** instead of a plain dash (starting chance 0.25), which is the "close in and hit" move the flow plan
  was built round.
- **Pressure.** In reach. It punches as now: same reaction time, same reach misjudging, same wild swings. Each punch
  may be **upgraded**: an uppercut when it's standing still and you're close (starting at 0.15 per punch, higher on the
  string's last hit), never two in a row.
- **Confirm.** Its punch just landed, so the cancel window is open (the same table as players: dash, jump, skill).
  Here the bot decides what to do with the opening, after its **reaction time** (it has to "see" the hit land, at
  least 0.2 s by the vault's floor, and today's 0.4 s for normal bots). Choices, starting weights: keep the string
  going (0.55), dash after you if you were knocked away (0.25), jump in (0.1), nothing, as if it hesitated (0.1). If
  it reacts too late, the window is gone and it waits out the recovery like a player who missed it.
- **Recover.** It was launched or knocked toward the edge. Today it steers to the middle in the air, which stays. New:
  once it lands near the edge, a dash back toward the middle if the dash is ready (starting chance 0.5), so bots fight
  for the ring like players do instead of walking back in.
- **Missed.** Its punch missed. It waits out the recovery like a player, then goes back to Approach or Pressure. No
  cancel, ever. This is the rule that keeps "whiffs are punished" true for bots too.

Every chance and gap above is a starting value, set in `design/game.json` next to the bot's other numbers and tuned in
play. None of them changes anything for players.

Bots stay readable: a bot never reacts to a key you pressed, only to where your body is, seen 0.2 s late as now. It
never starts a move faster than its reaction time after the thing it reacts to. And every move it makes has the full
startup a player's has plus its extra 0.15 s, so you can learn to read it.

## Piece 3: which bots, and how strong

I'd give each kind of bot its own setting for how much of this it uses, with three steps built in so they move
together (the vault's point: reaction time, chances and windup should go up and down as one dial, not one at a time):

- **Plain:** today's bot, no links at all. Kept so the game can always go back to it, and for anyone learning.
- **Normal:** the chances above, reaction 0.4 s.
- **Sharp:** reaction 0.25 s, the link chances about 1.5 times higher, misjudged reach 2 studs instead of 3, wild
  swings 0.2 instead of 0.35.

My suggestion for who gets what: the 1v1 arena bot and the fill bots on Normal. The Spar trainer on Plain, because
it's for practising the basics in the lobby, and the Clash dummy is never touched (its whole job is a steady beat to
time against). This is Question 1 and Question 3.

## Piece 4: what it costs to run

A full round can have 23 fill bots thinking at once, every frame. The new brain makes its choices about 10 times a
second, not every frame, and the movement keeps running every frame as now. The choice for each bot is a few distance
checks and one weighted pick, which is cheap. I won't run a lag test on your PC. I'd measure the server's step time in
the Studio test with a full round of bots, before and after, and report the numbers.

## What stays as it is

The bot's eyes (0.2 s late), its reach guessing, its wild swings, its extra 0.15 s windup, its edge and rock steering,
the tutorial gate for the arena bot, the freeze button (`HT_BotsFrozen`), round holds and the Clash dummy's beat.
`PunchAs` keeps working exactly as it does. And every new bot move runs on the same rules and numbers as the
player's, so a balance change to a move changes it for bots too.

## What it touches

- `Core/BotBrain`: the state machine and the weighted pick, pure Luau with specs. This is where most of the work is.
- `DummyService`: calls the brain's choice and runs the move on the bot's body (the dash burst and jump lift on its
  `Momentum` state).
- `MoveService` and `CombatService`: "as a model" versions of the dash, jump, uppercut and dash punch, sharing the
  player code's checks instead of copying them.
- `design/game.json` (then `tools/gen_config.py`): the bot settings. `GameConfig.luau` is generated, never edited.
- Possibly the client, if bots' moves need drawing (see "Unsure").

Studio: none for building. One visit at the end, in a throwaway test place: a full round of fill bots for two minutes
with the server's traces on, then the 1v1 bot against me. Then you playing against it.

## Unsure

- Whether other players' screens animate a dash or jump that the server starts for a bot. The punch is drawn for bots,
  so I expect the move message to work the same way, but I haven't checked it.
- Whether `EndlagService` marks a bot's punch as landed the same way it does a player's (the hit-confirm cancel needs
  that). The lock is keyed by body, so probably yes, but `PunchAs` takes a different path into `startPunch`.
- How the bot's jump looks without the Humanoid's own jump state. It may need the jump animation started by hand.
- Bots fighting bots: in a full round most fights are bot against bot. Links make those fights faster and messier,
  which may be good (it looks like a real round) or may throw bots out of the ring much more often. I'd watch for it in
  the test and tell you the numbers (how long bots last in a round, before and after).

## How to judge it (your acceptance check)

- Stand 20 studs from the 1v1 bot: it sometimes dashes in or dash-punches you instead of only running.
- Let it land a punch: you sometimes see it carry on, dash after you or jump in, but never instantly; there's always a
  beat you can see.
- Dodge its punch: it never cancels a miss. You get your punish.
- Watch a full round from the side for a minute: the bots should dash, jump and chase like a crowd of players, and
  you shouldn't see one flicker between two moves or stand still for no reason.
- The Spar trainer and the Clash dummy play exactly as they do today, unless you pick otherwise.
- Play the bot for five minutes: you should be able to name what it's about to do from its startup before it hits.

## Questions for you

1. **Which bots get the links?** My suggestion: the 1v1 arena bot and the fill bots. The Spar trainer stays plain for
   practice, and the Clash dummy is never touched. Or should the Spar trainer use them too?
2. **Kit skills for bots.** Bots have no kit today. Giving them one (a random kit each, or the arena bot copying
   yours) is bigger than this plan, because the skills are all built around a player. My suggestion: leave skills out
   of this pass, and make "bots with kits" its own plan later. Or do you want them now?
3. **How hard?** Should the normal bot be beatable by a new player (my Normal), or a sparring partner that pushes you
   (Sharp)? Or should the arena bot's level be a choice in the game?
4. **Blocking.** Not part of the links, but a bot that never blocks is easy to read. Leave it out (my suggestion, for
   now), or add a small block chance with a cooldown?

## The owner's answers (2026-12-06)

"Yes, as suggested": the plan is agreed with every suggestion as written. The 1v1 arena bot and the fill bots use the
links on Normal. The Spar trainer stays Plain, and the Clash dummy is never touched. No kit skills for bots in this
pass: that's a plan of its own later. No blocking for now.

## Built (2026-12-06)

- `Core/BotBrain`: the links. `level` and `withLinks` (the one dial), `think` (Approach, Pressure, Confirm, Recover,
  with the gap and the least time), `upgrade` (the uppercut), `landsInside` (no dash that ends outside the ring),
  `chanceIn` (a chance per second, whatever the think rate) and the weighted `pick`. The edge test moved into
  `nearEdge`, which `steer` now shares. 11 new specs.
- `design/game.json`: `TestBot.Links = "Normal"` and a `BotLinks` section with Normal and Sharp. The Spar trainer
  has no `Links`, so it plays plain. The Clash dummy's code path is untouched.
- `MoveService`: `BotReady`, `DashAs` (the dash and the dash punch), `JumpAs`, `UppercutAs` and `DashReach`. They use
  the players' cooldowns, endlag, knock lock and dash rules. A bot's dash punch is followed and thrown by the same
  heartbeat as a player's, with the bot's extra windup.
- `CombatService`: a bot's punch now has a recovery lock like a player's (`EndlagService`), so a miss holds its dash
  and jump back and a landing lets them cut it. `BotLandedAt` and `BotLastHitNext` tell the brain about its punches,
  and `ThrowMove` takes a bot (no player).
- `DummyService`: thinks about links 10 times a second. A dash is flown on the bot's own movement as Momentum's
  eased burst, at the speed and length the server agreed. A jump is the lift on its root. A hit ends a bot's dash.
  Punches may be thrown as the uppercut.

## About my suggestions

The structure (a state machine with a weighted pick, reaction floors, the gap in each threshold, the one dial for
difficulty) is from the vault notes above. The states, the chances, the three steps and who gets what are my own
starting proposals. None of it is a move of my own invention: the bots only use moves you already planned.
