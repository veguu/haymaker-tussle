--!strict
-- M1Play - when and where each kit's M1 effects play (design/kits/m1_vfx_blueprint_v1.md section 4). M1Fx builds the
-- emitters; the kit modules (M1Boxer, M1Samurai, M1Greataxe, M1Archer) say what they are; this works out the
-- anchors from the live bodies and the measured cut planes (Config/M1Arcs) and calls them at the right moments:
--   swingStart  the windup tell, from the swing's start (FxController:Swing, right after AnimController:PlaySwing)
--   strike      the swing, at the clip's strike marker (AnimController:AtStrike); a cancelled swing never strikes
--   release     the Archer's shot, from WeaponController the moment its flight arrow leaves the string
--   arrowTrail  the streak behind each M1 flight arrow
--   hit         the hit on contact (FxController:HitBurst), on the victim's torso
-- Every client plays them for every fighter. A body with no kit throws the shared hooks: the Boxer's look.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local M1Arcs = require(ReplicatedStorage.Shared.Config.M1Arcs)
local FxKit = require(script.Parent.Parent.FxKit)
local M1Fx = require(script.Parent.M1Fx)

local KITS: { [string]: any } = {
	Boxer = require(script.Parent.M1Boxer),
	Samurai = require(script.Parent.M1Samurai),
	Greataxe = require(script.Parent.M1Greataxe),
	Archer = require(script.Parent.M1Archer),
}
-- The remade elemental kits (Fx/Kits/KitM1Sets): fist kits like the Boxer, each in its own element. Whoever wears
-- one throws its set on the boxer's clips today, and on the kit's own clips once they exist (M1Fx.Clips names them).
for kitId, set in require(script.Parent.Parent.Kits.KitM1Sets) :: any do
	KITS[kitId] = set
end

-- The kit a fighter wears (a player's HT_Kit), for the fist kits that share the boxer's clips.
local function wornKit(model: Model): string?
	local player = game:GetService("Players"):GetPlayerFromCharacter(model)
	local kit = player and player:GetAttribute("HT_Kit")
	return if typeof(kit) == "string" then kit else nil
end

local M1Play = {}
M1Play.Kits = KITS

-- Where an arc's specks and shards leave from: degrees round the cut's normal from the strike point (the blade
-- travels the positive way, so negative is the stretch it has just swept).
local ARC_POINTS = { -70, -45, -20, 5, 25 }
local FLOOR_NEAR = 1.2
-- How far a cut's plane is tilted toward the viewer's camera (0 = its true plane; 1 = halfway, at 45 degrees).
local OPEN_TO_VIEW = 0.6
-- The crescent's centre is moved this many radii along the strike direction, so the arc lies round the target
-- line in front instead of round the attacker's body (seen from behind it read as a halo, 2026-12-02).
local ARC_FORWARD = 0.35
-- The hit is centred this many torso heights in front of the torso's front face, toward the attacker.
local HIT_STANDOFF = 0.35
-- A fist's point: this far past the arm's end, outside the glove.
local FIST_REACH = 0.45 -- a cut whose tip passes this close to the floor raises dust and chips
-- The Archer's release point when WeaponController has not given one, in the root's space (measured: the nock at the
-- release frame, 3.2 studs above the floor and 0.4 ahead, animations/hand/out/m1_paths.json).
local NOCK_OFFSET = Vector3.new(0, 0.2, -0.4)

type Record = {
	kit: string,
	clip: string,
	finisher: boolean,
	charge: number,
	tangent: Vector3?, -- the blade's travel at the strike, world (the hit's cut direction)
	aim: Vector3?, -- the shot's direction (the Archer)
	windup: { ParticleEmitter }?,
	at: number,
}

local records: { [Model]: Record } = setmetatable({}, { __mode = "k" }) :: any

local function rootOf(model: Model): BasePart?
	local root = model:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

-- The kit weapon part the clips move in the right hand (the katana, the axe), if this body holds one.
local function weaponOf(model: Model): BasePart?
	for _, child in model:GetChildren() do
		if child:IsA("BasePart") and child:FindFirstChild("HT_WeaponJoint") then
			return child
		end
	end
	return nil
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
	}
end

