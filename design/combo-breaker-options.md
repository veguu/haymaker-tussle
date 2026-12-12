# A way out of a combo: options

Options paper, 2026-12-06. Nothing here is built. Whether the game wants a combo breaker at all is your call; once you
pick, I write the full plan for that option (with its look and sound planned separately, from references).

## What stops a combo today

There is no button that gets you out, but several rules already end combos:

- **The string's rest.** After a string's last hit, the attacker can't punch again for about a second
  (`StringRestSeconds`, design/cooldowns-plan.md). So a second string can't follow the first at once.
- **The knock lock has a ceiling.** After a launch you can't dash or jump until the knock fades under
  `Knock.FreeSpeed`, but never longer than 0.9 s (`Knock.MaxSeconds`). Holding against the knock frees you sooner.
- **You steer while sliding.** A/D steer the bumper-car slide, which is already a partial answer to a ring-out.
- **Cooldowns on every cancel.** The dash (1.8 s), the jump and each kit skill (6 to 9 s) can't loop; the balance spec
  now tests this.
- **Block and counter.** F blocks; M1 just before a hit lands counters it. Neither works while you're stunned.

What is *not* covered: while you are inside a string's stun (0.63 s per hit, topped up by each hit), you can do
nothing at all. That is by design: the string is meant to hold together. A full string plus a kit skill (see
`design/jab-skill-options.md`) is a guaranteed sequence from the first jab to a launch.

## What other games do (research, with its source)

- **TSB** has an evasive: Q while ragdolled gets you out (the vault's
  `32 Case Studies of Top Roblox Games/Case Study - The Strongest Battlegrounds.md`, from TSB's published controls).
  Its warning, from the same note: "Combos with no escape. TSB includes an evasive while ragdolled; without one,
  veterans lock out new players."
- The vault's genre playbook (`10 Game Design and Genres/Genre Playbook - Battlegrounds and Arena Fighters.md`, "Combo
  design and escape"): "many fighters give an escape on a long cooldown (or costing part of a meter) that works while
  in hitstun. It turns 'I lost to a combo' into 'I spent my escape too early'."
- From my general knowledge, not measured for this paper: in TSB the evasive has a bar that refills over time, and
  using it puts you out of the combo with a short dash. Fighting games call the meter version a "burst".

## The question that matters most here

Haymaker Tussle is a **ring-out** game, not a health-bar game. A combo isn't damage, it's position: the danger is
being carried to the edge and launched off. So the key choice is **what the escape breaks out of**:

1. Only the **stun** of a string (you stop taking hits, but a launch already under way still carries you), or
2. The **launch** too (you can stop yourself flying off the edge).

If it breaks launches, every ring-out can be undone, and the game's main way to win gets much weaker. If it only
breaks stuns, it ends a string early but leaves ring-outs earned. **I recommend (1): stun only.**

## The options

**A. No breaker.** Keep what's there and watch it in play. It's the cheapest, and the feel test will show whether
strings into skills feel like a lock-out. Good if you think the string is short enough already (four hits, about
1.4 s from the first jab to the last hit).

**B. An evasive on a cooldown.** Press **Shift while stunned** and you burst a short distance out (a starting value
of 8 studs, about half a dash), your stun ends, and for a moment you can't be hit (0.25 s). It has a long cooldown
of its own (a starting value of 20 s), separate from the dash's. It's on Shift because Shift already means "get out
of here", so nothing new to learn. It works in a string's stun only, not in a launch (see above). It shows on the HUD
as a small icon that greys out while it recharges. It's simple, always the same, and easy to explain.

**C. An evasive bar that fills by being hit.** As B, but instead of a cooldown it costs a bar that fills as you take
hits (each landed hit on you adds to it) and empties when used. It's a comeback tool: the player being beaten gets it
first. The cost: one more bar on the HUD, and the bots would have to learn when to use it.

**D. Steer only.** No new button. Make the existing A/D steer during the slide stronger, so a good player can save
themselves at the edge. It doesn't touch strings at all. It's a ring-out answer, not a combo answer, so it doesn't
solve what's asked.

## My suggestion

**B, stun only, on Shift, with a long cooldown.** It answers "veterans lock out new players" with one rule anyone can
learn in one try. Ring-outs stay earned. The long cooldown makes "when do I spend it" the skill. C is the
stronger design for comebacks, but it adds a bar and bot logic; it could come later on top of B if B feels too
plain.

## What it would touch (B)

A pure rule in `Core/` (when an escape is allowed, where it puts you, with a spec), `MoveService` (Shift while stunned
asks for it; the server checks the stun, the cooldown and that you're not in a launch), `CombatService` (the stun
ends; the attacker's string is broken, as a block does), the HUD icon, an animation keyed in Eclipse, a small effect
from the VFX library and one sound. The look, the animation and the sound get their own plan and references before
any of them is made. The numbers go in `CombatConfig` and on the Feel tab.

## Questions for you

1. Breaker at all (B or C), or none for now (A)?
2. Stun only, or launches too? (I strongly suggest stun only.)
3. Shift, or its own key?
4. Do bots get it? My suggestion: Sharp bots only, so Normal bots stay beatable.

## How you'd judge it (after building B)

Let a bot start a string on you, then press Shift on the second hit: you pop out, the rest of the string misses, and
the icon greys out. Press Shift again during the next string: nothing happens until the icon is back. Get launched
toward the edge and press Shift: nothing happens (the launch is earned). Check the balance sheet: no route changes.
