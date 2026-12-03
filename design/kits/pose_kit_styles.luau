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
-- A foot is { x, f } planted (the leg runs from there to the hip, so it cannot slide), or { at = {x, y, f} } kicking.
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
	local want = CFrame.Angles(-rad(p.chin or 6), rad((p.turn or 0) * 0.12), 0)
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
		if (p.turn or 0) > 15 and not rf.at and not lf.at and lf[2] > rf[2] then
			rf, lf = { -lf[1], lf[2] }, { -rf[1], rf[2] }
		end
		for name, spec in { ["Right Leg"] = rf, ["Left Leg"] = lf } do
			local side = if name == "Right Leg" then 1 else -1
			local hipAt = torso * V(side * 0.5, -1, 0)
			local tip
			if spec.at then
				tip = hipAt + (floorPoint(spec.at) - hipAt).Unit * (spec.reach or 2.1)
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
		clip(
			`{kit.prefix}Hit{i}`,
			{ `frames = {frames}`, `strike = {land}`, `limb = "{hit.limb}"` },
			{
				{ 0, "Sine/Out", pose(load) },
				{ cock, "Quad/In", pose(wound) },
				{ land, "Sine/Out", pose(strike) },
				{ hold, "Sine/InOut", pose(held2) },
				{ frames, "Sine/InOut", pose(after) },
			}
		)
	end
end
table.insert(lines, "} :: any")
fs.writeFile("src/shared/Config/AnimClipsKitStyles.luau", table.concat(lines, "\n") .. "\n")
