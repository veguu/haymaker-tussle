--!strict
-- FxController - the wind puffs and combat sounds. Everything here is decoration on this
-- client: no part can collide, block a ray or affect gameplay.
--
-- The look is soft pale-blue blobs with thin wind streaks trailing behind, swelling and
-- fading out. Parts come from a pool, so a busy fight doesn't keep creating new ones.
-- All sizes and timings are in the Effects settings.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Net = require(ReplicatedStorage.Shared.Net)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local MoveFxScale = require(ReplicatedStorage.Shared.Core.MoveFxScale)
local WallStickLook = require(ReplicatedStorage.Shared.Core.WallStickLook)
local SwingSound = require(ReplicatedStorage.Shared.Core.SwingSound)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local GroundBreak = require(ReplicatedStorage.Shared.Core.GroundBreak)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local AirFx = require(script.Parent.Parent.Fx.AirFx)
local BeastFx = require(script.Parent.Parent.Fx.BeastFx)
local BruiserFx = require(script.Parent.Parent.Fx.BruiserFx)
local BruiserUpFx = require(script.Parent.Parent.Fx.BruiserUpFx)
local ClashFx = require(script.Parent.Parent.Fx.ClashFx)
local DashFx = require(script.Parent.Parent.Fx.DashFx)
local DrawnImpact = require(script.Parent.Parent.Fx.DrawnImpact)
local DragonFx = require(script.Parent.Parent.Fx.DragonFx)
local FrostFx = require(script.Parent.Parent.Fx.FrostFx)
local FxKit = require(script.Parent.Parent.Fx.FxKit)
local InfernoFx = require(script.Parent.Parent.Fx.InfernoFx)
local SkillFx = require(script.Parent.Parent.Fx.SkillFx)
local TricksterFx = require(script.Parent.Parent.Fx.TricksterFx)
local PunchHitFx = require(script.Parent.Parent.Fx.PunchHitFx)
local DashDetailFx = require(script.Parent.Parent.Fx.DashDetailFx)
local StepBurstFx = require(script.Parent.Parent.Fx.StepBurstFx)
local SwingTrailFx = require(script.Parent.Parent.Fx.SwingTrailFx)
-- The four kits' M1 effects, library textures only (design/kits/m1_vfx_blueprint_v1.md).
local M1Play = require(script.Parent.Parent.Fx.M1.M1Play)
local KitFx = require(script.Parent.Parent.Fx.Kits.KitFx)
local HardLandFx = require(script.Parent.Parent.Fx.HardLandFx)
local PushFloorFx = require(script.Parent.Parent.Fx.PushFloorFx)
local WallPushFx = require(script.Parent.Parent.Fx.WallPushFx)
local WallStickFx = require(script.Parent.Parent.Fx.WallStickFx)

local cfg = GameConfig.Effects
local ROCK = Color3.fromRGB(120, 112, 104)
local BLACK = Color3.new(0, 0, 0)
local DARK_SHARE = 0.72
local MARK_SOLID = 0.08
local PITCH_VARY = 0.08
-- Our own M1 takes (kits-7a) were picked at their designed pitch: vary them only a little (+-3 %; game punches
-- use +-3-5 %, wider reads as a different sound). The three takes already differ.
local M1_PITCH_VARY = 0.03
-- An M1 landing is ONE role, m1_hit, and a launching hit m1_finish, each with its layers (Config/SoundCandidates:
-- the user picks them with the sound picker, P in Studio). Round 3 (kits-5e): a sub thump, a crack and a smack.
local PARK_POSITION = CFrame.new(0, -1000, 0)

local FxController = Knit.CreateController({
	Name = "FxController",
})

local folder: Folder? = nil
local rockPool: { Part } = {}
-- When each character's propel ends, which is the only time they make drift smoke.
local propelEnds: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
-- What each effect is adding to the field of view right now, so a kick's punch and a dash's zoom stack
-- instead of overwriting each other.
local kickFov = 0
local dashFov = 0
-- The rework's own share of the view (MoveController: wider with real speed, narrower while a dash is charged
-- or flying), blended into one number there and added here with the rest.
local speedFov = 0
-- The pull-back on a launching hit (FxController:PullBack), in degrees: one more term every sum here adds.
local pullFov = 0
local DASH_ZOOM_IN_SECONDS = 0.1
-- The charge: its sound (sped up as it builds), how far along it is, and whether the view is trembling.
local chargeSound: Sound? = nil
local chargePower = 0
local chargeShaking = false
local CHARGE_PITCH_LOW = 0.5
local CHARGE_PITCH_HIGH = 0.95

--- A dash starting: speed lines, wind streaks and dust (Fx/DashFx), and its gust of
--- wind. `seconds` is how long that dash runs, `power` how charged it is (0 to 1), which colours it
--- and deepens its sound.
--- A remade elemental kit's special on screen (Fx/Kits/KitFx): its thrower calls it at the press, everyone else on
--- SpecialStarted. `way` is the flat way the body faces (for "FeintEvade", the evaded attacker's position).
function FxController:KitSpecial(character: Model, skillId: string, way: Vector3)
	KitFx.play(character, skillId, way)
end

-- Every rebuilt movement look has its own switch in MoveFxConfig (KickDustOn, StreakOn, WakeOn, TurnBurstOn;
-- WallPushRingOn, WallPushShadeOn, WallPushRemnantOn; WallStick.On; HardLand.On).
local function switchOn(value: number): boolean
	return value >= 0.5
end

-- When each body's last push dash started, so a turn burst only follows a push.
local pushedAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
-- When each body last pushed off a wall, so the same kick never also sets off a turn burst.
local pushedOffAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

--- `pushDash`: this is a push dash (design/push-dash-plan.md), whose own kick-off dust (FxController:PushFloor)
--- may stand in for DashFx's drawn puff.
function FxController:PropelGust(
	character: Model,
	seconds: number?,
	power: number?,
	push: number?,
	pushDash: boolean?
)
	local length = seconds or GameConfig.Movement.PropelSeconds
	propelEnds[character] = os.clock() + length
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	if not root then
		return
	end
	local charge = math.clamp(power or 0, 0, 1)
	local hidePuff = (push ~= nil or pushDash == true)
		and switchOn(MoveFxConfig.KickDustOn)
		and switchOn(MoveFxConfig.KickDustHidesPuff)
	DashFx.play(character, length, charge, hidePuff)
	-- The burst on the floor it pushes off from (nothing in the air): bigger and plainer to see the more
	-- the dash was charged.
	-- A push dash (design/push-dash-plan.md) sizes them by the push instead: `push` is its top speed against
	-- Dash.PushMax, 0 to 1. Its dust and floor line are its own (FxController:PushFloor, Fx/PushFloorFx).
	local share = if push then math.clamp(push, 0, 1) else charge
	local dashSize, dashShow = MoveFxScale.ofShare(MoveFxConfig, share)
	StepBurstFx.play(root.Position, dashSize, false, dashShow)
	-- A dash charged at least this much sets off with a shockwave (Fx/AirFx), bigger and plainer the more it was
	-- charged; a tap dash has none, so the two never look alike.
	local velocity = root.AssemblyLinearVelocity
	local level = Vector3.new(velocity.X, 0, velocity.Z)
	local way = if level.Magnitude > 1 then level.Unit else root.CFrame.LookVector
	if share >= MoveFxConfig.BoomFromCharge then
		AirFx.boom(root.Position, way, dashSize, dashShow)
	end
	-- What makes this kit's dash its own: its small coloured pieces (Fx/DashDetailFx). Nothing for a kit with none.
	DashDetailFx.play(character, way, length, dashSize)
	-- A sharp gust of air, pitched up a little, over the old whoosh as a soft tail.
	Sfx.play(
		"dash",
		root,
		PITCH_VARY,
		{ pitch = 1.15 - 0.2 * charge, volume = 0.8 + 0.25 * charge, cut = 0.5 }
	)
	Sfx.play("propel", root, PITCH_VARY, { volume = 0.4 })
end

--- THE PUSH DASH ON THE FLOOR (Fx/PushFloorFx): a push dash by `character` going `way`, which added `added`
--- studs/s. The kick-off dust at the heel, and the line and its wake under the body for the push's fast part.
--- Each look has its own switch in MoveFxConfig. Its own client calls it at the press, everyone else on
--- MoveStarted.
function FxController:PushFloor(character: Model, way: Vector3, added: number?)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	pushedAt[character] = os.clock()
	local flat = Vector3.new(way.X, 0, way.Z)
	if flat.Magnitude < 0.01 then
		flat = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	end
	if switchOn(MoveFxConfig.KickDustOn) and flat.Magnitude > 0.01 then
		local floor = FxKit.floorUnder(root.Position, 7, { character })
		if floor then
			local share = MoveFxScale.between(
				added or CombatConfig.Dash.Push,
				MoveFxConfig.KickDustLeastAdd,
				MoveFxConfig.KickDustFullAdd
			)
			PushFloorFx.kickOff(floor, flat.Unit, share)
		end
	end
	if switchOn(MoveFxConfig.StreakOn) then
		PushFloorFx.streak(character)
	end
end

--- A kit's Q move setting off: only the dust puff at the feet (Fx/DashFx), never the Shift dash's lines, streaks,
--- burst and sound (design/kits/ringout_q_feel_plan_v1.md: the Q moves "feel the exact same as the shift dash").
function FxController:DashPuff(character: Model)
	DashFx.puff(character)
end

--- The view widens with a move's own speed while it lasts: `paceAt(t)` studs/s at `t` seconds in, `perSpeed` degrees
--- for each stud/s above running speed. A jet that builds pushes in as it builds; claw surges bump with each bite.
--- Shares the dash zoom's slot (one dash or Q move at a time).
function FxController:MoveFov(seconds: number, paceAt: (number) -> number, perSpeed: number)
	local camera = workspace.CurrentCamera
	if not camera or seconds <= 0 or perSpeed <= 0 then
		return
	end
	local name = "HT_DashZoom"
	RunService:UnbindFromRenderStep(name)
	local baseFov = self._baseFov or (camera.FieldOfView - kickFov - dashFov - speedFov)
	self._baseFov = baseFov
	local started = os.clock()
	local run = (CombatConfig :: any).Movement.RunSpeed
	local most = cfg.DashFovPunch * 1.5
	local fade = 0.15 -- after the move, back to nothing
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local t = os.clock() - started
		if t >= seconds + fade then
			dashFov = 0
			camera.FieldOfView = baseFov + kickFov + speedFov
			RunService:UnbindFromRenderStep(name)
			return
		end
		local wide = math.clamp((paceAt(math.min(t, seconds)) - run) * perSpeed, 0, most)
		if t > seconds then
			wide *= 1 - (t - seconds) / fade
		end
		dashFov = wide
		camera.FieldOfView = baseFov + kickFov + dashFov + speedFov
	end)