--- The M1 record of `model`'s current swing, if its clip is an M1 (for the hit, and for tests in Studio).
function M1Play.record(model: Model): Record?
	return records[model]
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
	records[character] = record

	-- the windup tell, on whatever it rides
	local arm = anim:SwingArm(character) :: BasePart?
	local weapon = weaponOf(character)
	local anchors: { [string]: any } = {}
	local body: BasePart? = nil
	if info.kit == "Samurai" and weapon then
		body = weapon
		local half = weapon.Size.Y / 2
		anchors.blade = { cframe = weapon.CFrame }
		anchors.bladetip = { cframe = weapon.CFrame * CFrame.new(0, half * 0.9, 0) }
	elseif info.kit == "Greataxe" and weapon then
		body = weapon
		anchors.head = { cframe = weapon.CFrame * CFrame.new(0, weapon.Size.Y / 2 - 0.7, 0) }
	elseif info.kit == "Archer" then
		local bowArm = character:FindFirstChild("Left Arm")
		if bowArm and bowArm:IsA("BasePart") then
			body = bowArm
			anchors.nock = { cframe = bowArm.CFrame * CFrame.new(0, -0.7, 0) }
		end
	elseif arm then
		body = arm
		anchors.hand = { cframe = arm.CFrame * CFrame.new(0, -0.85, 0) }
	end
	if body then
		local screenWays = nil
		if weapon and body == weapon then
			screenWays = { default = weapon.CFrame.UpVector }
		end
		local o = opts(kit, 1, record.finisher, charge, 2, "HT_M1Windup")
		o.screenWays = screenWays
		record.windup = M1Fx.play(body, kit.windup, kit.palette, anchors, o)
	end

	if info.kit ~= "Archer" then
		anim:AtStrike(character, function()
			M1Play.strike(character, record)
		end)
	end
	return true
end

local function stopWindup(record: Record)
	if record.windup then
		for _, e in record.windup do
			e.Enabled = false
		end
	end
end

--- The swing's strike (from AtStrike): the kit's swing layers, in the body's space.
function M1Play.strike(character: Model, record: Record)
	stopWindup(record)
	local root = rootOf(character)
	if not root or not character.Parent then
		return
	end
	local kit = KITS[record.kit]
	local look = FxKit.flat(root.CFrame.LookVector)
	local anchors: { [string]: any } = {}
	local unit = 1
	if kit.unitSwing == "arc" then
		local info = M1Fx.clipInfo(record.clip)
		local arc = M1Arcs[(info and info.arc) or record.clip]
		if not arc then
			return
		end
		local frame = root.CFrame
		local centre = frame:PointToWorldSpace(arc.centre)
		local normal = frame:VectorToWorldSpace(arc.normal)
		local strike = frame:VectorToWorldSpace(arc.strike)
		local radius = arc.radius
		centre += strike * radius * ARC_FORWARD
		-- OPENED TO THE VIEWER (seen in Studio 2026-12-02: in its true plane a chest-high cut is almost edge-on from
		-- the game camera, a thin line). Each viewer tilts the plane part of the way toward its own camera, kept on
		-- the side the real normal is on, so the sweep keeps its direction and the cut still sits where the blade went.
		local camera = workspace.CurrentCamera
		if camera then
			local toward = camera.CFrame.Position - centre
			if toward.Magnitude > 0.1 then
				toward = toward.Unit
				local side = if normal:Dot(toward) < 0 then -1 else 1
				normal = (normal + toward * side * OPEN_TO_VIEW).Unit
				local inPlane = strike - normal * strike:Dot(normal)
				if inPlane.Magnitude > 1e-3 then
					strike = inPlane.Unit
				end
			end
		end
		unit = radius
		record.tangent = frame:VectorToWorldSpace(arc.tangent)
		anchors.arc = { cframe = M1Fx.frame(centre, normal, strike) }
		anchors.hilt = { cframe = M1Fx.frame(centre, normal, strike) }
		local tip = centre + strike * radius * (1 - ARC_FORWARD)
		anchors.tip = { cframe = CFrame.new(tip) }
		local ways = {}
		for _, degrees in ARC_POINTS do
			local out = M1Fx.turnAbout(strike, normal, degrees)
			table.insert(ways, M1Fx.frame(centre + out * radius * 0.75, out, normal))
		end
		anchors.arcpoints = { cframe = ways[1], ways = ways }
		if arc.low < FLOOR_NEAR then
			local floor = FxKit.floorUnder(tip + Vector3.yAxis * 3, 8)
			if floor then
				anchors.floor = { cframe = CFrame.new(floor + Vector3.yAxis * 0.1) }
			end
		end
	else
		-- the Boxer: where the fist reached, square to the punch
		local left = record.clip == "JabLeft"
			or record.clip == "BoxHookLeft"
			or record.clip == "HookLeft"
		local entry = M1Fx.Clips[record.clip]
		local limb = (entry and entry.arm) or (if left then "Left Arm" else "Right Arm")
		local swingArm = character:FindFirstChild(limb)
		local arm = if swingArm and swingArm:IsA("BasePart") then swingArm else nil
		local fist = if arm
			then (arm.CFrame * CFrame.new(0, -1 - FIST_REACH, 0)).Position
			else root.Position + look * 2
		anchors.fist = { cframe = M1Fx.frame(fist, look, Vector3.yAxis) }
		anchors.ahead = { cframe = M1Fx.frame(fist + look * 0.5, look, Vector3.yAxis) }
	end
	M1Fx.play(
		root,
		kit.swing,
		kit.palette,
		anchors,
		opts(kit, unit, record.finisher, record.charge, M1Fx.SWING_END, "HT_M1Swing")
	)
end

