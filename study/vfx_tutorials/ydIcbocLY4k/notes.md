# T02 - X Shiro - Water Barrage timelapse (ydIcbocLY4k)

7:18 (title card: 35 minutes of work, so ~4.8x speed), 1920x1080 60 fps, silent. Studied 2026-11-24 (analyst B).
Passes: 5 contact sheets (1 / 5 s, keyframe decode so times are approximate); Properties title bar every 3 s (build order);
2 Properties tiles (20 panels); 1 server-code crop; texture-wall crop; 10 fps showcase sheet.
**O** = observed, **I** = inferred.

## Tools and workspace (O)
- No texture plugin: a **texture wall in the workspace**: rows of `ParticleImagePart` parts each holding a Decal (`Dec`), grouped in panels (white shapes; fire/red, water/blue, rings, coloured sets). He flies the camera to the wall to pick (0:40, 1:05, 4:40) and copies the id into the emitter.
- Properties panel docked top-left, Explorer right; an emit box in the viewport (`25` / `Emit`) and an "Edit Particle" button (I: a particle-editing plugin). Studio colour picker used often; Studio NumberSequence editor with envelope band visible (~2:15, ~2:35, not read).
- Text card at 0:05: "This video is not a tutorial ..." (paraphrase).

## Hierarchy (O)
`Projectile` (MeshPart, sphere) > Decal, `Trail` (Attachment0 Top, Attachment1 Bottom), Attachments `Main`, `Top`, `Bottom`, `Hit`.
- Main (looping while flying): Slashes, Core, Extrudes, Dust, Light, Rays, Smoke.
- Hit (burst, Enabled off, `EmitCount` attribute): Air, Burst, StripesV.1, Ripples, RoundBurst, Rays, Smoke (9 items selected at 2:00, 8 at 2:39).
- Server Script `WaterBarrage`, LocalScript `Fire`, RemoteEvent `Fire`, a `Shiro's - CodePreset` script (I: his code template), `WaterBarrage` model.

## Build order (O, title bar)
| Time | What |
|---|---|
| 0:10-0:20 | sphere MeshPart, Trail Top -> Bottom |
| 0:27-1:00 | Slashes, Core, Extrudes, Dust (projectile body) |
| 1:09-1:48 | Ripples, Light, Rays, Smoke |
| 2:00-2:45 | Hit group: Air, Dust, Burst, StripesV.1, Ripples, RoundBurst, Extrudes, 8-9 item group edits |
| 2:51-5:54 | scripts (Fire remote, WaterBarrage server script, CodePreset) with play tests |
| 4:48-6:24 | tweaks after play tests: Rays, Smoke (Rate 20 -> 200), Extrudes, Dust, Core size |
| 6:38-7:08 | showcase |

## Layers (O)
All: LightEmission 1, **LightInfluence 1** (except Burst 0), EmissionDirection Top.
| Layer | Group | Texture | Colour | Orient. | ZOff | Lifetime | Rate | Other |
|---|---|---|---|---|---|---|---|---|
| Trail | Projectile | ? | ? | - | - | 1 | - | TextureLength 1, TextureMode Stretch, MaxLength 0, MinLength 0.1, WidthScale 1, Transparency seq |
| Slashes | Main | 5726444189 | white | VelocityParallel | 1 | 0.5,0.75 | 15 | streaks along motion |
| Core | Main | 1084963972 | [0,110,255] | VelocityParallel | 1 | 0.5,0.75 | 15 | Size 0.5 typed late (6:12) |
| Extrudes | Main | 10981557186 | [0,110,255] | VelocityParallel -> **FacingCamera** | 1 | 0.75,1 | 15 -> 25 | Rot -180,180, RotSpeed -5,5, Speed 0.001, Spread 360 |
| Dust | Main | 10205180639 | white | FacingCamera | -2 | 1,2 | 25 | behind everything |
| Light | Main | 6673021984 | white -> [119,237,255] | FacingCamera | -1 | **3** | **1** | one big constant glow |
| Rays | Main / Hit | 1053548563 | [0,166,255] | FacingCamera | 0 | 0.25,0.75 | 50 | Squash seq |
| Smoke | Main / Hit | 8073306083 | ColorSequence | FacingCamera | -0.5 | 1.5,2.25 (Main) / 0.75,1.25 (Hit) | 20 -> **200** | |
| Air | Hit | 5726444189 (same as Slashes) | [88,205,255] | VelocityParallel | 1 | 0.3,0.45 | 15 | |
| Burst | Hit | 6082206725 | [0,221,255] | FacingCamera | -0.1 | **0.25** | - | Brightness 1, LightInfluence 0 |
| StripesV.1 | Hit | 5001001365 | ColorSequence | VelocityParallel | 0.1 | 0.2,0.75 | 21 | Squash seq |
| Ripples | Hit | 11300561464 | ? | FacingCamera | 1 | 0.75,1 | 25 | Rot -180,180, RotSpeed -5,5 |
| RoundBurst | Hit | 7265758461 | [0,221,255] | FacingCamera | -0.1 | **0.25** | 1 | |

