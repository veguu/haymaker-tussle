# T17 - MoldySugar - 2025 Roblox VFX Scripting Tutorial in under 10 minutes (XXCGWREKpo0, 10:49)

Studied 2026-11-24 from the captions (the video's own subtitles, the narration is text) plus frames: 1 overview sheet (1 / 14 s), 3 code-crop grids (10 crops), 1 showcase sheet (1 / 3 s), 2 stills. The full code is on GitHub per the description; it was NOT downloaded (rule: video streams only) - code below is read from frames. Kept frames in `frames/`.
Labels: **S** stated in the captions, **O** observed, **I** inferred.

## What it builds
Not an effect: the scripting around one. A LocalScript that on key Q clones a ready-made effect model from ReplicatedStorage to a marker part, emits/enables its particles, plays a sound, spawns rock craters/debris from a Rock Module, shakes the camera with Camera Shaker, and flashes a ColorCorrectionEffect. Example effect: a sphere with emit + enabled particles (yellow sparks/fire) (S, O).

## Setup (S, O)
| Item | Where |
|---|---|
| Marker part "Main" (Transparency 0.7, Anchored, CanCollide off) | Workspace; effect spawns at its CFrame |
| `VFX` folder (effect models), `SFX` folder (sounds), `Modules` folder | ReplicatedStorage |
| `Fx` folder (or "trash") for clones | Workspace, keeps it uncluttered |
| `effectscript` LocalScript | StarterPlayer > StarterCharacterScripts |
| RockModuleServer | ServerScriptService |

## Code (O, read from frames)
```lua
local uis = game:GetService("UserInputService")
local rs = game:GetService("ReplicatedStorage")
local KEY = Enum.KeyCode.Q

local function enableParticles(youreffect, enabled)
    for _, Particle in pairs(youreffect:GetDescendants()) do
        if Particle:IsA("ParticleEmitter") then Particle.Enabled = enabled end
    end
end

local function emitParticles(youreffect)
    for _, Particles in pairs(youreffect:GetDescendants()) do
        if Particles:IsA("ParticleEmitter") then
            Particles:Emit(Particles:GetAttribute("EmitCount"))
        end
    end
end

local function ColorCorrectionEffect()
    local ColorCorrection = Instance.new('ColorCorrectionEffect')
    ColorCorrection.Contrast = 30
    ColorCorrection.Parent = game:GetService('Lighting')
    ColorCorrection.TintColor = Color3.new(128/255, 0, 128/255)
    task.delay(0.04, function()
        ColorCorrection.Saturation = -1
        ColorCorrection.Contrast = 3
        task.wait(0.02)
        ColorCorrection:Destroy()
    end)
end

local camera = workspace.CurrentCamera
local CameraShanker = require(rs.Modules.CameraShaker)
local camShake = CameraShanker.new(Enum.RenderPriority.Camera.Value, function(shakeCFrame)
    camera.CFrame = camera.CFrame * shakeCFrame
end)
camShake:Start()
local rockModule = require(rs.Modules.RockModule)

uis.InputBegan:Connect(function(input, v)
    if v then return end
    if input.KeyCode == KEY then
        local Sphere = rs.VFX.TutorialEffectEnabled:Clone()
        Sphere.CFrame = workspace.Main.CFrame
        Sphere.Size = Vector3.new(5, 5, 5)
        Sphere.Parent = workspace.Fx
        local SphereEmit = rs.VFX.TutorialEffectEmit:Clone()
        -- same CFrame / Size / Parent
        rs.SFX.VFXTutorialAudio:Play()
        rockModule.Crater(workspace.Main.CFrame, 5, 30, 60, true)
        rockModule.CraterRows(workspace.Main.CFrame, 15, 2, 5, 20, 40, true)
        rockModule.Explosion(workspace.Main.CFrame, 30, 1, 1.5, true)
        -- camShake:ShakeOnce(magnitude, roughness, fadeIn, fadeOut)  (values not read)
        emitParticles(SphereEmit)
        enableParticles(Sphere, true)
        task.wait(2)
        enableParticles(Sphere)   -- nil = off
    end
end)
```

## Techniques (S unless marked)
- **Clone, place, then emit**: "particles inside cloned objects still are free to be emitted or enabled"; clone from ReplicatedStorage, set CFrame, Size, Parent to a workspace folder.
- **EmitCount attribute loop**: the same `GetDescendants` + `Emit(GetAttribute("EmitCount"))` loop as T15; he calls it "one of the main staples in basically every game on roblox that has some nice vfx".
- **Enable/disable** for lingering parts; extend the same loop to Beams, Trails and PointLights by copying the IsA check.
- **Burst + linger**: emit one model (explosion) and enable another (lingering), then disable after `task.wait(2)` (S, O).
- **Rock Module** (toolbox "RockModule V10"): `Crater(cf, radius, minRocks, maxRocks, collide)`, `CraterRows(cf, ...)` (rows count and spacing), `Explosion(cf, amount, minSize, maxSize, collide)`. Edits he made: rock clean-up `task.wait` set to 1 s (rocks lingered too long); doubled velocity, spread and upward force in Explosion because it was "pretty weak".
- **Camera Shaker** module (toolbox 1461025953): `ShakeOnce(magnitude, roughness, fadeIn, fadeOut)`; he used "medium roughness but abrupt shake".
- **Screen flash instead of impact frames**: ColorCorrectionEffect with tint + Contrast 30, then Saturation -1 / Contrast 3 after 0.04 s, destroyed 0.02 s later (~0.06 s total). "I don't know how to make impact frames so this is the next best thing." Tweak saturation and contrast to fit the colour.
- **Sound**: one Sound in ReplicatedStorage.SFX, `:Play()` directly (no clone) for a simple effect.

## Gaps / caveats (I)
- Everything runs in one LocalScript on key press: no RemoteEvent, so other players do not see it; no Debris/clean-up of the cloned models in `workspace.Fx` (they accumulate); the sound played from ReplicatedStorage is not positional. He says he does not know TweenService well yet.
- Good for showcasing, not for a networked game; our game needs server-triggered events and client-side playback with clean-up.

## Showcase (O, 9:36-10:49)
Pink dome explosion with many floating magenta orbs; an ice/water floor-break with flying tiles; an orange fireball beam with ember specks. Built with the same clone/emit/enable + rock + shake + flash recipe.

## What this fixes in our v11 approach
- Motion and timing come from emitters, not per-frame code: the script only clones, places, emits by attribute, enables/disables with a delay, and adds screen-level extras (camera shake, colour-correction flash, rock debris).
- Effects live as prebuilt models in ReplicatedStorage with an `EmitCount` attribute on each emitter, so tuning happens in Studio, not code.
- A short camera shake is a cheap hit accent. The 0.06 s colour-correction flash is NOT for us: the owner's rule is that impact frames are pencil-drawn sequences and never a flash.

## Uncertain / not read
- ShakeOnce argument values; the CraterRows argument meaning beyond rows/spacing; the example effect's emitter settings.
