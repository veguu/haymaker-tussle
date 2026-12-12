# Removing the charge boost: a plan (2026-12-06, for the owner's review)

The owner, 2026-12-06: "also i think we should remove the whole charging thing. however i still like the hold to
combine keys", then "but like remove the charging boost".

How I read it: **holding a key should no longer make a move stronger, longer or bigger. Holding one key while you press
another to make a combined move stays.** Today the game does both with the same hold. Your four keys (M1, Space, Q, F)
make combined moves by order: M1 then Space is the uppercut, M1 then Q the dash punch, Q then M1 the delayed strike,
Q with Space the aimed propulsion, F held is the block. Those are the "hold to combine" part, and none of them goes
away. What goes is the second job the hold does: the longer you hold, the more power you get.

Nothing here is built. Every number is a starting value, checked against the code on 2026-12-06 (`Config/CombatConfig`,
`Core/ComboInput`, `Core/HitRules`, `Core/Moves`).

## What charges today (read from the code)

Six moves grow with how long a key is held, and one more is built around a hold:

1. **The charged M1.** M1 goes on release. Held past 0.45 s it is no longer a string punch but one launching punch.
   Its launch grows from 50 to 75 studs/s over another 0.8 s, along with its hitstun (0.25 to 0.35 s), stagger (15 to
   28), reach (up to 1.15x) and, at a full charge, a short shockwave (1.3x reach, 1.15x width). It has its own timing
   (`Timing.Charged`), its own drawn-back hold pose, its own clip per kit (the Boxer's overhand haymaker `BoxCharged`;
   each elemental kit throws its Hit4 as the charged punch), and its own effects in `Fx/M1`.
