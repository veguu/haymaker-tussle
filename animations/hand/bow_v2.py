"""Archer (Sniper) v2: every bow clip, remade in kit_clip.py's bow mode (blueprint design/kits/archer_blueprint_v2.md,
2026-12-02, under the owner's delegation). Replaces bow_shots.py, bow_moves.py and bow_guard.py.

The bow is welded to the LEFT arm (it goes where the arm points, its cant is the arm's roll); the drawing hand is
solved onto the string's nock (kit_clip BOW). `pull` follows Core/BowDraw exactly: 0 until the clip's nock frame, a
smoothstep to 1 at its drawn frame; the arrow leaves on the next frame (the strike). Each clip's nock, drawn, renock
and away frames are what Config/KitWeapons Bow.Clips must say (printed by this script as seconds).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_v2.py -- block|check|sheet [Clip]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402

FEET = dict(l_foot=(-0.7, 0, 1.15, -12), l_knee=(0, 0.15, 0.5), r_foot=(0.85, 0, -1.0, 40), r_knee=(0.05, 0, -0.1))
SHIFT = dict(turn=-1, lean=-1, bank=-1, hips=-1, head=1)  # the body leads by a frame, the head follows
UNSHIFTED = {"NOCK", "DRAWN", "LOOSE", "RENOCK", "HELD"}


def channels(beats, pull=None):
    """Key lists per channel from [(frame, pose, ease, name)]. Only the body and the head are staggered; the bow
    hand, its roll and the string never are. `pull`, when given, is a function of the frame (BowDraw's curve)."""
    names = sorted({key for _, pose, _, _ in beats for key in pose} - {"pull"})
    frames = [beat[0] for beat in beats]
    out = {}
    for name in names:
        keys = []
        for index, (frame, pose, how, label) in enumerate(beats):
            at = frame
            if 0 < index < len(beats) - 1 and label not in UNSHIFTED:
                moved = frame + SHIFT.get(name, 0)
                if frames[index - 1] < moved < frames[index + 1]:
                    at = moved
            keys.append((at, pose.get(name, kit_clip.DEFAULTS.get(name)), how))
        keys.sort(key=lambda key: key[0])
        out[name] = keys
    if pull is not None:
        out["pull"] = pull
    return out


def bow_pull(nock, drawn, renock=None):
    """Core/BowDraw's pull share, by frame: 0 before the nock frame, smoothstep to 1 at the drawn frame; after the
    release the hand is off the string (r_on 0) until the re-nock, where the next arrow sits at rest (0)."""
    def share(frame):
        if frame <= nock:
            return 0.0
        if frame <= drawn:
            s = (frame - nock) / (drawn - nock)
            return s * s * (3 - 2 * s)
        return 0.0 if renock is not None and frame >= renock else 1.0
    return share


# THE STANCE: half side-on, the bow arm forward near level so the welded bow stands nearly upright (the stave is square
# to the arm: it leans as far as the arm points below level), rolled so the upper tip leans out past the head's outline
# from behind (the brief's "slightly diagonal ... upper tip outside the head silhouette"); the drawing hand loose by
# the right hip. A slow breath. Built 2026-12-02: stave 19 degrees from upright, facing ahead.
GUARD = dict(FEET, turn=-25, lean=4, hips=(0, -0.25, 0), l_hand=(-1.55, 3.0, 1.6), bow_roll=-22, r_on=0.0,
             r_hand=(0.6, 2.2, 0.55), head=(2, 0))
GUARD_BREATH = dict(GUARD, lean=5.2, hips=(0, -0.3, 0), l_hand=(-1.55, 2.96, 1.62), r_hand=(0.6, 2.17, 0.57))

# THE BLOCK (F held): "F turns the bow crosswise and tucks the drawing elbow". The bow arm straight ahead at chest
# height, rolled a quarter turn so the stave lies flat across in front of the chest (a bar, like the Samurai's block);
# the drawing arm tucked across, its fist under the chin behind the bow, each arm on its own side. Squared up more
# than the stance, sunk, chin tucked; a slow breath.
BLOCK = dict(FEET, turn=-10, lean=6, hips=(0, -0.32, -0.05), l_hand=(-0.45, 3.75, 1.7), bow_roll=88, r_on=0.0,
             r_hand=(0.4, 3.6, 0.7), r_from=(0, -0.15, 0.1), head=(7, 0), head_off=(0, -0.04, 0.08))
BLOCK_BREATH = dict(BLOCK, lean=7.2, hips=(0, -0.37, -0.07), l_hand=(-0.45, 3.71, 1.68), r_hand=(0.4, 3.55, 0.68))
# THE BLOCK ROCK (a blocked hit; design/kits/block_rock_blueprint_v1.md): the crosswise bow knocked back toward the
# chest and up, tipping a few degrees, the tucked fist going back with it; the shoulders rock back, the head ducks; a
# give, a small rebound past the block, settled by frame 20. The bow arm's start slides back with the push (the shoulder
# is driven back), so the arm does not fold into it.
ROCK_IMPACT = dict(BLOCK, turn=-13, lean=0, hips=(0, -0.38, -0.12), l_from=(0, 0.05, -0.3), l_hand=(-0.45, 3.88, 1.32),
                   bow_roll=80, r_hand=(0.4, 3.72, 0.4), head=(12, 0))
ROCK_GIVE = dict(ROCK_IMPACT, lean=-1, hips=(0, -0.39, -0.14), l_from=(0, 0.05, -0.38), l_hand=(-0.45, 3.9, 1.22),
                 bow_roll=78, r_hand=(0.4, 3.74, 0.32))
ROCK_REBOUND = dict(BLOCK, turn=-9, lean=8, hips=(0, -0.33, -0.03), l_hand=(-0.45, 3.72, 1.82), bow_roll=90,
                    r_hand=(0.4, 3.57, 0.78))

# THE CHAIN. Every quick shot ends RE-NOCKED: the bow drawn in close in front of the chest, the next arrow on the
# string at rest under the drawing hand (the brief: "Wrap quick re-nocks into the preceding recovery so fingers never
# appear to fire an empty string"); the next shot draws from there. Full draw is one level line at shoulder height,
# the arrow on the body's line straight ahead (it flies level from here, into the target's chest).
FULL = dict(FEET, turn=-52, lean=0, bank=-2, hips=(0, -0.25, -0.05), l_hand=(-0.6, 3.38, 2.45), bow_roll=0, r_on=1.0,
            head=(-2, 0))
# the release (the shot's contact): the freed hand flicks back and up past the right ear, the shoulders recoil and the
# bow arm kicks up; then it travels on and settles
LOOSED = dict(FULL, lean=-3, l_hand=(-0.6, 3.56, 2.42), r_on=0.0, r_hand=(0.75, 4.35, -0.55))
FOLLOWED = dict(LOOSED, lean=-4, l_hand=(-0.6, 3.48, 2.4), r_hand=(1.1, 4.15, -0.7))
# re-nocked: the bow drawn in close, the hand on the string with the next arrow, half side-on
RENOCKED = dict(FEET, turn=-38, lean=3, bank=-1, hips=(0, -0.25, 0), l_hand=(-0.75, 3.25, 1.6), bow_roll=-6, r_on=1.0,
                r_from=(0, 0, 0.25), head=(-1, 0))
RENOCK_BREATH = dict(RENOCKED, lean=4.6, hips=(0, -0.29, 0), l_hand=(-0.75, 3.2, 1.62))

# 1, the snap shot: "nock low, push the bow hand out as the other hand draws back". The hand meets the string low in
# front of the stomach as the bow comes up, then the bow arm punches out to the level line while the hand pulls.
NOCK1 = dict(FEET, turn=-34, lean=4, hips=(0, -0.27, 0), l_hand=(-0.92, 2.95, 1.45), bow_roll=-10, r_on=1.0, head=(0, 0))
SHOT1 = [(1, GUARD, "io", "GUARD"), (3, NOCK1, "out2", "NOCK"), (6, FULL, "in2", "DRAWN"), (7, LOOSED, "lin", "LOOSE"),
         (9, FOLLOWED, "out2", "FOLLOW"), (12, dict(FOLLOWED, turn=-46, lean=-1, r_hand=(1.15, 3.5, 0.3)), "io", "RETURN"),
         (15, RENOCKED, "io", "RENOCK"), (27, RENOCK_BREATH, "io", "HELD"),
         (38, RENOCKED, "io", "AWAY"), (52, GUARD, "io", "GUARD")]

# 2: drawn from the re-nock with a CANTED bow (the upper tip tipped out to the right, the upper body banking with it)
FULL2 = dict(FULL, turn=-55, bank=7, bow_roll=22, l_hand=(-0.55, 3.38, 2.45), head=(-3, 0))
LOOSED2 = dict(FULL2, lean=-3, l_hand=(-0.55, 3.56, 2.42), r_on=0.0, r_hand=(0.8, 4.35, -0.5))
FOLLOWED2 = dict(LOOSED2, lean=-4, bank=5, l_hand=(-0.55, 3.48, 2.4), r_hand=(1.0, 4.2, -0.75))
SHOT2 = [(1, RENOCKED, "io", "RENOCK"), (6, FULL2, "in2", "DRAWN"), (7, LOOSED2, "lin", "LOOSE"),
         (9, FOLLOWED2, "out2", "FOLLOW"),
         (12, dict(FOLLOWED2, turn=-46, lean=-1, bank=3, r_hand=(1.15, 3.5, 0.3)), "io", "RETURN"), (15, RENOCKED, "io", "RENOCK"), (27, RENOCK_BREATH, "io", "HELD"),
         (38, RENOCKED, "io", "AWAY"), (52, GUARD, "io", "GUARD")]

# 3: a small step to the right while the arrow stays on its line, a shoulder-height shot
STEP = dict(FEET, l_foot=(-0.45, 0, 1.1, -12), r_foot=(1.2, 0, -0.95, 40))
STEP_UP = dict(STEP, r_foot=(1.05, 0.25, -0.95, 40))
FULL3 = dict(FULL, **STEP, turn=-48, hips=(0.3, -0.27, -0.05), l_hand=(-0.3, 3.38, 2.45))
LOOSED3 = dict(FULL3, lean=-3, l_hand=(-0.3, 3.56, 2.42), r_on=0.0, r_hand=(1.05, 4.35, -0.5))
FOLLOWED3 = dict(LOOSED3, lean=-4, l_hand=(-0.3, 3.48, 2.4), r_hand=(1.4, 4.15, -0.7))
RENOCKED3 = dict(RENOCKED, **STEP, hips=(0.3, -0.25, 0), l_hand=(-0.45, 3.25, 1.6))
SHOT3 = [(1, RENOCKED, "io", "RENOCK"), (3, dict(RENOCKED, **STEP_UP, hips=(0.15, -0.22, 0)), "out2", "STEP"),
         (6, FULL3, "in2", "DRAWN"), (7, LOOSED3, "lin", "LOOSE"), (9, FOLLOWED3, "out2", "FOLLOW"),
         (12, dict(FOLLOWED3, turn=-44, lean=-1, r_hand=(1.45, 3.5, 0.3)), "io", "RETURN"), (15, RENOCKED3, "io", "RENOCK"), (27, dict(RENOCKED3, lean=4.6, hips=(0.3, -0.29, 0)), "io", "HELD"),
         (38, RENOCKED3, "io", "AWAY"), (52, GUARD, "io", "GUARD")]

# 4, the strong shot (also the charged M1, R and the air shot): "Seat both feet, draw visibly farther, open the chest
# and release a strong fourth shot. The string returns to neutral and the right hand recoils along the jaw." Fully
# side-on, wider and lower, a slow full draw held on frame 12 (the game waits there while M1 is held), the hand
# recoiling straight back along the jaw, a live follow-through, home.
SEATED = dict(l_foot=(-0.8, 0, 1.4, -15), l_knee=(0, 0.2, 0.7), r_foot=(1.0, 0, -1.25, 45), r_knee=(0.05, 0.1, -0.1))
SEAT = dict(RENOCKED, **SEATED, turn=-55, hips=(0, -0.4, -0.05), lean=3, l_hand=(-0.75, 3.2, 1.95))
FULL4 = dict(FULL, **SEATED, turn=-82, lean=-4, bank=-2, hips=(0, -0.42, -0.08), l_hand=(-0.25, 3.2, 2.6), head=(-2, 0))
LOOSED4 = dict(FULL4, lean=-9, l_hand=(-0.25, 3.45, 2.55), r_on=0.0, r_hand=(0.35, 3.95, -1.15))
FOLLOWED4 = dict(LOOSED4, lean=-10, l_hand=(-0.25, 3.37, 2.52), r_hand=(0.45, 3.85, -1.4))
HOLD4 = dict(FOLLOWED4, lean=-8, hips=(0, -0.4, -0.06), l_hand=(-0.3, 3.3, 2.45), r_hand=(1.3, 2.6, -0.8))
SHOT4 = [(1, RENOCKED, "io", "RENOCK"), (5, SEAT, "io", "SEAT"), (12, FULL4, "in2", "DRAWN"), (13, LOOSED4, "lin", "LOOSE"),
         (16, FOLLOWED4, "out2", "FOLLOW"), (22, dict(FOLLOWED4, lean=-9, r_hand=(1.2, 3.55, -1.45)), "io", "OPEN"),
         (30, HOLD4, "io", "HOLD"), (52, GUARD, "io", "GUARD")]

# T, ARROW RAIN: the game floats the archer and plays this once per arrow beat (4 beats, 0.12 s = 7.2 frames apart, a
# 0.04 s windup), the arrows falling straight down under the archer on their own. So it is one beat that loops: full
# draw aimed steeply down with the body bent over the shot (drawn before the clip starts: Nock is negative), the
# release on frame 3, back at full draw by frame 8 where the next beat starts it again; after the last beat the archer
# straightens for the fall.
AIR = dict(l_foot=(-0.6, 0.5, 0.75, -10), l_knee=(0, 0.3, 0.6), r_foot=(0.75, 0.4, -0.6, 35), r_knee=(0.05, 0.2, 0.2))
RAIN = dict(AIR, turn=-40, lean=24, bank=-2, hips=(0, -0.1, 0.05), l_hand=(-0.55, 1.75, 1.6), bow_roll=0, r_on=1.0,
            head=(28, 0))
RAIN_LOOSED = dict(RAIN, lean=20, l_hand=(-0.55, 1.95, 1.65), r_on=0.0, r_hand=(1.6, 4.25, -1.2))
RAIN_FOLLOW = dict(RAIN_LOOSED, lean=19, r_hand=(1.9, 3.9, -0.3))
RAIN_UP = dict(GUARD, **AIR, lean=8, hips=(0, -0.1, 0))
SHOTRAIN = [(1, RAIN, "io", "DRAWN"), (2, RAIN, "lin", "HELD"), (3, RAIN_LOOSED, "lin", "LOOSE"),
            (5, RAIN_FOLLOW, "out2", "FOLLOW"), (7, dict(RAIN_FOLLOW, r_on=0.0, r_hand=(0.85, 3.85, 1.0)), "io", "BACK"),
            (8, RAIN, "io", "HELD"), (18, RAIN_UP, "io", "UP"), (32, GUARD, "io", "GUARD")]

# THE RISING SHOT (the uppercut, M1 then Space): "cants the bow upward from close range and shoots on leg extension ...
# visibly an arrow release and has no punching gesture." A dip with the bow low as the string comes back, then the legs
# drive up, the bow tips up and the arrow leaves on frame 10 as the legs straighten, rising into the target's chest.
DIPPED = dict(l_foot=(-0.75, 0, 1.25, -12), l_knee=(0, 0.25, 0.8), r_foot=(0.9, 0, -1.05, 40), r_knee=(0.05, 0.15, 0.1))
RISE_NOCK = dict(FEET, **DIPPED, turn=-36, lean=9, hips=(0, -0.45, 0), l_hand=(-0.95, 2.45, 1.45), bow_roll=-10, r_on=1.0,
                 r_from=(0, 0, 0.2), head=(2, 0))
RISE_DIP = dict(RISE_NOCK, turn=-42, lean=11, hips=(0, -0.55, 0.02), l_hand=(-0.8, 2.4, 1.75))
RISE_DRAWN = dict(FEET, turn=-50, lean=-3, bank=-2, hips=(0, -0.28, 0.05), l_hand=(-0.55, 3.62, 2.38), bow_roll=0, r_on=1.0,
                  head=(-6, 0))
RISE_LOOSED = dict(RISE_DRAWN, lean=-7, hips=(0, -0.12, 0.08), l_hand=(-0.55, 3.85, 2.3), r_on=0.0, r_hand=(0.7, 4.6, -0.3))
RISE_FOLLOW = dict(RISE_LOOSED, lean=-8, hips=(0, -0.08, 0.08), l_hand=(-0.55, 3.8, 2.25), r_hand=(1.25, 4.3, -0.85))
RISE_HOLD = dict(RISE_FOLLOW, lean=-5, hips=(0, -0.15, 0.05), l_hand=(-0.7, 3.5, 2.1), r_hand=(1.55, 2.95, -0.35))
SHOTRISE = [(1, GUARD, "io", "GUARD"), (3, RISE_NOCK, "out2", "NOCK"), (6, RISE_DIP, "io", "DIP"),
            (9, RISE_DRAWN, "in2", "DRAWN"), (10, RISE_LOOSED, "lin", "LOOSE"), (13, RISE_FOLLOW, "out2", "FOLLOW"),
            (18, dict(RISE_FOLLOW, lean=-6, r_hand=(1.65, 3.8, -0.75)), "io", "OPEN"),
            (24, RISE_HOLD, "io", "HOLD"), (46, GUARD, "io", "GUARD")]

# THE COUNTER (M1 while blocking): "redirects with a short outward bow-hand check, then immediately frees the draw
# hand". From the block the bow arm swings out forward-left and the flat bow's upper limb sweeps out through the
# attacker's chest (the counter sends the hit back at them); a small lunge carries it there. The drawing hand comes
# off the tuck at once, open, on its way to the string.
CHECK_SET = dict(BLOCK, turn=-4, lean=7, l_hand=(-0.35, 3.7, 1.5))
CHECK = dict(FEET, turn=-22, lean=10, hips=(0, -0.3, 0.45), l_from=(0, 0, 0.3), l_hand=(-1.75, 3.35, 2.45), bow_roll=88,
             r_on=0.0, r_hand=(0.45, 3.2, 1.0), head=(4, 0))
CHECK_PRESS = dict(CHECK, turn=-28, l_hand=(-2.05, 3.35, 2.15), r_hand=(0.3, 3.25, 1.15))
CHECK_HOLD = dict(CHECK_PRESS, lean=8, hips=(0, -0.28, 0.35), l_hand=(-2.0, 3.3, 2.1))
SHOTCHECK = [(1, BLOCK, "io", "BLOCK"), (3, CHECK_SET, "io", "SET"), (4, CHECK, "in2", "CROSS"),
             (6, CHECK_PRESS, "out2", "PRESS"), (10, CHECK_HOLD, "io", "HOLD"), (18, dict(GUARD, l_hand=(-1.7, 3.1, 1.9)), "io", "SETTLE"),
             (30, GUARD, "io", "GUARD")]

# THE SLAM (only a fighter in another class wearing the bow slams; the Sniper never does): "roll the left shoulder down
# and outward so both arms frame a triangle ... release one arrow just ahead of the archer ... Land on bent legs with
# the bow clear of the floor." Drawn in the air, aimed steeply down ahead, loosed on frame 9, then the landing crouch
# with the bow held out flat in front, clear of the floor.
SLAM_NOCK = dict(GUARD, **AIR, turn=-34, lean=10, l_hand=(-1.2, 2.75, 1.25), bow_roll=-35, r_on=1.0, r_from=(0, 0, 0.3),
                 l_from=(0.15, 0.1, -0.15))
SLAM_DRAWN = dict(AIR, turn=-45, lean=18, bank=-6, hips=(0, -0.1, 0.05), l_hand=(-0.7, 2.25, 2.05), bow_roll=-30,
                  r_on=1.0, head=(18, 0))
SLAM_LOOSED = dict(SLAM_DRAWN, lean=14, l_hand=(-0.7, 2.45, 2.05), r_on=0.0, r_hand=(1.5, 3.35, -1.1))
LANDED = dict(l_foot=(-0.8, 0, 1.45, -12), l_knee=(0, 0.3, 1.0), r_foot=(1.0, 0, -1.2, 40), r_knee=(0.05, 0.2, 0.3))
SLAM_LAND = dict(LANDED, turn=-30, lean=20, hips=(0, -0.75, 0.15), l_hand=(-0.95, 2.6, 1.85), bow_roll=70, r_on=0.0,
                 r_hand=(0.75, 2.4, 0.6), head=(6, 0))
SHOTSLAM = [(1, dict(GUARD, **AIR), "io", "AIR"), (3, SLAM_NOCK, "out2", "NOCK"), (8, SLAM_DRAWN, "in2", "DRAWN"),
            (9, SLAM_LOOSED, "lin", "LOOSE"), (11, dict(SLAM_LOOSED, r_hand=(1.75, 3.0, -0.8)), "out2", "FOLLOW"),
            (13, dict(SLAM_LOOSED, **LANDED, lean=17, hips=(0, -0.45, 0.1), r_hand=(1.75, 2.3, -0.2)), "io", "DROP"),
            (16, SLAM_LAND, "out2", "LAND"), (24, dict(SLAM_LAND, hips=(0, -0.7, 0.13), lean=18), "io", "HOLD"),
            (36, GUARD, "io", "GUARD")]

CLIPS = {
    "BowGuard": dict(strike=None, loop=True, priority="Idle", check=None,
                     beats=[(1, GUARD, "io", "STANCE"), (49, GUARD_BREATH, "io", "BREATH"), (97, GUARD, "io", "STANCE")]),
    "BowBlock": dict(strike=None, loop=True, priority="Action", check=None,
                     beats=[(1, BLOCK, "io", "BLOCK"), (25, BLOCK_BREATH, "io", "BREATH"), (49, BLOCK, "io", "BLOCK")]),
    "BowBlockRock": dict(strike=None, loop=False, priority="Action3", check=None,
                         beats=[(1, BLOCK, "io", "BLOCK"), (3, ROCK_IMPACT, "out2", "IMPACT"), (7, ROCK_GIVE, "io", "GIVE"),
                                (12, ROCK_REBOUND, "io", "REBOUND"), (20, BLOCK, "io", "SETTLED")]),
    # times: the nock, drawn, re-nock and away FRAMES (Config/KitWeapons Bow.Clips, as seconds: (frame - 1) / 60)
    "BowShot": dict(strike=7, loop=False, priority="Action2", check="arrow", times=(3, 6, 15, 38), beats=SHOT1),
    "BowShot2": dict(strike=7, loop=False, priority="Action2", check="arrow", times=(1, 6, 15, 38), beats=SHOT2),
    "BowShot3": dict(strike=7, loop=False, priority="Action2", check="arrow", times=(1, 6, 15, 38), beats=SHOT3),
    "BowShotFull": dict(strike=13, loop=False, priority="Action2", check="arrow", times=(1, 12, None, None), beats=SHOT4),
    "BowRain": dict(strike=3, loop=False, priority="Action2", check="arrow", times=(-5, 2, None, None), beats=SHOTRAIN),
    "BowRise": dict(strike=10, loop=False, priority="Action2", check="arrow", times=(3, 9, None, None), beats=SHOTRISE),
    "BowCheck": dict(strike=4, loop=False, priority="Action2", check="weapon", beats=SHOTCHECK),
    "BowSlam": dict(strike=9, loop=False, priority="Action2", check="arrow", times=(3, 8, None, None), beats=SHOTSLAM),
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, spec in CLIPS.items():
        if only and name != only:
            continue
        beats = spec["beats"]
        times = spec.get("times")
        pull = bow_pull(*times[:3]) if times else None
        kit_clip.make(name, channels(beats, pull), 1, beats[-1][0], [(f, n) for f, _, _, n in beats],
                      sheet="bow_v2_" + name[3:].lower(), strike=spec["strike"], loop=spec["loop"],
                      priority=spec["priority"], views=("zoom", "side", "front"), bow=True, check=spec["check"])
        if times:
            labels = ("Nock", "Drawn", "Renock", "Away")
            print("BOWCLIPS", name, " ".join(f"{label} = {(f - 1) / 60:.4f}" for label, f in zip(labels, times) if f))
