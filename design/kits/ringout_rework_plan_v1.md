# Ring-out rework: the plan for all eight kits, v1 (2026-12-06)

The detailed plan that follows the options sheet (`design/kits/ringout_rework_options_v1.md`) and the owner's
picks. It waits for the owner's agreement; nothing is built until then. Once agreed, all eight kits are built in one
go ("All eight at once") and handed over together for a play test.

## The owner's direction, in their words

- "the main point of the game is to send ppl off the map so the skills should either work to send ppl off the map,
  or to prevent yourself from getting sent off"
- Keeping yourself on is mobility: "a dashing move that can be used mid-air, a leap, etc." to "avoid bad situations
  or set up a kill by closing the distance"; no bracing (blocks exist), no counters (F exists).
- "one move for mobility focus, the other move for attack focus": T is the mobility move, R the attack.
- "for mobility id want a bigger focus on horizontal movement rather than vertical", then "i dont mean sideways, i
  mean like forwards": T moves travel along the ground, not up.
- "Keys may aim them": the movement keys aim a T move, backwards included; with no key held it goes the way you face.
- "i just want it to MAINLY be movement", then "in fact, i think i prefer the idea of mobility moves having offensive
  capabilities actually": every T move travels first and also does something to the fighters it reaches. Where those
  two answers differ, the latest is the one I follow: each T move gets an attacking part, but its travel stays the
  main thing.
- Picks: Inferno T is the Jet dash, Beast T the Claw drag, Trickster R the Afterimage strike.
- Scope: "Kit skills only". The uppercut, slam, counter, dash punch and the ultimates are not touched.

## How far a throw carries (what the numbers below are measured against)

From `lune/balance_sheet.luau`'s own model: a knock fades by 60 studs a second every second on the floor
(`KnockbackDecay`) and 20 in the air (`KnockbackAirDecay`). I assumed Roblox's default gravity, 196.2. With those, a
throw's distance for a fighter who does nothing is its flight plus its slide. This is an estimate: steering, air
recovery, the kick's own gravity scale and bumps all change it in a real fight. The test step measures the real
distances.

Today's skills, estimated: Frenzy's last rake about 119 studs; Cyclone 81; Fireball 80; Charge 77; Blastoff's
throw on others 76; Gut Punch 75; Quake 71; Feint 57; Pounce 30; Barrage's last punch 25; Glacier 16. For
comparison, the last hit of an M1 string carries 41. The arena is 97 studs in radius, and fights happen anywhere
in it.

A small amount of lift lengthens a throw, because it fades three times slower in the air than on the floor. Too much
lift wastes it: Glacier's 110 up and 25 out keeps a body in the air for over a second and it lands 16 studs away.

**The targets I propose.** An R should carry about **70 to 90 studs**: from about halfway out, one clean hit rings
you out; from the middle it leaves you near the edge for a follow-up. A T move's attacking part should carry about
**35 to 55 studs**, about the M1 string's last hit: it sets up a kill, it does not take one. That keeps R as the
sending move and T as the moving one. Every launch stays under the skill ceiling of 110 (`Punch.SkillLaunchCeiling`).
Following the "don't jump to extremes" rule, each change goes a third to half of the way unless a skill fails at
its job outright (Glacier, Barrage).

## How a T move travels (shared by all eight)

Every T move uses the same kind of travel the rework already has for runs: the movement controller's `Fly`, which
moves the body along a direction at a speed for a distance and stops at walls (`clip`). Today some T moves use it
and some use `SkillMove` or `Launch`. The rework puts all eight on `Fly`. The direction comes from the movement keys
read relative to the camera, as the dash does, and from the facing when no key is held. On the floor the run keeps
the body's own rise and fall (`ground = true`); in the air it is flat, no height gained or lost while it runs
(`ground = false`), so a launched fighter can use it to come back toward the arena. That is the "can be used
mid-air" example; it costs nothing to allow it for all eight, so I propose it for all eight. The body faces the way it
travels. The server runs each T move's attacking part along the path the client reports, the same way Frostbite
already checks who it passed.

