"""The guard break, every kit (design/kits/guard_break_blueprint_v1.md, 2026-12-02): GuardBreak (Boxer),
SamGuardBreak, AxeGuardBreak, BowGuardBreak. A guard-breaking hit (the Greataxe's R chop, a heavy slam's centre)
beats a held block: the guard is blown apart into a wide, lopsided shape (one arm high, one out: the vault's R6
study, Guides 3, 5 and 6, from Ryvion GmlnjC0pBqU "Guard Break" and Arczi Vcmoez6BXbk), the body staggers one step
back, hangs open with the head lolling for the whole stun, then scrambles back to the kit's STANCE (the block is
forced down; the server locks it for MissLock). The game plays it at Action4 and stretches it to the real stun
(AnimController:GuardBreak); in the air or a fast slide it plays its legless Run twin.

The beats, at 60 fps on a nominal 36-frame (0.6 s) clip, frames 1 to 37:
  1 BLOCK    the kit's block pose exactly
  4 BURST    the guard blown apart: out of frame 1 with no ease-in; chest open, chin up, the feet not yet moved
  8 CARRY    everything carries past under its own weight; the lean still going back
  10 LIFT    the rear foot off the floor (a catch, not a planned step)
  13 CAUGHT  the rear foot down a little wide, about 0.6 back (0.8 for the axe); the front foot dragged; hips sunk
  20 SAG     the open hold, alive: arms sag under their weight, the head lolls, the body sways
  26 SAG2    the sway back the other way; still open
  31 HAUL    the lead arm hauled in first, the head up and on the opponent; the rear foot stepping back under
  37 STANCE  the kit stance exactly

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/guard_break.py -- block|sheet|video [Clip]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402

EASE_DEFAULT = "io"


def channels(beats):
    """beats: [(frame, pose, ease, name)] -> kit_clip channels (every key a pose's value; absent keys take the
    kit_clip default)."""
    names = sorted({key for _, pose, _, _ in beats for key in pose})
    out = {}
    for name in names:
        out[name] = [(frame, pose.get(name, kit_clip.DEFAULTS.get(name)), how) for frame, pose, how, _ in beats]
    return out


def between(a, b, share, up=0.0):
    """A foot's (right, lift, forward, heading) `share` of the way from a to b, `up` studs off the floor."""
    x, _, f, h = (a[i] + (b[i] - a[i]) * share for i in range(4))
    return (x, up, f, h)


# ---------------------------------------------------------------------------------------------------------------------
# THE BOXER. Block and stance measured from the game's own clips (box_block.blend BlockHold f1; build_clips STANCE_BASE
# with the Guard arms), in this file's stage space. Empty-handed: `hilt` is the right hand's point.
BOX_FEET = dict(r_foot=(0.42, 0, -0.55, 8), l_foot=(-0.27, 0, 0.5, -18))
BOX_BLOCK = dict(BOX_FEET, lean=13, turn=-5, hips=(0, -0.02, -0.06), hilt=(0.4, 3.88, 1.49), blade=(0, -1, 0),
                 l_free=1.0, l_hand=(-0.22, 3.91, 1.83), head=(22, -2))
BOX_STANCE = dict(BOX_FEET, lean=7, turn=-12, hips=(0, 0, 0), hilt=(0.9, 3.87, 1.0), blade=(0, -1, 0),
                  l_free=1.0, l_hand=(-0.34, 3.94, 1.55), head=(3, -4))
# The burst: the stacked forearms blown apart, the lead (left) arm up and out above the head, the rear (right) arm out
# and a little down; the torso twisted away (the left shoulder driven back) and leaning back; the chin snapped up.
BOX_BURST = dict(BOX_BLOCK, lean=-9, turn=12, hips=(0, -0.06, -0.18), hilt=(2.55, 3.05, 0.3),
                 l_hand=(-1.65, 4.95, 0.35), head=(-30, 0))
BOX_CARRY = dict(BOX_BURST, lean=-15, turn=16, hips=(0, -0.1, -0.3), hilt=(2.7, 3.15, 0.0),
                 l_hand=(-1.55, 4.9, 0.05), head=(-36, 2))
