# Emotes (starter five, 2026-12-11)

The five starter emotes for the Shop's Emotes tab (`design/ui-style-plan-round2.md` sections 7 and 9). This file is
what the emote wheel and the Shop read: each emote's clip, its uploaded animation, its music and its price.

| Emote | Clip name | AnimAssetIds id | Length | Loop | Music (Audio asset id) | Price |
|---|---|---|---|---|---|---|
| Wave | `EmoteWave` | 104629531489182 | 2.0 s | yes | none (silent) | 150 Coins |
| Flex | `EmoteFlex` | 103439674895048 | 3.0 s | yes | none (silent) | 200 Coins |
| Come On (beckon taunt) | `EmoteBeckon` | 117619467437184 | 2.0 s | yes | none (silent) | 200 Coins |
| Victory (small dance) | `EmoteVictory` | 80909332679445 | 4.0 s | yes | 9040293936 "Bounce" (APM Music) | 400 Coins |
| Floss | `EmoteFloss` | 81887401807735 | 2.0 s | yes | 86710632261560 "DANCE OFF Arcade Machine loop" (Clippsly) | 400 Coins |

The ids are in `src/shared/Config/AnimAssetIds.luau` and `animations/uploaded.json` under the clip names. Every clip is
a looping KeyframeSequence with priority **Action**, uploaded to the group that owns the game (2970443). Each loop's last
frame is the same pose as its first, so it repeats without a jump. Play it with a fade of about 0.2 s in and out (the
vault's `08 Animation/01 Fundamentals/Playback, Priorities and Blending.md` gives 0.2 to 0.4 s for emotes). The emote
code stops it on moving, punching or a hit (plan section 9, answer 3). The clips move only the six R6 parts (the root
is not animated), and both feet stay planted, so the character doesn't drift.

## Music

Both tracks are free Creator Store audio from Roblox's licensed music distributors (APM Music and Clippsly are both on
Roblox's partner list), not taken from any game. Play each from the dancer's body through an `AudioPlayer` with
`Looping = true`, wired to an `AudioEmitter` on the character, and stop it when the emote ends (plan section 9,
answer 6).

- **Floss: 86710632261560, "DANCE OFF Arcade Machine loop" by Clippsly.** Made as a loop, so it repeats cleanly.
- **Victory: 9040293936, "Bounce" by APM Music** (Justement Music library, album "Future House": a 30-second house
  edit with handclaps and an offbeat synth). It is a 30-second edit, not a loop, so it may have an ending before it
  restarts.

**Not checked by ear.** I can't listen to audio. Both tracks were picked from their store descriptions and titles
only. Their loudness, whether "Bounce" loops cleanly, and whether either tempo suits the dance all still need a
listen in Studio. If "Bounce" doesn't loop well, the same search turned up a few alternatives (all APM, all free):

- 1839899487 "Doctor Feelgood 30", a high-energy electro bed.
- 1836860536 "Thank Funk It's Friday".
- 1838051054 "The Bright Banger (b) (30)".

## How each emote moves

All five are keyed in Blender on the project's R6 control rig (`animations/hand/q_rig.py`), with the pose edits in
`animations/hand/q/emote/emote_keys.py`. The motion is kept simple: held key poses with curves between them, and
nothing wobbles.

- **Wave.** The right arm is raised beside the head and swings between about 30 and 52 degrees above level. That
  is six strokes of 1/3 s each. The body leans a little away from the arm, and the left arm hangs.
  Reference: Roblox's own R6 `/e wave` ([YouTube xJQN92BOi6w](https://www.youtube.com/watch?v=xJQN92BOi6w), 0:06 to
  0:10), and The Strongest Battlegrounds' "Wave".
- **Flex.** Both arms go out level and hold (0 to 0.8 s). The body then drops into the crab (1.1 to 1.9 s): chest
  over, fists together in front of the belly. Then the arms go back out level. Reference: The Strongest
  Battlegrounds' "Flex" ([YouTube TpmO9wBa6J0](https://www.youtube.com/watch?v=TpmO9wBa6J0), about 10:54).
- **Come On.** The chest turns 12 degrees, leading with the right shoulder. The right arm reaches toward the other
  fighter and is pulled in to the chest twice (0.2 s each way). It then holds out still until the loop restarts.
  Reference: The Strongest Battlegrounds' "Come" (same video, about 15:30).
- **Victory.** Eight beats of 0.5 s. For six beats one fist punches up and forward while the other comes to the
  chest, and the chest turns toward the punch. The last two beats are both fists up in a V. Reference: The Strongest
  Battlegrounds' "Victory Dance" (same video, about 3:10). Its leg steps were left out; the feet stay planted.
- **Floss.** Four beats of 0.5 s (120 a minute). Both straight arms swing as a pair to one side while the hips swing
  the other way. Each arm loops round its own hip: across in front, out at its side, across behind, out at its
  side. The order is: arms right with the left arm across the front, arms left with the right arm across the back,
  arms right with the left arm across the back, arms left with the right arm across the front. Made from the dance
  itself; nothing of Fortnite's animation, music or name is used beyond "Floss". Reference for the R6 arm angles:
  Mad City's floss on an R6 body ([YouTube bL-U-YNHVTk](https://www.youtube.com/watch?v=bL-U-YNHVTk)).

All references are R6 footage.

## Rebuilding a clip

From the repo root:

1. Run `bash animations/hand/q/emote/run.sh <Clip> <look frames>`. It makes a fresh master, applies the keys and
   renders the look frames you list.
2. Bake it: `blender -b animations/hand/q/emote/<Clip>.blend --python animations/hand/q/emote/emote_bake.py`.
3. Export the clips: `lune run animations/hand/q/emote/emote_rbxm.luau`.
4. Upload the clip again as a new asset and record its id with `animations/record_upload.py`.

Keep `AnimAssetIds.luau` in step by hand (see the note below). Don't run `upload_clips.py`'s bulk mode: it
regenerates `AnimAssetIds.luau` from `uploaded.json` and would bring back the removed weapon kits' ids.

## Known limits (quick checks, 2026-12-11)

- **Wave.** The raised arm's shoulder end overlaps the head's lower corner (about 0.3 studs). That is how an R6
  shoulder works: the arm hangs 0.5 outward of its joint, so raised past level its top end tucks under the head.
  Roblox's own R6 wave does the same. A joint slide either pushed the arm into the torso or into the head more, so
  none is used.
- **Floss.** The left arm grazes the torso on one in-between frame (frame 111 of 120).
- **Feet.** The hip sway and turn tilt the planted legs, so a sole's edge dips 0.03 to 0.05 studs under the floor
  on the beats.
- **Not yet played in the game.** These clips have not been seen on a real character, at real speed, in Studio.
