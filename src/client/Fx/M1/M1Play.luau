--!strict
-- M1Play - when and where each kit's M1 effects play (design/kits/m1_vfx_blueprint_v1.md section 4). M1Fx builds the
-- emitters; the kit modules (M1Boxer, Fx/Kits/KitM1Sets) say what they are; this works out the
-- anchors from the live bodies and calls them at the right moments:
--   swingStart  the windup tell, from the swing's start (FxController:Swing, right after AnimController:PlaySwing)
--   strike      the swing, at the clip's strike marker (AnimController:AtStrike); a cancelled swing never strikes
--   hit         the hit on contact (FxController:HitBurst), on the victim's torso
-- Every client plays them for every fighter. A body with no kit throws the shared hooks: the Boxer's look.

local RunService = game:GetService("RunService")

local FxKit = require(script.Parent.Parent.FxKit)
local KitModels = require(script.Parent.Parent.KitModels)
local M1Fx = require(script.Parent.M1Fx)

local KITS: { [string]: any } = {
	Boxer = require(script.Parent.M1Boxer),
}
-- The remade elemental kits (Fx/Kits/KitM1Sets): fist kits like the Boxer, each in its own element. Whoever wears
-- one throws its set on the boxer's clips today, and on the kit's own clips once they exist (M1Fx.Clips names them).
for kitId, set in require(script.Parent.Parent.Kits.KitM1Sets) :: any do
	KITS[kitId] = set
end

