# Archer (Sniper): the bow shots, blueprint v1 (decided 2026-12-01; build NOT started, see "Why it waits")

Written under the owner's delegation of 2026-12-01. The Samurai and Greataxe were remade that day; the Archer's v1
clips (animations/hand/bow_shots.py, bow_stance.py, bow_moves.py) were rejected with them on 2026-11-30 and are
still in the game.

## What is wrong now (seen from the game camera, `bowshot.blend` rendered frame by frame on 2026-12-01)

- The body hardly moves: the draw arm comes up and back once, the torso turns little, the legs never move.
- The hold after the re-nock is dead: about 21 frames (0.35 s) where nothing changes.
- The release has no snap: no recoil of the body, no kick of the bow arm.

## What it rests on

- **The owner's design prompt** (ARCHER / SNIPER): "Keep the bow active between inputs. M1 alternates short snap shots
  with small stance shifts, then a more deliberate fourth release. Quick nocks overlap recovery." And the four shots
  already written into bow_shots.py (snap shot pushed out from a low nock; re-nock, canted bow; a small step aside
  at shoulder height; the strong fourth with both feet seated, the chest opened, the hand recoiling along the jaw).
- **The Sniper rules** (memory, 2026-11-30): arrows are not aimed (straight ahead), short range, no slam, the held air
  shot floats and is aimed.
- **An R6 bow shot in a game scene** (`q6D0GlHKyNM`, gallery sheet 115): at full draw the body is fully SIDE-ON and both
  arms make one level line at shoulder height (bow hand out, drawing elbow up behind); the release flings the drawing
  hand back and out; the bow arm stays out a beat, then drops.

## The changes, in order of value

1. **A real release.** On the loose frame the drawing hand flings back and out further (about 135 degrees, up 28),
   the torso snaps back 3 degrees, and the bow arm kicks up about 5 degrees, then settles. This is the "contact" of a
   bow shot and must be its fastest moment (the existing release drive keeps it on the strike frame).
2. **A live hold.** The re-nock held between shots breathes: the chest rises and the bow drifts a fraction, never
   frozen for more than about 8 frames (the jab standard: an alive hold of 8 to 12 frames).
3. **Small stance shifts per shot** (the prompt): shot 2 shifts the weight to the front foot, shot 3 steps aside
   (already there), shot 4 seats both feet wider and sinks a little (rung 2).
4. **More side-on at full draw**, toward the reference's level line of both arms: only AFTER the string geometry is
   re-measured (below).

## Why it waits

The drawing hand's angles at full draw (bow_shots.py DRAW, REACH) were MEASURED in Studio against the real bow so the
hand sits on the string ("in Studio the hand is 0.36 studs from the nock"), and the game swaps the resting bow for the
drawn one on times written into Config/KitWeapons (Bow.Clips: Nock, Drawn, Renock, Away). Turning the torso more
side-on moves both shoulders and pulls the hand off the string unless the arm angles are re-solved, and the bow's
two models are not shown in the clip renders (bow_shots.py: "No stand-in bow in the sheets"). Building it safely
needs: (a) the bow models in the check renders (bow_hold_options.py already places them with the game's grips),
(b) the hand-to-nock distance measured in Blender at every full-draw frame, and (c) the KitWeapons Bow.Clips times
updated to the new frames. Changes 1 to 3 do not move the full-draw pose and can be built first.

## Acceptance

From the game camera each shot shows the draw (arms coming level), a snapping release (hand flung, body recoiling),
and a breathing re-nock; the fourth is visibly the strongest; in Blender, the drawing hand is within about 0.4 studs
of the nock on every full-draw frame, and the arrow leaves on the strike frame.

## Built 2026-12-01, and the limit found

- Built: changes 1 and 2 (a snapping release: the drawing hand flung further back, the body recoiling 3 to 6
  degrees, the bow arm kicking up 5; a breathing re-nock instead of a 21-frame freeze), in bow_shots.py.
- **New check, `animations/hand/bow_check.py`:** holds the real bow models in the left hand the way the game does and
  prints the drawing hand's distance from the nock on every frame (optionally renders game-camera stills with the bow).
  It agrees with Studio: 0.32 to 0.45 studs at full draw on the quick shots, 0.12 to 0.28 on the strong shot.
- **Why the shots stay at about 52 to 64 degrees side-on:** the drawn bow puts the nock 2.06 studs behind the bow hand,
  and an R6 arm only reaches about 2.2 studs from its shoulder. Turning further side-on moves the right shoulder back
  until no arm angle reaches the nock. Going further needs the right arm slid off its shoulder (an R6 cheat) and the
  check re-run; worth trying only if the play test says the shots read too front-on.
- From the game camera the bow mostly hides behind the body (its top tip shows above the head); what reads is the
  draw arm's fling on the release and the arrow's flight.
