# Combat Mastery, Part 1: the punch timeline (study report)

Study piece 1 for the Haymaker Tussle combat rebuild, done 2026-11-23 in the scratch place
`study/combat/CombatStudy.rbxl` (Rojo project `study/combat/01-punch-timeline/default.project.json`, port 34880).
Final build stamp: `punch-16`. Nothing was committed or pushed. The live place 136102156542862 was never touched.

Raw data for every table below is in `study/combat/01-punch-timeline/data/`.

**Read this first: one decision from the brief changed.** The brief said "a punch never cancels another punch".
The owner replaced that rule (exact words in section 2): **a hit of any kind during the windup cancels it; once
the punch is being thrown it can't be cancelled.** So two punches at the same moment both land (a trade), and a
clearly faster punch cancels the slower one's windup. Everything below is built and measured on the new rule.

---

## 1. Pipeline

### Module layout

```
study/combat/01-punch-timeline/
  default.project.json        Rojo: ReplicatedStorage.Study, ServerScriptService.StudyServer,
                              StarterPlayerScripts.StudyClient; StarterPlayer.GameSettingsAvatar = R6;
                              Workspace.FallenPartsDestroyHeight = -60; servePort 34880
  src/shared/   (pure unless noted; Lune can require all but KnockBody)
    Config.luau       every number: phases, grace, hitbox, knockback, presets, binding, fixtures
    Timeline.luau     one fighter's phases: press / advance / land / struck / contact. No Instances.
    Hitbox.luau       box test in the puncher's frame, server body history, server-measured speed, sweep times
    Knockback.luau    placeholder launch maths, steering maths (steer, steerSide, screenSign)
    RateLimit.luau    token bucket
    JabRight.luau     the hand-keyed clip, copied from src/shared/Config/AnimClipsHand.luau (strike at 0.15 s)
    KnockBody.luau    (Instances) the bumper-car slide: pad under the feet, upright lock, steering impulse
  src/server/
    init.server.luau  remotes, fighters, the Heartbeat loop (record -> contacts in time order -> advance),
                      hazard hits, rate limit, Studio-only tuning, cost and payload counters
    Fixtures.luau     arena, sparring bot (rhythm / mirror / runs in), hazard cannon, timed experiments,
                      per-experiment CSV + summary
  src/client/
    init.client.luau  input, predicted windup, re-basing on the server, playing everyone's punches, HUD,
                      feel-switch keys, knock + steering, slide trail, measurement reports to the server
    ClipPlayer.luau   builds the KeyframeSequence, plays the windup so the strike frame meets the throw
    Bindings.luau     ContextActionService binding, rebindable through the "PunchBinding" attribute
  specs/run.luau      Lune specs (55)
  data/               every measured run
```

### Phases

`idle -> startup (windup) -> active (throw) -> recovery (hit | miss) -> idle`, plus `startup -> cancelled`.

- Every transition happens at its **scheduled** time, never at the frame that notices it. A buffered punch
  starts at exactly the ready time even if the frame is late. Specs prove the same event times at 10, 30, 60 and
  144 fps.
- Recovery after a hit runs from the hit moment (`HitRecovery`); after a miss, from the end of the throw
  (`MissRecovery`).
- `struck(kind)`: in startup, any hit cancels, **except** a punch hit when this fighter's own throw is due within
  `TradeGrace` (a near-tie: it counts as thrown). Hazards never get the grace. In active: "throwing", not
  cancellable. In recovery or idle: nothing.
- `contact(A hits B)`: if B is throwing (or a near-tie) **and B's own box, at the same moment, contains A**, it is a
  trade: both land. Otherwise A's hit lands, and B is cancelled, or keeps throwing (its later hit is a separate
  hit), or wasn't punching.

### The order things happen in (one punch, client C, ping P = round trip)

