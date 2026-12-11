--!nocheck
-- fist_fire_board - builds the Studio board for Flashover's burning fist (design/kits/plans_v2/flashover_fist_fire_plan.md,
-- section 9 step 3): nine stands, one burning at a time with the camera on it, each a plain R6 dummy with its right fist
-- raised so the flame's size is judged against a real hand.
--
--   A  today's fire, the control (FlashoverFx before 2026-12-11: flames(2, 60) loose + flames(1.1, 40) tied to the hand)
--   B  the new four-layer fire, body on the artist's Fire9 (Fx/Pack/FirePillar.rbxm)
--   C  the same, body on "Upwards flame pillar" (same file)
--   D  the same, body on FlameTongue (the owner's library)
--   E  the same, body on flame_solid_white_8x8_58f (the owner's folder; not in the library yet)
--   F  the same, body on today's "constant flame": does the construction alone fix the blob?
--   G  the picked body with warp 2, H the same with warp 3, I the same with alpha erosion (Studio beta, set at run time)
--
-- Run: lune run lune/fist_fire_board [-- <B|C|D|E|F> [<stands>]]   the letter is the body G, H and I use (default B,
-- Fire9); <stands> is which stands the runner burns, in order (default ABCDEFGHI; "AB" for a fix check)
-- Then: lune run lune/curve_check -- study/vfx_places/fist_fire/fist_fire.rbxl   (must say 0 bad)
-- How to film it: study/vfx_places/fist_fire/CAPTURE.md.
--
-- The board can't require the game's modules, so each emitter below copies what FlashoverFx builds through
-- M1Fx.emitter (unit 1, hot 1): M1Fx's defaults are LightInfluence 0, EmissionDirection Top, a OneShot flipbook on the
-- library grid, and Transparency { 0 0, 0.7 0, 1 1 } unless a layer gives its own. If FlashoverFx's fist numbers change,
-- change them here too. Lune does not know the beta properties (WarpEnabled, BaseWarpStrength, AlphaErosion...): the
-- runner Script sets them when the place runs, and every emitter's TimeScale (0.1: filmed slowed ten times, re-timed).
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance
local Vector3, Vector2, CFrame, Color3 =
	roblox.Vector3, roblox.Vector2, roblox.CFrame, roblox.Color3
local NumberSequence, NumberSequenceKeypoint = roblox.NumberSequence, roblox.NumberSequenceKeypoint
local NumberRange, ColorSequence, ColorSequenceKeypoint =
	roblox.NumberRange, roblox.ColorSequence, roblox.ColorSequenceKeypoint
local Enum = roblox.Enum

local DIR = "study/vfx_places/fist_fire"
local OUT = DIR .. "/fist_fire.rbxl"
local PICK = process.args[1] or "B"
local FILM = process.args[2] or "ABCDEFGHI" -- the stands the runner burns, in order (e.g. AB for a fix check)

-- FlashoverFx's colours: HOT, ORANGE and RED are today's fire; LIGHT, MID and DEEP are the Inferno palette's.
local HOT = Color3.fromRGB(255, 236, 170)
local ORANGE = Color3.fromRGB(255, 130, 36)
local RED = Color3.fromRGB(190, 34, 10)
local LIGHT = Color3.fromRGB(255, 140, 40)
local MID = Color3.fromRGB(235, 60, 30)
local DEEP = Color3.fromRGB(110, 25, 12)

local function seq(list)
	local keys = {}
	for _, k in list do
		table.insert(keys, NumberSequenceKeypoint.new(k[1], k[2], k[3] or 0))
	end
	return NumberSequence.new(keys)
end

local function ramp(list)
	local keys = {}
	for _, k in list do
		table.insert(keys, ColorSequenceKeypoint.new(k[1], k[2]))
	end
	return ColorSequence.new(keys)
end

local GRID = {
	[4] = Enum.ParticleFlipbookLayout.Grid4x4,
	[8] = Enum.ParticleFlipbookLayout.Grid8x8,
}

-- One emitter, as M1Fx.emitter + FlashoverFx's fire() build it.
local function emitter(s)
	local e = Instance.new("ParticleEmitter")
	e.Name = s.name
	e.Texture = "rbxassetid://" .. s.tex
	e.FlipbookLayout = GRID[s.grid]
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.Size = seq(s.size)
	if s.squash then
		e.Squash = seq(s.squash)
	end
	e.Lifetime = NumberRange.new(s.life[1], s.life[2])
	e.Transparency = seq(s.transp or { { 0, 0 }, { 0.7, 0 }, { 1, 1 } })
	e.Color = ramp(s.colour)
	e.Brightness = s.bright
	e.LightEmission = s.emit
	e.LightInfluence = 0
	e.ZOffset = s.z or 0
	e.Orientation = if s.upright
		then Enum.ParticleOrientation.FacingCameraWorldUp
		else Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = Enum.NormalId.Top
	e.Speed = NumberRange.new(s.speed[1], s.speed[2])
	e.Drag = s.drag or 0
	e.Acceleration = s.accel or Vector3.new(0, 0, 0)
	e.SpreadAngle = Vector2.new(s.spread, s.spread)
	e.Rotation = NumberRange.new(s.rot[1], s.rot[2])
	e.Rate = s.rate
	e.LockedToPart = s.locked == true
	e.Enabled = false
	return e
end

-- Today's fire: FlashoverFx flames(size, rate, locked) as it was until 2026-12-11.
local function oldFlames(name, size, rate, locked)
	return emitter({
		name = name,
		tex = 12360893247, -- Lib.VsFlamePuffs, "constant flame"
		grid = 4,
		size = { { 0, size * 0.5 }, { 0.3, size }, { 1, size * 0.3 } },
		life = { 0.22, 0.34 },
		colour = { { 0, HOT }, { 0.5, ORANGE }, { 1, RED } },
		bright = 2.4,
		emit = 0.6,
		speed = { 2, 4 },
		accel = Vector3.new(0, 14, 0),
		spread = 25,
		rot = { -30, 30 },
		rate = rate,
		locked = locked,
	})
end

-- The body's picture candidates. `transp` and `rot` differ only where the texture needs it (noted on each).
local BODIES = {
	B = { tex = 16845480590, grid = 4, label = "Fire9 (FirePillar)" },
	-- The artist plays this one VelocityParallel at Rotation 90, so it is probably drawn lying along the image's width:
	-- turned 90 here so it stands up. If it stands upside down on the board, the turn is -90.
	C = {
		tex = 70418763522849,
		grid = 4,
		label = "Upwards flame pillar (FirePillar)",
		rot = { 82, 98 },
	},
	-- 11 drawn frames in a 16-cell grid: faded out before the empty cells (by 68 per cent of its life). If D is picked,
	-- FlashoverFx's body needs this fade too.
	D = {
		tex = 139800898359414,
		grid = 4,
		label = "FlameTongue",
		transp = { { 0, 0 }, { 0.45, 0 }, { 0.68, 1 }, { 1, 1 } },
	},
	-- 58 drawn frames in an 8 x 8 grid: faded out by 90 per cent of its life. Needs a library entry if picked.
	E = {
		tex = 100315788307211,
		grid = 8,
		label = "flame_solid_white_8x8_58f",
		transp = { { 0, 0 }, { 0.55, 0 }, { 0.9, 1 }, { 1, 1 } },
	},
	F = { tex = 12360893247, grid = 4, label = "constant flame (today's texture)" },
}
assert(BODIES[PICK], "the body for G, H and I must be one of B, C, D, E, F; got " .. tostring(PICK))

-- The new fire's four layers, as FlashoverFx's fistRoot / fistBody / fistTongues / fistScraps.
local function newFire(body)
	-- fix 1 (2026-12-11): the root on FIST_BODY_TEX (Fire9), smaller, less glow, gold only at birth; the body bigger,
	-- faster, out fast and settling (drag 3), less glow (0.12), full by a fifth of its life; tongues red-orange; scraps
	-- bigger quads (the embers are specks inside their cells) with little glow, so they read red on the sky. The lean
	-- (Rotation and the pull turned onto the lean line) is set by the runner, as FlashoverFx's place() does.
	local root = emitter({
		name = "fistRoot",
		tex = 16845480590, -- FIST_BODY_TEX, Lib.PackFire9
		grid = 4,
		size = { { 0, 0.35 }, { 0.35, 0.6 }, { 1, 0.4 } },
		life = { 0.2, 0.28 },
		colour = { { 0, HOT }, { 0.15, HOT }, { 0.5, LIGHT }, { 1, LIGHT } },
		bright = 1,
		emit = 0.2,
		speed = { 0.5, 1 },
		accel = Vector3.new(0, 2, 0),
		spread = 15,
		rot = { -15, 15 },
		rate = 14,
		locked = true,
		z = 0.2,
		upright = true,
	})
	local flame = emitter({
		name = "fistBody",
		tex = body.tex,
		grid = body.grid,
		size = { { 0, 0.35 }, { 0.2, 1.8 }, { 0.7, 1.9 }, { 1, 1.3 } },
		squash = { { 0, 0 }, { 0.35, 0.3 }, { 1, 0.6 } },
		life = { 0.45, 0.6 },
		transp = body.transp or { { 0, 0 }, { 0.55, 0 }, { 1, 1 } },
		colour = { { 0, HOT }, { 0.06, HOT }, { 0.18, LIGHT }, { 0.6, MID }, { 1, DEEP } },
		bright = 1,
		emit = 0.12,
		speed = { 3.2, 5 },
		accel = Vector3.new(0, 5, 0), -- BODY_PULL, turned onto the lean by the runner
		drag = 3,
		spread = 12,
		rot = body.rot or { -8, 8 },
		rate = 13,
		upright = true,
	})
	local tongues = emitter({
		name = "fistTongues",
		tex = 139800898359414, -- Lib.FlameTongue
		grid = 4,
		size = { { 0, 0.7 }, { 1, 1 } },
		life = { 0.35, 0.45 },
		transp = { { 0, 0 }, { 0.4, 0 }, { 0.65, 1 }, { 1, 1 } },
		colour = { { 0, LIGHT }, { 0.6, MID }, { 1, MID } },
		bright = 1,
		emit = 0.3,
		speed = { 3, 5 },
		accel = Vector3.new(0, 6, 0), -- TONGUE_PULL, turned onto the lean by the runner
		spread = 15,
		rot = { -12, 12 },
		rate = 5,
		upright = true,
		z = 0.1,
	})
	local scraps = emitter({
		name = "fistScraps",
		tex = 80656721027970, -- Lib.GlowingEmbers
		grid = 4,
		size = { { 0, 1.3, 0.2 }, { 1, 0.9, 0.15 } },
		life = { 0.22, 0.36 },
		transp = { { 0, 0 }, { 0.6, 0 }, { 1, 1 } },
		colour = { { 0, MID }, { 0.5, MID }, { 1, DEEP } },
		bright = 1.5,
		emit = 0.15,
		speed = { 4, 7 },
		spread = 20,
		rot = { 0, 360 },
		rate = 10,
		z = 0.3,
	})
	return root, flame, tongues, scraps
end

local game = Instance.new("DataModel")
local workspace = game:GetService("Workspace")
workspace.StreamingEnabled = false
workspace:SetAttribute("Order", FILM)
local lighting = game:GetService("Lighting")
lighting.ClockTime = 14 -- a bright day, as the arena

local floor = Instance.new("Part")
floor.Name = "Floor"
floor.Anchored = true
floor.Size = Vector3.new(260, 1, 80)
floor.CFrame = CFrame.new(0, -0.5, 0)
floor.Color = Color3.fromRGB(196, 190, 176) -- pale, the hard background for fire
floor.Parent = workspace

local spawn = Instance.new("SpawnLocation")
spawn.Anchored = true
spawn.Size = Vector3.new(4, 1, 4)
spawn.CFrame = CFrame.new(0, 0.5, 34)
spawn.Parent = workspace

local board = Instance.new("Folder")
board.Name = "FistFireBoard"
board.Parent = workspace

local function block(name, size, cframe, colour, into)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.Size = size
	part.CFrame = cframe
	part.Color = colour
	part.Parent = into
	return part
end

local SKIN = Color3.fromRGB(234, 184, 146)
local SHIRT = Color3.fromRGB(60, 62, 70)

-- One stand: an R6 dummy, right fist raised out to the side 30 degrees above level, and the fire's three attachments.
local function stand(letter, x, label)
	local model = Instance.new("Model")
	model.Name = letter
	model:SetAttribute("Label", label)
	model.Parent = board
	block("Torso", Vector3.new(2, 2, 1), CFrame.new(x, 3, 0), SHIRT, model)
	block("Head", Vector3.new(2, 1, 1), CFrame.new(x, 4.5, 0), SKIN, model)
	block("Left Arm", Vector3.new(1, 2, 1), CFrame.new(x - 1.5, 3, 0), SKIN, model)
	block("Left Leg", Vector3.new(1, 2, 1), CFrame.new(x - 0.5, 1, 0), SHIRT, model)
	block("Right Leg", Vector3.new(1, 2, 1), CFrame.new(x + 0.5, 1, 0), SHIRT, model)
	-- shoulder at the torso's top right; the arm's up axis points from the hand back to the shoulder
	local out = Vector3.new(math.cos(math.rad(30)), math.sin(math.rad(30)), 0)
	local shoulder = Vector3.new(x + 1.5, 3.9, 0)
	local centre = shoulder + out * 1
	local arm = block(
		"Right Arm",
		Vector3.new(1, 2, 1),
		CFrame.new(centre.X, centre.Y, centre.Z) * CFrame.Angles(0, 0, math.rad(120)),
		SKIN,
		model
	)
	local fist = Instance.new("Attachment")
	fist.Name = "HT_FlashoverFist"
	fist.CFrame = CFrame.new(0, -0.9, 0)
	fist.Parent = arm
	for _, name in { "HT_FlashoverFlame", "HT_FlashoverCrown" } do
		local a = Instance.new("Attachment")
		a.Name = name
		a.Parent = arm -- placed by the runner, with FlashoverFx's own sum
	end
	return arm
end

local ORDER = { "A", "B", "C", "D", "E", "F", "G", "H", "I" }
local GAP = 24
for i, letter in ORDER do
	local x = (i - 5) * GAP
	local body = BODIES[letter] or BODIES[PICK]
	local label = if letter == "A"
		then "A: today's fire (control)"
		elseif letter == "G" then "G: " .. body.label .. " + warp 2"
		elseif letter == "H" then "H: " .. body.label .. " + warp 3"
		elseif letter == "I" then "I: " .. body.label .. " + erosion"
		else letter .. ": " .. body.label
	local arm = stand(letter, x, label)
	local fist = arm:FindFirstChild("HT_FlashoverFist")
	if letter == "A" then
		oldFlames("flames", 2, 60, false).Parent = fist
		oldFlames("flamesLocked", 1.1, 40, true).Parent = fist
	else
		local root, flame, tongues, scraps = newFire(body)
		root.Parent = fist
		flame.Parent = arm:FindFirstChild("HT_FlashoverFlame")
		tongues.Parent = arm:FindFirstChild("HT_FlashoverCrown")
		scraps.Parent = arm:FindFirstChild("HT_FlashoverCrown")
	end
end

local runner = Instance.new("Script")
runner.Name = "FistFireRunner"
runner.Source = [=[
-- Places each stand's flame and crown with FlashoverFx's own sum, sets the beta extras (Studio only: File > Beta
-- Features > Particle Emitter Detail & Warp Effects), slows every emitter ten times, then burns one stand at a time.
local board = workspace:WaitForChild("FistFireBoard")
local UP = Vector3.yAxis
local LEAN, LIFT, CROWN = 25, 0.25, 1.6 -- FlashoverFx FIST_LEAN, FIST_LIFT, FIST_CROWN
local BODY_PULL, TONGUE_PULL, SEED = 5, 6, 2 -- FlashoverFx BODY_PULL, TONGUE_PULL, BODY_SEED

-- FlashoverFx's lean: the on-screen angle of `up` (anticlockwise from screen-right) for the board camera (the
-- FistFireCamera LocalScript's own sum), minus 90, added to each upright layer's Rotation.
local function leanOnScreen(fistAt, up)
	local cam = CFrame.lookAt(fistAt + Vector3.new(-0.6, 0.9, 9), fistAt + Vector3.new(-0.6, 1.1, 0))
	return math.deg(math.atan2(up:Dot(cam.UpVector), up:Dot(cam.RightVector))) - 90
end
local CATCH = 0.12 -- FlashoverFx FIST_CATCH: tongues and scraps start this long after the rest (game seconds)
local SLOW = 0.1 -- every emitter's TimeScale
local BURN = 8 -- wall seconds each stand burns with the camera on it

local function frame(position, up, look)
	local u = up.Unit
	local l = look - u * look:Dot(u)
	if l.Magnitude < 1e-4 then
		l = if math.abs(u.Y) < 0.9 then Vector3.yAxis - u * u.Y else Vector3.zAxis - u * u.Z
	end
	l = l.Unit
	return CFrame.fromMatrix(position, l:Cross(u), u, -l)
end

local function try(e, name, value)
	local ok, err = pcall(function()
		e[name] = value
	end)
	print(("[fist_fire] %s %s.%s %s"):format(e:FindFirstAncestorOfClass("Model").Name, e.Name, name,
		if ok then "set" else "FAILED: " .. tostring(err)))
end

for _, model in board:GetChildren() do
	local arm = model["Right Arm"]
	local fist = arm.HT_FlashoverFist
	local away = -arm.CFrame.UpVector
	away = Vector3.new(away.X, 0, away.Z)
	local up = if away.Magnitude > 0.2 then (UP + away.Unit * math.tan(math.rad(LEAN))).Unit else UP
	local born = fist.WorldPosition + UP * LIFT
	arm.HT_FlashoverFlame.WorldCFrame = frame(born, up, arm.CFrame.LookVector)
	arm.HT_FlashoverCrown.WorldCFrame = frame(born + up * CROWN, up, arm.CFrame.LookVector)
	local lean = leanOnScreen(fist.WorldPosition, up)
	for _, e in model:GetDescendants() do
		if e:IsA("ParticleEmitter") then
			e.TimeScale = SLOW
			if e.Name == "fistRoot" or e.Name == "fistBody" or e.Name == "fistTongues" then
				e.Rotation = NumberRange.new(e.Rotation.Min + lean, e.Rotation.Max + lean)
			end
			if e.Name == "fistBody" then
				e.Acceleration = up * BODY_PULL
			elseif e.Name == "fistTongues" then
				e.Acceleration = up * TONGUE_PULL
			end
		end
	end
	print(("[fist_fire] %s lean on screen %.1f"):format(model.Name, lean))
end

-- The beta extras, each on its own stand (erosion ON TOP of the Transparency fade, ending at time 1).
local wear = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.5, 0),
	NumberSequenceKeypoint.new(1, 1),
})
local G, H, I = board.G, board.H, board.I
try(G["Right Arm"].HT_FlashoverFlame.fistBody, "WarpEnabled", true)
try(G["Right Arm"].HT_FlashoverFlame.fistBody, "BaseWarpStrength", NumberSequence.new(2))
try(H["Right Arm"].HT_FlashoverFlame.fistBody, "WarpEnabled", true)
try(H["Right Arm"].HT_FlashoverFlame.fistBody, "BaseWarpStrength", NumberSequence.new(3))
try(I["Right Arm"].HT_FlashoverFlame.fistBody, "AlphaErosion", wear)
try(I["Right Arm"].HT_FlashoverCrown.fistTongues, "AlphaErosion", wear)

-- the stands to film, in order: the builder's second argument (default all nine)
local ORDER = string.split(workspace:GetAttribute("Order") or "ABCDEFGHI", "")
local function burning(model, on)
	for _, e in model:GetDescendants() do
		if e:IsA("ParticleEmitter") and (not on or (e.Name ~= "fistTongues" and e.Name ~= "fistScraps")) then
			e.Enabled = on
		end
	end
end
workspace:SetAttribute("Focus", "A")
task.wait(1.5)
local i = 0
while true do
	i = i % #ORDER + 1
	local model = board[ORDER[i]]
	for _, other in board:GetChildren() do
		burning(other, false)
	end
	workspace:SetAttribute("Focus", model.Name)
	task.wait(0.5)
	print("[fist_fire] burning " .. model:GetAttribute("Label"))
	burning(model, true)
	local body = model:FindFirstChild("fistBody", true)
	if body then
		body:Emit(SEED) -- FlashoverFx's BODY_SEED: born small, they grow
	end
	task.delay(CATCH / SLOW, function()
		if workspace:GetAttribute("Focus") == model.Name then
			for _, e in model:GetDescendants() do
				if e:IsA("ParticleEmitter") and (e.Name == "fistTongues" or e.Name == "fistScraps") then
					e.Enabled = true
				end
			end
		end
	end)
	task.wait(BURN)
end
]=]
runner.Parent = game:GetService("ServerScriptService")

