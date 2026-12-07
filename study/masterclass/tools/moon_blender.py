"""Moonburst rebuild (plans/08 Moonburst - rebuild.md): both bodies KEYED IN BLENDER, pose by pose on their own timelines with Bezier curves,
then baked out for the scene. Eclipse is dropped (the owner, 2026-12-06): this replaces "Crescent in Eclipse.rbxl".
  blender.exe -b --factory-startup --python-exit-code 1 --python tools/moon_blender.py -- [sheet]     (from study/masterclass)
Writes out/moon/moonburst.blend (the rigs and their actions, open it to edit the keys) and out/moon/bodies.json (every frame's parts, the
format eclipse.clip gives, for tools/fx_moon.py). With "sheet": out/moon/sheet/*.png, a side view of every 6th frame.
The rigs are animations/hand/r6_rig.py's (its maths is the game's Motor6D maths, proved by build_rig.py). A key's pose comes from a study clip
(tools/moon_src.py) at a chosen source frame, placed on Moonburst's timeline; the holds, the strain and the travel are my own keys on top.
Each actor is keyed in its OWN space (root at 0, front toward -z, the other actor 26 studs in front); the Target rig is only turned and
moved in Blender so the two can be seen together and the camera can be keyed on both."""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import moon_src as S  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "..", "out", "moon")
os.makedirs(OUT, exist_ok=True)

D = 26.0                     # the target stands 26 studs in front (was 17)
THROW, CATCH, GO, PLANT, PUNCH, BURST, END = 104, 136, 160, 208, 208, 262, 382
PUSH = 4.0                   # how far the crescent drives the target back as it slices in

from moon_src import rot, about, copy, upper, limb, move, look, facing_to, fist_on_line  # noqa: E402  (the pose edits)


# ------------------------------------------------------------------ the rigs and keying
def new_rig(name, at_roblox, turn):
    rig, body = r6_rig.build_rig()
    rig.name, rig.data.name, body.name = name, name, name + "_Body"
    # the rest frames are already in Blender's axes: the object only moves (Roblox place via M) and turns about Blender's up
    rig.matrix_world = Matrix.Translation(r6_rig.M @ Vector(at_roblox)) @ r6_rig.M @ Matrix.Rotation(math.radians(turn), 4, "Y") @ r6_rig.M.inverted()
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions.new(name + "Action")
    return rig


PREV = {}


def key(rig, frame, w, interp="BEZIER"):
    """one key of the whole body: every joint's Transform on its channels, Euler kept continuous with the key before"""
    T = S.transforms(w)
    for name in r6_rig.BONES:
        pb = rig.pose.bones[name]; m = Matrix(T[name].tolist())
        prev = PREV.get((rig.name, name))
        e = m.to_3x3().normalized().to_euler("ZYX", prev) if prev else m.to_3x3().normalized().to_euler("ZYX")
        PREV[(rig.name, name)] = e.copy()
        pb.rotation_euler = e; pb.location = m.translation
        pb.keyframe_insert("rotation_euler", frame=frame); pb.keyframe_insert("location", frame=frame)
    WANT.setdefault(rig.name, {})[frame] = w


WANT = {}


def finish(rig):
    """Bezier everywhere with auto-clamped handles (no overshoot past a held pose)"""
    act = rig.animation_data.action
    curves = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags: curves += list(bag.fcurves)
    if not curves and hasattr(act, "fcurves"): curves = list(act.fcurves)
    for fc in curves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def grounded(w):
    """the whole body lifted or lowered so the lower sole stands on the floor"""
    return S.move(w, [0, -3 - min(S.sole(w, l)[1] for l in ("Left Leg", "Right Leg")), 0])


