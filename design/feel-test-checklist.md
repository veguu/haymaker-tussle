# Feel test: what to try, and what to mark

For your play test of the flow pass, the cancels and the bots (2026-12-06). Turn the feel recorder on. Press **C**
the moment something feels right, **X** the moment it feels wrong; it saves the last few seconds around the press.
When you're done, tell me "read my marks" (I run `lune run feel_pull`, then `feel_marks`). A mark with a word or two
typed in chat afterwards ("X at the jump one") makes it much faster to find.

Keys today: **M1** punch, **Space** jump, **Shift** dash, **E** attack skill, **Q** mobility skill, **F** block, **G**
ultimate.

Do each block for a minute or two. You don't have to do them in order, and you don't have to mark everything: mark
the moments that surprise you, good or bad.

## 1. The press (the flow pass)

- **Click once, relaxed.** The punch should start as your finger goes down, not when it comes up. Mark X if it ever
  feels late or eaten.
- **Mash M1 a little early during the string.** No click should be lost; the early one goes the moment it can. Mark X
  if a click vanishes.
- **Space at rest.** You jump at once. Mark X if there's a delay.

## 2. Upgrading a punch while it winds up

- **M1, then Space straight after** (inside the punch's wind-up): it becomes the uppercut. Mark X if you get a punch
  and a jump instead, or if the window feels too tight or too loose.
- **M1, then Shift straight after:** it becomes the dash punch. Same marks.
- **Punch, then dash away on purpose, slowly and sloppily:** you should always get a punch, then a dash, never a
  dash punch by accident. Mark X if an accidental dash punch comes out.

## 3. Cutting a landed punch's recovery (the hit-confirm cancels)

These only work when the punch **lands**. A miss still waits its recovery out: that is intended.

- **Land a jab, then Shift at once:** you dash immediately. Then miss a jab and do the same: you wait a moment.
  The difference should feel fair, not random.
- **Land a jab, then Space at once:** you jump immediately. (This one was broken until today: the client threw
  the press away. In my Studio test it jumped after 2 of 5 landed jabs and did nothing after the other 3, cause not
  found yet. Try it several times; mark X every time it does nothing, C every time it works.)
- **Land a jab, then E at once:** the attack skill goes immediately, even inside the punch's cooldown.
- **Land the string's last hit, then dash after them, or E:** the chase should feel like a reward for landing it.
- Mark X if a cancel ever lets you do something that feels like cheating (too strong, unpunishable), and C when a
  cancel makes a sequence feel good.

## 4. The dash's end into a skill

- **Shift, then E about halfway through the dash:** the skill goes at the halfway point and the dash stops there,
  keeping its speed. Try Q too.
- **Shift, then E very early:** the press is remembered and the skill goes at the halfway point.
- Mark X if the cut point feels too early (the dash looks chopped) or too late (the skill feels slow), and say
  which. Halfway is my starting value.

## 5. The bots (Normal level)

- **Stand about 20 studs from the 1v1 bot:** now and then it should dash in, or dash straight into a punch, instead of
  only running at you. My simulation says about twice a minute for dash-ins.
- **Let it land a hit on you:** it should sometimes follow up (carry on the string, dash after you, or jump), not
  always and not never.
- **Fight it near the edge:** after it is launched and lands near the edge, it should sometimes dash back toward the
  middle.
- **A full round of fill bots:** does the round feel alive, or like 23 bodies tapping M1? Mark X at the dull moments.
- Mark X if a bot does something no player could (a move with no wind-up, two moves at once).

## 6. Things I already know are open (no need to mark, but tell me if they bother you)

- **A landed jab leads into any kit skill, and the target can't escape it** if they're in reach (every skill starts
  within the jab's 0.63 s stun). See `design/jab-skill-options.md`.
- **Nothing on screen shows when a cancel is open.** See `design/cancel-cue-plan.md`.
- **There is no combo breaker.** See `design/combo-breaker-options.md`.

## What the recorder can and can't tell me

It records the keys, what each controller accepted or refused and why, the server's answers and the timings. It
can't record what you *expected* to happen, so a one-word note per X helps a lot. It can't judge looks or sound.
