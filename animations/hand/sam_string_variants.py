"""Two test versions of the Samurai M1 string preview (SamString), for the owner to compare with the current one.
Both keep the same poses and the same strike frames (13, 46, 79, 122), so only the RHYTHM differs. Looked at,
never exported (preview=True).

  SamStringHeld     After each strike the sword swings a little past and settles in 8 frames, then the end pose is
                    HELD nearly still (a drift of a few hundredths of a stud) until the next hit starts; the next
                    wind-up arrives fast (4 frames) and is held until the strike. Built from the finding that the
                    reference spends about a quarter of its time near still and ours about 4% (vault: Roblox
                    Animation Guides 8 and 9).
  SamStringStepped  The current string, but each pose is shown for 3 frames (20 a second, like hand-drawn work "on
                    threes" at 60), except two frames either side of every strike, which stay on every frame so the
                    blow itself is not stepped (vault: Guide 7, Lens 2 and 3).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_string_variants.py -- block
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
import sam_string as S  # noqa: E402

STRIKES = []


def still(end):
    """The end pose a moment later: barely different, so a hold reads as still but is not frozen."""
    return S.rest(end, -0.93)


def held_beats():
    beats, frame = [(1, S.READY, "io")], 0
    for number, hit in S.HITS.items():
        finisher = number == 4
        wind_at, held_at, strike_at = (5, 21, 23) if finisher else (4, 11, 13)
        wind, held, strike = frame + wind_at, frame + held_at, frame + strike_at
        STRIKES.append(strike)
        end = hit["end"]
        beats += [(wind, hit["wind"], "out3"), (held, S.deeper(hit["wind"]), "lin"), (strike, hit["cut"], "in2"),
                  (strike + 2, end, "lin"), (strike + 4, S.past(end), "out2"), (strike + 8, end, "io")]
        if finisher:
            beats += [(strike + 20, still(end), "lin")] + S.home(S.E4, strike, True)
        else:
            beats += [(strike + S.NEXT - 1, still(end), "lin")]
            frame = strike + S.NEXT - 1
    return beats


def current_beats():
    beats, frame, strikes = [(1, S.READY, "io")], 0, []
    for number, hit in S.HITS.items():
        moves, strike = S.swing(hit, frame)
        strikes.append(strike)
        beats += moves[:-1] if number == 4 else moves
        frame = strike + S.NEXT - 1
    return beats + S.home(S.E4, strikes[-1], True), strikes


def stepped(chans, first, strikes, step=3, keep=2):
    """Each channel shown on `step`s: the value of the last step boundary, except near a strike."""
    def at(frame):
        if any(abs(frame - s) <= keep for s in strikes):
            return frame
        return frame - ((frame - first) % step)

    out = {}
    for name, keys in chans.items():
        out[name] = (lambda keys, name: lambda f: kit_clip.sample(name, keys, at(f)))(keys, name)
    return out


if __name__ == "__main__":
    beats = held_beats()
    chans, first, last = S.channels(beats)
    names = [(1, "READY")] + [(s, f"HIT {i + 1}") for i, s in enumerate(STRIKES)] + [(last, "READY")]
    print("HELD strikes", STRIKES, "length", last)
    kit_clip.make("SamStringHeld", chans, first, last, names, sheet="sam_string_held", strike=STRIKES[-1],
                  grip=S.GRIP, preview=True)

    beats, strikes = current_beats()
    chans, first, last = S.channels(beats)
    print("STEPPED strikes", strikes, "length", last)
    names = [(1, "READY")] + [(s, f"HIT {i + 1}") for i, s in enumerate(strikes)] + [(last, "READY")]
    kit_clip.make("SamStringStepped", stepped(chans, first, strikes), first, last, names, sheet="sam_string_stepped",
                  strike=strikes[-1], grip=S.GRIP, preview=True)