BOX_STEP_TO = dict(r_foot=(0.6, 0, -1.35, 14), l_foot=(-0.3, 0, 0.25, -18))
BOX_LIFT = dict(BOX_CARRY, lean=-15, hips=(0, -0.12, -0.42), r_foot=between(BOX_FEET["r_foot"], BOX_STEP_TO["r_foot"], 0.5, 0.3),
                l_foot=between(BOX_FEET["l_foot"], BOX_STEP_TO["l_foot"], 0.4))
BOX_CAUGHT = dict(BOX_CARRY, **BOX_STEP_TO, lean=-7, turn=14, hips=(0, -0.25, -0.6), hilt=(2.6, 2.9, 0.1),
                  l_hand=(-1.6, 4.72, 0.12), head=(-18, 4))
BOX_SAG = dict(BOX_CAUGHT, lean=2, bank=3, turn=11, hips=(0.03, -0.22, -0.56), hilt=(2.4, 2.55, 0.25),
               l_hand=(-1.85, 4.4, 0.25), head=(14, 12), head_off=(0.06, -0.03, 0.03))
BOX_SAG2 = dict(BOX_SAG, lean=4, bank=-2, turn=9, hips=(-0.02, -0.2, -0.52), hilt=(2.3, 2.4, 0.35),
                l_hand=(-1.85, 4.2, 0.4), head=(10, -6), head_off=(-0.04, -0.02, 0.03))
BOX_HAUL = dict(BOX_STANCE, lean=6, turn=-4, hips=(0, -0.08, -0.15), r_foot=between(BOX_STEP_TO["r_foot"], BOX_FEET["r_foot"], 0.6, 0.18),
                l_foot=(-0.27, 0, 0.42, -18), hilt=(1.8, 3.0, 0.6), l_hand=(-0.6, 3.75, 1.3), head=(4, -4))

# ---------------------------------------------------------------------------------------------------------------------
# THE SAMURAI (sam_block.py BLOCK; sam_poses.py READY, the stance SamGuard loops). The blade bar is driven back: the
# sword hand knocked up and back, the blade tipping back over the right shoulder, point up and behind; the bracing left
# hand torn off the blade and flung out low to the left, open.
SAM_GRIP = 0.76
SAM_FEET = dict(l_foot=(-0.6, 0, 1.15, -5), l_knee=(0, 0.15, 0.6), r_foot=(0.8, 0, -1.05, 35), r_knee=(0.05, 0, -0.1))
SAM_BLOCK = dict(turn=-6, lean=5, hips=(0.0, -0.32, -0.05), hilt=(1.3, 3.0, 1.5), blade=(-0.98, 0.13, 0.1),
                 edge=(0, -0.35, 1), l_free=1.0, l_hand=(-1.0, 3.3, 1.42), l_foot=(-0.65, 0, 1.15, -5),
                 l_knee=(0, 0.2, 1.0), r_foot=(0.8, 0, -1.05, 35), r_knee=(0.05, 0, -0.1), head=(7, 0),
                 head_off=(0, -0.04, 0.08), l_grip=0.5)
SAM_READY = dict(SAM_FEET, l_grip=0.5, turn=-25, lean=6, hips=(0, -0.2, 0), hilt=(1.25, 2.3, 0.1),
                 blade=(0.4, -0.45, -0.8), edge=(0, -1, 0), l_free=0.0, l_hand=(0, 0, 0), head=(3, 0),
                 head_off=(0, 0, 0))
SAM_BURST = dict(SAM_BLOCK, turn=12, lean=-5, hips=(0, -0.36, -0.16), hilt=(1.95, 4.55, 0.15),
                 blade=(0.3, 0.6, -0.74), edge=(0, -0.6, -0.8), l_hand=(-2.15, 2.8, 0.6), head=(-24, 0),
                 head_off=(0, 0, 0))
SAM_CARRY = dict(SAM_BURST, turn=15, lean=-9, hips=(0, -0.38, -0.25), hilt=(2.05, 4.7, -0.15),
                 blade=(0.38, 0.45, -0.81), l_hand=(-2.2, 2.65, 0.45), head=(-30, 2))
