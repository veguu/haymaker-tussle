# Flow: making the fight follow the player's intent (a diagnosis and proposal, 2026-12-06, for the owner's review)

The owner, 2026-12-06: "i think the most important part of game design is making the game reflect the player's
intentions, which is why i wanted to make a very free combat system that rewards creativity. however at the moment all
the different moves are sorta just bunched together in a complicated and not smooth way. what do you think needs to be
done to improve not jsut the feel, but also the FLOW of our system?"

Nothing here is built. Everything below was checked against the code on 2026-12-06 (`Core/ComboInput`,
`Core/Endlag`, `Controllers/MoveController`, `Controllers/CombatController`, `Config/CombatConfig.Input` and
`.Timing`). What is research and what is my own reading is marked as it comes up.

## What "flow" means here

Feel is what one move is like: how fast it starts, how hard it hits, how it sounds. Flow is what happens
*between* moves: whether the thing you want to do next comes out the instant you ask for it, and whether one move
leads naturally into the next. A game can have great feel and no flow. Every punch is crunchy, but the fight is a
series of separate actions with gaps and surprises between them. That is what "bunched together, not smooth" sounds
like to me.

Three things make flow, and the action-game writing agrees on them (research, sources at the end):

1. **Response.** The time from pressing a key to seeing something happen. It has to be short, and above all it
   has to be the *same every time*. A Bloodborne analysis splits responsiveness into exactly these two: delay and
   consistency.
2. **Readable rules.** The player has to be able to predict which move a key will give. If the same key gives
   different moves depending on timing the player can't feel, the game looks random. It stops reflecting intent.
3. **Links.** Moves have to be able to hand off to each other at chosen moments: cancels and buffered inputs. Without
   links each move is an island. The player waits for it to end before thinking about the next. With links, the
   player plans *through* moves, and creativity is choosing which link to take.

Our system is weak on all three. The causes are structural, so tuning numbers won't fix it. Here is why, piece by
piece.

## Problem 1: every move goes off when you let go, and there's no charge left to justify it

**What is there today.** In `Core/ComboInput`, M1, Space at rest and Shift (the dash) all fire on **release**. So
the punch comes out when you let go of the mouse button, not when you click. That was right while holding charged
the move: the release was the moment you chose the power. This morning the charge was removed, but the release
trigger stayed, because the owner wanted to keep "hold to combine keys". So now:

- A fast click feels nearly instant. A normal, relaxed click adds roughly 80 to 150 ms of the finger resting on the
  button before anything happens (my estimate of a typical click; it varies a lot from person to person).
- If you hold M1 out of habit, nothing happens until you let go, or until `MaxHoldSeconds` (4 s) runs out. I proved
  it today in the test place: M1 held 2 s gave a punch at 2.07 s.
- A standing jump waits for Space to come up. A running jump goes at once. The same key has two different
  delays, depending on a speed line (8 studs/s, `Input.MoveSpeed`) the player can't see.

Research backs this up: the Inversus developer moved a shot from press to release and players felt it as input lag,
"because release timing varies from person to person". Their fix was to make something happen on press.

**Why it hurts flow.** Response is no longer the same every time, so the player's timing never settles. Every
link you try to make lands a little late, by a different amount each time.

## Problem 2: two-key combos depend on order and overlap, at speeds people can't control

**What is there today.** Six moves come from pairs of keys, and *which key went down first* decides the move:

- M1 then Space at rest: uppercut. Space then M1: nothing combined (a jump, then a punch in the air).
- M1 then Shift: dash punch. Shift then M1: the delayed strike.
- Shift with Space: propulsion, in either order. Or Shift within 0.14 s after a running jump's Space.
- M1 while in the air from your own jump: the slam.

And while one key of a pair is held, the other key's move is held back too, waiting to see whether this becomes a
combo.

**Why it hurts flow.** In a fast exchange, a player who means "punch, then dash away" will often still have M1
down when Shift goes down. The game reads that as the dash punch, a different move from the one they wanted. Two
fingers going down 50 ms apart in one order or the other is not something people control reliably. So the same
intent gives different moves. That is exactly the "doesn't reflect my intention" problem. The vault's battlegrounds
playbook warns about the same thing from the phone side: "combos that need two simultaneous presses are often
impossible on a phone" (`10 Game Design and Genres/Genre Playbook - Battlegrounds and Arena Fighters.md`).

The other cost is that every plain move waits for its key to come up, *because* that key might still become half
of a combo. Problem 1 and Problem 2 are the same knot: release-firing exists to keep combos possible.

