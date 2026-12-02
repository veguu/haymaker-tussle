# SUPERSEDED 2026-12-01 by the one-handed v3 clips (sam_v3_cut1-4.py, sam_v3_guard.py, sam_v3_charged.py). Its .blend
# outputs were moved to superseded_v2/. Running it again would recreate clips with the same names and stop the exporter.
"""The Samurai's M1 string (blueprint agreed 2026-11-30): SamGuard (the ready stance), SamCut1 to SamCut4, and
SamString, a preview of all four thrown in rhythm (looked at, never exported).

  1  slash leftwards   plain, level, at the chest
  2  slash rightwards  the same move back
  3  slash leftwards   plain again, a touch downward
  4  the finisher      a slash rightwards that rises a little, the arms reaching further and a short step in:
                       "just noticeable more than the previous swings so it feels impactful"

"basic m1s must be basic": a small draw back, the hands across the front of the body, the sword ending out on the
far side where the next hit picks it up. No crouch, no hand off the hilt. All hits are aimed at the chest ("the
cut is a little too low, as if they are targetting the legs"). The poses are the agreed stills in sam_poses.py;
this file only says when each part gets to each pose. The body turns a frame before the hands move and the head
follows a frame after.

THE CLOCK IS THE GAME'S (Config/CombatConfig: Timing x the Slayer's ChainWindup and ChainCooldown; the owner on a
string at the old pace: "it flows wayy too fast ... the lack of startup/endlag. those need animations too"):
  plain hit   0.2 s startup (the strike is frame 13), 0.07 s active, 0.28 s endlag: the next hit can start 21
              frames after the strike. The endlag is animated: past the end, back, then the body unwinds and
              sinks and the point dips (REST), which is where the next hit's startup lifts the sword from.
  finisher    0.36 s startup (frame 23), 0.09 s active, 0.52 s endlag: home at the ready by frame 58.
Thrown alone, a plain hit waits in its REST through the chain's window (to 30 frames after the strike), then
carries the sword home. Every clip stays under 1 s, so the exporter keeps every frame.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_string.py -- block|sheet [clip]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP, P  # noqa: E402

READY = P["READY"]
SHIFT = dict(turn=-1, lean=-1, bank=-1, hips=-1, head=1)  # the body leads the sword, the head trails it
NEXT = 21  # frames from a plain strike to the first frame the next hit can start (active 0.07 s + endlag 0.28 s)


def side(pose):
    return 1 if pose["hilt"][0] > 0 else -1


def deeper(wind):
    """The wind held: drawn a little further back while it waits."""
    s, (x, y, z), (bx, by, bz) = side(wind), wind["hilt"], wind["blade"]
    return dict(wind, turn=wind["turn"] - 4 * s, hilt=(x + 0.06 * s, y, z - 0.1), blade=(bx, by, bz - 0.06))


def past(end):
    """The end swung a little past where it will settle."""
    s, (x, y, z), (bx, by, bz) = side(end), end["hilt"], end["blade"]
    return dict(end, turn=end["turn"] - 7 * s, hilt=(x + 0.06 * s, y - 0.02, z - 0.12),
                blade=(bx * 0.92, by, bz - 0.12))


def cock(end):
    """The startup of a hit thrown from the last one's end: the sword is lifted level again and drawn clearly
    further back on its side, the body turning with it, so the eye sees the next slash coming."""
    s, (x, y, z), (bx, by, bz) = side(end), end["hilt"], end["blade"]
    return dict(end, turn=end["turn"] - 12 * s, hilt=(x + 0.1 * s, y + 0.05, z - 0.25),
                blade=(bx * 0.85, by + 0.05, bz - 0.25))


def rest(end, more=0.0):
    """The endlag's low point: the body unwinds a little and sinks, the hands drop and the point dips. The next
    hit's wind lifts the sword level again from here, so the time between two strikes is never still.
    `more`: a little further along the same way, for a hit that is left to wait."""
    s, (x, y, z), (hx, hy, hz), (bx, by, bz) = side(end), end["hilt"], end["hips"], end["blade"]
    k = 1 + more
    return dict(end, turn=end["turn"] + 14 * s * k, lean=end["lean"] + 5 * k, hips=(hx, hy - 0.13 * k, hz),
                hilt=(x * (1 - 0.12 * k), y - 0.4 * k, z + 0.15 * k), blade=(bx, by - 0.45 * k, bz))


E1, E2, E3, W4, E4 = P["1 END"], P["2 END"], P["3 END"], P["4 WIND"], P["4 END"]
C1 = P["1 CUT"]
C2 = dict(C1, hilt=(-0.1, 3.35, 1.3), blade=(0.1, 0, 1))
C3 = dict(C1, lean=10, hilt=(0.1, 3.3, 1.3), blade=(-0.1, -0.05, 1))
C4 = dict(E4, turn=-5, lean=10, bank=0, hips=(0.05, -0.36, 0.2), hilt=(0.0, 3.4, 1.45), blade=(0.08, 0.08, 1),
          l_foot=W4["l_foot"], r_foot=(0.9, 0.25, -0.35, 30), head=(2, -4))
# Lowering the sword from the left: the point drops and it is carried across the front, never through the body.
DOWN = dict(READY, turn=8, hilt=(0.0, 2.6, 0.8), blade=(-0.2, -0.95, -0.2))
# Each hit after the first starts in the REST of the one before: that is the pose it is thrown from.
HITS = {
    1: dict(start=READY, wind=P["1 WIND"], cut=C1, end=E1, at=(8, 11, 13)),
    2: dict(start=rest(E1), wind=cock(E1), cut=C2, end=E2, at=(8, 11, 13)),
    3: dict(start=rest(E2), wind=cock(E2), cut=C3, end=E3, at=(8, 11, 13)),
    4: dict(start=rest(E3), wind=W4, cut=C4, end=E4, at=(13, 21, 23)),
}
BREATH = dict(READY, lean=READY["lean"] + 1.3, hips=(0, -0.245, 0), hilt=(1.25, 2.26, 0.1),
              blade=(0.4, -0.42, -0.8))


def swing(hit, offset=0):
    """A hit's beats up to its REST: [(frame the SWORD gets there, pose, ease)]. Returns them and the strike."""
    wind, held, strike = (frame + offset for frame in hit["at"])
    end = hit["end"]
    return [(wind, hit["wind"], "out2"), (held, deeper(hit["wind"]), "lin"), (strike, hit["cut"], "in2"),
            (strike + 2, end, "lin"), (strike + 5, past(end), "out2"), (strike + 9, end, "io"),
            (strike + NEXT, rest(end), "io")], strike