```
client C                               network          server                               other clients
-------------------------------------  ---------------  -----------------------------------  ----------------------
t0  click. Local Timeline.press:
    started -> windup plays NOW
    (clip windup at strike/startup speed)
    FireServer(seq, clock, planned?)    --- P/2 --->
                                                         t0+P/2  arrives. Rate limit. advance.
                                                                 Timeline.press on SERVER clock:
                                                                 startAt = arrival (never back-dated)
                                                                 FireAllClients("start", model,
                                        <--- P/2 ---     startAt, activeAt, activeEnd, seq)   --- P/2 --->
t0+P    "start": re-base local timeline                                                      play the clip from
        on the server's times                                                                startAt; whatever is
t0+0.16 own fist reaches the strike frame                                                    already past is
        (on screen, ahead of the server                                                      skipped, so their
        by about P/2)                                                                        strike meets activeAt
                                                         startAt+0.16  active: each Heartbeat
                                                                 sweeps [checkedTo, now] in 1/240 s
                                                                 steps, interpolating both bodies;
                                                                 contacts from ALL punches sorted by
                                                                 time, resolved in that order
                                                                 -> hit / trade / cancel
                                                                 -> "land" / "cancel" to all,
                                                                    Knock(v) to the owner of each
                                                                    launched body
                                                         startAt+0.21  miss (if nothing landed)
        "land"/"cancel": apply to the     <--- P/2 ---
        local timeline; KnockBody slide
        runs on the owning client
```

### The config, final numbers

| Setting | Value | Notes |
|---|---|---|
| `Punch.Startup` | **0.16 s** | owner's pick (key 2) |
| `Punch.Active` | 0.05 s | |
| `Punch.HitRecovery` | 0.10 s | from the hit moment |
| `Punch.MissRecovery` | 0.20 s | from the end of the throw |
| `Punch.Buffer` | 0.10 s | client adds half the ping when predicting (see traps) |
| `Punch.TradeGrace` | **0.10 s** | owner's pick (key 5) |
| `Punch.TradeSpeedShare` | 0.5 | trade launch uses the other's speed at half scaling |
| `Punch.HitboxSize` / `HitboxOffset` | 4.5 x 5 x 5, 3 studs ahead | target is its root point grown by 1 stud |
| `Punch.SweepStep` | 1/240 s | |
| `Punch.RequestsPerSecond` / `RequestBurst` | 8 / 3 | token bucket |
| `Knockback.Base` / `SpeedScale` | 24 / 2 | PLACEHOLDER; launch = 24 + puncher speed x 2 |
| `Knockback.Up` | 0 | no hop (bumper-car slide) |
| `Knockback.SlideFriction` / `Bounce` | 0.3 / 0.5 | on the pad under the feet |
| `Knockback.SteerAccel` | **60** studs/s^2 | owner's pick (key 7) |
| `Knockback.StopSpeed` / `MinSeconds` / `MaxSeconds` | 12 / 0.25 / 2.5 | control returns when slow |
| `Presets.Startup` / `TradeGrace` / `Steer` | 0.12, 0.16, 0.22 / 0.05, 0.10 / 40, 60, 80 | keys 1-3, 4-5, 6-8 |
| `Binding.Punch` | MouseButton1, ButtonR2 | rebind with the LocalPlayer attribute "PunchBinding" |

### The clip against the phases

JabRight's strike frame is at 0.15 s. The windup part (0 to 0.15 s) plays at `0.15 / Startup` speed and the
rest at 1x, so the strike frame lands exactly when the throw starts: 1.25x for 0.12, 0.94x for 0.16, 0.68x for
0.22. Measured on the attacker's own screen, the fist reaches the strike frame **before** the server's throw
begins by about half the ping (table 3.4), because the client starts at the click and the server at arrival.
Other players' copies are started from the server's `startAt`, so they strike on the server's beat; the cost is
that a late event skips windup.

---

## 2. Taste: the owner's choices, in their own words

Questions were asked one at a time. Answers to dialog questions are the option the owner picked.