## Problem 3: nothing cancels into anything

**What is there today.** `Core/Endlag` gives each fighter one `busyUntil`. While it runs, no move may start.
There is no cancel table anywhere in the code. The only thing that interrupts a move is being hit (a hit cancels
held charges). The queue that remembers an early press is 0.12 s (`Timing.QueueSeconds`) and covers only some
moves: M1, dash, propulsion, uppercut, jump. On top of that, `Input.PunchHoldsJumpBlock = 1` makes a jump and a block
wait for a punch to finish, which was your pick on 2026-12-05 ("Yes, make them wait").

**Why it hurts flow.** Every move is a commitment to its whole length, and the only way to "string" moves is to
wait out each one exactly. Creativity in action games mostly comes from cancels. In Devil May Cry, God of War,
Smash, and on Roblox in The Strongest Battlegrounds (its "micro dash" and "backdash cancel": a move used right
after a dash *replaces the rest of the dash*), the expression is in *where you cut a move short* and what you go
into. A free system without cancels is free in the menu but rigid in the hands.

The vault's combo note puts a buffer at 0.1 to 0.2 s. Ours is at the low end of that. The bigger issue is that the
buffer doesn't cover everything, so some presses are remembered and some are eaten, and the player can't tell
which.

## Problem 4: the same key means different things by invisible state

Space is an instant jump when moving, a delayed jump at rest, half of an uppercut if M1 is down, half of a
propulsion if Shift is down, and nothing in the air. M1 is a punch, a running punch above 45 studs/s, an air punch,
a slam only if the jump was yours, a counter while blocking, and the second half of the delayed strike after Shift.
Each one is reasonable alone. Together, the player has to track speed thresholds, who started the jump and which
finger landed first, all at once. That is the "complicated" feeling.

## What I'd change: the principles

These are my design recommendations. The principles are standard action-game practice (research). How they're
applied to our moves is my invention, and every point is for you to accept, change or reject.

**A. Act on press, always.** Every move starts on the frame its key goes down. No move waits for a release. That
alone makes the game feel faster without changing a single move's timing.

**B. Combine keys by holding one as a modifier, not by order.** Today the combo is decided by which key went down
*first*. I'd make it: **a held key changes what the next key does**, the way Shift-click works on a computer. You
still "hold to combine keys", which you said you like, but the move goes off on the *second key's press*, not on a
release. And the first key's own move has already happened by then.

Two ways to do it (Question 1):

