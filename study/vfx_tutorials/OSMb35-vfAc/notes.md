# T01 - Zonito - Astral Sword (open source + timelapse) (OSMb35-vfAc)

15:59, 1920x1080 60 fps, silent timelapse with chapter cards. Studied 2026-11-24 (analyst B).
Passes: 5 contact sheets (1 / 10 s); Properties title bar every 4 s for 0:00-12:35 (build order); 3 Properties tiles (30 panels);
3 Explorer crops; 1 fps scan of the scripting part + 4 full-res code crops; 2 fps and 12 fps sheets of the showcase.
**O** = observed, **I** = inferred.

## Tools (O)
Same toolset as T07: **Texture Library** plugin (Artists, Beams/Trails > Beams, Flipbooks, Statics > StaticEffects / StaticCircles / StaticImpact / StaticStars ...; Insert / Replace; shows Texture ID), curve plugin (Points 12, Min/Max/Env) with Size / Squash / Transparency, Sequence Copier, emit settings panel. Inserting from the library names the emitter after the texture (Star102, Spec19, Flare240New, Impact37 ...). He **auditions textures with Replace**: the same layer is renamed through many textures (title bar O):
- Core flare: Flare174New -> Flare180New -> Flare16New -> Flare240New.
- Sword beam: Beam -> Beam11 -> Beam109 -> Beam121 -> Beam127 -> Beam81 -> BeamChromatic Thick -> BeamGlowing Magic.
- Target circle: Acidic Circle, Inward Ripple Circle, Circle79, Cross, Circle48, Four Sided Target, Simple Jagged Circle, Smooth Circle, Circle18, Circle47, Circle53, Cross Target, Focus Circle 9, Prism Circle, Inner glow circle 14, Looped Ripple, Noisy Ripple Overlay 2.
- Impact flash: Impact8, White Outline Version, Impact220, Impact13, Impact37, Impact40.

## Hierarchy (O, Explorer crops 4:28 / 7:32 / 12:25 and the code view)
- `Sword` (Model: MeshPart Sword, Part Blade, Part Handle, Weld) with folder `Beams` (Beam121, Beam127 x2, BeamChromatic Thick / BeamGlowing Magic), Attachments `Core` (hilt) and `Tip`.
  - Core: Flare16New, Flare240New, Star102 x2, Spec19. Tip: Star102 x2.
  - Blade (part volume): Constellation Spec 2 x2, Energy Bezier Spec, Fireflies 2, Spec25 x2, Grey Galaxy Smoke, Star102 x2. Handle: Fancy Dissapearing Smoke.
- `TargetCircle` (Part) > Attachment `Circle` (circle layers + PointLight), Attachment `Impact` (impact layers), Fancy Dissapearing Smoke.
  - Impact (O, final list): Constellation Spec 2 x2, Fancy Dissapearing Smoke x4, Ground15, Impact156, Impact346, Impact37 x3, Impact432 x2, Noisy Fading Crescent x2, Rainbow5, Rainbow6, Spec19 x2, Spec25 x2, Spec27 x2, Star102 x4 (+ more Spec25 below) = ~30 emitters, most textures used twice.
- Runtime: `ReplicatedStorage...VFX` folder holds Sword and TargetCircle; ServerModules/SwordRain; client module with `Packets.SwordRain.listen` (O in code view).

## Build order (O)
| Time | Part | What |
|---|---|---|
| 0:00-1:20 | Sword aura, Core | Star102 glint, Spec19 glow, flares |
| 1:24-2:10 | Sword aura, Beams | beam Core->Tip, texture audition, then 2nd beam (BeamGlowing Magic) |
| 2:12-4:30 | Sword aura, Blade/Handle | specks on the blade, smoke on handle/blade, Energy Bezier Spec, Fireflies |
| 4:35-7:28 | Target circle | 3D Orb Overlay Downward, ~17 circle textures auditioned, 5-item group edits, PointLight |
| 7:30-12:30 | Impact | flash (Impact8/37), specks, smoke, crescents, Ground15 dark ground, Flare295New, Rainbow5/6, Impact156/432 |
| 12:37-14:50 | Scripting | client module, CameraShake presets, play tests between edits |
| 15:25 | Showcase | |

