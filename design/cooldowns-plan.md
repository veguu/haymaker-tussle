# Cooldowns, endlag and startup: a plan (2026-12-06, for the owner's review)

The owner, 2026-12-06: "theres like no cooldowns in the game, after 4 m1s u can still keep spamming m1. u can also
spam dash too. we need cooldowns, endlag, startup".

Nothing here is built. Every number below is a starting value for the Feel tab, not a final one. Each one is
marked as coming from the code, from the reference games, or from me.

## What the game does today (read from the code, not assumed)

**The training area has no cooldowns, on purpose.** On 2026-11-18 you asked for free practice behind the training
wall: "the fight's limits are off". The server marks anyone standing there `HT_TrainingFree`. Every cooldown check
then lets them through: dash, uppercut, every skill, the blink, propulsion, and the ultimate meter, which reads as
full. If you were playing in the training area, the dash spam you saw is that rule, not a missing cooldown. Outside
it (the arena and the lobby floor), a dash has a 1.2 s cooldown (`CombatConfig.Dash.Cooldown`) plus 0.2 s of
endlag (`GameConfig.Endlag.Dash`). So the first thing I need to know is where you were playing. If it was the
arena, 1.2 s is too short for you, and that is a separate answer from the training area.

**The M1 string has no rest after its fourth hit, anywhere.** This one is a real gap, not the training rule. The
string's rules (`Core/Combat.comboStep` and `comboAfter`) send you back to hit 1 the moment the fourth hit is
thrown. All that stands between one string and the next is the fourth hit's own recovery: 0.26 s
(`Timing.Finisher.Recovery`). So four hits, a quarter of a second, four more, without end. A miss is worse: a
string punch that hits nothing sends you back to hit 1 with only the light punch's 0.14 s recovery, the same as a
hit. Clicking at the air throws a jab about every 0.31 s forever, and it never reaches the slower fourth hit at all.

**Startup and endlag exist, but they are short.** Each basic attack has a startup, an active time and a recovery
(`CombatConfig.Timing`). Hits 1 to 3 are 0.1 / 0.07 / 0.14 s. Hit 4 is 0.18 / 0.09 / 0.26 s. The running punch's
miss recovers in 0.45 s, the only basic attack that pays more for a miss. A class's Windup and Cooldown multiply
these: the Samurai's cuts are doubled, which you asked for in an earlier session because of "the lack of
startup/endlag". A 0.12 s input queue lets a click made near the end of a recovery go off on time. It never makes
a recovery shorter.

**What the reference games do** (`study/feel/refs-1/targets.md`, read frame by frame, one string per video):
- First motion to contact on a punch: GPO 0.12 to 0.13 s; Heroes Battlegrounds 0.23 to 0.28 s. Ours measured
  0.17 s for hits 1 to 3 and 0.25 s for hit 4.
- After the last hit, the attacker is back in idle at 0.45 s (GPO) and 0.47 s (Heroes Battlegrounds), and acts
  again about 0.5 s after it in TSB. Ours can throw the next punch 0.24 s after contact.
- What none of the videos shows: how long before a NEW string can start, because each video has one string. A
  web search for TSB's number found only community guides that disagree with each other, and nothing about the
  string itself. So the length of the rest below is my own starting value, not a measured one. A TSB or JJS video
  showing two strings back to back, filmed from the side, would settle it. That video was already on the owed list.

## The proposal, piece by piece

### 1. A rest after the string ends (the main fix)

When the fourth hit of a string has been thrown, M1 is locked for a "string rest" before hit 1 can come again.
I'd start at 0.9 s (my value), counted from the end of hit 4's recovery. Only M1 is locked. Dash, jump, block,
the uppercut and the skills come back when the recovery ends, as they do now. So after a string you choose:
chase the fighter you launched with a dash, use a skill, or wait. You cannot just start clicking again. That
matches your "skill, not spam" rule: the string is something you place, and when it ends you have to do something
else.