- **B1, direction instead of a second action key** (Smash Bros' model): the dash punch becomes "M1 while
  dashing", the delayed strike becomes "M1 just after a dash ends", the uppercut becomes "M1 while holding Space on
  the ground"... Moves come from *what you're doing* plus a key, which is the most readable.
- **B2, the move happens, and the second key turns it into the combo move** (a cancel, really): Shift goes down, the
  dash starts at once, and M1 during the dash turns it into the dash punch. M1 goes down, the punch starts at once,
  and Shift during its startup turns it into the dash punch.

My pick is B2 for the punch-then-something combos, and B1 for the rest. The idea is that the first key always does
its own move at once, and the second key *upgrades* it. Concretely, as a starting proposal:

- **Dash punch:** M1 during a dash, or Shift during a punch's startup. Both come from the same intent, "I want to
  close in and hit", so both orders give it. Today's M1-then-Shift and Shift-then-M1 give two different moves.
- **Delayed strike:** I'd move it onto something with a clear identity, M1 held during a dash's endlag, or retire it
  (Question 3). Its whole reason today is order (Shift first, then M1), and order is the thing I want to remove.
- **Uppercut:** Space during a standing punch's startup or active frames. The punch turns upward. At rest the jump
  goes on press like the running jump, so Space no longer waits.
- **Propulsion:** Shift in the air after your own jump (no timing window, just "dash in the air"). This replaces
  both Shift+Space orders and the 0.14 s window.
- **Slam:** unchanged (M1 in the air from your own jump), and so is the counter (M1 while blocking).

**C. A cancel table: the "links".** Write down, in one table in config, which move may cut which, and at what point
in it. My starting proposal is three rules, small on purpose:

1. **Hit-confirm cancels:** a punch that *lands* may cancel its recovery into the dash, a jump or a kit skill. A
   miss may not. That keeps the existing "whiffs are punished, hits are rewarded" rule, and makes landing a hit the
   moment the fight opens up. This is the core of combo creativity.
2. **Movement cancels attacks' starts:** a dash during the first part of a punch's startup (say the first 0.05 s)
   aborts the punch, for feints. Your feel call: feints are a big part of a "free" fighter, but they also make
   reads harder (Question 4).
3. **Attacks cancel the end of a dash** (TSB's micro dash): a punch or skill during the dash's last part replaces
   the rest of it, so the dash flows straight into a hit.

Each cancel still costs the cooldown of the move you cancel *into*, so it can't be spammed. And the string rest
after the 4th punch stays.

**D. One buffer for everything.** Every key press that comes during recovery is remembered for the last 0.15 s and
goes off the first frame it legally can. Only the newest press is kept. Today it's 0.12 s for some moves and
nothing for others. This includes the kit skills (Q and E), which have no queue today.

**E. Show the state.** If a key's meaning depends on state, show the state. The speed bar already shows the running
punch line. Two more small reads: a flash on the character at the moment a cancel window opens after a landed hit
(a "you can go now" cue, the way many fighters flash on a hit-confirm), and the HUD's dash slot showing its
cooldown. This is my suggestion, and the look of it is a design piece of its own for later.

## What I'd keep

The string of four with its rest. Cooldowns and endlag (they set the rhythm; cancels only open chosen doors in
them). Every move that exists. The block and counter on F. The no-charge rules, the plain running and the Shift
dash from today. The rule that the server decides everything: cancels and the buffer are checked on the server
exactly like moves are now.

## What it touches

`Core/ComboInput` is rewritten: press-based, with modifiers. It's the right file to write again rather than
patch, since its whole premise was "fire on release". `Core/Endlag` gains a cancel check: `busyUntil` stays, plus
"may this move cut that one at this moment". The server's `ComboInput.holds` order checks become state checks.
`MoveController` and `CombatController` lose their release paths. Specs: ComboInput's are rewritten with the module,
and new specs cover each cancel rule. The test count goes up, not down. The `HudTheme` guide's text changes.

No Studio is needed until the play test. Then one test place visit, and then **you playing it**, because flow is
the one thing no trace can judge.

## Unsure

- Whether press-firing makes the dash punch harder to hit on purpose. Today you can line it up by holding M1 then
  tapping Shift. Under B2 you'd press Shift during the punch's 0.12 s startup. That's tight. If it is, the window
  could be "during startup or the first part of the active frames".
- How the kits' own skills fit the cancel table. I'd start with all of them as "can be cancelled into after a landed
  hit, cannot be cancelled out of".
- Bots: `Core/BotBrain` presses keys through the same rules, so it will need a pass to use the new links.
  **Wrong (checked after the build):** bots don't press keys. `BotBrain` only steers and decides when to punch, and
  `CombatService:PunchAs` throws the punch directly. They have never dashed, jumped, used the uppercut or used a
  skill, so this pass changed nothing for them. Teaching them the links would be new bot behaviour, a design piece of
  its own.

## How to judge it (your acceptance check)

- Click once, relaxed: the punch starts as your finger goes down, not when it comes up.
- Press Space at rest: you jump at once.
- Punch, then dash away fast and sloppily: you always get a punch then a dash, never a dash punch by accident.
- Land a punch, then press Shift during its recovery: you dash at once. Miss a punch and do the same: you wait for
  the recovery, as now.
- Mash M1 a little early during the string: no click is eaten.
- After ten minutes, try a string of moves you haven't tried before. The test is whether you can *plan* it and get
  what you planned.

## Questions for you

1. Combining keys: B2 for the punch-then-something combos and B1 (state plus a key) for the rest, as above, or
   another way?
2. Is it OK that every move goes off on press? It means "holding" never does anything by itself any more. Holding
   only matters as a modifier.
3. The delayed strike: give it a new trigger (M1 held through a dash's endlag), or retire it?
4. Feints: may a dash cancel the very start of a punch?
5. Hit-confirm cancels: after a *landed* punch, which moves may cut its recovery: dash, jump, kit skills, all
   three?
6. `PunchHoldsJumpBlock` (a jump and a block wait for a punch to finish) was your pick yesterday. With cancels,
   I'd keep it for a *missed* punch and let a *landed* one be cancelled into a jump. OK?

## About your own opinions

You asked whether your opinions are worth much here, since you don't know much game design. They are the most
valuable input this plan has. "The game should reflect the player's intentions" is the principle the best action
games are built on. It's the same thing the Bloodborne and Inversus writing says in technical terms. What I can
bring is the vocabulary and the mechanics (buffers, cancels, press versus release). What only you can bring is
whether it *feels* like your intent coming out, and that's the acceptance check.

## Sources (research)

- God of War cancel methods (buffered vs instant cancels):
  https://www.gamedeveloper.com/game-platforms/combat-canceled-i-god-of-war-i-action-game-design
- Inversus, press vs release and perceived lag: https://gamedeveloper.com/design/reducing-perceived-attack-delay-in-inversus
- Bloodborne, responsiveness as delay plus consistency:
  https://gamedeveloper.com/design/bloodborne-what-defines-responsive-controls
- Input buffering and action cancelling:
  https://medium.com/@yosispring/input-buffering-action-canceling-and-also-forbidden-knowledge-47a3f8a95151
- The Strongest Battlegrounds techs (micro dash, backdash cancel): https://rblxguide.com/games/the-strongest-battlegrounds/techs
- Vault: `08 Animation/05 Systems/Combat Combo Systems.md` (one-press buffer, 0.1 to 0.2 s);
  `10 Game Design and Genres/Genre Playbook - Battlegrounds and Arena Fighters.md` (100 to 200 ms buffer;
  two-key presses on phones).

## The owner's answers (2026-12-06)

"yes for combinign keys, and honestly i think we should jusst remove the delayed strike its pretty bad". Taken as the
plan agreed. For the questions not answered, my picks went in as proposed: every move goes off on the press (2); a
landed punch can be cut into a dash, a jump or a kit skill (5); "a jump waits for a punch" stays for a missed punch
only (6). The feint (4) was dropped: "Shift during a punch's startup" is the dash punch's upgrade, so it can't also be
a dash that cancels the punch. The two wanted the same keys at the same moment, and the dash punch was the one agreed.

## Built (2026-12-06)

- `Core/ComboInput` written again: every move on the press, combined moves as upgrades, no release triggers, no
  order rules. Its spec was rewritten too (16 tests, was 15).
- Upgrades: Space during a standing punch's startup is the uppercut. Shift during a punch's startup is the dash
  punch, and so is M1 during a plain dash (what is left of that dash, no second cooldown). The punch taken back is
  undone on both sides: its lock, cooldown, side, step and string rest (`CombatController` `CancelStartup`,
  `CombatService:CancelStartup`). Other screens get "upgraded" and stop its swing. The server only allows an upgrade
  while it still has the punch in its startup (plus `Input.UpgradeSlack` 0.05 s).
- Shift in a flight of your own is the propulsion. The Shift + Space combo and its 0.14 s window are gone.
- The delayed strike is gone: its config, `Moves.delayedStagger`, the server's dash-follow branch and the client's
  move.
- Hit-confirm cancels: `Input.HitCancels = { Dash, Jump, Skill }`, `Core/Endlag.hitCancels`. After a landed punch
  those three may start at once, on both sides. A miss still waits its recovery out.
- One buffer: `Timing.QueueSeconds` and `Punch.BufferSeconds` 0.12 -> 0.15. Kit skills are queued too, not only the
  specials. The newest press wins.
- E (the kit's attack skill) goes on the press. It was held to wind up and thrown on the release.
- The controls guide now lists the uppercut and the dash punch, and the balance sheet's labels follow.

Rule C3, built later the same day (the owner: "Yes, build it"): a kit skill pressed from halfway through a plain
dash's flight (`Input.DashEndCancels = { Skill = 0.5 }`, `Core/Endlag.dashCancelAt`) goes at once and takes over the
rest of it. The flight ends there at its exit speed (`MovementController:CutDash`), and the dash's lock is cut. A skill
pressed earlier waits for that point, through the buffer. Only a landed punch waives the punch's cooldown; the dash's
end cuts only the dash's own lock, so "punch, dash, skill" can't skip the cooldown. The propulsion and the dash punch
can't be cut.

Checked in Studio (a throwaway test place with timings stretched there only, because the test tools press keys
about a second apart), through the server's traces and a client log:

- A punch goes on the press ("held 0.00 s").
- M1, then Space in its startup: "punch upgraded in its startup", then "Uppercut thrown".
- M1, then Shift in its startup: the punch is upgraded, and the dash punch dashes.
- Shift, then M1 during the dash: "move started: dashPunch", which punches on arrival.
- A landed jab with a 4 s recovery, then Shift 0.5 s later: the dash goes at once. A missed jab, then Shift: no dash.
- A standing jump, and E firing the kit skill on the press.

Not play-tested by the owner.
