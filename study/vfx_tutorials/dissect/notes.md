# Taking apart real Roblox VFX (2026-11-24)

Part 2 of the VFX study: free Creator Store effects inserted into the study place (`ServerStorage.VFXDissect`, scripts
removed, Edit mode only), previewed once each in Play (`preview_14_effects.mp4`, sheet `preview_14_effects_sheet.jpg`),
and every emitter's settings read straight from the instances. Library textures allowed for study (owner, 2026-11-24).

Sources (asset id, creator): D1 Punch vfx 74270016807949 (OneBeams); D2 Black Flash VFX 102185762902096
(KermiCantAnimate); D3 Fire slash attack VFX 107157303748652 (SquavRblx); D4 Explosions VFx 88358016376585 (cyncxx12);
D5 VFX PACK 112672322113504 (Euphoric Games Community); D6 Yona VFX Pack 18170940328 (horte132). The Creator Store's
"punch impact" results were mostly spam reuploads from throwaway accounts and were skipped.

Quality at 17 studs (preview): best reads were Yona Hit-03 (starburst flash with long rays), Yona Golden-Sparks-01,
Yona Explosion-01 (gold streaks, black rocks, big grey smoke), D1 punch (white crescent shards and wisps). The Euphoric
"Anime Punch" effects barely showed. D2/D3 carry PointLights that light the floor in a big warm pool.

Format: `B` Brightness, `LE` LightEmission, `LI` LightInfluence, `or` Orientation, size/tr/sq are NumberSequence
keypoints `time:value~envelope`, `EC` the EmitCount attribute, `z` ZOffset.

## Raw values

### D1 Punch vfx (OneBeams): 8 emitters, all EmitCount attributes
```
Flash tex=9509570418 B=1 LE=1 LI=1 or=FacingCamera life=0.18 spd=0 size=[0:0 0.33:5.69 0.53:2.44 0.73:0.81 1:0] tr=[0:0 1:0] rot=0..180 EC=1
Debris tex=8788474862 B=7 LE=1 LI=0 life=0.1..0.3 spd=30..40 spr=360 size=[0:0 0.27:0.25~0.25 1:0] drag=9 rot=0..360 EC=12
Shards tex=7994629137 B=12 LE=1 LI=0 or=VelocityParallel life=0.1..0.3 spd=30..40 spr=360 size=[0:1 0.29:3~0.94 1:1] drag=7 EC=16
Crecents tex=10927170198 B=1 LE=1 LI=1 or=VelocityParallel life=0.2..0.3 spd=0 spr=360 size=[0:0 0.33:4.38~1.13 1:4.38~1.13 1:0] tr=[0:0 0.38:0.13 1:1] rot=0..180 rs=400..600 EC=3
Dots tex=9544360525 col=149,144,149 B=1 LE=1 LI=0 life=0.45..1.4 spd=12..102 spr=25,30 size=[0:0.77 1:0] drag=6 acc=0,-15,0 rot=-360..360 rs=-120..120 z=1 dir=Back EC=12
Dust tex=9544354287 col=149,144,149 B=2 LE=0 LI=0 life=0.45..1.4 spd=8..70 spr=10,30 size=[0:4 1:4] tr=[0:1 0.09:0.59 0.25:0.76 0.67:0.93 1:1] drag=6 rs=-120..120 dir=Back EC=12
Dust2 tex=7216854921 col=149,144,149 B=1 LE=1 LI=0 life=0.45..1.4 spd=8..70 spr=25,30 size=[0:4 1:4] tr=[0:0.47 0.25:0.76 0.67:0.93 1:1] drag=6 acc=0,-15,0 z=1 dir=Back EC=12
Waves tex=9544366974 col=149,144,149 B=1 LE=1 LI=0 or=VelocityParallel life=0.45..1.4 spd=12..102 spr=0,30 size=[0:2 1:2] tr=[0:0.77 0.46:0.92 1:1] drag=6 rot=-90 z=1 dir=Back EC=7
```

