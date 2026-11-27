# T15 - Twist VFX - How to Make Slash VFX (zlKdwujvP2A, 58:09)

Studied 2026-11-24 from captions (transcript.txt) plus frames: 15 keyframe contact sheets (1 frame / 12 s), 4 property-panel grids (40 crops at full resolution), 1 curve-editor grid (15 crops), 1 script grid (4 crops), 1 texture-browser strip (10 crops), a 2 fps intro sheet and a 15 fps burst of one finished slash. Kept frames are in `frames/`.

Labels: **S** = Spoken (captions), **O** = Observed on screen, **I** = Inferred.

## What it builds
A green "Wind Breathing" (Demon Slayer) sword slash on an R6 scythe/sword swing animated in Moon Animator: a particle slash (4+ stacked crescent emitters), a beam slash (about 10-15 curved Beams on one rotating attachment), specks/stars along the arc, ground wind (particles + shockwave + smoke flipbook + tweened neon wind meshes), a green character Highlight pulse, a tiny impact flash, rock/leaf debris and a charge wind on the sword. (O, S)

Finished look (O, 15 fps burst `t00m02s-00m03s_burst_15fps_result.jpg`): during the windup only thin green streaks run along the blade (~0.5 s). The slash appears at FULL size on one frame (no grow-in), a thick crescent of stacked streaks: dark green / near-black tail streaks underneath, saturated lime body, pale yellow-white hot streaks in the middle, a white star flash at the centre. It sweeps about 90-120 degrees and is gone ~0.3 s after it appears. Grey translucent ground-wind rings, a few green leaves and tiny star specks stay ~1 s longer.

## Tools used (O, S)
- **ZonitoVisuals 3.11** plugin (he says "Sonido Visuals"): texture library with tabs Artists, Beam/Trails, Flipbooks, Statics, Meshes, Properties, VFX, Scripts; filters Favourites/Personal/Other/Wind/Flare/Smoke/Grid/Water; one click applies a texture (Replace). All particle textures in this video come from it (S: "we're going to use pre-made textures").
- **VFX Forge** panels: Emit (Count/Delay/Duration attribute), Resize, Retime (0.5x/1x/2x), Copier, Shifter (bulk +/- Brightness, Color, LightEmission, Size...), Curve editor (Start/End/Envelope/Smoothness preset curves for Transparency, Size, Beam Widths). Shift+R loop-emits, R emits once. (O, S)
- VFX Suite mentioned as equivalent; Moon Animator for the animation and its keyframe events. (S)
- He drew the main beam texture himself (S: "a texture I made. It's not amazing, but it works"; app not shown).

## Workflow order (O, S)
1. Part + Attachment, first ParticleEmitter = the base colour slash ("base colour first, then build on top"). 0:13
2. Stack more crescent emitters on the same attachment: dark under-layer, bright thin highlight, extra noisy/sharp textures, a 5-count randomised one. Uses Retime 0.5x to see the motion while tuning, then puts it back. 1:50-9:40
3. Fade-out pass on all particles (transparency hold then fade). 9:00
4. Beam slash: a second attachment group "BeamSlash", one attachment pair per Beam, curve to a semicircle, then duplicate and vary into a "broken-up" stack. 9:48-21:30
5. Specks/stars along the arc from 3-5 invisible parts. 21:30-26:00
6. Script: emit everything by attribute, tween beam widths to 0 and rotate the beam attachment; sync to the animation in a Moon Animator event. 26:02-36:00
7. Ground effects: wind particles, flat shockwave, smoke flipbook, realistic smoke, tweened neon wind meshes. 36:00-41:40
8. Highlight pulse on the character + impact flash at the slash tip. 41:42-46:15
9. Debris (rocks, then leaves after checking a reference artist). 46:16-51:30
10. Charge wind beams on the sword, enabled at swing start. 52:12-56:40
11. Scale the whole Model up (model scale scales every emitter), keep ground at 1.3. 57:00

