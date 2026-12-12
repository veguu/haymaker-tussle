"""Cross Burn, remade 2026-12-06 (plans/02 Cross Burn - remake.md): run through someone, stand still, and a burning X opens behind.
ONE reference: the owner's DoubleFireSlash download (Marcid's Ashina Cross). Its own Dash, Up and Down groups are placed untouched; its own
flame emitters, made small, burn on the forearm; its own floor slash, made small, is the mark. Bodies and camera are keyed in Eclipse
("Cross in Eclipse.rbxl"); this file only reads them (the camera from the StringValue CrossCam that Cam.read wrote)."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse
HOLD, PASS, CUT1, CUT2, SKID, FIST, XUP, XDOWN, THROW, END = 24, 80, 85, 88, 90, 160, 162, 172, 176, 300
X, Z, D = 700., 500., 9.5                   # -1000 stood 40 studs from Tidal Heel (its actors showed behind) and -1300 is off the floor (+-1024)
PLACE = "Cross in Eclipse.rbxl"
SRC = os.path.expanduser("~/Downloads/DoubleFireSlashVFXOSBy@Marcid.rbxl")
def actors():
    a, b = eclipse.clip(PLACE, "Fighter")[:END + 1], eclipse.clip(PLACE, "Target")[:END + 1]
    b = b + [b[-1]] * (END + 1 - len(b)); a = a + [a[-1]] * (END + 1 - len(a))
    return a, b                                    # the throw (from THROW, once both slashes have landed) is keyed in Eclipse too
def camera():
    import rbx
    ws = next(r for r in rbx.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", PLACE))[0] if r.cls == "Workspace")
    v = next(c for c in ws.children if c.name == "CrossCam").props["Value"]; v = v.decode() if isinstance(v, bytes) else v
    rows = json.loads(v)[:END + 1]; return {"CamPart": [r[:12] for r in rows]}, [r[12] for r in rows]
def add(S):
    fx, P, A = S.fx, S.P, S.A; E, Gr = fx.E, fx.grow; x = X; I = S.I
    a, b = actors(); S.clips["CrossFighter"], S.clips["CrossOther"] = act.rows(a), act.rows(b); S.clips["CrossCam"], fov = camera()
    L = stage.LOOK
    S.looks["CrossBurn"] = dict(Fov=L(*[(t, fov[t]) for t in range(END + 1)]),
        Saturation=L((0, 0), (PASS, 0), (FIST, -.12, "Sine InOut"), (XUP, -.12), (XUP + 1, .12, "Quad Out"), (XUP + 40, .05, "Sine InOut"), (END, 0)),
        Brightness=L((0, 0), (PASS, 0), (FIST, -.05, "Sine InOut"), (XUP, -.05), (XUP + 1, .08, "Quad Out"), (XUP + 8, 0, "Sine InOut"), (END, 0)),
        Contrast=L((0, 0), (FIST, .08, "Sine InOut"), (XUP, .1), (XUP + 2, .16, "Quad Out"), (END, .04)), Tint=L((0, (1, 1, 1)), (END, (1, 1, 1))), Blur=L((0, 0), (XUP, 0), (XUP + 1, 5, "Sine Out"), (XUP + 8, 0)))
    cues = {"18": ["@Fighter/Right Arm/Burn", "@Fighter/Left Arm/Burn"], str(PASS): ["Dash"], str(CUT1): ["@Other/Torso/Mark"], str(XUP): ["Up", "XUp", "XDown"], str(XDOWN): ["Down"]}
    s = S.scene("CrossBurn", 90, END, cues, CamClip="CrossCam", Look="CrossBurn"); f = S.rbxw.new("Folder", "Fx", s); P(s, "Cam", (x, 0., 0.) + I)
    me = stage.person(S, s, "Fighter", "CrossFighter", (x, 3., 0.)); them = stage.person(S, s, "Other", "CrossOther", (x, 3., -D), "toward", grey=True)
    src = S.rbx.load(SRC)[0]; ws = next(r for r in src if r.cls == "Workspace"); gh = tuple(ws.find("SekiroGuy").find("HumanoidRootPart").props["CFrame"])
    face = gh[3:]                                                                    # his fighter faced -z, as ours do here
    # the X is turned about the vertical so our camera sees it from where the study's side camera stood (9 right, 13 in front
    # of his fighter): from there his two slashes are long diagonal bands that cross. Seen from his own camera (front left,
    # above) they read as a ring of fire, not an X (take 3), and left unturned they cut along the line through our fighter
    row = S.clips["CrossCam"]["CamPart"][XUP + 2]
    th = np.arctan2(row[0], row[2] + D) - np.arctan2(9., -13.); c, n = float(np.cos(th)), float(np.sin(th))
    R = (c, 0., n, 0., 1., 0., -n, 0., c)
    q = S.rbxw.clone(ws.find("Dash"), f); q.name = "Dash"; q.props["Name"] = "Dash"; fx.move(q, gh, (x, 3., 0.) + face)
    for k in q.walk():
        k.children = [c for c in k.children if c.cls not in ("Script", "LocalScript")]
        if k.cls in ("Part", "MeshPart"): k.props.update(Anchored=True, CanCollide=False, CanQuery=False, CanTouch=False)
    # the X at 0.72 of his size, 1.5 studs behind the target and drawn 3 studs further back (ZOffset), as in the first Cross Burn
    # the owner liked: at full size its 20-stud slashes reach our fighter 9.4 studs away and burned over the fighter instead of behind.
    # His floor part is set on the ground on its own (scaled with the rest it would float 0.8 studs up)
    # without his sword cuts: the owner, on the take with the drawn X, "i dont think the sword slice vfx is fitting for the cross,
    # looks skewed". Left: the fire round the body, the rings, smoke, rocks, flakes and the floor burn
    K, mid = .72, (x, 3.6, -D + 1.5); SLICE = ("Shaded Slash 17", "Glowing Blurred Slash", "Chromatic Shaded Slash", "s3", "s4", "s5", "s6", "Spec", "Beam Slash 1", "Beam Slash 2")
    for name in ("Up", "Down"):
        g = ws.find(name); q = S.rbxw.new("Folder", name, f)
        stage.place(S, [k for k in g.children if k.name != "Floor"], q, gh[:3], mid, R=R, size=K, z=-3., skip=SLICE)
        stage.place(S, [k for k in g.children if k.name == "Floor"], q, gh[:3], (mid[0], gh[1] * K, mid[2]), R=R, size=K, z=-3.)
    # the X itself, drawn as in the first Cross Burn (owner: "theres no X the old one was better"): the same file's beams, a dark
    # one under two bright ones, crossed on the target's chest and turned to face the camera; both strokes at once (owner: "the 2 slashes should be simultaneous not 1 by one"); the dark one dies with the colour (0.48 s) instead of hanging on after it
    l = float(np.hypot(row[0], row[2] + D)); bx, bz = row[0] / l, (row[2] + D) / l; Rc = (bz, 0., bx, 0., 1., 0., -bx, 0., bz)
    for name, k in (("XUp", 1), ("XDown", -1)):
        # crossed on the chest: while the X burns the torso stands 0.5 in front of the root (owner: "the X doesnt seem centered on the torso")
        c = P(f, name, (x, 3.2, -D - .5) + Rc); a0, a1 = A(c, "a", (-8.5 * k, -7.35, 0)), A(c, "b", (8.5 * k, 7.35, 0))
        fx.beam(c, "Edge", "13821091893", a0, a1, ((7.5, 1), (5.0, 0)), .48, ["180402", "0a0201"], S.tbeam, B=0, LE=0, z=3.2, texlen=1, speed=4, tr=[(0, 1, 0), (.12, 0, 0), (.85, 0, 0), (1, 1, 0)], fade=1.6)
        fx.beam(c, "Fire", "13821091893", a0, a1, ((6.0, .6), (4.2, 0)), .52, ["ff2a08", "ff6a20"], S.tbeam, B=5, LE=.1, z=3.9, texlen=1, speed=6, tr=[(0, 1, 0), (.15, 0, 0), (.8, 0, 0), (1, 1, 0)], fade=1.5)
        fx.beam(c, "Hot", "12991508490", a0, a1, ((2.6, 0), (1.8, 0)), .3, ["fff0d0", "ffb060"], S.tbeam, B=6, LE=.6, z=4.2, texlen=1, speed=8, tr=[(0, 1, 0), (.2, 0, 0), (.75, 0, 0), (1, 1, 0)], fade=1.5)
    # his own dash flames on BOTH forearms through the held stance (the cross is made with both arms), slow so they cling to the
    # arms instead of flying off, and growing: a small lick from the stance, then a bigger, denser one joins halfway through the hold
    fire = ws.find("Dash").find("DashFire"); firs = [l for l in stage.layers(S, fire) if l[2].name == "Fir"][:4]
    for arm in ("Right Arm", "Left Arm"):
        burn = A(me.find(arm), "Burn", (0, -.6, 0))
        for size, rate, start in ((.4, .7, 18), (.5, 1., 46)):
            k = len(burn.children); stage.adapt(S, firs, burn, size=size, speed=.12, life=1.6)
            for e in burn.children[k:]:
                e.props["Rate"] = float(e.props["Rate"]) * rate; e.props["LockedToPart"] = False
                e.props["AttributesSerialize"] = S.rbxw.attrs(EmitCount=1, EmitDelay=(start - 18) / 60, EmitDuration=(PASS - start) / 60)
    # his own floor slash, small, crossed on the chest, getting brighter until the fist closes. His floor mark is two layers:
    # a dark scorch (a smear with a clear background) and a bright line on an opaque black square that only works as added
    # light. Laid the same way here, the line glows inside the burn; on the bare white chest added light would vanish
    slashes = {float(e.props["LightEmission"]) > 1: e.props["Texture"].split("=")[-1].split("/")[-1] for e in ws.find("Up").find("Floor").walk() if e.cls == "ParticleEmitter" and e.name == "Slash"}
    m = A(them.find("Torso"), "Mark", (0, 0, -.55)); life = (XUP - CUT1) / 60
    for nm, r in (("A", 40), ("B", -40)):
        E(m, "Burn" + nm, slashes[False], life, [(0, .4), (.06, 2.6), (1, 3.0)], ["000000", "1a0804"], B=1, LE=0, tr=[(0, .9), (.3, .6), (1, .35)], rot=r + 90, locked=True, ori="FC", z=.9)
        E(m, nm, slashes[True], life, [(0, .3), (.08, 2.4), (1, 2.8)], ["ffd090", "ff5a20"], B=4, LE=1, tr=[(0, .95), (.35, .8), (.65, .5), (.85, .15), (1, 0)], rot=r, locked=True, ori="FC", z=1)
    S.shift(f, (0., 0., Z)); [S.shift(k, (0., 0., Z)) for k in s.children if k.name in ("Cam", "Fighter", "Other")]
if __name__ == "__main__":
    a, b = actors(); act.check(a, "fighter"); act.check(b[:THROW], "other"); print("frames", len(a))