end

--- A blink (Tempest's Q): the body closes to nothing at `from`, a few thin streaks cross the gap, and
--- it bursts back out at `to`. Without `to` (someone else's blink: only the start is known) the arrival
--- is shown where their body turns up a moment later.
function FxController:Blink(character: Model, from: Vector3, to: Vector3?)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	if not root then
		return
	end
	AirFx.blinkOut(from)
	Sfx.play("dash", root, PITCH_VARY, { pitch = 1.55, volume = 0.75, cut = 0.35 })
	local function arrive(at: Vector3)
		AirFx.blinkIn(at, at - from)
		Sfx.play("propel", root, PITCH_VARY, { pitch = 1.3, volume = 0.45 })
	end
	if to then
		arrive(to)
	else
		task.delay(0.12, function()
			if root.Parent then
				arrive(root.Position)
			end
		end)
	end
end

--- A dash being charged: sparks at the feet in the colour it has built to. Nil ends it. Only the one
--- charging sees this.
function FxController:PropelCharge(character: Model, power: number?)
	DashFx.charge(character, power)
	local name = "HT_ChargeShake"
	if power == nil then
		Sfx.stop(chargeSound)
		chargeSound = nil
		if chargeShaking then
			chargeShaking = false
			RunService:UnbindFromRenderStep(name)
		end
		return
	end
	chargePower = math.clamp(power, 0, 1)
	-- A swell of air that rises in pitch as the charge builds.
	if not chargeSound then
		local root = character:FindFirstChild("HumanoidRootPart")
		chargeSound = Sfx.play("dash_charge", root, 0, { pitch = CHARGE_PITCH_LOW })
	end
	if chargeSound then
		chargeSound.PlaybackSpeed = CHARGE_PITCH_LOW
			+ (CHARGE_PITCH_HIGH - CHARGE_PITCH_LOW) * chargePower
	end
	-- A slight tremble of the view, growing with the charge.
	if not chargeShaking then
		chargeShaking = true
		RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
			local camera = workspace.CurrentCamera
			if camera then
				local wobble = os.clock() * 55
				-- (none when the player switched screen shake off)
				local shake = Knit.GetController("MenuController"):GetSetting("shake") ~= false
				local size = if shake then cfg.ChargeShakeStuds * chargePower else 0
				camera.CFrame *= CFrame.new(
					math.sin(wobble) * size,
					math.cos(wobble * 1.3) * size,
					0
				)
			end
		end)
	end
end

--- Your own dash pulls the view wider for as long as it runs, and wider still the more it was charged:
--- the field of view eases out fast, then back in as the dash fades. `power` is 0 to 1.
function FxController:DashZoom(seconds: number, power: number?)
	local camera = workspace.CurrentCamera
	if not camera or seconds <= 0 then
		return
	end
	local name = "HT_DashZoom"
	RunService:UnbindFromRenderStep(name)
	local baseFov = self._baseFov or (camera.FieldOfView - kickFov - dashFov - speedFov - pullFov)
	self._baseFov = baseFov
	local started = os.clock()
	local peak = cfg.DashFovPunch * (1 + cfg.DashFovChargeBonus * math.clamp(power or 0, 0, 1))
	local function ease(share: number): number
		local x = math.clamp(share, 0, 1)
		return x * x * (3 - 2 * x)
	end
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local t = os.clock() - started
		if t >= seconds then
			dashFov = 0
			camera.FieldOfView = baseFov + kickFov + speedFov + pullFov
			RunService:UnbindFromRenderStep(name)
			return
		end
		dashFov = peak * ease(t / DASH_ZOOM_IN_SECONDS) * ease((seconds - t) / (seconds * 0.6))
		camera.FieldOfView = baseFov + kickFov + dashFov + speedFov + pullFov
	end)
end

--- The rework's share of the field of view, in degrees (positive is wider), set every frame by
--- MoveController. It is added to the kick's punch and the dash's zoom, never written over them, and a
--- cutscene's own camera is left alone.
function FxController:SetViewOffset(degrees: number)
	local camera = workspace.CurrentCamera
	if not camera or degrees ~= degrees then
		return
	end
	local character = Players.LocalPlayer.Character
	if
		camera.CameraType == Enum.CameraType.Scriptable
		or (character and character:GetAttribute("HT_Ultimate") ~= nil)
	then
		return
	end
	local baseFov = self._baseFov or (camera.FieldOfView - kickFov - dashFov - speedFov - pullFov)
	self._baseFov = baseFov
	speedFov = degrees
	camera.FieldOfView = baseFov + kickFov + dashFov + speedFov + pullFov
end

--- A puff of the propel's wind behind a punch thrown in the air, level with the body. It has no sound of
--- its own, because the swing has one. Only the one who threw it sees this.
function FxController:AirPunchGust(character: Model, direction: Vector3)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	if not root or direction.Magnitude < 0.01 then
		return
	end
	local size, show = MoveFxScale.ofSpeed(MoveFxConfig, root.AssemblyLinearVelocity.Magnitude)
	AirFx.gust(root.Position, direction, size, show)
end

-- The kit a body is wearing, for the looks a kit gives its ordinary moves (its own punch hit, its own
-- landing): a player's HT_Kit, or a round bot's own. Nil otherwise.
local function kitOf(character: Model?): string?
	local player = character and Players:GetPlayerFromCharacter(character)
	local kit = if player
		then player:GetAttribute("HT_Kit")
		else character
			and character:GetAttribute("HT_Kit") -- a round's bot wears its kit on its body (DummyService)
	return if typeof(kit) == "string" then kit else nil
end

-- The sound of an M1 landing: m1_hit, and for a strong hit (the launch) the finisher, with its long tail. One sound.
local function hitSound(root: BasePart, strength: number)
	Sfx.playLayered(
		if strength >= cfg.StrongHitSpeed then "m1_finish" else "m1_hit",
		root,
		M1_PITCH_VARY
	)
end

-- A kit's own uppercut that brings its own one landing sound (the Bruiser's, SoundBank bruiser_up_hit), in place
-- of m1_finish + launch. Nil for every other hit.
local function ownUpSound(attacker: Model?): string?
	if kitOf(attacker) ~= "Bruiser" then
		return nil
	end
	local anim = Knit.GetController("AnimController")
	return if anim:LastSwing(attacker) == "Uppercut" then "bruiser_up_hit" else nil
end

--- This player's own punch has just met `target` on their own screen: the hit's sound, now. HitBurst is told it was
--- heard, so the server's word doesn't play it again.
function FxController:ContactSound(target: Model, strength: number, attacker: Model?)
	local root = target:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		local own = ownUpSound(attacker)
		if own then
			Sfx.play(own, root, PITCH_VARY)
		else
			hitSound(root, strength)
		end
	end
end

--- A landed hit on the target, sending them away from the attacker. `heard`: its sound has already played.
function FxController:HitBurst(
	target: Model,
	attacker: Model?,
	strength: number,
	tip: Vector3?,
	heard: boolean?,
	soundOnly: boolean? -- the move draws its own hit (a kit's own uppercut): only the sound and the launch smoke
)
	local root = target:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not root then
		return
	end
	local away = root.CFrame.LookVector
	local attackerRoot = attacker and attacker:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if attackerRoot then
		local offset = root.Position - attackerRoot.Position
		local flat = Vector3.new(offset.X, 0, offset.Z)
		if flat.Magnitude > 0.01 then
			away = flat.Unit
		end
	end
	local strong = strength >= cfg.StrongHitSpeed
	local scale = if strong then cfg.StrongHitScale else 1
	local center = tip or root.Position - away * 0.8
	-- The hit itself. An M1 of one of the four kits lands in that kit's own look (Fx/M1/M1Play, on the victim's
	-- torso); anything else keeps the old punch spark (Fx/PunchHitFx). Cosmetic only: the hit is the same hit.
	local wears = kitOf(attacker)
	if not soundOnly and not M1Play.hit(target, attacker, strength) then
		if wears == "Frost" then
			FrostFx.punch(center, strong)
		elseif wears == "Inferno" then
			InfernoFx.punch(center, strong)
		elseif wears == "Beast" then
			BeastFx.punch(center, away, strong)
		else
			PunchHitFx.play(center, away, if strong then 1 else scale, nil, strong)
		end
	end

	local own = if soundOnly then ownUpSound(attacker) else nil
	if not heard then
		if own then
			Sfx.play(own, root, PITCH_VARY)
		else
			hitSound(root, strength)
		end
	end
	-- a strong hit's launch has its whoosh as well (a kit uppercut's own sound already carries its rush of air)
	if strong then
		if not own then
			Sfx.play("launch", root, PITCH_VARY)
		end
		-- Smoke left along the flight path, so a big launch is readable across the arena (Fx/AirFx).
		AirFx.trail(root, cfg.TrailPuffs * cfg.TrailPuffSeconds)
	end
