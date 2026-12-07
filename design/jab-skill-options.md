# A landed jab leads into any kit skill: options

Options paper, 2026-12-06. Nothing here is built. It asks one design question and offers ways to answer it. Once you
pick, I write the full plan for that option.

## What is true today, and how I know

A string's first three hits each stun the one they hit for 0.63 s (`CombatConfig.Punch.ChainHitstun`). That number
is long on purpose: it was raised three times so the four hits of a string hold together, and each hit tops the stun
up (GPO's string works the same way, from `design/kits/combat_research_v1.md`). Every kit skill worn today starts in
0.4 s or less: Feint and Flip Trap in 0.05 s, Frost Dash in 0.06 s, the Gut Punch, Combust, Tackle and Maul in about
0.12 to 0.15 s, Barrage in 0.2 s, Fireball 0.22 s, Twister 0.25 s, Ice Wall 0.3 s, Dragon Breath 0.35 s and Quake
0.4 s (the numbers in `CombatConfig.Specials`, listed on the balance sheet under "The cancel routes").

So when your jab lands and the target is still in front of you, any skill you press lands before the target can do
anything at all: they can't block, dash or jump until the stun ends. A jab is light and quick, so landing one is
easy; the skill is where the ring-out power is (Maul launches 105, the Gut Punch 95, Tackle 85). In effect: land
any jab, get a free ring-out attempt, every 6 to 9 seconds.

It is important to be precise about what caused this, because I first thought it was the new cancels. **It mostly
wasn't.** Before the cancels, after a landed jab you were free again 0.25 s after contact (the rest of the swing and
its recovery), and 0.25 plus every skill's startup except Quake's is still under 0.63. So jab-into-skill was already
a guaranteed follow-up for every kit but the Bruiser's E before today. The hit-confirm cancel made it 0.25 s faster
and added Quake. Changing or removing the cancel alone would not change the answer to the question below.

## The question

**Should one landed jab be enough to guarantee a kit skill?**

Most Roblox battlegrounds games say yes. In TSB, JJS and Heroes Battlegrounds the basic combo is M1s into a move, and
landing the first M1 is the skill test. That is my general knowledge of those games, not something I measured for
this paper. If you want it checked, I can measure a TSB or Heroes clip: frames from the first M1 to the move.
Your own rules pull the other way in places. Your balance rule is "skill, not spam", with the string's last hit as
the yardstick. You've said every skill should either send people off or keep you on, and the R moves should throw
70 to 90 studs. A guaranteed ring-out attempt off a single jab makes the jab, not the string, the thing that
matters.

## The options

**A. Leave it.** The battlegrounds standard. The skill's cooldown (6 to 9 s) is the only limit, and it is longer
than a whole string and its rest (that is now a test). It's simple, readable and what players of the genre expect.
The cost: a fight comes down to who lands the first jab, and the string's last hit matters less, because a skill
already beats it.

**B. A skill thrown into a string's stun is softened, unless it follows the last hit.** A skill that lands on
someone still stunned by hits 1 to 3 launches less (a starting value of 70 % of its launch). The same skill thrown
after the string's last hit, or on a target who wasn't stunned, is full strength. This is "proration" from fighting
games: a combo is still guaranteed, but the big payoff needs the whole string. It changes no timing, so nothing
feels slower. It needs one rule in `Core/HitRules` (with tests), plus the server telling the skill hit which stun
it landed in. The cost: the player can't see why a skill was weaker unless we show it. The cue plan
(`design/cancel-cue-plan.md`) could carry that.

**C. The stun from hits 1 to 3 ends early when a skill is coming.** The victim's stun is cut to a short value (0.3 s,
say) the moment the attacker starts a skill. A slow skill (Quake, Dragon Breath, Ice Wall, Fireball) can then be
blocked or dashed away from; a fast one still lands. This makes each skill's startup decide whether it combos,
which is how the "frame data" of a fighting game works. The cost: it is less obvious than B, it changes the feel of
every kit differently, and it pulls against the string's stun that was tuned three times to hold together.

**D. Only the string's later hits can lead into a skill.** A skill pressed during the stun of hit 1 (or 1 and 2) is
refused, or waits until that stun ends. The cost: it feels like an eaten input, which the flow pass worked to get
rid of. I don't recommend it, and include it only because it's the most direct answer.

## My suggestion

**B.** It keeps the flow (nothing is refused, nothing slows down) and keeps jab-into-skill as a combo. But it makes
the string's last hit the way to get a full-strength skill, which matches "the string's last hit is the yardstick".
It's also the one that keeps every kit's skill the same move, only weaker or stronger by where in the string it
lands. One rule covers all eight kits now, and whatever the ring-out rework makes of the skills later.

If you'd rather keep it simple for now, A costs nothing, and the feel test will show whether jab-then-skill
dominates in play. That is the honest way to find out whether there's a problem at all.

## What I'm unsure of

- Whether it dominates in real play. A jab needs reach, and the target is moving. The bots don't use skills, so
  only players can show it.
- B's 70 %: my starting value, not measured. It would be on the Feel tab.
- The ring-out rework (`design/kits/kit_moves_redo_plan.md`, waiting for you) will change what the skills do. B is
  written so it doesn't depend on that.

## How you'd judge it (after building B)

Land a jab and press E straight away: the skill lands and sends them a clearly shorter way. Land the whole string,
then E: full distance. Check the balance sheet's cancel table: no route gets stronger than today, and the jab route
is weaker by the chosen share.