Colour palette (O): [0,110,255] deep blue body, [0,166,255] rays, [0,221,255] bursts, [88,205,255] air, [119,237,255] light, white streaks/dust: 5 blues from deep to near-white across layers.

## Textures (O)
From his own in-world decal wall; picked by eye. The wall holds white shapes and some pre-coloured textures; on this effect colour comes from Color with LightEmission 1 + LightInfluence 1. Re-uses one texture in two layers (5726444189 for Slashes and Air; Rays and Smoke duplicated into Hit).

## Motion and timing
- Projectile body = continuous emitters on a moving attachment (Rate 15-50, Lifetime 0.25-2.25) + a Trail between Top and Bottom attachments: the trail and the slower-dying smoke/dust draw the curved path (O, showcase).
- Hit = burst emitters with Lifetime 0.25 (Burst, RoundBurst) and 0.75-1.25 (Ripples, Smoke) (O).
- Showcase (10 fps, O): orbs appear around the player one by one (~0.1 s apart), arc out on random curves leaving cyan/white trails, burst into a cyan glow; smoke and specks linger ~1.5 s.

## Scripting (O, server Script `WaterBarrage`, read at 5:52)
```lua
Fire.OnServerEvent:Connect(function(plr, Mouse)
  local HRP = plr.Character.HumanoidRootPart
  local CloneProjectile = BarrageProjectile:Clone()
  CloneProjectile.Parent = game.Workspace
  CloneProjectile.Position = HRP.CFrame * CFrame.new(math.random(-5,5), math.random(-1,4), math.random(-5,5)).Position
  game.Debris:AddItem(CloneProjectile, 4)
  local function CubicCurve(a, b, t) return a + (b - a) * t end        -- lerp
  local Start = CloneProjectile.Position
  local Spot1 = (Start + Mouse.Position) / 2 + Vector3.new(math.random(-90,90), math.random(5,15), math.random(-50,50))
  local Spot2 = (Start + Mouse.Position) / 2 + Vector3.new(math.random(-75,75), math.random(25,50), math.random(-75,75))
  local Spot3 = (Start + Mouse.Position) / 2 + Vector3.new(math.random(-5,5), math.random(5,15), math.random(-50,50))
  local End = Mouse.Position
  task.wait(0.75)
  for i = 0, 1, 0.03 do      -- de Casteljau, 4th-order Bezier through 3 random control points
    ... A2 = CubicCurve(A1, B1, i); B2 = CubicCurve(B1, C1, i)
    CloneProjectile.Position = Path   -- (I: lerp of A2, B2)
    task.wait()
  end
  for _, Particles in pairs(CloneProjectile.Hit:GetDescendants()) do
    if Particles:IsA("ParticleEmitter") then Particles:Emit(Particles:GetAttribute("EmitCount")) end
  end
  for _, Particles in pairs(CloneProjectile:GetDescendants()) do
    if Particles:IsA("ParticleEmitter") then Particles.Enabled = false end
  end
  TS:Create(CloneProjectile, TweenInfo.new(0.15, Linear, InOut), {Size = ...}) ; -- and Transparency, 0.15 s
end)
```
- Emit counts live in an **`EmitCount` attribute** on each Hit emitter (O); looping emitters are switched off, not destroyed, so their live particles finish (O code, I intent); Debris removes everything after 4 s (O).
- Movement is stepped from the server per frame (~34 steps) (O). (I: fine for a showcase; a real game would move it on the client.)

## Iteration (O)
Extrudes VelocityParallel -> FacingCamera and Rate 15 -> 25; Light colour white -> pale cyan; Smoke Rate 20 -> 200 after play tests; Core Size retyped late; Rays and Smoke duplicated from the body into the Hit group.

## Not read / uncertain
Size/Transparency/Squash keypoints (NumberSequence editor visible but not captured), Trail colour/width, the LocalScript `Fire` and CodePreset contents, EmitCount values, Light/Air sizes.
