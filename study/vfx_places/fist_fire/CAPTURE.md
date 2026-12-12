# Flashover's burning fist: what to film in the Studio visit

Plan: `design/kits/plans_v2/flashover_fist_fire_plan.md` (agreed 2026-12-11), build step 5. This list is step 4.
Board: `fist_fire.rbxl` in this folder, built by `lune run lune/fist_fire_board` (it is git-ignored, like every .rbxl:
rebuild it rather than look for it in a commit). Read first, as always before a capture: vault `56 Field Notes/Test
Places Built From Files - Streaming, Camera and Capture Traps.md`.

## Before the visit (no Studio)

1. Fetch Roblox's preview pictures of the artist's two fire textures (the owner said yes, plan section 14 answer 5):
   Fire9 `16845480590` and "Upwards flame pillar" `70418763522849`. If one is plainly not a single upright flame, its
   stand is still filmed (it is cheap) but expect to drop it. Note which way "Upwards flame pillar" is drawn: the board
   turns it 90 degrees (stand C) because the artist plays it on a VelocityParallel particle at Rotation 90. If the
   picture shows the flame drawn upright already, rebuild the board with stand C's `rot` set back to `{ -8, 8 }`.
2. Rebuild the board and check it: `lune run lune/fist_fire_board`, then
   `lune run lune/curve_check -- study/vfx_places/fist_fire/fist_fire.rbxl` (must say 0 bad).
3. Studio beta: File > Beta Features > "Particle Emitter Detail & Warp Effects" must be on, or stands G, H and I burn
   exactly like B. The runner prints one line per beta setting: `set` or `FAILED`.
4. Have this list, the ffmpeg commands below and the window helper command ready, so the window is open as short as
   possible: `powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\tools\studio.ps1" open -Session
   <session name> -Place <full path to fist_fire.rbxl>`.

## The board (Studio, part 1)

**What is on it.** Nine R6 dummies 24 studs apart along X, each with its right fist raised out to the side, 30 degrees
above level, so the flame is judged against a real hand and a real head. A pale floor and ClockTime 14 (a bright day,
the hard background for fire). The SpawnLocation is 34 studs in front of the row, away from every stand.

| Stand | What burns |
|---|---|
| A | today's fire, the control: `flames(2, 60)` loose + `flames(1.1, 40)` tied to the hand, "constant flame" |
| B | the new four-layer fire, body on Fire9 (the plan's first choice, and what the game code uses now) |
| C | the same, body on "Upwards flame pillar" (turned 90, see above) |
| D | the same, body on FlameTongue (faded out by 68 per cent of life: 11 drawn frames in 16 cells) |
| E | the same, body on flame_solid_white_8x8_58f (faded out by 90 per cent: 58 frames in 64 cells) |
| F | the same construction on today's "constant flame": does the construction alone fix the blob? |
| G | the picked body + warp, BaseWarpStrength 2 |
| H | the picked body + warp, BaseWarpStrength 3 |
| I | the picked body + alpha erosion on the body and tongues (0 until half its life, then to 1), on top of the fade |

G, H and I use the body named when the board is built (`lune run lune/fist_fire_board -- D` for FlameTongue, and so on;
default B). So film A to F first, pick, rebuild the board with the pick if it is not B, reopen, film G to I.

**Camera.** A LocalScript sets the camera every frame at `Enum.RenderPriority.Last` (a capture resets it otherwise):
Scriptable, a 30-degree lens like Flashover's first shot, square on from 9 studs, aimed just above the fist so the whole
flame, the hand and the dummy's head are in frame. It follows the workspace attribute `Focus` (the stand's letter),
which the runner sets.