## Property values (O unless marked)
Colour on every layer read: **[92, 127, 255]** (Color3 single value, not a gradient). LightInfluence 0 everywhere.

### Sword aura (looping: Enabled on, Rate based)
| Layer | Parent | Texture | Orient. | Bright. | LE | Size | ZOff | Lifetime | Rate | Other |
|---|---|---|---|---|---|---|---|---|---|---|
| Star102 | Core | 17391818367 | ? | ? | ? | 0.6 | 3 | **0.05** | 60 | Squash -0.3, Rotation 45, Speed 0, Spread 0 (a steady glint re-spawned every frame) |
| Spec19 | Core | 1?79789169 | FacingCamera | 0.5 | 0 | 5 | 2.8 | 0.1 | ? | soft glow |
| Flare180New | Core | 15501860320 | FacingCamera | ? | ? | seq | 2.8 | 0.4,0.5 | 25 | Rotation -360,360, Speed 0 |
| BeamChromatic Thick | Beams | 108170985018134 | Beam | 3 then **0.2** | 1 | - | 0.4 | - | - | TextureLength 5, TextureMode Static, **TextureSpeed 0.3**, Transparency seq, Att0 Core -> Att1 Tip, CurveSize0 0 |
| BeamGlowing Magic | Beams | 6091474388 | Beam | 0.5 | 0 | - | 0.4 | - | - | TextureLength 5, Static, TextureSpeed 0.3 |
| Constellation Spec 2 | Blade | 80103775847743 | FacingCamera | 6 | 0 | seq | 1 | 0.4,0.8 | 60 | EmissionDirection Front |
| Fancy Dissapearing Smoke | Handle | 11822996479 | **VelocityParallel** | 1.6 | 0 | 0.2 | 0.6 | 0.4,0.75 | 20 | Squash 1 (stretched streak smoke) |
| Grey Galaxy Smoke | Blade | 14919880888 | FacingCamera | 3 | 0 | seq | 0 | 0.2,0.4 | 35 | Front |
| Energy Bezier Spec | Blade | ? | ? | ? | ? | ? | ? | 0.3,0.5 | 35 | Rot -360,360, **RotSpeed -60,60**, Speed 0,10, Spread 0, **Grid8x8, Framerate 25, OneShot**, Drag 2, **LockedToPart on** |
| Fireflies 2 | Blade | 87790026409442 | FacingCamera | 6 | 0.1 | seq | 0 | 0.3,0.5 | 35 | Front, Transparency 0 |

### Target circle (looping, flat on the ground)
| Layer | Texture | Orient. | Bright. | LE | Size | ZOff | Lifetime | Rate | Other |
|---|---|---|---|---|---|---|---|---|---|
| 3D Orb Overlay Downward | 14039691837 | VelocityPerpendicular | 6 | 0 | 14 | 0 | 1,1.3 | 3 | |
| Simple Jagged Circle | 92606481798283 | VelocityPerpendicular | 0.1 | 0 | 14.6 | -0.05 | 1,1.3 | 3 | |
| Circle53 | 16878142704 | VelocityPerpendicular | ? then 6 | 0 | 9 | 0 | 1,1.3 then 0.2 | 3 then 30 | |
| Prism Circle | 136488378522949 | VelocityPerpendicular | 0.2 | 0 | 13 | -0.01 | 1,1.3 | 3 | |
| Inner glow circle 14 | 13378717718 | VelocityPerpendicular | 1 | 0 | 9.3 | -? | 0.2 | 30 | |
| Looped Ripple | 71725986475684 | VelocityPerpendicular | 3 | 0 | 9.3 | -0.04 | 0.2,0.4 | 30 | |
| Noisy Ripple Overlay 2 | 76204681346241 | ? | ? | ? | 9.3 | -0.04 | 0.2,0.4 | 30 | Rot -360,360, Speed 0.001, Spread 0 |
| PointLight | - | - | 3 | - | - | - | - | - | Color white, Range 15, Shadows off |
Two families: slow overlapping rings (Rate 3, Life 1-1.3, constant shapes) and fast flicker rings (Rate 30, Life 0.2-0.4, ripple textures). Speed 0.001 + VelocityPerpendicular = flat on the attachment's plane; tiny negative ZOffsets (-0.01 .. -0.05) order the flat layers.

