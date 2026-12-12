--!strict
-- FlashoverFx - the look and sound of the Inferno's ultimate (Core/UltimateFlashover, cue by cue). UltimateFx plays these
-- instead of Haymaker Rush's when the kit is the Inferno.
--
-- Kept simple on purpose. The owner on the first version (2026-12-02): "the sfx and the weird crack textures on the enemy
-- and player look weird". So: no cracks on anyone, and two sounds that matter, the punch and the boom.
--
-- THE BOOM (Benimaru's Crimson Moon, tTUEM9KdxfQ 5.5-8 s): for a quarter of a second, on the two fighters' screens only, a
-- white card stands behind the pair and another lies under them, and both bodies wear a solid black shell. Solid pieces,
-- not a drawing on the screen: the bodies stay the real ones, in their real poses.
--
-- Textures: Config/VfxLibrary only. Fire: an artist's originals (Fx/Pack). Rocks: the kits' Blender models (Fx/KitModels).

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local FxKit = require(script.Parent.FxKit)
local KitModels = require(script.Parent.KitModels)
local StepBurstFx = require(script.Parent.StepBurstFx)
local PackFx = require(script.Parent.Pack.PackFx)
local M1Fx = require(script.Parent.M1.M1Fx)
local Crater = require(script.Parent.Kits.Crater)
local Sets = require(script.Parent.Kits.KitM1Sets)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Ultimates = require(ReplicatedStorage.Shared.Core.Ultimates)
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local UP = Vector3.yAxis
local BLACK = Color3.new(0, 0, 0)
local HOT = Color3.fromRGB(255, 236, 170)
local ORANGE = Color3.fromRGB(255, 130, 36)
local RED = Color3.fromRGB(190, 34, 10)
local SOOT = Color3.fromRGB(46, 24, 20)
-- white without a glare: pure white neon bleeds over the black bodies (seen in Studio)
local PAPER = Color3.fromRGB(166, 168, 172)

local FlashoverFx = {}

type Tools = {
	sound: (role: string, ctx: any, state: any, options: any?) -> Sound?,
	foreground: (ctx: any, state: any, role: string, options: any?) -> (),
	drawn: (ctx: any, name: string) -> (),
}

local function partOf(model: Model, name: string): BasePart?
	local part = model:FindFirstChild(name)
	return if part and part:IsA("BasePart") then part else nil
end

local function tween(object: Instance, seconds: number, goal: { [string]: any })
	TweenService:Create(
		object,
		TweenInfo.new(seconds * FxKit.slowness(), Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		goal
	):Play()
end

local function folder(): Instance
	local fx = Workspace:FindFirstChild("HT_Fx")
	if not fx then
		fx = Instance.new("Folder")
		fx.Name = "HT_Fx"
		fx.Parent = Workspace
	end
	return fx :: Instance
end

-- A thin, weightless piece for show.
local function plain(name: string, size: Vector3, colour: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = colour
	part.Material = Enum.Material.Neon
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.Massless = true
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	return part
end

local function weld(part: BasePart, to: BasePart, offset: CFrame)
	part.Anchored = false
	part.CFrame = to.CFrame * offset
	local joint = Instance.new("Weld")
	joint.Part0, joint.Part1, joint.C0 = to, part, offset
	joint.Parent = part
end

-- A fire that keeps burning on `host` until it is switched off.
local function fire(host: Instance, layers: { [string]: any }): ParticleEmitter
	local e = M1Fx.emitter(layers :: any, (Sets :: any).Inferno.palette, 1, 1)
	e.LockedToPart = layers.locked == true
	e.Rate = layers.rate
	e.Enabled = true
	e.Parent = host
	return e
end

local function flames(size: number, rate: number, locked: boolean?): { [string]: any }
	return {
		name = "flames",
		tex = Lib.VsFlamePuffs,
		count = 1,
		size = { { 0, size * 0.5 }, { 0.3, size }, { 1, size * 0.3 } },
		life = { 0.22, 0.34 },
		over = { HOT, ORANGE, RED },
		bright = 2.4,
		emit = 0.6,
		speed = { 2, 4 },
		accel = Vector3.new(0, 14, 0),
		spread = { 25, 25 },
		rot = { -30, 30 },
		rate = rate,
		locked = locked,
	}
end

-- ---- THE BURNING FIST ----------------------------------------------------------------------------------------
-- The plan: design/kits/plans_v2/flashover_fist_fire_plan.md (agreed 2026-12-11). The old fist was two layers of round
-- puffs on one point, which always added up to a white ball ("they all kinda look like weird blobs"). Now one leaning
-- flame in four jobs that share one motion: a small hot ROOT tied to the knuckles, the BODY (few tall upright flames
-- that grow out of the fist and cool from gold to dark red, built like the artist's "Fire9" in Fx/Pack/FirePillar),
-- TONGUES that peel off the crown, and red SCRAPS that leave it. Inferno palette only; no white-blue flare (the owner
-- left that to Claude: the fist stays in the palette). Every number is a starting value, set by eye in Studio.

local FIST_LIGHT = Color3.fromRGB(255, 140, 40) -- the Inferno palette's light orange
local FIST_RED = Color3.fromRGB(235, 60, 30) -- its red
local FIST_DEEP = Color3.fromRGB(110, 25, 12) -- its deep red

-- The body's picture, the one open choice: the Studio board (lune/fist_fire_board.luau) films the candidates and this
-- line takes the pick. First choice: the artist's own flame, Fire9 (a library entry since 2026-12-11).
local FIST_BODY_TEX = Lib.PackFire9
-- Warp and alpha erosion are a Studio beta that published games ignore. OFF until the owner says so.
local FIST_BETA = false
local FIST_WARP = 2 -- BaseWarpStrength of the body when the beta is on (the board tries 2 and 3)

local FIST_CATCH = 0.12 -- s after the light before the crown starts to tear (the fist catches first)
local FIST_LEAN = 25 -- degrees off vertical, leaning away from the arm, like a carried torch
local FIST_LIFT = 0.25 -- studs above the knuckles where the body's flames are born
-- studs along the lean from there where the tongues and scraps are born: the body's flames rise along the same lean
-- line (fix 1, 2026-12-11), so this sits in the top third of the body, where its flames really are
local FIST_CROWN = 1.6
local ROOT_RATE = 14 -- the hot heart at the knuckles, a second
local BODY_RATE = 13 -- the body's flames a second while it burns
local BODY_SEED = 2 -- flames born at the light (born small, they grow: the fire catches at once without popping on)
local BODY_PULL = 5 -- the body's pull, along the lean (not world up, or the flames rise straight while the crown leans)
local TONGUE_PULL = 6 -- the tongues' pull, along the same lean
local BODY_DASH_RATE = 26 -- on the dash, so the flames left behind join into one streak (not a row of candles)
local BODY_LOW_RATE = 18 -- at the punch: the fist burns BIGGER so it shows over the target (owner 2026-12-11, "Burn bigger")
local BODY_LOW_SIZE = 1.3 -- the body's size then, as a share of its full size (was 0.7, a low lick the punch shot hid)
local TONGUE_RATE = 5 -- a tear about every 0.2 s; 3 if it reads too busy
local SCRAP_RATE = 10

local function keys(list: { { any } }): ColorSequence
	local out = {}
	for _, pair in list do
		table.insert(out, ColorSequenceKeypoint.new(pair[1], pair[2]))
	end
	return ColorSequence.new(out)
end

-- The body's size over its life, `share` times as big: starts small, full by a fifth of its life (so the fire reaches
-- full height by about 0.2 s), ends a little smaller. Fix 1: about a third bigger, the plan's 2.4 studs tall.
local function bodySize(share: number): { { number } }
	return {
		{ 0, 0.35 * share },
		{ 0.2, 1.8 * share },
		{ 0.7, 1.9 * share },
		{ 1, 1.3 * share },
	}
end

local function fistRoot(): { [string]: any }
	return {
		name = "fistRoot",
		-- fix 1: the body's own flame, not the round "constant flame" (a dozen of those overlapping read as a cream-white
		-- cotton puffball round the knuckles), smaller and with less glow, so it is a small gold root under the body
		tex = FIST_BODY_TEX,
		count = 1,
		size = { { 0, 0.5 }, { 0.35, 0.9 }, { 1, 0.6 } }, -- glow pass: a bigger hot heart
		life = { 0.2, 0.28 },
		bright = 1.4, -- glow pass (owner: "flat in color while the ref is bright and glowy"): was 1; 2 read cream-white in game
		emit = 0.35, -- glow pass: was 0.2; 0.5 read cream-white in game
		speed = { 0.5, 1 },
		accel = Vector3.new(0, 2, 0),
		spread = { 15, 15 },
		rot = { -15, 15 },
		rate = ROOT_RATE,
		locked = true,
		z = 0.2,
	}
end

local function fistBody(): { [string]: any }
	return {
		name = "fistBody",
		tex = FIST_BODY_TEX,
		count = 1,
		size = bodySize(1),
		squash = { { 0, 0 }, { 0.35, 0.3 }, { 1, 0.6 } }, -- taller as it rises, about 1.6 times as tall as wide
		life = { 0.45, 0.6 },
		transp = { { 0, 0 }, { 0.55, 0 }, { 1, 1 } },
		bright = 1.3, -- glow pass: was 1; 1.6 read cream-white in game
		-- fix 1: 0.12 (was 0.2). Bigger flames overlap more, and at 0.2 five overlaps added up to a cream-yellow body for
		-- the first 0.3 s (seen on the board); the body still glows a little. Never back to 0.6.
		emit = 0.2, -- glow pass: was 0.12 (flat in game); 0.25 read cream-white in game
		-- fix 1: out fast and settling (was 1.5 to 3, drag 2): about the same rise, reached sooner, so the fire is at full
		-- height by about 0.16 s (seen on the board)
		speed = { 3.2, 5 },
		accel = Vector3.new(0, BODY_PULL, 0), -- turned onto the lean every frame (cues.light)
		drag = 3,
		spread = { 12, 12 },
		rot = { -8, 8 },
		rate = BODY_RATE,
	}
end

local function fistTongues(): { [string]: any }
	return {
		name = "fistTongues",
		tex = Lib.FlameTongue,
		count = 1,
		size = { { 0, 0.7 }, { 1, 1 } },
		life = { 0.35, 0.45 },
		-- 11 drawn frames in a 16-cell grid: gone by 65 per cent of its life, before the empty cells
		transp = { { 0, 0 }, { 0.4, 0 }, { 0.65, 1 }, { 1, 1 } },
		bright = 1.4, -- glow pass: was 1
		emit = 0.45, -- glow pass: was 0.3 (fix 1 raised it from 0.2, which read muddy brown on the sky)
		speed = { 3, 5 },
		accel = Vector3.new(0, TONGUE_PULL, 0), -- turned onto the lean every frame (cues.light)
		spread = { 15, 15 },
		rot = { -12, 12 },
		rate = TONGUE_RATE,
		z = 0.1,
	}
end

local function fistScraps(): { [string]: any }
	return {
		name = "fistScraps",
		tex = Lib.GlowingEmbers,
		count = 1,
		-- fix 1: the embers are tiny specks inside their 4x4 cells, so at 0.16 studs a scrap drew 2 or 3 pixels: nearly
		-- invisible. At 1.3 to 0.9 each speck reads as a small red scrap (seen on the board); the quad is big, the scrap is
		-- not. Longer-lived too (was 0.18 to 0.3 s).
		size = { { 0, 1.3, 0.2 }, { 1, 0.9, 0.15 } },
		life = { 0.22, 0.36 },
		over = { FIST_RED, FIST_RED, FIST_DEEP }, -- red most of their life; deep red only at the very end
		transp = { { 0, 0 }, { 0.6, 0 }, { 1, 1 } },
		-- fix 1: was 3 and 0.5. Glow ADDS red light to the blue sky, which reads pink-white, not red: kept low so the
		-- scraps stay red on a bright day
		bright = 1.5,
		emit = 0.15,
		speed = { 4, 7 },
		spread = { 20, 20 },
		rot = { 0, 360 },
		rate = SCRAP_RATE,
		z = 0.3,
	}
end

-- One beta setting, skipped without a word on a client that doesn't have it.
local function tryBeta(e: ParticleEmitter, name: string, value: any)
	pcall(function()
		(e :: any)[name] = value
	end)
end

-- The Studio beta extras, judged apart from the published fire: the body's picture bent by noise, and the body's and
-- tongues' ends worn away ON TOP of their Transparency fade (a published game ignores erosion, so the fade stays).
-- Every curve ends at time 1 (Rojo refuses one that doesn't).
local function fistBeta(body: ParticleEmitter, tongues: ParticleEmitter)
	if not FIST_BETA then
		return
	end
	tryBeta(body, "WarpEnabled", true)
	tryBeta(body, "BaseWarpStrength", NumberSequence.new(FIST_WARP)) -- a NumberSequence, not a number
	local wear = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	tryBeta(body, "AlphaErosion", wear)
	tryBeta(tongues, "AlphaErosion", wear)
end

-- The fist goes out (the boom, or the ultimate cut short): nothing burns on, and a late start can't light it again.
local function fistOut(state: any)
	state.fistOut = true
	if state.fistStep then
		state.fistStep:Disconnect()
		state.fistStep = nil
	end
	for _, burning in state.fist or {} do
		burning.Enabled = false
		burning:Clear() -- flames still alive would burn on into the white boom
	end
end

-- The fist's own beats, shared by the full cues and the fist-only cues (FlashoverFx.fistCues).
-- On the dash a moving torch trails its flame: more of them, so the trail is one streak.
local function fistDash(state: any)
	if state.fistBody and not (state.fistOut or state.fistLow) then
		state.fistBody.Rate = BODY_DASH_RATE
	end
end

-- At the punch the fist flares bigger (owner, "Burn bigger"); tongues burn on.
local function fistHit(state: any)
	state.fistLow = true
	if state.fistBody and not state.fistOut then
		state.fistBody.Rate = BODY_LOW_RATE
		local low = {}
		for _, pair in bodySize(BODY_LOW_SIZE) do
			table.insert(low, NumberSequenceKeypoint.new(pair[1], pair[2]))
		end
		state.fistBody.Size = NumberSequence.new(low)
	end
end

local function soot(size: number, rate: number): { [string]: any }
	return {
		name = "soot",
		tex = Lib.VsCartoonSmoke,
		count = 1,
		size = { { 0, size * 0.6 }, { 1, size * 1.3 } },
		life = { 0.5, 0.7 },
		over = { SOOT, SOOT },
		bright = 0.9,
		emit = 0,
		speed = { 1, 3 },
		rot = { 0, 360 },
		transp = { { 0, 0.2 }, { 0.6, 0.4 }, { 1, 1 } },
		rate = rate,
		z = -0.6,
	}
end

-- A solid shell over everything `model` wears, following it; `colourOf` gives each piece's colour.
local function shell(model: Model, into: Instance)
	for _, item in model:GetDescendants() do
		if
			not item:IsA("BasePart")
			or item.Name == "HumanoidRootPart"
			or item.Transparency > 0.9
		then
			continue
		end
		local copy = item:Clone()
		for _, child in copy:GetDescendants() do
			if child:IsA("SpecialMesh") then
				child.TextureId = ""
				child.VertexColor = Vector3.one
				child.Scale *= 1.04
			else
				child:Destroy()
			end
		end
		if copy:IsA("MeshPart") then
			copy.TextureID = ""
		end
		copy.Name = item.Name
		copy.Size = item.Size + Vector3.one * 0.06
		copy.Material = Enum.Material.Neon
		copy.Color = BLACK
		copy.Transparency = 0
		copy.LocalTransparencyModifier = 0
		copy.CanCollide, copy.CanQuery, copy.CanTouch = false, false, false
		copy.CastShadow, copy.Massless = false, true
		weld(copy, item, CFrame.identity)
		copy.Parent = into
	end
end

-- Takes down whatever the white world put up.
local function clearWhite(state: any)
	if state.whiteStep then
		state.whiteStep:Disconnect()
		state.whiteStep = nil
	end
	for _, item in state.worn or {} do
		item.LocalTransparencyModifier = 0
	end
	for _, item in state.hidden or {} do
		item.LocalTransparencyModifier = 0
	end
	state.worn, state.hidden = nil, nil
	if state.white then
		state.white:Destroy()
		state.white = nil
	end
end

--- The ultimate is over, or was cut short: whatever is still up comes down (the white world, the burning fist, and
--- the glow in the chest, which the boom takes away when it isn't cut short).
function FlashoverFx.finish(state: any)
	clearWhite(state)
	fistOut(state)
	if state.chest then
		state.chest:Destroy()
		state.chest = nil
	end
end

--- The cues, given UltimateFx's own sound and impact-frame tools.
function FlashoverFx.cues(tools: Tools): { [string]: (any, any) -> () }
	local cues: { [string]: (any, any) -> () } = {}

	-- THE FIST LIGHTS (the plan's section 4, beat by beat): the root at once; the body's first flames are born small and
	-- grow, so the fire builds up out of the hand; the crown starts to tear FIST_CATCH later.
	function cues.light(ctx, state)
		local arm = partOf(ctx.attacker, "Right Arm")
		if not arm then
			return
		end
		local fist = Instance.new("Attachment")
		fist.Name = "HT_FlashoverFist"
		fist.Position = Vector3.new(0, -0.9, 0)
		fist.Parent = arm
		-- The body and the crown stand upright over the knuckles, leaning away from the arm, moved there every frame. The
		-- body's flames are not tied to the hand, so on the dash they are left behind as a trail, as a carried torch's are.
		local base = Instance.new("Attachment")
		base.Name = "HT_FlashoverFlame"
		base.Parent = arm
		local crown = Instance.new("Attachment")
		crown.Name = "HT_FlashoverCrown"
		crown.Parent = arm
		local root = fire(fist, fistRoot())
		root.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		-- pale gold only at birth, the Inferno's light orange for most of its life (fix 1: was cream for 40 per cent)
		root.Color = keys({ { 0, HOT }, { 0.25, HOT }, { 0.6, FIST_LIGHT }, { 1, FIST_LIGHT } }) -- glow pass: hot heart longer
		local body = fire(base, fistBody())
		body.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		-- hot only where it is born, red where it dies: the reference's root-to-tip order
		body.Color = keys({
			{ 0, HOT },
			{ 0.08, HOT }, -- glow pass: a short white-yellow core (0.15 washed the flame out to cream in game)
			{ 0.22, FIST_LIGHT },
			{ 0.6, FIST_RED }, -- orange-red rim and tips, as the reference
			{ 1, FIST_DEEP },
		})
		local tongues = fire(crown, fistTongues())
		tongues.Enabled = false
		tongues.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		-- orange to red-orange flame; they are gone by 65 per cent of life, so no deep red (it read brown on the sky)
		tongues.Color = keys({ { 0, FIST_LIGHT }, { 0.6, FIST_RED }, { 1, FIST_RED } })
		local scraps = fire(crown, fistScraps())
		scraps.Enabled = false

		-- The lean (fix 1): the body and the tongues rise along the leaning line (their pull turned onto it) and their
		-- upright pictures are turned on screen by the same lean, so the flame itself leans and the crown, on that line,
		-- sits where the body's flames really are. A turned picture keeps the turn it was born with; only new ones follow.
		-- Follow the punch (owner 2026-12-11, "Follow the punch"): from the hit on, the fire moves to whichever fist is in
		-- the target (the game's clip hits with the left first, then the right). It changes arm only when the other fist
		-- is clearly closer, so it never flickers between them.
		local arms = { arm, partOf(ctx.attacker, "Left Arm") }
		local function follow()
			local torso = partOf(ctx.target, "Torso") or partOf(ctx.target, "UpperTorso")
			if not (state.fistLow and torso) then
				return
			end
			local hand = function(part: BasePart): number
				return (part.CFrame * Vector3.new(0, -0.9, 0) - torso.Position).Magnitude
			end
			for _, other in arms do
				if other and other ~= arm and other.Parent and hand(other) < hand(arm) - 0.5 then
					arm = other
					fist.Parent, base.Parent, crown.Parent = other, other, other
				end
			end
		end

		local function place()
			follow()
			local away = -arm.CFrame.UpVector -- shoulder to hand
			away = Vector3.new(away.X, 0, away.Z)
			local up = if away.Magnitude > 0.2
				then (UP + away.Unit * math.tan(math.rad(FIST_LEAN))).Unit
				else UP
			local born = fist.WorldPosition + UP * FIST_LIFT
			base.WorldCFrame = M1Fx.frame(born, up, arm.CFrame.LookVector)
			crown.WorldCFrame = M1Fx.frame(born + up * FIST_CROWN, up, arm.CFrame.LookVector)
			-- an upright picture turned by this stands along `up` on screen (positive Rotation turns anticlockwise)
			local lean = M1Fx.screenAngle(born, up) - 90
			root.Rotation = NumberRange.new(lean - 15, lean + 15)
			body.Rotation = NumberRange.new(lean - 8, lean + 8)
			tongues.Rotation = NumberRange.new(lean - 12, lean + 12)
			body.Acceleration = up * BODY_PULL
			tongues.Acceleration = up * TONGUE_PULL
		end
		place()
		fistBeta(body, tongues)
		state.fist = { root, body, tongues, scraps }
		-- a Studio replay slowed for filming (UltimateController's HT_UltReplay) slows the fist's particles with it; 1 in play
		for _, e in state.fist do
			e.TimeScale = 1 / FxKit.slowness()
		end
		body:Emit(BODY_SEED)
		state.fistBody, state.fistTongues = body, tongues
		state.fistOut, state.fistLow = nil, nil

		state.fistStep = RunService.RenderStepped:Connect(function()
			if not (arm.Parent and fist.Parent and base.Parent and crown.Parent) then
				fistOut(state)
				return
			end
			place()
		end)
		task.delay(FIST_CATCH * FxKit.slowness(), function()
			if state.fistOut or not crown.Parent then
				return
			end
			tongues.Enabled = not state.fistLow
			scraps.Enabled = true
		end)
		for _, item in { fist, base, crown } do
			Debris:AddItem(item, 8 * FxKit.slowness())
		end
	end

	function cues.dash(ctx, state)
		fistDash(state)
		local root = partOf(ctx.attacker, "HumanoidRootPart")
		local floor = root and FxKit.floorUnder(root.Position, 8, { ctx.attacker, ctx.target })
		if floor then
			StepBurstFx.play(floor, 1.8, true)
		end
		tools.foreground(ctx, state, "dash", { volume = 0.6, pitch = 1.15, cut = 0.25 })
	end

	-- THE PUNCH: the kit's own hit at full size, and a glow left burning in the chest. The swell under it is timed so its
	-- boom (1.6 s in) lands on ours.
	function cues.hit(ctx, state)
		-- The fist flares bigger at the punch so it reads over the target (owner 2026-12-11: the low lick was hidden in
		-- the shot from behind the attacker). Root, scraps and tongues burn on.
		fistHit(state)

		local torso = partOf(ctx.target, "Torso") or partOf(ctx.target, "UpperTorso")
		if not torso then
			return
		end
		local out = ctx.anchor.LookVector
		local at = torso.Position - out * 0.6
		local set = (Sets :: any).Inferno
		M1Fx.play(torso, set.hit, set.palette, {
			torso = { cframe = M1Fx.frame(at, out, UP) },
			behind = { cframe = M1Fx.frame(at + out * 0.3, out, UP) },
		}, {
			unit = 2.4,
			scale = 1.2,
			countScale = 1,
			hot = 1,
			finisher = true,
			spinSign = 1,
			screenWays = { default = out },
			ending = M1Fx.HIT_END,
			name = "HT_FlashoverHit",
		})
		tools.drawn(ctx, "contact")
		tools.foreground(ctx, state, "m1_finish")
		local line = Ultimates.timeline("Inferno") :: any
		local swell = tools.sound("ult_release", ctx, state, { volume = 1 })
		if swell then
			swell.TimePosition += 1.6 - (line.boom - line.hit)
		end

		local chest = Instance.new("Attachment")
		chest.Name = "HT_FlashoverChest"
		chest.Position = Vector3.new(0, 0, -0.6)
		chest.Parent = torso
		state.chest = chest
		state.heat = fire(chest, {
			name = "heat",
			tex = Lib.LibGlow,
			count = 1,
			size = { { 0, 1.8 }, { 0.5, 2.4 }, { 1, 1.8 } },
			life = { 0.12 },
			over = { HOT, ORANGE },
			bright = 1.1,
			emit = 0.8,
			rate = 14,
			locked = true,
			z = 0.6,
		})
		state.embers = fire(chest, {
			name = "embers",
			tex = Lib.SmallEmberSpecs,
			count = 1,
			size = { { 0, 0.35 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			over = { HOT, ORANGE },
			bright = 6,
			speed = { 6, 16 },
			spread = { 80, 80 },
			rate = 70,
		})
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = ORANGE, 9, 1.6, false
		light.Parent = chest
		state.light = light
		Debris:AddItem(chest, 8 * FxKit.slowness())
	end

	-- IT HEATS UP: white-blue, brighter, one ring.
	function cues.heat(_ctx, state)
		local chest: Attachment? = state.chest
		if not chest or not chest.Parent then
			return
		end
		state.heat.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 205, 255))
		state.heat.Size = NumberSequence.new(2.4, 3.2)
		state.heat.Brightness = 1.8
		state.light.Color = Color3.fromRGB(190, 222, 255)
		tween(state.light, 0.2, { Brightness = 3, Range = 11 })
		local ring = M1Fx.emitter(
			{
				name = "ring",
				tex = Lib.RingGlowWhite,
				at = "here",
				count = 1,
				size = { { 0, 11 }, { 1, 1.5 } }, -- closing in on the fist
				life = { 0.24 },
				over = { HOT, HOT },
				colour = "hot",
				bright = 2,
				emit = 0.9,
				transp = { { 0, 1 }, { 0.3, 0 }, { 1, 0 } },
			} :: any,
			(Sets :: any).Inferno.palette,
			1,
			1
		)
		ring.Parent = chest
		ring:Emit(1)
	end

	-- THE BOOM: the white world.
	function cues.boom(ctx, state)
		if state.chest then
			state.chest:Destroy()
		end
		fistOut(state)
		if not ctx.mine then
			return
		end
		clearWhite(state)
		local world = Instance.new("Folder")
		world.Name = "HT_FlashoverWhite"
		world.Parent = folder()
		state.white = world

		local card = plain("Card", Vector3.new(600, 600, 1), PAPER)
		card.Anchored = true
		card.Parent = world
		local root = partOf(ctx.target, "HumanoidRootPart")
		local middle = if root then root.Position else ctx.anchor.Position
		local under = FxKit.floorUnder(middle, 16, { ctx.attacker, ctx.target })
			or (middle - UP * 3)
		local ground = plain("Ground", Vector3.new(90, 0.04, 90), PAPER)
		ground.Anchored = true
		ground.CFrame = CFrame.new(under + UP * 0.5)
		ground.Parent = world

		local worn: { BasePart } = {}
		for _, fighter in { ctx.attacker, ctx.target } do
			for _, item in fighter:GetDescendants() do
				if
					item:IsA("BasePart")
					and item.Parent
					and (
						item.Parent:IsA("Accessory")
						or string.sub(item.Name, 1, 14) == "HT_Weapon_Bot_" -- a bot's hair or hood
					)
				then
					table.insert(worn, item)
				end
			end
		end
		state.worn = worn
		-- and the map round them, its floor too: there is only the white (the card covers what is further off)
		local hidden: { BasePart } = {}
		local near: { Instance } = Workspace:GetPartBoundsInRadius(middle, 26)
		-- (the grass tufts answer no search, so they are looked through)
		local map = Workspace:FindFirstChild("HT_Map")
		local life = map and map:FindFirstChild("HT_Life")
		for _, item in if life then life:GetDescendants() else {} do
			if item:IsA("BasePart") and (item.Position - middle).Magnitude < 34 then
				table.insert(near, item)
			end
		end
		for _, item in near :: { BasePart } do
			if
				item.Anchored
				and item.Transparency < 1
				and not item:IsDescendantOf(world)
				and not item:IsDescendantOf(ctx.attacker)
				and not item:IsDescendantOf(ctx.target)
			then
				item.LocalTransparencyModifier = 1
				table.insert(hidden, item)
			end
		end
		state.hidden = hidden
		shell(ctx.attacker, world)
		shell(ctx.target, world)

		-- black chunks breaking off along the punch; each splits in two on the way (never shrinks)
		local torso = partOf(ctx.target, "Torso")
		local from = if torso then torso.Position else middle
		local out, side = ctx.anchor.LookVector, ctx.anchor.RightVector
		type Piece = {
			part: BasePart,
			at: Vector3,
			speed: Vector3,
			axis: Vector3,
			split: number,
			size: Vector3,
		}
		local pieces: { Piece } = {}
		local function rock(at: Vector3, speed: Vector3, tall: number, split: number, index: number)
			local part, size =
				KitModels.piece(if index % 2 == 0 then "Rock_ChunkA" else "Rock_ChunkB", tall)
			local skin = part:FindFirstChildOfClass("SurfaceAppearance")
			if skin then
				skin:Destroy()
			end
			if part:IsA("MeshPart") then
				part.TextureID = ""
			end
			part.Reflectance = 0
			part.Material, part.Color, part.Transparency = Enum.Material.Neon, BLACK, 0
			part.Size = size
			part.Parent = world
			table.insert(pieces, {
				part = part,
				at = at,
				speed = speed,
				axis = Vector3.new(index % 3 - 1, 1, (index % 4) / 2 - 0.7).Unit,
				split = split,
				size = size,
			})
		end
		for index = 1, 9 do
			local turn = math.rad(index * 137)
			local ring = side * math.cos(turn) + UP * math.sin(turn)
			rock(
				from + ring * 0.9 + out * 0.4,
				out * (5 + index % 4 * 2.4) + ring * (3.5 + index % 3 * 1.8) + UP * 2,
				0.35 + (index % 5) * 0.14,
				0.16 + (index % 4) * 0.1,
				index
			)
		end
		local last, born = os.clock(), os.clock()
		state.whiteStep = RunService.RenderStepped:Connect(function()
			local now = os.clock()
			local dt = math.min(now - last, 0.1) / FxKit.slowness()
			last = now
			local age = (now - born) / FxKit.slowness()
			for _, item in worn do
				item.LocalTransparencyModifier = 1
			end
			local camera = Workspace.CurrentCamera
			if camera then
				-- just behind the pair, square to the lens, so it fills the frame whatever the camera does
				local depth = (from - camera.CFrame.Position):Dot(camera.CFrame.LookVector)
				card.CFrame = camera.CFrame * CFrame.new(0, 0, -(depth + 13))
			end
			for index = #pieces, 1, -1 do
				local p = pieces[index]
				p.speed -= UP * 5 * dt
				p.at += p.speed * dt
				p.part.CFrame = CFrame.new(p.at) * CFrame.fromAxisAngle(p.axis, age * 2.2 + index)
				if age >= p.split and p.size.Y > 0.3 then
					table.remove(pieces, index)
					p.part:Destroy()
					local apart = p.speed:Cross(p.axis).Unit * 1.6
					rock(p.at, p.speed + apart, p.size.Y * 0.68, math.huge, index + 1)
					rock(p.at, p.speed - apart, p.size.Y * 0.68, math.huge, index + 2)
				end
			end
		end)
		Debris:AddItem(world, 20 * FxKit.slowness())
	end

	-- THE THROW: colour back, the explosion, and they leave like a comet.
	function cues.throw(ctx, state)
		clearWhite(state)
		local root = partOf(ctx.target, "HumanoidRootPart")
		if not root then
			return
		end
		Crater.tint(root.Position, Color3.fromRGB(255, 96, 48), 0.45, 0.7, 90)
		PackFx.play("InfernoBlast", root.Position - ctx.anchor.LookVector * 1.5, 1.35)
		local floor = FxKit.floorUnder(root.Position, 16, { ctx.attacker, ctx.target })
		if floor then
			StepBurstFx.play(floor, 2, true)
			Crater.ring(floor, 2, 6, 10, 1.2, 0.6)
		end
		local flight = GameConfig.Ultimate.FlightSeconds + 0.6
		local tail = Instance.new("Attachment")
		tail.Name = "HT_FlashoverComet"
		tail.Parent = root
		local burn, smoke = fire(tail, flames(3.6, 90)), fire(tail, soot(3, 34))
		task.delay(flight * FxKit.slowness(), function()
			burn.Enabled, smoke.Enabled = false, false
		end)
		Debris:AddItem(tail, (flight + 1) * FxKit.slowness())
	end

	return cues
end

--- Only the burning fist, for while the rest of the ultimate's effects are off (owner 2026-12-11, "Fist fire on"):
--- it lights, trails on the dash, flares at the punch and goes out at the boom; nothing else plays.
function FlashoverFx.fistCues(tools: Tools): { [string]: (any, any) -> () }
	local full = FlashoverFx.cues(tools)
	return {
		light = full.light,
		dash = function(_ctx, state)
			fistDash(state)
		end,
		hit = function(_ctx, state)
			fistHit(state)
		end,
		boom = function(_ctx, state)
			fistOut(state)
		end,
	}
end

return FlashoverFx
