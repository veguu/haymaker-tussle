# T03 - Zonito - Elemental Guns (d2oqPkNWOKA)

26:51, 1920x1080 60 fps, silent timelapse with chapters. Studied 2026-11-24 (analyst B), on a reduced budget:
Properties title bar every 5 s for 8:00-18:15 (0:00-8:00 tile made but not read); 2 Properties tiles (20 panels: ice/water impact + trails, fire impact);
1 sample frame (13:00); 1 code crop (22:37) after a 1/3 fps scan of 18:10-23:15; 2 fps showcase sheet. The 9 contact sheets were made but not read.
**O** = observed, **I** = inferred. Same toolset as T01 (Texture Library plugin, curve plugin, emit panel, Zonito helper module).

## Tools seen (O)
- Texture Library plugin with Flipbooks > Other / Wind / Smoke / Water, Beams/Trails, Statics; search box (searched "45" for Other45 snowflake flipbook).
- **Trail Preview: Enabled** (bottom-left) with settings Trail Prev. Speed 5, Trail Spin Radius 7: the plugin moves the selected projectile in a circle so trails and flight emitters can be judged in motion (the 13:00 frame shows the ice bullet circling, leaving a curved snow trail).
- Emit panel: Emit 1, Delay 0, Duration 0.

## Hierarchy (O, 13:00 Explorer)
`IceBullet` (Part) > `Attachment` (flight: Fancy Dissapearing Smoke x2, Flare170New, Flare174New, Flare113New, Other45 x2, PointLight, Snowflake, Spec19, Spec25 x2) + `Impact` attachment (Impact221, Spec19 x2, Impact321, Other45) + Trail `BeamStretched Wave`. Guns `FireGun` / `IceGun` with `Core` (PointLight) and `Tip` attachments; `FireBullet` with Trail `BeamDrag Thick` / `BeamDrag again`.

## Build order (O, 8:00-18:15 titles)
| Time | What |
|---|---|
| 8:00-9:40 | water cannon shoot/projectile: RightUp Smoke, Fading Smoke Hole, Looping Orb, Spinning Shard 2, Watery Crescent, Smoother Fading Slash |
| 9:45-11:45 | ice bullet flight: Star102, Other45 flipbook, PointLight, Snowflake, Spec19, Flare170/174/213New, Fancy Dissapearing Smoke, Spec25 |
| 11:50-12:10 | trails auditioned: Trail, BeamDrag Thick, BeamCorners, BeamStretched Wave |
| 12:15-14:55 | ice impact: Impact221, Spec19 (resized 25 -> 35 -> 31), Other45, Snowflake, Fireflies 2, Flare213New, Flare300New, Flare25New, Fancy Dissapearing Smoke, Fading Smoke Hole, Spec24 |
| 15:00-16:30 | fire bullet: Star102, Spec19, Beam127, Flare213New, BeamDrag Thick / again, BeamStretched Wave, Basic Flame Wisp |
| 16:35-18:15 | fire impact: Impact14, Impact221, Impact32, Impact17, Impact24, Impact412, Impact452, Basic Flame Wisp, Energy Bezier Spec, Fireflies 2, Fancy Dissapearing Smoke, Spec19, Spec25, Flare170New |

## Property values (O)
Ice colour **[49,128,255]**, fire colour **[255,92,43]** on every layer read; LightInfluence 0 everywhere.

| Layer | Effect | Texture | Orient. | Bright. | LE | Size | ZOff | Lifetime | Other |
|---|---|---|---|---|---|---|---|---|---|
| Trail BeamStretched Wave | ice flight | 14543379496 | FaceCamera on | 1 | 1 | - | - | 1.3 | TextureLength 1, **Stretch**, Transparency 0.5, MaxLength 0 |
| Trail BeamDrag Thick | fire flight | 5155825850 | FaceCamera on | 1 | 0.5 | - | - | 1.75 | TextureLength 1, Stretch, Transparency 0.5 |
| Spec19 | ice impact | 16879789169 | FacingCamera | 3 -> 4 | 1 | 25 -> 35 -> **31** | 4 | **0.04** | Rate 0, Rotation 0, Speed 0 (one-frame glow) |
| Snowflake | ice impact | 87559021239332 | FacingCamera | ? | 0 | seq | 1 | ? | Transparency seq |
| Fireflies 2 | ice impact | 87790026409442 | FacingCamera | ? | 1 | 5 | 2 | ? | |
| Flare25New | ice impact | 96748443160245 | FacingCamera | 3 | 1 | 9 | 1 | 1 | |
| Fancy Dissapearing Smoke | ice impact | 11822996479 | FacingCamera | ? | 1 | 3 then seq | 0 | 0.5,1.65 / 0.6,1.4 | |
| Spec19 | fire impact | 16879789169 | FacingCamera | 4 | 1 | 33 | 4 | 0.1 -> **0.04** | Rotation -360,360 |
| Impact17 / Impact24 | fire impact | ? | ? | ? | ? | ? | ? | ? | 2 copies each, Rate 0, Rot -360,360, Speed 0 |
| Impact452 | fire impact | 1021559161 | FacingCamera | ? | ? | seq | ? | ? | |
| Impact412 | fire impact | 10468554009 | FacingCamera | 2 | 0.5 | seq | 4.2 | 0.1 | |
| Basic Flame Wisp | fire impact | 16504098653 | FacingCamera | 3 -> 2 | 0.5 | seq | 2 -> 1 | 0.3,1 -> 0.3,1.2 | |
| Fireflies 2 | fire impact | 87790026409442 | ? | ? | ? | ? | ? | 0.3,1.65 | Speed 15,30, Spread 360, Rot -360,360, **Grid8x8 OneShot** |