### Impact (burst: Rate 0, emitted by script)
| Layer | Texture | Orient. | Bright. | LE | Size | ZOff | Lifetime | Other |
|---|---|---|---|---|---|---|---|---|
| Impact8 | 16880024457 | FacingCamera | 1 | 1 | 25 | 4 | 0.1,0.13 | flash |
| Impact37 (a) | 16892305780 | FacingCamera | 0.1 then **6** | 1 | seq | 3 then 6 | 0.06,0.1 then **0.06** then 0.05 | flash, iterated shorter and brighter |
| Impact37 (b) | 16892305780 | VelocityPerpendicular | 6 | 1 | seq | 0 | 0.05 | flat flash on ground |
| Spec19 | 16879789169 | FacingCamera | 4 | 0 | **45** | 5 | 1 | big soft glow |
| Spec27 x2 | ? | ? | ? | ? | ? | ? | ? | Rate 0, Rot -360,360, RotSpeed -80,80, Speed 35,65, Spread -67,67, Accel 0,-5,0, Drag 5 |
| Fancy Dissapearing Smoke | 11822996479 | FacingCamera | **0.15** | 0 | seq | 1 | 0.67,2.35 | dark lingering smoke |
| Ground15 | 91578195629955 | VelocityPerpendicular | **0.1** | 0 | 25 | -0.06 | 1 | dark ground mark |
| Flare295New | ? | ? | ? | ? | ? | 5 | 3.1 | Rot -360,360, Speed 0 |
| Rainbow5 | ? | ? | ? | ? | ? | ? | 1.5,3 | RotSpeed -5,5, Speed 0 |

## Motion and timing (O from the 12 fps showcase sheet; showcase is real time)
- t=0: sword appears 10 studs above the aim point, target circle fades in on the ground (1 frame at 12 fps).
- 0-0.6 s: sword spins (tween 0.3 s Circular, 180 deg) then plunges (0.4 s Back In); circle keeps looping.
- Impact frame: **one 12 fps frame (~0.06-0.1 s) of a huge white starburst** (Impact8/Impact37, Brightness 6, LifeTime 0.05-0.13).
- Next ~0.5 s: bright ground ring/crescent sweep, upward streaks, blue smoke burst.
- Next ~0.7 s: dark crater (Ground15 + dark smoke, Brightness 0.1-0.15) with white glints fading. Next cast reuses the same circle.
- Motion sources: beam TextureSpeed 0.3 (slow scroll), RotSpeed on specks, Speed+Drag+gentle gravity (Accel -5), flipbook 8x8 at 25 fps OneShot, LockedToPart on blade sparks, size sequences from the curve plugin, Lifetime as short as 0.05 for single-frame flashes, PointLight tweens.