## The kits

### Boxer

**T, Gut Punch.** Today it is a run at 75 studs a second toward the facing, which stops at the first fighter it
reaches and drives a punch launching 95 (about 75 studs). It is an attack with a run in front of it. The rework keeps
the run and the punch at the end, so the move still reads as a boxer closing the gap, but changes two things. The run
is aimed by the keys, so it can also be used to back out of a crowd (a punch at the end of a backwards run only
lands if someone is there, which is fine). And the punch at the end drops from 95 to about 65 launch, flat (about 35
studs), which puts the target at the start of a string rather than off the map. The run's length (75 studs a second
for at most `MaxSeconds`) is kept. Nothing about the animation changes: the existing "Gut" swing plays.

**R, Barrage.** Today it is planted, throws a lane of rapid punches with a small stagger each, and launches 55 on
the last (about 25 studs). It is the weakest sender. The rework keeps the planted lane and "R again stops it" and
adds two things. Each punch that lands moves the target back along the lane at about 20 studs a second, with Frenzy's
existing drag (`DragPush`) as the model, so a full barrage walks them several studs toward wherever the Boxer
aims. The last punch launches about 85 with a small lift of about 20 (about 70 studs). If the barrage is stopped
early, the last punch does not come, so the full commitment is what pays.

### Tempest

**T, Gale Step.** Already a vanish-and-reappear 22 studs ahead, aimed by the keys, and once it arrives it pulls
everyone within 9 studs toward the Tempest. That is exactly a mobility move with an attacking part, so the only
change is the shared travel rule: it can be used in the air, where it blinks flat. The pull stays.

**R, Cyclone.** Today a whirlwind crawls forward at 22 studs a second, holds whoever it catches, and flings them 80
out and 55 up at the end (about 81 studs). It already sends. The one change is to aim the fling away from the
Tempest, rather than out from the whirlwind's centre, so a fighter caught on the near side is not flung back over
the Tempest's head. Its strength stays.

### Bruiser

**T, Charge.** Today a shoulder charge at 75 studs a second the way the body travels, armoured for 0.75 s, carrying
the first fighter it meets and launching them 85 (about 77 studs). The owner ruled out bracing as the way to stay on,
but armour inside a charge is part of the attack, not a separate brace, so I keep it. The rework aims the charge by
the keys and lowers the throw at its end to about 70 out, 20 up (about 50 studs). The carry stays: the Bruiser
still runs someone along with them, which is the heavy kit's way of closing in.

**R, Quake.** Today a pound sends a ring out to 16 studs that throws everyone 70 out and 70 up (about 71 studs).
It already sends, but half its force is height. The rework moves it a third of the way toward outward: about 80 out
and 50 up (about 79 studs, a little further and a lot flatter, so the crowd is pushed out together instead of popped
up). Its armour from the pound stays.

### Inferno

**T, Jet dash (replaces Blastoff).** Fire bursts from the hands behind the body and drives it about 28 studs the
way the keys point, low and fast, at about 95 studs a second (so about 0.3 s). On the floor it runs along the floor;
in the air it is a flat push that gives no height, so a launched Inferno can drive itself back toward the arena.
Its attacking part: every fighter it passes within about 4 studs of its path is shoved aside and singed, a throw of
about 45 out and 15 up (about 25 studs) away from the path, not along it, so the dash clears a way rather than
carrying anyone. Blastoff's own numbers (`Combust`) are removed from the live kit; its archived code is not touched.

**R, Fireball.** Today a ball flies 85 studs a second up to 40 studs and explodes on the first thing it meets,
throwing everyone within its blast 85 out and 35 up (about 80 studs). It already sends. The one change: the throw is
aimed away from the Inferno rather than out from the explosion's centre, so a fighter standing just past the blast
is thrown away from the thrower and not back toward them.