-- The kit a fighter wears (a player's HT_Kit), for the fist kits that share the boxer's clips.
local function wornKit(model: Model): string?
	local player = game:GetService("Players"):GetPlayerFromCharacter(model)
	local kit = if player then player:GetAttribute("HT_Kit") else model:GetAttribute("HT_Kit") -- a round's bot wears its kit on its body (DummyService)
	return if typeof(kit) == "string" then kit else nil
end

local LateHit = require(game:GetService("ReplicatedStorage").Shared.Core.LateHit)

local M1Play = {}
M1Play.Kits = KITS

local UP = Vector3.new(0, 1, 0)
-- The hit is centred this many torso heights in front of the torso's front face, toward the attacker.
local HIT_STANDOFF = 0.35
-- A fist's point: this far past the arm's end, outside the glove.
local FIST_REACH = 0.45

type Record = {
	kit: string,
	clip: string,
	step: number?, -- its place in the chain, when the caller knows it (M1Play.step)
	finisher: boolean,
	charge: number,
	windup: { ParticleEmitter }?,
	limb: BasePart?, -- the limb AnimController says is striking (an arm, or a leg on a kick)
	struckAt: number?, -- when the strike marker fired; the ribbon stops just after
	tipVel: Vector3?, -- how the striking limb's tip was last moving against the body, studs a second, world axes
	ribbon: boolean?, -- this swing is drawn by a ribbon (the kit has `trail`), so the old swing layers stay out
	at: number,
}

local records: { [Model]: Record } = setmetatable({}, { __mode = "k" }) :: any

local function rootOf(model: Model): BasePart?
	local root = model:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function opts(
	_kit: any,
	unit: number,
	finisher: boolean,
	charge: number,
	ending: number,
	name: string
): any
	local scale, countScale, hot = M1Fx.scaling(finisher, charge)
	return {
		unit = unit,
		scale = scale,
		countScale = countScale,
		hot = hot,
		finisher = finisher or charge >= 0.5,
		spinSign = 1,
		ending = ending,
		name = name,
		quality = FxKit.QUALITY,
	}
end

-- ---- the swing ribbon -------------------------------------------------------------------------------------------
-- A swing is DRAWN BY THE FIST'S OWN MOTION (plan agreed with the owner 2026-12-05). Until then every swing layer was
-- emitted in one instant at the strike marker, which is the contact: nothing showed while the arm travelled, and then a
-- clump appeared at the fist when it was already out. The owner: the swing effects "look terrible and dont even follow
-- the fists". Now a Trail across the knuckles (or the foot) leaves a ribbon exactly where the limb goes, and a kit may
-- shed a few pieces along it. A jab draws a line and a hook draws a curve with no work per move, and a miss shows
-- only this.
-- It draws only while the fist is really moving (faster than RIBBON_SPEED against the body), so the small pull-back of
-- a wind-up draws nothing, and it stops RIBBON_AFTER seconds past the strike marker, so the recovery draws nothing.
local RIBBON_SPEED = 12 -- studs a second, the fist against the body
local RIBBON_AFTER = 0.03
local RIBBON_GIVE_UP = 0.7 -- a swing that never strikes (cancelled) is dropped after this
local CUT_SWEEP = 14 -- studs a second before a cut's sparks follow the hand instead of its clip's direction
local RIBBON_FAR = 160 -- nobody sees a ribbon from further than this

local function colourKeys(palette: { [string]: Color3 }, names: { string }): ColorSequence
	if #names == 1 then
		return ColorSequence.new(palette[names[1]] or Color3.new(1, 1, 1))
	end
	local keys = {}
	for i, name in names do
		table.insert(
			keys,
			ColorSequenceKeypoint.new((i - 1) / (#names - 1), palette[name] or Color3.new(1, 1, 1))
		)
	end
	return ColorSequence.new(keys)
end

local function startRibbon(
	character: Model,
	root: BasePart,
	limb: BasePart,
	kit: any,
	record: Record,
	offset: number, -- studs across the knuckles: a kit with several `tips` draws one ribbon off each
	sheds: boolean
)
	local camera = workspace.CurrentCamera
	if camera and (camera.CFrame.Position - limb.Position).Magnitude > RIBBON_FAR then
		return
	end
	local spec = kit.trail
	local half = spec.width / 2
	local tipY = -1 - FIST_REACH * 0.5
	local a0 = Instance.new("Attachment")
	a0.Name = "HT_Ribbon0"
	a0.Position = Vector3.new(offset + half, tipY, 0)
	local a1 = Instance.new("Attachment")
	a1.Name = "HT_Ribbon1"
	a1.Position = Vector3.new(offset - half, tipY, 0)
	local trail = Instance.new("Trail")
	trail.Name = "HT_M1Ribbon"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.FaceCamera = true
	trail.Lifetime = spec.life
	trail.MinLength = 0
	trail.LightEmission = spec.emit or 1
	trail.LightInfluence = 0
	trail.Brightness = spec.bright or 2
	trail.Color = colourKeys(kit.palette, spec.colours)
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, spec.transp or 0.1),
		NumberSequenceKeypoint.new(0.6, 0.6),
		NumberSequenceKeypoint.new(1, 1),
	})
	-- `lens`: thin at the tip, full a quarter of the way back, thin again at the tail: a claw mark's shape. Without
	-- it the ribbon is widest at the limb and tapers to nothing.
	local shape = if spec.lens
		then {
			NumberSequenceKeypoint.new(0, 0.2),
			NumberSequenceKeypoint.new(0.25, 1),
			NumberSequenceKeypoint.new(0.7, 0.6),
			NumberSequenceKeypoint.new(1, 0),
		}
		else { NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0) }
	trail.WidthScale = NumberSequence.new(shape)
	trail.Enabled = false
	trail.Parent = a0
	-- `core`: a thinner, whiter ribbon down the middle of the first: the white-hot centre line of a claw mark
	local trails = { trail }
	local extra: { Instance } = {}
	if spec.core then
		local coreHalf = spec.core.width / 2
		local c0 = Instance.new("Attachment")
		c0.Position = Vector3.new(offset + coreHalf, tipY, 0)
		local c1 = Instance.new("Attachment")
		c1.Position = Vector3.new(offset - coreHalf, tipY, 0)
		local core = trail:Clone()
		core.Name = "HT_M1RibbonCore"
		core.Attachment0 = c0
		core.Attachment1 = c1
		core.Color = colourKeys(kit.palette, spec.core.colours)
		core.Brightness = spec.core.bright or 3
		core.LightEmission = 1
		core.Parent = c0
		c0.Parent = limb
		c1.Parent = limb
		table.insert(trails, core)
		table.insert(extra, c0)
		table.insert(extra, c1)
	end
	local shed: ParticleEmitter? = nil
	if spec.shed and sheds then
		local e = M1Fx.emitter(spec.shed, kit.palette, 1, 1)
		e.LockedToPart = false -- shed pieces are left behind on the path
		e.Rate = spec.shed.rate or 40
		e.Enabled = false
		e.Parent = a0
		shed = e
	end
	a0.Parent = limb
	a1.Parent = limb

	local started = os.clock()
	local last: Vector3? = nil
	local connection: RBXScriptConnection? = nil
	local function finish()
		if connection then
			connection:Disconnect()
			connection = nil
		end
		for _, each in trails do
			each.Enabled = false
		end
		if shed then
			shed.Enabled = false
		end
		local keep = spec.life + 0.1
		if spec.shed then
			keep = math.max(keep, (spec.shed.life[#spec.shed.life] or 0.3) + 0.1)
		end
		task.delay(keep, function()
			a0:Destroy()
			a1:Destroy()
			for _, each in extra do
				each:Destroy()
			end
		end)
	end
	connection = RunService.Heartbeat:Connect(function(dt: number)
		local now = os.clock()
		local gone = now - started > RIBBON_GIVE_UP
			or not limb.Parent
			or not root.Parent
			or records[character] ~= record
		local tip = root.CFrame:PointToObjectSpace((limb.CFrame * CFrame.new(0, tipY, 0)).Position)
		local moving = false
		if last and dt > 0 then
			moving = (tip - last).Magnitude / dt > RIBBON_SPEED
			if sheds then -- the first ribbon keeps the record: a cutting kit throws its sparks along this
				record.tipVel = root.CFrame:VectorToWorldSpace((tip - last) / dt)
			end
		end
		last = tip
		-- A punch stops at the target, so its ribbon stops just after the strike. A CUT goes through (`through`): the
		-- strike is the middle of the sweep, and the ribbon draws on until the limb slows, then stops for good.
		local struck = record.struckAt and now - record.struckAt > RIBBON_AFTER
		local over = gone or (struck and (not spec.through or not moving))
		if over then
			finish()
			return
		end
		for _, each in trails do
			each.Enabled = moving
		end
		if shed then
			shed.Enabled = moving
		end
	end)
end

--- The M1 record of `model`'s current swing, if its clip is an M1 (for the hit, and for tests in Studio).
function M1Play.record(model: Model): Record?
	return records[model]
end

local function stopWindup(record: Record)
	if record.windup then
		for _, e in record.windup do
			e.Enabled = false
		end
	end
end

-- A LATE CONFIRMATION (Core/LateHit). The server's word that a punch landed can arrive after the fighter has started
-- the next punch, and the hit was then drawn in the next punch's look (hit 3 with hit 4's cut). So the swing before
-- the latest is kept, both know their chain step, and the caller asks at the moment the confirmation arrives which
-- of the two it is for (`claim`), then hands that swing to the hit it is about to draw (`pin`).
local before: { [Model]: Record } = setmetatable({}, { __mode = "k" }) :: any
local pinned: { attacker: Model, record: Record }? = nil
local LATE_SECONDS = 0.6 -- how late a confirmation may be for the swing before the latest (CombatController's echo)
local JUST_MADE = 0.1 -- a record this young was made by the swing being tagged, not by an older one

--- The chain step of the swing that just started (call right after the swing was shown). Only a record made this
--- moment is tagged: a swing that is not an M1 makes none, and the older one must keep its own step.
function M1Play.step(character: Model, step: number?)
	local record = records[character]
	if record and record.step == nil and os.clock() - record.at <= JUST_MADE then
		record.step = step
	end
end

--- Call when a hit confirmation for chain step `step` ARRIVES: the earlier swing it belongs to, or nil when it is for
--- the latest swing (nearly always).
function M1Play.claim(attacker: Model?, step: number?): Record?
	local latest = attacker and records[attacker]
	local earlier = attacker and before[attacker]
	if not latest or not earlier then
		return nil
	end
	local since = if earlier.struckAt then os.clock() - earlier.struckAt else nil
	if LateHit.previous(latest.step, earlier.step, since, step, LATE_SECONDS) then
		return earlier
	end
	return nil
end

--- The swing the next M1Play.hit by `attacker` is drawn as (from `claim`), or nil to clear it. Set it right before
--- the hit is drawn and clear it right after: the hit takes it once.
function M1Play.pin(attacker: Model, record: Record?)
	pinned = if record then { attacker = attacker, record = record } else nil
end

--- The swing just started (call right after AnimController:PlaySwing). Plays the windup tell and books the strike.
--- Returns false when the clip is not an M1 (the caller keeps its old effect for it).
function M1Play.swingStart(character: Model, anim: any): boolean
	local clip = anim:SwingClip(character)
	local info, base = M1Fx.clipInfo(clip)
	local root = rootOf(character)
	if not info or not base or not root then
		return false
	end
	local kitId = info.kit
	if kitId == "Boxer" then
		local worn = wornKit(character)
		if worn and KITS[worn] and KITS[worn].unitSwing == "palm" then
			kitId = worn
		end
	end
	local kit = KITS[kitId]
	local charge = if info.charged then anim:ChargeShare(character) else 0
	local record: Record = {
		kit = kitId,
		clip = base,
		finisher = info.finisher == true,
		charge = charge,
		at = os.clock(),
	}
	-- the swing this one replaces is kept one swing longer: its hit may still be confirmed (M1Play.claim)
	before[character] = records[character]
	records[character] = record

	-- the windup tell, on whatever it rides
	local arm = anim:SwingArm(character) :: BasePart?
	record.limb = arm
	local anchors: { [string]: any } = {}
	local body: BasePart? = nil
	if arm then
		body = arm
		anchors.hand = { cframe = arm.CFrame * CFrame.new(0, -0.85, 0) }
	end
	if body then
		local o = opts(kit, 1, record.finisher, charge, 2, "HT_M1Windup")
		o.pooled = true
		record.windup = M1Fx.play(body, kit.windup, kit.palette, anchors, o)
	end

	if arm and kit.trail then
		record.ribbon = true
		-- one ribbon, or one off each claw tip: `tips` ribbons spread `gap` studs apart across the hand
		local tips = kit.trail.tips or 1
		local gap = kit.trail.gap or 0
		for i = 1, tips do
			startRibbon(character, root, arm, kit, record, (i - (tips + 1) / 2) * gap, i == 1)
		end
	end

	anim:AtStrike(character, function(cancelled: boolean?)
		if cancelled then
			-- the punch was refused before it struck: end the wind-up, draw no strike
			stopWindup(record)
			return
		end
		M1Play.strike(character, record)
	end)
	return true
end

--- The swing's strike (from AtStrike): the kit's swing layers, in the body's space.
function M1Play.strike(character: Model, record: Record)
	stopWindup(record)
	record.struckAt = os.clock()
	if record.ribbon then
		return -- the ribbon drew this swing as the fist travelled; nothing is added at the end of the punch
	end
	local kit = KITS[record.kit]
	if kit.swing and #kit.swing == 0 then
		return -- a kit with no swing layers (the Beast): nothing to draw, so no carrier is taken for it
	end
	local root = rootOf(character)
	if not root or not character.Parent then
		return
	end
	local look = FxKit.flat(root.CFrame.LookVector)
	local anchors: { [string]: any } = {}
	-- where the fist or foot reached, square to the punch
	local left = record.clip == "JabLeft"
		or record.clip == "BoxHookLeft"
		or record.clip == "HookLeft"
	local entry = M1Fx.Clips[record.clip]
	local limb = (entry and entry.arm) or (if left then "Left Arm" else "Right Arm")
	local swingArm = character:FindFirstChild(limb)
	-- The limb AnimController named for this swing comes first: the kits' strings change (a hook where a kick was), and
	-- a guess from the clip's name put the effect on the wrong limb.
	local arm = if record.limb and record.limb.Parent == character
		then record.limb
		elseif swingArm and swingArm:IsA("BasePart") then swingArm
		else nil
	local fist = if arm
		then (arm.CFrame * CFrame.new(0, -1 - FIST_REACH, 0)).Position
		else root.Position + look * 2
	anchors.fist = { cframe = M1Fx.frame(fist, look, Vector3.yAxis) }
	anchors.ahead = { cframe = M1Fx.frame(fist + look * 0.5, look, Vector3.yAxis) }
	-- a stud behind the fist on the punch's line: what trails the arm starts here and never reaches the opponent
	anchors.wake = { cframe = M1Fx.frame(fist - look * 1.1, look, Vector3.yAxis) }
	local o = opts(kit, 1, record.finisher, record.charge, M1Fx.SWING_END, "HT_M1Swing")
	o.pooled = true
	-- The swing rides the striking LIMB, not the root (it rode the root until 2026-12-05): placed once at the strike
	-- and welded to the body's middle, it stayed where the fist had been while the fist went on, and the owner saw
	-- that the swing effects "dont even follow the fists".
	M1Fx.play(arm or root, kit.swing, kit.palette, anchors, o)
end

--- An M1 landing on `target` (FxController:HitBurst). False when `attacker` threw no M1 lately (the caller keeps its
--- old effect: a kick, a bump, a clash).
function M1Play.hit(target: Model, attacker: Model?, _strength: number): boolean
	local record = attacker and records[attacker]
	if pinned and attacker and pinned.attacker == attacker then
		record = pinned.record -- this hit was confirmed late: it is drawn as the swing that landed
	end
	pinned = nil
	if not record or os.clock() - record.at > 3 then
		return false
	end
	local torso = target:FindFirstChild("Torso")
		or target:FindFirstChild("UpperTorso")
		or rootOf(target)
	if not torso or not torso:IsA("BasePart") then
		return false
	end
	local kit = KITS[record.kit]
	local tall = math.max(torso.Size.Y, 1)
	local away = FxKit.flat(torso.CFrame.LookVector * -1)
	local attackerRoot = attacker and rootOf(attacker)
	if attackerRoot then
		local offset = torso.Position - attackerRoot.Position
		local level = Vector3.new(offset.X, 0, offset.Z)
		if level.Magnitude > 0.01 then
			away = level.Unit
		end
	end
	-- The contact point: the front of the torso, toward the attacker, clear of a guard held in front of the chest
	-- (seen in Studio 2026-12-02: centred in the torso, the hit was hidden behind the body and its arms).
	-- A kit may lift its hit (`hitLift`, torso heights): the attacker's own camera looks down over their shoulder, and a
	-- hit at chest height is hidden behind their head and glove (seen in Studio 2026-12-03).
	local at = torso.Position
		- away * (torso.Size.Z / 2 + HIT_STANDOFF * tall)
		+ Vector3.yAxis * (kit.hitLift or 0) * tall
	local anchors = {
		torso = { cframe = M1Fx.frame(at, away, Vector3.yAxis) },
		-- The contact point turned on its side: up is up and the frame's X axis lies along the blow, so a layer whose
		-- first spread angle is 180 throws a ring that stands ACROSS the blow. From behind the attacker that ring
		-- circles the victim and clears both bodies (seen in Studio 2026-12-04; a ball of directions looked like a
		-- random scatter, mostly hidden by the bodies).
		crown = { cframe = M1Fx.frame(at, UP, UP:Cross(away)) },
		behind = { cframe = M1Fx.frame(at + away * 0.15 * tall, away, Vector3.yAxis) },
		-- past the body, on the side the blow leaves by
		through = {
			cframe = M1Fx.frame(
				at + away * (torso.Size.Z + (HIT_STANDOFF + 0.3) * tall),
				away,
				Vector3.yAxis
			),
		},
	}
	local floor = FxKit.floorUnder(at, 6)
	if floor then
		anchors.feet = { cframe = CFrame.new(floor + Vector3.yAxis * 0.1) }
	end
	local o = opts(kit, tall, record.finisher, record.charge, M1Fx.HIT_END, "HT_M1Hit")
	o.screenWays = { default = away }
	o.pooled = true
	-- The hit's particles are NOT slowed through the hit-stop (they were until 2026-12-05, at 15 % speed for 0.05 to
	-- 0.09 s). The bodies freeze; the burst must fly. Slowed at birth, every thrown piece crawled out of the centre for
	-- its first four or five frames, and the owner saw exactly that: "they sorta just get bigger over time slowly".
	-- None of the opened pro hits slows its particles.
	-- A kit whose hits CUT (the Beast's claws) names a set of layers and a direction for each clip: `cuts[clip]` =
	-- { angle, layers }. The angle is the way the cut travels as the attacker sees it, in degrees from their right,
	-- anticlockwise (225 = from upper right down to lower left). The `cut` anchor throws along it, so sparks fly the way
	-- the claws went. A clip with no entry (the counter, the dash punch) plays the kit's plain `hit`.
	local layers = kit.hit
	local cut = kit.cuts and (kit.cuts[record.clip] or kit.cuts.default)
	if cut then
		layers = cut.layers
		local right = away:Cross(UP)
		for set, degrees in cut.angles do
			local angle = math.rad(degrees)
			local way = right * math.cos(angle) + UP * math.sin(angle)
			-- ALIGNED TO THE HAND: a single cut follows the limb when it was really sweeping across the attacker's view
			-- at the contact, whatever the clip. A limb going straight in (a punch) keeps the clip's own direction.
			local swept = record.tipVel
			if swept and #cut.angles == 1 then
				local flat = swept - away * swept:Dot(away)
				if flat.Magnitude > CUT_SWEEP then
					way = flat.Unit
				end
			end
			-- the three marks of this set: side by side across the cut, each shifted a little along it
			local across = way:Cross(away).Unit
			for i = 1, 3 do
				local shift = (i - 2) * tall
				anchors["mark" .. set .. i] = {
					cframe = M1Fx.frame(
						at + across * shift * cut.gap + way * shift * cut.lead,
						way,
						away
					),
				}
			end
			if set == 1 then
				anchors.cut = { cframe = M1Fx.frame(at, way, away) }
				-- where the claws leave the body: a torso height further along the cut
				anchors.exit = { cframe = M1Fx.frame(at + way * tall, way, away) }
			end
		end
	end
	M1Fx.play(torso, layers, kit.palette, anchors, o)
	-- A kit's last hit may raise SOLID pieces out of the floor behind the victim (`spikes`: the Bruiser's stone).
	-- Decoration only, and never allowed to stop the hit: a missing piece or floor just means no spikes.
	local spikes = kit.spikes
	if spikes and o.finisher and floor then
		local side = away:Cross(UP)
		for _, piece in spikes.pieces do
			pcall(function()
				local base = KitModels.rooted(
					floor + away * piece.back + side * piece.side,
					away,
					piece.lean,
					piece.yaw
				)
				KitModels.erupt(
					piece.name,
					piece.tall,
					base,
					piece.delay,
					spikes.hold,
					spikes.colour,
					spikes.material,
					0,
					nil,
					nil,
					nil,
					true
				)
			end)
		end
	end
	return true
end

--- Every texture the M1 effects use, to preload when the game starts (no pop-in on the first hit).
function M1Play.textures(): { string }
	local seen: { [string]: boolean } = {}
	local list = {}
	local function add(layers: any)
		for _, layer in layers do
			if layer.tex and not seen[layer.tex.id] then
				seen[layer.tex.id] = true
				table.insert(list, layer.tex.id)
			end
		end
	end
	for _, kit in KITS do
		add(kit.windup)
		add(kit.swing)
		add(kit.hit)
		if kit.cuts then
			for _, cut in kit.cuts do
				add(cut.layers)
			end
		end
	end
	return list
end

return M1Play