1. **What happens to a slower punch (replaces the brief's "a punch never cancels a punch"):**
   > "actually i should clarify, attacks should have different states. the initial wind up should be cancellable,
   > but after the windup when the punch is actually being thrown, it shouldnt be cancellable. meaning that if 2 ppl
   > punch at the same time, both will land, but if there was a clear faster person then they will cancel the other
   > persons wind up"
2. **Near-ties:** picked "Grace, try two sizes (Recommended)": a punch whose throw is due within a small grace
   counts as thrown; two sizes on the feel switch.
3. **Which clock the server's windup runs on:** picked "From arrival (Recommended)". The other player always gets
   the full windup on the server; the attacker's own fist leads the server by about half the ping.
4. **Knockback, round 1** (no ragdoll):
   > "i dont like the ragdoll when someone gets hit, especially during trades"
5. **Knockback, round 2** (the bumper-car feel):
   > "ok i dont like how you sorta dip underground/sit when you get knocked back, i want a sorta bumper car feel
   > where you just get bounced away and slide in the direction you were knocked instead of like actual knockback
   > youd see in a fighting game"
6. **Knockback, round 3** (distance from speed, steering):
   > "ok i think the knockback shouldnt be that far, the distance and velocity should depend on how fast the other
   > person is going while punching. also, i dont want you to be locked in place during the knockback, you should be
   > able to slightly curve your direction instead of just being frozen until the slide ends. also the slide
   > shouldnt be that slow, and also dont make it so you can move around during the slide as you should still get
   > knockback, but you should be able to redirect it a little, with some resistance"
7. **Steering, round 1:**
   > "ok the steering the knockback doesnt really seem very visible, hard to tell if it is or not"
8. **Steering, round 2** (with a screenshot of the slide trail):
   > "ok yeah this curve is wayyy to narrow. also, the steering keys are A and D, right?"

   Then picked "Bend much more", and "A/D, relative to slide", and added:
   > "ok maybe the narrow curve was caused by the camera"
9. **Steering, round 3:**
   > "i think the keys are swapped, pressing a makes u go right while d makes u go left"

   Fixed so A and D follow the screen (see traps).
10. **The feel switch, final pick:**
    > "2 5 7"

    That is startup 0.16 s, trade grace 0.10 s, slide steering 60.

What this means for the rebuild:
- The owner wants **readable, springy, low-commitment** hits: a trade is common (grace 0.10), knockback is a
  slide, never a fall, and the hit player keeps some control (steering) but can't walk out of it.
- Distance must come mostly from the puncher's speed: a standing punch nudges (about 4 studs), a running one sends
  (about 26 studs at walk speed). The owner never judged the placeholder strength numbers by feel at lag; piece 2
  owns them.
- Any look or feel question was settled in Studio, not in words. The slide trail (key T) is what made steering
  judgeable at all; keep debug visuals like it for piece 2.
- With 0.16 / 0.10, only the first 0.06 s of a windup can be cancelled by a punch. After that, a punch hit is a
  near-tie and trades. That follows from the owner's two picks; it has not been shown to the owner as a number.

---

## 3. Measured

Setup: Studio local playtests, network simulator with fixed delay (inbound = outbound = ping/2), no jitter, no
loss. "Solo" = one client against the server-owned bot (the bot has no lag). "Two players" = Studio "Clients and
Servers" with 2 players. Rows are timed presses from the experiment runner: A presses at T, B at T + planned gap.
"Server gap" = B's press arrival minus A's, as the server saw it. Studio was often in the background (client 15
fps); every client measurement line carries its fps in the logs.

### 3.1 Trade rate: the rule itself (by the gap the SERVER saw)

Two players, 2 reps x 9 planned gaps per run. Fraction of rows that traded.

| Ping (both) | Grace | server gap <= 0.05 s | 0.05-0.10 s | 0.10-0.15 s | > 0.15 s |
|---|---|---|---|---|---|
| 0 ms | 0.10 | 6/6 | 4/4 | 0/4 | 0/4 |
| 100 ms | 0.10 | 6/6 | 4/4 | 0/5 | 0/3 |
| 100 ms | 0.05 | 6/6 | 0/5 | 0/4 | 0/3 |
| 200 ms | 0.10 | 6/6 | 4/4 | 0/7 | 0/1 |
| 200 ms | 0.05 | 6/6 | 0/4 | 0/4 | 0/4 |
| P1 0 ms, P2 200 ms | 0.10 | 5/5 | 5/5 | 0/2 | 0/6 |

**Every row traded exactly when the server saw the presses within the grace, at every ping.** Solo runs against
the bot gave the same split (data/solo_vs_bot_*.csv). Outside the grace, the later windup was always cancelled
(or, at more than about 0.17 s apart, the first punch landed before the second press arrived).

### 3.2 Trade rate: what the PLAYERS meant (by planned press gap)

| Pairing | Ping | Grace | planned 0 | planned 0.04 | planned 0.08 | planned 0.12 | planned 0.16 |
|---|---|---|---|---|---|---|---|
| 2 players | 0 / 100 / 200 ms (equal) | 0.10 | 2/2 | 4/4 | 4/4 | 0/4 | 0/4 |
| 2 players | 100 / 200 ms (equal) | 0.05 | 2/2 | 4/4 | 0/4 | 0/4 | 0/4 |
| 2 players | P1 0 ms, P2 200 ms | 0.10 | 2/2 | 2/4 | 2/4 | 2/4 | 2/4 |
| solo vs bot | 0 ms | 0.10 | 2/2 | 4/4 | 4/4 | 2/4 | 0/4 |
| solo vs bot | 0 ms | 0.05 | 2/2 | 2/4 | 2/4 | 0/4 | 0/4 |
| solo vs bot | 100 ms | 0.10 | 2/2 | 2/4 | 2/4 | 2/4 | 2/4 |
| solo vs bot | 200 ms | 0.10 | 0/2 | 2/4 | 2/4 | 2/4 | 2/4 |

(Planned gaps are counted both ways: +0.04 and -0.04 together.)

- **Equal lag cancels out.** Both presses are delayed by the same one-way trip, so the server sees the gap the
  players made. Trade rates at 100 and 200 ms match 0 ms exactly.
- **Unequal lag shifts the window, it doesn't shrink it.** The 200 ms player's presses arrive about 0.10 s late,
  so "simultaneous" for the server means that player pressing about 0.10 s earlier. The window is the same width,
  centred off zero (mismatch run: planned -0.16 to 0 traded, +0.04 and later cancelled). Same against the
  lag-free bot.

### 3.3 Could the defender react? (how much of the other's windup each player saw)

`ClipPlayer.playAt` returns the windup time left when the "start" event arrived. Windup is 0.16 s.

| Pairing | Ping | Other's windup seen (avg, range) |
|---|---|---|
| 2 players | 0 ms | 137 ms (121-141) |
| 2 players | 100 ms | 84 ms (56-106) |
| 2 players | 200 ms | 33 ms (4-51) |
| 2 players, mismatched | P1 0 ms sees P2 | 129 ms |
| 2 players, mismatched | P2 200 ms sees P1 | 34 ms |
| solo vs bot | 0 / 100 / 200 ms | 123-130 / 77-79 / 27-28 ms |

**Yes, the defender sees trades and cancels it couldn't have reacted to.** Even at 0 ms the full windup (about
0.13 s seen) is shorter than a human reaction (about 0.2 s), so the windup is a read, not a reaction window. At
200 ms the defender sees about 0.03 s of it: the punch effectively appears already thrown. Nothing in this
piece compensates (see open gaps).