### Frost

**T, Frostbite.** Already a skate at 110 studs a second, aimed by the keys, that freezes everyone it passes for 1 s,
the next hit on them 1.25 times as hard. It is mobility with an attacking part already. The change is the shared
travel rule only: it can be used in the air, where it skates flat on nothing for its short run. The approved ice
trail is not touched; in the air it lays no ice (there is no floor).

**R, Glacier.** Today a stomp sends a wall of ice spikes running forward that throws everyone it reaches 25 along
the run and 110 up (about 16 studs). It is the one R that fails at its job outright: the target lands where it
started. The rework tips the throw outward along the run: about 80 out and 50 up (about 79 studs). The spikes still
come up under the body, which keeps the ice theme, but now they throw forward instead of straight up. A frozen
target still takes the shatter bonus, under the ceiling.

### Trickster

**T, Flip.** Today a back-flip leap away from the nearest fighter within 40 studs, 56 up and 58 across, with
firecrackers popping where it took off. It goes high, and its direction is chosen by the nearest fighter, so it
can flip the Trickster off the edge. The rework makes it a low dive roll about 22 studs the way the keys point (with
no key held, straight back from the facing, which is where a flip used to go). It travels at about 70 studs a
second and gains no real height. The firecrackers stay at the take-off point as its attacking part, unchanged.