### Yona Combat-VFX Hit-01 (3)
```
Hit tex=15442057794 B=10 LE=1 LI=0 life=0.45 spd=0 size=[0:4 0.99:3.81 1:4.5] tr=[0:1 0.03:0 0.9:0 1:1] z=4 fb=Grid4x4/OneShot EC=3
Sparks tex=10198439352 B=10 LE=1 LI=0 life=0.13..0.25 spd=0.01 size=[0:0.25 0.38:3 1:3] tr=[0:1 0.25:0 0.75:0 1:1] rot=-360..360 z=5 fb=Grid4x4/OneShot
ShockWave tex=16477162837 B=10 LE=1 LI=0 life=1 spd=0.01 size=[0:0.44 0.5:3.75 1:5.13] tr=[0:0 1:0] rot=-360..360 z=3 fb=Grid4x4/OneShot locked EC=1
```

### Yona Hit-02 (4)
```
Swipe tex=11973936966 B=10 LE=0.5 LI=0 life=0.5 spd=0.01 size=[0:3.5 1:3.5] tr=[0:1 0.11:0.28 0.5:0 1:1] rot=-360..360 rs=1000 locked EC=1
Hit2 tex=15514662196 B=25 LE=1 LI=0 life=0.5 spd=0.01 size=[0:3.69 0.24:4.06 0.32:4.44 0.4:5.13 0.49:4.69 0.53:4.75 0.58:4.44 0.61:4.06 1:0.06] tr=[0:0 1:0] rs=-150..150 z=4 fb=Grid4x4/OneShot locked EC=1
ShockWave tex=12239789629 B=10 LE=0.5 LI=0 life=0.5 spd=0.01 size=[0:3.5 1:3.5] tr=[0:1 0.5:0 1:1] z=3 fb=Grid4x4/OneShot locked EC=1
Hit1 tex=13634052022 B=25 LE=1 LI=0 life=0.5 spd=0.01 size=[0:3.43 0.25:3.86 0.32:4.05 0.4:4.46 0.48:4.18 0.54:4 0.59:4.13 0.63:3.79 1:0.06] tr=[0:0 1:0] z=4 fb=Grid4x4/OneShot locked EC=1
```

### Yona Hit-03 (5), the best impact read (Hit-04 is the same with longer Lines, Speed 36-91)
```
Ring tex=7919579655 B=15 LE=0 LI=0 life=0.25 spd=0 size=[0:0.72 0.55:4.4~0.17 1:5.27~0.28] tr=[0:0 0.5:0 1:1] EC=5
Lines tex=7845168136 B=3 LE=0.5 LI=0 or=VelocityParallel life=0.2..0.4 spd=25..45 spr=360 size=[0:1.19~0.99 1:0] tr=[0:0 0.87:0 1:1] drag=12 z=1.45 locked EC=5
EffectRing tex=7541669000 B=1 LE=1 LI=0 or=VelocityParallel life=0.15 spd=0 size=[0:1.4 1:5.44~2.88] tr=[0:0 0.5:0 1:1] rot=-360..360 EC=5
HitEffect tex=7919757890 B=2 LE=0.3 LI=0 life=0.15 spd=0 size=[0:3.5 1:0] tr=[0:0 1:0] rot=-360..360 EC=5
OtherLines tex=7845168136 B=3 LE=0.5 LI=0 or=VelocityParallel life=0.2 spd=0.72..1.45 spr=360 size=[0:3.92 1:0] tr=[0:0 0.87:0 1:1] sq=[0:-1.73~0.49 1:-0.11] drag=12 z=1.45 locked EC=5
```

### Yona Hit-05 (6)
```
Embers1 tex=10558378459 B=10 LE=1 LI=0 life=0.32 spd=13 spr=360 size=[0:0 0.27:0.3 1:0] tr=[0:0 1:0] drag=3.3 z=3 locked EC=13
Sparks1 tex=7845168136 B=10 LE=1 LI=0 or=VelocityParallel life=0.32 spd=14.3 spr=360 size=[0:0 0.27:1.07 1:0] drag=0.1 z=3 locked EC=7
Embers2 tex=10558378459 B=10 LE=1 LI=0 life=0.32 spd=14 spr=360 size=[0:0 0.56:0.42 1:0] drag=0.7 z=3 locked EC=9
Glow1 tex=9973574373 B=10 LE=1 LI=0 life=0.32 spd=0.01 size=[0:0 0.42:2.56 1:3.93] tr=[0:0 1:1] z=3 locked EC=2
Ring1 tex=10558425570 B=10 LE=1 LI=0 life=0.32 spd=0.01 size=[0:0 0.49:2.44 1:3.33] tr=[0:1 0.3:0.26 0.5:0 0.7:0.25 1:1] rot=-360..360 rs=725 z=3 locked EC=5
Star tex=13768810492 B=8.44 LE=1 LI=0 life=0.1..0.25 spd=0 size=[0:1.56~0.13 1:0.5~0.13] tr=[0:1 0.5:0 1:1] z=4 EC=25
```