# ------------------------------------------------------------------ the fighter (own space; the target 26 studs toward -z)
def fighter(rig):
    tgt = np.array([0, 0, -D])
    st = lambda f: S.world("stance", f, loop=True)
    LF, RF = "Left Leg", "Right Leg"
    # stand
    for f in (0, 6, 12): key(rig, f, look(st(f), tgt))
    # coil and moonrise: the ink swing's own coil, ink 6..27 onto 19..42 (its speed, a touch slower). The left (lead) foot stays where it
    # stood; the right foot steps back into the wide stance, lifted on the way. From ink 12 the throwing arm is lifted forward off the face
    # (the ink pose wraps it through the head)
    LEAD = S.sole(st(12), LF)
    for i, off, up in ((6, 0, .12), (12, -10, .2), (18, -18, .1), (24, -24, 0), (27, -30, 0)):
        w = S.lift(limb(S.world("ink", i), "Right Arm", x=off), RF, up)
        key(rig, round(12 + i * 30 / 27), look(S.pin(w, LF, LEAD), tgt))
    # THE HOLD, 42..98: the coiled pose held back. Never still: the chest winds tighter, leans in, the throwing arm trembles harder,
    # the free arm climbs, the head stays on the target. Both feet planted.
    base = S.pin(limb(S.world("ink", 27), "Right Arm", x=-30), LF, LEAD)
    hold = [(50, 2, 1, 0, 4), (58, 3, 2, 1.5, 6), (66, 5, 2, -1.5, 8), (72, 5, 3, 2.5, 10), (78, 6, 3, -2.5, 11), (83, 7, 4, 3.5, 12),
            (87, 7, 4, -3.5, 13), (91, 8, 5, 4, 14), (94, 8, 5, -4, 15), (97, 9, 5, 4.5, 16)]
    for f, tw, lean, shake, lift_ in hold:
        w = upper(base, yaw=tw, pitch=lean); w = limb(w, "Right Arm", z=shake, x=shake * .5); w = limb(w, "Left Arm", x=lift_ * .6, z=-lift_ * .4)
        key(rig, f, look(w, tgt))
    # the throw: the ink swing's whip at its own speed (ink 30..51 onto 99..120), lets go at 104. It pivots on the lead foot (the ink
    # swing spins both feet round the floor); the right foot swings round in the air and comes down behind. The free arm is kept 15
    # degrees off the face from ink 38 on, where the ink swing sweeps it through the head
    for i in (30, 32, 34, 35, 36, 38, 40, 42, 44, 46, 48, 51):
        w = S.world("ink", i)
        w = limb(w, "Right Arm", x={30: -20, 32: -10}.get(i, 0)); w = limb(w, "Left Arm", x=-15 if i >= 38 else 0)
        w = S.lift(w, RF, {36: .15, 38: .3, 40: .35, 42: .35, 44: .3, 46: .25, 48: .15, 51: .06}.get(i, 0))
        key(rig, 69 + i, S.pin(w, LF, LEAD))
    # it drifts on, slowing, back to the target, looking over the shoulder
    for i, f, off in ((56, 124, -15), (61, 128, -20), (66, 131, -28)): key(rig, f, look(S.pin(limb(S.world("ink", i), "Left Arm", x=off), LF, LEAD), tgt))
    # and keeps turning the same way, round to face the target, sinking into the leap's crouch (fourth version: the run was rejected,
    # "the speedwalk to the target is NOT it. should be like a crashing leap or dash"). Pivot on the lead foot; the right foot swings round.
    h0 = S.facing(S.world("ink", 66)); stw = lambda f, hd: (lambda w: S.place(w, turn=facing_to(w, hd)))(st(f))
    RED = lambda i, rz=-24, lz=20, back=0: (lambda w: S.place(limb(limb(w, "Right Arm", z=rz, x=-back), "Left Arm", z=lz, x=-back), turn=facing_to(w, 0) - 360))(S.world("red", i))
    # the redcube jump, turned to face the target; its arms turned out (it carries them through its head and legs)
    k131, k136 = S.place(limb(S.world("ink", 66), "Left Arm", x=-28)), limb(limb(stw(136, h0 - 35), "Right Leg", z=10), "Left Leg", z=-12)
    k134 = limb(limb(S.blend(k131, k136, .6), "Right Leg", z=14), "Left Leg", z=-10)   # the legs held apart while the hips swing round
    turn = [(131, k131, 0), (134, k134, .24), (136, k136, .3), (140, stw(140, h0 - 80), .28), (143, stw(143, h0 - 125), .14), (147, RED(20), 0)]
    for f in range(132, 147):
        i = max(j for j in range(len(turn) - 1) if turn[j][0] <= f); (fa, wa, la), (fb, wb, lb) = turn[i], turn[i + 1]
        u = (f - fa) / (fb - fa)
        w = S.lift(S.blend(wa, wb, u), RF, la + (lb - la) * u)
        if f >= 143: k = min(1, max(0, 1.25 - abs(f - 145.5) / 3)); w = limb(w, "Left Arm", x=-18 * k, z=-30 * k)   # the free arm passes outside the thigh as the body sinks
        w = S.pin(w, LF, LEAD)
        key(rig, f, S.move(w, [0, max(0, -3 - min(S.sole(w, l)[1] for l in (LF, RF))), 0]))   # the floor holds the soles up
    # THE CROUCH, 147..160: the redcube jump's own load (its 20..34, a touch quicker), pinned on the lead foot, sinking low
    # (its 28 and 31 carry the right arm through the thigh and the head, past what a turn of the arm can clear, so the load goes from
    # its lowest point, 24, straight to the push-off, 34, the arms swinging forward and up as it rises)
    load = [(f, limb(limb(limb(RED(i, back=back), "Head", x=head), "Right Leg", z=legs), "Left Leg", z=-legs))
            for i, f, back, head, legs in ((20, 147, 0, 0, 0), (24, 152, 0, 15, 0), (34, 159, -60, 0, 10))]
    # foot-locked in-betweens, every frame (as in the turn): the lead foot held on its spot, the arms kept out of the thighs on the way up
    for f in range(147, 160):
        j = max(k for k in range(len(load) - 1) if load[k][0] <= f); (fa, wa), (fb, wb) = load[j], load[j + 1]
        u = (f - fa) / (fb - fa); w = S.blend(wa, wb, u)
        if 152 < f < 159: w = limb(limb(w, "Right Arm", z=-14 * math.sin(math.pi * u)), "Left Arm", z=10 * math.sin(math.pi * u))
        w = S.pin(w, LF, LEAD)
        key(rig, f, S.move(w, [0, max(0, -3 - min(S.sole(w, l)[1] for l in (LF, RF))), 0]))
    z0 = float(w["Torso"][2, 3]); x0 = float(w["Torso"][0, 3])
    # THE LEAP, 160..208: off in six frames, up about 7.5 studs, a short hang at the top, then the crash. Each key is placed by hand
    # (chest height over the standing chest, distance down the line); the redcube's own air poses at its own beats
    def at(w, dz, y, x):
        t = w["Torso"][:3, 3]; return move(w, [x - t[0], y - t[1], z0 + dz - t[2]])
    for i, f, dz, y in ((36, 162, -1.0, .3), (38, 164, -2.2, 1.6), (40, 166, -3.6, 2.8), (44, 170, -6.4, 4.6), (48, 176, -10.0, 6.3),
                        (54, 182, -13.4, 7.2), (60, 188, -16.6, 7.5), (64, 194, -19.6, 6.8)):
        key(rig, f, at(RED(i, rz=-24 if f < 170 else -40, lz=20 if f < 170 else 28), dz, y, x0 * max(0, 1 - (f - 160) / 10)))
    # THE CRASH (signs measured: chest pitch - leans forward; leg x + swings the foot forward): out of the hang the body tips forward
    # and dives, the right fist cocked by the ear (the game's punch clip, its load), the lead leg reaching for the floor and the back
    # leg trailing; the straight right fires as the lead foot slams down on 208, in a wide low lunge
    S.CLIPS["pun"] = S.R.Clip(next(x for x in S._tool if str(x.get("id")) == "7215056101"))
    pu = lambda i: S.world("pun", i); aim = fist_on_line(pu(20)) - 360
    Pp = lambda i: S.place(pu(i), turn=aim)
    dive = lambda w, pitch, front, back: limb(limb(upper(w, pitch=pitch), LF, x=front), RF, x=back)
    fist = lambda w: (w["Right Arm"] @ [0, -1, 0, 1])[:3]
    # contact on 208: the fist on the back of the crescent lodged in the target's chest (the chest's front at about -(D + PUSH) + .5)
    def on_blade(w, extra=0.0):
        w = grounded(w); return move(w, [-fist(w)[0], 0, -(D + PUSH) + .75 + extra - fist(w)[2]])
    land = on_blade(dive(Pp(20), -22, 28, -32))
    ly, lz = float(land["Torso"][1, 3]), float(land["Torso"][2, 3])
    for w, f, dz, y in ((dive(Pp(10), -34, 14, -30), 198, -20.6, 5.4),
                        (dive(Pp(14), -38, 12, -32), 202, lz - z0 - 2.0, ly + 3.0), (dive(Pp(17), -30, 24, -32), 205, lz - z0 - .8, ly + 1.3)):
        key(rig, f, at(w, dz, y, 0))
    key(rig, PUNCH, land)
    # THE SINK-IN, 208..262 (about 0.9 s, the owner's pick for a heavy blow): the fist stays buried, the body sinks into the lunge on 211
    # and presses in behind the arm, shaking with it, never still
    # (push: how far the target has been shoved on by the fist since 208; the fist follows it in)
    for f, lean, sh, push, wide in ((211, -28, 1.5, .25, 6), (216, -27, -2, .38, 5), (222, -26, 2.5, .44, 5), (228, -26, -2.5, .47, 4), (235, -25, 3, .5, 4),
                                    (242, -25, -3, .5, 4), (249, -24, 3.5, .5, 3), (255, -24, -3.5, .5, 3), (260, -24, 4, .5, 3)):
        w = on_blade(limb(dive(Pp(20), lean, 28 + wide, -32 - wide), "Right Arm", z=sh), -push)
        key(rig, f, w)
    # blown back out of the burst: the game's upright knockback slide, about 9 studs, slowing (the feet slide: that is the move)
    zs = float(w["Torso"][2, 3]); xs = float(land["Torso"][0, 3]); sk = facing_to(S.world("skid", 0), 0) - 360
    for i, f, d in ((3, 266, 2.4), (6, 271, 4.8), (9, 278, 6.9), (12, 286, 8.4), (12, 294, 9.0)):
        key(rig, f, S.place(S.world("skid", i), turn=sk, at=(xs, 0, zs + d)))
    # up out of the slide into the stance (one step, the right foot lifted on the way), then watching the crescents fall: the whole body
    # looks up, the chest lifts and breathes
    end = S.place(S.world("skid", 12), turn=sk, at=(xs, 0, zs + 9.0)); keep = S.sole(end, LF)
    key(rig, 299, S.pin(S.lift(S.place(st(299)), RF, .2), LF, keep))
    for f in (306, 316): key(rig, f, look(S.pin(st(f), LF, keep), tgt + [0, 4, 0]))
    for f, up_, br in ((328, 10, -4), (344, 18, -7), (360, 22, -8), (372, 20, -6), (382, 21, -7)):
        w = upper(S.pin(st(f), LF, keep), pitch=br); w = limb(w, "Head", x=up_); w = limb(w, "Right Arm", x=br * -.8); key(rig, f, w)


