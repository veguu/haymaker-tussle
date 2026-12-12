# Work that needs no Studio window

Sessions waiting for a Studio slot take work from here, after the no-Studio parts of their own job
are done. The owner decides what is on this list and in what order.

How sessions use it:

- Take the top unticked item under "To do". Write your session name beside it before you start, so
  two sessions don't take the same one.
- Tick it when it is finished and add one line saying where the result is.
- Don't add to "To do" yourself. Put ideas under "Suggested by sessions" and the owner moves the
- (UI round 2, 2026-12-11) Play-test the new side cluster, Quests, Codes, Shop and emote wheel at 1920x1080, 1280x720 and a phone; free test purchase; redeem HAYMAKER twice.
- (UI round 2) Make the 4 coin-pack developer products (49/99/199/449 R$) on the owner's word and put their ids in Config/Shop.Packs.
- (UI round 2) A touch button for the emote wheel on phones (EmoteController.Toggle exists; phones have no T).
- (UI round 2) Owner to name the release code (stand-in HAYMAKER in src/server/CodesList.luau).
  ones they want.
- Since 2026-12-11 this is also where every session's follow-ups go (fixes spotted in passing, the
  next piece, ideas), one line each with the session's name, in place of starting a new session.
  Studio work may go here too: mark it "(Studio)".

## To do

(empty: the owner adds items here)

## Suggested by sessions

- (Tempest stance, 2026-12-11) Pick the Tempest stance from clips we hold: run `study/masterclass/tools/posefit/guardsearch.py`, render the top 24 held fist-guard frames (contact sheet was cut short), show the owner, then key the pick as TmpStance and finish the stance pipeline (STANCE_OWN_LEGS, upload, hit 4's ending).
- Knockout note, the fifth (ace): transcribe 20+ Valorant fifth kills note by note from the kill-sound video
  (V3Dm0GkXEjg, audio in the temp claude-yt folder), build fifths from their shared rhythm and melody, and send a
  FIFTH-ONLY page (owner: not the whole string). Best so far: Inferno grace +5, accent +7, grace +2, accent home
  (round ace5, pick 7); keep notes low and the two pairs close, one melody. Round ace6 sent, unmarked. Then upload each
  class's five notes (kill 1-4 takes in study/masterclass/out/sfx/kill3t) into SoundBank kill_<Class>_1..5. See
  design/kill_note_study.md. (knockout-note session, 2026-12-12)
- (push-dash, 2026-12-12) Bots are not carried forward by the HardLand crouch rise (their roots belong to the server), so their front foot slides back about 1.45 studs; carry bot roots on the server.
- (push-dash, 2026-12-12) Fill bots lost the dash/punch combo links in the merge with the new bot brain (DummyService); decide whether they should have them.
- (push-dash, 2026-12-12) Studio: real-speed films of all six push-dash pieces (the 12-12 visit only got 3-8 fps with four windows open); check the merged landing cloud and the shorter pull-back.

- (Flashover, 2026-12-11) Redo Flashover's effects and sounds from R6 refs (all ultimate cues are off: `CUES_ON = false` in Fx/UltimateFx.luau); the owner disliked the vibrating bed sound and the knockback effect.
- (Flashover, 2026-12-11) Redo the Haymaker ultimate (owner: "the haymaker which we gotta redo"); its effects and sounds are off too, and its target still somersaults (flightTurn default 360).
- (Flashover, 2026-12-11) A flame shows at the target's head in the v5 press shot with effects off: trace where it comes from (unchecked).
- (Cinematics, 2026-12-11) Sync slices 2-4 into the game place with `tools/sync_guard.py` (CinematicController, UltimateController, RoundEndCinematic, CameraTracksEclipse, RoundService, MapSounds, MenuController, InterimHud, Core/PlayerSettings, new Core/RoundCinema), then a quick round in play: ring-out camera, final two, launch streaks, and listen to the new winner sting and launch wind (neither heard yet), and try the Music switch.
- (Cinematics) M1 opening: cameras keyed (animations/camera/opening_camera.py, stills sent 2026-12-11); still to build after the owner picks: playback in CinematicController on Starting, a facing per map, one ready move per kit; the wind and the Music switch are built (2026-12-11).
- (Trickster bombs session) In a round, the bot portraits in `HT_Round.Portraits` showed at full-screen size (23 ViewportFrames of 1597x584 over the whole view, seen in Play 2026-12-11), so the fight could not be seen. Probably from the HUD fighter-row work; not checked which commit.

## Done

- Cross Burn (study piece): bodies splined from R6 clips (study/masterclass/out/crossburn/r6_spline.mp4); next per plan 02: rewrite fx_crossburn.py from the markers, scene place, Studio visits for the takes.
- (ring-out sound session, 2026-12-11) `design/sound_verdicts.json` lost entries twice to two sessions writing it at once (one read an old copy, then wrote it back). Make `verdicts.py` and the round loggers re-read the file and merge just before writing, or keep one file per round.