2. **The standing jump.** Space at rest charges, and jumps on release: 55 studs/s up at a tap, 125 at a full 0.9 s
   charge. (A running jump goes at once and doesn't charge.)
3. **The standing dash.** Q at rest charges: 22 studs in 0.3 s at a tap, up to 85 studs in 0.09 s at a full 1 s
   charge, and at 95 % charge it is the sonic-boom dash with its own effect. The camera narrows as it charges
   (`Camera.ChargeFovMax`). (A running dash is a burst and doesn't charge.)
4. **The uppercut** (M1 then Space, at rest). Holding both charges it from 0.55 to 1.2 power: a launch of 37 to 80
   studs/s. Balance pass 2 set those numbers, and you called it a ring-out move.
5. **The dash punch** (M1 then Q). It adds up to 12 launch and 20 stagger for how long M1 was held.
6. **The aimed propulsion** (Q with Space). 85 studs/s at a tap to 150 at a full 1 s charge. It also sets how strong
   a slam out of it can be (`StrengthMin` up the scale).
7. **The Sniper's air shot.** M1 held in the air: the body stops dead while the shot draws and it fires by itself
   at a full draw. Its power doesn't grow with the hold. The hold is the move itself (a float and an aim), not a boost.

The kits' R and T skills are already held with no boost: "How long it was held changes NOTHING about it"
(`CombatService` header, your rule of 2026-11-15). They stay as they are.

## The proposal, move by move

### 1. M1: one punch, whatever the hold

Letting go of M1 always throws the punch the string is on (or the running punch when you're fast), however long it was
held. The charged punch goes: its launch, its wave, its timing, its hold pose and its clip choice. The ways to launch
someone with M1 are then the string's 4th hit and the running punch, both with fixed numbers that balance pass 1 already
checked.

The punch stays on release, not on press, because "M1 then Space" and "M1 then Q" need M1 to be down without having
thrown anything yet. If M1 threw on press, the uppercut and the dash punch would always start with a wasted jab. A tap
is short, so the release costs about a tenth of a second. The other choice would be: M1 throws on press, and the
uppercut and dash punch use a different first key. That's a bigger change to your controls, so I'm not proposing it.

One thing to decide: should holding M1 still show something (the arm drawn back) while you decide whether to add Space
or Q? I'd say no: the punch should look the same however long you held, so nothing should hint at a charge. While
held, the body stays in its stance.

What it removes from the project: `Punch.Charged*`, `Punch.ChargeSeconds`, `WaveReach`/`WaveWidth`, `Timing.Charged`,
the "charged" kind in `HitRules` (and its specs, rewritten to say a hold is a tap), the class `ChargeReach` numbers,
and the charged swing in `AnimController`, `M1Play` and `Fx/M1`. The Boxer's haymaker clip and the effects stay in
the files, unused, in case you want them back as a move of their own. The balance spec's "a charge has to be held"
rule is replaced by "a hold is never stronger than a tap".

### 2. The standing jump: one height

Space at rest jumps at one fixed upward speed. I'd start at 90 studs/s (my value, between the old tap's 55 and full
charge's 125). A running jump already lifts 50 + 0.45 x speed up to 95, so a standing jump would be about as high as
a fast running one. It still goes on release, so Space can be held to make the propulsion with Q. A jump on press
would fire before Q could join it.

### 3. The standing dash: one length, and the sonic boom

Q at rest dashes a fixed 30 studs in 0.22 s (my values: a little longer than the running burst's 18 studs, the same
time). The charge-up camera narrowing goes. **The sonic-boom dash and its effect go with the full charge**, unless you
want it kept as something else. That is the biggest thing lost here, and it's your call (question 2 below).

### 4. The uppercut: one power

M1 then Space throws one uppercut at power 1.0: a launch of 67 studs/s (my value, between 37 and 80), with the 2.5 s
cooldown it has now. That keeps it a ring-out move without reaching the old full charge's 80. Holding both keys longer
does nothing.

### 5. The dash punch: no M1 bonus

Its launch comes only from the dash's speed (50 + 0.15 x speed, so 59 to 78), as balance pass 1 set. The +12 launch
and +20 stagger for a held M1 go.

### 6. The aimed propulsion: one push

Q with Space pushes at a fixed 120 studs/s along the aim (between 85 and 150), and a slam out of it counts as a
middle-strength takeoff. The combination itself stays exactly as it is: either order, or Q just after a running jump's
Space.

### 7. The Sniper's air shot: kept

Its hold is the move (stop in the air, aim, fire), not a power-up, so I'd leave it. If you count it as "charging",
the replacement would be a shot fired at once on the press in the air, with no float.

## What stays

All the key combinations and their order rules (`Core/ComboInput`). F held is still the block. The R and T skills.
Every cooldown and the string rest from the last change. `MaxHoldSeconds` (a key held 4 s goes off by itself) stays, so
a forgotten hold still does something.

## Studio time

All of it is code and specs first, with no Studio. Then one short visit in a rebuilt test place: hold M1 for 2 s on a
dummy (a string punch, same strength as a tap), hold Space and Q at rest (the same jump and dash as a tap), M1+Space
held long (the same uppercut as a quick one), Q+Space (the same push). The recorder lines and server traces are the
proof. The window will be in the background, so heights and distances measured there are at 12 to 15 frames a second
and would only prove the wiring.

## How to judge it (your acceptance check)

Hold any key as long as you like: nothing comes out stronger, longer or bigger than a tap. Combos still work exactly as
before: M1 then Space is an uppercut, M1 then Q a dash punch, Q with Space a propulsion, F a block. A long M1 hold
followed by a release gives a normal string punch.

## Questions for you
1. Does that match what you meant: no boost from holding, combos stay, the Sniper's air shot stays?
2. The sonic-boom dash (a full standing charge) goes with the charge. Drop it, or keep it as its own move?
3. The fixed values: standing jump 90, standing dash 30 studs, uppercut 67 launch, propulsion 120. Fine to start, or
   should any lean to the old tap or the old full charge?
4. While M1 is held, before you add Space or Q: plain stance (my suggestion), or keep the drawn-back arm?

## The owner's answers (2026-12-06)

"well yes. also we removed the weapon classes like sword and sniper. just buff all the movement stuff to accomodate the
lack of boosting", then "ohh yea were removing that tp dash". So: no boost from any hold, the combos stay, the sonic-boom
dash goes, the Sniper's air shot needs no keeping (the class is gone), and every movement move comes out stronger than
the plain values proposed above.

## Built (2026-12-06)

What a hold does now: nothing but let another key join it. Every number below is a starting value for play.

- **M1.** `Core/HitRules` has no "charged" kind: `kind(cfg, speed)` gives the chain or, at speed, the running punch.
  `HitRules.charge`, `Punch.ChargeSeconds`, the `Charged*` and `Wave*` numbers, `Timing.Charged`, the classes'
  `ChargeReach` and `EndlagNames.Charged` are gone. A long-held M1 throws the punch the string is on. On the floor a
  held M1 shows nothing (the body stays in its stance). Others no longer see your "Charged" swing.
  `Punch.TapSeconds` stays only for the old air-shot code, which no class uses.
- **Standing jump:** one height, `Jump.StandingUp` 110 (was 55 at a tap to 125 at a full charge). Its airtime counts
  as a takeoff of strength `Jump.StandingStrength` 0.8 for the slam.
- **Standing dash:** `Dash.StandingDistance` 50 studs in `StandingSeconds` 0.2 (was 22 in 0.3 at a tap, up to 85 in
  0.09). The sonic boom, its camera kick, the charge sparks while Q was held and the charge narrowing of the view
  (`Camera.ChargeFovMax`) are gone. The gust plays at `StandingFxPower` 0.5.
- **Running moves, buffed:** burst `Dash.BurstBase` 60 -> 70; running jump `UpPerStud` 0.45 -> 0.5 and `UpMax`
  95 -> 105. (`Slam.JumpDistance` 37 was measured with the old jump and should be measured again in play.)
- **Propulsion:** `Propulsion.LaunchSpeed` 135 (was 85 to 150), slam strength `Strength` 0.85 (was 0.45 to 1). Its
  gust plays at `FxPower` 0.75.
- **Uppercut:** `Uppercut.Power` 1.0: a launch of 67 for the plain class (was 37 to 80). Its 2.5 s cooldown stays.
- **Dash punch:** the dash's speed only (59 to 78); the +12 launch and +20 stagger for a held M1 are gone.
- **Delayed strike:** stagger `DelayedStrike.Stagger` 45 (was 25 to 65).
- **Bloodlust:** a launch of `Bloodlust.HeavyLaunch` 75 or more still counts as a heavy hit (it read the charged
  punch's top launch, the same 75).
- The interim HUD's "CHARGING" line is gone.
- Specs: the charge tests became "a hold is never stronger than a tap" tests (Balance, HitRules, Moves); 902 pass.
  `lune/balance_sheet` has no charged rows and one uppercut column set.

Not changed: the clips and effects of the charged punch (`BoxCharged`, the kits' "Charged" entries in `AnimController`,
`Fx/M1`), kept unused in case the haymaker comes back as a move of its own. `Core/Momentum.chargePower` (old, unused).
Not play-tested.