end

--- A small puff where two characters bumped.
function FxController:BumpPuff(a: Model, b: Model, knock: number?)
	local rootA = a:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	local rootB = b:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not rootA or not rootB then
		return
	end
	-- Sized by the harder of the two knocks: a jostle is a small pop, a dash into someone a real impact.
	local share = math.clamp((knock or 20) / 60, 0.35, 1.6)
	local middle = rootA.Position:Lerp(rootB.Position, 0.5)
	-- A small plain pop between them and a small burst on the floor at their feet (Fx/AirFx,
	-- Fx/StepBurstFx).
	local _, bumpShow = MoveFxScale.ofSpeed(MoveFxConfig, knock or 20)
	AirFx.bump(middle, share, bumpShow)
	StepBurstFx.play(middle - Vector3.yAxis * (cfg.FootDrop - 1), 0.45 * share, false, bumpShow)
	Sfx.play(
		"punch_hit",
		rootA,
		PITCH_VARY,
		{ pitch = 0.75, volume = 0.35 + 0.35 * math.min(share, 1) }
	)
	Sfx.play("bump", rootA, PITCH_VARY, { volume = 3 })
	if share >= 1 then
		Sfx.play("boom_low", rootA, 0, { volume = 0.6, cut = 0.6 })
	end
	local me = Players.LocalPlayer.Character
	if me == a or me == b then
		self:CameraKick(0.25 * share)
	end
end

--- One of the barrage's punches meeting in the middle of a clash. Small and quick, and only for show.
--- `quiet`: a later pulse of the same clash; only the first one sounds, and its sound is left to ring (the owner,
--- 2026-12-11: never match the sound to the combat timings).
function FxController:ClashPulse(a: Model, b: Model, quiet: boolean?)
	local rootA = a:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	local rootB = b:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not rootA or not rootB then
		return
	end
	local middle = rootA.Position:Lerp(rootB.Position, 0.5)
	local jitter =
		Vector3.new(math.random() - 0.5, (math.random() - 0.3) * 1.2, math.random() - 0.5)
	local center = middle + jitter * 0.8
	-- Black hatch, a white-hot spot with green spikes, a small ticked ring (Fx/ClashFx).
	ClashFx.pulse(center)
	if not quiet then
		Sfx.play("bump", rootA, PITCH_VARY)
	end
end

--- A third party's punch bouncing off a clash: a hard flash where they connected, thrown back at them.
function FxController:ClashRepel(target: Model, attacker: Model)
	local rootT = target:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	local rootA = attacker:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not rootT or not rootA then
		return
	end
	local line =
		Vector3.new(rootA.Position.X - rootT.Position.X, 0, rootA.Position.Z - rootT.Position.Z)
	local back = if line.Magnitude > 0.01 then line.Unit else rootA.CFrame.LookVector
	local center = rootT.Position + back * math.min(line.Magnitude / 2, 2)
	-- White, because nobody is hurt: a cross flare, a ring with a star inside, lines thrown back
	-- (Fx/ClashFx).
	ClashFx.repel(center, back)
	Sfx.play("punch_crack", rootT, PITCH_VARY, { volume = 0.8 })
	Sfx.play("punch_hit", rootT, PITCH_VARY, { volume = 0.55 })
end

--- A hit landing on `target`'s guard: a small fan of white dashes between the two (Fx/ClashFx), with the
--- sounds a blocked hit has always had.
function FxController:BlockHit(target: Model, attacker: Model)
	local rootT = target:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	local rootA = attacker:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not rootT or not rootA then
		return
	end
	local line =
		Vector3.new(rootA.Position.X - rootT.Position.X, 0, rootA.Position.Z - rootT.Position.Z)
	local back = if line.Magnitude > 0.01 then line.Unit else rootA.CFrame.LookVector
	ClashFx.block(rootT.Position + back * math.min(line.Magnitude / 2, 2))
	Sfx.play("punch_crack", rootT, PITCH_VARY, { volume = 0.8 })
	Sfx.play("punch_hit", rootT, PITCH_VARY, { volume = 0.55 })
end

local GUARD_BREAK_TINT = Color3.fromRGB(255, 130, 160)
local GUARD_BREAK_TINT_SECONDS = 0.35
local GUARD_BREAK_DIZZY_SECONDS = 1 -- when the server sent no stun length

--- `target`'s guard has been forced open and it is stunned for `stun` seconds: the whole body blooms soft
--- pink for a moment, two thin pink-red rings show round the torso, and a yellow dizzy circle rides on the
--- head until the stun is over (Fx/ClashFx, after the owner's Type Soul reference). It has no sound of its
--- own here.
function FxController:GuardBreak(target: Model, stun: number?)
	local torso = target:FindFirstChild("Torso") or target:FindFirstChild("HumanoidRootPart")
	if not torso or not torso:IsA("BasePart") then
		return
	end
	ClashFx.guardBreak(torso.Position)
	local head = target:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		ClashFx.dizzy(head, stun or GUARD_BREAK_DIZZY_SECONDS)
	end
	local old = target:FindFirstChild("HT_GuardBreakTint")
	if old then
		old:Destroy()
	end
	local tint = Instance.new("Highlight")
	tint.Name = "HT_GuardBreakTint"
	tint.FillColor = GUARD_BREAK_TINT
	tint.FillTransparency = 0.25
	tint.OutlineTransparency = 1
	tint.DepthMode = Enum.HighlightDepthMode.Occluded
	tint.Parent = target
	TweenService:Create(
		tint,
		TweenInfo.new(GUARD_BREAK_TINT_SECONDS, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ FillTransparency = 1 }
	):Play()
	task.delay(GUARD_BREAK_TINT_SECONDS + 0.05, function()
		tint:Destroy()
	end)
end

-- A camera hit that fades to exactly nothing: a shake and a quick widen of the view. This is the only
-- thing that moves the camera for effect, and it only adds to what's there.
function FxController:CameraKick(size: number)
	local camera = workspace.CurrentCamera
	if not camera or Knit.GetController("MenuController"):GetSetting("shake") == false then
		return
	end
	-- A smaller hit never cuts a bigger one's kick short (a heavy punch felt weak whenever anything else landed).
	local last = self._kick
	if last then
		local share = math.clamp((os.clock() - last.at) / cfg.KickShakeSeconds, 0, 1)
		if size < last.size * (1 - share) * (1 - share) then
			return
		end
	end
	self._kick = { size = size, at = os.clock() }
	local name = "HT_CameraKick"
	RunService:UnbindFromRenderStep(name)
	local baseFov = self._baseFov or (camera.FieldOfView - kickFov - dashFov - speedFov - pullFov)
	self._baseFov = baseFov
	local started = os.clock()
	-- After the lock-on camera, which replaces the stock camera's view at Camera + 1.
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local share = (os.clock() - started) / cfg.KickShakeSeconds
		if share >= 1 then
			kickFov = 0
			camera.FieldOfView = baseFov + dashFov + speedFov + pullFov
			RunService:UnbindFromRenderStep(name)
			return
		end
		local left = (1 - share) * (1 - share)
		local wobble = os.clock() * 42
		camera.CFrame *= CFrame.new(
			math.sin(wobble) * size * left * cfg.KickShakeStuds,
			math.cos(wobble * 1.3) * size * left * cfg.KickShakeStuds,
			0
		)
		kickFov = cfg.KickFovPunch * size * left
		camera.FieldOfView = baseFov + kickFov + dashFov + speedFov + pullFov
	end)
end

--- THE WALL PUSH-OFF (design/push-dash-restart/wall-push-off-plan-draft.md): the local body's push dash kicked off a
--- wall at `at` (its face along `normal`), leaving along `way`, having met it at `arrival` studs/s. A soft pale ring
--- of wind lying flat on the wall beside the body, sized by the arrival (Fx/WallPushFx; its switches are in
--- MoveFxConfig), and a hard gust of sound. Only the pusher's own client sees it: the push-off has no remote.
function FxController:WallPushOff(at: Vector3, normal: Vector3, way: Vector3, arrival: number?)
	local mine = Players.LocalPlayer.Character
	local root = mine and mine:FindFirstChild("HumanoidRootPart")
	if mine and root and root:IsA("BasePart") then
		pushedOffAt[mine] = os.clock()
		local velocity = root.AssemblyLinearVelocity
		local spec = {
			at = at,
			normal = normal,
			from = root.Position,
			way = way,
			arrival = arrival or Vector3.new(velocity.X, 0, velocity.Z).Magnitude,
		}
		-- in its own thread: called from the movement step, so a cosmetic error can never stop the push-off
		task.spawn(WallPushFx.play, spec)
		Sfx.play("dash", root, PITCH_VARY, { pitch = 0.95, volume = 0.9, cut = 0.45 })
		-- the body's kick (AnimController:PushOff): the leg on the wall's side after the turn pushes; a straight
		-- reversal (the wall dead behind) pushes with the right
		local flat = Vector3.new(way.X, 0, way.Z)
		local right = if flat.Magnitude > 1e-3
			then flat.Unit:Cross(Vector3.yAxis)
			else Vector3.xAxis
		local side = if (-normal):Dot(right) >= -1e-3 then "Right" else "Left"
		Knit.GetController("AnimController"):PushOff(mine, side)
	end
	self:CameraKick(0.35)
