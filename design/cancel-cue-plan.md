# Showing a cancel: design plan

Design plan, 2026-12-06, for your review. Nothing is built. The look and the sound in it are a direction, not
something made: each gets its own reference study before any of it is made, as your rules ask.

## What is missing now, and how to tell

Since today, a punch that **lands** lets you cut its recovery short with a dash, a jump or a kit skill (the hit-confirm
cancel, `CombatConfig.Input.HitCancels`). A plain dash also lets a kit skill cut in from halfway through its flight
(`Input.DashEndCancels`). A punch that misses gets none of this and waits its recovery out.

Nothing on screen or in the sound tells a player any of this. A player who presses Shift after a landed jab dashes at
once; the same press after a miss waits a moment. Without a cue that difference reads as the game being random, not
as a reward for landing the hit. You can see it for yourself: land a jab, dash, then miss a jab and dash. The two
feel different, and nothing explains why. The feel checklist (`design/feel-test-checklist.md`, block 3) asks you to
mark exactly this.

## The first question: can a cue warn you *before* you press?

The obvious design is a flash that says "the window is open, press now". I worked out the windows to see if that can
work, and mostly it can't. These are the times from the moment a hit lands to the moment the recovery would have
ended anyway, from today's numbers in `CombatConfig`:

- after a landed jab, about 0.25 s;
- after a running punch, about 0.29 s;
- after the string's last hit, about 0.45 s;
- for the dash's end, from the halfway point to the dash's end, about 0.35 s.

A person needs about 0.2 s to react to something they see (the usual figure for a simple visual reaction; general
knowledge, not measured here), and more to decide. So a "press now" flash would mostly arrive with too little time
left to act on it. Fighting games teach cancels by rhythm and by the hit itself, not by a "go" light: the hit landing
*is* the cue. In our game the hit already has its own effect and sound (the M1 hit burst), so the player already sees
the moment the window opens. What they don't get is confirmation that the cancel **happened**.

So this plan is about a cue **after** the press, not before it: a small "that was a cancel" callout, so the player
learns which presses were rewarded, plus an optional practice-only display for learning the windows.

## Part 1: the cancel callout (in every match)

When a move cuts a recovery short because of a cancel (the server accepted it as a hit-confirm cancel or a dash-end
cut, not a move that would have been allowed anyway), the player who did it gets a short callout, and nobody else.

**What it looks and sounds like, beat by beat.** On the frame the cancelling move starts, a small glint appears at
the hand that threw the punch, or at the chest for a dash-end cut: one quick sparkle about a third of a stud across
(a starting value), white with a faint tint of the kit's colour, that opens in about 0.05 s and fades over about
0.15 s. It must be smaller and quieter than the hit's own burst, so it never competes with the hit. At the same
moment, one soft, short, dry sound: a light "tick" or a small chime, under 0.1 s, quieter than the punch's hit sound
by a clear margin (a starting value of about a third of its loudness). One sound, never a stack (your rule for
sounds). The tone should be the same for every kit, so it reads as a game rule, not as part of a kit's style.

**Why it helps.** After a few cancels the player connects "land, then press" with the tick, and the miss case (no tick,
a short wait) stops feeling random. It also tells you, while testing, which of your presses were cancels.

**What it is made from (named tools).** The glint comes from the VFX library: a saved sparkle or star texture from VFX
Studio's textures or the library's free textures, through `VfxLibrary` and a new small entry in `src/client/Fx/`. If
nothing in the library fits, I don't make one: I write you a request (a four-point sparkle, white on black, soft
edges, 256 px, one frame). The sound comes from the sound sources that have worked for us (Sonniss-built and
downloads first, see the sound notes), chosen with a ladder as usual, and goes in `SoundBank`. No animation is
needed: the cancelling move's own animation plays as it does now.

**What it needs in the code (no Studio).** The server already decides cancels in `EndlagService` with
`Endlag.cutAt`. The client already knows when it used one (`EndlagController:Cancels`). The callout is cosmetic, so
the client can show it the moment it starts a move that `Cancels` lets through, and drop it if the server refuses the
move (the same take-back path the punch uses). Cosmetic code stays apart from the rules: if the effect or sound fails,
nothing in the fight changes.

## Part 2: a window display for practice only (optional)

For the practice dummies and the feel test only, never in a match: a thin bar under the character's feet or a small
ring on the HUD that fills for the length of an open cancel window after a landed hit, and empties at its end. It is a
learning aid, like a training mode's frame display, not a cue to react to. It would sit behind the same switch as the
other practice displays. I'd only build this if you find the windows hard to learn in the feel test.

## Part 3: if a skill is weakened by the jab-skill rule

If you pick option B in `design/jab-skill-options.md` (a skill thrown into an early string stun launches less), the
player needs to see why. The same callout could then come in two kinds: the normal tick for a full cancel, and a duller
one for a softened skill. That waits for your choice on that paper.

## What must stay as it is

The hit's own burst and sound stay the loudest and biggest thing at contact. The callout never shows for the target or
for onlookers (they already see the move). It never shows for a move that wasn't a cancel, so it stays meaningful. It
changes no timing at all.

## References

There are no references in the library for a cancel callout. The closest I found while writing this are two videos
already in the reference library, `z4n436s3MvQ` and `uD8VGwMVEv8`, which show telegraphs (warnings before an attack),
not cancel cues. They show how a small readable flash sits next to a big hit without fighting it, which is the size
relationship I describe above. The "hit is the cue, confirmation comes after" reasoning is from fighting games in
general (my general knowledge, not a measured study). Before building, I'd look for a Roblox battlegrounds game that
shows something when a combo extends and measure its size against the hit effect.

## Studio and no-Studio steps

No Studio: the client hook, the take-back, a spec for "callout only on a real cancel", choosing the sound by ladder,
picking the texture from the library files. Studio: one visit to judge the glint's size and brightness in play
next to the hit burst (particle looks are judged in Studio, not from stand-ins), then a film at real speed for you.

## What I'm unsure of

- Whether you want any cue at all. Many games show nothing and let the speed of the move be the feedback.
- The glint's size and the sound's loudness are starting values; only play decides them.
- Whether the tint should follow the kit or stay plain white for every kit.

## Questions for you

1. Callout after the press (my suggestion), nothing at all, or a warning before (which, as above, mostly can't work)?
2. Sound and glint, or only one of them?
3. The practice window display: build it now, or only if the feel test shows the windows are hard to learn?

## How you'd judge it (after building Part 1)

Land a jab and dash at once: one small glint at your hand and a soft tick as the dash starts, clearly smaller and
quieter than the hit. Miss a jab and dash: no glint, no tick, and the short wait. Watch someone else cancel: you see
their dash, no glint. In a fast string with cancels, the ticks never pile up into noise.