# ------------------------------------------------------------------ the target (own space: the fighter 26 studs toward -z)
def target(rig):
    me = np.array([0, 0, -D])
    st = lambda f: S.world("stance", f + 37, loop=True)
    for f in range(0, 120, 12): key(rig, f, look(st(f), me))
    # it sees the moon coming too late: a start, the chest pulling back (pitch + leans back), the guard only half up
    st0 = lambda f: grounded(st(f))
    key(rig, 124, limb(limb(upper(st0(124), pitch=4), "Right Arm", x=0, y=-12), "Left Arm", x=0, y=12))
    key(rig, 132, limb(limb(upper(st0(132), pitch=7), "Right Arm", x=10, y=-20), "Left Arm", x=8, y=20))
    # 136: the crescent slices into the chest and stays in it (fourth version: "the crescent should impale the target ... or like slice
    # into the target"). The chest is thrown back, the arms flung wide; it is driven back 4 studs (half in the first 10 frames), the feet
    # dragging into a wide stagger, and doubles over the wound, the hands coming in round the blade, shaking; at 184 the head comes up to
    # the fighter dropping out of the sky. (arm z: right - / left + is outward; leg x + is forward)
    hit = [(136, 0, 22, -20, 50, 0, 0, 0), (139, .8, 18, -15, 45, 2, -5, 4), (143, 1.6, 6, -8, 25, -2, -10, 8), (148, 2.4, -10, -5, 10, 2, -15, 12),
           (155, 3.0, -22, -10, 0, -2.5, -18, 15), (163, 3.5, -28, -12, -4, 3, -18, 16), (172, 3.8, -30, -12, -4, -3, -15, 16),
           (181, 3.95, -30, -12, -4, 3.5, 5, 16), (188, 4.0, -20, -10, 2, -3.5, 26, 16), (196, 4.0, -12, -8, 8, 4, 30, 16), (204, 4.0, -10, -6, 14, -4, 24, 16)]
    for f, d, lean, fwd, out, sh, up_, split in hit:
        w = upper(st(f), pitch=lean)
        w = limb(limb(w, "Right Arm", x=fwd, y=-out + sh), "Left Arm", x=fwd, y=out + sh)   # (arm y: right - / left + spreads them)
        w = limb(limb(w, "Left Leg", x=split * .8), "Right Leg", x=-split)
        key(rig, f, move(grounded(limb(w, "Head", x=up_)), [0, 0, d]))
    # the punch drives the blade in on 208: doubled further over it, shoved half a stud more, shaking through the sink-in
    for f, d, lean, sh in ((208, 4.0, -12, 0), (211, 4.25, -32, 3), (216, 4.38, -36, -3), (222, 4.44, -37, 3.5), (228, 4.47, -38, -3.5), (235, 4.5, -38, 4),
                           (242, 4.5, -39, -4), (249, 4.5, -39, 4.5), (255, 4.5, -39, -4.5), (261, 4.5, -39, 5)):
        w = upper(st(f), pitch=lean)
        w = limb(limb(w, "Right Arm", x=-10, y=-30 + sh), "Left Arm", x=-10, y=30 + sh)   # flung out by the punch
        w = limb(limb(w, "Left Leg", x=14), "Right Leg", x=-20)
        key(rig, f, move(grounded(limb(w, "Head", x=10)), [0, 0, d]))
    # thrown on the burst: one arc, about 30 studs back and 7 up, tumbling, then the landing and a slide to a stop
    tu = lambda f: S.world("tumble", f, loop=True)
    z0 = PUSH + .5
    for f, d, h in ((263, .8, .4), (268, 5.5, 3.2), (276, 11.5, 5.8), (284, 17.0, 6.8), (292, 22.0, 5.9), (300, 26.5, 3.4), (307, 29.6, .5)):
        key(rig, f, move(limb(limb(tu(f - 263), "Right Arm", x=-25), "Left Arm", y=-25 if f == 263 else 0), [0, h, z0 + d]))   # its right arm kept off the face
    for i, f, d in ((0, 309, 30.2), (6, 316, 32.0), (12, 326, 33.2), (17, 338, 33.6)): key(rig, f, move(S.world("land", i), [0, 0, z0 + d]))
    # it gets up and looks back at the fighter: the stance, rising out of the landing crouch
    home = np.array([0, 0, -D - z0 - 33.6])
    for f in (356, 370, 382): key(rig, f, look(move(st(f), [0, 0, z0 + 33.6]), [0, 0, -D - 30] if f > 356 else home))


