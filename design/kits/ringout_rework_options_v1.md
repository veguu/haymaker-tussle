# Ring-out rework: options per kit, v1 (2026-12-06)

A proposal for the owner to pick from. Nothing here is built or retuned until the owner has chosen.

## The owner's direction (2026-12-06)

- "the main point of the game is to send ppl off the map so the skills should either work to send ppl off the
  map, or to prevent yourself from getting sent off"
- Keeping yourself on means "a mobility move, such as a dashing move that can be used mid-air, a leap, etc. ...
  not ... bracing since we already have blocks. nor ... counters we already have that for F. just mobility that can
  be used to help yourself avoid bad situations or set up a kill by closing the distance"
- "not everything needs to work in the air though, these are just examples not rules"
- "one move for mobility focus, the other move for attack focus"
- "also the blast off and pounce aarent really moves i like tbh. i think for mobility id want a bigger focus on
  horizontal movement rather than vertical"
- "i dont mean sideways, i mean like forwards" (so: mobility travels forwards along the ground, not up; my
  earlier word "sideways" was wrong)
- Asked whether the keys may still aim a mobility move (backwards included) or it always goes the way you face:
  "Keys may aim them". So "forwards" means along the ground the way the move is aimed, never mainly up; with no
  key held it goes the way you face.

How I read it: every kit's **T is its mobility move** and its **R is its attack move**, and the R's job is to send
people off the map. A T move exists to get you out of trouble (away from the edge, out of a crowd, out of a combo's
follow-up) or to close the distance for a kill. It is judged by where it puts *you*, not by what it does to others.
Whether a T may keep a small side effect on others (a nudge, a freeze, a pull) is question 1 below. Air use is
decided per move, not as a rule.

The kits' themes and names stay. "A bit" is read as reshaping what each skill does, not inventing new kits.
Launch numbers stay under the agreed skill ceiling (110, `Punch.SkillLaunchCeiling`), and moves go a third to half
of the way, not to extremes. Real distances will be measured in a test run before any number is set, because how
far a launch carries depends on its split between out and up, and on the slide after landing.

## What a skill's numbers mean for a ring-out

A launch has an outward part and an upward part. Upward force buys time in the air but no distance. Glacier's 110 up
with 25 out keeps a body in the air about a second and moves it only about 28 studs, so it lands back on the
arena. The arena is 97 studs in radius. So an R that should send people off needs most of its force outward, aimed
away from the thrower, with only enough lift to clear the floor.

## The kits

### Boxer

**T, Gut Punch (now):** a run of 75 studs a second into the first fighter ahead, ending in a punch that launches
95. That is an attack with a run in front of it, the strongest launch of any T. **Mobility version:** keep the run as
a fast boxer's step-in, a slip, steered by the keys and usable to cut in or back out. Drop the 95 launch, or shrink
it to a jab-sized stop (see question 1). Its use becomes "close the gap and start a string", not "end it".

**R, Barrage (now):** planted, a lane of rapid punches, small stagger each, the last one launching 55. It is the
weakest sender of the R moves. **Attack version:** each punch drives the target back along the lane (the way
Frenzy's rakes drag), so the barrage walks them toward the edge. The last punch launches outward at about 85 (from
55, about half the way to the ceiling). Keep "R again stops it".

### Tempest

**T, Gale Step (now):** vanish and reappear 22 studs ahead the way the keys point, then pull everyone within 9
studs in. The blink is already mobility; the pull is an attack part. **Mobility version:** the blink alone, keys
choose any direction including back. Possibly longer (22 to about 28 studs) since it loses the pull. Option: allow it
in the air, so a launched Tempest can blink back toward the arena.

**R, Cyclone (now):** a whirlwind crawls forward, holds whoever it catches and flings them 80 out, 55 up. Already
a sender. **Attack version:** tip the fling outward (for example 90 out, 35 up) so it carries rather than lofts.
The pull Gale Step loses could live here, the whirlwind dragging people in before the fling.

