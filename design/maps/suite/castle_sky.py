"""MAP 4's SKY as Roblox skybox images (map4s-1, 2026-12-02): light A, a clear tournament day (the owner's pick, 2026-12-02), light A's
colours: one eased gradient on the sine of the height, the horizon's colour carried on below it, never a
split. harbour_sky.py's method and code; only the colours are this map's.

    python castle_sky.py <out folder>      # -> sky_side.png (512, the same on four sides), sky_up.png (512), sky_down.png (16), sky_strip.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harbour_sky  # noqa: E402

# light A's own ramp (castle_look.py LIGHTS["A"]: 214,228,238 / 104,162,224 at 0.22 / 36,88,184 at 0.7) turned from white to blue within
# about 10 degrees in the game: a band over the horizon, the split he never wants (2026-11-26). So the same colours over twice the
# height, the horizon a step bluer, the top a step lighter (the game's contrast deepens it): measured in a play test, map4s-1.
STOPS = ((0.0, (196, 218, 240)), (0.35, (124, 176, 232)), (0.8, (44, 98, 192)))

if __name__ == "__main__":
    harbour_sky.write(os.path.abspath(sys.argv[1]), STOPS)