### Yona Golden-Sparks-01 (5), colour 255,235,83 on all
```
ShockWave tex=16477162837 B=10 LE=1 LI=0 life=1 spd=0.01 size=[0:0.44 0.5:3.75 1:5.13] tr=[0:0 1:0] z=3 fb=Grid4x4/OneShot locked EC=1
Specs1 tex=17086409913 B=5 LE=1 LI=0 life=0.25..0.5 spd=10..15 spr=360 size=[0:0.29~0.25 1:0] tr=[0:1 0.1:0 1:0] drag=1 z=1 locked EC=5
Specs2 tex=17088300017 B=5 LE=1 LI=0 life=0.2..0.4 spd=12 spr=360 size=[0:0 1:0.39] tr=[0:1 0.03:0 0.8:0 1:1] drag=1 z=1 locked dir=Bottom EC=5
Sparks tex=6763809313 B=10 LE=1 LI=0 or=VelocityParallel life=0.5..1 spd=25 spr=180 size=[0:0.87~0.87 1:0] tr=[0:1 0.25:0 1:1] sq=[0:0.19~1 1:-0.49~1] drag=5 acc=0,-10,0 rot=-90 z=2 locked EC=25
Star tex=1084970835 B=1 LE=1 LI=0 life=0.25..0.5 spd=0 size=[0:1.56~0.13 1:0.5~0.13] tr=[0:1 0.5:0 1:1] sq=[0:-1 1:0.49] z=4 EC=25
```

### Yona Slash-01 (5)
```
SlashEffect tex=13780268621 B=10 LE=1 LI=0 or=VelocityPerpendicular life=0.4 spd=0 spr=5 size=[0:5 1:5] tr=[0:1 0.29:1 0.5:0 0.61:0 1:1] rot=-100 fb=Grid4x4/OneShot dir=Bottom EC=5
SlashImpact1 tex=16923007448 B=5 LE=1 LI=0 or=VelocityPerpendicular life=0.4 spd=0 spr=3 size=[0:6 1:6] tr=[0:1 0.1:0 1:0] rot=88..92 z=1 fb=Grid4x4/OneShot locked dir=Front EC=10
Specs1 tex=16923007448 B=5 LE=1 LI=0 or=VelocityParallel life=0.4 spd=10 spr=5,0 size=[0:0 1:2.67] tr=[0:1 0.5:0 1:1] acc=0,0,-10 rot=85..95 z=1 fb=Grid4x4/OneShot locked dir=Right EC=10
Specs2 (same, dir=Left) EC=10
Sparks tex=6763809313 B=10 LE=1 LI=0 or=VelocityParallel life=0.5..1 spd=25 spr=100 size=[0:0.87~0.87 1:0] tr=[0:1 0.25:0 1:1] sq=[0:0.19~1 1:-0.49~1] drag=5 acc=10,-10,0 rot=-90 z=2 locked dir=Back EC=25
```