## Layers
| # | Layer | Instance | Texture (rbxassetid) | Key properties | Timing |
|---|---|---|---|---|---|
| 1 | Base slash "Layered Slash whitegreyblack" | ParticleEmitter, VelocityPerpendicular | 13780268621 | Color 40,88,36; LightEmission 0; LightInfluence 0; Brightness 1; Size 8 then 7; Speed 0.001; RotSpeed -180; Rate 20 (unused); EmitCount 1; EmissionDirection Top; Box/Outward/Volume; Transparency hold 0 then fade | Lifetime 0.3 |
| 2 | Dark under-slash "Grey Slash 4" | ParticleEmitter | 84127812322926 | first black, then same dark green (S "not like pitch black"); Brightness 0.5; Size 9; ZOffset -0.02 (under); Transparency fade added (texture "just disappears at the end") | 0.3 |
| 3 | Bright highlight "Slash28" | ParticleEmitter | 99925185052573 | Color 167,193,133 (pale yellow-green); LightEmission 1; Brightness 0.5; Size ~9.4; EmissionDirection Bottom (flips the texture's facing); Rotation 180; RotSpeed 360 then 400; Speed 0.001; ZOffset 0.1 then -0.1; plus a duplicate a bit smaller and rotated further back toward the tail | 0.3 |
| 4 | "Small Slash 2" (5-count noisy streaks) | ParticleEmitter | 13580352351 then 13580362430 | Color 45,88,37; Brightness 20 then 30 with LightEmission 0; Size ~10-12 with random range (S "randomize the size ... 1.5"); Rotation -120 to -40 (random, tail end); RotSpeed 400 then 100; Speed 0; ZOffset 0.1; EmitCount 5 | 0.3 |
| 5 | Extra transparent textures under the slash | ParticleEmitter | noisy / sharp-edged slash from the library | high transparency "adds a little glowish look" (S); one "super bright" small area texture | 0.3 |
| 6 | Beam slash (10-15 beams) | Beam, one Attachment pair each, all under attachment "BeamSlash" | main: his own texture; Beam79 128022764849916 (jagged torn strip); Beam100 85772363699785 | see beam table | width tween 0.25 s |
| 7 | Specks | ParticleEmitter on 3-5 transparent parts along the arc | dot-like spec | Lifetime 0.4-0.6; Speed 5; EmissionDirection Back (along the slash); LockedToPart on; Acceleration -5,0,0; EmitCount 5 | 0.4-0.6 |
| 8 | Stars "Star147" | ParticleEmitter, FacingCamera | 12386386944 (4-point star) | Brightness 15; Color 45,88,37; LightEmission 0; Size curve with 2 random bumps (sparkle), last bump longer; Rotation random | 0.4-0.6, widened |
| 9 | "small ember specs" | ParticleEmitter, FacingCamera | 88848729824097 | Brightness 20; Size constant 3 (5 "too high", 2-3); Transparency short fade-in then fade-out | 0.3-0.75 |
| 10 | Ground wind "Wind Details" | ParticleEmitter, VelocityPerpendicular | 15556415618 | white; LightEmission 1; Transparency high; SpreadAngle 25; Size ease-out curve 0 to 15 (Curve editor Start 0 End 15 Envelope 3); ZOffset 2 (spoken 7) so it does not clip the floor; slight opposite rotations | 0.3-0.6 |
| 11 | Flat shockwave | ParticleEmitter, 1 emit | "Full Shockwave" (ring of wispy smoke) | Size growth "more linear" (preset 0 to 15) | short |
| 12 | Stylised smoke | ParticleEmitter, Shape Disc | "Stylized smoke ... fading" flipbook | FlipbookLayout Grid4x4, FlipbookMode OneShot, FlipbookBlendFrames on; Speed 0.001; Rotation -360..360; Brightness 0.4 "barely noticeable" | 0.7+ (value partly unreadable) |
| 13 | Semi-real + realistic smoke | ParticleEmitter | library smoke textures | lasts longer than the rest; few particles | longer |
| 14 | Ground wind meshes | MeshPart, Neon, attribute script | wind mesh | Size0 0 to Size1; EndTransparency 0.97 (S: neon needs it "real high"); Min/MaxDuration 5 (script divides by 10, so 0.5 s); RotationValue; random Y orientation | 0.5 s |
| 15 | Highlight | Highlight on the character | - | FillColor 61,138,61; FillTransparency 0.6 at peak; OutlineTransparency 1; DepthMode AlwaysOnTop; tween Circular, reverses, duration beamDuration/2 | ~0.25 s round trip |
| 16 | Impact flash | ParticleEmitter, FacingCamera, at the slash tip | 4-point star | Lifetime 0.05 then 0.02; LightEmission 1; Speed 0.002; size grows; a second copy whose size shrinks; a squashed copy; random rotation | 0.02-0.05 |
| 17 | Rocks | ParticleEmitter on an attachment | rock | Speed 10-30 then 30-50 then 80-100; Drag 3 then 7; Acceleration 0,-30,0; Shape Disc; EmissionDirection Right; SpreadAngle 40,180 (ring, "more out than up"); Rotation -360..360; size shrinks; no LightEmission (dark) | 0.5-1 |
| 18 | Leaves | ParticleEmitter | single leaf (cluster texture rejected) | green, Brightness ~0.4; fewer emitted | ~0.5-1 |
| 19 | Sword charge wind | Beams on the sword | old wind beam texture | transparency starts earlier + exponential curve; sped up 1.5 (I: TextureSpeed); widths tween 0 to stored width in 0.25 s linear; disabled (no fade) once the slash covers it | swing start |

### Beam settings (O, S)
| Property | Value |
|---|---|
| Attachments | each beam gets its own Attachment0/1 at +9.5 / -9.5 studs (19 apart); attachments turned 90 degrees so the curve bulges outward |
| CurveSize0 / CurveSize1 | 12.667 / 12.666 for a perfect semicircle (S: diameter x 2/3, i.e. 4/3 of the radius); others 55 (long arc, wider widths) and ~5 (small outer pieces) |
| Width0 / Width1 | 0 at the tail, 15-20 at the head while designing; later stored as attributes (e.g. Width0 3, Width1 5) and multiplied by 3 in code |
| FaceCamera | on ("if you look at it from the top, it'll just go flat") |
| Segments | 50 on curved beams; "you don't need to up your segments unless it curves" |
| TextureMode / Length / Speed | Stretch / 1 / 0 |
| LightEmission | 1 on beams whose texture has black in it; 0 on the dark backing beam |
| Color | 133,255,111 (lime) on the bright beams |
| Brightness | 1 main; 0.1 dark backing beam; 3 on a dot-texture beam |
| ZOffset | -0.1 dark backing beam, 0.05 dot beam (between), main beam front; also -0.05 seen |
| Transparency | NumberSequence used to cut off both ends of a texture ("works well if you just cut the ends off with transparency") |

## Textures
- Particle slash textures: white/grey crescents on transparent, many variants (thin, broken, chromatic, shaded) in ZonitoVisuals "Statics"/slash sets; a few come pre-coloured (orange, purple). Picked for "sharp and broken up" to fit the wind theme; coloured with Color, not baked colour. (O, S)
- Several textures are greyscale with black inside; he uses LightEmission 1 to drop the black, or keeps LightEmission 0 and drives Brightness (20-30) when he wants the dark parts to read. (O, S)
- Beam textures: vertical gradient strips with jagged/torn edges and drips ("Beam79"), one with "dots", and his own drawn strip. (O, S)
- Stars: 4-point sparkles with soft glow ("Star147"), 5-point stars; "Flare16"; specs that are slightly off-centre. (O)
- Smoke: a 4x4 stylised fading flipbook plus semi-realistic and realistic smoke; "Full Shockwave" is a soft ring of wisps. (O)
- Choosing: try a texture, judge it at real speed, swap it if it "looks dumb"; "don't be afraid to just spam slash textures" because you emit only one of each. (S)

## Motion and timing techniques
- Slash motion = RotSpeed on a VelocityPerpendicular particle. RotSpeed is degrees per second, so with a 0.3 s life it must go well above 360 to read (S). Negative values flip the spin direction; EmissionDirection Bottom vs Top flips which way the texture faces (S, O).
- Speed must be tiny but not 0 (0.001 / 0.01): VelocityPerpendicular needs a velocity to orient, and at 0 it disappears (S).
- Layer order by ZOffset differences of only 0.001-0.1 when the layers are only above/below each other; large ZOffset only to beat the ground or a character (S).
- Transparency curves: add a hold point at 0 and fade after it (dragging only the end point makes it fade from the start) (S). Fade-out keypoint around 0.5-0.6 of life on every layer (S).
- Size curves: ease-out (fast growth then settle) for wind, shockwaves, glows, explosions-style centre particles (O curve presets).
- Sparkle = 2 random bumps in the Size curve, last bump longer (S).
- Beam slash motion = tween the parent attachment's CFrame (+175 degrees Y over 0.25 s, starting at 90) while tweening all Width0/Width1 to 0 (S, O code). 175 not 180 so the tween never takes the short way backwards (S). Later a second, quarter rotation after the first because "my beams just aren't rotating far enough" (S).
- Neon wind meshes: Quad-Out size tween from Size0 to Size1 plus a linear transparency tween to 0.97 slightly shorter than the size tween (O code).
- Highlight: Circular easing, reverses, so it flashes in and back out (S, O).

## Scripting (O code at 33:24, 43:20, 55:44)
```lua
local part = workspace.windSlash1
local beamSlash = part.slash.BeamSlash
local ts = game:GetService("TweenService")
for i, v in part:GetDescendants() do
    if v:IsA("ParticleEmitter") then v:Emit(v:GetAttribute("EmitCount")) end
end
local beamMultiplier = 3
local beamDuration = .25
local tweenInfo = TweenInfo.new(beamDuration, Enum.EasingStyle.Linear)
for i, v in beamSlash:GetDescendants() do
    if v:IsA("Beam") then
        v.Width0 = v:GetAttribute("Width0") * beamMultiplier
        v.Width1 = v:GetAttribute("Width1") * beamMultiplier
        ts:Create(v, tweenInfo, {Width0 = 0; Width1 = 0}):Play()
    end
end
beamSlash.CFrame = CFrame.new(0, 90, 0)  -- as typed on screen
ts:Create(beamSlash, tweenInfo, {CFrame = beamSlash.CFrame * CFrame.new(0, 175, 0)}):Play()
```
- Every emitter carries an `EmitCount` number attribute (VFX Forge writes it; without the plugin add it by hand) so one loop emits the whole model. (S)
- Beams store their design widths as attributes and start at 3x then shrink to 0 "because it's immediately going to start shrinking, so it's going to look a lot smaller" (S).
- Mesh script (attribute driven, copy-paste reusable): random Y orientation; `duration = math.random(max, min) / 10`; size tween Quad Out; transparency tween Linear for `duration - .1` to `EndTransparency`; orientation + `RotationValue`; `task.delay(duration + .01)` resets Size to 0 and Transparency to the start value (O).
- Sword charge script: store each beam's Width0/Width1, set to 0, `Enabled = true`, tween back to the stored widths in 0.25 s Linear (O); disabled from the slash event (S).
- Sync: find the first frame or two where the swing starts in Moon Animator and fire there; he writes the code in a normal Script (autocomplete) and pastes it into the Moon Animator event (S). Second slash = duplicate model, paste the same code with "2" (S).
- Gotcha: flipping a perpendicular-particle model 180 degrees breaks some emitters' orientation; fix each by hand (S, O). Loop-emitting in Moon Animator can freeze tweens/highlights when Studio lags; reset (S).
- No clean-up/replication shown (it is a showcase, not game code) (O).

## Tips spoken (paraphrased)
- Slash lifetime 0.2-0.3; specks 0.4-0.6 (a bit longer than the slash); rocks 0.5-1.
- Base colour first, then layer; give it contrast (Demon Slayer wind green has bright yellowish spots).
- A dark (not black) under-layer gives the slash depth; pure black looked wrong.
- Use many textures for a slash: "Slashes are very hard to get right when you only use a couple."
- Beams: Hinokami Chronicles layers many beams; let pieces "break away and get thinner" away from the main slash; vary sizes; small offside pieces can glow more.
- Fine-tuning past a point is wasted because "it's going to move so fast you're not really going to see".
- Slash should just appear (no fade-in) for impact; small specks may fade in slightly.
- Impact: "if you can make out the shape super well, it's generally lasting too long"; "it should just be a flash of light"; layer a growing and a shrinking copy.
- He does not normally put glows on slashes.
- Wind: LightEmission on to hide black lines in wind textures.
- Mixing realistic smoke with stylised needs a bridging texture; easy to look stupid.
- Debris was too slow; after checking a reference artist (Roan) he went to Speed 100 + Drag 7 and emitted fewer: "Don't be afraid to use references".
- With LightEmission on, use Brightness to control apparent transparency.

## What this fixes in our v11 approach
- **Textures**: real Roblox artists use a curated library of clean white/grey alpha shapes (crescents, torn strips, 4-point stars, wisp rings, flipbook smoke) and colour them with Color; not grey procedural noise. Each layer has a distinct, readable silhouette.
- **Settings**: concrete starting values above (lifetime 0.3, Speed 0.001 perpendicular, RotSpeed 360-400 on highlights, Brightness 15-30 with LightEmission 0 for dark-but-bright layers, ZOffset steps of 0.02-0.1, CurveSize = 2/3 of the span, Segments 50, impact life 0.02-0.05).
- **Layer count**: 4-5 particle crescents + 10-15 beams + specks + stars + ground (4 kinds) + highlight + impact + debris = ~20+ distinct elements, each with one job, ordered by ZOffset.
- **Motion**: no per-frame code. Motion is RotSpeed on perpendicular particles, one tween on a parent attachment's CFrame, width tweens to 0, size/transparency curves, flipbooks, and attribute-driven mesh tweens.
- **Timing**: everything emits on one animation event at the first swing frame; slash appears full size instantly and lives 0.3 s.

## Uncertain / not read
- Exact Transparency/Size NumberSequence keypoints (only the VFX Forge preset curves and a few native editor glimpses were read; the slash fades are "hold then fade from ~0.5").
- Stylised smoke lifetime reads "0.7, 4" (may be cut off).
- The main hand-made beam texture id; widths of every beam; the exact emit counts of ground layers.
- Whether the particle slash stayed in the final: at 33:30 he set something to 0 and said it looked better without; at 46:27 he says he turned "the effects back on" (I: both kept).
- Sword wind "1.5" speed is probably TextureSpeed (I).
