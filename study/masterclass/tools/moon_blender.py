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
THROW, CATCH, GO, PLANT, PUNCH, BURST, END = 104, 136, 142, 200, 210, 224, 344
PUSH = 3.0                   # how far the crescent pushes the target back while it holds it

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
    # and keeps turning the same way into the run: still on the lead foot, the right foot swings round in front, lands, and it goes
    S.CLIPS["run"] = S.R.Clip(next(x for x in S._tool if str(x.get("id")) == "133027959830755"))
    rw = lambda ph: S.world("run", ph, loop=True)
    # The turn is staged so no key jumps pose: out of the low follow-through it straightens up into the stance while still pivoting
    # (the stance turned on, 134..140), then the run's own push-off frames take over facing the target (143, 147). Pivot on the lead
    # foot all the way; the right foot swings round lifted and comes down in front.
    h0 = S.facing(S.world("ink", 66)); stw = lambda f, hd: (lambda w: S.place(w, turn=facing_to(w, hd)))(st(f))
    k131, k136 = S.place(limb(S.world("ink", 66), "Left Arm", x=-28)), limb(limb(stw(136, h0 - 35), "Right Leg", z=10), "Left Leg", z=-12)
    k134 = limb(limb(S.blend(k131, k136, .6), "Right Leg", z=14), "Left Leg", z=-10)   # the legs held apart while the hips swing round
    turn = [(131, k131, 0), (134, k134, .24), (136, k136, .3), (140, stw(140, h0 - 80), .28),
            (143, stw(143, h0 - 125), .14), (147, S.place(rw(24), turn=facing_to(rw(24), h0 - 170)), 0), (150, S.place(rw(28), turn=-360), 0)]
    # foot-locked in-betweens: every frame from 132 to 149 is the joint-space blend of the two key poses round it, with the pivot foot
    # held on its spot (what a foot lock does in Blender); a curve between keys this different swings the planted foot about
    for f in range(132, 151):
        i = max(j for j in range(len(turn) - 1) if turn[j][0] <= f); (fa, wa, la), (fb, wb, lb) = turn[i], turn[i + 1]
        u = (f - fa) / (fb - fa)                       # no ease per key: the turn flows through its keys without stopping
        w = S.lift(S.blend(wa, wb, u), RF, la + (lb - la) * u)
        w = S.pin(w, LF, LEAD + [0, 0, -.4 * max(0, (f - 143) / 6)])
        key(rig, f, S.move(w, [0, max(0, -3 - min(S.sole(w, l)[1] for l in (LF, RF))), 0]))   # the floor holds the soles up
    # the run: the clip's planted foot travels 0.211 studs a clip frame, so the clip is played at the speed the body travels (no sliding)
    w = S.pin(S.place(rw(28), turn=-360), LF, LEAD + [0, 0, -.4])
    z, ph, f = float(w["Torso"][2, 3]), 29.0, 151
    x0 = float(w["Torso"][0, 3])
    v0 = lambda f: .16 + (.48 - .16) * min(1, (f - 151) / 16) ** .7 if f < 186 else max(.22, .48 - (f - 186) * .025)
    # the run is as long as the gap: scaled so the punch (which steps 1.6 forward and reaches 2.5 past the chest) meets the crescent
    # held at the target's guard (the guard at about -27.5 after the push, the crescent half a stud in front of it)
    want = -(27.5 - .5 - 2.5 - 1.6); k = (want - z) / -sum(v0(g) * 2 for g in range(151, 196, 2)); v = lambda f: v0(f) * k
    while f <= 195:
        z -= v(f) * 2; ph += v(f) * 2 / .211; w = S.place(rw(ph), turn=-360, at=(x0 * (1 - min(1, (f - 145) / 20)), 0, z)); key(rig, f, w); f += 2
    # plant: the punch's stance put down on the foot the run is standing on, and nothing slides from there to the blast. The cocked
    # fist (the shock punch's load, 0..12) is held and burning, then the straight right lands on 210
    S.CLIPS["pun"] = S.R.Clip(next(x for x in S._tool if str(x.get("id")) == "7215056101"))
    pu = lambda i: S.world("pun", i)
    aim = fist_on_line(pu(20)) - 360                    # the whole punch turned so the fist lands straight down the line
    # the plant: the punch's lead (left) foot goes down where the run's chest is (the weight settles a third of a stud back on it), and
    # stays there; from it the punch steps through and the fist meets the back of the crescent held at the guard
    P0 = S.place(pu(2), turn=aim); P0 = move(P0, [w["Torso"][0, 3] - P0["Torso"][0, 3], 0, w["Torso"][2, 3] + .3 - P0["Torso"][2, 3]])
    foot, other = LF, RF; spot = S.sole(P0, LF)
    P = lambda i: S.pin(S.place(pu(i), turn=aim), foot, spot)
    key(rig, 198, S.lift(P(0), LF, .22))                # the lead foot reaches out and comes down on 200
    for i, f in ((2, 200), (6, 202), (10, 204), (12, 205), (15, 207), (18, 209), (20, 210)): key(rig, f, S.lift(P(i), other, {12: .1, 15: .25}.get(i, 0)))
    # the fold: the fist presses into it, the body leaning in behind the arm and shaking with it
    for f, lean, sh in ((214, 6, 1.5), (218, 8, -2), (221, 9, 2.5), (223, 10, -2.5)):
        key(rig, f, limb(upper(P(20), pitch=lean), "Right Arm", z=sh))
    # blown back out of the burst: the game's upright knockback slide, about 9 studs, slowing (the feet slide: that is the move)
    zs = float(P(20)["Torso"][2, 3]); xs = float(P(20)["Torso"][0, 3]); sk = facing_to(S.world("skid", 0), 0) - 360
    for i, f, d in ((3, 228, 2.4), (6, 233, 4.8), (9, 240, 6.9), (12, 248, 8.4), (12, 256, 9.0)):
        key(rig, f, S.place(S.world("skid", i), turn=sk, at=(xs, 0, zs + d)))
    # up out of the slide into the stance (one step, the right foot lifted on the way), then watching the crescents fall: the whole body
    # looks up, the chest lifts and breathes
    end = S.place(S.world("skid", 12), turn=sk, at=(xs, 0, zs + 9.0)); keep = S.sole(end, LF)
    key(rig, 261, S.pin(S.lift(S.place(st(261)), RF, .2), LF, keep))
    for f in (268, 278): key(rig, f, look(S.pin(st(f), LF, keep), tgt + [0, 4, 0]))
    for f, up_, br in ((290, 10, -4), (306, 18, -7), (322, 22, -8), (334, 20, -6), (344, 21, -7)):
        w = upper(S.pin(st(f), LF, keep), pitch=br); w = limb(w, "Head", x=up_); w = limb(w, "Right Arm", x=br * -.8); key(rig, f, w)


