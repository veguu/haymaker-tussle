--!nocheck
-- POSES THE ELEMENTAL KITS' FIGHTING STYLES: the stance, the block and the four-hit M1 string of each, written to
-- src/shared/Config/AnimClipsKitStyles.luau. Run from the repo root:  lune run design/kits/pose_kit_styles
--
-- The owner, 2026-12-02: every kit must look like actual fighting, "a realistic coherent functional way of fighting",
-- with a basis in real martial arts, not random unique shapes. Basis, all R6 Roblox strings read frame by frame:
--   JdxDeCjjobA  Gakuran, every style's M1s from a still camera (Muay Thai, Karate, Boxing)
--   aPHjRRRtk5g  Revengers 2, Jeet Kune Do M1s       X_oC9Jccg9w  Gakuran, Kyokushin       pFfbDUgZT7k  Gakuran, Lethwei
-- What they all do: on a straight the body turns nearly side-on so the shoulder leads and the arm is level; the feet
-- split into a wide A; on a kick the body tips away from the leg; the end pose is held; the other hand stays home.
--
-- A body is posed the way it would be dragged: positions in studs from the point on the floor under the fighter,
-- { x to the fighter's right, height, forward }. lean forward, turn (+ = to its left, the right shoulder forward),
-- tip (+ = to its right) in degrees. An arm is one of
--   { at = {x, y, f} }            a fist thrown at that point, the arm in line with its shoulder
--   { bar = {elbow xyz, fist xyz} } both ends given (a hook or an elbow lies across the target)
--   { six numbers }               carried: elbow end then fist, from the middle of the torso (x right, y up, f forward)
-- A foot is { x, f } planted (the leg runs from there to the hip, so it cannot slide), { at = {x, y, f} } kicking,
-- { under = true } straight below its hip, or { tuck = {x, y, f} } aimed from the middle of the torso (jumps, flips).
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local rad, V = math.rad, Vector3.new

local ROOT = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
local RIGHT = { 0, 0, 1, 0, 1, 0, -1, 0, 0 }
local LEFT = { 0, 0, -1, 0, 1, 0, 1, 0, 0 }
local function joint(x, y, z, r)
	return CFrame.new(x, y, z, table.unpack(r))
end
local J = {
	["Right Arm"] = { joint(1, 0.5, 0, RIGHT), joint(-0.5, 0.5, 0, RIGHT) },
	["Left Arm"] = { joint(-1, 0.5, 0, LEFT), joint(0.5, 0.5, 0, LEFT) },
	["Right Leg"] = { joint(1, -1, 0, RIGHT), joint(0.5, 1, 0, RIGHT) },
	["Left Leg"] = { joint(-1, -1, 0, LEFT), joint(-0.5, 1, 0, LEFT) },
}

local function floorPoint(p)
	return V(p[1], p[2] - 3, -p[3])
end

-- A limb as a box between its two ends, swung there from `neutral` (hanging for a leg, level ahead for an arm) by the
-- shortest way, so it never rolls between one key and the next.
local function limb(top, tip, neutral)
	local from, to = -neutral.UpVector, (tip - top).Unit
	local axis, dot = from:Cross(to), math.clamp(from:Dot(to), -1, 1)
	local turn = if axis.Magnitude < 1e-4
		then CFrame.new()
		else CFrame.fromAxisAngle(axis.Unit, math.acos(dot))
	return (turn * neutral.Rotation) + (tip - to)
end

local function values(c)
	local x, y, z = c:ToEulerAnglesXYZ()
	return { math.deg(x), math.deg(y), math.deg(z), c.X, c.Y, c.Z }
end

local function pose(p)
	local hip = p.hip or { 0, 0 }
	local torso = CFrame.new(hip[1], -(p.drop or 0), -hip[2])
		* CFrame.Angles(0, rad(p.turn or 0), 0)
		* CFrame.Angles(-rad(p.lean or 0), 0, -rad(p.tip or 0))
	local out = { ["Torso"] = values(ROOT:Inverse() * torso * ROOT) }
	-- the eyes stay on the target, the chin a little down
	local want = if math.abs(p.turn or 0) > 100 or math.abs(p.lean or 0) > 60
		then torso.Rotation -- spinning or flipping: the head goes with the body
		else CFrame.Angles(-rad(p.chin or 6), rad((p.turn or 0) * 0.12), 0)
	local rel = CFrame.new(0, 1, 0) * (torso.Rotation:Inverse() * want) * CFrame.new(0, 0.5, 0)
	local n0 = CFrame.new(0, 1, 0) * ROOT
	local n1 = CFrame.new(0, -0.5, 0) * ROOT
	out["Head"] = values(n0:Inverse() * rel * n1)
	local ahead = torso.Rotation * CFrame.Angles(rad(90), 0, 0)
	for name, spec in { ["Right Arm"] = p.R, ["Left Arm"] = p.L } do
		local side = if name == "Right Arm" then 1 else -1
		local top, tip
		if spec.at then
			top = torso * V(side * 1.02, 0.5, 0)
			tip = top + (floorPoint(spec.at) - top).Unit * 2.1 -- aimed there, as far as the arm goes
		elseif spec.bar then
			local b = spec.bar
			top, tip = floorPoint({ b[1], b[2], b[3] }), floorPoint({ b[4], b[5], b[6] })
			-- it may leave the shoulder, but only a little
			local shoulder = torso * V(side * 1.02, 0.5, 0)
			local off = top - shoulder
			local pull = off.Unit * math.max(0, off.Magnitude - 0.45)
			top, tip = top - pull, tip - pull
		else
			top, tip = torso * V(spec[1], spec[2], -spec[3]), torso * V(spec[4], spec[5], -spec[6])
		end
		local at = limb(top, tip, ahead)
		if not spec.at then
			at = at + (top - at.Position - at.UpVector) -- carried: the elbow end is where it was put
		end
		out[name] = values(J[name][1]:Inverse() * (torso:Inverse() * at) * J[name][2])
	end
	if p.rf then
		-- turned to its left the right hip leads, so the right foot has stepped through: the same stance, mirrored
		local rf, lf = p.rf, p.lf
		if (p.turn or 0) > 15 and rf[2] and lf[2] and lf[2] > rf[2] then
			rf, lf = { -lf[1], lf[2] }, { -rf[1], rf[2] }
		end
		for name, spec in { ["Right Leg"] = rf, ["Left Leg"] = lf } do
			local side = if name == "Right Leg" then 1 else -1
			local hipAt = torso * V(side * 0.5, -1, 0)
			local tip
			if spec.at then
				tip = hipAt + (floorPoint(spec.at) - hipAt).Unit * (spec.reach or 2.1)
			elseif spec.under then
				tip = hipAt * V(1, 0, 1) - V(0, 3, 0)
			elseif spec.tuck then
				local to = torso * V(spec.tuck[1], spec.tuck[2], -spec.tuck[3])
				tip = hipAt + (to - hipAt).Unit * (spec.reach or 2.1)
			else
				local stride = V(spec[1], 0, -spec[2]) - hipAt * V(1, 0, 1)
				stride = stride.Unit * math.min(stride.Magnitude, 1.2) -- no wider than the legs can stand
				tip = hipAt * V(1, 0, 1) + stride - V(0, 3, 0)
				local up = (hipAt - tip).Unit
				tip += V(0, 0.5 * math.sqrt(math.max(0, 1 - up.Y * up.Y)), 0) -- its lowest edge on the floor
			end
			-- the toes point between ahead and where the hips face
			local toes = CFrame.Angles(0, rad((p.turn or 0) * 0.5), 0)
			local at = limb(hipAt, tip, toes)
			out[name] = values(J[name][1]:Inverse() * (torso:Inverse() * at) * J[name][2])
		end
	end
	return out
end

local function with(base, changes)
	local p = table.clone(base)
	for k, v in changes do
		p[k] = v
	end
	return p
end

-- Carried arms
local CHIN_R = { 1.15, -0.45, 0.5, 0.6, 1.15, 1.15 } -- the rear fist at the jaw
local CHIN_L = { -1.15, -0.4, 0.75, -0.55, 1.15, 1.6 } -- the lead fist a little ahead of it
local HIP_R = { 1.5, 0.15, -0.9, 1.3, -0.35, 1 } -- karate's pulled-back fist at the ribs
local HIP_L = { -1.5, 0.15, -0.9, -1.3, -0.35, 1 }
local OUT_R = { 1.45, 0.45, -0.1, 2.3, -0.9, -1.1 } -- flung back for balance
local OUT_L = { -1.45, 0.45, -0.1, -2.3, -0.9, -1.1 }

-- Each kit: `stance`, `block` (arms only), and `hits`: { load = the pose the hit starts from, strike, held? }. The load
-- of hit 1 is the stance. `limb` is what lands, for the swing's effects.
-- pulled down and back past the hips: what the hands do as a knee or a front kick drives up between them
local PULL_R = { 1.5, 0.35, -0.2, 2.0, -1.1, -1.4 }
local PULL_L = { -1.5, 0.35, -0.2, -2.0, -1.1, -1.4 }

local KITS = {}

KITS.Inferno = {
	prefix = "Inf",
	about = "KICKBOXING: pressure. Jab, cross, lead hook, then the rear round kick the hands were hiding.",
	stance = {
		lean = 10,
		turn = -24,
		drop = 0.1,
		lf = { -0.6, 0.9 },
		rf = { 0.7, -0.75 },
		R = CHIN_R,
		L = CHIN_L,
	},
	block = {
		R = { 0.75, -0.75, 0.95, 0.5, 1.25, 1.05 },
		L = { -0.75, -0.75, 0.95, -0.5, 1.25, 1.05 },
	},
	breath = { 1.6, 96 },
	hits = {
		{
			limb = "Left Arm",
			strike = {
				lean = 13,
				turn = -66,
				hip = { 0, 0.35 },
				drop = 0.2,
				lf = { -0.5, 1.5 },
				rf = { 0.6, -0.9 },
				R = CHIN_R,
				L = { at = { 0, 3.5, 3.5 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 10,
				turn = -38,
				hip = { 0, 0.2 },
				drop = 0.15,
				lf = { -0.5, 1.3 },
				rf = { 0.7, -0.8 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = 17,
				turn = 64,
				hip = { 0, 0.5 },
				drop = 0.28,
				lf = { -0.6, 1.5 },
				rf = { 0.6, -1.15 },
				R = { at = { 0, 3.5, 3.65 } },
				L = CHIN_L,
			},
		},
		{
			limb = "Left Arm",
			load = {
				lean = 12,
				turn = 34,
				hip = { -0.1, 0.4 },
				drop = 0.25,
				lf = { -0.7, 1.3 },
				rf = { 0.7, -0.9 },
				R = CHIN_R,
				L = { -1.5, 0.35, 0.1, -1.9, 0.3, 2 },
			},
			strike = {
				lean = 10,
				turn = -58,
				hip = { 0.1, 0.45 },
				drop = 0.2,
				lf = { -0.6, 1.4 },
				rf = { 0.8, -0.9 },
				R = CHIN_R,
				L = { bar = { -0.5, 3.6, 1.4, 0.85, 3.6, 2.85 } },
			},
		},
		{
			limb = "Right Leg",
			load = {
				lean = 6,
				turn = -44,
				hip = { 0, 0.3 },
				drop = 0.15,
				lf = { -0.5, 1.2 },
				rf = { 0.8, -0.9 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = -4,
				turn = 74,
				tip = -40,
				hip = { -0.25, 0.5 },
				drop = 0.05,
				lf = { -0.4, 0.8 },
				rf = { at = { 0.2, 3.5, 3.1 } },
				R = { at = { 1.6, 2.2, -1.2 } },
				L = CHIN_L,
			},
		},
	},
}

KITS.Frost = {
	prefix = "Frs",
	about = "KARATE: long, low and exact. Lunge punch, reverse punch, front kick, the deep reverse punch.",
	stance = {
		lean = 2,
		turn = -48,
		drop = 0.18,
		lf = { -0.35, 1.15 },
		rf = { 0.55, -1.0 },
		R = HIP_R,
		L = { -1.3, 0.1, 0.3, -1.75, 0.5, 2.2 },
	},
	block = { R = HIP_R, L = { -0.65, -0.6, 1.1, -0.35, 1.35, 1.25 } },
	breath = { 0.8, 168 },
	hits = {
		{
			limb = "Left Arm",
			strike = {
				lean = 5,
				turn = -78,
				hip = { 0, 0.7 },
				drop = 0.38,
				lf = { -0.35, 2.0 },
				rf = { 0.45, -1.0 },
				R = HIP_R,
				L = { at = { 0, 3.5, 3.95 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 4,
				turn = -50,
				hip = { 0, 0.5 },
				drop = 0.36,
				lf = { -0.45, 1.7 },
				rf = { 0.6, -1.1 },
				R = HIP_R,
				L = { -1.3, 0.1, 0.3, -1.75, 0.5, 2.2 },
			},
			strike = {
				lean = 8,
				turn = 62,
				hip = { 0, 0.65 },
				drop = 0.46,
				lf = { -0.6, 1.9 },
				rf = { 0.6, -1.25 },
				R = { at = { 0, 3.4, 3.95 } },
				L = HIP_L,
			},
		},
		{
			limb = "Left Leg",
			load = {
				lean = 4,
				turn = 10,
				hip = { 0.2, 0.4 },
				drop = 0.1,
				lf = { -0.5, -0.5 },
				rf = { 0.4, 0.8 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = -24,
				turn = -14,
				hip = { 0.2, 0.55 },
				drop = -0.02,
				rf = { 0.35, 0.3 },
				lf = { at = { 0, 3.5, 3.6 } },
				R = CHIN_R,
				L = PULL_L,
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 4,
				turn = -56,
				hip = { 0, 0.5 },
				drop = 0.4,
				lf = { -0.45, 1.8 },
				rf = { 0.6, -1.1 },
				R = HIP_R,
				L = { -1.3, 0.1, 0.3, -1.75, 0.5, 2.2 },
			},
			strike = {
				lean = 12,
				turn = 72,
				hip = { 0, 0.95 },
				drop = 0.6,
				lf = { -0.6, 2.4 },
				rf = { 0.6, -1.3 },
				R = { at = { 0, 3.45, 4.4 } },
				L = HIP_L,
			},
		},
	},
}

KITS.Tempest = {
	prefix = "Tmp",
	about = "TAEKWONDO: the legs do the work. Lead round kick, rear round kick, a straight to close, the head kick.",
	stance = {
		lean = 2,
		turn = -50,
		drop = 0.02,
		lf = { -0.35, 0.7 },
		rf = { 0.5, -0.65 },
		R = { 1.2, -0.2, 0.4, 0.75, 0.75, 1.5 },
		L = { -1.4, 0.35, 0, -1.8, -0.7, 1.4 },
	},
	block = { R = { 0.7, -0.6, 1.1, 0.35, 1.3, 1.25 }, L = { -1.25, 0.2, 0.45, -0.9, -1.35, 1.4 } },
	breath = { 1.4, 72 },
	hits = {
		{
			limb = "Left Leg",
			strike = {
				lean = -4,
				turn = -74,
				tip = 36,
				hip = { 0.2, 0.4 },
				drop = 0.05,
				rf = { 0.3, 0.2 },
				lf = { at = { -0.1, 3.4, 3.05 } },
				R = CHIN_R,
				L = { at = { -1.6, 2.2, -1.2 } },
			},
		},
		{
			limb = "Right Leg",
			load = {
				lean = 4,
				turn = -36,
				hip = { 0, 0.4 },
				drop = 0.08,
				lf = { -0.4, 1.0 },
				rf = { 0.6, -0.6 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = -4,
				turn = 76,
				tip = -38,
				hip = { -0.25, 0.5 },
				drop = 0.05,
				lf = { -0.35, 0.7 },
				rf = { at = { 0.1, 3.8, 3.2 } },
				R = { at = { 1.6, 2.2, -1.2 } },
				L = CHIN_L,
			},
		},
		{
			limb = "Left Arm",
			load = {
				lean = 6,
				turn = 22,
				hip = { 0, 0.4 },
				drop = 0.1,
				lf = { -0.5, 0.8 },
				rf = { 0.6, 0.2 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = 10,
				turn = -72,
				hip = { 0, 0.5 },
				drop = 0.2,
				lf = { -0.4, 1.6 },
				rf = { 0.5, -0.8 },
				R = CHIN_R,
				L = { at = { 0, 3.5, 3.7 } },
			},
		},
		{
			limb = "Right Leg",
			load = {
				lean = 6,
				turn = -56,
				hip = { 0, 0.3 },
				drop = 0.18,
				lf = { -0.4, 1.1 },
				rf = { 0.7, -0.8 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = -4,
				turn = 78,
				tip = -56,
				hip = { -0.3, 0.4 },
				drop = 0.05,
				lf = { -0.4, 0.6 },
				rf = { at = { 0.1, 4.7, 2.9 } },
				R = { at = { 1.6, 2.2, -1.2 } },
				L = CHIN_L,
			},
		},
	},
}

KITS.Trickster = {
	prefix = "Trk",
	about = "JEET KUNE DO: hands low, hit on the way in. Lead straight, rear straight, a ducking body shot, the side kick.",
	stance = {
		lean = -2,
		turn = -54,
		drop = 0.08,
		lf = { -0.35, 0.85 },
		rf = { 0.5, -0.8 },
		R = { 1.25, -0.25, 0.3, 0.6, 0.45, 1.6 },
		L = { -1.4, 0.45, 0, -1.9, -0.75, 1.3 },
	},
	block = { R = { 1.15, 0.1, 0.5, 0.2, 0.75, 1.75 }, L = { -1.2, 0.2, 0.45, -0.6, -0.9, 1.75 } },
	breath = { 1.2, 120 },
	hits = {
		{
			limb = "Left Arm",
			strike = {
				lean = 2,
				turn = -84,
				hip = { 0, 0.55 },
				drop = 0.22,
				lf = { -0.3, 1.7 },
				rf = { 0.4, -0.9 },
				R = { 1.25, -0.25, 0.3, 0.6, 0.45, 1.6 },
				L = { at = { 0, 3.5, 3.9 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 2,
				turn = -56,
				hip = { 0, 0.4 },
				drop = 0.15,
				lf = { -0.35, 1.4 },
				rf = { 0.5, -0.8 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = 8,
				turn = 76,
				hip = { 0, 0.6 },
				drop = 0.22,
				lf = { -0.5, 1.6 },
				rf = { 0.5, -0.95 },
				R = { at = { 0, 3.5, 3.9 } },
				L = OUT_L,
			},
		},
		{
			limb = "Left Arm",
			load = {
				lean = 14,
				turn = 18,
				tip = -10,
				hip = { -0.3, 0.4 },
				drop = 0.4,
				lf = { -0.8, 1.2 },
				rf = { 0.7, -0.8 },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = 22,
				turn = -66,
				hip = { -0.2, 0.6 },
				drop = 0.6,
				lf = { -0.7, 1.8 },
				rf = { 0.7, -1.1 },
				R = CHIN_R,
				L = { at = { 0, 2.9, 3.7 } },
			},
		},
		{
			limb = "Right Leg",
			load = {
				lean = 0,
				turn = 40,
				hip = { 0, 0.4 },
				drop = 0.1,
				lf = { -0.4, 0.7 },
				rf = { at = { 0.7, 1.4, 0.8 } },
				R = CHIN_R,
				L = CHIN_L,
			},
			strike = {
				lean = -4,
				turn = 84,
				tip = -38,
				hip = { -0.1, 0.8 },
				drop = 0,
				lf = { -0.3, 0.5 },
				rf = { at = { 0, 3.5, 3.9 } },
				R = { 1.4, 0.4, 0, 2.2, -1.3, 0.2 },
				L = CHIN_L,
			},
		},
	},
}

KITS.Beast = {
	prefix = "Bst",
	about = "LETHWEI, bare-knuckle: crowd them. Two swinging hooks, a grab into the knee, the overhand right.",
	stance = {
		lean = 17,
		turn = -20,
		drop = 0.28,
		lf = { -0.75, 1.0 },
		rf = { 0.85, -0.85 },
		R = { 1.3, -0.3, 0.45, 1.05, 0.85, 1.75 },
		L = { -1.3, -0.3, 0.6, -1.05, 0.8, 2.0 },
	},
	block = { R = { 0.7, -0.7, 1.0, 0.65, 1.2, 1.25 }, L = { -0.7, -0.7, 1.0, -0.65, 1.2, 1.25 } },
	breath = { -2.4, 90 },
	hits = {
		{
			limb = "Left Arm",
			strike = {
				lean = 20,
				turn = -62,
				hip = { 0.1, 0.5 },
				drop = 0.36,
				lf = { -0.7, 1.6 },
				rf = { 0.9, -1.0 },
				R = CHIN_R,
				L = { bar = { -0.5, 3.4, 1.4, 0.85, 3.5, 2.85 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 18,
				turn = -44,
				hip = { 0.1, 0.4 },
				drop = 0.36,
				lf = { -0.7, 1.4 },
				rf = { 0.9, -1.0 },
				R = { 1.5, 0.35, 0.1, 2.3, 0.2, 1.8 },
				L = CHIN_L,
			},
			strike = {
				lean = 22,
				turn = 62,
				hip = { -0.1, 0.6 },
				drop = 0.4,
				lf = { -0.8, 1.6 },
				rf = { 0.8, -1.1 },
				R = { bar = { 0.5, 3.4, 1.4, -0.85, 3.5, 2.85 } },
				L = CHIN_L,
			},
		},
		{
			limb = "Left Leg",
			load = {
				lean = 16,
				turn = 14,
				hip = { 0.1, 0.4 },
				drop = 0.22,
				lf = { -0.7, -0.3 },
				rf = { 0.5, 0.9 },
				R = { at = { 0.6, 4.6, 2.6 } },
				L = { at = { -0.6, 4.6, 2.6 } },
			},
			strike = {
				lean = -10,
				turn = -16,
				hip = { 0.2, 0.9 },
				drop = -0.02,
				rf = { 0.35, 0.8 },
				lf = { at = { -0.1, 3.4, 3.6 }, reach = 1.7 },
				R = PULL_R,
				L = PULL_L,
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 6,
				turn = -50,
				hip = { 0.1, 0.2 },
				drop = 0.28,
				lf = { -0.6, 1.3 },
				rf = { 0.9, -1.0 },
				R = { 1.5, 0.35, -0.4, 1.75, 1.3, 1.0 },
				L = CHIN_L,
			},
			strike = {
				lean = 34,
				turn = 60,
				hip = { -0.1, 0.9 },
				drop = 0.5,
				lf = { -0.8, 2.0 },
				rf = { 0.8, -1.3 },
				R = { at = { 0, 3.3, 3.9 } },
				L = OUT_L,
			},
		},
	},
}

KITS.Dragon = {
	prefix = "Drg",
	about = "MUAY THAI: tall and heavy. The push kick, an elbow from each side, the driving knee.",
	stance = {
		lean = 1,
		turn = -16,
		drop = 0.02,
		lf = { -0.55, 0.55 },
		rf = { 0.6, -0.55 },
		R = { 1.3, -0.1, 0.45, 1.0, 1.35, 1.7 },
		L = { -1.3, -0.1, 0.65, -0.95, 1.3, 2.05 },
	},
	block = {
		R = { 0.95, -0.6, 0.9, 0.75, 1.4, 0.95 },
		L = { -0.95, -0.35, 1.05, -0.7, 1.45, 1.7 },
	},
	breath = { -1.2, 132 },
	hits = {
		{
			limb = "Left Leg",
			strike = {
				lean = -26,
				turn = -18,
				hip = { 0.2, 0.4 },
				drop = -0.03,
				rf = { 0.35, 0.1 },
				lf = { at = { 0, 3.5, 3.6 } },
				R = CHIN_R,
				L = PULL_L,
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 6,
				turn = -40,
				hip = { 0, 0.4 },
				drop = 0.12,
				lf = { -0.5, 1.2 },
				rf = { 0.7, -0.7 },
				R = { 1.45, 0.5, 0.1, 1.9, 1.1, 1.8 },
				L = CHIN_L,
			},
			strike = {
				lean = 12,
				turn = 60,
				hip = { 0, 0.7 },
				drop = 0.18,
				lf = { -0.6, 1.6 },
				rf = { 0.6, -0.9 },
				R = { bar = { 0.55, 3.5, 1.6, -0.5, 4.1, 3.2 } },
				L = CHIN_L,
			},
		},
		{
			limb = "Left Arm",
			load = {
				lean = 8,
				turn = 36,
				hip = { 0, 0.6 },
				drop = 0.15,
				lf = { -0.6, 1.3 },
				rf = { 0.7, -0.7 },
				R = CHIN_R,
				L = { -1.45, 0.5, 0.1, -1.9, 1.1, 1.8 },
			},
			strike = {
				lean = 12,
				turn = -62,
				hip = { 0, 0.8 },
				drop = 0.18,
				lf = { -0.5, 1.6 },
				rf = { 0.7, -0.8 },
				R = CHIN_R,
				L = { bar = { -0.55, 3.5, 1.6, 0.5, 4.1, 3.2 } },
			},
		},
		{
			limb = "Right Leg",
			load = {
				lean = 14,
				turn = -24,
				hip = { 0, 0.4 },
				drop = 0.2,
				lf = { -0.5, 1.1 },
				rf = { 0.7, -0.9 },
				R = { at = { 0.6, 4.7, 2.6 } },
				L = { at = { -0.6, 4.7, 2.6 } },
			},
			strike = {
				lean = -16,
				turn = 22,
				hip = { -0.1, 1.1 },
				drop = -0.1,
				lf = { -0.35, 0.8 },
				rf = { at = { 0.1, 3.4, 3.6 }, reach = 1.7 },
				R = PULL_R,
				L = PULL_L,
			},
		},
	},
}

KITS.Bruiser = {
	prefix = "Brz",
	about = "KYOKUSHIN, full contact: planted and square, all to the body. Hook, straight, hook, the stepping straight.",
	stance = {
		lean = 8,
		turn = -12,
		drop = 0.24,
		lf = { -1.0, 0.7 },
		rf = { 1.1, -0.6 },
		R = { 1.4, -0.35, 0.45, 1.05, 0.95, 1.6 },
		L = { -1.4, -0.3, 0.6, -1.0, 0.95, 1.85 },
	},
	block = { R = { 1.0, -0.5, 0.85, 0.75, 1.2, 1.25 }, L = { -0.95, 0.5, 0.95, -0.65, -1.3, 1.2 } },
	breath = { -1.4, 144 },
	hits = {
		{
			limb = "Left Arm",
			strike = {
				lean = 16,
				turn = -56,
				tip = -6,
				hip = { -0.1, 0.4 },
				drop = 0.42,
				lf = { -0.9, 1.4 },
				rf = { 1.1, -0.8 },
				R = CHIN_R,
				L = { bar = { -0.5, 2.7, 1.4, 0.8, 2.85, 2.85 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 10,
				turn = -44,
				hip = { 0.1, 0.3 },
				drop = 0.36,
				lf = { -0.9, 1.3 },
				rf = { 1.1, -0.8 },
				R = HIP_R,
				L = CHIN_L,
			},
			strike = {
				lean = 18,
				turn = 58,
				hip = { 0, 0.6 },
				drop = 0.42,
				lf = { -0.9, 1.6 },
				rf = { 1.0, -1.0 },
				R = { at = { 0, 3.2, 3.7 } },
				L = CHIN_L,
			},
		},
		{
			limb = "Left Arm",
			load = {
				lean = 14,
				turn = 40,
				hip = { -0.2, 0.5 },
				drop = 0.45,
				lf = { -1.0, 1.3 },
				rf = { 1.0, -0.8 },
				R = CHIN_R,
				L = { -1.5, -0.1, 0, -1.8, -0.4, 1.9 },
			},
			strike = {
				lean = 16,
				turn = -60,
				tip = -8,
				hip = { -0.1, 0.6 },
				drop = 0.48,
				lf = { -0.9, 1.5 },
				rf = { 1.1, -0.9 },
				R = CHIN_R,
				L = { bar = { -0.5, 2.7, 1.4, 0.8, 2.85, 2.85 } },
			},
		},
		{
			limb = "Right Arm",
			load = {
				lean = 4,
				turn = -60,
				hip = { 0.1, 0.1 },
				drop = 0.45,
				lf = { -0.8, 1.2 },
				rf = { 1.1, -1.1 },
				R = HIP_R,
				L = { -1.3, 0.1, 0.3, -1.75, 0.5, 2.2 },
			},
			strike = {
				lean = 26,
				turn = 66,
				hip = { 0, 1.0 },
				drop = 0.62,
				lf = { -0.9, 2.3 },
				rf = { 0.9, -1.4 },
				R = { at = { 0, 3.3, 4.2 } },
				L = OUT_L,
			},
		},
	},
}

-- THE SPECIALS (R and T), in the same styles. Each key: { frame, easing to the next key, pose }; the first and the last are
-- the kit's stance. `strike` is the frame its attack lands on, at its Startup in Config/CombatConfig. More references:
-- JdxDeCjjobA's right-hand panel (Gakuran's heavy attacks: the Muay Thai kick with the body tipped flat, karate's dip and
-- axe kick, boxing's dip and rise) and 1KULyxyPy1M (the taekwondo tornado kick).
local TUCK_R, TUCK_L = { tuck = { 0.5, -0.9, 1.7 } }, { tuck = { -0.5, -0.9, 1.7 } }
local WING_R, WING_L = { 1.55, 0.75, 0, 2.6, 2.0, -0.2 }, { -1.55, 0.75, 0, -2.6, 2.0, -0.2 }
local SPECIALS = {
	-- the Fireball: everything coiled behind the rear hand, then a huge cross; the fire goes on from the fist
	InfR = {
		kit = "Inferno",
		frames = 50,
		strike = 13,
		{
			8,
			"Quad/In",
			{
				lean = -4,
				turn = -66,
				hip = { 0, -0.15 },
				drop = 0.36,
				lf = { -0.5, 1.1 },
				rf = { 0.7, -1.0 },
				R = { 1.55, 0.3, -0.5, 1.75, 0.9, 1.1 },
				L = { at = { 0, 3.6, 3.2 } },
			},
		},
		{
			13,
			"Sine/Out",
			{
				lean = 24,
				turn = 72,
				hip = { 0, 0.95 },
				drop = 0.52,
				lf = { -0.6, 2.0 },
				rf = { 0.6, -1.3 },
				R = { at = { 0, 3.5, 4.2 } },
				L = OUT_L,
			},
		},
		{
			28,
			"Sine/InOut",
			{
				lean = 25,
				turn = 78,
				hip = { 0, 1.0 },
				drop = 0.54,
				lf = { -0.6, 2.0 },
				rf = { 0.6, -1.3 },
				R = { at = { 0, 3.4, 4.2 } },
				L = OUT_L,
			},
		},
	},
	-- the Blastoff: a flying knee with the fire under it
	InfT = {
		kit = "Inferno",
		frames = 40,
		strike = 8,
		{
			5,
			"Quad/In",
			{
				lean = 26,
				turn = -10,
				drop = 0.75,
				lf = { -0.6, 0.7 },
				rf = { 0.7, -0.6 },
				R = PULL_R,
				L = PULL_L,
			},
		},
		{
			8,
			"Sine/Out",
			{
				lean = -6,
				turn = 24,
				hip = { 0, 0.3 },
				rf = { tuck = { 0.4, -0.5, 2.2 }, reach = 1.8 },
				lf = { tuck = { -0.6, -3, -0.9 } },
				R = PULL_R,
				L = CHIN_L,
			},
		},
		{
			24,
			"Sine/InOut",
			{
				lean = 2,
				turn = 20,
				hip = { 0, 0.3 },
				rf = { tuck = { 0.4, -0.8, 2.2 }, reach = 1.8 },
				lf = { tuck = { -0.6, -3, -1.2 } },
				R = PULL_R,
				L = CHIN_L,
			},
		},
	},
	-- the Glacier: karate's axe kick. He dips, the heel goes straight up and chops down, and the ice breaks out of the floor
	FrsR = {
		kit = "Frost",
		frames = 56,
		strike = 18,
		{
			6,
			"Sine/Out",
			{
				lean = 26,
				turn = -24,
				drop = 0.4,
				lf = { -0.5, 1.0 },
				rf = { 0.6, -0.8 },
				R = PULL_R,
				L = CHIN_L,
			},
		},
		{
			13,
			"Quad/In",
			{
				lean = -24,
				turn = 14,
				hip = { -0.15, 0.2 },
				drop = -0.05,
				lf = { -0.35, 0.3 },
				rf = { at = { 0.2, 5.2, 2.6 } },
				R = PULL_R,
				L = OUT_L,
			},
		},
		{
			18,
			"Sine/Out",
			{
				lean = 30,
				turn = 12,
				hip = { 0, 0.6 },
				drop = 0.42,
				lf = { -0.6, -1.0 },
				rf = { 0.4, 1.8 },
				R = PULL_R,
				L = PULL_L,
			},
		},
		{
			34,
			"Sine/InOut",
			{
				lean = 31,
				turn = 14,
				hip = { 0, 0.6 },
				drop = 0.46,
				lf = { -0.6, -1.0 },
				rf = { 0.4, 1.8 },
				R = PULL_R,
				L = PULL_L,
			},
		},
	},
	-- the Frostbite: one long sliding lunge punch, held all the way across the ice
	FrsT = {
		kit = "Frost",
		frames = 40,
		strike = 4,
		{
			4,
			"Sine/Out",
			{
				lean = 16,
				turn = -80,
				hip = { 0, 0.7 },
				drop = 0.6,
				lf = { -0.35, 2.0 },
				rf = { 0.45, -1.1 },
				R = HIP_R,
				L = { at = { 0, 3.3, 4 } },
			},
		},
		{
			26,
			"Sine/InOut",
			{
				lean = 18,
				turn = -84,
				hip = { 0, 0.75 },
				drop = 0.66,
				lf = { -0.35, 2.0 },
				rf = { 0.45, -1.1 },
				R = HIP_R,
				L = { at = { 0, 3.3, 4 } },
			},
		},
	},
	-- the Twister: the tornado kick, a full turn on one foot that winds the wind up
	TmpR = {
		kit = "Tempest",
		frames = 44,
		strike = 15,
		{
			5,
			"Sine/In",
			{
				lean = 8,
				turn = -70,
				drop = 0.28,
				lf = { -0.4, 0.8 },
				rf = { 0.6, -0.7 },
				R = CHIN_R,
				L = CHIN_L,
			},
		},
		{
			8,
			"Linear/In",
			{
				lean = 4,
				turn = 60,
				drop = 0.05,
				lf = { under = true },
				rf = { tuck = { 0.9, -2, 1.0 } },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			11,
			"Linear/In",
			{
				lean = 2,
				turn = 190,
				drop = -0.2,
				lf = { under = true },
				rf = { tuck = { 1.2, -1.6, 1.0 } },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			13,
			"Linear/In",
			{
				lean = 0,
				turn = 315,
				drop = -0.2,
				lf = { under = true },
				rf = { tuck = { 1.2, -1.2, 1.4 } },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			15,
			"Sine/Out",
			{
				lean = -4,
				turn = 76,
				tip = -44,
				hip = { -0.25, 0.5 },
				drop = 0,
				lf = { -0.35, 0.6 },
				rf = { at = { 0.1, 4.0, 3.2 } },
				R = { at = { 1.6, 2.2, -1.2 } },
				L = CHIN_L,
			},
		},
		{
			28,
			"Sine/InOut",
			{
				lean = -4,
				turn = 86,
				tip = -42,
				hip = { -0.25, 0.5 },
				drop = 0.02,
				lf = { -0.35, 0.6 },
				rf = { at = { 0.1, 3.8, 3.2 } },
				R = { at = { 1.6, 2.2, -1.2 } },
				L = CHIN_L,
			},
		},
	},
	-- the Gale Step: gone, and there again behind a flying side kick
	TmpT = {
		kit = "Tempest",
		frames = 40,
		strike = 6,
		{
			3,
			"Quad/In",
			{
				lean = 12,
				turn = -50,
				drop = 0.35,
				lf = { -0.5, 0.9 },
				rf = { 0.6, -0.7 },
				R = CHIN_R,
				L = CHIN_L,
			},
		},
		{
			6,
			"Sine/Out",
			{
				lean = -2,
				turn = 84,
				tip = -46,
				hip = { -0.1, 0.6 },
				drop = -0.35,
				lf = { tuck = { -0.3, -1.4, 1.2 } },
				rf = { at = { 0, 3.6, 4 } },
				R = { 1.4, 0.4, 0, 2.2, -1.3, 0.2 },
				L = CHIN_L,
			},
		},
		{
			22,
			"Sine/InOut",
			{
				lean = -2,
				turn = 86,
				tip = -44,
				hip = { -0.1, 0.6 },
				drop = -0.2,
				lf = { tuck = { -0.3, -1.6, 1.0 } },
				rf = { at = { 0, 3.5, 4 } },
				R = { 1.4, 0.4, 0, 2.2, -1.3, 0.2 },
				L = CHIN_L,
			},
		},
	},
	-- the Feint's open stance: weight back, one hand behind him, the other waving them in, twice
	TrkRTell = {
		kit = "Trickster",
		frames = 48,
		strike = 3,
		{
			3,
			"Sine/InOut",
			{
				lean = -8,
				turn = -58,
				hip = { 0, -0.2 },
				drop = 0.12,
				lf = { -0.35, 0.8 },
				rf = { 0.5, -0.8 },
				R = { 1.4, 0.45, -0.35, 0.7, -0.7, -1.5 },
				L = { -1.35, 0.35, 0.2, -1.75, 0.3, 2.2 },
			},
		},
		{
			11,
			"Sine/InOut",
			{
				lean = -9,
				turn = -56,
				tip = 3,
				hip = { 0, -0.2 },
				drop = 0.14,
				lf = { -0.35, 0.8 },
				rf = { 0.5, -0.8 },
				R = { 1.4, 0.45, -0.35, 0.7, -0.7, -1.5 },
				L = { -1.35, 0.1, 0.35, -1.5, 1.6, 1.4 },
			},
		},
		{
			19,
			"Sine/InOut",
			{
				lean = -8,
				turn = -58,
				hip = { 0, -0.2 },
				drop = 0.12,
				lf = { -0.35, 0.8 },
				rf = { 0.5, -0.8 },
				R = { 1.4, 0.45, -0.35, 0.7, -0.7, -1.5 },
				L = { -1.35, 0.35, 0.2, -1.75, 0.3, 2.2 },
			},
		},
		{
			27,
			"Sine/InOut",
			{
				lean = -9,
				turn = -56,
				tip = 3,
				hip = { 0, -0.2 },
				drop = 0.14,
				lf = { -0.35, 0.8 },
				rf = { 0.5, -0.8 },
				R = { 1.4, 0.45, -0.35, 0.7, -0.7, -1.5 },
				L = { -1.35, 0.1, 0.35, -1.5, 1.6, 1.4 },
			},
		},
		{
			40,
			"Sine/InOut",
			{
				lean = -8,
				turn = -58,
				hip = { 0, -0.2 },
				drop = 0.12,
				lf = { -0.35, 0.8 },
				rf = { 0.5, -0.8 },
				R = { 1.4, 0.45, -0.35, 0.7, -0.7, -1.5 },
				L = { -1.35, 0.35, 0.2, -1.75, 0.3, 2.2 },
			},
		},
	},
	-- the Feint's answer, from behind them: a short, whole-body straight (the one-inch punch)
	TrkR = {
		kit = "Trickster",
		frames = 30,
		strike = 5,
		{
			3,
			"Quad/In",
			{
				lean = 6,
				turn = -40,
				drop = 0.3,
				lf = { -0.4, 1.0 },
				rf = { 0.5, -0.8 },
				R = { 1.35, 0.1, 0.1, 0.9, 0.5, 1.8 },
				L = CHIN_L,
			},
		},
		{
			5,
			"Sine/Out",
			{
				lean = 18,
				turn = 76,
				hip = { 0, 0.75 },
				drop = 0.4,
				lf = { -0.5, 1.8 },
				rf = { 0.5, -1.2 },
				R = { at = { 0, 3.5, 4 } },
				L = OUT_L,
			},
		},
		{
			15,
			"Sine/InOut",
			{
				lean = 19,
				turn = 81,
				hip = { 0, 0.8 },
				drop = 0.42,
				lf = { -0.5, 1.8 },
				rf = { 0.5, -1.2 },
				R = { at = { 0, 3.45, 4 } },
				L = OUT_L,
			},
		},
	},
	-- the Flip: a tucked front flip, the hands throwing the card down as he goes over
	TrkT = {
		kit = "Trickster",
		frames = 36,
		strike = 4,
		{
			4,
			"Sine/In",
			{
				lean = 24,
				turn = 0,
				drop = 0.55,
				lf = { -0.5, 0.5 },
				rf = { 0.5, -0.4 },
				R = WING_R,
				L = WING_L,
			},
		},
		{
			10,
			"Linear/In",
			{
				lean = 120,
				turn = 0,
				rf = TUCK_R,
				lf = TUCK_L,
				R = { 1.3, 0, 0.5, 0.9, -1.2, 1.7 },
				L = { -1.3, 0, 0.5, -0.9, -1.2, 1.7 },
			},
		},
		{
			16,
			"Linear/In",
			{
				lean = 235,
				turn = 0,
				rf = TUCK_R,
				lf = TUCK_L,
				R = { 1.3, 0, 0.5, 0.9, -1.2, 1.7 },
				L = { -1.3, 0, 0.5, -0.9, -1.2, 1.7 },
			},
		},
		{
			21,
			"Sine/Out",
			{
				lean = 340,
				turn = 0,
				rf = { tuck = { 0.6, -2.5, 0.8 } },
				lf = { tuck = { -0.6, -2.5, 0.4 } },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			26,
			"Sine/InOut",
			{
				lean = 14,
				turn = -30,
				drop = 0.45,
				lf = { -0.5, 0.8 },
				rf = { 0.6, -0.7 },
				R = OUT_R,
				L = OUT_L,
			},
		},
	},
	-- the Maul's rush: head down, both hands out to grab; its swings after that are the string's own hooks
	BstR = {
		kit = "Beast",
		frames = 24,
		strike = 7,
		{
			4,
			"Quad/In",
			{
				lean = 26,
				turn = -10,
				drop = 0.6,
				lf = { -0.7, 0.9 },
				rf = { 0.8, -0.9 },
				R = { 1.5, 0.35, -0.2, 2.5, 0.2, 1.2 },
				L = { -1.5, 0.35, -0.2, -2.5, 0.2, 1.2 },
			},
		},
		{
			7,
			"Sine/InOut",
			{
				lean = 34,
				turn = -6,
				hip = { 0, 0.9 },
				drop = 0.6,
				lf = { -0.7, 1.9 },
				rf = { 0.8, -1.2 },
				R = { at = { 0.6, 3.4, 4 } },
				L = { at = { -0.6, 3.4, 4 } },
			},
		},
		{
			13,
			"Sine/InOut",
			{
				lean = 32,
				turn = -10,
				hip = { 0, 0.8 },
				drop = 0.56,
				lf = { -0.7, 1.8 },
				rf = { 0.8, -1.2 },
				R = { at = { 0.3, 3.4, 4 } },
				L = { at = { -0.3, 3.4, 4 } },
			},
		},
	},
	-- the Pounce: the superman punch. Up with the rear fist cocked and the legs scissored, and the fist comes down with him
	BstT = {
		kit = "Beast",
		frames = 64, -- the leap is in the air for about 0.65 s: the fist waits for the landing,
		strike = 6,
		{
			3,
			"Quad/In",
			{
				lean = 28,
				turn = -20,
				drop = 0.75,
				lf = { -0.7, 0.8 },
				rf = { 0.8, -0.7 },
				R = PULL_R,
				L = PULL_L,
			},
		},
		{
			6,
			"Sine/Out",
			{
				lean = 10,
				turn = -50,
				rf = { tuck = { 0.5, -1.0, 1.9 }, reach = 1.9 },
				lf = { tuck = { -0.6, -2.4, -1.4 } },
				R = { 1.5, 0.45, -0.5, 1.8, 1.6, 0.4 },
				L = { at = { -0.2, 3.8, 3.4 } },
			},
		},
		{
			38,
			"Quad/In",
			{
				lean = 14,
				turn = -54,
				rf = { tuck = { 0.5, -1.2, 1.8 }, reach = 1.9 },
				lf = { tuck = { -0.6, -2.4, -1.6 } },
				R = { 1.5, 0.5, -0.6, 1.9, 1.7, 0.1 },
				L = { at = { -0.2, 3.7, 3.4 } },
			},
		},
		{
			47,
			"Sine/Out",
			{
				lean = 40,
				turn = 58,
				hip = { 0, 0.6 },
				drop = 0.6,
				lf = { -0.8, 1.7 },
				rf = { 0.8, -1.2 },
				R = { at = { 0, 2.2, 3.6 } },
				L = OUT_L,
			},
		},
		{
			55,
			"Sine/InOut",
			{
				lean = 41,
				turn = 62,
				hip = { 0, 0.6 },
				drop = 0.64,
				lf = { -0.8, 1.7 },
				rf = { 0.8, -1.2 },
				R = { at = { 0, 2.1, 3.6 } },
				L = OUT_L,
			},
		},
	},
	-- the Breath: the chest fills and the head goes back, then the whole body throws it forward and holds it there
	DrgR = {
		kit = "Dragon",
		frames = 90,
		strike = 21,
		{
			15,
			"Quad/In",
			{
				lean = -20,
				turn = -6,
				chin = -24,
				hip = { 0, -0.2 },
				drop = 0.05,
				lf = { -0.6, 0.9 },
				rf = { 0.7, -0.7 },
				R = WING_R,
				L = WING_L,
			},
		},
		{
			21,
			"Sine/Out",
			{
				lean = 24,
				turn = 0,
				chin = -2,
				hip = { 0, 0.5 },
				drop = 0.42,
				lf = { -0.8, 1.6 },
				rf = { 0.9, -1.0 },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			40,
			"Sine/InOut",
			{
				lean = 22,
				turn = 9,
				chin = -2,
				hip = { 0, 0.5 },
				drop = 0.4,
				lf = { -0.8, 1.6 },
				rf = { 0.9, -1.0 },
				R = OUT_R,
				L = OUT_L,
			},
		},
		{
			68,
			"Sine/InOut",
			{
				lean = 25,
				turn = -9,
				chin = -2,
				hip = { 0, 0.5 },
				drop = 0.44,
				lf = { -0.8, 1.6 },
				rf = { 0.9, -1.0 },
				R = OUT_R,
				L = OUT_L,
			},
		},
	},
	-- the Wingbeat: arms high and wide, then beaten down as the knee drives up
	DrgT = {
		kit = "Dragon",
		frames = 36,
		strike = 6,
		{
			3,
			"Quad/In",
			{
				lean = 14,
				turn = 0,
				drop = 0.6,
				lf = { -0.6, 0.6 },
				rf = { 0.6, -0.5 },
				R = WING_R,
				L = WING_L,
			},
		},
		{
			6,
			"Sine/Out",
			{
				lean = -8,
				turn = 14,
				rf = { tuck = { 0.4, -0.5, 2.2 }, reach = 1.8 },
				lf = { tuck = { -0.6, -3, -0.6 } },
				R = PULL_R,
				L = PULL_L,
			},
		},
		{
			20,
			"Sine/InOut",
			{
				lean = -2,
				turn = 12,
				rf = { tuck = { 0.4, -0.9, 2.1 }, reach = 1.8 },
				lf = { tuck = { -0.6, -3, -0.9 } },
				R = { 1.55, 0.6, 0, 2.7, -0.4, -0.5 },
				L = { -1.55, 0.6, 0, -2.7, -0.4, -0.5 },
			},
		},
	},
	-- the Quake: the board-breaker's punch. Up tall with the fist by the ear, then straight down through the floor
	BrzR = {
		kit = "Bruiser",
		frames = 60,
		strike = 24,
		{
			9,
			"Sine/Out",
			{
				lean = 10,
				turn = -30,
				drop = 0.4,
				lf = { -0.9, 0.9 },
				rf = { 1.0, -0.7 },
				R = HIP_R,
				L = { at = { -0.1, 2.0, 2.4 } },
			},
		},
		{
			18,
			"Quad/In",
			{
				lean = -10,
				turn = -54,
				hip = { 0, -0.1 },
				drop = -0.06,
				lf = { -0.8, 0.8 },
				rf = { 0.9, -0.8 },
				R = { 1.5, 0.6, -0.4, 1.6, 2.5, -0.2 },
				L = { at = { -0.1, 2.2, 2.6 } },
			},
		},
		{
			24,
			"Sine/Out",
			{
				lean = 52,
				turn = 34,
				hip = { 0, 0.2 },
				drop = 1.0,
				lf = { -0.9, 1.2 },
				rf = { 0.9, -1.0 },
				R = { at = { 0.2, 0, 2.0 } },
				L = HIP_L,
			},
		},
		{
			42,
			"Sine/InOut",
			{
				lean = 53,
				turn = 36,
				hip = { 0, 0.2 },
				drop = 1.03,
				lf = { -0.9, 1.2 },
				rf = { 0.9, -1.0 },
				R = { at = { 0.2, 0, 2.0 } },
				L = HIP_L,
			},
		},
	},
	-- the Charge: side-on behind the lead shoulder, the forearm up as a ram, the other arm driving
	BrzT = {
		kit = "Bruiser",
		frames = 40,
		strike = 7,
		{
			4,
			"Quad/In",
			{
				lean = 10,
				turn = -40,
				drop = 0.5,
				lf = { -0.8, 0.8 },
				rf = { 0.9, -0.9 },
				R = HIP_R,
				L = CHIN_L,
			},
		},
		{
			7,
			"Sine/InOut",
			{
				lean = 26,
				turn = -74,
				hip = { 0, 0.7 },
				drop = 0.46,
				lf = { -0.5, 1.7 },
				rf = { 0.7, -1.2 },
				R = HIP_R,
				L = { -1.15, -0.5, 0.6, -0.8, 1.2, 1.0 },
			},
		},
		{
			18,
			"Sine/InOut",
			{
				lean = 28,
				turn = -68,
				hip = { 0, 0.75 },
				drop = 0.5,
				lf = { -0.5, 1.7 },
				rf = { 0.7, -1.2 },
				R = PULL_R,
				L = { -1.15, -0.5, 0.6, -0.8, 1.2, 1.0 },
			},
		},
		{
			29,
			"Sine/InOut",
			{
				lean = 26,
				turn = -74,
				hip = { 0, 0.7 },
				drop = 0.46,
				lf = { -0.5, 1.7 },
				rf = { 0.7, -1.2 },
				R = HIP_R,
				L = { -1.15, -0.5, 0.6, -0.8, 1.2, 1.0 },
			},
		},
	},
}

-- THE SHARED MOVES in each kit's own style: the uppercut (M1 then Space, a launcher), the slam (M1 in the air), the
-- counter (from a block) and the dash punch. References: the owner's toolbox clips "m1 (downslam)" (an axe kick falling out
-- of the air), "m1 (uppercut)" (a crouch with the fists back, then the body stretched up and leaning away), "DashM1" (the
-- body pitched flat, the back leg kicked up) and "Air Down" (the rolling heel), study/toolbox_anims/sheets/punch_3 and 4.
-- The strike is at the move's own windup: uppercut 0.14 s, slam 0.3 s (the dive, held to the landing), counter 0.06 s,
-- dash punch 0.04 s (the dash is its wind-up).
local function hitOf(kit, n, changes)
	return with(KITS[kit].hits[n].strike, changes or {})
end
local COCKED_R = { 1.5, 0.5, -0.6, 1.9, 1.7, 0.1 }
local SCISSOR_R, SCISSOR_L =
	{ tuck = { 0.5, -1.0, 1.9 }, reach = 1.9 }, { tuck = { -0.6, -2.4, -1.4 } }

-- UPPERCUTS: { crouched, stretched }
local UPPERCUTS = {
	-- the lead uppercut out of a dip
	Inferno = {
		"Left Arm",
		{
			lean = 24,
			turn = 32,
			drop = 0.62,
			lf = { -0.6, 0.9 },
			rf = { 0.7, -0.7 },
			R = CHIN_R,
			L = { -1.45, 0, 0, -1.2, -1.5, 1.0 },
		},
		{
			lean = -14,
			turn = -42,
			hip = { 0, 0.3 },
			drop = -0.06,
			lf = { -0.5, 0.9 },
			rf = { 0.6, -0.6 },
			R = CHIN_R,
			L = { at = { 0, 6.4, 2.3 } },
		},
	},
	-- a front kick that goes up under the chin
	Frost = {
		"Right Leg",
		{
			lean = 14,
			turn = -20,
			drop = 0.3,
			lf = { -0.5, 0.7 },
			rf = { 0.6, -0.9 },
			R = CHIN_R,
			L = CHIN_L,
		},
		{
			lean = -32,
			turn = 12,
			hip = { -0.1, 0.3 },
			drop = -0.06,
			lf = { -0.35, 0.2 },
			rf = { at = { 0.1, 6.4, 2.6 } },
			R = PULL_R,
			L = OUT_L,
		},
	},
	-- the leg straight up, the body tipped right over
	Tempest = {
		"Right Leg",
		{
			lean = 10,
			turn = -54,
			drop = 0.35,
			lf = { -0.4, 0.8 },
			rf = { 0.6, -0.7 },
			R = CHIN_R,
			L = CHIN_L,
		},
		{
			lean = -4,
			turn = 80,
			tip = -62,
			hip = { -0.3, 0.3 },
			drop = -0.05,
			lf = { -0.3, 0.3 },
			rf = { at = { 0.1, 7, 1.7 } },
			R = { at = { 1.6, 2.2, -1.2 } },
			L = CHIN_L,
		},
	},
	-- slips to the side, then comes up on the inside
	Trickster = {
		"Right Arm",
		{
			lean = 18,
			turn = -34,
			tip = 16,
			hip = { 0.3, 0 },
			drop = 0.55,
			lf = { -0.5, 0.8 },
			rf = { 0.7, -0.7 },
			R = { 1.45, 0, 0, 1.2, -1.5, 1.0 },
			L = CHIN_L,
		},
		{
			lean = -16,
			turn = 52,
			hip = { 0, 0.4 },
			drop = -0.04,
			lf = { -0.5, 1.0 },
			rf = { 0.5, -0.7 },
			R = { at = { 0, 6.3, 2.3 } },
			L = { -1.4, 0.45, -0.35, -0.7, -0.7, -1.5 },
		},
	},
	-- both fists ripped up from the floor
	Beast = {
		"Right Arm",
		{
			lean = 36,
			turn = 0,
			drop = 0.85,
			lf = { -0.7, 0.7 },
			rf = { 0.8, -0.6 },
			R = PULL_R,
			L = PULL_L,
		},
		{
			lean = -18,
			turn = 0,
			hip = { 0, 0.4 },
			drop = -0.06,
			lf = { -0.7, 0.7 },
			rf = { 0.7, -0.6 },
			R = { at = { 0.7, 6.4, 2.3 } },
			L = { at = { -0.7, 6.4, 2.3 } },
		},
	},
	-- the rising elbow: the arm stays short, the whole side drives up behind it
	Dragon = {
		"Right Arm",
		{
			lean = 18,
			turn = -40,
			drop = 0.5,
			lf = { -0.6, 0.9 },
			rf = { 0.7, -0.7 },
			R = { 1.45, 0, 0.2, 1.1, 0.4, 2.0 },
			L = CHIN_L,
		},
		{
			lean = -8,
			turn = 56,
			hip = { 0, 0.6 },
			drop = -0.06,
			lf = { -0.6, 1.0 },
			rf = { 0.6, -0.8 },
			R = { bar = { 0.4, 3.9, 1.5, 0, 5.6, 2.4 } },
			L = CHIN_L,
		},
	},
	-- from the knee: the deepest and the heaviest
	Bruiser = {
		"Right Arm",
		{
			lean = 34,
			turn = -44,
			drop = 0.95,
			lf = { -0.9, 0.9 },
			rf = { 1.0, -0.8 },
			R = { 1.5, -0.1, -0.4, 1.4, -1.7, 0.4 },
			L = CHIN_L,
		},
		{
			lean = -12,
			turn = 60,
			hip = { 0, 0.4 },
			drop = -0.06,
			lf = { -0.8, 0.9 },
			rf = { 0.8, -0.8 },
			R = { at = { 0, 6.3, 2.4 } },
			L = HIP_L,
		},
	},
}

-- SLAMS: { raised in the air, driven down }
local SLAMS = {
	-- the diving cross
	Inferno = {
		"Right Arm",
		{
			lean = 10,
			turn = -58,
			rf = SCISSOR_R,
			lf = SCISSOR_L,
			R = COCKED_R,
			L = { at = { -0.2, 3.2, 3.2 } },
		},
		{
			lean = 44,
			turn = 58,
			hip = { 0, 0.4 },
			drop = 0.7,
			lf = { -0.6, 1.4 },
			rf = { 0.7, -1.1 },
			R = { at = { 0, 1.0, 3.0 } },
			L = OUT_L,
		},
	},
	-- the stamp: one leg locked straight down
	Frost = {
		"Right Leg",
		{
			lean = 14,
			turn = -10,
			rf = { tuck = { 0.5, -0.2, 1.9 }, reach = 1.6 },
			lf = { tuck = { -0.6, -2.6, -1.0 } },
			R = WING_R,
			L = WING_L,
		},
		{
			lean = 10,
			turn = 6,
			hip = { 0, 0.1 },
			drop = 0.35,
			lf = { -0.6, -0.9 },
			rf = { 0.4, 0.7 },
			R = PULL_R,
			L = HIP_L,
		},
	},
	-- the falling axe kick
	Tempest = {
		"Right Leg",
		{
			lean = -18,
			turn = 10,
			lf = { tuck = { -0.5, -2.4, 0.4 } },
			rf = { at = { 0.2, 7, 2.4 } },
			R = OUT_R,
			L = OUT_L,
		},
		{
			lean = 28,
			turn = 14,
			hip = { 0, 0.4 },
			drop = 0.45,
			lf = { -0.6, -1.0 },
			rf = { 0.4, 1.7 },
			R = PULL_R,
			L = PULL_L,
		},
	},
	Trickster = { "Right Leg" }, -- the rolling heel: its keys are below
	-- both fists overhead, brought down together
	Beast = {
		"Right Arm",
		{
			lean = -16,
			turn = 0,
			rf = { tuck = { 0.6, -2.2, -1.2 } },
			lf = { tuck = { -0.6, -2.2, -1.2 } },
			R = { 1.1, 0.8, -0.1, 0.6, 2.6, -0.7 },
			L = { -1.1, 0.8, -0.1, -0.6, 2.6, -0.7 },
		},
		{
			lean = 50,
			turn = 0,
			hip = { 0, 0.2 },
			drop = 0.9,
			lf = { -0.8, 0.9 },
			rf = { 0.8, -0.7 },
			R = { at = { 0.4, 0.4, 2.7 } },
			L = { at = { -0.4, 0.4, 2.7 } },
		},
	},
	-- the flying elbow
	Dragon = {
		"Right Arm",
		{
			lean = 6,
			turn = -52,
			rf = SCISSOR_R,
			lf = SCISSOR_L,
			R = { 1.35, 1.0, -0.2, 1.2, 2.5, 0.7 },
			L = { at = { -0.2, 3.4, 3.2 } },
		},
		{
			lean = 40,
			turn = 54,
			hip = { 0, 0.4 },
			drop = 0.66,
			lf = { -0.7, 1.4 },
			rf = { 0.7, -1.0 },
			R = { bar = { 0.5, 2.9, 1.8, -0.4, 1.5, 2.8 } },
			L = CHIN_L,
		},
	},
	-- the hammer fist, down on one knee behind it
	Bruiser = {
		"Right Arm",
		{
			lean = -8,
			turn = -50,
			rf = { tuck = { 0.7, -2.2, 0.6 } },
			lf = { tuck = { -0.7, -2.2, -0.8 } },
			R = { 1.5, 0.6, -0.4, 1.6, 2.5, -0.2 },
			L = { at = { -0.3, 2.6, 3.0 } },
		},
		{
			lean = 52,
			turn = 34,
			hip = { 0, 0.2 },
			drop = 1.0,
			lf = { -0.9, 1.2 },
			rf = { 0.9, -1.0 },
			R = { at = { 0.2, 0, 2.0 } },
			L = HIP_L,
		},
	},
}

-- COUNTERS: the kit's quickest real answer, straight out of the block
local COUNTERS = {
	Inferno = { "Left Arm", hitOf("Inferno", 3) }, -- the check hook
	Frost = { "Right Arm", hitOf("Frost", 2) }, -- the reverse punch
	Tempest = { "Left Leg", hitOf("Tempest", 1) }, -- the cut kick
	Trickster = { "Left Arm", hitOf("Trickster", 1) }, -- the stop hit
	-- Lethwei's own weapon: the headbutt
	Beast = {
		"Head",
		{
			lean = 46,
			turn = 0,
			chin = 34,
			hip = { 0, 1.1 },
			drop = 0.5,
			lf = { -0.7, 1.7 },
			rf = { 0.8, -1.0 },
			R = PULL_R,
			L = PULL_L,
		},
	},
	Dragon = { "Right Arm", hitOf("Dragon", 2) }, -- the short elbow
	-- the rear hook to the ribs
	Bruiser = {
		"Right Arm",
		{
			lean = 16,
			turn = 60,
			tip = 6,
			hip = { 0.1, 0.5 },
			drop = 0.45,
			lf = { -0.9, 1.4 },
			rf = { 1.0, -0.9 },
			R = { bar = { 0.5, 2.7, 1.4, -0.8, 2.85, 2.85 } },
			L = CHIN_L,
		},
	},
}

-- DASH PUNCHES: the body arrives flat out, the back leg still in the air behind it
local DASHES = {
	Inferno = {
		"Right Arm",
		{
			lean = 40,
			turn = 62,
			hip = { 0, 0.6 },
			drop = 0.3,
			rf = { 0.5, 1.2 },
			lf = { at = { -0.7, 1.9, -3 } },
			R = { at = { 0, 3.2, 4 } },
			L = OUT_L,
		},
	},
	Frost = { "Right Arm", hitOf("Frost", 4, { lean = 18, drop = 0.66 }) },
	Tempest = {
		"Right Leg",
		hitOf("Tempest", 2, { drop = -0.25, lf = { tuck = { -0.4, -2.4, -0.4 } } }),
	},
	Trickster = { "Left Arm", hitOf("Trickster", 3, { lean = 34, drop = 0.75 }) },
	Beast = {
		"Right Arm",
		{
			lean = 36,
			turn = 58,
			hip = { 0, 0.7 },
			drop = 0.3,
			rf = { 0.6, 1.2 },
			lf = { at = { -0.8, 1.7, -3 } },
			R = { bar = { 0.6, 3.4, 1.5, -0.8, 3.4, 3.0 } },
			L = OUT_L,
		},
	},
	Dragon = {
		"Right Leg",
		{
			lean = -24,
			turn = 20,
			hip = { -0.15, 0.6 },
			drop = -0.04,
			lf = { -0.35, 0.3 },
			rf = { at = { 0, 3.4, 3.9 } },
			R = PULL_R,
			L = CHIN_L,
		},
	},
	Bruiser = { "Right Arm", hitOf("Bruiser", 4) },
}

-- the same pose a little further on, so a held end is never frozen
local function settle(p, sign)
	return with(p, { turn = (p.turn or 0) + sign * 5, lean = (p.lean or 0) + 1.5 })
end
for id, kit in KITS do
	local p = kit.prefix
	local up, slam, counter, dash = UPPERCUTS[id], SLAMS[id], COUNTERS[id], DASHES[id]
	SPECIALS[`{p}Up`] = {
		kit = id,
		frames = 36,
		strike = 8,
		limb = up[1],
		{ 4, "Quad/In", up[2] },
		{ 8, "Sine/Out", up[3] },
		{ 18, "Sine/InOut", settle(up[3], if (up[3].turn or 0) < 0 then -1 else 1) },
	}
	if id == "Trickster" then
		SPECIALS[`{p}Slam`] = {
			kit = id,
			frames = 48,
			strike = 18,
			limb = slam[1],
			{
				4,
				"Sine/In",
				{ lean = 40, turn = 0, rf = TUCK_R, lf = TUCK_L, R = WING_R, L = WING_L },
			},
			{
				9,
				"Linear/In",
				{ lean = 150, turn = 0, rf = TUCK_R, lf = TUCK_L, R = OUT_R, L = OUT_L },
			},
			{
				14,
				"Linear/In",
				{
					lean = 260,
					turn = 0,
					rf = { tuck = { 0.5, -2.8, 0.6 } },
					lf = TUCK_L,
					R = OUT_R,
					L = OUT_L,
				},
			},
			{
				18,
				"Sine/Out",
				{
					lean = -12,
					turn = 8,
					hip = { 0, 0.1 },
					drop = 0.4,
					lf = { -0.6, -0.9 },
					rf = { 0.4, 1.0 },
					R = OUT_R,
					L = OUT_L,
				},
			},
			{
				32,
				"Sine/InOut",
				{
					lean = 12,
					turn = 4,
					hip = { 0, 0.2 },
					drop = 0.5,
					lf = { -0.6, -0.9 },
					rf = { 0.4, 1.0 },
					R = OUT_R,
					L = OUT_L,
				},
			},
		}
	else
		SPECIALS[`{p}Slam`] = {
			kit = id,
			frames = 48,
			strike = 18,
			limb = slam[1],
			{ 7, "Sine/InOut", slam[2] },
			{ 14, "Quad/In", settle(slam[2], -1) },
			{ 18, "Sine/Out", slam[3] },
			{ 34, "Sine/InOut", settle(slam[3], 1) },
		}
	end
	SPECIALS[`{p}Ctr`] = {
		kit = id,
		frames = 28,
		strike = 4,
		limb = counter[1],
		{ 4, "Sine/Out", counter[2] },
		{ 13, "Sine/InOut", settle(counter[2], if (counter[2].turn or 0) < 0 then -1 else 1) },
	}
	SPECIALS[`{p}Dash`] = {
		kit = id,
		frames = 36,
		strike = 3,
		limb = dash[1],
		{ 3, "Sine/Out", dash[2] },
		{ 16, "Sine/InOut", settle(dash[2], if (dash[2].turn or 0) < 0 then -1 else 1) },
	}
end

-- THE ULTIMATES' whole-body clips, one for each fighter, on the cutscene's clock (Core/UltimateFlashover holds the beats;
-- frames are 60ths). Each starts and ends on its own pose, not on the stance.
-- FLASHOVER, the Inferno's: ONE punch. The owner on the first version (a jab, a hook, a cross and a kick, 2026-12-02): "i
-- want the finisher to be very fast but this one has a multi hit combo. i just want a finishing move thats all", "the
-- punch isnt hitting the torso and the victim is crouching for some reason". So the victim stands UPRIGHT on straight legs
-- and the fist meets the middle of the chest (lune/flashover_gap measures it).
local INF = KITS.Inferno
local HANG_R, HANG_L = { 1.5, 0.45, 0.05, 1.6, -1.5, 0.2 }, { -1.5, 0.45, 0.05, -1.6, -1.5, 0.2 }
local ULT_COIL = {
	lean = 16,
	turn = -64,
	hip = { 0, -0.1 },
	drop = 0.4,
	lf = { -0.5, 1.1 },
	rf = { 0.7, -1.0 },
	R = { 1.55, 0.35, -0.6, 1.7, 0.75, 1.0 },
	L = { at = { 0, 3.5, 3.2 } },
}
local ULT_PUNCH = {
	lean = 18,
	turn = 66,
	hip = { 0, 0.75 },
	drop = 0.4,
	lf = { -0.6, 1.8 },
	rf = { 0.6, -1.3 },
	R = { at = { 0, 3.02, 3.9 } },
	L = OUT_L,
}
local STAND = {
	lean = 3,
	turn = -4,
	lf = { -0.5, 0.1 },
	rf = { 0.5, -0.1 },
	R = HANG_R,
	L = HANG_L,
	chin = 8,
}
local ULTS = {
	InfUlt = {
		frames = 111,
		{ 0, "Sine/Out", INF.stance },
		{ 9, "Sine/InOut", ULT_COIL },
		{ 18, "Quad/In", with(ULT_COIL, { turn = -72, drop = 0.5 }) },
		-- the dash: the fist stays back the whole way
		{
			23,
			"Sine/InOut",
			with(ULT_COIL, {
				lean = 42,
				turn = -58,
				hip = { 0, 0.4 },
				lf = { tuck = { -0.5, -1.7, 1.6 } },
				rf = { at = { 0.6, 1.2, -3.4 } },
			}),
		},
		{
			28,
			"Quad/In",
			with(ULT_COIL, {
				lean = 36,
				turn = -60,
				hip = { 0, 0.4 },
				lf = { tuck = { -0.5, -2.2, 1.6 } },
				rf = { at = { 0.6, 0.9, -3.2 } },
			}),
		},
		-- the punch, buried
		{ 31, "Sine/Out", ULT_PUNCH },
		{ 63, "Quad/In", with(ULT_PUNCH, { turn = 72, lean = 20 }) },
		-- the boom: driven through
		{
			68,
			"Sine/Out",
			with(ULT_PUNCH, {
				turn = 88,
				lean = 24,
				hip = { 0, 1.15 },
				drop = 0.5,
				R = { at = { 0, 3.2, 4.6 } },
			}),
		},
		{
			86,
			"Sine/InOut",
			with(
				ULT_PUNCH,
				{ turn = 92, lean = 25, hip = { 0, 1.2 }, drop = 0.5, R = { at = { 0, 3.2, 4.6 } } }
			),
		},
		{ 111, "Linear/In", INF.stance },
	},
	-- the one it happens to (their forward is toward the attacker)
	InfUltHit = {
		frames = 111,
		{ 0, "Sine/InOut", STAND },
		{ 30, "Quad/Out", STAND },
		-- the fist: the chest gives, the head and hands follow late; the legs stay straight
		{
			33,
			"Sine/InOut",
			with(STAND, {
				lean = 12,
				turn = 0,
				hip = { 0, -0.2 },
				R = { 1.5, 0.4, -0.35, 1.8, -0.75, -1.9 },
				L = { -1.5, 0.4, -0.35, -1.8, -0.75, -1.9 },
				chin = 20,
			}),
		},
		-- heating up: pushed up off the fist, the head going back
		{
			63,
			"Quad/In",
			with(STAND, {
				lean = -4,
				turn = 0,
				hip = { 0, -0.1 },
				R = { 1.5, 0.4, -0.35, 1.8, -0.75, -1.9 },
				L = { -1.5, 0.4, -0.35, -1.8, -0.75, -1.9 },
				chin = -26,
			}),
		},
		-- the boom: thrown back from the chest, everything else left behind
		{
			68,
			"Sine/Out",
			{
				lean = 26,
				turn = 0,
				hip = { 0, -0.4 },
				rf = { tuck = { 0.6, -2.9, 1.3 } },
				lf = { tuck = { -0.6, -2.8, 1.7 } },
				R = { 1.5, 0.4, 0.4, 1.7, 0.2, 2.3 },
				L = { -1.5, 0.4, 0.4, -1.7, 0.0, 2.3 },
				chin = 30,
			},
		},
		{
			111,
			"Linear/In",
			{
				lean = 30,
				turn = 6,
				rf = { tuck = { 0.8, -2.4, 1.8 } },
				lf = { tuck = { -0.7, -2.1, 2.2 } },
				R = { 1.5, 0.4, 0.4, 2.1, 0.7, 2.2 },
				L = { -1.5, 0.4, 0.4, -2.1, 0.5, 2.2 },
				chin = 10,
			},
		},
	},
}

local ORDER = { "Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }
local function text(p)
	local out = {}
	for _, name in ORDER do
		if p[name] then
			local n = {}
			for i, v in p[name] do
				n[i] = string.format("%.2f", v):gsub("%.?0+$", ""):gsub("^%-0$", "0")
			end
			table.insert(out, `["{name}"] = \{ {table.concat(n, ", ")} }`)
		end
	end
	return `\{ {table.concat(out, ", ")} }`
end

local lines = {
	"--!strict",
	"-- WRITTEN BY design/kits/pose_kit_styles.luau: change the poses there, then run it. The elemental kits' fighting",
	"-- styles: each one's stance, block and M1 string, from real martial arts (the references are listed there). Keys as",
	"-- Shared/KitClipBake reads them. Light hits are 20 frames with the strike on frame 6, each ending on the next one's",
	"-- load; finishers are 40 with the strike on 11. `limb` is what lands.",
	"-- `whole`: it needs its legs (a kick, a leap), so it has no legless twin for throwing on the run.",
	"-- (Not formatted: spread out, this data nears the 200,000 characters Studio allows in a script.)",
	"-- stylua: ignore",
	"return {",
}
local function clip(name, def, keys)
	table.insert(lines, `\t{name} = \{`)
	for _, line in def do
		table.insert(lines, `\t\t{line},`)
	end
	table.insert(lines, "\t\tkeys = {")
	for _, key in keys do
		table.insert(lines, `\t\t\t\{ {key[1]}, "{key[2]}", {text(key[3])} },`)
	end
	table.insert(lines, "\t\t},")
	table.insert(lines, "\t},")
end

for _, id in { "Inferno", "Frost", "Tempest", "Trickster", "Beast", "Dragon", "Bruiser" } do
	local kit = KITS[id]
	table.insert(lines, `\t-- {id}. {kit.about}`)
	local stance, swell, length = kit.stance, kit.breath[1], kit.breath[2]
	local rest = pose(stance)
	local up = pose(with(stance, { lean = stance.lean + swell, drop = stance.drop + 0.04 }))
	local body, arms =
		table.clone(up), { ["Right Arm"] = up["Right Arm"], ["Left Arm"] = up["Left Arm"] }
	body["Right Arm"], body["Left Arm"] = nil, nil
	clip(`{kit.prefix}Stance`, { `frames = {length}`, "loop = true", 'priority = "Idle"' }, {
		{ 0, "Sine/InOut", rest },
		{ math.floor(length * 0.46), "Sine/InOut", body },
		{ math.floor(length * 0.56), "Sine/InOut", arms }, -- the hands follow the chest a little late
		{ length, "Linear/In", rest },
	})
	-- no legs: a blocker can step
	local guard =
		with(stance, { R = kit.block.R, L = kit.block.L, lean = stance.lean + 4, chin = 14 })
	guard.rf, guard.lf = nil, nil
	local held = with(guard, { lean = guard.lean + 1 })
	clip(`{kit.prefix}BlockRun`, { "frames = 72", "loop = true", 'priority = "Action"' }, {
		{ 0, "Sine/InOut", pose(guard) },
		{ 36, "Sine/InOut", pose(held) },
		{ 72, "Linear/In", pose(guard) },
	})
	for i, hit in kit.hits do
		local load = hit.load or stance
		local nextHit = kit.hits[i + 1]
		local after = if nextHit then nextHit.load else stance
		local strike = hit.strike
		-- wound a little past the load, then the strike; after it the body keeps turning a touch while the limb holds
		local sign = if (strike.turn or 0) > (load.turn or 0) then 1 else -1
		local wound = with(load, {
			turn = (load.turn or 0) - sign * (if nextHit then 8 else 14),
			drop = (load.drop or 0) + (if nextHit then 0.04 else 0.12),
		})
		local held2 = with(strike, { turn = strike.turn + sign * 5, lean = strike.lean + 1 })
		local frames, cock, land, hold = 20, 3, 6, 12
		if not nextHit then
			frames, cock, land, hold = 40, 7, 11, 24
		end
		local fields = { `frames = {frames}`, `strike = {land}`, `limb = "{hit.limb}"` }
		if string.find(hit.limb, "Leg") then
			table.insert(fields, "whole = true")
		end
		clip(`{kit.prefix}Hit{i}`, fields, {
			{ 0, "Sine/Out", pose(load) },
			{ cock, "Quad/In", pose(wound) },
			{ land, "Sine/Out", pose(strike) },
			{ hold, "Sine/InOut", pose(held2) },
			{ frames, "Sine/InOut", pose(after) },
		})
	end
end
table.insert(lines, "\t-- THE SPECIALS")
local names = {}
for name in SPECIALS do
	table.insert(names, name)
end
table.sort(names)
for _, name in names do
	local def = SPECIALS[name]
	local stance = pose(KITS[def.kit].stance)
	local keys = { { 0, "Sine/InOut", stance } }
	for _, key in def do
		if type(key) == "table" then
			table.insert(keys, { key[1], key[2], pose(key[3]) })
		end
	end
	table.sort(keys, function(x, y)
		return x[1] < y[1]
	end)
	table.insert(keys, { def.frames, "Linear/In", stance })
	local fields = { `frames = {def.frames}`, `strike = {def.strike}` }
	if def.limb then
		table.insert(fields, `limb = "{def.limb}"`)
	end
	-- only a counter with the fists leaves the legs free to run
	if not (string.sub(name, 4) == "Ctr" and string.find(def.limb, "Arm")) then
		table.insert(fields, "whole = true")
	end
	clip(name, fields, keys)
end
table.insert(lines, "\t-- THE ULTIMATES")
for _, name in { "InfUlt", "InfUltHit" } do
	local def, keys = ULTS[name], {}
	for _, key in def do
		if type(key) == "table" then
			table.insert(keys, { key[1], key[2], pose(key[3]) })
		end
	end
	table.sort(keys, function(x, y)
		return x[1] < y[1]
	end)
	clip(name, { `frames = {def.frames}`, "whole = true" }, keys)
end
table.insert(lines, "} :: any")
fs.writeFile("src/shared/Config/AnimClipsKitStyles.luau", table.concat(lines, "\n") .. "\n")