--- The Archer's shot leaving the string at `from` along `way` (WeaponController, the moment it looses an M1 arrow).
function M1Play.release(character: Model, from: Vector3?, way: Vector3, clip: string?)
	local root = rootOf(character)
	local info = M1Fx.clipInfo(clip)
	if not root or not info or info.kit ~= "Archer" then
		return
	end
	local record = records[character]
	if record then
		stopWindup(record)
		record.aim = way
	end
	local kit = KITS.Archer
	local nock = from or root.CFrame:PointToWorldSpace(NOCK_OFFSET)
	local anchors = {
		nock = { cframe = M1Fx.frame(nock, way, Vector3.yAxis) },
		nockring = { cframe = M1Fx.frame(nock, way, Vector3.yAxis) },
		shot = { cframe = M1Fx.frame(nock, way, Vector3.yAxis) },
		ahead = { cframe = M1Fx.frame(nock + way * 1.6, way, Vector3.yAxis) },
		ahead2 = { cframe = M1Fx.frame(nock + way * 2.4, way, Vector3.yAxis) },
	}
	local charge = if record then record.charge else 0
	local finisher = info.finisher == true
	M1Fx.play(
		root,
		kit.swing,
		kit.palette,
		anchors,
		opts(kit, 1, finisher, charge, M1Fx.SWING_END, "HT_M1Release")
	)
end

--- The streak behind an M1 flight arrow: two Trails and a glint at its head, on the arrow part itself (its own +Y
--- is its point). Charged (the full draw) streaks are wider.
function M1Play.arrowTrail(part: BasePart, clip: string?)
	local info = M1Fx.clipInfo(clip)
	if not info or info.kit ~= "Archer" then
		return
	end
	local kit = KITS.Archer
	local flight = kit.flight
	local wide = if info.finisher then 1.4 else 1
	local half = part.Size.Y / 2
	for _, style in { flight.core, flight.body } do
		local w = style.width * wide / 2
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(-w, -half * 0.6, 0)
		a0.Parent = part
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(w, -half * 0.6, 0)
		a1.Parent = part
		local trail = Instance.new("Trail")
		trail.Attachment0 = a0
		trail.Attachment1 = a1
		trail.Texture = style.tex.id
		trail.Lifetime = style.life
		trail.LightEmission = if style == flight.body then 0.4 else 1
		trail.LightInfluence = 0
		trail.Brightness = style.bright
		trail.FaceCamera = true
		local head = kit.palette[style.colour]
		local tail = kit.palette[style.tail or style.colour]
		trail.Color = ColorSequence.new(head, tail)
		trail.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.1),
			NumberSequenceKeypoint.new(1, 1),
		})
		trail.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(1, 0),
		})
		trail.Parent = part
	end
	local tipAnchor = { cframe = part.CFrame * CFrame.new(0, half * 0.9, 0) }
	M1Fx.play(part, { flight.glint }, kit.palette, { head = tipAnchor }, {
		unit = 1,
		scale = wide,
		countScale = 1,
		hot = 1,
		finisher = info.finisher,
		spinSign = 1,
		ending = 3,
		name = "HT_M1Arrow",
	})
end

--- An M1 landing on `target` (FxController:HitBurst). False when `attacker` threw no M1 lately (the caller keeps its
--- old effect: a kick, a bump, a clash).
function M1Play.hit(target: Model, attacker: Model?, strength: number): boolean
	local record = attacker and records[attacker]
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
	local cut = record.tangent or record.aim or away
	-- The contact point: the front of the torso, toward the attacker, clear of a guard held in front of the chest
	-- (seen in Studio 2026-12-02: centred in the torso, the hit was hidden behind the body and its arms).
	local at = torso.Position - away * (torso.Size.Z / 2 + HIT_STANDOFF * tall)
	local anchors = {
		torso = { cframe = M1Fx.frame(at, away, Vector3.yAxis) },
		cutA = { cframe = M1Fx.frame(at, cut, away) },
		cutB = { cframe = M1Fx.frame(at, -cut, away) },
		behind = { cframe = M1Fx.frame(at + away * 0.15 * tall, away, Vector3.yAxis) },
	}
	local floor = FxKit.floorUnder(at, 6)
	if floor then
		anchors.feet = { cframe = CFrame.new(floor + Vector3.yAxis * 0.1) }
	end
	local o = opts(kit, tall, record.finisher, record.charge, M1Fx.HIT_END, "HT_M1Hit")
	o.screenWays = { default = if record.kit == "Archer" then (record.aim or away) else cut }
	local emitters = M1Fx.play(torso, kit.hit, kit.palette, anchors, o)
	-- the particles stop with the body through the hit-stop (AnimController:HitLanded's own sizing)
	local cfg: any = GameConfig.Animation
	local share = math.clamp(strength / cfg.HitStopFullStrength, 0, 1)
	M1Fx.freeze(emitters, cfg.HitStopMin + (cfg.HitStopMax - cfg.HitStopMin) * share)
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
		if kit.flight then
			add({ kit.flight.core, kit.flight.body, kit.flight.glint })
		end
	end
	return list
end

return M1Play
