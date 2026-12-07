"""Thunder Fall, rebuild ATTEMPT 3 (2026-12-06 evening): the effects, written anew from the plan and the two references the owner approved
("Yes, approve both": Marvel Rivals Thor izr3EWAsShg 0:51-0:54, Ampro's Lightning Blasts 5j5GmgJlNNA; the study is in
plans/03 Thunder Fall - retime.md, "The two references, approved and studied"). Not built on attempt 2's fx_thunder.py.
Bodies and camera are keyed in Eclipse ("Thunder in Eclipse.rbxl"); this file reads them and places effects. Layers come from the owner's
library pack lightningblasts.rbxm (the effect Ampro's film shows) and textures already in the library.
Each beat and what it answers:
  launch (30): the floor answers (Thor's bolts round his feet at the launch): the pack's rocks, wind and sparks, a thin ring, a crack.
  cloud (6..): forms slowly and steadily (Ampro 3.5-4.5); flickers inside only in its last 10 frames before the release.
  ball (44..158): ONE steady sphere on the raised fist, growing to about his torso's size by 118, then holding (owner: "consistent ball of
      energy", "on his fist"). No forks and no sky flashes during the charge (Thor's forks are NOT taken: the owner's word on the charge wins).
      No beam from the sky to the fist (the reviewer: never named in the plan).
  release (132): Thor's two-frame radial ray burst from the ball, about 8 frames, and a thin ring. No screen flash.
  strike (157..158): one thin bolt comes down from the cloud to where the fist lands (Ampro: bolts come at the strike).
  contact (158): a round bloom no bigger than his body for about 4 frames (Thor 53.83), then the pack's floor shock: wider than tall,
      arcs crawling over the floor, a few small dark chunks thrown LOW, specks drifting up; faded by about 90 frames. The scorch is a dark
      patch on the floor; smoke only a faint low wisp. No white-out, no flat floor squares with edges, no sky-filling smoke, no blur spike."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse
CLOUD, UP, TOPF, FULL, GO, FLICK, HIT, END = 6, 30, 44, 118, 132, 122, 158, 204
X, D = -460., 17.
PLACE = "Thunder in Eclipse.rbxl"
FOOT = np.array([0, 3., 0])

def actors():
    a, b = eclipse.clip(PLACE, "Fighter")[:END + 1], eclipse.clip(PLACE, "Target")[:END + 1]
    a = a + [a[-1]] * (END + 1 - len(a)); b = b + [b[-1]] * (END + 1 - len(b))
    fly = act.thrown(HIT + 5, (3, 17), up=6, fall=105, spin=90)      # the blow sinks in for five frames before the target leaves the floor
    b = [w if fly(t) is None else {p: fly(t) @ m for p, m in w.items()} for t, w in enumerate(b)]
    return a, b, fly.land

def camera():
    """the camera keyed in Eclipse: the StringValue Workspace.ThunderCam the keying session wrote from Cam.read (x,y,z, nine turn numbers, lens). No shakes added."""
    import rbx
    ws = next(r for r in rbx.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", PLACE))[0] if r.cls == "Workspace")
    v = next(c for c in ws.children if c.name == "ThunderCam").props["Value"]; v = v.decode() if isinstance(v, bytes) else v
    rows = [[float(q) for q in r.split(",")] for r in v.split(";")]; rows = rows + [rows[-1]] * (END + 1 - len(rows))
    return {"CamPart": [[round(q, 4) for q in r[:12]] for r in rows[:END + 1]]}, [r[12] for r in rows[:END + 1]]

def add(S):
    fx, P, A = S.fx, S.P, S.A; E, Gr = fx.E, fx.grow; x = X; I = S.I
    a, b, land = actors(); S.clips["Thunder3Fighter"], S.clips["Thunder3Other"] = act.rows(a), act.rows(b)
    S.clips["Thunder3Cam"], fov = camera()
    fist = lambda t: tuple(float(q) for q in FOOT + (a[t]["Right Arm"] @ [0, -1., 0, 1])[:3])
    FH = fist(HIT)
    # the picture: a slight cool darkening while the cloud is over him, gone after the hit. No flash, no blur spike.
    S.looks["Thunder3"] = dict(Fov=stage.LOOK(*[(t, fov[t]) for t in range(END + 1)]),
        Saturation=stage.LOOK((0, 0), (CLOUD, 0, "Sine InOut"), (CLOUD + 40, -.15), (HIT, -.15), (HIT + 30, 0, "Sine Out"), (END, 0)),
        Contrast=stage.LOOK((0, 0), (CLOUD, 0, "Sine InOut"), (CLOUD + 40, .08), (HIT, .1), (HIT + 30, .04, "Sine Out"), (END, 0)),
        Tint=stage.LOOK((0, (1, 1, 1)), (CLOUD, (1, 1, 1), "Sine InOut"), (CLOUD + 40, (.94, .94, 1)), (HIT + 30, (1, 1, 1), "Sine Out"), (END, (1, 1, 1))))
    cues = {str(CLOUD): ["Cloud"], str(UP): ["Leap"], str(TOPF): ["@Fighter/Right Arm/Ball"], str(FLICK): ["Flicker"], str(GO): ["Release"], str(HIT - 1): ["Bolt"], str(HIT): ["Smash"]}
    s = S.scene("Thunder3", 0, END, cues, CamClip="Thunder3Cam", Look="Thunder3", BloomSize=30, Bloom=.5)
    f = S.rbxw.new("Folder", "Fx", s); P(s, "Cam", (x, 0., 0.) + I)
    me = stage.person(S, s, "Fighter", "Thunder3Fighter", (x, 3., 0.)); stage.person(S, s, "Other", "Thunder3Other", (x, 3., -D), "toward", grey=True)
    at = lambda n, o, size=(1, 1, 1), R=I: P(f, n, (x + o[0], o[1], o[2]) + tuple(R), size)
    GLOW, RING, SMOKE, DOT, RAY = "284205403", "92824085650493", "106849384492572", "13887114225", "14128173698"
    VI = ["e8d8ff", "9a5cff", "3a10b0"]; ASH = ["8c8896", "4a4656"]
    violet = lambda r, g, b: (min(1., .25 * r + .5 * b), .38 * g + .05 * b, b)
    pack = next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/lightningblasts.rbxm"))[0] if r.name == "Thunder")
    shock, clouds = pack.find("ShockImpact"), pack.find("Clouds")
    named = lambda src, *names: [l for l in stage.layers(S, src) if l[2].name in names]
    arm = me.find("Right Arm")

    # ---- launch (30): the floor answers: the pack's rocks, wind and sparks small, a thin ring, a crack under him
    p = at("Leap", (0, .12, 0))
    stage.adapt(S, named(shock, "Rocks", "Wind", "SparkDebris"), A(p, "K"), size=.5, hue=lambda r, g_, b_: violet(r, g_, b_) if b_ > r + .05 else (r, g_, b_))
    E(p, "Ring", RING, .35, Gr(2, 14, .16, .5), ["eae6f4"], B=1, tr=(.25, 1, fx.EVEN), rot=(0, 360), n=1)
    E(p, "Ground", "109477912447315", 2.0, Gr(4, 8, .07, .2), ["8a86a0", "4a4658"], B=1, tr=[(0, 0), (.8, .2), (1, 1)], rot=(0, 360), z=.1)

    # ---- the cloud: the pack's own cloud body, forming slowly and steadily over him; its built-in lightning layers are left out
    c = at("Cloud", (0, 34, -4)); stage.adapt(S, named(clouds, "Smoke2", "Crescents1"), A(c, "K"), size=1.2, hue=violet)
    # ...and a flicker inside it only in the last 10 frames before the release
    q = at("Flicker", (0, 34, -4)); E(q, "Inside", "11381706270", (.12, .25), (10, 14, fx.EVEN), ["d8b8ff", "8a40ff"], B=2, LE=1, rot=(0, 360), ori="FC", disc=True, dir="Front", spd=(2, 10), spread=(8, 180), flip="4x4", n=0, dur=(GO - FLICK) / 60, rate=14, env=3, z=1)

    # ---- the ball: one particle per layer lives from the catch to contact, so it cannot flicker; grows smoothly to FULL, then holds
    life = (HIT - TOPF) / 60; full = (FULL - TOPF) / (HIT - TOPF); g = A(arm, "Ball", (0, -1.3, 0))
    swirl = "".join(ch for ch in str(next(e for _, _, e in stage.layers(S, shock) if e.name == "Charge1").props["Texture"]) if ch.isdigit())
    hold = lambda size, t0=.04: dict(tr=[(0, 1), (t0, size), (.97, size), (1, 1)])
    on = dict(locked=True, ori="FC")
    E(g, "Shell", GLOW, life, [(0, .8), (full, 3.4), (1, 3.5)], ["8a4cff", "4a18c8"], B=1., LE=.8, z=-.2, n=1, **hold(.3), **on)
    E(g, "Swirl", swirl, life, [(0, .5), (full, 2.5), (1, 2.6)], ["c8a8ff", "7a3cf0"], B=1.3, LE=.4, spin=110, z=.1, n=1, **hold(.35), **on)
    E(g, "Core", GLOW, life, [(0, .25), (full, 1.0), (1, 1.05)], ["ffffff", "e0d0ff"], B=2.2, LE=1, z=.4, n=1, **hold(.1), **on)
    E(g, "In", DOT, (.35, .5), [(0, .2), (1, 0)], VI, B=4, LE=.6, ori="FC", spd=(-9, -6), spread=(180, 180), n=0, dur=(FULL - TOPF) / 60, rate=30, env=3, z=.2, locked=True)

    # ---- release (132): Thor's short radial burst of rays from the ball, and one thin ring; no screen flash
    r = A(arm, "Release", (0, -1.3, 0))
    E(r, "Rays", RAY, (.1, .14), [(0, 0), (.25, 2.6), (1, 0)], ["ffffff", "c8b0ff"], B=4, LE=.7, ori="PAR", rot=90, sq=3, spd=(40, 70), spread=(180, 180), drag=6, n=22, env=1.2)
    E(r, "Ring", RING, .2, Gr(1.5, 9, .2, .5), ["ffffff", "c8b0ff"], B=1.6, LE=.4, tr=(.15, 1, fx.EVEN), rot=(0, 360), ori="FC", n=1)

    # ---- strike: one thin bolt from the cloud to where the fist lands, for about 0.15 s
    def line(cc, a0, a1, w, lf):
        fx.beam(cc, "Violet", "12385355989", a0, a1, ((w * 1.6, w * 1.6), (w * 1.2, w * 1.2)), lf, VI[1:], S.tbeam, B=7, LE=.4, z=.2, texlen=.5, speed=7, tr=[(0, .15, 0), (1, .15, 0)], fade=2.)
        fx.beam(cc, "White", "10362243977", a0, a1, ((w, w), (w * .8, w * .8)), lf, ["ffffff", "d8c0ff"], S.tbeam, B=8, LE=.8, z=.5, texlen=1.4, speed=9, tr=[(0, 0, 0), (1, 0, 0)], fade=2.)
    c = at("Bolt", (0, 0, 0)); line(c, A(c, "a", (0, 34, -6)), A(c, "b", (FH[0], .1, FH[2])), .7, .15)

    # ---- contact (158): a bloom no bigger than his body for about 4 frames...
    p = at("Smash", (FH[0], .2, FH[2])); u = A(p, "Up", (0, 1.6, 0))
    E(u, "Bloom", GLOW, .07, Gr(2, 4.5, .3, .6), ["f4ecff", "a060ff"], B=1, LE=.7, tr=[(0, .2), (.5, .4), (1, 1)], ori="FC", z=-1)
    # ...then the pack's floor shock, wider than tall: its crawling arcs, rocks, sparks, wind, crescents, flash and the drifting specks;
    # NOT its flat floor layers (Ground3, Realistic: the straight edges of attempt 2) and NOT its dark Smoke2 (the grey sky)
    q = A(p, "Shock")
    keep = ("Lightning", "Lightning1", "Rocks", "SparkDebris", "Wind", "Crescent", "Flash", "Specs", "Specs1", "Smoke1")
    stage.adapt(S, [l for l in stage.layers(S, shock) if l[2].name in keep], q, size=1.1, hue=lambda r_, g_, b_: violet(r_, g_, b_) if b_ > r_ + .05 else (r_, g_, b_))
    E(q, "Ring", RING, .45, Gr(3, 16, .14, .5), ["ffffff", "d8c8ff"], B=1.4, LE=.3, tr=(.15, 1, fx.EVEN), rot=(0, 360), n=1, env=1)
    # the scorch: a dark patch on the floor that fades; a faint low wisp of dust, no more
    E(q, "Scorch", "109477912447315", 1.6, Gr(4, 9, .05, .2), ["4a4658", "2a2836"], B=1, tr=[(0, 0), (.7, .25), (1, 1)], rot=(0, 360), z=.1)
    E(q, "Wisp", SMOKE, (.8, 1.3), Gr(1.5, 4, .25, .6), ASH, B=1, tr=[(0, .75), (.3, .8), (1, 1)], rot=(0, 360), ori="FC", disc=True, dir="Front", spd=(6, 16), spread=(8, 180), drag=3, flip="4x4", n=8, env=1.5)
    # a few small dark chunks thrown low (Thor 53.92-54.42), out to 4 to 8 studs, never up past his chest
    rng = np.random.RandomState(11)
    for j in range(7):
        e = rng.uniform(0, 6.28); r1, h_, z_ = rng.uniform(4, 8), rng.uniform(1.5, 3.5), float(rng.uniform(.3, .55))
        w = lambda rr, y: (float(np.cos(e)) * rr, y, float(np.sin(e)) * rr)
        l = fx.ribbon(p, "Chunk", [w(.5, 0), w(r1 * .4, h_), w(r1 * .8, h_ * .6), w(r1, -.2)], [], float(rng.uniform(.5, .75)), .2, S.ttrail, A, P)
        k = l.find("Piece"); k.props.update(Transparency=0., Color3uint8=(.3, .29, .33), Material=816); k.props["size"] = (z_, z_ * .7, z_ * .85)

if __name__ == "__main__":
    a, b, land = actors(); act.check(a, "fighter"); act.check(b[:60], "other")
