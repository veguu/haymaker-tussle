# Samurai: the rest of the moveset, blueprint v1 (for the director's review; nothing built)

Written 2026-12-01, after the v3 M1 string (four cuts, the one-handed stance and the charged pair) was built,
exported to the game files and passed the code gate. These are the Samurai's other moves, which still play the v1
clips that were rejected on 2026-11-30 ("buns"). Each one needs its design agreed before it is built.

What every move here keeps from the string's lessons:

- **The basis is R6 game animation of the same kind of move**, with the director's words first. Real swordsmanship
  is for understanding only.
- **Every move is sized by its rung on the size ladder** (vault, `08 Animation/03 Authoring/Roblox Animation
  Guide 2`, section 2). "Exaggerate" scales the acting inside that rung; it never makes a small move big.
- **One hand on the katana** unless commitment is the point of the move. The left hand always has a job: tucked,
  a counterweight, or bracing.
- **Each pose is checked from the game camera, the side and the front.** The blade must end clear of the body's
  outline from behind. Nothing may look physically awkward unless the move is meant to.
- **The game's clock decides the timing.** The hit lands on the frame the server says it does, and the startup and
  endlag are animated.

The game examples this rests on, all in the game repo's `study/refs/r6_fight_anim/gallery/`:

- The Strongest Battlegrounds' katana fighter (Atomic Samurai). His M1s are on sheets 104 and 106, and his specials
  on sheet 107 (`V4QaLSZm2SQ`). He stays one-handed with the sheath in the other hand. His draw cut throws the sword
  and the sheath apart. Big slash effects carry his specials.
- Uby Studio's R6 sword pack (sheets 40 to 42, 94, 95): the kneel, the lunge and the tall pose on big sword moves.
  The parry: the sword sweeps while the body stays upright.
- RBLXAnimations' katana pack (sheets 10 to 12, 93): one-handed slashes with the free arm pushed out in front.
- ZaSlayn's and Ikworsu's katana clips (sheets 100, 101, 105).

Which clip each move plays today, from `Client/Controllers/AnimController.luau`, and its timing, from
`Config/CombatConfig.luau`:

| Move | Input | Clip now | Timing in the config |
|---|---|---|---|
| Dash cut | M1 while dashing (Momentum) | SamCut3, borrowed | Momentum: 0.1 s startup, 0.09 active, 0.2 recovery (0.27 on a miss), times the Slayer's 0.7 windup and cooldown |
| Uppercut | M1 then Space | SamRise | Uppercut: 0.14 / 0.09 / 0.22, times the Slayer's numbers |
| Slam | M1 in your own jump | SamSlam | the dive and the landing; recovery is in Overrides.Endlag.Slam |
| Counter | M1 while blocking | SamParry | CounterStartup 0.05, a catch until 0.19, MissLock 0.25 |
| R: Slash | R | SamSlash | 0.24 s startup, 0.27 recovery; hits at 25 studs |
| T: Blink Cut | T | SamRise at the arrival | 0.18 s tell, a 28-stud blink, a rising fan, 0.27 recovery |

The table supports the prose below; the numbers are the game's own.

---

## 1. Dash cut (rung 2)

**What is wrong now.** The dash cut borrows SamCut3, the pressed plain hit. That clip now starts with the sword
already out on the right, because in the string it follows hit 2. Thrown from a dash, it fades from the dash pose
into a pose that never happened. It also reads as a plain cut, not as a cut carried by the dash.

**What it should be.** A cut that the dash carries. The fighter is already travelling fast, leaning into the run,
with the sword trailing low on the right as in the stance. The cut is one fast, level sweep from right to left at
waist height, the body passing the target as it cuts. Think of a sword M1 thrown on the move in a battlegrounds game:
the speed comes from the dash, not from a wind-up.

**Pose by pose, from behind.**
- **Start:** the dash lean, about 25 degrees forward, the sword hand low by the right hip, the blade trailing back.
  The left fist is forward by the chest, pumping.
- **Startup (about 4 frames):** the hand lifts a little and swings out to the right at waist height, the blade
  level. From behind, the blade appears out to the right of the body.