SAM_STEP_TO = dict(r_foot=(0.9, 0, -1.65, 38), l_foot=(-0.62, 0, 0.95, -5))
SAM_LIFT = dict(SAM_CARRY, lean=-10, hips=(0, -0.4, -0.35), r_foot=between(SAM_BLOCK["r_foot"], SAM_STEP_TO["r_foot"], 0.5, 0.3),
                l_foot=between(SAM_BLOCK["l_foot"], SAM_STEP_TO["l_foot"], 0.4))
SAM_CAUGHT = dict(SAM_CARRY, **SAM_STEP_TO, turn=13, lean=-4, hips=(0.04, -0.5, -0.45), hilt=(1.95, 4.45, -0.2),
                  blade=(0.45, 0.2, -0.87), l_hand=(-2.15, 2.45, 0.45), head=(-14, 4))
SAM_SAG = dict(SAM_CAUGHT, turn=11, lean=2, bank=3, hips=(0.06, -0.48, -0.42), hilt=(1.85, 4.1, -0.1),
               blade=(0.5, -0.05, -0.86), l_hand=(-2.05, 2.25, 0.5), head=(12, 12), head_off=(0.06, -0.03, 0.03))
SAM_SAG2 = dict(SAM_SAG, turn=9, lean=4, bank=-2, hips=(0.02, -0.46, -0.4), hilt=(1.8, 3.9, -0.02),
                blade=(0.5, -0.2, -0.84), l_hand=(-2.05, 2.15, 0.6), head=(8, -6), head_off=(-0.04, -0.02, 0.03))
SAM_HAUL = dict(SAM_READY, turn=-12, lean=5, hips=(0, -0.28, -0.12), hilt=(1.65, 2.6, 0.45), blade=(0.45, -0.3, -0.84),
                l_free=0.55, l_hand=(-1.1, 2.4, 0.7), r_foot=between(SAM_STEP_TO["r_foot"], SAM_FEET["r_foot"], 0.6, 0.18),
                l_foot=(-0.6, 0, 1.07, -5), head=(4, -3))

# ---------------------------------------------------------------------------------------------------------------------
# THE GREATAXE (axe_v2.py B_HOLD; READY, the stance AxeGuard loops). The haft is driven up toward vertical and the heavy
# head swings back over the right shoulder; the left hand loses the haft and is flung out left; the right arm is dragged
# up and back by the head. The heaviest kit: the longest step (0.8), the deepest sink, the slowest haul.
AXE_GRIP = 1.7
AXE_FEET = dict(l_foot=(-0.75, 0, 1.2, -10), l_knee=(0, 0.15, 0.6), r_foot=(0.95, 0, -1.1, 38), r_knee=(0.05, 0, -0.1))
AXE_TWO = dict(l_free=0.0, l_grip=1.2, l_beside=0.3)
AXE_BLOCK = dict(AXE_FEET, **AXE_TWO, turn=-12, lean=6, hips=(0, -0.32, -0.05), hilt=(0.6, 3.05, 1.25),
                 blade=(0.65, 0.72, 0.12), edge=(0, 0, 1), l_hand=(0, 0, 0), head=(7, 0), head_off=(0, -0.04, 0.08))
AXE_READY = dict(AXE_FEET, **AXE_TWO, turn=-20, lean=5, hips=(0, -0.3, 0), hilt=(0.8, 2.85, 0.9),
                 blade=(0.12, 0.55, -0.83), edge=(0, -1, 0), head=(2, 0), head_off=(0, 0, 0))
AXE_READY.update(l_free=1.0, l_hand=(-0.9, 2.35, 0.7))
AXE_BURST = dict(AXE_BLOCK, turn=8, lean=-4, hips=(0, -0.38, -0.16), hilt=(1.55, 4.3, 0.55), blade=(0.25, 0.88, -0.4),
                 edge=(0, 0, 1), l_free=1.0, l_hand=(-2.1, 2.45, 0.8), head=(-24, 0), head_off=(0, 0, 0))
AXE_CARRY = dict(AXE_BURST, turn=12, lean=-8, hips=(0, -0.42, -0.28), hilt=(1.75, 4.45, 0.2), blade=(0.35, 0.62, -0.7),
                 l_hand=(-2.15, 2.3, 0.35), head=(-30, 2))