# ------------------------------------------------------------------ the camera, keyed on its own timeline (scene space, Roblox studs)
# (frame, eye, aim, vertical lens in degrees, a hard cut after this key). The camera tracks an aim point (Track To); both are keyed,
# Bezier between keys of one shot, constant into a cut. The six shots are the owner's picks from the stills (2026-12-07: 1B 2A 3A 4C 5A 6A):
# 1 low in front of the fighter, looking up at the coil, pushing in through the hold; 2 chasing the crescent from behind the fighter;
# (the first keying of these picks was thrown away: framed from stills with a small stand-in, the real crescent and its glow filled shots 2, 3 and 5;
# the close shots now stand back about twice as far) 3 three-quarter from the fighter's side on the slice, panning with the target as it is driven back; 4 low behind the fighter, tilting
# up with the leap and down into the dive; 5 close from the fighter's right (the punching arm's side) on the fist and the chest through the 0.9 s sink-in; a cut on the
# burst to 6, wide behind the fighter, the target thrown out down the line
CAMKEYS = [(0, (5.8, 2.1, -6.4), (0, 3.6, 0), 50, 0), (60, (5.3, 2.0, -5.9), (.05, 3.65, -.1), 48, 0), (100, (4.8, 2.0, -5.4), (.1, 3.7, -.2), 46, 0),
           (106, (4.7, 2.0, -5.3), (.1, 3.6, -.6), 46, 1),
           (107, (4.0, 6.2, 9.0), (0, 3.4, -20), 44, 0), (120, (3.8, 6.0, 6.0), (0, 3.3, -22.5), 44, 0), (134, (3.6, 5.8, 3.0), (0, 3.2, -25), 44, 1),
           (135, (9.0, 4.8, -18.3), (0, 3.2, -26.8), 44, 0), (147, (9.2, 4.75, -19.0), (0, 3.1, -27.9), 44, 0), (159, (9.3, 4.7, -19.5), (0, 3.0, -28.6), 44, 1),
           (160, (1.8, 2.3, 7.5), (0, 3.8, -6), 55, 0), (172, (1.6, 2.1, 5.5), (0, 7.0, -11), 55, 0), (184, (1.4, 2.0, 3.0), (0, 8.0, -15), 55, 0),
           (204, (1.3, 2.2, 1.0), (0, 4.6, -24), 54, 1),
           (205, (-8.0, 4.0, -25.9), (0, 3.0, -29.0), 44, 0), (230, (-7.7, 3.95, -26.05), (0, 3.0, -29.0), 42.5, 0), (261, (-7.5, 3.9, -26.2), (0, 3.0, -29.0), 41, 1),
           (262, (6, 5, -8), (0, 6, -34), 60, 0), (290, (6.3, 5.1, -8.5), (0, 6, -42), 60, 0), (330, (6.5, 5.0, -9), (0, 4.8, -44), 60, 0),
           (END, (6.5, 4.9, -9.2), (0, 4.6, -43), 59, 0)]
