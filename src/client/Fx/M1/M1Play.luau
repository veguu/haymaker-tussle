--!strict
-- M1Play - when and where each kit's M1 effects play (design/kits/m1_vfx_blueprint_v1.md section 4). M1Fx builds the
-- emitters; the kit modules (M1Boxer, Fx/Kits/KitM1Sets) say what they are; this works out the
-- anchors from the live bodies and calls them at the right moments:
--   swingStart  the windup tell, from the swing's start (FxController:Swing, right after AnimController:PlaySwing)
--   strike      the swing, at the clip's strike marker (AnimController:AtStrike); a cancelled swing never strikes
--   hit         the hit on contact (FxController:HitBurst), on the victim's torso
-- Every client plays them for every fighter. A body with no kit throws the shared hooks: the Boxer's look.

local FxKit = require(script.Parent.Parent.FxKit)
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
	local kit = player and player:GetAttribute("HT_Kit")
	return if typeof(kit) == "string" then kit else nil
end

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
	finisher: boolean,
	charge: number,
	windup: { ParticleEmitter }?,
	limb: BasePart?, -- the limb AnimController says is striking (an arm, or a leg on a kick)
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

	anim:AtStrike(character, function()
		M1Play.strike(character, record)
	end)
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
	M1Fx.play(torso, kit.hit, kit.palette, anchors, o)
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
	end
	return list
end

return M1Play