### Yona Explosion-01 (10)
```
Smoke1 tex=10034873151 col=48,48,48 B=1.66 LE=0.6 LI=0 life=2..4 spd=18 spr=90 size=[0:4 1:9.06~0.94] tr=[0:1 0.54:0.43 1:1] drag=1 rs=-15..15 fb=Grid8x8/Loop EC=50
Specks1 tex=8068783649 col=255,235,83 B=500 LE=1 LI=0 or=VelocityParallel life=0.8..2.5 spd=30 spr=360 size=[0:0 0.4:0.69~0.69 0.67:0.06~0.06 1:0] drag=2 rs=-700..700 EC=40
Smoke2 tex=10180479311 col=35,29,27 B=0.6 LE=1 LI=0 life=2..4 spd=5..10 spr=360 size=[0:13.5 0.25:27~0.5 1:27] tr=[0:0.06 0.53:0.07 1:1] drag=1 rs=-18..18 EC=3
Dots tex=1084976679 col=140,140,140 B=1.29 LE=1 LI=0 life=0.5..2 spd=1..8 spr=360 size=[0:1 1:7.63~0.5] tr=[0:1 0.5:0.54 1:1] rs=-70..70 z=0.1 EC=35
HitTwo tex=2850138336 B=5 LE=1 LI=0 or=VelocityPerpendicular life=0.5..1 spd=0.01 spr=180 size=[0:0 0.05:1.13 0.07:3.37 0.1:9.88 0.14:4.38 0.3:0 1:0] tr=[0:1 0.5:0 1:1] EC=3
Hit tex=6967022163 (same curve as HitTwo)
CircleHit tex=1084991215 B=1 LE=1 LI=0 life=0.5 spd=0 size=[0:10 0.18:6.12 0.4:0 1:0] tr=[0:1 1:0] EC=4
Lines2 tex=9145574991 col=255,235,83 B=10 LE=1 LI=0 or=VelocityParallel life=0.3 spd=40..70 spr=360 size=[0:0 0.48:1.31 1:0] tr=[0:1 0.03:0.46 0.5:0 0.95:0.44 1:1] sq=[0:-0.04 0.2:0.44 1:3] rot=90 locked EC=25
PosExpSmoke tex=9232117588 B=1 LE=0 LI=0 life=1.5 spd=50..60 spr=360 size=[0:0.69 0.19:8.06 0.5:9.44 0.81:8.75 0.94:4.81 1:0] tr=[0:1 0.2:0.85 1:1] drag=6 EC=50
Dough tex=8132607319 col=120,131,147 B=0 LE=0 LI=1 life=0.4..0.8 spd=93 spr=90 size=[0:0 0.3:1.16 1:0] drag=10 acc=0,-70,0 rs=150 z=3.3 EC=25
```

## What the numbers add to the tutorials
- **Size curves are short and shaped**, not linear ramps: a pop is `0 -> peak at 0.05-0.33 of life -> smaller -> 0`
  (D1 Flash 0 / 5.69 at 0.33 / 2.44 / 0.81 / 0; Explosion Hit 0 / 9.88 at 0.1 / 4.38 at 0.14 / 0 at 0.3).
  Sparks and embers grow from 0 to a peak at ~0.27-0.4 of life and shrink back to 0. Rings grow fast then slow
  (0.44 / 3.75 at 0.5 / 5.13).
- **Transparency curves hold**: flash layers stay at 0 for the whole life and just end (`0:0 1:0`), or pop in from 1
  in the first 3-10% (`0:1 0.03:0 ... 1:1`). The fade is in the last 10-50%, never a straight 0-to-1 ramp.
- **Envelopes (`~`) give variety** to sizes (D1 shards 3~0.94, crescents 4.38~1.13), the same as the tutorials'
  "randomise size a lot".
- **Brightness**: 5-25 on everything bright; one extreme case of 500 on tiny gold specks (Explosion-01); dark smoke
  at Brightness 0-0.6 with a dark Color (35,29,27 or 48,48,48), never a black texture. LightEmission 0 on the Hit-03
  ring at Brightness 15 keeps it crisp instead of washed.
- **Emit counts**: 1-5 for flashes, rings and slashes; 5-16 for shards and lines; 12-40 for dots, sparks, specks;
  25-50 for smoke.
- **Squash for streaks**: negative squash lengthens along the velocity (`sq 0:-1.73 -> 1:-0.11`, `0:0.19 -> 1:-0.49`).
- **LockedToPart** on most hit layers, so the hit stays on the target.
- **Textures** (texture_wall_16.jpg): every one is a thin, crisp, simple shape on transparent: a crescent flipbook
  with a dark shadow line inside each crescent, uneven wisp rings (one with torn puffs on its lower edge), a single
  off-centre dot, a soft lozenge, a jagged flame shard, a 4-point spike, small 4-point stars, a thin glowing ring, a
  thin lens line, a solid spiky starburst, a radial ring of spikes, a hairline. Nothing noisy, nothing busy.