AXE_STEP_TO = dict(r_foot=(1.1, 0, -1.9, 40), l_foot=(-0.77, 0, 0.92, -10))
AXE_LIFT = dict(AXE_CARRY, lean=-9, hips=(0, -0.45, -0.42), r_foot=between(AXE_FEET["r_foot"], AXE_STEP_TO["r_foot"], 0.5, 0.32),
                l_foot=between(AXE_FEET["l_foot"], AXE_STEP_TO["l_foot"], 0.4))
AXE_CAUGHT = dict(AXE_CARRY, **AXE_STEP_TO, turn=11, lean=-2, hips=(0.04, -0.62, -0.6), hilt=(1.75, 4.25, 0.05),
                  blade=(0.42, 0.32, -0.85), l_hand=(-2.05, 2.15, 0.2), head=(-12, 4))
AXE_SAG = dict(AXE_CAUGHT, turn=9, lean=5, bank=3, hips=(0.06, -0.6, -0.56), hilt=(1.65, 3.95, 0.1),
               blade=(0.45, 0.12, -0.88), l_hand=(-1.9, 2.0, 0.25), head=(13, 12), head_off=(0.06, -0.03, 0.03))
AXE_SAG2 = dict(AXE_SAG, turn=7, lean=7, bank=-2, hips=(0.02, -0.58, -0.54), hilt=(1.6, 3.8, 0.15),
                blade=(0.45, 0.05, -0.89), l_hand=(-1.8, 1.95, 0.35), head=(9, -6), head_off=(-0.04, -0.02, 0.03))
AXE_HAUL = dict(AXE_READY, turn=-8, lean=8, hips=(0, -0.42, -0.25), hilt=(1.3, 3.4, 0.6), blade=(0.25, 0.5, -0.83),
                l_hand=(-1.4, 2.5, 0.75), r_foot=between(AXE_STEP_TO["r_foot"], AXE_FEET["r_foot"], 0.55, 0.15),
                l_foot=(-0.76, 0, 1.08, -10), head=(5, -3))

# ---------------------------------------------------------------------------------------------------------------------
# THE ARCHER (bow_v2.py BLOCK; GUARD, the stance BowGuard loops). The bow arm knocked up and out, the stave turning back
# toward upright as it goes (bow_roll 88 -> about 30); the tucked drawing fist flung back and out to the right, low. The
# lightest kit: the quickest burst and the biggest twist. The bow is never flipped (the owner's hold, 2026-11-30).
BOW_FEET = dict(l_foot=(-0.7, 0, 1.15, -12), l_knee=(0, 0.15, 0.5), r_foot=(0.85, 0, -1.0, 40), r_knee=(0.05, 0, -0.1))
BOW_BLOCK = dict(BOW_FEET, turn=-10, lean=6, hips=(0, -0.32, -0.05), l_hand=(-0.45, 3.75, 1.7), bow_roll=88, r_on=0.0,
                 r_hand=(0.4, 3.6, 0.7), r_from=(0, -0.15, 0.1), head=(7, 0), head_off=(0, -0.04, 0.08))
BOW_GUARD = dict(BOW_FEET, turn=-25, lean=4, hips=(0, -0.25, 0), l_hand=(-1.55, 3.0, 1.6), bow_roll=-22, r_on=0.0,
                 r_hand=(0.6, 2.2, 0.55), r_from=(0, 0, 0), head=(2, 0), head_off=(0, 0, 0))
BOW_BURST = dict(BOW_BLOCK, turn=15, lean=-6, hips=(0, -0.36, -0.16), l_hand=(-1.65, 4.5, 0.5), bow_roll=40,
                 r_hand=(2.35, 2.95, -0.35), r_from=(-0.2, 0.05, -0.25), head=(-24, 0), head_off=(0, 0, 0))
BOW_CARRY = dict(BOW_BURST, turn=19, lean=-10, hips=(0, -0.38, -0.25), l_hand=(-1.7, 4.55, 0.2), bow_roll=30,
                 r_hand=(2.5, 2.9, -0.65), r_from=(0, 0, 0), head=(-30, 2))
