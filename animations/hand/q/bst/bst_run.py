"""The Claw Drag's run, as distance along it at clip frame f (60 a second), from the plan's measured shape (plan 2.2):
the startup 0-6 still; three bites at 6.0, 13.8 and 21.6, each 7.8 frames, 148 studs/s easing (squared) to 30; the
skid from 29.4 at 30 falling in a straight line to the stop at 40.3 (about 10 studs/s left); 30.6 studs in all."""
BITES = (6.0, 13.8, 21.6)
T = 7.8 / 60
SKID0, SKID1 = 29.4, 40.3


def _bite(t):
    t = min(max(t, 0.0), T)
    return 30 * t + 118 * T / 3 * (1 - (1 - t / T) ** 3)


def travelled(f):
    d = 0.0
    for b in BITES:
        d += _bite((f - b) / 60)
    if f > SKID0:
        t = (min(f, SKID1) - SKID0) / 60
        dur = (SKID1 - SKID0) / 60
        d += 30 * t - 10 * t * t / dur
    return d


if __name__ == "__main__":
    for f in (7, 8, 13, 14, 15, 21, 22, 23, 29, 40, 41):
        print(f, round(travelled(f), 2))
