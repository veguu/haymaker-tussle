# Balance pass 1: strength from skill, not from spam (2026-12-06)

**Agreed by the owner on 2026-12-06 ("Yes, build it", with the recommended answers) and built the same day.** The
numbers are in `Config/CombatConfig` (each with what it was), the rules in `Core/HitRules` and `Core/Moves`, and
`tests/Balance.spec.luau` holds every class to them. The sheet before is `study/balance/sheet-before.md`; the sheet
now is `study/balance/sheet.md`.

One thing was added while building: the most speed a punch is credited with went from 115 to 100 (the meter's top
speed), because a punch thrown during a dash was being credited with more speed than running can reach.

Checked in play (the server's own line for each throw): a tap standing or running at 36 is a string punch; holds of
0.2 s and 0.3 s are now string punches, where both used to launch; a 0.7 s hold is a 34 % charge launching at 58;
a 1.4 s hold is a full charge launching at 75. **Not checked in play:** a running punch at 60 or more. The test
tools could not hold Shift in a window that is not in front, so the body never got past 36; that rule is covered by
the tests and the sheet only. Whether any of it feels fair is the owner's to judge.

What follows is the plan as it was agreed. The sheet this plan rests on is `study/balance/sheet.md`, made by
`lune run balance_sheet` from the game's own rules and numbers, so every figure below is what the game does today,
not an estimate. This plan covers the M1 family: the string, the running punch, the charged punch and the dash punch,
and the class multipliers on them. The kits' skills, the uppercut, the slam and the ultimates are not changed here.

## What you asked for

"i think i made a bunch of stuff regarding like charging makes u stronger, more momentum makes u stronger, hitbox
increases, and all that ... a lot of that is terribly unbalanced and i want things to require more skill and less spam
so pls make things less overpowered. you can change the required speeds/charge timings to balance it out, but i dont
want any ridiculously strong attack."

## What the sheet shows is wrong

**One tap while running is as strong as a whole string, and at top speed far stronger.** The last hit of a four-punch
string launches at 70 studs a second and slides someone 41 studs. To get it you must land three hits first, about 0.9 s
of work that can be blocked, dodged or interrupted. A single tap while moving at 45 or faster (a moment of Shift)
launches at 69, the same, with a 0.10 s startup. At top speed, 100, the same tap launches at 110 and slides someone
**101 studs, in an arena that starts 97 studs in radius**. It costs nothing: no cooldown, 0.39 s for the whole swing.

**It also chains into itself.** A running punch that lands leaves the puncher 55 % of their speed. From 100 that is 55,
still above the 45 the punch needs, so the very next tap is another launcher (76).

**The class multipliers stack on top.** The same top-speed tap is 143 for the Bruiser (170 studs) and 154 for the
Berserker (198 studs, twice the arena's radius). The kits' skills, which wait 7 to 9 seconds between uses, launch
between 70 and 115. So the free tap beats every skill in the game.

**Any click a little slow is a launcher.** A punch counts as "charged" the moment M1 is held longer than 0.18 s. A
0.20 s hold already launches at 46. So charging takes no commitment, and a slow finger breaks its own string by
launching the target out of it on the first or second hit. I think this is part of "janky" as well as of balance.

**Charging and running add together.** A charged punch gets a fifth of the puncher's speed on top: a full charge at top
speed is 100, against 80 standing.

**The dash punch can reach 171.** It is 55, plus 0.35 times the dash's speed (credited up to 190), plus 50 for a full
M1 charge. Even a plain running dash punch at top speed is about 107.

**The slow classes can skip their slowness.** The Slayer's string is twice as slow as the Brawler's (its last hit takes
0.36 s to come out and leaves it 0.35 s behind if it lands), but its running punch has a 0.07 s startup, because the
class's chain pace is not applied to it. The right way to play the Slayer today is never to use its string.

**One of mine: the knock lock grows without limit.** The lock I built yesterday lasts until the knock fades to 26, so a
154 launch locks dash and jump for 2.1 s. It makes the strongest hits stronger still. It needs a ceiling whatever else
is decided.

## The idea

A ladder, with nothing free above its rung. An ordinary punch stuns and does not launch. The **string's last hit** is
the yardstick, 70, because it is earned in plain sight by landing three hits. Any other punch with no cooldown may
come close to it or a little past it, never far past, and only by doing something the other player can see coming and
answer: a real run-up, a real charge. The dash punch, which spends the dash's cooldown, may go a little higher. Skills,
which spend 7 to 9 seconds, stay the big hits, as you said on 2026-11-30. And one hard ceiling sits over the whole M1
family, so that no later tuning, class or combination can bring a ridiculous hit back.

Your rule from 2026-11-23, that a knock depends on how fast the puncher is moving, stays. Speed still adds; it adds
less, and it stops adding at the ceiling.

## The changes, with starting numbers

**The running punch needs real speed and gives a modest launch.** The speed it needs goes from 45 to 60. Ordinary
running is 36, so 60 means holding Shift for about half a second longer than today, and a punch that lands (keeping
55 %) drops the puncher to 33 to 55, under the line: the next tap is an ordinary string punch, and the loop is gone.
Its launch goes from 35 plus 0.75 per stud of speed to 30 plus 0.45: **57 at 60, 75 at top speed** (today 80 and 110).
Its slide at top speed becomes 47 studs instead of 101. A miss costs more: its recovery on a miss goes from 0.27 s to
0.45 s, so swinging at air while sprinting past can be punished. And it takes the class's string pace, so a slow class
is slow here too.

**A charge has to be held.** A hold shorter than 0.45 s is a tap and throws the ordinary string punch, which also stops
slow clicks from breaking strings. From 0.45 s the punch is charged, and it is full at 1.25 s (today 0.18 s and
1.18 s). Its launch runs from 50 to 75 (today 45 to 80), with nothing added for the puncher's speed. Its bigger hit
area stays as it is (up to 1.3 times the reach at a full charge): you already cut that on 2026-11-30, and it is the
charge's reward for standing still that long.

**The dash punch is a strong punch, not the strongest thing in the game.** Its launch becomes 50 plus 0.15 times the
dash's speed, plus 12 for a full charge: 59 from a slow dash, 78 from the fastest, **90 at the very most** (today up to
171).

**The classes differ by half as much in raw launch.** Each class's launch multiplier moves half way to 1: the
Berserker from 1.4 to 1.2, the Bruiser from 1.3 to 1.15, the Sniper from 0.7 to 0.85, and so on. Their reach, width,
pace and stun multipliers are not touched: that is where their character is.

**One ceiling over all of it.** No punch of the M1 family launches above 95 after every multiplier. With the numbers
above only the heaviest classes' fully charged dash punch would touch it. It is there so the next change can't undo this one.

**The knock lock stops growing at 0.9 s.** A hit at the ceiling would lock dash and jump for 1.15 s; 0.9 is enough to
stop an escape and short enough to stay in the fight.

After these, the strongest free punch slides someone about 47 studs and the strongest punch of all about 75. Today
those are 101 and, for a Berserker, 198.

## What stays

The string and its timings. The stuns. The hit areas. The skills. The upright slide. Everything on the Feel tab keeps
working, and the new numbers go on the same config names so a set you copy still applies.

## How I will check it

The sheet is run again and put beside the old one. And three rules become tests, so they can't drift: no punch of the
M1 family launches above the ceiling for any class at any speed or charge; no punch without a cooldown launches more
than 15 % above the string's last hit for the plain class; and a hold shorter than the charge's minimum throws a string
punch. In play I can check that the numbers arrive (the launch the server sends, the slide's length); whether it now
feels fair is yours.

## What this is based on, and what I am not sure of

The figures are the game's own. The ladder and every proposed number are my own design, not taken from a reference:
the references I measured show timing, not strength. I am least sure of the running punch's line at 60: it may make
the punch too rare, and 55 is the other candidate. I have not looked at the uppercut, the slam or the ultimates, and
the sheet does not yet work the kits' skills through their own code, only lists their settings.

## Questions for you

1. **Is the string's last hit the right yardstick**, with free punches topping out a little above it and skills above
   those? I recommend yes.
2. **Running punch from 60 instead of 45**, launching 57 to 75? I recommend yes; 55 if you want it more often.
3. **A charge only counts from a 0.45 s hold**, and shorter holds are ordinary punches? I recommend yes.
4. **Class launch differences halved?** I recommend yes.
5. **Should the running punch stay a launcher at all**, or would you rather it only stun and stagger harder, leaving
   launches to the string, the charge, the dash punch and skills? I recommend keeping it as above first and seeing.
