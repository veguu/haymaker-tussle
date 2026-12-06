"""Before a sorting page: which candidate IMPACT sounds fall on the side the owner has nearly always marked bad?
  python tools/taste_filter.py <wav ...>        (run from study/masterclass with Blender's python)
From tools/taste_study.py, 2026-12-06 (261 marked sounds, 8 rounds). Only two cuts survived being tested on rounds they had not seen, and only for impacts
(slams, bursts, landings, catches, hits):
  weak low end     sub band under -4.7 dB            kept 10 of 12 good, removed 21 of 42 bad
  late thump       the lows peak AFTER the loudest   kept 12 of 12 good, removed 12 of 42 bad
Nothing general predicted the owner's marks (ranking 0.50 to 0.60 where 0.50 is chance), so this tool only FLAGS; it never scores how good a sound is, and it says
nothing about whooshes, charges or zaps, where there were too few good marks to test a rule. A flagged sound may still go on the page when the pool is small."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder, verdicts as V

for p in sys.argv[1:]:
    n = V.numbers(ladder.load(p)); flags = []
    if n["sub"] < -4.7: flags.append("weak low end (sub %.1f)" % n["sub"])
    if n.get("lows_peak_after_ms", 0) > 0: flags.append("late thump (lows peak %d ms after the loudest)" % n["lows_peak_after_ms"])
    print("%-44s %4.2f s  sub %5.1f  %s" % (os.path.basename(p)[:44], n["seconds"], n["sub"], "FLAG: " + "; ".join(flags) if flags else "ok for an impact"))