With the rest added, you can start a new string about 0.9 + 0.26 = 1.16 s after hit 4 goes out. That is almost
exactly how long the launched fighter currently takes to slide to a stop (1.17 s), so a second string can't
arrive before the first one's victim is back on their feet. I took this into account when picking 0.9.

The rest should be visible, or it reads as a dropped input. The ideal is the M1 icon on the HUD greying out and
filling back up, the same way the skills show theirs. Another session has unsaved edits in the HUD files
(`InterimHud`, `InterimHudController`), so I won't touch those files until that work is committed. Until then, a
refused click during the rest is logged by the recorder as "string rest", so your X marks can still show it.

### 2. A miss counts as a swing

Today a string punch that hits nothing starts the string over, which is how air-clicking became endless. The
proposal: every swing moves the string on, hit or miss. Four swings at nothing reach hit 4 (the slower, heavier
punch), and the rest from piece 1 follows. A miss gets a little more recovery than a hit, as the running punch
already does: hits 1 to 3 go from 0.14 s on a hit to 0.22 s on a miss (my value, between the hit and the running
punch's 0.45 s miss). A string that is started, misses and is left alone for a second still starts over at hit 1
(`ComboResetSeconds = 1`, unchanged). So a single missed jab costs you little. Spamming at the air costs a lot.

One thing to check with you: should a string that misses its first punch still be allowed to run its four hits
into someone who walks into it? I'd say yes, since the swings are already committed, but it's a design call.

### 3. Dash

Two separate questions, depending on where you saw the spam:
- **Training area:** I'd suggest training keeps real cooldowns by default, with a switch (a key, or the Feel tab)
  to turn them off for practising a combo. Otherwise practice teaches a rhythm the arena won't allow. This would
  change your 2026-11-18 rule ("the fight's limits are off" there), so it's your decision, not mine.
- **Arena:** raise the cooldown from 1.2 s to 1.8 s (my value, half again as long, following "don't jump to
  extremes"). Dash endlag goes from 0.2 to 0.25 s. The dash is short and fast (0.18 s for 18 studs), so most of
  what you feel as spam is how often it comes back, not how long it lasts. The HUD already shows the dash
  cooldown.

### 4. Startup and endlag on the punches themselves

Smaller changes, so the punches feel committed without becoming slow:
- Hits 1 to 3: startup 0.10 to 0.12 s, recovery 0.14 to 0.18 s. The pace between hits goes from 0.31 s to about
  0.37 s, close to GPO's 0.32 to 0.33 s and well inside the stun, so a string still connects. (`ChainHitstun` is
  0.55 s. It was set against a real string that ended 0.01 s short at an older pace, so I'll measure it again
  rather than assume.)
- Hit 4: startup 0.18 to 0.22 s, recovery 0.26 to 0.36 s. The attacker is then back to ready about 0.45 s after
  contact, which is where GPO and Heroes Battlegrounds both are (0.45 and 0.47 s).
- Charged, running and uppercut stay as they are. Their misses already cost more, and the balance passes set them.

The risk here is the animation. The clips are timed to land their fist on the current startup, and
`FistSpeedMax = 1` stops a clip from playing faster to catch up. A longer startup means the hit lands a little
after the fist, unless the clip slows to match. Slowing a clip is safe, so I'll check each class's contact frame
against the new startups before calling this done. If any class's fist lands visibly before its hit, I'll name it
and not change its timing. Clips are not re-keyed here: that would be animation work with its own plan.

### 5. All of it on the Feel tab

The string rest, the miss recovery, the dash cooldown and endlag, and the four startup/recovery values each become
a control on the Feel tab, so you can change them while playing. A pasted `feel "..."` line writes them into
`CombatConfig`. The pure rules (string rest, miss counting) go in `Core/Combat` with specs in `tests/`, and
`tests/Balance.spec.luau` gets a rule that no basic attack can be thrown again in less than its own startup and
recovery.

## Studio time

All of it is code and tests first, with no Studio. Then one short Studio visit in the test place, rebuilt fresh,
in free practice and on the arena floor:
- Four hits at a dummy, then a click held down: no fifth punch for about 1.16 s after hit 4.
- Clicking at the air: the fourth swing is the heavy one, then the rest.
- Dash twice: refused until 1.8 s (arena), and freely in training if you keep that rule.
- The recorder's lines for each refusal.

The background window draws 12 to 15 frames a second, so timings measured there are the game at that rate. Poses
cannot be measured there at all.

## How to judge it (your acceptance check)

Play a round. Click as fast as you can into someone. You should get exactly four punches, a clear pause, then four
more, with the pause long enough that you'd rather dash after them. Click at nothing and you should see the heavy
fourth swing come out and then a pause. Dash twice quickly in the arena: the second should be refused, and the HUD
should show it filling. If a string now feels sluggish between its own hits, that is piece 4, and its two values
are on the Feel tab.

## What I'm unsure of
- The rest's length (0.9 s): my value, not measured. The TSB/JJS side-on footage is the way to check it.
- Whether the clips' contact frames survive the new startups: to be measured per class before building piece 4.
- Bots: they use their own string clock (`botSteps`), and they will get the same rest so they don't spam either.

## Built (2026-12-06, the owner: "Looks good, build it")

The owner approved the plan without answering its four questions, so I went with my own suggestion on each:
- **Training area:** cooldowns are now ON there too. The Feel tab switch "Training area: no cooldowns" (0/1) brings the
  old way back. `LobbyService` marks `HT_NoCooldowns` (free practice and the switch on) and every cooldown check reads
  that mark instead of `HT_TrainingFree`. The ultimate meter is still full in free practice either way: it isn't a
  cooldown.
- **A string that misses still runs its four swings** into someone who walks into it.
- **The rest on the HUD:** there is no M1 icon on the HUD to grey out, so nothing shows the rest yet. The recorder logs a
  refused click with how long was left.

What changed:
- `Core/Combat`: `comboAfter` counts a miss as a swing; `stringRestEnds` and `restOver` are the rest. Specs in
  `tests/Combat.spec.luau`, and a rule for every class in `tests/Balance.spec.luau`.
- `CombatService`: the string moves on after every swing; the 4th punch sets the rest from the end of its lock; a
  punch request inside it is refused ("string rest"), unless free practice has its cooldowns off. Bots rest too.
- `CombatController` (client): the same rest, and it starts it if the server says a punch was the 4th when this
  screen didn't. The uppercut and the kits' swings don't wait for it.
- Numbers: hits 1 to 3 now take 0.12 s to land and 0.18 s to recover (0.22 s after a miss); hit 4 takes 0.22 s and
  0.36 s; the string rest is 0.9 s; the dash cooldown is 1.8 s and its endlag 0.25 s.
- Kept as they were, because they were set for one class: the Slayer's 0.2 s / 0.28 s cut and 0.36 s finisher startup
  (its finisher endlag goes 0.52 to 0.56 s), and the Inferno's 0.234 s kick (frame 17 of its clip).
- `ChainHitstun` 0.55 to 0.63: the hits got 0.08 s further apart, so the stun grows by the same, and the string holds
  together with the same 0.09 s to spare (`Feel.combo`).
- Feel tab: 7 new controls (miss recovery, last hit startup and recovery, string rest, dash cooldown and endlag, the
  training switch). `Core/Feel` now keeps a miss's own recovery when the hit's is changed, and writes an endlag
  number into the live endlag tables.

The clips (measured with `lune run lune/string_fit`). An M1 clip plays at the drawn speed or slower, never faster, so
the longer startups can't make a fist land before its hit. The Boxer's, Tempest's, Trickster's and Beast's fists now
land closer to their hits than before. But three kits' string clips are now slowed further than before, which
changes how they look: **Bruiser 0.77x to 0.64x of drawn speed, Dragon 0.87x to 0.72x, Frost 0.91x to 0.76x.** If
that looks sluggish, the fix is animation work: re-keying those clips with a held wind-up instead of a slowed one.
That would need its own plan. Changing a number here wouldn't fix it.
