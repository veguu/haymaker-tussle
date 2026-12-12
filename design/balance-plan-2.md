# Balance pass 2: the uppercut, frozen targets, stacked knocks, the slam and the skills (2026-12-06)

**Agreed by the owner on 2026-12-06 ("Yes, ring-out uppercut": question 1's numbers, and the recommended answers to
the rest) and built the same day.** The numbers are in `Config/CombatConfig` (each with what it was), the rules in
`Core/Combat` (`uppercutArc`'s ceiling, `shatter`), and `tests/Balance.spec.luau` holds every class to them. The sheet
before is `study/balance/sheet-before-pass-2.md`; the sheet now is `study/balance/sheet.md`.

**Checked in play later the same day** (the first try failed: the PC had seven Studio windows open and under 1 GB
free). From the server's own lines and the recorder: a quick uppercut hit a practice dummy at strength 36 (launch 37,
lift 55) and the dummy was stunned for 0.26 s; a full one hit at strength 80 (launch 80, lift 120); away from the
practice area a second uppercut 1.07 s after the first was refused with "cooldown 1.43" left and a third at 2.99 s
went through; after a light slam the next punch was allowed about 0.40 s after landing. Not checked in play: a hit on
a frozen target, stacked knocks and a heavy slam, which the tests cover.

What follows is the plan as it was agreed. It follows `design/balance-plan.md` (pass 1, built) and uses the same
yardstick: the string's last hit, 70. The figures are from `study/balance/sheet.md`, which now also works the uppercut
through the game's own rules and lists every skill by kit, and from a reading of the skills' server code
(`SpecialService`, `CombatService:Strike`, `MoveService`), whose main claims I checked at the lines myself.

## What is wrong

**The uppercut is the strongest thing in the game, and it is free.** Hold M1 and press Space. A quick one (Space
tapped) launches at 69 outward with 55 of lift for the plain class: as hard as the string's last hit, with a 0.14 s
startup, a wide arc (50 degrees either side, about 10 studs of reach) that can hit several fighters, and nothing to
wait for. Fully charged (Space held just over a second) it launches at **150 outward, a 188-stud slide, with 120 of
lift**; for the Bruiser 172, a 248-stud slide. The arena is 97 studs in radius. Its settings give it a 5 second
cooldown that the code never applies, and pass 1's ceiling does not cover it. It also gives no hitstun at all, so the
one who was hit can act in the air at once.

**A frozen target takes half as much again from anything.** The Frost kit's dash freezes whoever it passes for a
second, and the next hit from anyone launches and lifts 1.5 times as hard: a full uppercut on a frozen target is 225
(the Bruiser's 259), a Maul's last rake 158.

**Two knocks close together add up.** A new knock is added to the one a body is still carrying, up to 250 in all. So
any two launchers landed in quick succession, by one fighter or two, send someone further than either was meant to.

**A light slam locks the slammer for 0.75 s, a heavy one for 0.33 s.** The light one is meant to be 0.12 s
(`CombatConfig.Overrides.Endlag.Slam`), but a leftover number from an old Bruiser move with the same name wins. So the
weaker slam costs more than the stronger, by accident. I have not fixed it without asking, because the accident is
also what stops light slams being spammed: at 0.12 s you could jump and slam about twice a second, stunning everyone
within 4 studs each time.

**The skills are in a sensible band, with nothing over them.** On their 6 to 9 second cooldowns they launch from 45 to
105 (the Beast's last rake is the highest, the Boxer's gut punch is 95). That is where they should be on the ladder.
But nothing holds them there: a skill's numbers are passed to the hit as they are, with no ceiling.

## The changes, with starting numbers

**The uppercut becomes a strong punch with a wait.** Its outward launch goes from 69 to 150 down to **37 for a quick
one and 80 fully charged**, with its lift left as it is (55 to 120): it is an uppercut, so it should send someone up
more than away. It comes under the M1 family's ceiling of 95, so no class takes it past that. It gets the cooldown its
settings always claimed, at half the size: **2.5 s**. And it stuns for 0.25 s like the other launchers. A quick
uppercut then slides someone about 11 studs and pops them up; a full one about 53 studs, a little further than the
string's last hit, for a second of charging and a 2.5 s wait.

**A frozen target takes a quarter more, not half more**, and never more than the skills' ceiling below.

**One ceiling for skills: 110.** No skill, and no hit on a frozen target, launches above it. Nothing reaches it today
(the highest is 105), so this changes no skill; it is there so the next number cannot bring a ridiculous hit back.
The M1 family, with the uppercut now in it, stays under 95.

**Stacked knocks stop at 120** instead of 250. Two hits can still add, enough to reward a follow-up, never enough to
double a launch.

**The slam's lock is made deliberate: 0.40 s for a light or medium slam, 0.50 s for a heavy one.** The heavier slam
costs a little more, as it should, and both are long enough that a slam cannot be thrown twice a second. A heavy slam
stuns for 0.9 s, so it still leaves the slammer well ahead.

## What stays

Every skill's own numbers. I would not touch a skill's strength until you have played them against the new punches:
two worth watching when you do are the Inferno's Combust (a 9-stud blast at 80 that comes out in 0.12 s, the fastest
strong hit in the game) and the Bruiser's Quake (16 studs across, cannot be interrupted, breaks a guard in its
middle). The slam's stuns and areas. The ultimate, which is a certain ring-out by design once its meter is full and a
launch of 60 or more lands: after this pass a quick uppercut no longer opens it, and a full one still does.

## How I will check it

The sheet is run again beside today's. The balance tests gain four rules: the uppercut is under the M1 ceiling for
every class; no hit on a frozen target passes the skills' ceiling; a body never carries more than the stacking limit;
and a heavy slam never locks for less than a light one. In play I can read the server's own line for an uppercut's
launch and time its cooldown. Whether it feels fair is yours.

## What this is based on, and what I am not sure of

The figures are the game's own. The proposed numbers are my own design. I am least sure of the uppercut's shape:
whether you see it as a way to knock someone out of the ring (then 37 to 80 outward is right) or as a way to put them
in the air for a follow-up (then it should go almost straight up, and the outward number should be smaller still).

## Questions for you

1. **The uppercut: 37 to 80 outward, 2.5 s cooldown, under the ceiling?** I recommend yes.
2. **Or should the uppercut send people mostly UP**, with only about 20 to 45 outward, as a set-up for an air punch or
   a slam and not a ring-out move? Say which you mean; question 1's numbers are what I would build otherwise.
3. **Frozen bonus from half more to a quarter more?** I recommend yes.
4. **Stacked knocks capped at 120?** I recommend yes.
5. **Slam lock 0.40 s light and medium, 0.50 s heavy?** I recommend yes. The other choice is the 0.12 s it was meant to
   have, which makes light slams spammable.
