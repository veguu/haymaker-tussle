"""A light punch swing heard where the game plays it: in a four-punch string (design/sound_moments.md, the owner's
"Yes, one swing", 2026-12-07). For each candidate it writes one file: the candidate as punches 1, 2 and 3, ONSET
seconds apart, each cut by the next with the game's 0.06 s fade (FxController's one swing voice per body), then the
owner's heavy woosh whole as punch 4. Only the light swing differs between files; each light swing is brought to the
same loudness, LIGHT_DB under the heavy woosh's loudest 0.4 s, so the page compares sounds, not levels.

usage: python tools/swing_strings.py <out dir> <heavy woosh wav> <candidate wav> ...
"""
import os, sys
import numpy as np
import ladder

SR = ladder.SR
# seconds between punches: CombatConfig Timing.Light startup 0.12 + active 0.07 + recovery 0.18 (the config's own
# comment: "the pace between hits ... 0.37 s"). Was 0.30 for round swing_light 2026-12-11 (active left out); the owner
# heard it as "progression is too fast; sounds cut between each other".
ONSET = 0.37
CUT = 0.06  # FxController SWING_CUT_SECONDS
LIGHT_DB = -4.0  # each light swing against the heavy woosh, by loudest-0.4 s loudness (my choice, not measured in game)


def main():
    out, heavy_path, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    heavy = ladder.load(heavy_path)
    target = ladder.loud_hit(heavy) + LIGHT_DB
    step, fade = int(ONSET * SR), int(CUT * SR)
    for f in files:
        x = ladder.load(f)
        x = x * 10 ** ((target - ladder.loud_hit(x)) / 20)
        mix = np.zeros((3 * step + len(heavy), 2))
        for k in range(3):
            seg = x[: step + fade].copy()
            if len(seg) > step:  # cut by the next punch: a linear volume fade, as a Roblox tween on Volume
                n = len(seg) - step
                seg[step:] *= np.linspace(1, 0, n)[:, None]
            mix[k * step : k * step + len(seg)] += seg
        mix[3 * step :] += heavy
        mix *= min(1.0, 0.89 / np.abs(mix).max())
        name = os.path.splitext(os.path.basename(f))[0]
        ladder.save(os.path.join(out, name + ".wav"), mix)
        print(name, "light swing %.2f s long, cut at %.2f s" % (len(x) / SR, min(len(x) / SR, ONSET)))


if __name__ == "__main__":
    main()
