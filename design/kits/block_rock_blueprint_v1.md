# The block rock, every kit: blueprint v1 (2026-12-02)

Asked for by the owner ("keep going with the block rock animations"), built straight through under the standing
delegation. The Greataxe brief of 2026-11-30 named it: "F braces the shaft diagonally across the torso. A block rocks
the weapon and shoulders together." No kit had it: a blocked hit showed only the borrowed "bounced off" burst
(MoveController, DefenceResult "block") and the defender's block pose did not move at all.

## What it rests on

- **The owner's words**: the Greataxe line above, and the approved blocks (the Samurai's bar of sword and arms; the
  Greataxe haft across the torso; the Archer's bow turned crosswise; the Boxer's stacked forearms).
- **R6 game examples**, studied in the vault (08 Animation / Roblox Animation Guide 5, "Blocked Hits and Landings",
  from Ryvion Studios' combat pack `GmlnjC0pBqU` "Block Hit" and Arczi `Vcmoez6BXbk`): the guard is pushed back and up
  toward the face AS ONE PIECE (the arms keep their relation to each other), the torso rocks back a few degrees, the
  head ducks behind the guard, the feet stay, and it settles back to the guard within about half a second. It must
  read as "nothing got through": a block keeps the shape, a hit changes it.
- **The vault's lesson from fighting games**: the block-hit pose should last as long as the defender is locked, and
  must never show a state the player is not in.
- **The game**: a block here has no stun and no push (Core/Moves.defend: launch, stagger, hitstun and shove all 0),
  so the defender can act at once. The rock is therefore SHORT (20 frames, 0.33 s) and any swing the defender throws
  cuts it at once, so the pose never lies about what they can do.

## The motion (the same beats for every kit, each kit's own guard as the piece that moves)

- Frame 1, the kit's block pose exactly (so it starts seamlessly from the held block).
- Frames 1 to 3, the impact: the whole guard (weapon and both hands together) knocked back toward the chest about
  0.35 studs and up about 0.1, the shoulders rocking back (the lean drops about 6 degrees), the head ducking 4 to 5
  degrees behind the guard, the knees giving a touch (the hips 0.05 lower). Fast out of frame 1, settling into 3.
- Frame 7, the give: a little further (another 0.1 back) and slower: the body absorbing it.
- Frame 12, the rebound: a small overshoot forward past the block (about a third of the push), the shoulders coming
  back over the guard.
- Frame 20, the kit's block pose again; the looping block carries on under it.
- The feet never move (the clip is played without its legs, like the blocks, so a blocker can still step).
- Per kit: the Greataxe's haft and shoulders rock together and the axe head is knocked back a few degrees (its brief);
  the Samurai's sword bar and its bracing hand go back together; the Archer's crosswise bow tips a few degrees as it is
  pushed and the tucked fist goes with it; the Boxer's stacked forearms are pushed toward the face and the chin tucks.

## How the game plays it

AnimController:BlockRock(defender) on every DefenceResult "block" (all clients, so everyone sees it), playing the
kit's rock (SamBlockRock, AxeBlockRock, BowBlockRock, the Boxer's BlockRock) as its legless Run twin at Action3, over
the block (Action) and under the hit reactions (Action4). PlaySwing stops a playing rock. Uploaded like every clip.

## Acceptance

From the game camera the guard visibly jolts back as one piece and settles, the shape unchanged (the weapon never
leaves the hands, nothing passes through anything); in Studio, blocking a punch plays the rock on the defender, and
attacking straight after a block cuts it.
