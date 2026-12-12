# The ring-out sound (plan, 2026-12-11, agreed by the owner the same day)

Third in the order of sound rounds (`design/sound_moments.md`, "What this changes in the order of rounds"). The punch
swing, the second, is done: Whoosh_low2 for punches 1 to 3, the same at pitch 0.85 for the last.

## What is there now, read from the code

A ring-out is the game's main event, and right now it makes no sound at all. The server settles everyone who is out
in batches (`RoundService.settleOuts`): a fighter counts as out once their body is 30 studs below the arena
(`EliminationDepth`) or 60 studs past the play area (`PlayAreaMargin`). Outs are gathered for half a second
(`EliminationBatchSeconds = 0.5`), then for each one the server fires the `RingOut` remote to every client with the
victim's name, the name of whoever is credited (or nil), and a cause: "knocked" (someone hit them off), "fell" (they
went off on their own) or "left" (they quit or reset). Then the victim is sent to the lobby. No client listens to
`RingOut` yet. The fight HUD plans a knockout feed from it (`design/hud-plan.md`, "Who knocked out whom"), and its
sounds wait on the UI sound plan.

The `ring_out` role in `SoundBank` holds the old synthesised 0.18 s tick from `make_ui_sounds.py`, one of the 18 the
owner turned down as "too retro" and "not exciting". It is not played anywhere.

So from the moment someone is knocked over the edge, what a player sees is: the victim slides off at speed, drops out
of sight below the rim, and between about half a second and a second and a half later (the fall to 30 studs down,
plus up to half a second of batching) they are counted out and vanish to the lobby. That moment is where the sound
goes, unless the owner wants it at the edge (question 1).

## The sound I would aim for

One whole sound, about a second long, from the owner's rule of one sound per event. The earlier UI plan described it
as "a falling whoosh into a low boom with a little crowd-like air": the fall, then the weight of someone losing. It is
the heaviest sound of the fight's calls after "go", and it must not be mistaken for a punch landing, because it plays
over fighting. The reference idea, as a principle and not a copy: in platform fighters, a knockout off the stage is
the loudest single sound of a match, a big boom from off-screen that everyone hears whatever they are doing.
Brawlhalla's KO and Smash's blast KO both work this way. That part is my research reading; the exact character
(whoosh then boom, or boom alone, or a cartoon "pow") is the owner's ear and the round decides it.

Everyone hears it the same, flat (not placed in 3D), because the body is far below the arena when it plays and a 3D
sound there would come out faint and from under the floor. That includes the one who was rung out, and it plays once
per ring-out. If two or three people go out in the same half-second batch, it plays once for the batch, not stacked:
stacked copies of a boom read as one louder, muddier boom. Nothing plays for "left": quitting is not an event to
celebrate.

## The round

The same method that just settled the punch swing. A plain-word library search, about 45 results deep per word:
"ko", "knockout", "ring out", "elimination", "eliminated", "fall boom", "falling whoosh", "whoosh boom", "impact
boom", "deep boom", "smash ko", "blast ko", "explosion short", "crowd ooh", plus the creators the owner has liked
(FooledPulse, GleonoffG, BWMixezz, Axellatic, Holtels). It is recorded in a Studio play test, cut, and put on a blind
sorting page at equal loudness, 6 s per sound so the tail is heard. The page's question: "Someone is knocked off the
arena and falls out of the round: the round's biggest moment, heard by everyone once, over the fighting. Which
sound?" One Studio visit, about 15 minutes.

Then the wiring, once there is a pick: a client listener on `RingOut` (in `FxController`, beside the other sounds, not
in the HUD, so it works whatever the HUD does), playing `ring_out` flat, once per batch, never for "left". The HUD's
planned "knockout" sound role becomes this same `ring_out`, so the two can never both play.

## How to judge it

In a play test against a bot, knock it off the edge. The sound should come as it vanishes, be clearly the loudest
call of the fight without hurting, and not be confused with the last punch's hit, which plays a moment earlier. Knock
two off at once: one sound, not two.

## Questions

1. **When does it play?** When the victim is counted out (my pick: it is what the server knows, it lines up with the
   feed, and the drop out of sight is the natural beat), or the moment they cross the edge (earlier, but it needs a
   new server signal, and someone who recovers back onto the arena would have heard a ring-out that didn't happen)?
2. **Falling off on your own ("fell"):** the same sound (my pick: it is still a ring-out and still changes the
   round), a quieter version of it, or none?
3. **Who hears it:** everyone the same, flat (my pick), or placed in 3D where they went off?

## The owner's answers (2026-12-11)

"Yes, all your picks": it plays when the victim is counted out; the same sound for "fell" as for "knocked"; everyone
hears it the same, flat. Nothing for "left". Once per batch.

## Rounds and the pick (2026-12-11)
- ringout1, 37 dark designed booms: 3 ok, no good. Owner: "i want it to be more like starry/energetic like super smash bros or like brawl halla".
- ringout2, 41 bright sparkles and magic explosions: 5 ok, no good. Owner: "i realize its more like a SHINE sound with impact. like super smash".
- ringout3, 42 shine-with-impact sounds: 2 good. Picked: "crit_hit" by f0Iys (109324530741350, 0.93 s), now SoundBank `ring_out`.
  Its louder twin was also good but "good for a gun game, not sounds for a battle. i liek that feel though".
- Wired: `RingOutSoundController` + `Core/RingOutCall` (0a5c080). Not yet heard in a real round.
- The ring-out light in the air is its own piece (session "Ring-out VFX"), plan waiting on the owner.
