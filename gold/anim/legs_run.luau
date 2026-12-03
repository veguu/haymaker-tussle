-- Runs the game's own leg maths (Core/Legs) on dumped poses, for filming and checking. CFrames are 12 numbers.
-- lune run gold/anim/legs_run.luau bend <in> <out>    in: { clip = { { torso, right, left } ... } }, out: the same, legs only
-- lune run gold/anim/legs_run.luau walk <in> <out>    in: { torso, forward = studs per frame, punches = { frames }, sides = { 1 or -1 } }
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Legs = require("../../src/shared/Core/Legs") :: any
local CF = roblox.CFrame :: any
local mode, from, to = process.args[1], process.args[2], process.args[3]
local job = serde.decode("json", fs.readFile(from))
local out: any = {}
local function cf(numbers: { number }): any
	return CF.new(table.unpack(numbers))
end

if mode == "bend" then
	for name, frames in job do
		local list = {}
		for i, f in frames do
			local torso = cf(f[1])
			list[i] = {
				{ Legs.bend(torso, cf(f[2])):GetComponents() },
				{ Legs.bend(torso, cf(f[3])):GetComponents() },
			}
		end
		out[name] = list
	end
else
	local w = Legs.new(0, 0, 0)
	local slid = 0
	for i, at in job.forward do
		local v = (at - (job.forward[i - 1] or at)) * 60
		if table.find(job.punches, i - 1) then
			Legs.punch(
				w,
				0,
				-job.forward[math.min(i + 17, #job.forward)],
				job.sides[table.find(job.punches, i - 1)],
				0,
				job.kicks[table.find(job.punches, i - 1)]
			)
		end
		local legs = {}
		local before =
			{ { w.right.x, w.right.z, w.right.swing }, { w.left.x, w.left.z, w.left.swing } }
		local _, behind, up = Legs.ride(w, 1 / 60, 0, -v)
		local torso = cf(job.torso[i]) + roblox.Vector3.new(0, up, behind) -- as it is seen
		Legs.watch(w, 1 / 60, torso)
		Legs.update(w, 1 / 60, 0, -at + behind, 0, -v, 0)
		for k, foot in { w.right, w.left } do
			if not foot.swing and not before[k][3] then
				slid += math.abs(foot.x - before[k][1]) + math.abs(foot.z - before[k][2])
			end
			legs[k] = {
				Legs.pose(torso, foot.side, foot.x, foot.z + at, foot.up, foot.step)
					:GetComponents(),
			}
		end
		legs[3] = { torso:GetComponents() }
		out[i] = legs
	end
	print(string.format("planted feet slid %.3f studs in all", slid))
end
fs.writeFile(to, serde.encode("json", out))
