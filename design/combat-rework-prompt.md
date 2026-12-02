# Haymaker Tussle | Roblox combat rework (owner's brief, 2026-11-29)

The owner's brief for the full combat rework, saved as given. Where it conflicts with anything older in the
game or in earlier plans, this wins ("just overwrite what we have, toss any conflicting thing in the trash
and build new things whenever needed"). Tuning lives in `src/shared/Config/CombatConfig.luau`.

Rework the combat system in my existing Roblox game, Haymaker Tussle. The objective is to knock opponents off the arena. Fights should reward building speed, reading an opponent's direction, and choosing the angle and timing of a hit. A player who commits to a fast approach should feel powerful going in and have to work to turn or stop.

## Project boundaries

- Leave the map and every GUI untouched. The 0–100 velocity meter is gameplay state. Reuse an existing display only if it already reads that state through an existing interface. Express new speed, stagger, and readiness cues through characters, world effects, sound, or the camera.
- Preserve the existing moveset kits and their assets for a later rework. Inspect the current movement, combat, input, camera, kit, and ring-out logic before editing. Identify which scripts own each action. Replace conflicting legacy behavior at its source so one input cannot trigger both systems. If a kit relies on an old handler, preserve the kit and isolate the conflicting behavior. Remove obsolete combat code only after checking its callers.
- Keep the existing ring-out, respawn, and match flow wherever possible. Combat hits deal zero health damage. Use the existing arena boundaries for ring-outs.
- Put gameplay tuning in one discoverable place. Treat thresholds, charge times, turning rates, hit strengths, and recovery windows as playtest values. The 100-point meter cap, four-hit grounded chain, and 10-second Bloodlust decay delay are design requirements.

## 1. Movement and momentum

Track two distinct quantities. The velocity meter runs from 0 to 100 and sets the running speed a player can build toward. Actual momentum is the character's current horizontal speed and direction. Holding Shift raises the meter over time. A player can build the meter at rest. Starting to move with a full meter still requires acceleration from zero. Use actual travel speed for attack classification, drift, jump and dash scaling, and speed effects.

Releasing Shift gradually drains the meter. Tune the drain rate independently of acceleration and coasting. A drop in the meter should still preserve a natural coast instead of instantly deleting speed.

Preserve momentum through a turn. For example, moving forward and adding A should bend the path left. With little momentum the change should feel immediate. At high speed the character should travel through a wider arc before their velocity lines up with the new heading. Releasing all movement keys should produce a coast that gradually comes to rest. Pressing the opposite direction should brake the existing motion before building speed the other way. Diagonal input must not grant bonus speed, and flicking the camera must not instantly rotate existing momentum.

## 2. Punches and hit reactions

- Tap M1 at rest or at low speed for a four-hit chain. Hits one through three are setup punches. Hit four knocks the opponent away. Make the chain reset window tunable. At high speed, M1 becomes one momentum punch with knockback, with no chain advancement. Use a tunable actual-speed threshold for this distinction.
- Hold M1 and release to throw a charged punch. Charge increases knockback and the size of the forward hit area. At maximum charge, the hit becomes a short, readable shockwave in front of the attacker. For an ordinary punch, releasing a short tap gives the light version and releasing a hold gives the charged version. Each swing or wave can strike a given target once.
- Resolve hitstun, stagger, and knockback separately. On a clean hit, hitstun briefly locks actions. Stagger is the aftereffect once control returns. It slows the victim and adds blur and shake in proportion to severity. Stronger hits cause more stagger. A hit may stun and stagger someone without launching them. Cap repeated impairment so players can see when they regain control.
- Resolve knockback using the target's current travel direction and the attack's direction and strength. A runner hit head-on by a light stationary jab should mostly keep moving. A strong head-on hit can slow, stop, or reverse that runner. From behind, a light jab adds little speed, but a strong charged hit adds substantial travel in the direction the runner was already moving. A side hit should bend the trajectory. Preserve the component of travel across the hit direction instead of resetting the victim's entire velocity.
- Let a launched player resist by holding movement opposite their actual launch direction. This can save a player near the edge after a moderate hit. A sufficiently strong launch still carries them out. Proposed timing for playtesting: accept held input during hitstun and apply resistance as soon as the action lock ends.

## 3. Jump

Tap Space to jump. From rest the player goes straight up. While moving, the player takes their horizontal velocity into the air and follows an arc. Greater takeoff speed produces a stronger running jump. At rest, holding Space builds a charged jump and releasing it launches the player. While running, Space jumps immediately. Record the takeoff strength and whether the player initiated the jump so the slam can use both facts later.

## 4. Dash

Tap Q to burst in the current movement direction. Scale the burst with actual running speed. From rest, hold Q to charge and release to dash. Use facing direction for a stationary solo dash unless the project already has an established dash-aim convention. At full charge it should feel almost instantaneous, with a sonic-boom effect. Check the whole travel path so thin walls stop the dash and targets along a fast dash can still be detected. Ease the camera inward during charge and dash, scaled by strength.

## 5. Block and counter

Hold F to block and release it to exit. While blocking, move slowly, prevent ordinary attack knockback, and disable regular attacks. M1 while F is held attempts a timed counter. Judge the timing against the incoming impact. A successful counter reflects the incoming knockback back toward the attacker, who receives the reflected impulse. Base its strength on the incoming hit and make the reflection multiplier tunable. Resolve a reflected hit once so two counters cannot reflect it endlessly. Use distinct feedback for a normal block, a successful counter, and a missed counter. Confirm how much stun or stagger gets through an ordinary block.

## 6. Combined inputs

Input order matters. Track which button began the action and whether the second input landed during its startup or charge. Once a combo claims the inputs, consume both so releasing them cannot also fire the base moves. Allow a short, tunable recognition window for two-key taps. Keep a moving solo jump responsive.

- M1 first, then Space at rest → uppercut. Hold M1 and tap Space for the quick uppercut. Hold both to charge a stronger uppercut that launches the target upward.
- M1 first, then Q → dash punch. Dash toward the aim point and punch immediately on arrival or contact. Carry the dash momentum into the strike. Holding both can charge both components under the normal stationary dash-charge rule.
- M1 during a self-initiated jump → aimed slam. Dive toward the aimed landing point and apply an area hit on landing. Scale it with recorded takeoff strength, whether the jump was running or charged. The surrounding area applies stun and stagger without horizontal launch. A strong slam can create a "slammed down" finisher opening. Enemy knockback or an enemy uppercut never grants the victim access to this slam.
- Q + Space → aimed propulsion. Burst along the aim direction, including upward. This is voluntary airtime, so the player can aim above a target and then M1 to slam down. Holding both from rest charges the propulsion toward the same near-instant feel as a full dash.
- Q first, then M1 before dash release → delayed strike. On release, dash forward, briefly stun each opponent caught along the path, then apply one delayed impact per opponent. This gives stagger without ordinary knockback. Allow both dash and punch to charge. This move catches opponents *along* the path, while the M1-first dash punch lands its main hit at contact or arrival.

Proposed release rule for dual charges: trigger the chosen combo once when the first of its held keys is released, using the charge actually earned on each key. A short tap of the second key gives the quick version. Track charge separately so adding a key at the last moment cannot give that component a full charge. A counter, stun, interrupted charge, or respawn must clear any pending inputs that could otherwise fire afterward.

## 7. Bloodlust and finishers

Track Bloodlust per attacker–target pair. My hits on player A build my meter toward A. They do not build my meter toward B or another player's meter toward A. After 10 seconds without a qualifying hit on A, only my meter toward A starts decaying. A fresh hit restarts that timer.

At maximum Bloodlust, G can finish that same opponent during an opening created by the attacker's strong launch, knockback, or slam-down. Standing near an opponent with a full meter is insufficient. Make the opening duration tunable and communicate it without changing the GUI. If more than one target qualifies, prefer the eligible opponent being aimed at. Validate eligibility again when G is accepted.

A valid finisher must guarantee a ring-out. Use a short choreographed cutscene with a readable anticipation beat, impact frame, and decisive launch. Resolve the elimination once through the game's ring-out flow. Test from center stage as well as near an edge. If current arena geometry can block the launch and the existing ring-out flow has no way to resolve it, flag that conflict before changing match rules. Reset the relevant Bloodlust on a completed finisher and clear stale state on respawn or departure. Restore each participant's camera and controls even if the sequence is interrupted. Bystanders keep playing.

## 8. Class foundations

Classes describe the shared combat style of a family of future kits. All four inherit the same movement system, input vocabulary, and ring-out rules. Implement the four base profiles and a way to exercise them using the existing selection flow or a developer-only test setting. Preserve current kit choices and leave future examples such as Boxing, Karate, Archer, and Mage for later.

- Brawler: the reference profile. Use fists, balanced attack speed, solid stagger and knockback, and the standard timings.
- Sniper: short-range projectile basics. For example, its M1 could be a small fireball reaching just past fist range. Charge or momentum is required for major reach or force. Keep positioning and ring-outs central to the class.
- Slayer: knives or swords. Swings come out faster than Brawler punches and deliver less stagger and knockback per hit.
- Berserker: heavy hammers, axes, or greatswords. Slower, more committed attacks deliver greater stagger and knockback.

## 9–11. VFX, sound, and camera

Use Roblox battleground games, especially The Strongest Battlegrounds and Heroes Battlegrounds, as the visual references for speed, impacts, and finishers. I can share specific clips later. Ask me for clips or timestamps when a move needs a closer reference. Work on mechanics while the art references are pending.

Build VFX from the approved VFX library using its textures. Layer the elements deliberately. For example, separate the anticipation silhouette, contact flash, directional debris or trails, and fade. Tune color, brightness, scale, lifetime, and drag against the references. Before presenting an effect, compare a gameplay capture with its reference at normal speed and frame by frame. Revise what differs in timing, silhouette, direction, and readability, then compare again. Keep provisional effects clearly identified if a reference or asset is unavailable.

Use approved sound-library assets. Ask for a missing sound when needed. Give the player audible distinctions between charge buildup, a light hit, a heavy launch, a blocked hit, a counter, and a finisher. Keep impacts forceful while leaving enough room in the mix to hear a counter cue during repeated punches.

Widen the field of view with actual travel speed and add speed streaks that respect the GUI boundary. Narrow the view during dash charge and dash. Blend these cues so sprint and dash do not fight over the camera. Use brief directional shake and impact frames for hits, stronger effects for bigger hits, and the most elaborate camera work for finishers. Keep aim, arena edges, and the next actionable frame readable. Always return to the player's prior camera settings.

## Implementation and playtest

Make local input and presentation feel immediate. Let the server decide valid hits, charge duration, impulses, Bloodlust, and ring-outs. Check multiplayer timing so one attack cannot apply twice and two people cannot finish the same target. Keep the project's existing character and networking conventions where they support these rules.

Start by mapping the current handlers and the legacy code to be retired. Build in playable passes so movement and knockback can be tuned before effects hide problems. Use two Studio players for the core checks and a third for the Bloodlust checks.

1. A stationary player with a full meter neither instantly reaches top speed nor throws a high-speed M1. A fast runner drifts through a corner, coasts, and brakes before reversing.
2. Compare light and charged hits on the same runner from ahead, behind, and the side. Near an edge, demonstrate a moderate launch the player can resist and a strong one they cannot.
3. From rest, perform every charged and uncharged combo. Swap M1/Q order and confirm the two distinct outcomes. Release the two held keys in either order and verify exactly one move fires. An enemy-launched victim cannot slam, and a voluntarily propelled player can.
4. Verify the four-hit chain, fast single-hit punch, and recovery from stagger. Compare blocking the same punch normally and timing F + M1 so the attacker receives the reflected knockback. Try overlapping a block or stun with a charged input.
5. Add a third player to verify independent Bloodlust meters, the 10-second decay delay, and target-specific finishers. Verify a finisher causes exactly one ring-out from mid-arena and near an edge. Interrupt a cutscene with a respawn and check that camera and controls recover.
6. Exercise all four class profiles. Confirm that kits still exist, the GUI and map are untouched, and retired handlers cannot produce duplicate hits or health damage.

Report the combat files changed, old behaviors retired, tuning locations, and test results. Clearly identify any test you could not run and any asset, reference, or design decision still needed.

## The owner's playtest defaults and ideas (same message)

Three questions to settle in the first playtest:

1. What gets through a normal block? Start with zero knockback and brief stagger on heavy hits, so defenders have a reason to risk a counter when they see a charged punch coming.
2. Should stagger make the next hit launch you farther? Start with the slowdown alone, and test whether a setup hit already gives enough time to circle round and punch someone toward an edge. (Matters most for Slayer and the delayed strike.)
3. How close do you need to be to press G? Let G follow up at range during the brief opening created by your own hit, then playtest it from center stage.

Two ideas to add:

- Let players bait a running punch at the edge. If the attacker misses, their momentum carries them past the defender; a well-timed sidestep can earn a ring-out with the movement rules alone.
- Give the two dash attacks different tells. M1-first dash punch: charge effect round the fist, loudest sound on contact. Q-first delayed strike: feet and trail, then a short audible beat on each caught opponent before the impact.

## Build passes

| Pass | What | State |
|---|---|---|
| 1 | Movement and momentum: Shift gear shift, acceleration, coast, brake-then-reverse, wide arcs in the fastest gears | Built 2026-11-29; gear shift version waiting for the owner's play test |
| 2 | Punches and hit reactions (chain, momentum punch, charge, hitstun / stagger / knockback, resist) | Built 2026-11-29 and checked in Studio the same day (at 7 to 9 fps, so function only, not feel): real M1 tap and hold, momentum punch (keeps run speed, misses carry past, lands at launch 91 from 75 studs/s), full-charge shockwave reach (hits at 14 studs where a tap misses), resist (slide 39 to 26 studs), stagger blur, shake and slowdown, kit skills R and T. Feel and numbers wait for the owner's play test |
| 3 | Jump and dash | Built and checked in Studio 2026-11-29: Space jumps at once on the run and charges at rest (standing full charge rose 31 studs); Q bursts on the run and charges at rest (full charge: 85 studs at 944 studs/s, wall-checked first); takeoff strength recorded on the server |
| 4 | Block and counter | Built and checked in Studio 2026-11-29 against a bot's punch: F blocks (no stun, stagger or movement), a timed F + M1 counter sent the hit back and built Bloodlust, a counter that met nothing dropped the block |
| 5 | Combined inputs | Built and checked in Studio 2026-11-29: uppercut (M1 then Space), dash punch (M1 then Q, hit for 90 on contact), delayed strike (Q then M1: stun, then one impact with stagger and no knockback), aimed propulsion (Q + Space), slam (M1 in your own jump: area stun and stagger, slam-down flag). Key order and exactly-once rules are unit tested |
| 6 | Bloodlust and finishers | Built and checked in Studio 2026-11-29 with one player and bots: per-target meter, ten-second decay delay, G does nothing without an opening, a strong hit opens it, the finisher rings out exactly one fighter from mid-arena (25 alive to 24) and camera and HUD come back. NOT checked: two and three real players, a respawn mid-cutscene |
| 7 | Class foundations | Built and checked in Studio 2026-11-29: four profiles on placeholder buttons (Studio and admins). Berserker's full charge launched 182 against the Brawler's 130; a Sniper tap hit at 10.5 studs where a Brawler tap missed for range |
| 8 | VFX, sound, camera | Camera built and checked 2026-11-29 (view 70 to 86 at top gear, down to 64 in a dash). Effects and sounds are PROVISIONAL: existing library effects reused (dash gust and charge, ground blast, the retired clash's burst and pulse). New animations, effects and sounds wait for the owner's references |

## Owner changes after playing (these win over the brief above)

- **2026-11-29, pass 1:** the hold-Shift-to-fill, release-to-drain meter is replaced by a **gear shift** that SETS the running speed. Tap Shift to go up one gear; from top gear the next tap drops back to first; nothing fills or drains. The 0–100 meter is the gear read against top gear. Speeds were too low: gears are now 20 / 35 / 50 / 75 / 100 studs/s. Turning stays free up to about 50 studs/s; the wide arc only happens in the fastest gears.
- **2026-11-29, GUI:** new temporary placeholder GUI is allowed. No existing GUI is deleted or replaced.

## Second brief, 2026-11-29: combat physics, feel, animation and four kits

Saved as given in `design/combat-physics-four-kits-prompt.txt`. It replaces the full-force counter, the
class-foundations-only scope and the "every slam is a big area hit" rule above.

| Part | State |
|---|---|
| Causes found before changing code | Jump: the old falling rule (1.3 x gravity on the way down, speed capped near 90) made the end of a high jump a straight line. Slam and propulsion: a "flight" forced one velocity every frame, and cut the propulsion's rise when it ended. Dual charge: the display showed only the second key's progress (the server kept both). |
| Free-flight physics | Built and measured in Studio 2026-11-29: real gravity both ways, no cap. A running jump at 50 studs/s carries about 37 studs in 0.74 s and peaks about 13 studs up (J = 37). |
| Dash | Front-loaded speed curve easing into the exit speed; path swept with the body's width before moving. Q alone does nothing in the air. |
| Aimed propulsion | One push along the aim, then gravity. From the floor the aim is lifted to at least 0.3 (17 degrees). Measured: full charge, level aim, about 64 studs in the air. |
| Slam | Dive keeps its velocity, blends in extra downward pull, steers with bounded acceleration. Reach measured from the takeoff: J for a weak takeoff to 2 x J for the strongest, capped at A = 90. One slam per flight. Measured: hop + click = light (no area); running jump = medium (closing 90, landed 38 of 55); full standing charge = heavy (closing 178, radius 16). |
| Counter | One shove of 24 studs/s whatever came in, attacker's move cancelled, no Bloodlust. Measured on a bot. |
| Guard break | Rule built and unit tested (a breaking hit beats a block, a timed counter beats it). No move uses it yet: the Greataxe is not built. |
| Old kits archived | All eight (Base, Tempest, Inferno, Frost, Beast, Dragon, Bruiser, Trickster) kept whole in `Config/Abilities.luau` under ARCHIVED_KITS, with their numbers, handlers, effects and models untouched. None is active. Restore one by moving its entry into `Abilities.Kits` and its id into `Abilities.Order`. A save that owned or wore one keeps that under `archived` on the profile and plays Boxer. Checked on the owner's real save: wore Frost, loaded Boxer, archive kept Base, Bruiser, Frost, Inferno. |
| Four active kits | Boxer (Brawler), Samurai (Slayer), Archer (Sniper), Greataxe (Berserker): free, everyone has all four, class follows the kit. Shown by the existing Classes page through its own data; plus placeholder kit buttons (Studio and admins) that switch mid-round. |
| Eight specials, mechanics | Built 2026-11-29 in `SpecialService` / `SpecialController`, numbers in `CombatConfig.Specials`. Checked on a bot in Studio: Barrage (6 beats, last launches 55, R again stops it), Gut Punch (95), Slash (70 at 25 studs), Blink Cut (28-stud blink, 50 + lift), Power Arrow (115), Rain (3 hits, the per-target cap; M1 in the vault is not a slam), Chop (launch 30, stagger 55), Spin (80, once). NOT checked: a counter against any special, the chop breaking a real guard, Slash stopping at a thin wall. |
| Startup / active / recovery | Built 2026-11-29: `CombatConfig.Timing` (Light, Finisher, Charged, Momentum, Uppercut; QueueSeconds 0.12), the counter's startup and catch in `Block`, every number inside the brief's bands (unit tested). Each attack's own timing paces punches now; the old 0.32 s cooldown is only a 0.2 s floor. Measured on a bot: light punch lands 0.13 s after the throw, the fourth 0.22 s; four hits in 1.2 s; a fifth press 0.2 s into the finisher's recovery was dropped (outside the queue). NOT checked: a queued press inside the last 0.12 s, the counter's new timing against a real hit. |
| Still to do | Per-kit basic movesets (the four kits still share the punch swings and differ only by class numbers); weapons; all animation, effects and sound; two- and three-player tests. |
| Shift (owner, 2026-11-29, replacing the gear shift) | HOLD Shift to fill the 0 to 100 meter; let go and it drains, but only while it sets more than 50 studs/s. At or below that it stays where it was left. Checked in Studio: 20 to 100 in about 1.5 s held, then down to the 50 mark and no further. |