### 3.4 Delay between the client's own windup and the server's phases

| Pairing | Ping | Own windup shown ahead of the server's startup | Own fist strikes ahead of the server's throw |
|---|---|---|---|
| 2 players | 0 ms | 10 ms (5-16) | 2 ms (-27..8) |
| 2 players | 100 ms | 61 ms (57-81) | 54 ms (43-74) |
| 2 players | 200 ms | 109 ms (100-130) | 103 ms (83-124) |
| solo | 0 / 100 / 200 ms | 16-18 / 66 / 113-116 ms | 10 / 60 / 106-110 ms |

About one-way lag plus a frame, as the timeline predicts (the server starts at arrival). Buffered punches are the
exception: the client throws them at the server's ready time, so they show 0 ms ahead.

### 3.5 Cancel rules (solo vs bot, startup 0.16, grace 0.10, each case twice per ping)

| Case | Hit lands (after A's server start) | 0 ms | 100 ms | 200 ms |
|---|---|---|---|---|
| hazard in windup | 0.050-0.052 s | cancelled | cancelled | cancelled |
| hazard in throw | 0.181-0.185 s (throw 0.16-0.21) | not cancelled | not cancelled | not cancelled |
| hazard in recovery | 0.300-0.302 s | not cancelled | not cancelled | not cancelled |
| punch in windup, throw 0.11-0.13 s away (> grace) | | cancelled | cancelled | cancelled |
| punch in windup, throw 0.096 s away (< grace) | | trade | trade | trade |

### 3.6 Buffer (press 0.06 s before ready, mash again 0.03 s later; 4 rows per ping)

| Ping | Rows with exactly one buffered punch | Throw noticed late by | Presses refused locally |
|---|---|---|---|
| 0 ms | 4/4 | 7-8 ms (one frame; the punch itself is scheduled exactly) | 0 |
| 100 ms | 4/4 | 6-7 ms | 0 |
| 200 ms | 4/4 | 6-7 ms | 0 |
| before the fix: 100 / 200 ms | 3/4 / 0/4 | | 5 / 8 |

Never doubled in any run.

### 3.7 Trade knockback uses the other's speed

Standing player against the bot running in at 30 studs/s, both pressing on the same beat, 4 trades:

| | Server-measured speed | Launch (expected) | Launch (measured) |
|---|---|---|---|
| standing player | 0.0 | 24 + 30 x 2 x 0.5 = 54 | 53.5-54.9 |
| running bot | 29.5-30.9 | 24 + 0 = 24 | 24.0 |

Speeds come from the server's own position samples over the last 0.1 s, never `AssemblyLinearVelocity`.

### 3.8 The slide (knockback placeholder, measured in Studio)

| Push | Slide | Time to control | Steering held (60) |
|---|---|---|---|
| 24 (standing puncher) | 4.3 studs | 0.28 s | |
| 56 (walk-speed puncher) | 25.8 studs | 0.78 s | 21.0 forward, 9.7 sideways, ends about 80 deg off its start line |

The body stayed upright (tilt 0.0-0.1 deg), and its root never went below 2.94 against 3.00 standing.

### 3.9 Server cost and bytes per punch (solo, 0 ms)

- Server time per missed punch (sweep + resolve, `os.clock`): **avg 66 us**, median 60, p90 118, max 148
  (n=77). Whole Heartbeat handler: avg 22 us a frame, worst frame 831 us.
- Remote payload (the script's count, no Roblox packet overhead): about **103 bytes per missed punch per
  listening client** (start 51 + active 27 + miss 25); about 119 for a landed punch, plus about 29 for a cancel.
  Presser only: about 24 up, 24 back.
- `Stats.DataSendKbps` couldn't see it: bot punching every 1.2 s 2.25 KB/s, bot off 2.29 KB/s. Character
  replication drowns about 0.08 KB/s of punches.

---

## 4. Self-checks

### 4.1 Lune specs, as they ran (build punch-16)

Command from the repo root: `C:\Users\spicy\.rokit\bin\lune.exe run study/combat/01-punch-timeline/specs/run.luau`

```
== phases
PASS  idle press starts
PASS  startup->active->miss->ready at scheduled times  (active@0.160 miss@0.210 ready@0.410)
== frame-rate independence
PASS  same event times at 10/30/60/144 fps
== buffer
PASS  press 0.08 before ready buffers
PASS  buffered punch starts on time despite a late frame  (start at 0.41000000000000003)
PASS  buffered punch's own schedule is from 0.41
PASS  buffered press never doubles (watched to 2 s)  (1 starts)
PASS  press 0.15 before ready is refused
PASS  refused press throws nothing later
PASS  press in startup refused
PASS  press in active refused
PASS  hit recovery ends at hit + 0.1
PASS  press in hit recovery buffers
PASS  buffered after hit starts at 0.27
== cancel rules
PASS  hazard in startup cancels
PASS  hazard in active doesn't cancel
PASS  hazard in recovery doesn't cancel
PASS  hazard 0.01 before throw still cancels
PASS  hit in recovery keeps the buffer
PASS  punch hit in early startup cancels
PASS  punch hit 0.04 before throw (grace 0.05) is a near-tie
PASS  punch hit 0.06 before throw (grace 0.05) cancels
PASS  same 0.06 with grace 0.10 is a near-tie
== contact and trade
PASS  both active + reach back = trade
PASS  B active, no reach = hit, B still throwing
PASS  B 0.03 behind, grace 0.05 = trade
PASS  B 0.08 behind, grace 0.05 = B cancelled
PASS  default grace (the owner's 0.10): B 0.08 behind = trade
== hitbox
PASS  target 3 ahead is inside
PASS  target 6 ahead is inside (edge+radius)
PASS  target 7 ahead is outside
PASS  target behind is outside
PASS  turned 90: target ahead on -X inside
PASS  turned 90: target on -Z outside
PASS  a fast crossing: once per frame misses, sweep finds it
PASS  server-measured speed  (60 studs/s)
== knockback (placeholder)
PASS  hit: Base + 30 x SpeedScale  (84)
PASS  trade: Base + other's 30 x SpeedScale x 0.5  (54)
PASS  the puncher's speed decides most of it (walk speed 16 vs standing)  (standing 24, walking 56)
PASS  capped at MaxSpeed
PASS  pushed along puncher -> target
PASS  on top of each other: falls back to facing
== steering while sliding
PASS  sideways input pushes sideways only  (0, 1)
PASS  input along the slide can't speed it up
PASS  input against the slide can't brake it
PASS  no slide, no steering
PASS  D pushes to the slide's right  (1, 0)
PASS  A pushes to the slide's left  (-1)
PASS  no key, no steering
PASS  sliding back toward the camera: D goes screen-right, A screen-left  (sign -1, D 1, A -1)
PASS  sliding away: D goes screen-right, A screen-left  (sign 1, D 1, A -1)
PASS  sliding straight across the screen: falls back to the slide's own right
PASS  full slide at 56 with D held: a wide arc, 45 to 150 degrees  (turned 91.6 deg over 0.77 s)
== rate limit
PASS  100 requests in a second: about burst + 8 pass  (10 passed)
== clip vs phases
  startup 0.12: windup plays at 1.25x so the strike frame (0.150 s) meets the throw
  startup 0.16: windup plays at 0.94x so the strike frame (0.150 s) meets the throw
  startup 0.22: windup plays at 0.68x so the strike frame (0.150 s) meets the throw
PASS  clip strike is inside the 0.16 startup's first active frame  (strike 0.15, startup 0.16)

55 passed, 0 failed
```

### 4.2 The specs proved on broken code first

All 41 first-draft specs passed at once, so each rule was broken on purpose in a scratch copy:

| Mutant | Caught by |
|---|---|
| buffered punch starts at the frame time, not the ready time | `buffered punch's own schedule is from 0.41` |
| hazards get the near-tie grace | `hazard 0.01 before throw still cancels` |
| trade ignores whether B was cancelled | `B 0.08 behind, grace 0.05 = B cancelled` |
| remembered press kept after use | **not caught**: the spec watched only to 0.47 s. Extended to 2 s, it still passed, because `begin()` also clears the press |
| remembered press never cleared anywhere | `buffered press never doubles (watched to 2 s)  (4 starts)` |

### 4.3 Studio checks (run through Studio MCP `execute_luau`, results as returned)

Sync check before every play test, in the Edit view (matched the stamp on disk each time):
```lua
return tostring(game.ServerScriptService.StudyServer.Source:match("BUILD = \"([%w%-]+)\""))
--> punch-16 botRun true
```

Rig check (this found the cause of the "dip"):
```
spicycaik root y 3.00 size 2, 2, 1  leg bottom 0.00 (root-space -3.00) leg size 1, 2, 1 collide false  hip 0.00  floor top 0.00
```

Slide check, after the pad (a knock fired at the real client, W/D held by the MCP keyboard tool):
```
me: lowest root y 2.95 (stand 3.00), tilt 0.0 deg, peak slide 40.0 st/s, slid 29.9 studs in 1.16 s, then control back | bot: lowest root y 2.95, tilt 0.0 deg, moved 28.4 studs (to now)
push 24: slid 4.3 studs in 0.28 s, sideways drift 0.0, lowest root y 2.94
push 56: slid 25.8 studs in 0.78 s, sideways drift 0.0, lowest root y 2.94
W held: true; MoveDirection non-zero on 48 of 48 sliding frames (last 0, 0, -1); slid 25.5 studs in 0.78 s, sideways drift -5.0 studs, turned 11.3 deg
21 dots (21 orange); forward 21.0, sideways +9.7 studs (+ = the slide's right); end heading 77 deg | [6/7/8] slide steering 60   [T] slide trail on
22 dots; slid 21.3 toward the camera (+Z), drift +9.8 in X (+ = screen right)
```

Network simulator, read back per window before and after (two-player test):
```
Player2 before IN 0 OUT 0 -> now IN 50 OUT 50, measured ping 104 ms
Player1 before IN 0 OUT 0 -> now IN 50 OUT 50, measured ping 103 ms
... (end) Player1 IN 0/0/0.00 OUT 0/0/0.00, Player2 IN 0/0/0.00 OUT 0/0/0.00, server window IN 0 OUT 0, edit window IN 0/0/0.00 OUT 0/0/0.00
```

The experiment runner itself is a check script: start one from the Server view with
`workspace:SetAttribute("StudyRunSpec", '{"kind":"trade","vsBot":false,"reps":2,"grace":0.10,"offsets":[...],"nonce":1}')`
(kinds: trade, cancel, buffer; `botRun` makes the bot run in). It prints one `[STUDY-ROW]` JSON line per row, then
`[STUDY-CSV]` lines and a `[STUDY-SUM]` line. Read them back from the Server view with
`LogService:GetLogHistory()`.

---

## 5. Traps hit

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | Every synced script was exactly 1 byte shorter in Studio than on disk | `rojo build` drops the trailing newline. The vault reads "one byte short" as "not synced" | Check the build stamp, not byte counts, after a `rojo build` |
| 2 | Arena never built, no bot: "cannot write 'FallenPartsDestroyHeight' (lacking capability PluginOrOpenCloud)" | Not writable from a game script | Set it in the project file's `Workspace.$properties`. Rojo serve did NOT push that property live, so it was also set once in the Edit view |
| 3 | "Hazard in active" landed in the windup; "hazard in windup" landed before the press | The block counts as a hit 2.5 studs out (0.055 s early at 45 studs/s), and it was timed from the PLANNED press, not the server's start (which is arrival) | Start the block further out by its reach, and time it from the server's start of that punch |
| 4 | The bot stood still far from its post: `WalkToPoint` set, `MoveDirection` zero | Writing the root's CFrame every frame (to face the player) cancels a `Humanoid:MoveTo` | `Humanoid:Move(dir)` every frame; only turn it once home |
| 5 | Selene: "1251 parse errors"; StyLua re-indented everything with spaces | Both ran from the study folder, so they never found the repo's `selene.toml` / `stylua.toml` | Run both from the repo root |
| 6 | `lune` failed outside the repo: "no aftman.toml files list this tool" | The Aftman shim on PATH only works where an aftman.toml lists it | Call `C:\Users\spicy\.rokit\bin\lune.exe` directly |
| 7 | Client `LogService.MessageOut` saw no server lines | Client and server logs are separate data models | Read `LogService:GetLogHistory()` in the Server view |
| 8 | Hit bodies "dip underground/sit" | `PlatformStand` removes the Humanoid's hip support, and R6 legs don't collide, so the torso sinks to the floor | A massless, invisible, low-friction pad welded under the feet, colliding only while knocked |
| 9 | Steering "hard to tell", "wayyy too narrow" | Steering followed the camera, so A/D were only partly sideways to the slide; and 25 studs/s^2 was weak | Push fully sideways; strengths 40/60/80 |
| 10 | "pressing a makes u go right while d makes u go left" | "Relative to the slide" mirrors when you slide back toward the camera, the usual case after a hit | Pick the sign from the camera's right when the slide starts, and keep it for that slide |
| 11 | A test "after the fix" showed the old behaviour (HUD said steering 25) | Play was started in the same batch as the sync check, before the change synced | Check the stamp, THEN start Play, in separate steps |
| 12 | At 100-200 ms the buffered punch never came out; client logged "refused LOCALLY ... ready in 108-178 ms" | The client re-bases its timeline on the server's schedule, which is one-way lag later; judged on its own clock, a press 0.06 s early looked 0.11-0.18 s early, so it was never sent | Widen the client's prediction buffer by half the ping, every frame, for both accepting and throwing the press. If the server throws a buffered punch the client didn't, play it from the server's start |
| 13 | "Punch in the windup" started trading instead of cancelling | Not a bug: grace 0.10 with startup 0.16 leaves only the first 0.06 s cancellable by a punch | Test rows must hit earlier than startup - grace; this is now a design fact (section 2) |
| 14 | Two specs failed after the default grace changed to 0.10 | They were named for 0.05 but used the default | Specs named for a value set that value; one new spec covers the default |
| 15 | Two-player "100 ms" run measured 1 ms ping | In "Clients and Servers" each window is its own process with its own `settings().Network`; setting it in the server window shapes nothing | Set the knobs in EACH player window, read back `Stats.PerformanceStats.Ping`, and reset each window afterwards (the values persist on the machine) |
| 16 | A capture came back as the HUD on a blank screen | Studio was behind other windows: the 3D view doesn't draw for captures | Use numbers (tilt, root height, trail dots) as the check, and let the owner look |
| 17 | Timings noisy, the client at 15 fps | Studio in the background | Every client line logs its fps; trust server-side arrival times |

---

## 6. Don'ts for the rebuild

- **Don't back-date the windup by ping.** The owner chose arrival; the server's windup always runs in full.
- **Don't judge the client's buffer on the server's re-based schedule without adding the travel time** (trap 12),
  and don't let a client refuse a press the server would have buffered.
- **Don't resolve contacts in callback order.** Gather every contact this frame from every punch, sort by time,
  resolve in order, and re-check each one (a punch may have landed or been cancelled a moment earlier).
- **Don't check the hitbox once per frame.** Sweep the active window between frames (a 1200 studs/s crossing slips
  through a per-frame check; spec in 4.1).
- **Don't trust client-sent timing for gameplay.** The client clock in the request is for measuring only.
- **Don't take a fighter's speed from `AssemblyLinearVelocity`.** Use the server's own position samples.
- **Don't let presets bend a punch in flight.** Copy the phase times at the start of each punch.
- **Don't knock R6 bodies with `PlatformStand` alone** (they sink), and don't ragdoll: the owner rejected both.
- **Don't drive a walking Humanoid and write its root CFrame every frame** (MoveTo stops).
- **Don't make knockback a fixed distance.** The owner wants it from the puncher's speed.
- **Don't make steering camera-relative or slide-relative**; screen-relative, latched per slide.
- **Don't time a test's hits from the plan.** Time them from the server's start (arrival).
- **Don't assume equal-lag results hold for mixed lag.** The trade window shifts by the lag difference.
- **Don't rely on the windup as a reaction window**, even at 0 ms (section 3.3).
- **Don't set the network simulator in the server window for a multi-client test**, and don't leave it set.
- **Don't copy the old Clash.** It is gone; trades replace it.

---

## 7. Open gaps

1. **Reaction at lag.** At 200 ms the defender sees about 0.03 s of a 0.16 s windup, and the 200 ms player in a
   mixed pair sees about 0.03 s of the other's. Undecided: accept it, add an earlier tell, or show the windup from
   the attacker's click (which would need the server to trust or estimate it). Owner call.
2. **Mixed-lag fairness.** The trade window shifts by the lag difference (about 0.1 s for 0 vs 200 ms). Nothing
   compensates.
3. **Hitbox lag compensation** (attacker lead, target rewind, the vault's "Server Melee Checks Run on Stale
   Positions") was not applied; boxes are generous and fighters stood still or walked. Piece 3.
4. **Knockback is a placeholder.** Base 24, scale 2, friction 0.3 and steering 60 were judged at 0 ms against
   the bot, never at lag. Piece 2. Bounce between two sliding players was built (pad elasticity 0.5) but never
   tested.
5. **The server doesn't know when a client's slide ends.** Punches are refused only for the first 0.25 s of a
   knock; a sliding player can punch after that.
6. **What a cancelled windup leaves.** A cancelled fighter goes straight to idle (no stun, no recovery). Undecided.
7. **Only fixed delay was tested.** No jitter, no packet loss (the simulator caps loss at 0.5%), no live server
   (the vault says live delays are larger).
8. **The windup choice (0.16) and grace (0.10) were picked solo, at 0 ms, against the bot.** Not re-judged with two
   people or at lag. The cancellable part of the windup (0.06 s) has not been shown to the owner as a number.
9. **Gamepad.** R2 and the stick's steering are coded but untested on a real pad.
10. **Holding the punch button** does nothing (press only). The vault's hold-to-attack pattern was not built.
11. **Two of six rows in the running-bot test** weren't logged as trades. Not investigated.
12. **Roblox packet overhead per punch** was not measured (DataSendKbps can't see it).
13. **The JabRight clip** was copied as it is; its windup reads at 0.16, but the owner hasn't judged it at 0.12 or
    0.22 by look.

---

The report is ready to paste back to the planning session.