- **Strike:** in two frames the arm sweeps across in front at waist height. The torso turns left about 40 degrees,
  the lean stays, and the front foot lands. The blade crosses the centre on the strike frame.
- **End:** the arm out to the front-left and the blade level, well past the body on the left. The left fist is pulled
  back to the chest. The body is still sliding forward with the dash's momentum.
- **Recovery (about 8 frames):** the body comes upright and the sword swings down and back to the stance on the
  right.

**From the side:** a forward lean throughout, the blade a level line at waist height as it passes.

**Size:** one rung above a plain hit, because the dash adds speed and lean. No kneel, no jump.

**Acceptance check:** from behind, a level sweep from right to left while moving; it does not read as hit 3.

## 2. Uppercut (rung 2), M1 then Space

**What it should be.** A one-handed rising cut that lifts the target. The vault's size ladder puts launchers on rung
2 or 3; this is the ordinary launcher every kit has, so it stays at rung 2. The blade goes from low on the right, by
the knee, up and through to above the head on the left, in one rising diagonal.

**Pose by pose.**
- **Start:** whatever the string left. It is usually thrown after an M1, so it starts from a cut's end pose. The
  clip starts from the stance; the game blends in.
- **Startup:** the body dips about a fifth of a stud, the knees soften, and the sword hand drops to beside the right
  knee with the blade pointing down and back. The left fist goes forward as a counterweight. From behind, the blade
  is low on the right, a clear tell.
- **Strike:** the body rises out of the dip, the torso turns left about 30 degrees and leans back a little, and the
  arm drives up across the body. The blade passes the chest rising on the strike frame and finishes above the left
  shoulder, the tip above the head.
- **End and recovery:** the arm high on the left with the blade up at about 45 degrees, held a few frames, then
  lowered across the front back to the stance.

**From the side:** the dip, then the body rising onto the toes of the front foot, the blade sweeping up in front.

**Acceptance check:** from behind, an unmistakable low-to-high diagonal that ends above the head on the left.

## 3. Slam (rung 3), M1 in your own jump

**What it should be.** A downward cut that lands with the fighter. In the air, the sword is raised; on the way
down, it cuts down in front; on landing, the body drops into a low crouch with the blade ending low in front,
almost touching the ground. This is a heavy move: the vault's landing study says a landing that sinks the body by
10 to 20 percent of the leg's length reads as weight.

**Pose by pose.**
- **Air (the start):** one hand raises the sword to above the right shoulder with the blade pointing up and back.
  The left arm is out to the side for balance, the legs a little apart.
- **The dive:** the body tips forward about 30 degrees. The sword starts to come over.
- **Impact (the strike):** the cut comes straight down in front of the body, the blade ending low ahead and pointing
  forward and down. The front foot plants. The body drops into a crouch, the back knee low, and the left fist
  pressed down by the left knee.
- **Recovery:** a held crouch of a few frames, then the body rises and the sword lifts back to the stance.

**From behind:** the blade appears over the head, then drives straight down in the middle. This is the only vertical
cut in the kit, so it reads as different from the M1s.

**Acceptance check:** the landing looks heavy; the blade never passes through the legs or the floor.

## 4. Counter (rung 1 to 2), M1 while blocking

**What it should be.** A parry from the block. The block is already approved: the sword in front, nearly sideways,
the left hand bracing the blade. The counter is the block snapping outward. The sword knocks the incoming hit
aside with a short, sharp outward flick, the left hand lets go and pulls back, then the body recovers to the block or
the stance. Our vault study says a parry moves the weapon a lot and fast while the body barely moves.

**Pose by pose.**
- **Start:** the block pose.
- **The catch (startup 0.05 s, about 3 frames):** the blade flicks outward and up to the right, about 60 degrees,
  the edge facing out. The left hand comes off the blade and pulls back to the chest. The torso turns only about 10
  degrees. The legs are untouched.