SENSOR = 24.0


def camera():
    c = bpy.data.objects.new("MoonCam", bpy.data.cameras.new("MoonCam")); sc.collection.objects.link(c)
    aim = bpy.data.objects.new("MoonAim", None); sc.collection.objects.link(aim)
    c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = SENSOR; c.data.clip_start = .1
    t = c.constraints.new("TRACK_TO"); t.target = aim; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    for f, eye, at, fov, cut in CAMKEYS:
        c.location = r6_rig.M @ Vector(eye); aim.location = r6_rig.M @ Vector(at)
        c.data.lens = (SENSOR / 2) / math.tan(math.radians(fov) / 2)
        c.keyframe_insert("location", frame=f); aim.keyframe_insert("location", frame=f); c.data.keyframe_insert("lens", frame=f)
    cuts = {f for f, *_, cut in CAMKEYS if cut}
    for ob in (c, aim, c.data):
        for fc in curves_of(ob):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT" if round(k.co[0]) in cuts else "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
                if round(k.co[0]) - 1 in cuts or round(k.co[0]) in cuts: k.handle_left_type = k.handle_right_type = "VECTOR"   # a shot's first and last keys take no slope from the shot across the cut
            fc.update()
    # the shakes, keyed as Blender noise on the eye's curves (each its own frame range, fading out): the catch, the punch, the burst
    for fc in curves_of(c):
        if fc.data_path != "location": continue
        for f0, f1, size, fade, seed in ((135, 150, .12, 12, 1), (208, 224, .1, 12, 2), (262, 300, .32, 34, 3)):
            n = fc.modifiers.new("NOISE"); n.scale = 2.2; n.strength = size; n.phase = seed * 7 + fc.array_index * 3
            n.use_restricted_range = True; n.frame_start, n.frame_end = f0, f1; n.blend_in, n.blend_out = 0, fade
    return c