end

--- A dash push turning hard (heading through Dash.TurnBurstDegrees inside Dash.TurnBurstSeconds, at
--- Dash.TurnBurstSpeed or more): thin white rays along the floor from the feet and dust thrown flat round them
--- (Fx/PushFloorFx). No band and no shockwave. AnimController sees the turn, for every fighter. `oldWay` is the
--- heading before the turn: a wall close along it means a bounce, which plays nothing. `_degrees` is how far it
--- turned (always about the trigger's, so it cannot grade the size).
function FxController:TurnBurst(character: Model, _degrees: number, oldWay: Vector3)
	if not switchOn(MoveFxConfig.TurnBurstOn) then
		return
	end
	if os.clock() - (pushedAt[character] or -math.huge) > MoveFxConfig.TurnAfterPushSeconds then
		return
	end
	if os.clock() - (pushedOffAt[character] or -math.huge) < MoveFxConfig.WallPushHoldsTurn then
		return -- the turn of a wall push-off, which has its own look
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local floor = FxKit.floorUnder(root.Position, 4.5, { character })
	if not floor then
		return
	end
	local before = Vector3.new(oldWay.X, 0, oldWay.Z)
	if before.Magnitude > 0.01 then
		local skip: { Instance } = CollectionService:GetTagged("HT_Combatant")
		table.insert(skip, character)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = skip
		params.IgnoreWater = true
		local wall =
			workspace:Raycast(root.Position, before.Unit * MoveFxConfig.TurnWallReach, params)
		if wall and math.abs(wall.Normal.Y) < 0.7 then
			return -- a bounce off a wall, not a turn
		end
	end
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	PushFloorFx.turn(
		floor,
		MoveFxScale.between(speed, CombatConfig.Dash.TurnBurstSpeed, MoveFxConfig.TurnFullSpeed)
	)
end

--- A body come down hard (falling at least Movement.HardLandFallSpeed): a soft white ring flat on the floor, a pale
--- splash under it and a ring of grey-white cloud placed round its edge that hangs (Fx/HardLandFx, restarted
--- 2026-12-11 from the slam in mI8kcuIM4zA; its switch is MoveFxConfig.HardLand.On), sized by the fall.
function FxController:HardLanding(character: Model, fall: number)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local _, show = MoveFxScale.ofSpeed(MoveFxConfig, fall)
	-- The floor under the body, past every fighter and effect (a landing beside someone stays on the floor);
	-- a body landing on a ledge's lip, its middle past the edge, still gets it at its feet.
	local floor = FxKit.floorUnder(root.Position, 8, { character })
		or root.Position - Vector3.yAxis * 3
	local share = MoveFxScale.between(
		fall,
		CombatConfig.Movement.HardLandFallSpeed,
		MoveFxConfig.HardLand.FullFall
	)
	task.spawn(HardLandFx.play, floor, share) -- its own thread: a fault in the look never stops the landing
	if character == Players.LocalPlayer.Character then
		self:CameraKick(0.25 * show)
	end
end

--- THE PULL-BACK: a launching hit you are in widens the view for a moment (CombatConfig.Camera.PullBack*), so the
--- throw reads at full size. Off with the screen-shake setting.
function FxController:PullBack(share: number)
	local camera = workspace.CurrentCamera
	if not camera or Knit.GetController("MenuController"):GetSetting("shake") == false then
		return
	end
	local character = Players.LocalPlayer.Character
	if
		camera.CameraType == Enum.CameraType.Scriptable
		or (character and character:GetAttribute("HT_Ultimate") ~= nil)
	then
		return
	end
	local camCfg = (CombatConfig :: any).Camera
	local seconds = camCfg.PullBackSeconds
	local peak = camCfg.PullBackFov * math.clamp(share, 0, 1.5)
	local name = "HT_PullBack"
	RunService:UnbindFromRenderStep(name)
	local baseFov = self._baseFov or (camera.FieldOfView - kickFov - dashFov - speedFov - pullFov)
	self._baseFov = baseFov
	local started = os.clock()
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local t = (os.clock() - started) / seconds
		if t >= 1 then
			pullFov = 0
			camera.FieldOfView = baseFov + kickFov + dashFov + speedFov
			RunService:UnbindFromRenderStep(name)
			return
		end
		-- out fast (the first fifth), then eased home
		local out = math.min(t / 0.2, 1)
		local back = 1 - math.max(t - 0.2, 0) / 0.8
		pullFov = peak * (1 - (1 - out) ^ 3) * back * back * (3 - 2 * back)
		camera.FieldOfView = baseFov + kickFov + dashFov + speedFov + pullFov
	end)
end

-- A map's painted ground colours (Config/GroundColours/<map>, generated by design/maps/ground_colours.py from
-- its painted floor tiles): a coarse grid for the floor and one colour per other turf part. Loaded once a map.
local groundCache: { [string]: any } = {}
local function groundColours(mapId: string): any?
	local cached = groundCache[mapId]
	if cached ~= nil then
		return cached or nil
	end
	local found: any = false
	local colourFolder = ReplicatedStorage.Shared.Config:FindFirstChild("GroundColours")
	if colourFolder then
		for _, child in colourFolder:GetChildren() do
			if child:IsA("ModuleScript") and child.Name:lower() == mapId:lower() then
				local ok, data = pcall(require, child)
				if ok then
					found = data
				end
			end
		end
	end
	groundCache[mapId] = found
	return found or nil
end

local function hexColour(data: string, at: number): Color3
	return Color3.fromRGB(
		tonumber(data:sub(at, at + 1), 16) or 0,
		tonumber(data:sub(at + 2, at + 3), 16) or 0,
		tonumber(data:sub(at + 4, at + 5), 16) or 0
	)
end

-- The painted colour of a textured map part where it was hit (a floor tile: the grid cell; another turf part:
-- its one colour), or nil when the part's map has no colours for it. The part's own Color is white then (the
-- texture carries the colour), so that would make white debris.
local function paintedColour(hit: BasePart, at: Vector3): Color3?
	local map = hit:FindFirstAncestorWhichIsA("Model")
	while map and map.Parent and map.Parent ~= workspace do
		map = map.Parent:FindFirstAncestorWhichIsA("Model")
	end
	local mapId = map and map:GetAttribute("MapId")
	if not map or type(mapId) ~= "string" then
		return nil
	end
	local data = groundColours(mapId)
	if not data then
		return nil
	end
	if hit.Name:match("^Meadow_") then
		local rel = at - map:GetPivot().Position
		local col = math.clamp(math.floor((rel.X - data.x0) / data.cell), 0, data.cols - 1)
		local row = math.clamp(math.floor((rel.Z - data.z0) / data.cell), 0, data.rows - 1)
		return hexColour(data.data, (row * data.cols + col) * 6 + 1)
	end
	local hex = data.parts[hit.Name]
	return if hex then hexColour(hex, 1) else nil
end

-- Whatever the floor is made of, so the broken pieces are visibly the same stuff. A painted map floor gives
-- its painted colour where it broke and the floor's own close-up grass detail; a plain floor has no surface to
-- show, so its pieces get rock's, which is what makes them read as broken rather than as bricks.
local function floorLook(floor: RaycastResult): (Color3, Enum.Material, Texture?)
	local hit = floor.Instance
	if hit:IsA("BasePart") then
		local painted = paintedColour(hit, floor.Position)
		if painted then
			local detail = hit:FindFirstChild("HT_GroundDetail")
			return painted,
				Enum.Material.SmoothPlastic,
				if detail and detail:IsA("Texture") then detail else nil
		end
	end
	local colour = if hit:IsA("Terrain")
		then hit:GetMaterialColor(floor.Material)
		elseif hit:IsA("BasePart") then hit.Color
		else ROCK
	local plain = floor.Material == Enum.Material.Plastic
		or floor.Material == Enum.Material.SmoothPlastic
	return colour, if plain then Enum.Material.Slate else floor.Material, nil
end

local stuckShown: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local WALL_EDGE_PROBE = 0.95 -- the rim probes look at this share of the crater's radius: its spikes' reach

-- Rays from a little off the wall into it: does `hit` stay the same face at `point`?
local function onFace(point: Vector3, normal: Vector3, params: RaycastParams): RaycastResult?
	local look = MoveFxConfig.WallStick
	local hit = workspace:Raycast(
		point + normal * look.RimProbeOut,
		-normal * (look.RimProbeOut + look.RimProbeDepth),
		params
	)
	if hit and hit.Normal:Dot(normal) > 0.8 then
		return hit
	end
	return nil
end

-- How many of the crater's eight rim points (at `radius` round `centre`) miss the wall's face.
local function rimMisses(
	centre: Vector3,
	normal: Vector3,
	up: Vector3,
	radius: number,
	params: RaycastParams
): number
	local right = up:Cross(normal)
	local misses = 0
	for i = 0, 7 do
		local angle = i * math.pi / 4
		local point = centre + (up * math.cos(angle) + right * math.sin(angle)) * radius
		if not onFace(point, normal, params) then
			misses += 1
		end
	end
	return misses
end