## Scripting (O, code read at 13:40 and 14:48)
Client module, listening to a network packet; everything is pre-built and cloned:
```lua
Packets.SwordRain.listen(function(Data)
  local aimPosition = Data.AimPosition
  local spawnCFrame = CFrame.new(aimPosition) * spawnOffset          -- spawnOffset = CFrame.new(0, 10, 0)
  local Sword = VFX.Sword:Clone(); local TargetCircle = VFX.TargetCircle:Clone()
  Sword.CFrame = CFrame.lookAt(Sword.Position, aimPosition) * CFrame.Angles(math.rad(-90), 0, 0)
  TargetCircle.Position = aimPosition + Vector3.new(0, .1, 0)
  TargetCircle.Parent = workspace.Ignore
  TweenService:Create(TargetCircle.Circle.PointLight, TweenInfo.new(.25), {Brightness = 5}):Play()
  Sword.Parent = workspace.Ignore
  TweenService:Create(Sword, TweenInfo.new(.3, Enum.EasingStyle.Circular), {CFrame = Sword.CFrame * CFrame.Angles(0, math.rad(180), 0)}):Play()
  task.wait(.3)
  TweenService:Create(Sword, TweenInfo.new(.4, Enum.EasingStyle.Back, Enum.EasingDirection.In), {CFrame = Sword.CFrame * CFrame.new(0, 25, 0)}):Play()
  task.wait(.3)
  ZonitoVFX:CameraShake("SwordImpact", ...)
  TweenService:Create(TargetCircle.Circle.PointLight, TweenInfo.new(.85), {Brightness = 0, Range = 50}):Play()
  ZonitoVFX:ToggleAll(TargetCircle, false, false, false, true)   -- stop the looping circle
  ZonitoVFX:ToggleAll(Sword, false, false, false, true)          -- stop the aura
  ZonitoVFX:EmitAll(TargetCircle, true)                          -- burst every impact emitter
  for _, v in Sword.Beams:GetChildren() do                       -- (collapsed in the final view)
    -- v1: ZonitoVFX.CreateTween(v, {Time=.1; EasingStyle="Smooth"; EasingDirection="In";
    --      Reverses=false; DelayTime=0; RepeatCount=0; StepType="Heartbeat";
    --      Goal = {Transparency = NumberSequence.new(1)}}):Play()   -- tweening a Beam NumberSequence
  end
  Sword.Transparency = 1
  task.wait(5)
  Sword:Destroy(); TargetCircle:Destroy()
end)
```
Iteration in code (O): spin 359 deg -> 180 deg, drop `0.2 s Back Out (0,-10,0)` -> `0.4 s Back In (0,25,0)` with the sword pre-rotated -90 deg, PointLight flash tweens and CameraShake added, wait 1.5 -> 5 before Destroy.
Camera shake: Sleitnick CameraShaker presets module (O): `Sword = CameraShakeInstance.new(.9, 13, 0, .55)` (magnitude, roughness, fadeIn, fadeOut), PositionInfluence 0, RotationInfluence (5, .1, .1); other presets FireUppercut (1, 13, 0, .55), CartoonPuff (1.4, 13, 0, .55), EnergyMissileImpact (.55, 15, 0, .3) with PositionInfluence .1.
Helper API (O names, I behaviour): `ZonitoVFX:ToggleAll(model, ...)` enables/disables all emitters/beams in a model, `ZonitoVFX:EmitAll(model, bool)` emits every emitter (I: by its EmitCount attribute), `ZonitoVFX.CreateTween` tweens NumberSequence properties.

## Iteration (O)
- BeamChromatic Thick Brightness 3 -> 0.2 (beam toned down so the particles read).
- Impact37 Brightness 0.1 -> 6, ZOffset 3 -> 6, Lifetime 0.06-0.1 -> 0.06 -> 0.05 (flash made shorter, brighter, in front).
- Circle53 Brightness raised to 6, Lifetime 1-1.3 -> 0.2 with Rate 30 (turned from a slow ring into a flicker ring).
- Many texture swaps per layer via Replace (lists above).

## Not read / uncertain
Size and Transparency keypoints (sequences not opened), Spec27/Energy Bezier textures, Flare295New and Rainbow values beyond lifetime, the EmitCount per impact emitter, the inside of ZonitoVFX.
