# What the reference games do, in numbers, beside ours (2026-12-05)

Part of the combat feel work (`design/combat-feel-plan.md`). Three videos already on disk were read frame by frame at
their full 60 frames a second, one helper each; the detail and the frame numbers are in `gpo_iron_fist.md`,
`hbg_human_architect.md` and `tsb_garou.md`, and the contact sheets they were read from are in `sheets/`. I checked two
of the readings against the sheets myself (GPO hits 2 and 3 at frames 1238 and 1258; Heroes Battlegrounds hit 2, first
motion at 104 and contact at 118): both hold. In GPO the game's own "STUNNED" counter on the dummy reads 0.31 at hit 2
and 0.64 at hit 3, which is the same 0.33 s by the game's own clock.

**How far to trust it.** One punch string per video. A video can't show when a key was pressed, so nothing here is
"press to hit". Distances come from how big the fighters look on screen, assuming Roblox's usual camera, and are marked
rough. The Heroes Battlegrounds video is a showcase, thrown slowly on purpose, so its pace between hits is not a
target. The TSB video is filmed from straight behind Garou, whose body hides every punch: it gave a dash and a knock
time and nothing else. JJS was not read: nobody has marked where its strings are.

Ours are from the feel recorder (`../audit-1/`) and the config, measured the same day.

## Side by side

| | GPO Iron Fist | Heroes Battlegrounds | TSB Garou | Ours |
|---|---|---|---|---|
| A punch, first motion to contact | 0.12 to 0.13 s (hits 1 and 5) | 0.23 to 0.28 s | hidden | 0.17 s; 0.25 s for the last hit |
| Contact to the next contact | 0.32 to 0.33 s | 0.87 s (showcase pace) | hidden | 0.25 s at the fastest the game allows; 0.38 s in my scripted run |
| Freeze at contact | none visible | none visible (1 or 2 frames can't be ruled out) | hidden | 0.05 s; 0.07 s on the last hit |
| Standing still between hits | never | settles near idle for 0.13 to 0.25 s | - | none if clicked in time |
| The victim on ordinary hits | stays on its spot; a stun counter runs on | stays on its spot | carried along with the attacker | pushed 1 stud a hit and held in front |
| Last hit: when the victim starts to move | 0.12 s after contact | about 0.12 s after contact | - | at once |
| Last hit: how the victim travels | in the air, leaning back, half a body height up; lands lying down | in the air, tumbling over; lands lying, no slide | tips flat like a ragdoll | upright, sliding on the floor (your pick) |
| Last hit: distance | 30 to 35 studs (rough) | about 40 studs (rough, 30 to 45) | can't tell | 41 studs |
| Last hit: time to cover it | 0.7 s | 0.55 s in the air | 0.37 to 0.42 s | 1.17 s |
| Last hit: victim acts again | 1.0 s of stun; standing at 1.23 s | on the floor about 1.5 s | not shown | every key at 0.3 s; dash and jump at about 0.8 s since today |
| Attacker after the last hit | back in idle at 0.45 s | back in idle at 0.47 s | acts again about 0.5 s after | next punch 0.24 s after contact |
| A dash | none in the video | a dash skill: 0.3 s, 30 to 40 studs (rough) | 0.47 s, 25 to 40 studs (rough), fast then slowing | 0.18 s for 18 studs running; 0.25 s for 22 studs standing |

## What stands out

**Our punch is not slow from its first motion.** At 0.17 s it sits between GPO's 0.12 and Heroes Battlegrounds' 0.25.
What ours adds, and no video can show for the others, is the length of the click before the motion starts, because
our punch goes on release.

**Neither readable reference freezes on an ordinary hit.** We hold both fighters for three frames on every hit and
four on the last. GPO's attacker is already moving the frame after contact. This is the clearest difference in the
string itself.

**GPO's string never stops, and ours can match its pace.** GPO lands a hit every 0.32 to 0.33 s with no standing
frame between. Our game allows a punch every 0.25 s, so the pace is there if the click is in time; what breaks it is
the thrown-away clicks found in `../audit-1/inputs.md`.

**The last hit is where we differ most.** The references send the victim about as far as we do, 30 to 40 studs, but
in half the time or less, through the air, with the body leaning, tumbling or lying flat, and the victim is then out
of the fight for a second or more. Ours takes 1.17 s along the floor, upright, and until today gave every key back
at 0.3 s. The upright slide is your own choice from 2026-11-23, so this is a difference to know about, not a fault:
but the speed of it and how long the victim is out are separate from whether they stay upright.

**The references wait a beat before the victim flies.** In both, the victim holds its place for about seven frames
(0.12 s) after contact, then goes. Ours leaves at once.

**Our dash is about half as long in distance and in time**, at a similar speed. Both figures for the others are rough.

## Built from this so far

**The beat before a launch** (the owner: "ok"). `CombatConfig.Punch.LaunchHoldSeconds`, on the Feel tab as "Beat
before a launch", 0 to 0.25 s. It is **0, off**: nothing changes until it is picked. With it set, a fighter hit by a
launching punch (the string's last hit, the running punch, the charged one) stays where they are, stunned, for that
long, then flies the way the hit sent them; the hit's effects still show at contact, and the hitstun counts from when
they fly. Tried in play on a practice dummy, two strings each way: with it off the server launched on the hit (0.000 s)
and the stun let go at 0.32 and 0.36 s; at 0.12 the server launched 0.12 and 0.18 s after the hit and the stun let go
at 0.45 and 0.46 s. A practice dummy barely moves when launched and its movement reaches the screen late, so what
the beat LOOKS like on a fighter who really flies has not been seen: that needs a real opponent.

## What this does not settle

Whether any of these should be copied. They are where the games you named sit; your picks (the upright slide, a
punch on release) were made on purpose. Each row above is a number to try on the Feel tab or a rule to ask you about,
one at a time.

Still wanted: a punch string filmed from the side in TSB or JJS, and anything that shows key presses.