BOW_STEP_TO = dict(r_foot=(0.95, 0, -1.6, 42), l_foot=(-0.72, 0, 0.95, -12))
BOW_LIFT = dict(BOW_CARRY, l_hand=(-1.68, 4.5, 0.25), lean=-11, hips=(0, -0.4, -0.35), r_foot=between(BOW_FEET["r_foot"], BOW_STEP_TO["r_foot"], 0.5, 0.3),
                l_foot=between(BOW_FEET["l_foot"], BOW_STEP_TO["l_foot"], 0.4))
BOW_CAUGHT = dict(BOW_CARRY, **BOW_STEP_TO, turn=17, lean=-5, hips=(0.04, -0.48, -0.45), l_hand=(-1.7, 4.4, 0.2),
                  bow_roll=28, r_hand=(2.4, 2.7, -0.5), head=(-14, 4))
BOW_SAG = dict(BOW_CAUGHT, turn=14, lean=2, bank=3, hips=(0.06, -0.46, -0.42), l_hand=(-1.7, 4.05, 0.35), bow_roll=24,
               r_hand=(2.2, 2.4, -0.3), head=(12, 12), head_off=(0.06, -0.03, 0.03))
BOW_SAG2 = dict(BOW_SAG, turn=12, lean=4, bank=-2, hips=(0.02, -0.44, -0.4), l_hand=(-1.65, 3.85, 0.55), bow_roll=20,
                r_hand=(2.1, 2.3, -0.15), head=(8, -6), head_off=(-0.04, -0.02, 0.03))
BOW_HAUL = dict(BOW_GUARD, turn=-14, lean=4, hips=(0, -0.3, -0.12), l_hand=(-1.6, 3.35, 1.3), bow_roll=-10,
                r_hand=(1.3, 2.35, 0.2), r_foot=between(BOW_STEP_TO["r_foot"], BOW_FEET["r_foot"], 0.6, 0.18),
                l_foot=(-0.7, 0, 1.08, -12), head=(4, -3))


def beats(block, burst, carry, lift_, caught, sag, sag2, haul, stance):
    """The shared timing (see the module notes). The burst leaves frame 1 at full speed and settles into 4."""
    return [(1, block, "io", "BLOCK"), (4, burst, "out3", "BURST"), (8, carry, "out2", "CARRY"),
            (10, lift_, "io", "LIFT"), (13, caught, "in2", "CAUGHT"), (20, sag, "io", "SAG"),
            (26, sag2, "io", "SAG2"), (31, haul, "io", "HAUL"), (37, stance, "io", "STANCE")]


CLIPS = {
    "GuardBreak": (beats(BOX_BLOCK, BOX_BURST, BOX_CARRY, BOX_LIFT, BOX_CAUGHT, BOX_SAG, BOX_SAG2, BOX_HAUL, BOX_STANCE),
                   dict(weapon=None)),
    "SamGuardBreak": (beats(SAM_BLOCK, SAM_BURST, SAM_CARRY, SAM_LIFT, SAM_CAUGHT, SAM_SAG, SAM_SAG2, SAM_HAUL, SAM_READY),
                      dict(weapon="samurai_katana", grip=SAM_GRIP, part="HT_Weapon_SamuraiKatana")),
    "AxeGuardBreak": (beats(AXE_BLOCK, AXE_BURST, AXE_CARRY, AXE_LIFT, AXE_CAUGHT, AXE_SAG, AXE_SAG2, AXE_HAUL, AXE_READY),
                      dict(weapon="greataxe_axe", grip=AXE_GRIP, part="HT_Weapon_GreataxeAxe")),
    "BowGuardBreak": (beats(BOW_BLOCK, BOW_BURST, BOW_CARRY, BOW_LIFT, BOW_CAUGHT, BOW_SAG, BOW_SAG2, BOW_HAUL, BOW_GUARD),
                      dict(bow=True)),
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, (clip_beats, kw) in CLIPS.items():
        if only and name != only:
            continue
        kit_clip.make(name, channels(clip_beats), 1, clip_beats[-1][0], [(f, n) for f, _, _, n in clip_beats],
                      sheet="guardbreak_" + name.lower(), priority="Action4", views=("zoom", "side", "front"),
                      check=None, **kw)