### Bruiser

**T, Charge (now):** a shoulder charge at 75 studs a second, armoured for 0.75 s, carrying the first fighter met and
launching them 85. An attack, and its armour is the bracing the owner does not want here. **Mobility version:** a
heavy dash that is hard to stop once going (keep the run, drop the armour and the carry), or a big lumbering leap
for a heavy kit. Contact with someone could bump them aside the way bodies already bump, without a launch.

**R, Quake (now):** pound the floor; a ring spreads to 16 studs and throws everyone 70 out and 70 up. Half of it goes
into the sky. **Attack version:** lower the lift and raise the push (for example 85 out, 35 up), so a crowd near
the Bruiser is shoved outward together. The pound keeps its armour (it is the attack, not the saving move); question
for the owner whether armour stays.

### Inferno

**T, Blastoff (now):** an explosion under your feet throws you up (78) and away (50, the keys' way), and everyone
beside you 80. **The owner does not like it** ("the blast off and pounce aarent really moves i like"), and it is
mostly vertical. **Replaced. Options, both travelling forwards, both my invention for the owner to pick from or replace:**
- (a) **Jet dash:** fire bursts from the hands behind you and drives you fast forwards along the floor,
  about 25 to 30 studs, low to the ground. In the air it is the same flat push, so it can carry you back
  toward the arena, but it gives no height.
- (b) **Flame step:** two quick forward bursts, each about 14 studs, the second one steering a little toward
  where the keys point. It leaves a short fire trail on the floor that is only a look.

**R, Fireball (now):** a ball of fire down the facing; it explodes on the first thing it meets, launching 85 out
and 35 up. Already a sender, the kit's ranged one. **Attack version:** keep it, and point the blast's push away
from the thrower rather than out from the explosion's centre, so a hit sends them away from you, not sideways.

### Frost

**T, Frostbite (now):** a skate at 110 studs a second the way the keys point; everyone passed is frozen for 1 s and
the next hit shatters them 1.25 times as hard. The skate is mobility; the freeze is setup. **Mobility version:**
keep the skate and its ice trail (the approved look). The freeze stays or goes by question 1. A skate is the
natural "slide out of a bad spot".

**R, Glacier (now):** a stomp; a wall of ice spikes runs forward and throws everyone it reaches 25 out, 110 up. It
is the clearest case of a sky throw that lands back on the arena. **Attack version:** the spikes come up at an
angle and throw outward (for example 80 out, 50 up), or the wall carries people along its run before throwing them.
The freeze from Frostbite can still make the throw stronger (the shatter bonus).

### Trickster

**T, Flip (now):** a back-flip leap away from the nearest fighter within 40 studs; firecrackers pop where you stood.
Mobility, but the direction is chosen by where the nearest fighter is, not by the player, so it can flip you off the
edge. It also goes high (up 56 against 58 along the ground). **Mobility version:** a low dive roll or cartwheel that travels
forwards (about 20 to 25 studs, little height), keeping the Trickster slippery by going through or past a fighter
(through a gap or past their side). The firecrackers stay as a small parting gift, or go (question 1).

**R, Feint (now):** a taunting stance; whoever hits you in the 0.7 s window hits an afterimage, and you appear
behind them and backfist them 75 out. That is a counter, and F already does counters. **Attack version, two
options for the owner:**
- (a) Keep the afterimage and the backfist, but make it something you start, not wait for: you leave the afterimage
  where you stood, appear behind the nearest fighter in front of you and backfist them outward (about 85). The
  trick is the afterimage drawing the eye.
- (b) The owner plans a new R for the Trickster. The kit's blurb is "Make them miss, then punish it", which a
  counter fitted. Without one, the kit needs a new idea of what its attack is.

### Beast

**T, Pounce (now):** a leap onto the nearest fighter within 50 studs; the landing crushes everyone within 8 studs
(45 out, 50 up). **The owner does not like it**, and it goes up as much as forwards. **Replaced. Options, both
travelling forwards, my invention for the owner to pick from or replace:**
- (a) **Prowl dash:** the Beast drops low and bounds forwards on all fours, about 25 to 30
  studs, fast and flat. It is good for closing in on a target or slipping out of a crowd.
- (b) **Claw drag:** a long forward lunge that the claws keep driving by digging into the floor, about 25
  studs, ending in a skid that leaves claw scrapes on the floor (a look only).

**R, Frenzy (now):** a lunge of four claw rakes that drag the target along, the last throwing them 105 out, 40 up.
Already the strongest sender. **Attack version:** keep it as it is. It is the model for what an R should do.

### Dragon

**T, Wingbeat (now):** one wingbeat straight up, from the floor or the air, with a downdraft that slams everyone
below and stuns them. The rise is mobility (and it already works in the air); the downdraft is an attack.
Its drift is only 20, so it goes mostly up, against the owner's wish for forward mobility. **Mobility
version:** one wingbeat drives the Dragon **forwards** (about 28 studs), skimming low with only
a little lift, from the floor or the air. A launched Dragon can beat its way back to the arena. The downdraft
goes or becomes a small push (question 1).

**R, Breath (now):** rooted, a cone of fire 24 studs long for 0.8 s, pushing everyone in it back at 30 studs a
second each tick. A steady push, strong near the edge and weak in the middle. **Attack version:** keep the pour,
push harder (for example 30 to about 40), and add a last burst at the end of the breath that throws whoever is
still in the cone outward.

## Summary of where each kit is now

- T moves that are already forward mobility and need only their side effect decided: Gale Step, Frostbite.
- T moves to flatten: Wingbeat (straight up now), Flip (high, and aimed by the nearest fighter).
- T moves that are attacks now and need reshaping: Gut Punch, Charge.
- T moves replaced (the owner does not like them): Blastoff, Pounce. Two forward options each above.
- R moves that already send people off: Frenzy, Fireball, Cyclone. Barrage, Quake, Glacier and Breath need more
  outward force. Feint is a counter and needs replacing or reshaping.

## Questions for the owner

1. May a mobility move keep a small side effect on others (Frostbite's freeze, Flip's firecrackers, a bump on
   contact), or should T moves do nothing to anyone, only move you?
2. Trickster's R: option (a), the afterimage strike you start yourself, or (b), you plan a new one?
3. The uppercut, the slam, the counter, the dash punch and the ultimates: part of this rework, or only the 16 kit
   skills?
4. Order: one kit fully reworked and played first as the example (my suggestion: the Boxer, the free starter kit
   everyone plays), then the rest without stopping?

## What it needs and what I can't check

Each change touches `CombatConfig.Specials` (numbers), `SpecialService` (the server's rules for each skill),
`SpecialController` (the client's movement), the kit blurbs in `Abilities.luau`, and the balance spec
(`tests/Balance.spec.luau`). Effects and animations follow the moves later: the effects remake waits for each kit's
moves to settle. I can test that a move does what it says and measure how far it throws. I can't judge how it feels
in a real fight: that is the owner's play test.

## The owner's picks (2026-12-06)

- **Side effects of a mobility move:** "anything is fine. i just want the FOCUS of the move to be mobility. whehter
  or not the move does something offensively or not doesnt matter, i just want it to MAINLY be movement". So a T
  move may keep a freeze, a pull, firecrackers or a hit, as long as the movement is the main thing. Gut Punch and
  Charge can keep a smaller hit at the end; their run becomes the point of the move.
- **Inferno T:** Jet dash.
- **Beast T:** Claw drag.
- **Trickster R:** Afterimage strike (option a).
- Still open: whether the uppercut, slam, counter, dash punch and ultimates are part of this, and the order of work.
