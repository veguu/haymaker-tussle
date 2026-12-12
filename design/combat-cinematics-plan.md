# Combat cinematics for Haymaker Tussle: camera work, screen states and music, studied from Metal Gear Rising

**Status:** a study and a proposal. Nothing here is agreed and nothing is built. Written 2026-12-11 by a side session started from the push-dash effects session, inside the limits it set: no code changes, no Studio, no uploads.

**Your words (2026-12-07):** "one thing i really like about the metal gear rising is the frequent integration of cutscenes and camera work in combat to enhance immersion. maybe in the future we can think of screen fx and music". You sent two videos with it. Both are filed in the vault's `63 VFX Creation/VFX Reference Library.md`: `5Gu8vvd0dzo`, the Armstrong final boss fight (under "IN-COMBAT CINEMATICS"), and `ZJlb9KulMBk`, the Jetstream Sam duel (under "DUEL STAGING").

Because you said "maybe in the future", I treated this as a study and a proposal to decide on, not as an order to build. It covers what the brief asked for, then the build route, then what I could not check:

1. What Metal Gear Rising (MGR below) does, beat by beat, with timestamps.
2. The principle under each technique: the homework lesson, not something to copy.
3. What fits a multiplayer Roblox ring-out brawler: which moments can carry a cut, who sees it, and the risks.
4. How it would be made under your rules.
5. What the project already has to build on, and what is missing.
6. My questions and my own suggestions.
7. The build route, step by step, each step marked Studio or no Studio, with an acceptance check for every moment.
8. What I could not check.

**The short version, so the rest has a frame.** MGR does not cut often. It plays long stretches with no cut at all (96 seconds in one stretch of the Sam fight), then drops in short bursts of one to five shots at the fight's turning points. A burst always comes when the player has nothing to decide, and the music never stops for it.

In a 25-player ring-out game, nobody loses anything by giving up their camera at these moments:
- the round's opening
- your own ring-out
- the last ring-out of the round
- the winner's moment
- anything a spectator watches
- the finisher we already have.

I propose a short cinematic, keyed in Blender, for each of those. The rule under all of it: the camera is never taken from anyone who can still hit or be hit. Fighters in live play get only effects that add to their own camera: a pull-back, speed streaks, a change of light.

Every player would then see four or five cinematic beats of 2 to 4 seconds per round, with plain play between them. That is MGR's rhythm, scaled to a party brawler. Music on maps is now allowed (your answer of 2026-12-11, which replaces the 2026-12-05 ruling), and the design for it is M9.

---

## How this was studied, and what to trust