def curves_of(ob):
    act = ob.animation_data.action; out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags: out += list(bag.fcurves)
    return out or list(getattr(act, "fcurves", []))


# ------------------------------------------------------------------ build, check, bake
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 0; sc.frame_end = END
F = new_rig("Fighter", (0, 3, 0), 0)
T = new_rig("Target", (0, 3, -D), 180)
fighter(F); target(T)
for r in (F, T): finish(r)

worst = 0.0
for r in (F, T):
    for f, w in WANT[r.name].items():
        sc.frame_set(f); pm = r6_rig.part_matrices(r)
        worst = max(worst, max(float(np.abs(np.array(pm[p]) - w[p]).max()) for p in S.PARTS))
print("keys read back from the rig: worst difference %.4f" % worst)
assert worst < 0.01, "the rig does not show what was keyed"

cam = camera()
bake = {"Cam": [], "Fov": []}
for f in range(END + 1):
    sc.frame_set(f); C = r6_rig.M.inverted() @ cam.matrix_world
    bake["Cam"].append([round(C[i][3], 4) for i in range(3)] + [round(C[i][j], 5) for i in range(3) for j in range(3)])
    bake["Fov"].append(round(math.degrees(2 * math.atan((SENSOR / 2) / cam.data.lens)), 3))
for r in (F, T):
    rows = []
    for f in range(END + 1):
        sc.frame_set(f); pm = r6_rig.part_matrices(r); rows.append({p: [round(v, 5) for row in pm[p] for v in row] for p in S.PARTS})
    bake[r.name] = rows
