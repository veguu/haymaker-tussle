-- A whole M1 string's legs as the game blends them (client/LiveLegs, line for line), for filming. CFrames are 12 numbers.
-- lune run gold/anim/live_run.luau <in> <out>
-- in: { torso, right, left = keyed poses per frame, forward = studs per frame, hits = { { at, steps, kicking = part?, side } } }
-- A hit that does not step keeps the legs its clip was keyed with. out: { { right, left, torso } ... }
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Legs = require("../../src/shared/Core/Legs") :: any
local CF, V3 = roblox.CFrame :: any, roblox.Vector3 :: any
local FADE_IN, FADE_OUT, DT, FADE_IN_AFTER_KICK = 0.05, 0.15, 1 / 60, 0.15
local PLANT_LIFT = 0.15 -- (LiveLegs) a planting kick's standing foot counts as lifted this far off the floor
local job = serde.decode("json", fs.readFile(process.args[1]))
local out: any = {}
local walker: any, weight = nil, 0
local own, kicked = { 0, 0 }, {} :: any
local released = { false, false } -- (LiveLegs) a planting kick's foot its clip has lifted
local settled = 0 -- how far the body has really stepped forward settling after strings (Legs.settleStep)
for i, at in job.forward do
	local hit
	for _, h in job.hits do
		if h.at <= i - 1 then
			hit = h
		end
	end
	local v = (at - (job.forward[i - 1] or at)) * 60
	local keyed = { CF.new(table.unpack(job.right[i])), CF.new(table.unpack(job.left[i])) }
	if hit.at == i - 1 and hit.steps then
		if not walker or weight <= 0 then
			walker = Legs.new(0, -at, 0)
			for k, foot in { walker.right, walker.left } do
				local sole = if own[k] > 0 then V3.new(0, 9, 0) else keyed[k] * V3.new(0, -1, 0)
				Legs.startFrom(foot, sole.X, sole.Z - at, sole.Y + 3)
			end
			walker.home = true
		end
		Legs.punch(
			walker,
			0,
			-job.forward[math.min(i + 17, #job.forward)],
			hit.side,
			0,
			hit.kicking ~= nil
		)
	end
	-- a planting kick (its clip's `plant`): the walking feet hold until the clip lifts its standing foot (LiveLegs)
	local held = { false, false }
	if not hit.plant or hit.at == i - 1 then
		released = { false, false }
	end
	if hit.plant and hit.kicking then
		for k = 1, 2 do
			if not released[k] then
				local low = math.huge -- (LiveLegs) the foot's lowest corner, not its sole's centre
				for _, x in { -0.5, 0.5 } do
					for _, z in { -0.5, 0.5 } do
						low = math.min(low, (keyed[k] * V3.new(x, -1, z)).Y)
					end
				end
				held[k] = low < PLANT_LIFT - 3
					and walker ~= nil
					and weight > 0
				released[k] = not held[k]
			end
		end
	end
	weight = if (hit.steps or held[1] or held[2]) and walker
		then math.min(
			weight + DT / (if own[1] > 0 or own[2] > 0 then FADE_IN_AFTER_KICK else FADE_IN),
			1
		)
		else math.max(weight - DT / FADE_OUT, 0)
	if weight <= 0 then
		walker = nil
	end
	local torso = CF.new(table.unpack(job.torso[i]))
	local shift = V3.new(0, 0, 0)
	if walker then
		local x, behind, up = Legs.ride(walker, DT, 0, -v)
		Legs.watch(walker, DT, torso)
		Legs.update(walker, DT, x, -at - settled + behind, 0, -v, 0)
		local _, dz = Legs.settleStep(walker, DT) -- the game moves the body by this; here the torso shows it
		settled -= dz
		shift = V3.new(x, up, behind) * weight + V3.new(0, 0, -settled)
	end
	torso += shift
	local legs: any = {}
	for k, side in { 1, -1 } do
		local leg = keyed[k] + shift
		local kicks = (hit.kicking == (if k == 1 then "Right Leg" else "Left Leg") or released[k])
			and not held[k]
		own[k] = if kicks then math.min(own[k] + DT * 12, 1) else math.max(own[k] - DT * 7, 0)
		if kicks then
			kicked[k] = leg
		end
		local posed = Legs.bend(torso, leg)
			:Lerp(if walker and not kicks then kicked[k] or leg else leg, own[k])
		if walker then
			local foot = if side > 0 then walker.right else walker.left
			local walking = Legs.pose(torso, side, foot.x, foot.z + at, foot.up, foot.step)
			posed = posed:Lerp(walking, weight * (1 - own[k]))
		end
		legs[k] = { posed:GetComponents() }
	end
	legs[3] = { torso:GetComponents() }
	out[i] = legs
end
fs.writeFile(process.args[2], serde.encode("json", out))