local cam = Instance.new("LocalScript")
cam.Name = "FistFireCamera"
cam.Source = [=[
-- One stand at a time, square on, a narrow 30-degree lens like the first shot of Flashover. Set every frame at Last,
-- because starting a capture resets the camera.
local RunService = game:GetService("RunService")
local board = workspace:WaitForChild("FistFireBoard")
local cam = workspace.CurrentCamera
RunService:BindToRenderStep("FistFireView", Enum.RenderPriority.Last.Value, function()
	local model = board:FindFirstChild(workspace:GetAttribute("Focus") or "A")
	local fist = model and model:FindFirstChild("Right Arm") and model["Right Arm"]:FindFirstChild("HT_FlashoverFist")
	if not fist then
		return
	end
	local at = fist.WorldPosition
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = 30
	cam.CFrame = CFrame.lookAt(at + Vector3.new(-0.6, 0.9, 9), at + Vector3.new(-0.6, 1.1, 0))
end)
]=]
local sps = Instance.new("StarterPlayerScripts")
sps.Parent = game:GetService("StarterPlayer")
cam.Parent = sps

fs.writeDir(DIR)
fs.writeFile(OUT, roblox.serializePlace(game))
print(("wrote %s (G, H and I burn body %s: %s)"):format(OUT, PICK, BODIES[PICK].label))