json.dump({"fps": 60, "end": END, "D": D, "events": dict(THROW=THROW, CATCH=CATCH, GO=GO, PLANT=PLANT, PUNCH=PUNCH, BURST=BURST, END=END), **bake},
          open(os.path.join(OUT, "bodies.json"), "w"))
print("baked", END + 1, "frames for", list(bake))
# the camera check (Cube Spike's): every 6th frame, each subject's angle off the aim against half the lens, and the eye's speed
flip = np.diag([-1, 1, -1, 1.])
for f in range(0, END + 1, 6):
    C = np.array(bake["Cam"][f]); e = C[:3]; fwd = -C[3:].reshape(3, 3)[:, 2]; half = bake["Fov"][f] / 2
    fp = np.array(bake["Fighter"][f]["Torso"]).reshape(4, 4)[:3, 3] + [0, 3, 0]
    tp = (flip @ np.array(bake["Target"][f]["Torso"]).reshape(4, 4))[:3, 3] + [0, 3, -D]
    Rc = C[3:].reshape(3, 3); th = math.tan(math.radians(half))
    def off(p):  # where a body's chest sits on a 16:9 picture: -1..1 across and up, past 1 = out of frame
        d = Rc.T @ (p - e); return d[0] / (-d[2] * th * 16 / 9), d[1] / (-d[2] * th)
    sp = np.linalg.norm(np.array(bake["Cam"][min(f + 1, END)][:3]) - e)
    print("cam %3d  fighter %5.2f %5.2f  target %5.2f %5.2f  fov %2.0f  speed %.2f" % (f, *off(fp), *off(tp), 2 * half, sp))

# the contact check: the fighter's fist against the front of the target's chest (where the crescent is lodged), through the sink-in
for f in (205, 208, 211, 235, 260):
    fm = np.array(bake["Fighter"][f]["Right Arm"]).reshape(4, 4) @ [0, -1, 0, 1]; fp = fm[:3] + [0, 3, 0]
    T_ = flip @ np.array(bake["Target"][f]["Torso"]).reshape(4, 4); front = (T_ @ [0, 0, -.5, 1])[:3] + [0, 3, -D]
    print("contact %d  fist %s  chest front %s  gap %s" % (f, fp.round(2), front.round(2), (fp - front).round(2)))
if "sheet" in ARGS:
    floor = bpy.data.meshes.new("Floor"); floor.from_pydata([(-30, -70, 0), (30, -70, 0), (30, 20, 0), (-30, 20, 0)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("Floor", floor))
    cam = bpy.data.objects.new("SideCam", bpy.data.cameras.new("SideCam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 66
    cam.location = (40, -29, 6); cam.rotation_euler = (math.radians(90), 0, math.radians(90))
    sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 960, 250
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.world = bpy.data.worlds.new("W"); sc.world.color = (.75, .78, .82)
    os.makedirs(os.path.join(OUT, "sheet"), exist_ok=True)
    for f in range(0, END + 1, int(ARGS[ARGS.index("sheet") + 1]) if len(ARGS) > ARGS.index("sheet") + 1 else 6):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "sheet", "f%03d.png" % f); bpy.ops.render.render(write_still=True)
if "camsheet" in ARGS:  # the picture through the keyed camera, every Nth frame, grey bodies on a floor
    floor = bpy.data.meshes.new("Floor2"); floor.from_pydata([(-60, -90, 0), (60, -90, 0), (60, 30, 0), (-60, 30, 0)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("Floor2", floor)); sc.camera = bpy.data.objects["MoonCam"]
    for z in range(-60, 1, 10):  # floor marks every 10 studs, to read the gap
        m = bpy.data.meshes.new("Mark"); m.from_pydata([(-3, -z - .1, .02), (3, -z - .1, .02), (3, -z + .1, .02), (-3, -z + .1, .02)], [], [(0, 1, 2, 3)])
        sc.collection.objects.link(bpy.data.objects.new("Mark%d" % z, m))
    sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 480, 270
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "RANDOM"
    sc.world = bpy.data.worlds.new("W2"); sc.world.color = (.55, .6, .7)
    os.makedirs(os.path.join(OUT, "camsheet"), exist_ok=True); step = int(ARGS[ARGS.index("camsheet") + 1])
    for f in range(0, END + 1, step):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "camsheet", "f%03d.png" % f); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "moonburst.blend"))