- **The catch window:** held, alive, for the rest of the catch (to 0.19 s).
- **Recovery or miss:** if it met nothing, MissLock leaves the fighter open for 0.25 s, so the arm drops a little,
  visibly late, before returning to the block.

**Acceptance check:** from behind, a quick bright flick of the blade outward; the body almost still.

## 5. R: Slash (rung 4, a special)

**What the game does.** A broad cut that hits at 25 studs. The startup is 0.24 s, the recovery 0.27 s.

**What it should be.** The kit's signature move, so this is where the drama goes. It is a draw cut in the style of
the TSB katana fighter's special (sheet 107): the sword is drawn in close to the body, under the ribs on the left,
and then released in one wide, level cut that throws the arm out to the right while the left arm is thrown back the
other way. The silhouette at the end is the two arms flung apart. The slash effect (later, from the VFX library)
carries the 25-stud reach.

**Pose by pose.**
- **Startup (0.24 s), the draw:** the body sinks into a low, wide stance, the front knee bent, and the torso turns
  left about 60 degrees. The sword hand pulls in to the left hip with the blade pointing back and level along the
  body. The left hand closes over the hilt or the guard, as if holding a sheath. The head stays on the target. This
  is the only crouch in the kit outside the slam, and it is the tell.
- **Release (the strike):** in two frames the torso unwinds to about 40 degrees right. The sword arm sweeps level
  across and out to the right, fully extended, the blade level at chest height. The left arm is thrown back and out
  to the left. The front foot slides forward half a stud.
- **The held finish:** about 12 frames with the arms flung apart and the blade out to the right, still.
- **Recovery (0.27 s):** the body rises and the sword swings back to the stance.

**From the side:** the low draw, then the level release at chest height.

**One question for the director (see section 8):** we have no sheath model, so the left hand holds nothing.

## 6. T: Blink Cut (rung 4, a special)

**What the game does.** A 0.18 s tell, a 28-stud blink (shortened at a wall), then a rising slash in a fan at the
arrival, with a 0.27 s recovery. Today the arrival borrows SamRise, the uppercut clip.

**What it should be.** The one two-handed attack, because commitment is its point (the plan agreed with the
director). The tell is a still, low draw. The blink is the body vanishing. At the arrival, both hands drive the
sword up in a big rising cut, low on the left to high on the right, the body rising with it.

**Pose by pose.**
- **Tell (0.18 s):** the body sinks low, the front knee bent, and the left hand joins the right on the hilt. The
  sword is held low on the right with the blade pointing back. The body is still and coiled. From behind: a low,
  dark, still shape. (The blink itself is the game moving the body; the clip only needs the pose before and after.)
- **Arrival and the cut:** both arms drive up across the body from low left to high right. The torso rises and turns
  right about 50 degrees, and the back foot lifts. The blade finishes high above the right shoulder, the tip up.
  Both hands stay on the hilt, drawn as stacked forearms (our R6 study) so the arms never pass through each other.
- **Recovery:** held high for a few frames, then the left hand lets go and the sword comes down to the stance.

**Why its own clip:** sharing SamRise with the uppercut makes the special look like a basic move.

## 7. What must not happen (all of these)

- A move bigger than its rung: no crouches on the counter, no lunges on the uppercut.
- A blade that ends pointing straight at the camera or hidden behind the body from the game camera.
- Two limbs passing through each other, especially on the two-handed T.
- A dead free hand.
- A move copied from one reference.

## 8. Questions for the director

1. **T gets its own clip, two-handed.** This means a small code change: T plays a new clip instead of the uppercut's.
   My recommendation is yes.
2. **R without a sheath.** The draw cut reads best with a sheath to draw from, as in the TSB reference. Options: the
   left hand closes over the guard as if holding one (my default), or we model a sheath worn on the left hip (a
   model, made in Blender).
3. **The dash cut gets its own clip** instead of borrowing hit 3. That is a one-line change in AnimController. My
   recommendation is yes.

## 9. After the Samurai

The Greataxe and the Archer kits were rejected at the same time (v1, 2026-11-30). Each gets its own string
blueprint in the same way: game examples of that weapon, the size ladder, and the game's clock.