def home(end, strike, finisher=False):
    """The way back to the ready: a plain hit waits out the chain's window in its REST first."""
    if finisher:
        return [(strike + 35, READY, "io")]
    waited = [(strike + 30, rest(end, 0.15), "lin")]
    if side(end) < 0:
        return waited + [(strike + 37, DOWN, "in2"), (strike + 44, READY, "out2")]
    return waited + [(strike + 44, READY, "io")]


def channels(beats):
    first, last = beats[0][0], beats[-1][0]
    names = sorted({key for _, pose, _ in beats for key in pose})
    out = {}
    for name in names:
        keys = []
        for index, (frame, pose, how) in enumerate(beats):
            inner = 0 < index < len(beats) - 1 and pose is not READY and pose is not DOWN
            keys.append((frame + (SHIFT.get(name, 0) if inner else 0), pose.get(name, kit_clip.DEFAULTS.get(name)), how))
        keys.sort(key=lambda key: key[0])
        out[name] = keys
    return out, first, last


def build(only=None):
    if only in (None, "SamGuard"):
        chans, first, last = channels([(1, READY, "io"), (37, BREATH, "io"), (73, READY, "io")])
        kit_clip.make("SamGuard", chans, first, last, [(1, "READY"), (37, "BREATH")], sheet="sam_guard", loop=True,
                      priority="Idle", grip=GRIP)
    for number, hit in HITS.items():
        if only not in (None, f"SamCut{number}"):
            continue
        moves, strike = swing(hit)
        beats = [(1, hit["start"], "io")] + moves[:-1 if number == 4 else None] + home(hit["end"], strike, number == 4)
        chans, first, last = channels(beats)
        names = [(1, "START"), (hit["at"][0], "WIND"), (strike - 1, "TURN"), (strike, "CUT"), (strike + 1, "THROUGH"),
                 (strike + 2, "END"), (strike + 5, "OVER"), (strike + 9, "SETTLED"), (last, "READY")]
        kit_clip.make(f"SamCut{number}", chans, first, last, names, sheet=f"samcut{number}", strike=strike,
                      grip=GRIP)
    if only in (None, "SamString"):
        # All four in rhythm: each hit starts on the first frame the game lets it.
        beats, frame, strikes = [(1, READY, "io")], 0, []
        for number, hit in HITS.items():
            moves, strike = swing(hit, frame)
            strikes.append(strike)
            beats += moves[:-1] if number == 4 else moves
            frame = strike + NEXT - 1
        beats += home(E4, strikes[-1], True)
        chans, first, last = channels(beats)
        names = [(1, "READY")] + [(s, f"HIT {i + 1}") for i, s in enumerate(strikes)] + [(last, "READY")]
        print("STRING strikes on frames", strikes, "length", last)
        kit_clip.make("SamString", chans, first, last, names, sheet="sam_string", strike=strikes[-1], grip=GRIP,
                      preview=True)


if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 2:] if "--" in sys.argv else []
    build(extra[0] if extra else None)