**Timing.** Every emitter runs at TimeScale 0.1: we film slowed ten times and re-time. The runner burns one stand at a
time, in the order A to I, for 8 s of wall time each (0.8 s of fire time), with 0.5 s between stands; the tongues and
scraps start 1.2 s of wall time after the rest (FlashoverFx's 0.12 s catch, slowed). So each stand is about 8.5 s of
wall time and the whole round about 77 s. The console prints `[fist_fire] burning <label>` as each stand starts: keep
the console text, it is how the stands are told apart in the film.

**Takes.** A recording stops at 30 s, and starting the next one deletes the last: **copy each file somewhere safe
before starting the next**, and run one capture at a time. Start each take just before the stand it begins with is
announced, then let it run:

1. Take 1: A, B, C (about 26 s).
2. Take 2: D, E, F (about 26 s).
3. Pick the body by eye (Claude picks; if two are close, the owner gets the pair). If it is not B, close the board,
   rebuild with `-- <letter>`, reopen.
4. Take 3: G, H, I (about 26 s).

**Frame check, before cutting anything.** Count the frames of each take (`ffprobe -v error -count_frames -select_streams
v:0 -show_entries stream=nb_read_frames -of csv=p=0 take.mp4`, or the recording's `pts.json`). The new images per
second of FIRE time are frames / duration x 10. It must be at least 45; under that the take is a slideshow. Retake with
Studio in front and nothing else heavy running (a covered or background window draws 7 to 15 frames a second).

**Re-timing.** `ffmpeg -i take.mp4 -map 0:v:0 -vf "setpts=0.1*PTS" -r 30 take_REALSPEED.mp4` (the `-map 0:v:0` is
needed: the mp4 carries a thumbnail as a second video stream). Then a sheet with one frame every 0.1 s of fire time
per stand, cut by the console order.

Close the board as soon as the takes are copied.

## The real Flashover takes (Studio, part 2)

Before opening the game place: check the build stamp (the place can be ahead of Git), and that Rojo serves the
OneDrive folder (stop the Dev clone's Rojo first). If the picked body is not Fire9, change `FIST_BODY_TEX` in
`src/client/Fx/FlashoverFx.luau` first (and add the texture to `VfxLibrary` if it is not there: E is not).

**How.** Freeze the bots (`HT_BotsFrozen`) so a round can't start under the test. Wear the Inferno kit (the developer's
kit setting; the server must hold the kit too, or the WRONG ultimate plays). Play the ultimate on this screen alone
through the Studio replay, from an `execute_luau` that returns at once:
`ReplicatedStorage.HT_UltReplay:Invoke(<target dummy model>, 0.1, nil, "Inferno")` (Scale 0.1 = ten times slow). The
replay drives the game camera itself. The fist's four emitters take `TimeScale = 1 / slowness`, so they slow with the
replay; check in the first second of the take that the flame moves slowly. **The rest of Flashover's particles (the
hit, the chest glow and embers, the throw) do NOT slow with the replay**, so in a slowed take they run ten times too
fast: judge only the fist (0.00 to about 1.1 s of cutscene time) from slowed takes, and "the rest is as in the
baseline" from one real-speed take (Scale 1).

Cutscene 0.00 to 1.07 s is 10.7 s of wall time at Scale 0.1; start the capture first, then fire the replay, and
stop by 30 s.

1. **Published, take 1 and take 2**: `FIST_BETA = false` (as committed). Two takes at Scale 0.1, frame check (frames /
   duration x 10 >= 45), copy each before the next.
2. **One real-speed take** at Scale 1 for the whole ultimate, to compare the rest of Flashover with
   `design/kits/out/flashover/Flashover - as it is now (baseline).mp4`. Its frame rate will be low; it is for the
   other effects, not for the fire's motion.
3. **Beta, take 1 and take 2**: set `FIST_BETA = true` in `src/client/Fx/FlashoverFx.luau` (warp at `FIST_WARP`, 2;
   use 3 if stand H won on the board), let Rojo sync, film the same two slowed takes, then **set it back to false**.
   It must read `false` in `git diff` before any commit.

Save and close the window as soon as the takes are copied.

## What to look at afterwards (no Studio)

Plan section 10, on the re-timed real-speed films and a sheet with one frame every 0.1 s beside Benimaru's lit hand
(`Ux5899n3pek` 1:56.2 to 1:57.4): taller than wide and leaning at 0.12 to 0.30, never a ball; pale gold only at the
knuckles, orange body, red crown and edge, no white middle; at least one tongue tearing and several red scraps by 0.52;
growing out of the hand at 0.00 to 0.12; one continuous short streak behind the fist on the dash (0.30 to 0.52), not a
row of candles and not a long smear; from 0.52 a low lick at the wrist, no tall flame through the victim; all of it out
at the boom (1.07). Then the reviewer agent, one piece, with the films, the reference sheet and the plan.