# ------------------------------------------------------------------ the target (own space: the fighter 26 studs toward -z)
def target(rig):
    me = np.array([0, 0, -D])
    st = lambda f: S.world("stance", f + 37, loop=True)
    for f in range(0, 110, 12): key(rig, f, look(st(f), me))
    # it sees the moon coming and brings the guard up, a step back into a brace
    bl = lambda i: limb(limb(S.world("block", i), "Right Arm", x=-20, y=-20), "Left Arm", z=14)   # the clip's crossed forearms pulled apart
    key(rig, 112, limb(limb(st(112), "Right Arm", x=-25, y=-25), "Left Arm", z=12))   # the arms rise apart, not through each other
    for i, f in ((4, 116), (10, 124), (18, 131)): key(rig, f, bl(i))
    # the catch on 136, and pushed back 3 studs over the floor, half of it in the first 12 frames, sinking and shaking
    pushes = [(136, 0, 0, 0), (139, .55, 6, 2), (143, 1.1, 4, -2), (148, 1.6, 2, 2.5), (155, 2.1, 0, -2.5), (163, 2.5, -2, 3), (172, 2.75, -3, -3),
              (181, 2.9, -4, 3.5), (190, 2.97, -5, -3.5), (198, 3.0, -5, 4), (205, 3.0, -6, -4)]
    for f, d, lean, sh in pushes:
        w = upper(bl(min(18 + (f - 136) // 4, 60)), pitch=-lean)
        w = limb(limb(w, "Right Arm", z=sh), "Left Arm", z=-sh)
        key(rig, f, move(w, [0, 0, d]))
    # the punch drives the guard in, and the fold holds it there
    hu = lambda i, d, up=0: move(S.world("hurt", i), [0, up, PUSH + d])
    for i, f, d in ((2, 211, .2), (4, 214, .35), (5, 218, .45), (6, 223, .5)): key(rig, f, hu(i, d))
    # thrown on the burst: one arc, about 30 studs back and 7 up, tumbling, then the landing and a slide to a stop
    tu = lambda f: S.world("tumble", f, loop=True)
    z0 = PUSH + .5
    for f, d, h in ((225, .8, .4), (230, 5.5, 3.2), (238, 11.5, 5.8), (246, 17.0, 6.8), (254, 22.0, 5.9), (262, 26.5, 3.4), (269, 29.6, .5)):
        key(rig, f, move(limb(tu(f - 225), "Right Arm", x=-25), [0, h, z0 + d]))   # its right arm kept off the face
    for i, f, d in ((0, 271, 30.2), (6, 278, 32.0), (12, 288, 33.2), (17, 300, 33.6)): key(rig, f, move(S.world("land", i), [0, 0, z0 + d]))
    # it gets up and looks back at the fighter: the stance, rising out of the landing crouch
    home = np.array([0, 0, -D - z0 - 33.6])
    for f in (318, 332, 344): key(rig, f, look(move(st(f), [0, 0, z0 + 33.6]), [0, 0, -D - 30] if f > 318 else home))


# ------------------------------------------------------------------ the camera, keyed on its own timeline (scene space, Roblox studs)
# (frame, eye, aim, vertical lens in degrees, a hard cut after this key). The camera tracks an aim point (Track To); both are keyed,
# Bezier between keys of one shot, constant into a cut. Shots from the plan: 1 over the fighter's shoulder down the whole gap, pushing
# in slowly through the hold; 2 the throw goes past and the camera runs beside the crescent to the catch; 3 wide from the side, both
# bodies and the whole gap for the run; 4 in on the fold; 5 behind the fighter's shoulder, the burst filling the sky as they skid back
CAMKEYS = [(0, (5.2, 3.5, 8.8), (1.0, 4.0, -8), 50, 0), (42, (4.8, 3.3, 7.8), (.9, 4.0, -8), 48, 0), (98, (4.2, 3.1, 6.6), (.7, 4.1, -8), 44, 0),
           (104, (4.4, 3.0, 5.6), (.5, 4.0, -6.5), 48, 0), (106, (4.5, 3.0, 5.3), (.4, 4.0, -7.0), 48, 1),
           (107, (13, 3.2, -3), (0, 3.9, -8), 52, 0), (126, (13.5, 3.4, -13), (0, 3.9, -20), 52, 0),
           (136, (13, 3.4, -19), (0, 3.8, -25.5), 50, 0), (139, (13, 3.4, -19.4), (0, 3.7, -26), 50, 1),
           (140, (21, 4.6, -12.5), (0, 3.2, -14.5), 56, 0), (175, (18.5, 4.3, -16), (0, 3.3, -18.5), 54, 0), (205, (14, 4.0, -20.5), (0, 3.6, -24.5), 50, 1),
           (206, (10.5, 3.9, -21.5), (0, 3.9, -25.3), 46, 0), (223, (10.0, 3.8, -21.9), (0, 3.9, -25.3), 44, 1),
           (224, (16, 3.8, -7), (-2, 5.0, -24), 62, 0), (250, (18.5, 4.2, -3.5), (-2, 6.0, -27), 68, 0), (300, (19, 4.0, -2), (-1.5, 5.4, -29), 64, 0),
           (END, (18.5, 3.8, -1.5), (-1.5, 5.0, -28), 60, 0)]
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
                if round(k.co[0]) - 1 in cuts: k.handle_left_type = k.handle_right_type = "VECTOR"   # a shot's first key takes no slope from the shot before the cut
            fc.update()
    # the shakes, keyed as Blender noise on the eye's curves (each its own frame range, fading out): the catch, the punch, the burst
    for fc in curves_of(c):
        if fc.data_path != "location": continue
        for f0, f1, size, fade, seed in ((136, 150, .12, 12, 1), (210, 222, .08, 10, 2), (224, 262, .32, 34, 3)):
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