--- THE WALL STICK (design/push-dash-restart/wall-stick-plan-draft.md, from ox-UqSuAV4w 3:50.867-3:55.833): a knocked
--- body held in the wall it hit at `at` (the wall's face along `normal`), having met it at `speed` studs/s. The wall is
--- broken round it: a dark round crater with a ragged lip in the wall's own colour and the wall's flakes hanging in
--- the air (Fx/WallStickFx; its switch is MoveFxConfig.WallStick.On), the body pressed in by its own clip when it has
--- one (AnimController:WallStuck), a heavy thud and a camera kick. Shown once per stick, whoever says so first (the
--- body's own client at once, everyone else from the server's WallStuck).
function FxController:WallStick(character: Model, at: Vector3, normal: Vector3, speed: number?)
	local now = os.clock()
	local knock = CombatConfig.Knock
	if now - (stuckShown[character] or -math.huge) < knock.WallStickSeconds then
		return
	end
	stuckShown[character] = now
	-- the pressed-in pose: a body clip, not a look layer (skipped while it has no id)
	task.spawn(function()
		Knit.GetController("AnimController"):WallStuck(character, knock.WallStickSeconds)
	end)
	-- the look, in its own thread: a cosmetic fault never touches the hold
	task.spawn(function()
		local look = MoveFxConfig.WallStick
		if (look.On or 0) < 0.5 or normal.Magnitude < 0.5 then
			return
		end
		local n = normal.Unit
		if math.abs(n.Y) > 0.95 then
			return -- not a wall
		end
		local up = (Vector3.yAxis - n * n.Y).Unit -- world up laid flat on the wall's face
		local centre = at + up * look.Lift
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		local skip: { Instance } = CollectionService:GetTagged("HT_Combatant")
		local own = workspace:FindFirstChild("HT_WallStickFx")
		if own then
			table.insert(skip, own)
		end
		params.FilterDescendantsInstances = skip
		params.RespectCanCollide = true
		params.IgnoreWater = true
		local face = onFace(centre, n, params)
		if face then
			centre = face.Position -- on the face itself, a sloped wall's included
		end
		local size, shown = MoveFxScale.ofSpeed(
			WallStickLook.band(knock, CombatConfig.Punch, look),
			speed or knock.WallStickSpeed
		)
		-- the crater fitted above the floor (a round crater cut flat by the floor reads as a stain)
		-- (looked for just off the face, so the ray never grazes the wall)
		local floor = FxKit.floorUnder(centre + n * 0.5, 12, { character })
		local height = if floor then (centre.Y - floor.Y) / math.max(up.Y, 0.3) else nil
		local diameter = WallStickLook.fit(
			if height then height else 0,
			if height then 0 else nil,
			look.Diameter * size,
			look.FloorClear,
			look.MinDiameter
		)
		-- the rim must lie on the wall: a pillar, a wall's end or a window shrinks it once, then skips it
		if diameter and face then
			if
				rimMisses(centre, n, up, diameter / 2 * WALL_EDGE_PROBE, params) > look.RimMissMax
			then
				diameter *= look.ShrinkStep
				if
					diameter < look.MinDiameter
					or rimMisses(centre, n, up, diameter / 2 * WALL_EDGE_PROBE, params)
						> look.RimMissMax
				then
					diameter = nil
				end
			end
		elseif not face then
			diameter = nil
		end
		-- the wall's own colour, darkened by the colour rule
		local wall, textured, painted = ROCK, false, false
		if face then
			wall = floorLook(face)
			local part = face.Instance
			if part:IsA("BasePart") then
				painted = paintedColour(part, face.Position) ~= nil
				textured = part:FindFirstChildWhichIsA("Texture") ~= nil
					or part:FindFirstChildWhichIsA("Decal") ~= nil
			end
		end
		local lip, flake = WallStickFx.colours(wall, textured, painted)
		local camera = workspace.CurrentCamera
		WallStickFx.show({
			centre = centre,
			normal = n,
			up = up,
			diameter = diameter,
			size = size,
			shown = shown,
			lip = lip,
			flake = flake,
			hold = knock.WallStickSeconds,
			camera = if camera then camera.CFrame.Position else nil,
		})
	end)
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		hitSound(root, 90)
	end
	local camera = workspace.CurrentCamera
	if camera and (camera.CFrame.Position - at).Magnitude < 80 then
		self:CameraKick(0.6)
	end
end

-- The floor's grass detail on a piece's top face (or none): one Texture per pooled piece, reused.
local function dressTop(part: Part, detail: Texture?)
	local skin = part:FindFirstChild("HT_Skin") :: Texture?
	if not detail then
		if skin then
			skin.Transparency = 1
		end
		return
	end
	if not skin then
		local made = Instance.new("Texture")
		made.Name = "HT_Skin"
		made.Face = Enum.NormalId.Top
		made.Parent = part
		skin = made
	end
	local t = skin :: Texture
	t.Texture = detail.Texture
	t.StudsPerTileU, t.StudsPerTileV = detail.StudsPerTileU, detail.StudsPerTileV
	t.OffsetStudsU, t.OffsetStudsV =
		math.random() * detail.StudsPerTileU, math.random() * detail.StudsPerTileV
	t.Color3 = detail.Color3
	t.Transparency = detail.Transparency
end

local function takeRock(colour: Color3, material: Enum.Material, size: Vector3): Part
	local part = table.remove(rockPool)
	if not part then
		part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		part.Parent = folder
	end
	local rock = part :: Part
	rock.Color = colour
	rock.Material = material
	rock.Size = size
	rock.Transparency = 0
	return rock
end

local function dropRock(part: Part)
	part.CFrame = PARK_POSITION
	if #rockPool < cfg.PoolLimit then
		table.insert(rockPool, part)
	else
		part:Destroy()
	end
end

-- The floor breaking: a dark hole, cracks running out of it, slabs bursting up around it and chunks thrown
-- into the air. Anchored and moved by hand, so none of it can touch anyone or settle somewhere odd.
local function breakFloor(floor: RaycastResult, grow: number?)
	local s = grow or 1
	local colour, material, detail = floorLook(floor)
	local dark = colour:Lerp(BLACK, DARK_SHARE)
	local up = floor.Normal
	local side = up:Cross(Vector3.xAxis)
	if side.Magnitude < 0.01 then
		side = up:Cross(Vector3.zAxis)
	end
	side = side.Unit
	local base = CFrame.fromMatrix(floor.Position, side, up, side:Cross(up))
	local plan = GroundBreak.plan(cfg :: any, math.random)

	local marks: { { part: Part, delay: number } } = {}
	local function lay(mark: GroundBreak.Mark, height: number)
		local part = takeRock(
			dark,
			Enum.Material.SmoothPlastic,
			Vector3.new(mark.length * s, 0.04, mark.width * s)
		)
		dressTop(part, nil)
		part.CastShadow = false
		part.Transparency = 1
		part.CFrame = base
			* CFrame.new(mark.x * s, height, mark.z * s)
			* CFrame.Angles(0, -mark.angle, 0)
		table.insert(marks, { part = part, delay = mark.delay })
	end
	for _, pit in plan.pits do
		lay(pit, 0.03)
	end
	for _, crack in plan.cracks do
		lay(crack, 0.05)
	end

	local slabs = {}
	for _, slab in plan.slabs do
		local part = takeRock(
			colour:Lerp(BLACK, slab.dark),
			material,
			Vector3.new(slab.length * s, cfg.GroundSlabThickness * s, slab.width * s)
		)
		dressTop(part, detail)
		part.CastShadow = true
		-- The outer end lifts: the rim of a hole, pushed up from underneath.
		table.insert(slabs, {
			part = part,
			turn = CFrame.Angles(0, -slab.angle, 0) * CFrame.Angles(0, 0, slab.tilt),
			x = slab.x * s,
			z = slab.z * s,
			high = math.sin(slab.tilt) * slab.length * s * 0.3,
			low = -(slab.length * s / 2 + cfg.GroundSlabThickness * s),
		})
	end

	local chunks = {}
	for _, chunk in plan.chunks do
		local size = Vector3.new(chunk.sizeX, chunk.sizeY, chunk.sizeZ) * s
		local part = takeRock(colour:Lerp(BLACK, chunk.dark), material, size)
		dressTop(part, detail)
		part.CastShadow = true
		table.insert(chunks, { part = part, chunk = chunk, size = size })
	end

	local started = os.clock()
	local connection: RBXScriptConnection
	local function step()
		local t = os.clock() - started
		if t >= cfg.GroundBreakSeconds then
			connection:Disconnect()
			for _, mark in marks do
				dropRock(mark.part)
			end
			for _, slab in slabs do
				dropRock(slab.part)
			end
			for _, chunk in chunks do
				dropRock(chunk.part)
			end
			return
		end
		local fade = GroundBreak.markFade(cfg :: any, t)
		for _, mark in marks do
			mark.part.Transparency = if t < mark.delay
				then 1
				else MARK_SOLID + (1 - MARK_SOLID) * fade
		end
		local share = GroundBreak.slabShare(cfg :: any, t)
		for _, slab in slabs do
			slab.part.CFrame = base
				* CFrame.new(slab.x, slab.low + (slab.high - slab.low) * share, slab.z)
				* slab.turn
		end
		for _, item in chunks do
			local chunk = item.chunk
			local x, y, z, tumble, scale = GroundBreak.chunkAt(cfg :: any, chunk, t)
			if scale < 1 then
				item.part.Size = item.size * math.max(scale, 0.05)
			end
			item.part.CFrame = base
				* CFrame.new(x * s, y * s, z * s)
				* CFrame.Angles(chunk.spinX * tumble, chunk.spinY * tumble, chunk.spinZ * tumble)
		end
	end
	connection = RunService.Heartbeat:Connect(step)
	step()
end

--- The spring of a jump: the floor breaks under the feet, and smoke and dust burst out around them in a
--- ring, drifting up and fading. With no floor within `floorReach`, it's only the smoke.
--- A kicked body hitting the floor: the floor breaks up (the same rocks and cracks as a jump's push-off)
--- and an explosion goes off on it (Fx/StepBurstFx, heavy). `at` is where the SERVER saw them land: this
--- client sees other bodies a moment late, so at the moment the news arrives the body can still look
--- well up in the air here, and looking for floor under it would find none. Nothing happens with no
--- floor in reach, such as past the platform's edge. `power` is the kick's strength, about 0.5 to 1.3.
function FxController:GroundBlast(body: Model, at: Vector3, power: number)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore: { Instance } = CollectionService:GetTagged("HT_Combatant")
	table.insert(ignore, body)
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true
	local floor = workspace:Raycast(
		at + Vector3.yAxis * 4,
		Vector3.new(0, -(cfg.GroundBlastReach + 4), 0),
		params
	)
	if floor then
		breakFloor(floor, cfg.GroundBreakBlastScale)
		StepBurstFx.play(
			floor.Position + Vector3.yAxis,
			0.75 * cfg.GroundBlastScale * math.max(power, 0.6),
			true
		)
	end
end

--- A body an uppercut has thrown: a wide streak behind it for the first of its arc.
function FxController:LaunchTrail(target: Model)
	local torso = target:FindFirstChild("Torso") or target:FindFirstChild("HumanoidRootPart")
	if torso and torso:IsA("BasePart") then
		local upper = GameConfig.Uppercut
		AirFx.ribbon(torso, upper.TrailSeconds, upper.TrailWidth, 0.45)
	end
end

local SWING_RIBBON_LIFE = 0.1 -- seconds each bit of a swing's ribbon lasts (the reference erases it in 4 to 6 frames)
-- Each body has ONE swing voice: a new swing cuts off what is left of the one before (a punch taken back for an
-- uppercut or a dash punch, the tail of the string's last swing), as each of the ultimate's punches cuts off the last
-- (Fx/UltimateFx). The cut is a short fade, not a dead stop, so it never clicks.
local swingVoices: { [Model]: Sound? } = setmetatable({}, { __mode = "k" }) :: any
local SWING_CUT_SECONDS = 0.06

--- A swing: its sound, played as soon as the punch starts, and the ribbon its fist or foot leaves in
--- the air (Fx/SwingTrailFx). The spark is kept for punches that land (HitBurst). `weight` (Core/SwingSound) says
--- which ONE sound it makes (light, finish or heavy); left out, it is a light one.
function FxController:Swing(character: Model, weight: SwingSound.Weight?)
	local anim = Knit.GetController("AnimController")
	-- An M1 of one of the four kits shows its own windup tell and, at the strike, its own swing (Fx/M1/M1Play);
	-- any other swing (the kits' specials) keeps the old ribbon.
	local kitM1 = M1Play.swingStart(character, anim)
	local arm = if kitM1 then nil else anim:SwingArm(character)
	-- A kit weapon the clips move (the katana, the greataxe) is in the right hand: its own tip draws the ribbon.
	if arm and arm.Name == "Right Arm" then
		for _, child in character:GetChildren() do
			if child:IsA("BasePart") and child:FindFirstChild("HT_WeaponJoint") then
				arm = child
				break
			end
		end
	end
	if arm then
		local punch = GameConfig.Punch
		SwingTrailFx.play(
			arm,
			punch.Windup + punch.ActiveSeconds + cfg.FistTrailSeconds,
			SWING_RIBBON_LIFE,
			punch.Windup
		)
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if root then
		-- ONE sound per swing (the owner, 2026-12-07: "Yes, one swing"); until then every punch layered both.
		-- Heavy (the string's last punch, the moves and the skills): the owner's heavy woosh, at the pitch they picked
		-- it at (it had been played at 0.88). Light (the string's first punches): the old punch swing, as it was,
		-- until a light swing is picked for it.
		Sfx.fadeOut(swingVoices[character], SWING_CUT_SECONDS)
		-- The light swing is the owner's pick at pitch 1 (2026-12-11). The string's last punch plays the same sound at
		-- pitch 0.85 ("also pretty good, for heavier hitting") and a little louder; the heavy woosh is for the special
		-- heavy punches only (Core/SwingSound).
		local voice = if weight == "heavy"
			then Sfx.play("swing_heavy", root, PITCH_VARY, { volume = 0.5 })
			elseif weight == "finish" then Sfx.play(
				"punch_swing",
				root,
				PITCH_VARY,
				{ pitch = 0.85, volume = 0.7 }
			)
			else Sfx.play("punch_swing", root, PITCH_VARY, { pitch = 1, volume = 0.55 })
		swingVoices[character] = voice
	end
end

-- THE KITS' SKILLS (Config/Abilities.KitMoves and KitSwings; Fx/InfernoFx, FrostFx, BeastFx, DragonFx,
-- BruiserFx, TricksterFx, and Fx/SkillFx for the Cyclone and the Uppercut). Unlike the rest of the
-- game's effects these are big and coloured: the user asked for that on 2026-11-15.

local function flatLookOf(root: BasePart): Vector3
	return FxKit.flat(root.CFrame.LookVector)
end

-- Calls `callback` with the floor point under `root` once it comes back down, for a leap's landing.
local function whenLanded(character: Model, root: BasePart, callback: (at: Vector3) -> ())
	task.spawn(function()
		local started = os.clock()
		task.wait(0.25)
		while character.Parent and root.Parent and os.clock() - started < 2.5 do
			if root.AssemblyLinearVelocity.Y <= 1 then
				local at = FxKit.floorUnder(root.Position, 3.8)
				if at then
					callback(at)
					return
				end
			end
			task.wait(0.03)
		end
	end)
end

--- A kit's mobility skill starting on `character` (Blastoff, Frostbite, Pounce, Ascend, Charge,
--- Flip). `direction` is the way it goes; without it (someone else's: only that it started is known)
--- it is read off their body.
function FxController:KitMove(character: Model, skillId: string, direction: Vector3?, _foe: Model?)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	local move = (Abilities.KitMoves :: any)[skillId]
	if not root or not move then
		return
	end
	local way = direction
	if not way or way.Magnitude < 0.01 then
		local moving = root.AssemblyLinearVelocity
		local level = Vector3.new(moving.X, 0, moving.Z)
		way = if level.Magnitude > 4 then level.Unit else flatLookOf(root)
	end
	local mine = character == Players.LocalPlayer.Character
	if skillId == "Blastoff" then
		InfernoFx.blastoff(root, way)
		Sfx.play("boom_mid", root, 0, { pitch = 1.25, volume = 0.9, cut = 0.6 })
		Sfx.play("ground_break", root, PITCH_VARY, { pitch = 1.1, volume = 0.8 })
		Sfx.play("dash", root, PITCH_VARY, { pitch = 0.75, volume = 0.9, cut = 0.5 })
		if mine then
			self:CameraKick(0.5)
		end
	elseif skillId == "Frostbite" then
		FrostFx.frostbite(root, way, move.Seconds)
		Sfx.play("ice_whoosh", root, PITCH_VARY, { pitch = 0.9, volume = 1 })
		Sfx.play("ice_shatter", root, PITCH_VARY, { pitch = 1.5, volume = 0.5, cut = 0.5 })
		Sfx.play("dash", root, PITCH_VARY, { pitch = 1.4, volume = 0.6, cut = 0.6 })
		Sfx.play("propel", root, PITCH_VARY, { pitch = 1.25, volume = 0.45 })
	elseif skillId == "Charge" then
		BruiserFx.charge(root, way, move.Seconds)
		Sfx.play("dash", root, PITCH_VARY, { pitch = 0.7, volume = 0.9, cut = 0.5 })
		Sfx.play("bump", root, 0, { pitch = 0.7, volume = 0.7 })
	elseif skillId == "Pounce" then
		-- The landing's slam is shown when the server says it landed (KitLanded), so it is no plain hard landing.
		Knit.GetController("AnimController"):OwnLanding(character)
		BeastFx.pounce(root, way, 0.5)
		Sfx.play("swing_heavy", root, PITCH_VARY, { pitch = 1.2, volume = 0.8 })
		Sfx.play("propel", root, PITCH_VARY, { pitch = 0.9, volume = 0.6 })
	elseif skillId == "Flip" then
		Knit.GetController("AnimController"):OwnLanding(character) -- it lands with its own look (TricksterFx.land)
		TricksterFx.flip(root, 0.5)
		Sfx.play("dash", root, PITCH_VARY, { pitch = 1.6, volume = 0.7, cut = 0.35 })
		whenLanded(character, root, function(at)
			TricksterFx.land(at)
		end)
	elseif skillId == "Ascend" then
		DragonFx.ascend(root, 0.6)
		local torso = character:FindFirstChild("Torso")
		AirFx.ribbon(if torso and torso:IsA("BasePart") then torso else root, 0.6, 2.4, 0.35)
		Sfx.play("launch", root, PITCH_VARY, { volume = 0.8 })
		Sfx.play("propel", root, PITCH_VARY, { pitch = 0.8, volume = 0.6 })
	end
	if mine and move.Kind == "burst" then
		self:DashZoom(move.Seconds, 0)
	end
end

--- A leaping kit skill came down and slammed (the server's word: the Beast's Pounce).
function FxController:KitLanded(character: Model, skillId: string)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or skillId ~= "Pounce" then
		return
	end
	local at = FxKit.floorUnder(root.Position, 8) or root.Position - Vector3.yAxis * 3
	BeastFx.slam(at)
	Sfx.play("ground_break", root, PITCH_VARY, { pitch = 0.9, volume = 1 })
	Sfx.play("boom_low", root, 0, { pitch = 1.2, volume = 0.8, cut = 0.5 })
	Sfx.play("punch_crack", root, PITCH_VARY, { pitch = 0.8, volume = 1 })
	if character == Players.LocalPlayer.Character then
		self:CameraKick(0.55)
	end
end

--- A kit attack skill that lands away from its caster was just thrown (the server's word: the
--- Inferno's Meteor), and will land at `position`.
function FxController:KitCast(attacker: Model, side: string, position: Vector3)
	local swing = (Abilities.KitSwings :: any)[side]
	local cast = swing and swing.Cast
	if side ~= "Meteor" or not cast then
		return
	end
	InfernoFx.meteor(position, swing.Windup, cast.Fall, cast.Radius)
	local root = attacker:FindFirstChild("HumanoidRootPart")
	local seconds = swing.Windup + cast.Fall
	if root then
		Sfx.play("dash_charge", root, 0, { pitch = 0.8, volume = 0.7, cut = seconds })
	end
	task.delay(seconds * FxKit.slowness(), function()
		-- The blast is heard where it lands: a short-lived anchor for the sounds.
		local anchor = Instance.new("Attachment")
		anchor.WorldPosition = position
		anchor.Parent = workspace.Terrain
		game:GetService("Debris"):AddItem(anchor, 4)
		Sfx.play("boom_low", anchor, 0, { pitch = 0.9, volume = 1.2, cut = 0.9 })
		Sfx.play("boom_mid", anchor, 0, { pitch = 1, volume = 1, cut = 0.8 })
		Sfx.play("ground_break", anchor, PITCH_VARY, { pitch = 0.8, volume = 1.1 })
		local mine = Players.LocalPlayer.Character
		local myRoot = mine and mine:FindFirstChild("HumanoidRootPart")
		if myRoot and myRoot:IsA("BasePart") and (myRoot.Position - position).Magnitude <= 60 then
			self:CameraKick(0.8)
		end
	end)
end

-- Each character's latest kit swing, so a swing that was cancelled or replaced never shows its strike.
local swingTokens: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

--- A kit's attack skill starting on `character` (side = its skill id; and the Cyclone): what shows
--- through the windup now, and its strike when the windup is over, hit or miss, unless
--- KitSwingCancel is called first. Any other side does nothing. (The Meteor is shown from KitCast.)
function FxController:KitSwing(character: Model, side: string)
	local swing = (Abilities.KitSwings :: any)[side]
		or (if side == "Cyclone" then Abilities.Cyclone else nil)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	if not swing or not root then
		return
	end
	local token = (swingTokens[character] or 0) + 1
	swingTokens[character] = token
	local arm = Knit.GetController("AnimController"):SwingArm(character) :: BasePart?
	local look = flatLookOf(root)
	local fist = if arm
		then (arm.CFrame * CFrame.new(0, -arm.Size.Y / 2, 0)).Position
		else root.Position + look * 1.5
	local mouth = root.Position + Vector3.yAxis * 1.4 + look * 1.4

	-- Through the windup.
	if side == "Glacier" then
		FrostFx.windup(root, arm, look, swing.Windup)
	elseif side == "Frenzy" then
		BeastFx.glint(fist)
	elseif side == "Breath" then
		DragonFx.windup(mouth)
	elseif side == "Slam" then
		BruiserFx.windup(root.Position + Vector3.yAxis * 3.2 + look * 0.8)
	elseif side == "Backfist" then
		TricksterFx.glint(fist)
	end
	if swing.Windup >= 0.3 and side ~= "Meteor" then
		Sfx.play("dash_charge", root, 0, { pitch = 1.1, volume = 0.5, cut = swing.Windup })
	end

	-- The strike.
	local slow = FxKit.slowness()
	task.delay(swing.Windup * slow, function()
		if swingTokens[character] ~= token or not root.Parent or not character.Parent then
			return
		end
		local way = flatLookOf(root)
		local kick = 0
		if side == "Glacier" then
			FrostFx.strike(root, way)
			Sfx.play("ice_shatter", root, PITCH_VARY, { pitch = 0.8, volume = 1.2 })
			Sfx.play("ground_break", root, PITCH_VARY, { pitch = 1.2, volume = 0.9 })
			Sfx.play("boom_low", root, 0, { pitch = 1.3, volume = 0.6, cut = 0.5 })
			kick = 0.4
		elseif side == "Frenzy" then
			-- Four swipes, as the server throws four hits; each faces wherever the body faces by then.
			local cast = swing.Cast
			for index = 1, cast.Hits do
				task.delay((index - 1) * cast.Every * slow, function()
					if swingTokens[character] ~= token or not root.Parent then
						return
					end
					local last = index == cast.Hits
					BeastFx.swipe(root, flatLookOf(root), index, last)
					Sfx.play(
						"punch_swing",
						root,
						PITCH_VARY,
						{ pitch = if last then 1.1 else 1.5, volume = if last then 1.1 else 0.8 }
					)
					if last then
						Sfx.play("swing_heavy", root, PITCH_VARY, { pitch = 1.1, volume = 0.9 })
					end
				end)
			end
			kick = 0.25
		elseif side == "Breath" then
			DragonFx.strike(root.Position + Vector3.yAxis * 1.4 + way * 1.4, way, swing.Range)
			Sfx.play("boom_low", root, 0, { pitch = 1.4, volume = 0.8, cut = 0.6 })
			Sfx.play("launch", root, PITCH_VARY, { volume = 0.7 })
			kick = 0.45
		elseif side == "Slam" then
			local ground = BruiserFx.strike(root)
			if ground then
				self:GroundBlast(character, ground, 0.7)
			end
			Sfx.play("ground_break", root, PITCH_VARY, { volume = 1 })
			Sfx.play("boom_low", root, 0, { pitch = 1, volume = 0.9, cut = 0.7 })
			kick = 0.6
		elseif side == "Backfist" then
			TricksterFx.strike(root, way)
			Sfx.play("punch_swing", root, PITCH_VARY, { pitch = 1.6, volume = 0.9 })
			kick = 0.2
		elseif side == "Cyclone" then
			SkillFx.cycloneStrike(root, swing.Range)
			Sfx.play("propel", root, PITCH_VARY, { pitch = 1.2, volume = 0.7 })
			kick = 0.25
		end
		if kick > 0 and character == Players.LocalPlayer.Character then
			self:CameraKick(kick)
		end
	end)
end

--- The Boxer's Barrage landing: ONE recording of a run of punches (SoundBank boxer_barrage), from the attacker, left
--- to ring over the whole barrage. Called on the run's first hit only.
function FxController:BarrageSound(attacker: Model)
	local root = attacker:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		Sfx.play("boxer_barrage", root)
	end
end

--- That character's kit swing was refused or beaten: its strike is not shown.
function FxController:KitSwingCancel(character: Model)
	swingTokens[character] = (swingTokens[character] or 0) + 1
end

--- A kit's attack skill landing on `target` (side = its skill id), in its kit's look, in place of the
--- ordinary hit. `quiet`: a later hit of the same run (Core/SoundBeat), drawn but not sounded.
function FxController:KitHit(
	target: Model,
	attacker: Model?,
	side: string,
	strength: number,
	quiet: boolean?
)
	local root = target:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if not root then
		return
	end
	local away = root.CFrame.LookVector
	local attackerRoot = attacker and attacker:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked just below)
	if attackerRoot then
		local offset = root.Position - attackerRoot.Position
		local flat = Vector3.new(offset.X, 0, offset.Z)
		if flat.Magnitude > 0.01 then
			away = flat.Unit
		end
	end
	if side == "Meteor" then
		InfernoFx.hit(root, away)
	elseif side == "Glacier" then
		FrostFx.hit(root, away)
	elseif side == "Frenzy" then
		BeastFx.hit(root, away)
	elseif side == "Breath" then
		DragonFx.hit(root, away)
	elseif side == "Slam" then
		BruiserFx.hit(root, away)
	elseif side == "Backfist" then
		TricksterFx.hit(root, away)
	else
		self:HitBurst(target, attacker, strength, nil, quiet)
		return
	end
	-- The same finisher as a string's launching hit (m1_finish), and the launch's whoosh.
	if not quiet then
		Sfx.playLayered("m1_finish", root, M1_PITCH_VARY)
		Sfx.play("launch", root, PITCH_VARY)
	end
	-- Smoke left along the flight path, so the throw is readable across the arena.
	AirFx.trail(root, cfg.TrailPuffs * cfg.TrailPuffSeconds)
	local mine = Players.LocalPlayer.Character
	if mine and (mine == target or mine == attacker) then
		self:CameraKick(0.45)
	end
end

--- Whether `attacker`'s uppercut has its own look in place of the shared column and the M1 burst (Fx/BruiserUpFx).
function FxController:OwnUppercut(attacker: Model?): boolean
	return kitOf(attacker) == "Bruiser"
end

--- An uppercut's wind-up on `character`, over `windup` seconds: only a kit with its own uppercut shows one.
function FxController:UppercutWindup(character: Model, windup: number?)
	if not self:OwnUppercut(character) then
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		local arm = Knit.GetController("AnimController"):SwingArm(character) :: BasePart?
		BruiserUpFx.windup(root, arm, windup or GameConfig.Uppercut.Windup)
	end
end

--- The Uppercut landing on `target`: a column over the ordinary hit (Fx/SkillFx), or the attacker's kit's own
--- uppercut (Fx/BruiserUpFx), which replaces the ordinary hit's look as well.
function FxController:UppercutHit(target: Model, attacker: Model?)
	local root = target:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		if self:OwnUppercut(attacker) then
			local from = attacker and attacker:FindFirstChild("HumanoidRootPart")
			BruiserUpFx.hit(root, if from and from:IsA("BasePart") then from else nil)
		else
			SkillFx.uppercutHit(root)
		end
		local mine = Players.LocalPlayer.Character
		if mine then
			local myRoot = mine:FindFirstChild("HumanoidRootPart")
			if
				myRoot
				and myRoot:IsA("BasePart")
				and (myRoot.Position - root.Position).Magnitude <= cfg.KickShakeRange
			then
				self:CameraKick(0.4)
			end
		end
	end
end

function FxController:KnitInit()
	task.spawn(InfernoFx.preload)
	task.spawn(FrostFx.preload)
	task.spawn(BeastFx.preload)
	-- (the archived Dragon, Bruiser and Trickster effects are made if they are ever needed)
	task.spawn(SkillFx.preload, Abilities.Cyclone.Range)
	local made = Instance.new("Folder")
	made.Name = "HT_Fx"
	made.Parent = workspace
	folder = made
	task.spawn(Sfx.preload)
	task.spawn(PunchHitFx.preload)
	task.spawn(StepBurstFx.preload)
	task.spawn(ClashFx.preload)
	task.spawn(AirFx.preload)
	task.spawn(HardLandFx.preload)
	task.spawn(PushFloorFx.preload)
	task.spawn(WallPushFx.preload)
	task.spawn(WallStickFx.preload)
	task.spawn(DrawnImpact.preload) -- the ultimate's drawn impact frames (kits-8c: first-shown images drew blank)
end

-- Smoke at the feet of anyone drifting in a propel: moving fast with the body pointing away from
-- travel. Ordinary turns and hits never make it. Facing and velocity already reach every client, and
-- so does the gust that marks a propel's start, so this needs no remote of its own.
local function driftSmoke(character: Model)
	if os.clock() >= (propelEnds[character] or 0) then
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart? -- lihfolk-ignore: findfirstchild-chain (a type cast, nil-checked on the next line)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not root or not humanoid or humanoid:GetState() == Enum.HumanoidStateType.Freefall then
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local flat = Vector3.new(velocity.X, 0, velocity.Z)
	local speed = flat.Magnitude
	if speed < cfg.DriftPuffMinSpeed then
		return
	end
	local look = root.CFrame.LookVector
	local face = Vector3.new(look.X, 0, look.Z)
	if
		face.Magnitude < 0.01
		or face.Unit:Dot(flat.Unit) > math.cos(math.rad(cfg.DriftPuffMinSlip))
	then
		return
	end
	local feet = root.Position - Vector3.yAxis * cfg.FootDrop
	local puffSize, puffShow = MoveFxScale.ofSpeed(MoveFxConfig, speed)
	AirFx.puff(feet + Vector3.yAxis * 0.5, -flat.Unit, puffSize, puffShow)
end

function FxController:KnitStart()
	do
		local menu = Knit.GetController("MenuController")
		FxKit.setFull(menu:GetSetting("effects") ~= false)
		menu.SettingChanged:Connect(function(id: string, on: boolean)
			if id == "effects" then
				FxKit.setFull(on)
			end
		end)
	end
	-- STUDIO ONLY: the M1 effects' review (design/kits/m1_vfx_blueprint_v1.md section 9.2). Setting the local
	-- player's attribute HT_M1Preview to "side|step|charge|target|nonce" plays that M1 on our own character exactly as a
	-- real one goes (the clip, the swing at its strike, the hit on the named model at the strike) without the server.
	-- Never runs outside Studio.
	if game:GetService("RunService"):IsStudio() then
		local me = Players.LocalPlayer
		me:GetAttributeChangedSignal("HT_M1Preview"):Connect(function()
			local value = me:GetAttribute("HT_M1Preview")
			local character = me.Character
			if type(value) ~= "string" or value == "" or not character then
				return
			end
			local side, step, charge, targetName =
				string.match(value, "^([^|]*)|([^|]*)|([^|]*)|?([^|]*)")
			local anim = Knit.GetController("AnimController")
			anim:SetCharge(character, tonumber(charge) or 0)
			-- (an empty field matches as "", not nil)
			local swingSide = if side and side ~= "" then side else "Right"
			anim:PlaySwing(character, swingSide, nil, tonumber(step))
			-- the same one swing sound a real one makes (Core/SwingSound)
			self:Swing(
				character,
				SwingSound.weight(swingSide, tonumber(step), GameConfig.Punch.ComboHits)
			)
			local target = targetName
				and targetName ~= ""
				and workspace:FindFirstChild(targetName, true)
			anim:AtStrike(character, function()
				if target and target:IsA("Model") then
					self:HitBurst(target, character, 40, nil)
				end
				-- HT_FxFreezeAfter: the effects stop that long after the strike, to be photographed still
				local after = me:GetAttribute("HT_FxFreezeAfter")
				if type(after) == "number" then
					task.delay(after, function()
						local fxFolder = workspace:FindFirstChild("HT_Fx")
						for _, item in if fxFolder then fxFolder:GetDescendants() else {} do
							if item:IsA("ParticleEmitter") then
								item.TimeScale = 0.001
							end
						end
					end)
				end
			end)
		end)
	end
	-- The M1 effects' textures, loaded now so the first hit does not pop in.
	task.spawn(function()
		local holders = {}
		for _, id in M1Play.textures() do
			local holder = Instance.new("Decal")
			holder.Texture = id
			table.insert(holders, holder)
		end
		for _, id in KitFx.textures() do
			local holder = Instance.new("Decal")
			holder.Texture = id
			table.insert(holders, holder)
		end
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(holders)
		end)
	end)
	-- Frozen and thawed (the Frost kit's Frostbite; StatusService decides both).
	task.spawn(function()
		local frozen = Net.client("Frozen")
		if frozen then
			frozen.OnClientEvent:Connect(function(character: any, seconds: any)
				if
					typeof(character) == "Instance"
					and character:IsA("Model")
					and typeof(seconds) == "number"
				then
					FrostFx.freeze(character, seconds)
					local root = character:FindFirstChild("HumanoidRootPart")
					if root then
						Sfx.play(
							"ice_shatter",
							root,
							PITCH_VARY,
							{ pitch = 1.3, volume = 0.9, cut = 0.8 }
						)
						Sfx.play("punch_crack", root, PITCH_VARY, { pitch = 1.6, volume = 0.7 })
					end
				end
			end)
		end
		-- THE WALL STICK, for everyone else. The body's own client has already shown it, so its own body's broadcast
		-- is ignored (no timing can show it twice). Anyone else's is shown when this viewer's copy of the body reaches
		-- the wall (it lags the server's), behind the body as this viewer sees it.
		local wallStuck = Net.client("WallStuck")
		if wallStuck then
			wallStuck.OnClientEvent:Connect(
				function(character: any, at: any, normal: any, speed: any)
					if
						typeof(character) ~= "Instance"
						or not character:IsA("Model")
						or typeof(at) ~= "Vector3"
						or typeof(normal) ~= "Vector3"
						or normal.Magnitude < 0.5
						or character == Players.LocalPlayer.Character
					then
						return
					end
					local knock = CombatConfig.Knock
					local arriving = if type(speed) == "number" and speed == speed
						then math.clamp(speed, 0, 200)
						else knock.WallStickSpeed
					local n = normal.Unit
					local started = os.clock()
					while os.clock() - started < 0.35 do
						local root = character:FindFirstChild("HumanoidRootPart")
						if not root or not root:IsA("BasePart") or not character.Parent then
							break
						end
						local off = (root.Position - at):Dot(n)
						if off <= knock.WallStickGap + 0.6 then
							at = root.Position - n * off
							break
						end
						task.wait()
					end
					if character.Parent then
						self:WallStick(character, at, normal, arriving)
					end
				end
			)
		end
		local landed = Net.client("KitLanded")
		if landed then
			landed.OnClientEvent:Connect(function(character: any, skillId: any)
				if
					typeof(character) == "Instance"
					and character:IsA("Model")
					and typeof(skillId) == "string"
				then
					self:KitLanded(character, skillId)
				end
			end)
		end
		local cast = Net.client("KitCast")
		if cast then
			cast.OnClientEvent:Connect(function(attacker: any, side: any, position: any)
				if
					typeof(attacker) == "Instance"
					and attacker:IsA("Model")
					and typeof(side) == "string"
					and typeof(position) == "Vector3"
				then
					self:KitCast(attacker, side, position)
				end
			end)
		end
		local thawed = Net.client("Thawed")
		if thawed then
			thawed.OnClientEvent:Connect(function(character: any, broken: any)
				if typeof(character) == "Instance" and character:IsA("Model") then
					FrostFx.thaw(character, broken == true)
					local root = character:FindFirstChild("HumanoidRootPart")
					if root and broken == true then
						Sfx.play("ice_shatter", root, PITCH_VARY, { pitch = 1.05, volume = 1.2 })
						Sfx.play("punch_crack", root, PITCH_VARY, { pitch = 1.3, volume = 0.9 })
					end
				end
			end)
		end
	end)
	local last = 0
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		if now - last < cfg.DriftPuffEvery then
			return
		end
		last = now
		for _, player in Players:GetPlayers() do
			local character = player.Character
			if character then
				driftSmoke(character)
			end
		end
	end)
end

return FxController