## Motion and timing
- Flash = Spec19 soft glow at Size 31-35, Lifetime 0.04 (one frame) + Impact4xx starbursts Lifetime 0.1 at ZOffset ~4 (O).
- Each impact texture used in 2 copies (Impact17 x2, Impact24 x2) (O; I: two rotations of one burst for density).
- Wisps/smoke 0.3-1.65 s with flipbooks for the linger (O).
- Trails: Stretch mode, TextureLength 1, FaceCamera, Transparency 0.5, Lifetime 1.3-1.75 (O). Showcase: long fire and ice streak trails, impact bursts at the end of each shot (2 fps sheet, O).

## Scripting (O, code at 22:37)
```lua
local startTime = tick()
fireGun.Parent = workspace.Ignore; iceGun.Parent = workspace.Ignore
task.wait(1)
local fireBullet = VFX.FireBullet:Clone(); fireBullet.CFrame = fireGun.Tip.WorldCFrame; fireBullet.Parent = workspace.Ignore
-- same for iceBullet
ZonitoVFX:EmitAll(iceBullet, true); ZonitoVFX:EmitAll(fireBullet, true)     -- muzzle burst on the bullets
ZonitoVFX:EmitAll(fireGun, true);   ZonitoVFX:EmitAll(iceGun, true)        -- and on the guns
TweenService:Create(fireGun.Core.PointLight, TweenInfo.new(.4), {Brightness = 0, Range = 30}):Play()   -- muzzle light fade
TweenService:Create(fireGun, TweenInfo.new(.7, Enum.EasingStyle.Quart), {CFrame = (fireGun.CFrame * CFrame.new(0, -1, 3)) * CFrame.Angles(0, math.rad(-15), 0), Transparency = 1}):Play()  -- recoil + fade gun
ZonitoVFX:ToggleAll(fireGun, false, false, true, true)
Con1 = RunService.Heartbeat:Connect(function(deltaTime)
  if tick() - startTime >= Lifetime then
    ZonitoVFX:ToggleAll(fireBullet, false, false, false, true); ZonitoVFX:TaskDebris(fireBullet, 5)
    TweenService:Create(fireBullet.Attachment.PointLight, TweenInfo.new(.7), {Brightness = 0}):Play()
    Con1:Disconnect() return
  end
  local Cast = workspace:Shapecast(fireBullet, fireBullet.CFrame.LookVector * deltaTime * Bullet_Speed, Params)
  if Cast then
    ZonitoVFX:CameraShake("BulletImpact", fireBullet.Position, ...)
    ZonitoVFX:EmitAll(fireBullet.Impact, false)
    ZonitoVFX:ToggleAll(fireBullet, false, false, false, true)
    ZonitoVFX:TaskDebris(fireBullet, 5)
    TweenService:Create(fireBullet.Attachment.PointLight, TweenInfo.new(.4), {Brightness = 0, Range = 35}):Play()
    for _, v in fireBullet.Attachment:GetChildren() do if v:IsA("ParticleEmitter") then v:Clear() end end  -- wipe flight particles at impact
    Con1:Disconnect() return
  end
  fireBullet.CFrame = fireBullet.CFrame + fireBullet.CFrame.LookVector * deltaTime * Bullet_Speed
end)
-- Con2: same loop for the ice bullet
```
Key method points (O): bullets are cloned prebuilt models; movement is a client Heartbeat step with a Shapecast for hits; on hit: camera shake at the hit position, EmitAll on the `Impact` attachment, ToggleAll off, **`Clear()` the flight emitters** so the flight look vanishes instantly, PointLight flare then fade, TaskDebris 5 s. Muzzle: EmitAll on gun and bullet, PointLight fade 0.4 s, gun recoil + fade 0.7 s Quart.

## Iteration (O)
Spec19 Size 25 -> 35 -> 31 and Brightness 3 -> 4; fire Spec19 Lifetime 0.1 -> 0.04; Basic Flame Wisp Brightness 3 -> 2, ZOffset 2 -> 1, Lifetime 0.3-1 -> 0.3-1.2; trails auditioned (Trail, BeamDrag Thick, BeamCorners, BeamStretched Wave, BeamDrag again).

## Not read / uncertain
0:00-8:00 (fire rifle aura, water cannon) not studied; weapon spawning and ground effects chapters not studied; Size/Transparency keypoints; EmitCounts; Impact14/32/221 values.