**R, Afterimage strike (replaces Feint's counter stance).** Today Feint is a taunting stance: whoever hits the
Trickster within 0.7 s hits an afterimage, and the Trickster backfists them from behind for 75 (about 57 studs). It
waits to be hit, which is the F counter's job. The rework makes it a move the Trickster starts. On the press, an
afterimage is left where the Trickster stood, holding the taunting pose (the existing stance clip). The Trickster
blinks to about 3 studs behind the nearest fighter within about 18 studs in front of them, and backfists them
**away from the afterimage**, toward wherever the Trickster came from and beyond: about 85 out and 20 up (about
71 studs). With nobody in front, the blink does not happen and the Trickster backfists the air where it stands (a
whiff with its recovery). The afterimage fades after about 0.8 s. The existing blink-behind and backfist code from
Feint is reused; the trigger changes from "being hit" to "the press".

### Beast

**T, Claw drag (replaces Pounce).** The Beast lunges low the way the keys point, and the claws bite the floor and
keep driving the body forwards: about 25 studs at about 80 studs a second, ending in a skid of a few studs. It never
leaves the ground on purpose, and in the air it is a flat lunge. Its attacking part: the first fighter it meets is
raked and carried with the Beast to the end of the drag, then released with a throw of about 50 out and 10 up
(about 35 studs), using Frenzy's drag code. Pounce's numbers (`BeastLeap`) are removed from the live kit.

**R, Frenzy.** Today a lunge of four claw rakes that drag the target along, the last throwing them 105 out and 40 up
(about 119 studs, more than the arena's radius). It already sends, but it is the outlier: one hit rings out from
almost anywhere. The rework brings the last rake down about a third of the way toward the other R moves: about 95
out and 35 up (about 99 studs), still the strongest R in the game, as the kit's one big strength.

### Dragon

**T, Wingbeat.** Today one wingbeat straight up (92), drifting only 20, from the floor or the air, with a downdraft
that slams everyone below and stuns them. The rework turns the beat forwards: one wingbeat drives the Dragon about
28 studs the way the keys point, skimming low (at most about 3 studs of rise from the floor), from the floor or the
air. In the air it is the Dragon's way back to the arena. Its attacking part: the gust of the beat shoves fighters in
a short cone behind the Dragon, at about 40 out (about 15 studs). The old downdraft goes with the upward beat,
since the Dragon is no longer above anyone.

**R, Breath.** Today it is rooted: a cone of fire 24 studs long pours for 0.8 s, topping everyone in it up to a push
of 30 studs a second each tick. It is strong near the edge and weak in the middle. The rework keeps the pour and
raises the push a third of the way, to about 40, and ends the breath with a last gout that throws whoever is still in
the cone about 75 out and 20 up (about 60 studs on its own, more after the push). Fire at the edge still finishes
them; the last gout makes it a sender from further in.

## What every new or changed move needs beyond the rules

*(2026-12-07: Eclipse was dropped on 2026-12-06. These four are now made in Blender. Their plan is
`design/kits/ringout_mobility_anims_v1.md`.)*

**Animation.** Four moves need new body performances: the Jet dash, the Claw drag, the forward Wingbeat and the low
dive-roll Flip. The Afterimage strike reuses Feint's clips. The rules are that every animation is keyed in Eclipse,
and the current remake is effects-only. So the rework is built first on the closest existing clips, as stand-ins:
the dash clip for the Jet dash, BstDash for the Claw drag, DrgT for the Wingbeat and TrkT for the Flip. Each new
performance is then a separate animation piece with its own plan. A stand-in will look wrong (a dragon running a
dash with its wings still), and that is expected until the animation pieces are done.

**Effects.** The effects remake pauses for the moved skills. Until then, each changed move keeps its old effects
where they still fit (Gale Step, Frostbite, Cyclone, Fireball, Quake, Frenzy, Breath). The four new movements get the
shared dash gust (`PropelGust`) as a stand-in. Effects follow once a kit's moves are agreed in play; the Beast
specials effects plan waits for that.

**Text.** The kit and skill blurbs in `Abilities.luau` are rewritten to say what each move now does. Pounce's and
Blastoff's names change to Claw Drag and Jet Dash, and Feint's to Afterimage. The ids stay the same, so whoever owns a
kit still owns it.

**Code.** The numbers live in `CombatConfig.Specials`. The server's rules are in `SpecialService`: Gut Punch,
Barrage, Charge, Quake, Combust (Jet dash), Fireball, IceWall, FlipTrap, Feint, BeastLeap (Claw drag), Maul,
Wingbeat, Breath and Twister change; GaleStep and FrostDash only lose their "ground only" limits, if they have any.
The client's travel is in `SpecialController`. Every rule that can be written as pure Luau (the throw directions
"away from the thrower", the key aim, the target bands) goes in `src/shared/Core` with a spec. `tests/Balance.spec.luau`
gets one line per skill holding it inside its band, so the bands can't drift.

## Order of work, Studio marked

1. No Studio: the shared T travel (keys, floor and air), then all sixteen skills' rules and numbers, then the
   blurbs. The four checks must pass (`rojo build`, `lune run test`, `selene src`, `stylua`), and the balance sheet
   is rerun with the new bands.
2. Studio, one visit (through `studio.ps1`, after the sync guard): each kit in turn on the meadow with the bots
   passive. For each T move: it travels the distance it should, the way the keys aim it, on the floor and in the
   air, and its attacking part reaches who it should. For each R move: the throw goes away from the thrower, and the
   distance is measured from three starting points. Real-speed films from the game camera, one per kit. Then the
   window is closed.
3. No Studio: fix what the test showed (a code bug is fixed in place; a move whose approach is wrong is rewritten);
   commit and push `combat-study`; report with the measured distances beside the estimates.

## What I could not check, and questions

- The distances above are estimates from the tool's model and an assumed gravity. The real ones come from step 2.
- I can test that each move works. How it feels in a fight, and whether the bands are right, is the owner's play
  test ("build first, tune in play").
- Questions:
  1. The bands: R moves carry 70 to 90 studs (Frenzy kept a little above, about 99, as the Beast's strength), and
     T moves' attacking parts carry 35 to 55 studs. Right, or should T moves hit harder?
  2. Frenzy coming down from about 119 to about 99 studs: agreed, or leave it as it is?
  3. Wingbeat losing its downdraft (the Dragon is no longer above anyone): agreed, or should the forward beat keep
     a slam on whoever it lands near?
