# The feel panel: design plan (2026-12-03)

**Agreed by the owner and built the same day** (Config/Feel, Core/Feel, FeelController, Ui/FeelTab). To keep a copied set, write its
numbers into CombatConfig under the names it gives. Every number below was read in the code on
`combat-study` at `5e44132`; the fist landing late was then measured in play (0.17 to 0.20 s).

## What it is for

Claude can make a punch work but can't feel whether it feels late, heavy or smooth. You can. This gives you fifteen
sliders inside the admin panel, so you can change a number while playing, throw the next punch, and know at once
whether it got better. When you like a set of numbers, you copy one block of text into chat and Claude writes those
numbers into the game for good.

## What I found while checking the numbers

*(Later the same day other work made the hit's flash and sound play the moment your own fist connects, so the warning
below about a faster fist and lag matters much less.)*

Some of these may be part of the wall you're hitting, and two of them would have made the obvious sliders do nothing.

**Your fist arrives after the hit.** A light punch counts as a hit 0.10 seconds after you let go of the mouse, but the
jab animation takes 0.167 seconds to get the fist there, and the code never plays it faster than its normal speed. The
hit spark, the sound and the freeze all wait for the fist. So a "startup" slider alone would change when the hit counts
and you would see no difference in your own punch. The elemental kits have the same gap of about 0.07 seconds.

**That gap also hides lag.** Online, with a ping around 70, the server's answer comes back just as the fist arrives. If
the fist is made faster, it will feel sharper in Studio but the spark could come after the fist online. This one has to be
judged on a real server, or with lag simulated in Studio, before it is kept.

**Ordinary punches never shake the camera**, not even the last hit of the four-punch combo. Today the shake only comes
from uppercuts, slams, counters, skills and the fully charged dash. A "camera shake" slider on the existing number would
do nothing for M1s.

**There is no cancel window.** You can't dash or do anything else until a punch's recovery is over. There is no number to
put on a slider. Adding one would be a new combat rule, so I left it out.

**Punches start when you let go of the mouse, not when you press it.** That adds however long your click lasts. A slider
can't change it, because holding is how the charged punch works.

## The fifteen sliders

The panel gets a fourth tab called **Feel**, built with the same sliders the panel already uses. Each one shows its
current value, and the game's own value next to it once you have moved it.

**The punch.** Startup (now 0.10 seconds, from 0.06 to 0.25) is how long after letting go the punch can hit. Active time
(now 0.07, from 0.04 to 0.15) is how long it can keep hitting. Recovery (now 0.14, from 0.06 to 0.35) is how long before
you can do anything else. These three are for hits one to three of the combo. The input buffer (now 0.12, from 0 to 0.30)
is how early you can click the next punch and still have it come out. Fist speed (now 1, up to 2) is new: it lets the
animation speed up until the fist lands when the hit does, then the follow-through plays at its normal pace.

**The impact.** Hit-stop (now 0.05 seconds, from 0 to 0.15) is how long both poses freeze when a punch lands. Strong hits
keep their extra 0.04 on top. Punch shake (now 0, up to 1) is new: a camera kick for you when your punch lands and when
you get hit, using the same kick the uppercut uses.

**Knockback.** Last-hit knockback (now 70 studs per second, from 30 to 130) is how hard the fourth punch throws someone.
Running-punch knockback (now 0.75, from 0.2 to 1.5) is how much of your speed goes into a running punch. Slide grip
(now 60, from 25 to 150) is how quickly a knocked fighter slows down. At today's values the last hit slides them about 41
studs.

**Running.** Acceleration (now 45, from 20 to 200), stopping (now 40, from 15 to 200) and turning back (now 110, from 40 to
300). From standing, you currently need 0.8 seconds to reach the normal 36 studs per second, and 0.9 seconds to stop again.
If movement feels heavy, I would try these first.

**The dash.** Dash speed (now 60, from 30 to 110) and dash time (now 0.22 seconds, from 0.10 to 0.45). Both are for the
dash you do while running. The standing dash that you charge keeps its own numbers.

A kit still scales these as it does now, so a Tempest stays faster than a Bruiser. Pick one kit and stay on it while you
compare.

## Keeping you out of broken settings

The sliders affect each other, so one line under the punch sliders says whether a combo still holds together. If punches
get too slow, the person you're hitting escapes before the last hit. Right now there is only about 0.09 seconds to spare.
The line turns red when that happens. It doesn't stop you from trying it.

## Comparing two versions

Get the numbers how you like them and press **Save as A**. Change them, then press **Save as B**. After that, **V** swaps
between A and B in the middle of a fight, without opening the panel, and a small label shows which one is on. V isn't used
for anything else at the moment.

**Blind test** shuffles the two, calls them 1 and 2, and hides every value. You swap with V as often as you like, then
press **1 is better**, **2 is better** or **Can't tell**. Only then does it show which was which. "Can't tell" is useful
too: it means that number isn't what is bothering you.

## Saving and copying

**Copy text** shows the current set, A or B in a box with the text already selected, so you press Ctrl+C and paste it to
Claude. It looks like `feel "snappy" Timing.Light.Startup=0.08 Dash.BurstBase=75`. It lists only what you changed, under the names the
config files use, so a later session can write it in without guessing. The same line is printed to Studio's Output, where
Claude can read it directly.

Pressing Stop in Studio clears A and B. To carry on later, paste the text back into the same box and press **Load**. I
chose this over saving to Roblox's online storage, because that would write test data to the live game.

## Who can use it, and what it touches

Only people who can already open the admin panel. The server checks that on every change, refuses any name it doesn't know
and any value that isn't a real number, and pulls anything out of range back to the slider's limits. What your
own screen says is never trusted.

The changes apply to **everyone in the server, bots included**, because the server and every player must agree on when a
punch hits. So I would only allow it in Studio and in private servers, never in a public one. **Reset** puts the game's
own numbers back. If nobody touches the panel, no number changes and the two new controls are off, so the game plays
exactly as it does now.

## How I will check it

- Rule tests: values are clamped, bad text and unknown names are refused, people without admin are refused, a public server
  is refused, and text that is copied then loaded gives the same numbers.
- The repo's gate: build, rule tests, lint and format.
- A Studio play test: move Startup and time the next punch on the server, move Dash speed and measure how far the next dash
  goes, swap A and B with V during a combo, then Reset and confirm the original numbers are back. Before that I run
  `tools/sync_guard.py`. If it says stop, I use a separate test copy and leave the shared place alone.
- **What you look at:** run, dash, open the panel, drag Dash speed to 100 and dash again. It must be clearly longer, with no
  restart. I can't judge whether a value feels good. That part is yours.

Not yet sure of: how comfortable it is to drag sliders while the camera is locked on to someone. I'll test that in the
play test.

## What this is based on

The existing admin panel, its slider and its server checks. The slider choice comes from your list, cut to what exists in
the code. Fist speed, punch shake, the combo warning line and the blind test are my own additions.

## Questions for you

1. **Can I add the two new controls, fist speed and punch shake?** I recommend yes. Both start switched off, and without
   them the startup and shake sliders would barely change what you see.
2. **Studio and private servers only?** I recommend yes. Studio alone is safer still, but then you can't judge the fist
   speed with real lag.