**The pictures.** Your YouTube helper had already saved both videos and their frames in `%TEMP%\claude-yt\<id>\`, so every sheet here is cut from the same files. The Armstrong upload is 8:27 long; its description places it in File R-07. The Sam upload is 10:02, at 4K and 60 fps, with four chapters: arrival (0:00), the showdown conversation (1:11), the duel's start (2:18) and the fight (3:38).

ffmpeg's scene-cut detection, at a threshold of 0.28, listed 82 picture changes in the Armstrong video and 67 in the Sam video. Some of those are flashes or screen-state changes rather than camera cuts; for example, five detections within 0.17 s at 2:04.6 are one flash. So I used the list as a map only and checked every moment I describe on contact sheets:
- a storyboard with one frame per detected cut
- dense sheets at 4 to 10 frames a second around each moment.

Times are the videos' own clock, not the game's. On the dense sheets they are good to about 0.1 s, on the storyboards to about 0.25 s.

**The sound.** I also downloaded the two audio tracks: `audio.m4a` for Armstrong (7.8 MB) and `audio.webm` for Sam (9.2 MB), in the same folders. From them I measured:
- spectrograms on a log frequency scale of Blade Mode (0:40 to 1:30), of the whole Armstrong fight (0:00 to 5:40) and of the Sam fight (2:10 to 7:40)
- EBU R128 loudness through both videos
- a score for every 4-second window against six sound descriptions, from the CLAP "ear" tool.

The ear told music, talking and fighting apart well enough. It could not tell singing from speech, so it could not say when the vocals come in, and I don't use it for that. I did not listen to anything. Every sound fact below comes from these measurements.

**Other games.** A helper searched written sources (game wikis, developer interviews, official pages) for two things: how other games put cinematic moments into multiplayer, and how MGR's music system works. It confirmed every video id it names from the video's page, but watched none of them. Its facts come from text, not footage, and are marked "(written sources)" wherever they appear. These are references I found, not ones you sent, so they are not approved until you say so; I have not added them to your reference library.

**The project.** The combat code lives on the `combat-study` branch, 483 commits ahead of `origin/main` when I looked. I read it with `git show`, without checking anything out. This plan sits on this session's own branch, `claude/kind-rosalind-4fd358`, which is at `origin/main`. Part 5 names the branch for every file it cites, because some things exist on one branch only.

**The vault.** Notes read:
- `08 Animation/05 Systems/Cinematic Ultimates.md`
- `08 Animation/06 Pipelines and Tooling/Blender Mastery 2 - Haymaker Cutscene Camera Pipeline, Taste and Self-Checks.md`
- `63 VFX Creation/Anime Screen Effects - What the References Do and Where Haymaker Rush Falls Short.md`
- `07 Lighting VFX and Audio/Music and Adaptive Audio.md`
- `07 Lighting VFX and Audio/Music Licensing and Audio Upload Rules for 2026.md`
- `56 Field Notes/Repeat Mistakes Checklist.md` (the camera lines)

Session review read: `56 Field Notes/Session Review - Cutscene camera training, ladders and the anime heavy-hit study (2026-12-06).md`. Its route still holds for any camera work here: show you a ladder, take your picks as starting values, never jump to extremes.

---

## Part 1. What Metal Gear Rising does, beat by beat

### 1.1 The rhythm: long plain play, short bursts at the turning points

The first thing to get right is how often MGR actually leaves play, because "frequent integration" can easily be misread as "cut a lot".

**Armstrong.** The fight runs from the start of the video to the final blow at 5:27. The scene detector found 62 picture changes in that stretch. At least 11 of them are not camera cuts:
- two flash clusters (2:04.6 and 3:18.5)
- the two Blade Mode stamps (0:56.1 and 0:57.8)
- three flares of the fire punch, which happens without a cut (3:39 to 3:41).

The real cuts that remain come in clusters, and between the clusters play runs with no cut at all: 17 s from 1:23.7 to 1:40.9, 14 s from 1:50.4 to 2:04.6, 31 s from 2:47.0 to 3:18.5, and 15 s from 4:53.4 to 5:08.9.

**Sam.** The pattern is starker. From the moment the fight starts at 3:27.8 to the first insert at 5:03.9, there are 96 seconds of play with no cut. In the 200 seconds of fighting between 3:28 and 6:48 the detector finds only ten cuts, all in short inserts:
- 5:04 to 5:18: a blade lock, a taunt shot and a sword retrieval
- 5:43 to 5:49
- a single cut at 6:10
- 6:28 to 6:33: a close cut on Sam in mid-air.

The finisher at the end, 6:48.6 to 7:05, then has six cuts in about 15 seconds.

So MGR's "frequent integration" means this:
- long plain play of 15 to 96 seconds
- broken by short canned inserts of one to five shots, each shot lasting 0.7 to 4.5 seconds
- placed at the fight's turning points: the boss's big move, a clash, a taunt, a finisher.

It feels frequent because every important moment gets one, not because there are many.

### 1.2 The boss's big move: five shots that show weight and warn the player (Armstrong 0:43 to 0:54, repeated at 2:14 and 4:03)

This is the clearest "cutscene inside combat" in the two videos, and it repeats shot for shot three times in the fight, 91 and then 109 seconds apart. It is a canned piece of the boss's move set, not a one-off story scene.

1. **0:43.0, about 1.4 s.** A hard cut to the sky. Armstrong drops into frame and lands in a crouch. The camera is low and the framing is on his legs and the ground giving way, so the first thing you feel is weight.
2. **0:44.4, about 1.7 s.** He rises and flexes, still shot from below, so he grows in the frame as he stands.
3. **0:46.2, about 1.8 s.** A close-up of his face as his skin hardens. This is the shot that tells you what he intends.
4. **0:48.0, about 4.5 s, the longest shot of the five.** The camera looks up past him at a huge slab of ground rising out of the arena, with a lens flare across the frame. The scale shot is held the longest, because scale needs time to read.
5. **0:52.4, about 1.5 s.** He hurls it. Play is back at about 0:54.

Three things matter. The shot order is body, body again, face, the object, and then the action. The action shot is short. And all the way through, the HUD (health, the Blade Mode bar) stays on screen: MGR treats this as part of the fight, not a break from it.

The player loses control for about 11 seconds. That is acceptable only because there is nothing to do: Armstrong is winding up a scripted attack, and the sequence is also a warning that tells you what is about to come at you. It is cinema and telegraph at once.

### 1.3 A taunt as a cut (Armstrong 1:12 to 1:21.5)

At 1:12.1 a radial zoom blur rushes the picture in toward Armstrong. It does the job of a wipe: the cut hides inside the rush.
- From 1:13.1 to 1:15.7, a close-up on his chest.
- At 1:16.3, a low shot of his hand.
- At 1:18.3, an over-the-back shot while he delivers a one-line taunt.
- At 1:20.4, a close-up of Raiden.

Play returns at 1:21.5 while the subtitle is still on screen. The cut back is not tidied away: the line spills over into play.

So in-play cuts give back control mid-sentence rather than waiting for a clean ending, which keeps the fight's pace.

### 1.4 Blade Mode: a screen state with an entry, a hold and a release (Armstrong 0:56.13 to 1:04.88)

Blade Mode is the best example of a screen effect that is not a cut. The player keeps control (the point of Blade Mode is to aim cuts), but the whole screen changes state. Measured frame by frame:

- **Entry, 0:56.13.** A large kanji stamp, 斬 ("cut"), slams onto the screen with a one-frame icy white-blue wash. The stamp holds for about 0.25 to 0.48 s before it fades.
- **Hold, 0:56.13 to about 1:04.4 (about 8.3 s).**
  - The picture: graded blue, with a darker blue vignette at the edges, and time slowed.
  - The aim: red nested boxes close in onto the line the player is about to cut.
  - The cuts: bright blue-white arcs.
  - At 0:57.80 a second 斬 slams in, oversized, on the release of a cut.
- **The sound during the hold.** The spectrogram shows everything above about 3 kHz filtered out of the music and the world. The cut sounds and a thin tick near 8 kHz still come through.
- **Release, 1:04.88.** Normal colour returns on an explosion, and at the same moment the high frequencies come back.

Picture, time and sound change together at the entry and change back together at the release, so the state reads as one thing. The stamp is punctuation: a single word that says what the state is.

### 1.5 The QTE close-ups and the stamps (Armstrong 4:39 to 4:54 and 5:11 to 5:27)

At 4:39 to 4:54 the finish of a phase:
- two 斬 stamps
- a line at 4:45.0
- at 4:52.0 to 4:52.5, a frozen blue close-up of a face with a button prompt on it
- at 4:53.08, the release slash.

The held close-up is the timing window: the picture stops so you can make one decision, and the cut is the input.

At 5:11.1 to 5:15.65, a grapple with a ring-shaped prompt to mash. Then at 5:16.3 to 5:17.6 a run of very fast cuts, each about 0.7 to 0.8 s. Blade Mode follows at 5:23.45. At 5:26.05 a second kanji stamp, 奪 ("take", the second half of Zandatsu, "cut and take"), appears with a target circle and a prompt. The last line is at 5:26.7 and the explosion at 5:27.35.

After it, from about 5:33 to 5:37, there is dead silence (section 1.11).

### 1.6 The fire punch: a big moment with no cut at all (Armstrong 3:39.6 to 3:43)

This one matters most for a multiplayer game. Armstrong lands a burning punch and Raiden is thrown. There is no cut. Instead:
- an orange radial blur rushes out from the hit
- criss-crossing streaks cover the screen
- the camera pulls wide while Raiden flies.

The player's own camera stays the player's own camera, and the moment still reads as huge. It is the same family as our "Boros wide shot" pull-back (part 5).

### 1.7 The standoff (Sam 2:38 to 3:28.75)

Before the duel there are about 50 seconds of staging, a very different tool from the in-fight inserts.
- **The close-ups** alternate between the two fighters.
- **One wide silhouette shot** (3:00.75 to 3:02.5) shows both of them as dark shapes against a low sun.
- **The details:** a hand settles on a sword's hilt (3:14.75), and twice the frame looks through one fighter's legs at the other (3:07.75 and 3:16.5).
- **The lines** are three to six words each.
- **The sound** is near-silence: 4-second windows sit at about -20 to -27 dB, against -13 to -17 dB once the fight starts.

The last line lands at 3:28.75, and on the cut to play at 3:28.6 the music swells in, from about -33 to about -19 LUFS. It is at full strength by 3:36, by when the player is fighting.

The principle is contrast. Stillness and quiet first, then everything starts at once on the cut. The music is the starting gun.

### 1.8 The duel's inserts (Sam, 4:37 to 6:33)

Inside the Sam fight:
- **4:37 to 4:43.** A spoken taunt with no cut at all; the line plays over live play.
- **5:04.6 to 5:07.9.** A blade lock with a mash prompt.
- **5:09 to 5:14.** A scripted taunt shot, with a second line.
- **5:14.5 to 5:17.8.** A silhouette shot of a sword being retrieved.
- **5:47.2.** A short line during play, again with no cut.
- **6:27.75 and 6:31.5.** A red cross-shaped glint flares on Sam just before he strikes. I read it as a warning the player can act on; I could not confirm its exact rule from the footage alone.
- **6:28.25.** A close cut onto Sam in mid-air.
- **6:33.** Blade Mode, with debris hanging still in the slowed time.

Again: short, and at turning points. Lines are often laid over play rather than given their own cut.

### 1.9 The finisher and the aftermath (Sam 6:48.6 to about 7:30)

1. **6:48.6.** A parry prompt.
2. **6:49 to 6:52.** An over-the-shoulder close shot during a short line.
3. **6:52.45.** A 斬 stamp, with Sam picked out in a cyan highlight.
4. **6:57.4.** Another short line.
5. **6:58.5.** A radial zoom blur rushes in.
6. **6:59 to 7:03.** A slow-motion two-shot of the final stab. Over these four seconds the music thins, from about -18 to about -26 LUFS.
7. **7:03.4.** A spike of sound at the release.
8. **By 7:05, silence.** The 4-second windows from 7:08 to 7:20 sit at -29 to -37 dB.
9. **At about 7:28 to 7:30,** the aftermath swells in with its own music. The ear scores these windows as orchestral, unlike the rock of the fight.

So the final blow lands into thinning music and is followed by silence. The aftermath gets a new sound of its own rather than more of the fight's.

### 1.10 Light carries the mood

The whole Sam fight is lit by a low, setting sun: the fighters are often silhouettes and the lens flares often. A single fixed lighting setup sets the mood of the whole duel; nothing changes it during the fight.

In the Armstrong fight, light marks moments instead:
- the lens flare in the look-up at the slab (0:48)
- the orange of the fire punch (3:39.6)
- the blue of every Blade Mode
- the return of normal colour on the explosion (1:04.88).

### 1.11 The music, as measured

These facts come from the spectrograms and the loudness.

- **Continuity.** The music does not stop or restart for any in-play cut, prompt or Blade Mode. It carries straight through the slab shots, the taunts and the prompts. In Blade Mode it is filtered (the highs above about 3 kHz go) rather than replaced.
- **Levels.** In the Armstrong fight, 4-second windows sit at about -12 to -14 dB in combat. The loudest are explosions inside Blade Mode, which peak at about -8.8 dB.
- **The end of the Armstrong fight.** Dead silence from about 5:33 to 5:37 after the final blow. The ending cutscene that follows has its own orchestral score from about 7:16.
- **Sam.** Near-silence under the standoff. A swell at the cut to play, from about -33 to -19 LUFS over 3:28.6 to 3:36. Combat at -13 to -17 dB. The finisher thinning to about -26 LUFS, silence by 7:05, then the aftermath swell.

### 1.12 The music system, from written sources (not heard)

What the helper found in interviews and wikis, not measured:
- **Stems.** The composer, Jamie Christopherson, delivered the music as separate instrument tracks, and PlatinumGames layered them in their audio engine so the sung parts come in at the height of each boss fight (NME interview, 2022). An earlier interview says the boss songs start without vocals and the vocals arrive near the end (GamesBeat, 2013). A technical paper by Platinum's music director describes boss music built from named sections (main, break, ending, solo, chorus, gradual changes). The helper saw only a search snippet of that paper, not the paper itself.
- **Rules of Nature** (the Metal Gear RAY fight). The vocals come in at a specific action in the finale: as the player blocks RAY's bladed arm, or, in Christopherson's own words, when Raiden picks up the giant sword.
- **The Sam song** works the other way round. Written sources say its lyrics drop out in Sam's second phase.
- **Armstrong's and Excelsus's songs.** No reliable written source gives their triggers.

I could not tell from my own measurements when the singing comes in, so none of this is confirmed by me.

The lesson that survives either way: the song is built in layers, and the fight's state decides which layers play. The camera does not.

---
## Part 2. The principles under each technique

These are the lessons to take, written so they can be used without copying MGR's look. After each one comes the way it would go wrong if copied literally.

**P1. Cinema comes in bursts at turning points; between them, play stays plain.** The bursts feel frequent because every important moment gets one, not because there are many (1.1). *Copied wrong:* a cut on every big hit, or a cinematic camera that never settles.

**P2. Take the camera only when the decision has been taken too.** MGR cuts at three kinds of moment:
- when the player has nothing to decide (a boss's wind-up, 1.2)
- when the outcome is already settled (the finisher, 1.9)
- when the cut is itself the decision (the frozen close-up with a prompt, 1.5).

*Copied wrong:* cutting during free play because the moment looks good, which takes away the reading of the space that the player needed.

**P3. Hand control back where the player can read the space, and don't wait for a tidy ending.** Play returns in the normal camera, mid-action, even mid-line (1.3). *Copied wrong:* a cinematic that ends on a framing the player has to re-orient from, or a long fade back.

**P4. Order a big move's shots by what each one sells: weight, then intention, then scale, then the release.**
- Weight: low on the body.
- Intention: the face.
- Scale: the object, held the longest.
- The release: short.

(1.2.) *Copied wrong:* every shot the same length, or a slow release that lets the energy leak out.

**P5. A screen state is a bracket: an entry, a hold, a release.**
- The entry is one frame of wash plus a single word.
- In the hold, picture, time and sound change together.
- The release brings everything back at once, on an event (1.4).

*Copied wrong:* a tint with nothing else, or a slow fade back with no event to hang it on.

**P6. A transition that rushes toward the subject hides the cut and keeps the energy** (the zoom blurs at 1:12.1 and 6:58.5). *Copied wrong:* blur used as decoration with no cut inside it, or blur over the middle of the screen during play.

**P7. Before the fight, stillness and quiet; then everything starts at once on the cut to play.** The music is the starting gun (1.7). *Copied wrong:* a fifty-second standoff in a game where 25 people are waiting.

**P8. Light sets the mood of a whole fight, and marks its moments.** A fixed low sun makes a duel; blue marks Blade Mode; colour coming back marks the release (1.10). *Copied wrong:* tinting our game blue, which is MGR's identity and not ours.

**P9. Music follows the fight's state, never the camera.** It carries across every cut and is filtered, not replaced, for a screen state (1.11). *Copied wrong:* restarting or swapping music on each cut.

**P10. Silence is the strongest accent.** The final blow lands into thinning music and is followed by silence. Then the aftermath gets its own sound rather than more of the fight's (1.9, 1.11). *Copied wrong:* a louder sting on the final blow.

**P11. The song's intensity rises with the stakes, layer by layer** (1.12, written sources). *Copied wrong:* using MGR's songs (commercial, never allowed), or cutting abruptly from one track to another.

**P12. A huge moment does not need a cut.** Pull wide, add streaks, add a colour; the player keeps their camera (the fire punch, 1.6). This is the principle that matters most for a multiplayer game. *Copied wrong:* a blur or streaks over the middle of the screen that hide the ring's edge.

**What not to take at all:**
- The kanji stamps are MGR's cultural signature; ours should be written in our own HUD's voice.
- The blue grade is MGR's identity.
- The prompts and button-mashing take decisions out of free play, and our fighting is free-form.
- A long standoff doesn't suit a game where many people wait.

---

## Part 3. What fits Haymaker Tussle

### 3.1 What is different about our game

**Many players.** A round holds up to 25 fighters (`GameConfig.Round`: `MaxPlayers` 25, topped up with bots to `BotFill` 25), and several fights happen at once. One player's turning point is the middle of someone else's fight.

**Ring-outs.** You win by staying on and lose by going off, so where you stand matters at every moment. A camera that hides the edge can lose you the round.

**Nobody loses control mid-fight.** This was the brief's condition, and the vault's `08 Animation/05 Systems/Cinematic Ultimates.md` says the same: onlookers only ever get additions to their own camera, never a scripted one.

**The world runs at one speed.** There is no pause and no slow motion in Roblox's shared world. Slow motion exists only inside a fully authored sequence where the bodies are puppets. That is how our finisher's freezes and slow beats work (`Core/Ultimates.luau`, the blows' freeze and slow).

**The network.** An event reaches each screen some time after it happens on the server, usually a tenth to a quarter of a second. Anything that cuts on an outcome has to wait until the outcome is decided.

**What our finisher already does.** It shows how a cut can be fair. The cinematic camera runs only on the two fighters' screens, both are untouchable while it plays (`UltimateService`, through `CombatService:CanFight`), and everyone else keeps playing. Written sources say this is the norm in the genre:
- The Strongest Battlegrounds' Blade Master ultimate makes its user invulnerable during its cutscene and stages the pair in a hidden room away from the arena.
- A Jujutsu Shenanigans finisher gives its user full invulnerability during its cutscene.
- Heroes Battlegrounds plays its cutscenes as a camera on each player's screen over the real movement, and players can switch them off. Switching them off there changes whether some combos extend. That is a fairness leak to avoid (3.5).

### 3.2 The rule I propose under everything

**The camera is only ever taken from a player who cannot hit and cannot be hit, and it is given back before they can do either again. Everyone else only ever gets additions to their own camera.**

Every moment below follows from it:
- the round's opening: everyone is held
- the finisher: both fighters are untouchable
- your own ring-out: you are out
- the last ring-out of the round, and the winner's moment: the round is over
- spectators: they are not in the round.

Live fighters keep their own camera, every frame.

### 3.3 The moments, and who sees what

The table is a summary; the prose for each moment follows it.

| Moment | When | Who gets a cut | Who gets only an addition | Rough length |
|---|---|---|---|---|
| M1 The opening | the Starting phase | every fighter, and spectators | (nobody else is playing) | inside today's 4 s |
| M2 The final two | Alive drops to 2 | spectators, a 2 s two-shot | the two fighters: light, a word, a sound | entry 0.3 s, then held to the end |
| M3 Your ring-out | the RingOut event names you | you | the one who knocked you: a word, a sound | about 1.2 s, then spectating |
| M4 The last blow | the round's final ring-out | everyone | (nobody is playing) | about 3.3 s |
| M5 The winner's moment | RoundOver | everyone | (nobody is playing) | about 3.5 s |
| M6 Spectators | any time you are out | spectators | (they're not fighting) | per moment |
| M7 The finisher (exists) | G during an opening | the two, as today | bystanders: unchanged | as today |
| M8 Live play | a big launch | nobody | the person thrown, and the thrower (exists) | while flying |
| M9 Music | across the round | (not a camera) | everyone | the round |

A player who survives to the end would see:
- the opening
- the final two
- the last blow
- the winner's moment
- any finisher they take part in.

A player rung out early would see the opening and their own ring-out, then, as a spectator, the final two's two-shot, the last blow and the winner's moment.

So everybody gets four or five short cinematic beats a round, with plain play between them: MGR's rhythm (P1) without anyone losing a fight to the camera.

### 3.4 Each moment in detail

#### M1. The opening (the Starting phase)

**What and why.** The Starting phase already holds every fighter still for 4 seconds (`GameConfig.Round.StartingSeconds` 4). In the old HUD, the countdown's numbers landed on the last three whole seconds before `CountdownEnd`. So nobody has anything to do for 4 seconds, which makes this the one moment of every round where a cut is free for everyone (P2). The lesson is the standoff's (P7): stillness and quiet, then everything at once.

**Reference (one).** The Sam standoff, `ZJlb9KulMBk` 2:38 to 3:28.75. Take its contrast, its wide silhouette and its cut to play; leave its length.

**Beat by beat, starting values for the first stills, to be picked on a ladder:**

1. **The arena, 0.00 to 1.40 s.** A slow move over the arena from high outside its edge, with the whole ring in frame and the map's own landmarks in view. Lens about 50 to 60 degrees, no roll. It is keyed per map, because each map has its own shape. Everyone in the round sees the same shot.
2. **Your fighter, 1.40 to 2.70 s.** A cut to your own fighter, low and close: the camera at knee height, front and to one side, looking up at the fists and face. This is MGR's low cut to Armstrong's legs (0:43) and the hand on the hilt (3:14.75). Your fighter plays a short ready move of about 1.3 s, one per kit, keyed in Blender. The track is anchored on your own fighter, so each player sees their own.
3. **The return, 2.70 to 3.40 s.** One keyed move that rises and swings behind your shoulder. It ends exactly where your play camera will be, and settles about 0.15 s before its last frame (P3).
4. **Your play view, 3.40 to 4.00 s.** You are already looking at the ring the way you will play it. The "1" lands at 3.0 s and FIGHT at 4.0 s.

Spectators see shot 1 and then their own spectate view.

**Sound.** Near-silence under the shots: the map's own ambience, turned down about 6 dB. FIGHT gets one whole sound (your rule for sound effects), and the ambience comes back to full on it. If music is allowed (question 1), it starts on FIGHT, as Sam's music swells in on the cut to play (3:28.6).

**Screen.** Nothing beyond the camera. The countdown and FIGHT are the HUD's.

**Fairness and risks.**
- Nobody can act, so the shots themselves are fair.
- The return shot must land in the play view at least 0.6 s before control comes back, so everyone sees where they stand before they can move.
- A crowded spawn can put someone else's body in front of the low camera in shot 2. The cure is two or three keyed variants of shot 2 (left side, right side, from behind), with a script measuring the free space and picking one. A script may read and pick; it never shapes the camera.
- A player who joins late skips into the track by the server's clock. If less than 1.2 s remain, they go straight to their play view.

**Research or invention.** The shot order and the contrast come from the reference. The ready moves and the per-map arena shot are my invention.

**Acceptance check.** Film it at real speed from the game camera, on one map with one kit, and put it beside contact sheets of 2:38 to 3:30 of the reference.
- The opening should read as one calm move, then a cut to your own fighter, then a return that lands in your play view with time to spare.
- Nothing should snap at the hand-back.
- No body should block the low shot.
- With the Cinematics setting off (3.5), you should see today's view.

#### M2. The final two

**What and why.** When the round gets down to two, it becomes a duel, and the stakes change for everyone watching. The old HUD already had a "final two" state in its top strip. The two fighters are fighting, often in the middle of a combo, so they must not lose their camera. Spectators have nothing to lose.

**References (one per effect).** The light comes from the Sam fight's low sun (1.10; the wide silhouette at 3:00.75 to 3:02.5). The idea of a change of state that everyone shares comes from music in other multiplayer games, from written sources:
- Tetris 99 switches to a new track for the last ten players.
- Splatoon plays a special track in the last minute of a Turf War.

**For the two fighters (no cut, no hold):**
1. **An entry beat of about 0.3 s.** The HUD's strip says FINAL TWO, a one-frame white wash at 10 to 15 percent (obeying the Flashes setting), and one whole sound.
2. **A held state until the round ends.** A change of light on every screen: a warm, low-sun grade at first, about 5 to 10 percent toward warm with a touch more contrast. A grade on the client is a colour correction on that screen only, so it needs no change to the map. The look is picked per map from pictures, because a sunset grade over the snowy map could clash. The crowd and ambience thin by about 4 dB.
3. **The duel's music**, if music is allowed.

**For spectators (a short cut).**
- Duration: about 2.0 s, keyed.
- Anchor: the midpoint between the two fighters, with its X axis running from one fighter to the other. That keeps our finisher's "one side of the action" rule.
- The shot: a low, wide two-shot, silhouetted if the light allows.
- Then back to their spectate view.

**An option to decide (question 3): a mutual standoff hold.**
- Both fighters would be frozen and untouchable for about 2.5 s while a three-shot standoff plays on their screens too: a close on each fighter, then a wide two-shot. Then FIGHT again.
- It would fire only when both are on the ground and free of hitstun and moves; it would wait up to 1.5 s for that, and otherwise skip.
- From written sources: after a Wall Break, Guilty Gear Strive gives both players control back at the same moment.
- I advise against it at first. It stops the round at its climax, and it is either inconsistent (it sometimes skips) or it rescues someone who was about to be rung out.

**Acceptance check.** Film both sides at real speed:
- the two fighters' screens through the entry beat and the first ten seconds after
- a spectator's screen through the two-shot.

The fighters' screens should show the change without anything covering the ring or the edge. The light should read as a duel, not as a filter. The spectator's two-shot should frame both fighters whole and hand back cleanly.

#### M3. Your ring-out

**What and why: the facts first.** `RoundService` collects ring-outs in a batch and settles it half a second after the first one (`EliminationBatchSeconds`, 0.5):
- It fires the RingOut event to everyone with the victim's name, the attacker's name if any, and the cause ("knocked", "fell" or "left").
- A ring-out is credited when the last hit came within `CreditSeconds` (4) of it.
- At that same moment the victim's player is sent to the lobby.

A body is out when it falls 30 studs below the arena (`EliminationDepth`) or leaves the play area (`Core/Round.luau`). So by the time RingOut fires, the victim has already watched themselves fall for a moment on their own camera, and their body is about to leave the arena. A camera for this moment cannot follow the body: it has to be a camera left behind at the arena. Today a ring-out makes no sound at all (`design/sound_moments.md`, combat-study), which is a gap whatever happens to this plan.

**Reference (one), from written sources.** Splatoon's camera after you are splatted stays on the spot where it happened, then follows the player who splatted you until you respawn. MGR has no counterpart, because its player never dies mid-fight.

**Beat by beat (starting values).**
1. **0.00 s, when RingOut names you.** Your camera stays behind at the arena, on a keyed track of about 1.2 s.
   - The anchor is where you went out (your own screen knows where your fighter crossed the edge). Its X axis points from where the one who knocked you last stood (or from the arena's centre, if you fell) to that point.
   - The camera starts just below the edge and looks back up at the ring, the side you were knocked off.
2. **About 1.2 s.** It hands over to spectating the one who knocked you out, for as long as they are fighting. If nobody knocked you, it hands to the usual spectate pick.

**Screen and sound.** A short state in the bracket shape (P5):
- the picture drains to about half colour over 0.3 s, with a soft vignette
- the world is filtered down to about 1 kHz for the 1.2 s
- one whole sound for going out
- everything comes back at the hand-over.

The one who knocked you gets a small RING OUT word in the HUD's own look (no kit colours, your UI rule) for about 0.6 s, with one sound. It never takes their camera: they are still fighting.

**Acceptance check.** Knock a test bot or a second test player out and film the victim's screen at real speed. You should see where you fell from and who did it, the state should come and go as one thing, and the hand-over should land on the right fighter. The attacker's screen should show only the word and the sound.

#### M4. The last blow

**What and why.** When the round's last ring-out lands, the round is over (`finishRound` sets RoundOver for `RoundOverSeconds`, 6). The map stays up through RoundOver; `RoundService`'s own comment calls it "the winner's moment". Then everyone still on the map goes to the lobby and the arena is taken away behind a fade. Nobody has control left to lose, so every screen can watch the blow that ended the round. It is the best place in the game for MGR's finisher shape: slow motion, a release, then silence (1.9, P10).

**Why after the outcome, not during it (written sources).**
- Smash Ultimate's Finish Zoom fires at the moment of a hit it predicts will end the game. It judges from the launch alone, so the victim sometimes survives it.
- Its slowdowns are shared by every player, and with more than two players its Special Zoom almost never fires.
- Dragon Ball FighterZ's Destructive Finish cuts to its cinematic only after a KO is certain.

A replay after the outcome is never wrong, and it slows down nobody's live game.

**Reference (one).** The Sam finisher, `ZJlb9KulMBk` 6:48.6 to about 7:30, for the shape: the slow two-shot, the music thinning, the release, then silence and an aftermath.

**Your own picks apply as starting values.** On 2026-12-06 you picked these for a heavy hit:
- a sink-in of about 0.9 s on a tight view
- the release as a short white flash and a cut to a shot that travels beside the target
- then a cut to the wide.

This is a heavy hit, so those picks are its starting values. Its lengths are picked again from a ladder for this piece, not carried over.

**The ambitious version (my recommendation as the target): a replay.**
- **Recording.** Once the round is down to three fighters or fewer, every screen records the last 4 seconds of the remaining fighters' body poses: two or three bodies, seven parts each, at 60 frames a second. That is cheap, and it is real motion from the game, not computed. A ring-out is credited only if the last hit came within 4 s of going out, and the batch settles 0.5 s later, so a 4.5 s buffer always contains the credited hit.
- **The replay.** When the final ring-out is settled, every screen cuts to a replay. Two puppet copies of the fighters are posed from the recording. The camera is keyed and anchored on the decisive hit: where the victim stood, with the X axis along the hit. The replay's speed is a keyed curve too, a "replay clock" keyed in Blender beside the camera, so even the slow motion is animated, not computed.
- **Starting values:**
  1. A run-up of 0.6 s at half speed.
  2. The hit held, sinking in, for about 0.9 s on a tight view. The world's sound drops to silence here.
  3. A short white flash (obeying Flashes) and a cut to a shot that travels beside the victim at about a third of real speed for 1.0 s, under one whole release sound.
  4. A cut to the wide as they go over the edge, at real speed, for 0.8 s, in silence.

  That is about 3.3 s in all.
- **Marking it as a replay.** Letterbox bars, so nobody mistakes it for live play.
- **Effects.** The first version replays bodies, plus the existing impact frame at the hit. Replaying each move's own effects is a later step.

**The light version: no replay.** At RoundOver, every screen cuts to a keyed shot of about 1.5 s, anchored where the last victim went over, while they are still falling live. Then M5.

**Edge cases.**
- If the round ends without a credited hit (the last opponent fell, or left), there is no blow to show: the light version's shot, or straight to M5.
- If the round ends with no winner (bots only, or everyone out at once), skip M4 and M5.

**Time budget.** M4 at about 3.3 s plus M5 at about 3.5 s comes to about 6.8 s, more than today's 6 s RoundOver. Your rule for ultimates is never to cut beats to fit a length, so my suggestion is to raise RoundOver to about 8 s, not to squeeze the beats (question 6).

**Acceptance check.** Film a final two ending in a ring-out, from a spectator's screen and from the winner's, at real speed, and put the frames beside the reference sheets of 6:48 to 7:30.
- The hit should be unmistakable.
- The slow part should read as weight, not as lag.
- The silence should land on the freeze.
- The wide should show them going out.
- No screen should show the replay late or out of step with the others: compare two screens' recordings by their clocks.

#### M5. The winner's moment

**What and why.** RoundOver is already "the winner's moment" in `RoundService`'s comment. Today it is only a phase: the old HUD showed a strip, and the new HUD is being rebuilt. MGR gives its aftermath its own shots and its own sound after a silence (P10). The winner earned a short shot of their own.

**Reference (one).** The first two shots of Armstrong's slab move, `5Gu8vvd0dzo` 0:43.0 to 0:46.2: low on the legs, then the rise from below. They are the shots that sell a fighter's power.

**Beat by beat (starting values).**
1. **0.0 to 1.3 s.** Low and close on the winner's legs as their kit's victory move begins.
2. **1.3 to 2.6 s.** The rise to waist-up, on the face and fists.
3. **2.6 to 3.5 s.** The wide: the winner alone and small in the ring, with the light behind them where the map allows.

The track is anchored on the winner's body. There are two or three keyed variants, by which side of the winner is open, and a script picks by measuring the space. Each kit gets a victory move of about 3 s, keyed in Blender. Those moves belong to each kit's identity, so they need your plan first (question 7).

**Sound.** About 0.5 s of the last blow's silence carries over, then the winner's own sound: a sting if music is allowed, otherwise one whole sound. The winner's name goes in the HUD's strip, with no kit colours.

**Fairness and risks.**
- The round is over, so taking the winner's camera for 3.5 s costs nothing.
- The winner must stand still for it. The server needs a hold like the Starting phase's for the winner, and should wait up to 0.5 s for them to be on the ground.
- If the winner is mid-air or at the edge when the round ends, the variant picker has to cope. That is an open risk to test.

**Acceptance check.** Film three wins at real speed: one in the middle of the ring, one near the edge, one just after landing from a jump. Each should frame the winner whole, never inside a wall or another body, and the shot should read as power, not as a slideshow.

#### M6. Spectators

**What and why.** Spectators have no control to lose, so they can see more cinema than anyone. The rules of the Spectate button survive in `src/shared/Core/Spectate.luau`: two views, "mine" (your own avatar) and "pov" (behind a fighter), with tests in `tests/Spectate.spec.luau`. But the spectate camera controller and the old HUD were removed on combat-study (commit d15d6ed, "Remove the old UI (the new HUD is rebuilt from the mock)"). Spectator cinema therefore waits for the rebuilt spectate view.

**What I propose (my invention, except where noted):**
1. A spectator watching a fighter who starts a finisher sees the finisher's cinematic too: the same track, started on the same server time. This is the cheapest high-value change in the plan.
2. M2's two-shot, M4 and M5, as above.
3. After your own ring-out, spectating starts on the fighter who knocked you out (Splatoon's principle, from written sources).
4. Optionally, a "director" mode that picks whom to watch, for example the fighter with the biggest recent launch or the one nearest the edge. It is logic only: the view itself stays the spectate view.

**Acceptance check.** With one player out and spectating, run a finisher, a final two and a round end. The spectator should see each cinematic in step with the fighters' screens, and their view should come back to the fighter they were watching.

#### M7. The finisher (it exists): what MGR adds

**Already there.**
- The cinematic camera on the two fighters' screens only.
- Both fighters untouchable.
- The HUD hidden on their screens.
- A black dip in and out (`UltimateController`: in 0.2 s, held 0.15 s, out 0.35 s).
- A colour grade from `Fx/CutsceneScreen`.
- Silence at 5.55 s before the haymaker lands at 5.70 s in Haymaker Rush (`design/sound_moments.md`). That is P10 already; keep it.

Your 2026-12-06 heavy-hit picks stay as they are. Nothing in MGR conflicts with them.

**What MGR adds, each one a separate pick:**
- **(a) A muffled world.** While the cinematic plays on the two fighters' screens, every sound that isn't part of it (other fights, the ambience) is filtered down to about 1 kHz and turned down about 6 dB. At the release, the knockback flight, the whole world comes back at once. This is Blade Mode's sound bracket (0:56.13 to 1:04.88, P5).
- **(b) An entry word and a release word, in our HUD's own look, not kanji.** One word at the start, held about 0.3 to 0.45 s with a one-frame wash (obeying Flashes), and a bigger one at the release. These are Blade Mode's two stamps (0:56.13, 0:57.80).
- **(c) A rush-in transition into the cinematic.** `Fx/ImpactFrame.luau` already draws ink speed lines aimed at a point and can close them in. A 0.3 s rush of closing lines and a short widening of the lens could replace today's black dip in, or come just before it. This is the zoom blur at 1:12.1.
- **(d)** Spectators see it (M6, item 1).

**Acceptance check.** Film the finisher from both fighters' screens and a bystander's, at real speed:
- The muffle should be obvious on the two screens and absent on the bystander's.
- The world should come back on the release frame, not before it.
- The words should not cover either fighter.

#### M8. Live play: additions only

**Reference (one).** The fire punch, `5Gu8vvd0dzo` 3:39.6 to 3:43 (P12).

**(a) A "launched" state for whoever a big launch throws.**
- **The pull-back.** It already exists on the `claude/cooldowns` branch: out fast in the first fifth, then eased home; `PullBackFov` 12, over 0.45 s.
- **Speed streaks.** An overlay kept to the outer 40 percent of the screen at 15 to 30 percent strength, so the middle, and with it the ring's edge, stays clear. It shows while the thrown fighter's speed is above the launch threshold.
- **Wind.** One whole sound that grows with the speed.

It ends when they land, or hands into M3 if they go out. It tells you that you are flying and how fast, and leaves your eyes free to steer with A and D.

**(b) The thrower** keeps the kick and the pull-back that already exist. Nothing new.

**(c) Never in live play:** a cut, slow motion, roll, a full-screen tint, or blur across the middle of the screen.

**(d) An option to decide (my invention):** a faint warning at the screen's edges when your stagger is high, meaning you will fly far if hit. That is a HUD signal rather than cinema (question 9).

**Acceptance check.** Film a launch from the thrown fighter's screen at real speed. The ring's edge should stay readable all through the flight, the streaks should be felt rather than read, and the state should end exactly on landing.

#### M9. Music across the round

**Decided.** Your answer (2026-12-11): "honestly i dont mind music on maps, i think its typical for fighting games. just go with your call". This replaces the 2026-12-05 ruling of no music on a map. The comment in `src/shared/Config/CastleSounds.luau` that records the old ruling is now out of date; this session could not change code, so it is a follow-up.

**My call: every map gets its own fight theme, as a stage theme does in a fighting game, and the round's state decides what the music does (P9, P11).** Two lessons hold it together. MGR's music never stops for a cut and is built in layers (written sources). Tetris 99, a 99-player last-one-standing game, changes its music by how many are left: one track, sped up at 50 left, a new track for the last ten, and a win or lose sting at the end (written sources). Through the round:

1. **The lobby, between rounds.** A calm track of its own, quieter than any fight theme, so that the fight's start is a change you hear.
2. **The opening.** Near-silence under M1: the map's ambience only. The map's theme starts on FIGHT, as Sam's music swells in on the cut to play (3:28.6). It reaches full level over about 2 to 3 s, not at once, so it lands under the FIGHT sound rather than on top of it.
3. **The fight.** The map's theme, looping, for as long as more than two are left. Each theme is chosen to fit its map: the quarry's, the snowy map's and the medieval map's should not sound alike.
4. **The final two.** The music steps up, because the stakes changed. The first version crossfades over about 1.5 s into one shared duel track, the same on every map, as Tetris 99 changes track for the last ten. A change of track is the clearest signal everyone gets. If a map's theme comes with stems or a more intense alternate version, that map can use its own lifted version instead; that is a later refinement, not a condition.
5. **A finisher.** On the two fighters' screens only, the music is filtered (M7a); everyone else hears it as normal.
6. **The last blow.** The music thins into silence at the freeze (Sam 6:59 to 7:05) and stays silent through the replay.
7. **The winner's moment.** A sting of its own, not more of the fight (Sam's aftermath, Armstrong's ending), after about 0.5 s of silence.

**Levels, as starting values.** The music sits about 8 dB under the fight's sounds, so every hit stays readable. It ducks about 3 to 4 dB under a big hit or a launch and comes back over about 0.5 s. Players expect to set music apart from sound, so the menu gets a Music volume control (question 12).

**Sources.** Licensed only. The vault's licensing note calls Roblox's own licensed library the lowest risk, so the themes, the duel track and the stings come from there first. MGR's songs are commercial and can never be used. Stems need a commissioned piece or a licensed track that ships with them; I don't know whether Roblox's library offers any, which is why the first version uses whole tracks and a change of track.

**Picking the music.** Each theme is picked by ear, against its map, from a short list, and one theme is judged in play before the rest are chosen. Your sound rules apply to the stings: one whole sound per event, picked from a beat-by-beat plan.

**The first theme: the medieval map (picked 2026-12-11, your "Yes, pick one"; not yet heard in the game).**

*Why this map.* It is finished, sound included (commit 0165e6e, `src/shared/Config/CastleSounds.luau`). It is a tournament ground: three crowds that cheer, the king and queen's box, flags, a bell, a smithy, horses, and the king's dragon passing overhead. That gives its theme a clear brief.

*What the theme needs.*
- Drive for a fight: steady energy from the first bar, with no long quiet intro and no breakdown mid-loop.
- A medieval colour (drums, brass, strings) without being a folk dance; this is a brawl, not a feast.
- No singing.
- Room left in the lows for the punches.
- At least about 100 s long, so the loop doesn't repeat too often.

*How it was found.* I searched Roblox's Creator Store in plain words: "medieval battle", "knight battle", "castle siege", "crusade", "age of chivalry" and others, 22 queries in all. That gave about 1,100 music results. I kept only APMOfficial, Roblox's licensed library partner and the lowest-risk source by the vault's licensing note. From those I picked 22 by title and album and added 2 DistroKid uploads for comparison. I downloaded all 24 and measured each:
- level every 3 s
- the low, mid and high balance
- the CLAP ear's scores against descriptions such as "energetic medieval battle music with war drums and brass", "music from a medieval fantasy film", "slow calm peaceful music" and "comedy cartoon music".

The ear's scores only compare tracks with each other, and nobody has listened to any of them.

*The pick: "Sword of Fire" by Thierry Caroubi, from the APM album "CINEMATIC ODYSSEY", Creator Store id 1837222413, 115 s.*
- It is at full energy from the first second and stays level the whole way: between -16 and -10 dB every 3 s until a 6-second tail at the end. That means no intro to wait through and no breakdown to break the fight.
- Its energy sits mostly in the mids (about 70 percent between 250 Hz and 2 kHz in most of its 15-second stretches), so the punches' lows stay clear.
- It scored among the top APM tracks for "medieval fantasy film", near the top for battle music with war drums and brass, and low for comedy and calm.

*Runners-up, if it doesn't fit in play:*
- "Crusade" by Veigar Margeirsson (ACTION ADVENTURE 2, id 1845086395, 141 s). More medieval by the ear, but it drops into a breakdown from about 45 to 70 s and is very bass-heavy there.
- "The Might Of Rome (A)" by Robert John Foster (Ancient Empires 2, id 1840866450, 105 s). The most fanfare and just as steady, but more ancient than medieval.

I passed over these:
- The "AGE OF CHIVALRY" dances: they scored as folk and comedy, too light for a fight.
- The 88 to 97 s trailer cues: too short, bass-heavy, and ending in big stingers.
- The DistroKid uploads: a less certain licence.

*To use it.* Loop the first 109 s, leaving out the tail, and check the seam in play. Start it on FIGHT with the 2 to 3 s rise, and sit it about 8 dB under the fight's sounds and under the crowds' cheers. This waits on the music player and the sound groups (part 5.3). Nothing was uploaded or changed in the game: it is a Creator Store id used by id, as the map's other sounds are. Not checked yet: that it loads in the live game, how it sits with the crowds and the dragon, and how the loop seam sounds. Those are for the first play test, and you judge it then.

*In the game since 2026-12-11 (your "put it in the game so i can hear it"):* commit 36121ac on combat-study. A first, plain player: `CastleSounds.music` holds the track at volume 0.25, looped over its first 109 s. `Shared/MapSounds` plays it unplaced and follows `HT_RoundState`'s Phase: it rises over 2.5 s on Fighting and fades out over 1.5 s after. Not in yet: the ducking under big hits, the finisher's muffle, the duel track and the winner's sting.

**The other maps and the lobby (2026-12-11, your "ok yeah its fine": in the game, commit f783cc8 on combat-study).** I took each brief from the map's own description in `Config/MapEnvironments` and searched Roblox's licensed APM library the same way. I downloaded 27 candidates and measured them for steadiness and tone, plus ear scores against descriptions written for each map. Each fight theme's volume is matched by measured loudness to the medieval theme's 0.25. None of them has been heard yet.

- *Map 1, Grassy Plains* (a bright, windy field in the sky): "Adventure of the Skies (A)", Aaron Sapp, APM EPIC ACTION & ADVENTURE Vol. 11, id 1837824805, 120 s. It scored highest of the seven for "bright heroic adventure music for a video game", is level throughout, and isn't comic. Volume 0.17, looping over the first 114 s. Runner-up: "The Adventurers a" (1837791197), which is just as steady but leans more toward a kids' cartoon.
- *Map 2, The Old Quarry* (dusty ruins and a swinging derrick in golden afternoon light): "Hideout Canyon", Kingdom 2, APM Spaghetti Western Tales, id 9042768313, 191 s. It scored highest of six for "driving western action" and is very steady, though heavy in the bass. Volume 0.18, looping over 186 s. Runner-up: "Outlaws" (1848323195), with lighter bass but less drive.
- *Map 3, The Frozen Harbour* (a fishing town frozen in by a huge lighthouse): "Harbour A", Ross John Hardy, APM MODERN COUNTRY & CELTIC ROCK, id 1847317061, 161 s. It's the most Celtic of eight, with nothing that sounds like singing, and steady. Volume 0.24, looping over 156 s. Runner-up, for a heavier Nordic feel: "Dragons Attack A" (9038842025, from THE VIKINGS II).
- *The lobby* (the sunny courtyard): "Not Busy At All A", Sonoton Vanguard, APM VINYL CHILLHOP, id 9043991197, 156 s. It's relaxed and the steadiest of six, and scored least like singing among the chill tracks. It plays the whole time the lobby is up (`when = "always"`), at volume 0.18, looping over 150 s. Runner-up: "Chilling Vibes A" (9043990074).

Each map's music now fades out over 1.5 s when the map changes, instead of stopping dead. So the round goes like this: the lobby track plays, it fades as the arena comes up, the countdown is quiet, the arena's theme starts on FIGHT, and it fades out at the round's end. Not checked: how each loop point sounds, and how each theme sits with its map's own sounds (only the medieval map has those).

**Acceptance check.** Play a round from the lobby to the winner's moment at real speed and listen for six things:
- the change of track at FIGHT
- that hits stay clear over the theme
- the step up at the final two
- the muffle only on the finisher's two screens
- the silence on the freeze
- the sting.

The music must never restart on a cut.

### 3.5 The risks in detail

**Motion sickness.**
- Cuts sit easier than fast pans.
- Nothing that hands back to play may roll.
- Rush-in transitions stay at 0.3 s or less.
- Lens changes stay inside the ranges the game already uses (`SpeedFovMax` 16, `PullBackFov` 12).
- A new Cinematics setting, on or off, goes beside Screen shake, Flashes and Effects (today's settings are `roster`, `shake`, `flash` and `effects` in `MenuController`).
- Every flash obeys Flashes and every kick and pull-back obeys Screen shake, as today.

**Losing your place.** The camera is never taken from a live fighter. Every taken camera hands back into the player's own play view at least 0.6 s before they can act.

**Fairness.** The rule in 3.2. And with Cinematics off, only the camera changes: never a timing, an invulnerable window or a combo window. That is the Heroes Battlegrounds leak (3.1).

**The network.**
- Every keyed track starts on the server's clock (`workspace:GetServerTimeNow()`, which `CountdownEnd` already uses).
- A screen that hears late skips forward into the track rather than starting late.
- Nothing cuts on a predicted outcome; Smash's predicted zoom is sometimes wrong (written sources).

**Performance.**
- The replay records two or three bodies only and poses two puppets.
- The overlays are a few images.
- The worst case is a full 25-player round. Test it, but not on your PC (your rule: no lag tests there).

**Bystanders.** Live fighters' screens change only for the final two's light and the launched state, so a busy fight in one corner is never interrupted by another corner's moment.

**The HUD rebuild.** The countdown, the FINAL TWO strip, the ring-out feed and the SPECTATING chip all belonged to the old HUD that was removed on combat-study. M1 to M6 have to be built together with the new HUD, not around it.

### 3.6 What other games show (written sources)

All found by the helper in text; none watched. Each entry gives a video id where the helper confirmed the page.

**Super Smash Bros. Ultimate** (`E8R-91ahJTA`, a compilation of KO zooms):
- A Special Zoom (a blue flash) fires on certain moves and conditions, slows the shared game for a moment and zooms in on the hit.
- A Finish Zoom (a red background with a fixed sound) fires when the game predicts the hit will end the game, judging only from the launch, so the victim can survive it.
- With more than two players, the Special Zoom almost never fires.
- Neither fires on an invincible target, in a timed match's last 5 seconds, or during a Final Smash.
- One zoom is described as lasting "about a second".

**Guilty Gear Strive** (`l3loRksZy3c`, the official 10-second clip):
- Damage to the wall builds up, and the next hit at the limit breaks it.
- The fight moves to a new area, and both players get control back at the same moment, slightly further apart.
- The attacker gets a 5-second bonus.

**Dragon Ball FighterZ** (`xeM9O4UoOkE`; `zIhFzLuJX-M` chapter 5:01 to 5:37):
- A KO that launches the loser into a corner cuts to a cinematic of the body crashing through the scenery.
- Particular winner, loser and stage pairs get a hand-made anime finish.

**The Strongest Battlegrounds** (`o-HMTJGQg_Q`, chapters 0:44 to 2:28 and 11:38 to 12:47):
- Ultimates make their user invulnerable during the cutscene.
- One plays in a hidden "cutscene room" away from the arena.

**Heroes Battlegrounds:**
- Cutscenes can be switched off.
- With them off, the raw teleports show, and some combos behave differently.

**Jujutsu Shenanigans.** A finisher's cutscene gives full invulnerability.

**The usual Roblox build** (developer forum). The server tells both fighters' screens to play their own copy of the cutscene.

**Tetris 99** (`x7L-QRwUdCU`). Music set by players left, as in M9.

**Mario Kart:**
- A "Final Lap!" jingle for each player, then faster, higher music for that player.
- On one course (Music Park) a shared cue speeds up when the leader starts the last lap.

**Splatoon:**
- "Now or Never!" plays in the last minute of a Turf War (not in Ranked, which has no fixed end).
- After you are splatted, your camera stays where it happened, then follows the one who did it.

**Ghost of Tsushima.** Its standoff is a reaction duel: hold a button and let go when the enemy attacks. The camera work was not checked.

Unchecked by the helper: the exact second the vocals come in on `7V4GuEk3nuQ` (the Metal Gear RAY fight), and which seconds of `o-HMTJGQg_Q` show a third-person view. Your frames helper could settle both.

---
## Part 4. How it would be made under your rules

### 4.1 Cameras: keyed in Blender, baked, and anchored

Every taken camera in M1 to M7 is keyed on Blender's timeline, pose by pose:
- f-curves with their handles worked, never straight lines
- motion paths on
- shot cuts as hard jumps between keys.

Each shot is named in the shot list by its kind of moment, and its size follows from that. Per `56 Field Notes/Repeat Mistakes Checklist.md` ("Movement and cutscenes"), a light moment shows whole bodies, and a heavy or final blow is close and then released to something wider. The camera is planned and approved from stills before any body is keyed. Your 2026-11-17 ruling that camera angles matter more than the animations stands. So does the vault route in `08 Animation/06 Pipelines and Tooling/Blender Mastery 2 - Haymaker Cutscene Camera Pipeline, Taste and Self-Checks.md`.

**Stand-ins.** The R6 rigs that pipeline already uses. For M1's arena shot the real map is needed:
- Some maps already have Blender files (`design/maps/out/gnomon/gnomon.blend`, `kitestead/kitestead.blend`, `saltcrest/saltcrest.blend`), so the shot can be keyed over the map itself.
- A map without one needs its arena's shape brought into Blender first.

**Anchors.** Every track is keyed around an anchor frame, so one keyed track plays anywhere: on any map, at any spot, facing any way. The anchor for each moment:
- **M1's arena shot:** a marker per map at the arena's centre, with a chosen facing.
- **M1's other shots:** your own fighter at the start of Starting.
- **M2:** the midpoint of the final two, with X from one to the other.
- **M3:** where you went out, with X from the one who knocked you (or from the arena's centre) to that point.
- **M4:** the victim at the decisive hit, with X along the hit.
- **M5:** the winner's body.
- **M7:** as today.

**Export: the route that already exists.**
1. Key in Blender.
2. Bake the track to JSON in `animations/camera/tracks/`.
3. Check it with `lune run lune/camera_track -- --check`.
4. Run `lune run lune/camera_track`. It writes `src/shared/Config/CameraTracksEclipse.luau`; the name is left over from the retired Eclipse, and the route serves Blender-made tracks.

The older route, `animations/camera/export_camera_track.py` into `src/shared/Config/CameraTracks.luau`, is how the HaymakerDash track got in.

Rows are 60 a second: the time, the camera's position, the point it looks at, the lens, the roll and a cut flag. An eye that jumps more than 3 studs in one row counts as a cut (`cutJump`). `Core/CameraTrack.bake` puts the rows in the anchor's frame.

**The return shot (M1).** It has to end exactly where your play camera will be: Roblox's follow camera, at your zoom, looking at your fighter's head. At the hand-over, the camera goes back to the normal follow camera, which carries on from that spot. Whether that hand-over is seamless can only be judged in Studio.

**The replay clock (M4).** The replay's speed is a curve keyed in Blender beside the camera. The track format has no place for it today, so it needs one more column, or a small separate track.

### 4.2 Bodies: keyed in Blender

The ready moves (M1) and the victory moves (M5) are keyed in Blender on the R6 rig and come into the game through the project's exporter. Key them with the whole toolset:
- IK and foot locking
- worked f-curves
- NLA layers
- onion skin.

Then run the project's checks: `gold/anim/knees.py`, `leg_timing.py`, `smooth.py`, and `flowcheck.py` with the pro-clip statistics.

They are part of each kit's identity, and you plan the movesets, so their design comes to you first (question 7).

M4's puppets are posed from the recording, so they need no keyed body.

### 4.3 What code may and may not do

Code may:
- read the server's event
- pick a track, by moment, map, kit and the free space around the anchor
- place the track on its anchor
- play it on the server's clock
- hand the camera back
- switch the screen effects and sound states at the times keyed in the track.

Code may never shape a camera path: no orbit from sines, no blend between computed points. And it never makes body motion up.

The feedback already in live play (the kick, the pull-back, the lens changes) is code today. My reading of your rule is that any new curve for live play should be keyed too: for example, how the launched state's lens and streak strength rise and fall over time. It would be keyed in Blender as a short one-dimensional curve, baked, and only scaled and played by code. Whether code-made feedback curves are fine instead is question 10.

### 4.4 Screen effects, made as effects

**The grade.** A colour correction made on the player's own screen, as `Fx/CutsceneScreen.luau` already does for finishers: it is created on the client, so only that screen sees it. The look for each map's final-two light is picked from pictures.

**The wash.** A one-frame pale overlay. Every flash obeys the Flashes setting.

**The words** (FIGHT, FINAL TWO, RING OUT, the winner's name, the finisher's entry and release words). They are UI in the new fight HUD's look: the mock's Lilita One and drifting print, no kit colours. They are not textures, and they are built with the new HUD. Which words to use is question 8.

**The rush-in lines (M7c).** `Fx/ImpactFrame.luau` already draws them.

**The letterbox bars (M4).** Plain frames, no art.

**Speed streaks (M8) and the vignette (M3).** Textures. First search the VFX library and VFX Studio's whole texture set, layer by layer (your rule). If nothing fits, these are the requests:

- **Speed streaks for the launched state.**
  - Format: a 4-frame flipbook in a 2 by 2 grid, 1024 by 1024 overall (512 per frame), white on transparent so it can be tinted in the game.
  - The lines: thin streaks 2 to 6 pixels wide, of varied lengths, all pointing at the centre. None starts closer to the centre than 60 percent of the half-width, so the middle is empty. Edges fairly hard, with a soft tail at the inner end.
  - The frames: each a different scatter, so that played at 12 to 15 frames a second they flicker like wind rather than turn like a wheel.
  - Use: a full-screen overlay at 15 to 30 percent strength.

- **The vignette.**
  - Format: one frame, 512 by 512, white on transparent (tinted dark in the game).
  - The falloff: a smooth round fade from fully clear inside 55 percent of the radius to full at the corners, with no banding.
  - Use: under the ring-out state's colour drain.

**No zoom blur.** Roblox's screen effects are blur, bloom, colour correction, depth of field and sun rays; none blurs radially. So a "zoom blur" is always built from ink lines and a short lens change, with at most a very brief whole-screen blur.

### 4.5 Sound and music

**Sound effects.**
- One whole, dry, soft sound per event, never stacked layers (your rule). The events: FIGHT, FINAL TWO, going out (for the victim), the RING OUT credit (for the attacker), the last blow's release, and the winner's sound.
- Before any sound round, read `design/sound_moments.md` and agree a beat-by-beat sound plan from the moment's frames.
- Judge the pacing of a moment before fitting its sound.

**The muffled states** (M3, M4's thinning, M7a). Today the game's sounds are played by `src/shared/Sfx.luau` with Roblox's older Sound objects; each sound gets its own tone from an EqualizerSoundEffect. Muffling "everything but the cinematic" needs the sounds routed through groups, so that one filter can act on a whole group.

Roblox's current best-practices list names the Audio API (AudioPlayer, AudioEmitter, AudioListener, Wire) as the replacement for Sound, SoundGroup and SoundEffect. The vault note `07 Lighting VFX and Audio/Music and Adaptive Audio.md` describes the music side: players started together, faders for crossfades, a filter for muffling, and ducking.

Moving `Sfx.luau` onto groups is the groundwork for M3, M4, M7a and M9. Read Roblox's current guidance on the Audio API before building it.

**Music.** Question 1. Licensed sources only, per `07 Lighting VFX and Audio/Music Licensing and Audio Upload Rules for 2026.md`.

### 4.6 Timing across the network

- **M1.** The server already publishes `CountdownEnd` on its own clock, so the opening is timed backwards from it.
- **M2.** `HT_RoundState`'s `Alive` is published; the entry beat starts when it reaches 2.
- **M3.** The RingOut event carries names and a cause only. That is enough, because your own screen knows where you went out.
- **M4.** Needs the decisive hit's time, place and direction, but the server keeps only who hit last and when (`Round.Hit` is `{ by, at }`). Either that record grows, or each screen finds the hit in its own recording by the victim's sharpest change of speed. Either way, the replay starts on a server time sent with the round's end, so every screen plays it in step.
- **M5.** The `Winner` attribute, set at RoundOver.
- **M7.** As today.

---

## Part 5. What exists, and what is missing

### 5.1 What exists to build on

All of these are on `combat-study` unless a file's line says otherwise.

**Camera:**
- **`src/shared/Config/CameraTracks.luau`.** Generated. It holds the HaymakerDash track (4.32 to 4.93 s of Haymaker Rush, 60 rows a second, in anchor space), played by `Core/Ultimates`.
- **`src/shared/Core/CameraTrack.luau`.** `CameraTrack.bake` turns a source into anchor-space frames and marks a cut wherever the eye jumps more than `cutJump`.
- **`animations/camera/tracks/README.md` with `lune run lune/camera_track`.** Writes `src/shared/Config/CameraTracksEclipse.luau`, generated and empty today.
- **`src/shared/Core/Ultimates.luau`.** The finisher's timeline: keyed shots with cuts and easing, blows with freeze and slow, grades, kicks, jitter, jolts, holds, baked tracks and vanishing, plus the "one side of the action" rule.
- **`src/client/Controllers/UltimateController.luau`.** The scripted camera on the two fighters' screens only. It hides every screen but the cutscene ones, dips to black (in 0.2 s, held 0.15 s, out 0.35 s), fades the grade in over 0.12 s, and honours Screen shake off.
- **`src/server/Services/UltimateService.luau`.** The opening window and G to start; both fighters untouchable through `CombatService:CanFight`; bystanders playing on; the scripted flight past the edge credited as a ring-out.
- **`src/client/Controllers/FxController.luau`.** `CameraKick`, additive and off with Screen shake; `DashZoom`; `MoveFov`; `SetViewOffset`, which stands aside for scripted cameras; the charge shake.
- **`src/client/Controllers/LockCameraController.luau`.** The lock-on lean, which yields as soon as the player steers.
- **On `claude/cooldowns` only: `FxController:PullBack` and `CombatConfig.Camera`.**
  - The values: `SpeedFovStart` 35, `SpeedFovFull` 100, `SpeedFovMax` 16, `DashFov` 6, `Ease` 6, `HitShakeLaunch` 130, `PullBackFromLaunch` 70, `PullBackFov` 12, `PullBackSeconds` 0.45. Its comment calls it "the Boros wide shot".
  - `CombatController` calls it for the local thrower and target.
- **`src/client/Fx/CutsceneScreen.luau`.** The finisher's grade and blackout, on the two fighters' screens.
- **`src/client/Fx/ImpactFrame.luau`.** Impact cards, with ink speed lines aimed at the hit that can close in and redraw.

- **`src/shared/Core/CameraCheck.luau`.** Its header says it measures hand-keyed cameras before review. It reads one row per frame and named subjects, plus shots with names that must be seen and the side the camera must be on. An eye jump over `cutJump` counts as a cut, and motion comparisons restart there.

**Studies and tests:**
- `design/cutscene-study/` (00 to 21)
- `design/camera-training-plan.md`
- `design/references/camera-study/`
- `tests/UltimateCamera.spec.luau`, `tests/CameraTrack.spec.luau`, `tests/CameraCheck.spec.luau`.

**Rounds and spectating:**
- **`src/server/Services/RoundService.luau` with `GameConfig.Round`.** `MinPlayers` 2, `MaxPlayers` 25, `IntermissionSeconds` 15, `StartingSeconds` 4, `RoundOverSeconds` 6, `CreditSeconds` 4, `BotFill` 25.
- **The `HT_RoundState` folder.** Its attributes: `Phase`, `Round`, `Alive`, `Total`, `CountdownEnd`, `ShrinkActive`, `ShrinkSeq`, `Winner`. Inside it, the RingOut event (victim, attacker or none, cause), plus the `HT_Eliminated` player attribute.
- **`src/shared/Core/Spectate.luau` and `tests/Spectate.spec.luau`.** The spectate rules.

**Sound:**
- **`src/shared/Config/SoundBank.luau`.** Creator Store sounds used by id; licensed partners ProSoundEffects and APMOfficial; nothing uploaded.
- **`src/shared/Sfx.luau`.** Plays sounds with the older Sound objects and a per-sound EqualizerSoundEffect.
- **`src/shared/Config/CastleSounds.luau`.** Its comment still records the 2026-12-05 ruling of no music on a map. Your 2026-12-11 answer replaced that ruling, so the comment needs updating.
- **`design/sound_moments.md`.** The map of the game's sounds. Ring-outs are silent; round-flow sounds and voice lines are not wired; Haymaker Rush has its bed, its silence and the haymaker.

**Settings:** `src/client/Controllers/MenuController.luau`, with `roster`, `shake`, `flash` and `effects`.

**Maps in Blender:** `design/maps/out/gnomon`, `kitestead` and `saltcrest` (on both branches).

### 5.2 Where the brief's assumptions differ from the project

- There is no `CameraController.luau` on any branch. The camera code is spread across the files above.
- The pull-back lives only on `claude/cooldowns`; it is not on combat-study yet.
- `design/sound_moments.md` is on combat-study only, not on main.
- The old HUD (`HudController`, `SpectateController`, the countdown callouts, the FINAL TWO strip, the ring-out feed, the SPECTATING chip) was removed on combat-study by d15d6ed. It survives only on older branches. The new HUD is being rebuilt from the mock.

### 5.3 What is missing

1. **A player for keyed moments outside finishers.** Something that takes a track, an anchor and a server time and plays it on any screen. Today only `Core/Ultimates` plays tracks, and only inside a finisher.
2. **A marker per map** for the arena shot, and the arena's shape in Blender for maps that have no Blender file.
3. **A ready move and a victory move per kit.**
4. **A winner hold during RoundOver**, and a longer RoundOver if you agree (question 6).
5. **For the last blow:**
   - a record of the decisive hit's time, place and direction
   - the pose recorder
   - the puppets
   - the replay clock in the track format.
6. **Sound groups** for the muffled states, and a ring-out sound, which is silent today.
7. **A Cinematics setting.**
8. **The new HUD's round pieces:** the countdown, FINAL TWO, the ring-out feed, spectating, the winner's strip.
9. **A rebuilt spectate view.**
10. **Music.** Allowed now (2026-12-11), but there is no music player, no track chosen and no Music volume control yet.
11. **The streak and vignette textures**, if the library has none.

---
## Part 6. Questions for you, and my own suggestions

Each question stands on its own, with my suggestion first. Where your answer conflicts with something you said earlier, your latest answer wins, and I'll say which reading I took.

**Questions 2 to 12, answered 2026-12-11:** "ok for the questions just go with your picks". So each answer below is my suggestion. Where a question had none, I've written my pick here:
- **2. The opening:** keyed, inside today's 4 s, built on one map first. Starting grows only if it feels rushed at real speed.
- **3. The final two:** no hold. Light, a word and a sound for the two fighters, and a 2 s two-shot for spectators.
- **4. Your ring-out:** the camera stays behind at the arena for about 1.2 s, then hands you to spectating. A ring-out sound is added either way.
- **5. The last blow:** the replay is the target. The light version is built first, since it is also the replay's last shot.
- **6. RoundOver's length:** raised to about 8 s. Beats are not cut to fit.
- **7. Ready moves and victory moves:** I design one of each per kit, from the kit's own martial art and its R6 references. My reading of "go with your picks": this answer hands these moves to me, so they go in the game rather than staying practice. Each one still comes to you to judge, like any piece.
- **8. The words:** English, in the new fight HUD's look with no kit colours: FIGHT, FINAL TWO, RING OUT, and the winner's name with WINS. No words for finishers: the finisher already has its own screen work, and a word would cover it.
- **9. Colour:** three states only. The final two gets a warm light picked per map from pictures, the ring-out drains toward grey, and the finisher stays as it is today. No blue tint anywhere. No stagger warning at the screen's edges: the HUD already shows stagger, and edges that pulse in a busy fight read as noise.
- **10. Keyed feedback curves:** keyed in Blender and baked, as the cutscene rule says. Code only plays them back and scales them, for example by hit power.
- **11. The HUD during the cinematics:** on for the opening, off for the last blow (letterbox bars only), and only the name strip for the winner's moment.
- **12. A Cinematics setting:** yes, with a Music volume control beside it.

**1. Music in the fight.**

**Answered 2026-12-11:** "honestly i dont mind music on maps, i think its typical for fighting games. just go with your call". The latest answer wins over the 2026-12-05 ruling. My call is in M9: a fight theme per map, a shared duel track for the final two, a winner's sting and a calm lobby track. The round's state decides what the music does, and it never restarts on a cut.

**2. The opening.**

May the Starting phase become a keyed cinematic: the arena, your own fighter, then the return into your play view (M1)? And should it fit in today's 4 s, or should Starting grow to 5 or 6 s?

My suggestion: build it inside 4 s on one map, and lengthen it only if it feels rushed at real speed.

**3. The final two.**

Which version (M2)?
- The no-hold version: light, a word and a sound for the two fighters, and a 2 s two-shot for spectators.
- A mutual standoff hold: both frozen and untouchable for about 2.5 s while a short standoff plays.

My suggestion: no hold. The hold stops the round at its climax, and either it skips unpredictably or it saves someone who was about to go out.

**4. Your ring-out.**

When you are rung out, should your camera stay behind at the arena for about 1.2 s, looking back at the ring, then hand you to spectating the one who knocked you out (M3)?

My suggestion: yes. And a ring-out sound either way: today a ring-out makes no sound at all.

**5. The last blow.**

Which version (M4)?
- The replay: puppets, slow motion, a keyed camera and a keyed replay clock, about 3.3 s, shown to everyone.
- The light version: a 1.5 s keyed shot of the live fall.

My suggestion: the replay as the target. The light version's shot is also the replay's last shot, so building it first loses nothing.

**6. RoundOver's length.**

The last blow plus the winner's moment come to about 6.8 s, more than today's 6 s RoundOver. Should RoundOver grow to about 8 s, or the moments shrink?

My suggestion: raise RoundOver. That follows your rule for ultimates, never to cut beats to fit a length.

**7. Ready moves and victory moves.**

Each kit would get a short ready move (about 1.3 s, for M1) and a victory move (about 3 s, for M5), keyed in Blender. You plan the movesets, so how should these be designed?
- You give each kit's idea.
- I propose one per kit from its martial art, for your review.

Until you choose, any move I make for these is practice and stays out of the game.

**8. The words.**

MGR's kanji belong to MGR. I propose our own words, in the new fight HUD's look with no kit colours. Which words, and in which language? Candidates:
- FIGHT
- FINAL TWO
- RING OUT
- the winner's name
- an entry word and a release word for finishers, or no words at all for finishers.

**9. Colour.**

MGR tints its states blue; Haymaker Rush's grade is warm gold, and your taste has been full colour. Which states may change the colour?
- the final two's light: warm, chosen per map from pictures
- the ring-out drain: toward grey
- the finisher: as today
- any others?

And the optional warning at the screen's edges when your stagger is high (M8d): yes or no?

**10. Keyed feedback curves.**

New curves for live play, such as how the launched state's lens and streaks rise and fall: should they be keyed in Blender and baked, as I read your rule, or is code-made feedback fine for those?

**11. The HUD during the cinematics.**

MGR keeps its HUD on during in-play cuts; our finisher hides it.

My suggestion:
- On for the opening, because the countdown belongs to it.
- Off for the last blow, with letterbox bars and nothing else.
- Minimal for the winner's moment: just the strip with the name.

**12. A Cinematics setting.**

Should there be a Cinematics on/off setting beside Screen shake, Flashes and Effects? With it off you would see today's views and nothing else would change: no timing, no invulnerability, no combo window.

My suggestion: yes. And now that maps have music, add a Music volume control beside it, separate from the sound effects.

### My suggestions beyond the questions

**Build order.** Your rule for a new kind of thing is to show one complete example first, with camera, screen and sound together. I suggest this order:
1. **The round's ending, on one map:** the last blow in its light version, plus the winner's moment with a stand-in pose until the victory moves are planned. Every player sees it every round. It happens after the fight, so it carries no fairness risk. It uses the camera pipeline that already exists. And it is MGR's clearest lesson (P10).
2. **The opening**, on the same map.
3. **The replay version** of the last blow.
4. **Then, one at a time:** the ring-out camera, the final two, the spectators' views, and the finisher's additions.
5. **Music** (M9). It can be picked meanwhile, because it needs no camera work, but it plays only once the sound groups are in.

**Camera first.** In every moment, the shots are settled from stills on a ladder before any body or effect is made, as you ruled for cutscenes. Every finished moment is compared side by side with its one reference before you see it.

**Coordinate with the HUD rebuild.** The countdown, the strips and the ring-out feed are the new HUD's. These moments should be planned with whoever is rebuilding it, so the words and the camera land as one design.

**The sound groundwork pays off twice.** Moving `Sfx.luau` onto sound groups is needed for the muffled states here. It would also let any future map ambience or menu sound be mixed as a group. It is worth doing once, early, and it needs no Studio window until it is tested.

---

## Part 7. The build route, step by step, with Studio marked

Steps 1 to 6 and 8 need no Studio. Step 7 is the only Studio step, and it is done in one short visit per slice: the window opened through your helper and closed straight after. Nothing here starts until you agree the plan.

1. **Reference sheets (no Studio).** Cut the chosen reference moment from the existing downloads into contact sheets at 10 frames a second or more. Write down what each shot does: its kind, size, height, side, lens, length and what moves in it.
2. **Shot list (no Studio).** Each of our shots, with its kind of moment, size, height, side, lens and length, taking this plan's starting values.
3. **A ladder of stills (no Studio).** Blender renders of stand-ins in the map, one ladder per open choice: size, height, angle, lens, tilt. You pick, as on 2026-12-05, and the picks are starting values, not limits.
4. **Key the camera (no Studio).** In Blender, on the picks.
   - Read the keyed camera back and measure it with `Core/CameraCheck.luau`, which exists for exactly this: the subject in frame on every frame, no jolt or dead stop inside a shot, the camera on the side the shot list says (the checklist's camera lines).
   - Render a real-speed preview with stand-ins and put it beside the reference sheets.
5. **Bake and check (no Studio).**
   - Export the track and run `lune run lune/camera_track -- --check`.
   - Write tests for the track, and plain-Luau tests for the moment's rules: who sees it, when it starts, when the camera is handed back.
6. **Code (no Studio, only once the plan is agreed).**
   - The server's event and clock. On the client: pick, anchor, play, hand back.
   - The project's code gate: Rojo build, tests, lint, format.
7. **Film (Studio, one visit).**
   - Film the moment at real speed from the game camera, with a second test player or bots: with Cinematics on and off, and with Screen shake and Flashes off.
   - Check the hand-back into the real follow camera frame by frame.
   - Close the window.
8. **Review (no Studio).**
   - Put the film beside the reference sheets, run the quick checks, and send it to you as it is.
   - No reviewer agent (your 2026-12-11 rule: quick checks for big, obvious problems only; you judge the piece).
   - You decide fix or restart.

Sound comes after the pacing is judged:
- a beat-by-beat sound plan from the frames
- one whole sound per event
- filmed in the next slice's Studio visit rather than a visit of its own.

The acceptance check for each moment is under the moment in part 3 (M1 to M8). They share three tests:
- Judge at real speed from the game camera, never from slowed takes.
- Put it beside its one reference, and list what the reference does that ours doesn't.
- With the Cinematics setting off, nothing about the fight may differ, only the view.

---

## Part 8. What I could not check

- **The sound.** I did not listen to either video. Every sound fact is a measurement (spectrograms, loudness), and I could not find when the vocals come in: the ear tool scores speech as singing, so its singing-versus-instrumental scores are not usable on footage with dialogue.
- **Timings.** They come from frames sampled at 4 to 10 a second on the dense sheets (good to about 0.1 s), or one per cut on the storyboards (about 0.25 s).
- **What some of MGR's on-screen signs mean.** For example the red cross glint: that is my reading of the footage.
- **The other games.** Everything from them comes from written sources. Nothing was watched; the helper confirmed the video ids only.
- **The running game.** I did not run it or open Studio. Still unverified:
  - whether the return shot hands back into the follow camera without a jump
  - what a rung-out fighter sees today between falling and the lobby
  - whether the winner keeps control during RoundOver
  - how the half-second wait before a ring-out is settled feels on the victim's screen.
- **The live place.** I read the code on `combat-study` and `claude/cooldowns` with git. The place can be ahead of Git (your note), so what is in the live place may differ.
- **Music stems.** Whether Roblox's licensed library offers stems.
- **The replay's cost.** How it performs in a full 25-player round. Recording only the last two or three bodies keeps it small, but it is untested.
- **The new HUD.** I don't know its plan, so the words and strips in this plan are placeholders for whatever the new HUD's design says.

---

## Sources

**Your references:**
- `5Gu8vvd0dzo`: "MGRR - Final Boss Fight VS Armstrong" (8:27; its description places it in File R-07)
- `ZJlb9KulMBk`: "Metal Gear Rising Revengeance - Jetstream Sam Boss Fight [4K 60FPS]" (10:02; chapters at 0:00, 1:11, 2:18, 3:38).

**References I found (not approved).** The video ids are in 3.6. The written sources the helper used:
- ssbwiki.com/Special_Zoom, /Slow_motion, /Stamina_Mode
- guiltygear.com/ggst/en/battle/systems/
- dustloop.com/w/GGST/Damage and /Mechanics
- dragonballfighterz.fandom.com/wiki/Dramatic_Finish and /Cell_Games_Arena
- screenrant.com (DBFZ dramatic finishers)
- the-strongest-battlegrounds.fandom.com/wiki/Blade_Master and /The_Strongest_Hero
- heroes-battlegrounds.fandom.com/wiki/Ultimate_Mode, /Update_Log, /Human_Architect
- jujutsu-shenanigans.fandom.com/wiki/Honored_One
- devforum.roblox.com/t/is-there-any-cutscene-maker-for-battlegrounds-games/2910541
- nme.com (the MGR composer interview, 2022)
- gamesbeat.com (the MGR sound interview, 2013)
- vg247.com (the MGR retrospective)
- en.wikipedia.org/wiki/Music_of_Metal_Gear_Rising:_Revengeance
- metalgear.fandom.com/wiki/The_Only_Thing_I_Know_for_Real and /Steven_Armstrong
- mariowiki.com/Timer_Warning, /Music_Park, /Tetris_99
- splatoonwiki.org/wiki/Now_or_Never! and /Splat_(occurrence)
- ghostoftsushima.fandom.com/wiki/Standoff.

**Vault notes and project files:** as listed in "How this was studied" and part 5.

## Build status (updated 2026-12-11)

Everything below is on `combat-study`. The cameras are keyed in `animations/camera/round_end_camera.py` (Blender, headless) and baked into `Config/CameraTracksEclipse` by `lune run lune/camera_track`. `CinematicController` plays them; `Config/RoundEndCinematic` holds every time, level and id; `Core/RoundCinema` holds the anchor rules (spec in `tests/RoundCinema.spec.luau`).

- **M4 light + M5, the round's end: built and filmed** (merges 61ff5c9 and 32709a0). The last blow is over the winner's shoulder toward where the last fighter went out, not the falling body: at Roblox gravity the body left the frame in under half a second. Then three winner shots, letterbox, "<NAME> WINS", the music drops out in 0.4 s, and the sting is "Herald of Freedom (Sting 1)" (id 95493370982599). The winner is held still, and RoundOver is 8 s. Filmed in a throwaway build (grey test floor, no loser); the sound wasn't heard.
- **M3, your ring-out: built, not filmed** (merge 665e752). The RingOut event gains, after its three fields, the victim's and knocker's user ids, where the victim crossed, and where the knocker stood. On the victim's screen the camera stays behind on the keyed `RingOutStay` (1.2 s), anchored at the arena's edge, looking back up into the ring. Meanwhile the colour drains to half and every sound gets an EqualizerSoundEffect (high -24 dB, mid -8 dB). The knocker gets a RING OUT word for 0.6 s. The existing `ring_out` call is the sound. There is no vignette yet: none is in the VFX library.
- **M2, the final two: built, not filmed.** It fires when `Alive` drops to 2 during Fighting. Every screen gets:
  - FINAL TWO for 0.9 s
  - a one-frame white wash at 13 % (only with Flashes on)
  - the `last_2` call, which was unused since the old HUD went
  - a warm grade (a default; each map's look still to be picked from pictures)
  - the duel track "Center Of Terror" (id 1848089497, volume 0.16, looped over 94.7 s), crossfaded in over 1.5 s.

  Spectators also get a 2 s keyed two-shot: `FinalTwoNear` up to 18 studs apart, `FinalTwoFar` up to 40, and none beyond that. There is no standoff hold (question 2).
- **Not yet in the place:** the last slice could not be guard-checked because the game place was closed; it reaches the place on the next sync.
- **Still to build:**
  - M1, the opening: per-map arena shots, plus one ready move per kit, which is animation work.
  - M7 (a) muffle and (b) words on the finisher, in `UltimateController`, which another session works in.
  - M8 (a) the launched state: the streak overlay needs a texture from the library.
  - M9's duck under big hits.
  - The Music volume control, which needs the new HUD's settings screen.
- **Slice 3 (2026-12-11, combat-study 74897dc):**
  - The music dips 3.5 dB when your own fighter is launched. The duck is an equalizer on the music, so MapSounds' fades are untouched. "Launched" means airborne and moving flat out at `AirRecovery.LaunchMinSpeed` (15) or more.
  - The finisher muffles the world (M7a) on the two fighters' screens: sounds in the world and the music go dull, and the finisher's own flat sounds stay clear. Everything comes back on the release frame.
  - M7b, the finisher words, is dropped by question 7.
- **Still to build after slice 3:**
  - M1, the opening: a keyed arena shot per map, which needs each map's geometry in Blender, and one ready move per kit.
  - M8a's streaks: REBUILT 2026-12-11 as individual needles (VFX Studio no. 1921, id 11192614305, squeezed to 0.45 of its width so it reads sharp; no. 1753 "line" was two cones tip to tip and showed a gap mid-streak), each born at a random angle in the screen's outer band, shooting outward and fading in about 0.2 s, 18-55 a second by speed, behind the Effects setting; the first version, one ring texture (no. 758), looked cheap to the owner. "Launched" (streaks and the music dip) is now a knockback of 15 studs/s or more while the body still moves that fast: knockback here is an upright floor slide, so the first version, which waited for the body to be airborne, never fired.
  - The winner's sting is now "Through the Roof (sting)" (1840076509, 1.8 s); the owner found the brass fanfare too long and dramatic.
  - M8a's wind loop.
  - The Music volume control, which needs the new HUD's settings screen.
