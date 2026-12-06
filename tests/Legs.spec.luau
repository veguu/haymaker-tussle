-- The owner's rules for legs (Core/Legs): the foot is never in front of the knee, and a planted foot never slides.
local roblox = require("@lune/roblox")
local CFrame = roblox.CFrame
local Legs = require("../src/shared/Core/Legs") :: any

local TORSO = CFrame.new(0, 0, 0)

-- how far the foot is in front of the knee, for a leg that faces -z
local function ahead(leg): number
	local way = -leg.ZVector
	return (leg * roblox.Vector3.new(0, -1, 0) - leg * roblox.Vector3.new(0, 1, 0)):Dot(
		way * roblox.Vector3.new(1, 0, 1)
	)
end

-- a leg turned about its hip: degrees > 0 swings the foot forward
local function swung(degrees: number)
	return CFrame.new(0.5, -1, 0) * CFrame.Angles(math.rad(degrees), 0, 0) * CFrame.new(0, -1, 0)
end

return {
	["a leg standing on its heel gets its foot back behind the knee"] = function()
		for _, degrees in { 5, 15, 25, 40 } do
			assert(ahead(swung(degrees)) > 0, "the test's own leg should be wrong")
			local bent = Legs.bend(TORSO, swung(degrees))
			assert(ahead(bent) < 0, `still on the heel at {degrees} degrees`)
		end
	end,
	["a leg that is already bent back is left alone"] = function()
		local leg = swung(-35)
		assert((Legs.bend(TORSO, leg).Position - leg.Position).Magnitude < 0.03)
	end,
	["a standing leg turned outwards is pointed straight ahead"] = function()
		local out = CFrame.Angles(0, math.rad(-35), math.rad(8)) * swung(10)
		local leg = Legs.bend(TORSO, out)
		assert(math.abs(leg.LookVector.X) < 0.02 and math.abs(leg.UpVector.X) < 0.02)
	end,
	["a kick is left alone"] = function()
		local leg = swung(95)
		assert(Legs.bend(TORSO, leg) == leg)
	end,
	["feet take steps, never slide, and never pass the knee"] = function()
		for _, travel in { 0, 1, 3.5, 5 } do
			local w = Legs.new(0, 0, 0)
			local at, steps = 0, 0
			for frame = 0, 75 do
				local since = frame % 19
				if since == 0 then
					Legs.punch(w, 0, -(at + travel), if steps % 2 == 0 then -1 else 1, 0)
					steps += 1
				end
				local goal = steps * travel
				local speed = math.min(26, (goal - at) * 60)
				at += speed / 60
				local before = { w.right.x, w.right.z, w.left.x, w.left.z }
				local up = { w.right.swing, w.left.swing }
				Legs.update(w, 1 / 60, 0, -at, 0, -speed, 0)
				for k, foot in { w.right, w.left } do
					if not foot.swing and not up[k] and foot.up == 0 then -- (its toes may be trailing)
						assert(
							foot.x == before[k * 2 - 1] and foot.z == before[k * 2],
							"a planted foot slid"
						)
					end
					local leg = Legs.pose(TORSO, foot.side, foot.x, foot.z + at, foot.up, foot.step)
					assert(ahead(leg) < 0, "the foot is in front of the knee")
				end
			end
		end
	end,
	["after a punch he walks through it: no foot is pulled back, and none snaps into place"] = function()
		for _, side in { 1, -1 } do
			local w = Legs.new(0, 0, 0)
			Legs.punch(w, 0, -0.8, side, 0)
			local at, speed = 0, 26
			local last = {} :: { [string]: { number } }
			for frame = 1, 90 do
				-- into range, then after whoever he knocked back, then to a stop
				if frame > 2 and frame < 10 then
					speed = 0
				elseif frame < 27 then
					speed = if frame < 10 then speed else speed + 0.75
				else
					speed = math.max(speed - 0.67, 0)
				end
				at += speed / 60
				Legs.watch(w, 1 / 60, CFrame.Angles(0, if frame < 26 then 1 else 0.2, 0))
				Legs.update(w, 1 / 60, 0, -at, 0, -speed, 0)
				for name, foot in { right = w.right, left = w.left } do
					local before = last[name] or { -foot.z, 0 }
					local step = -foot.z - before[1]
					if frame > 13 then
						assert(step > -0.02, `the {name} foot was pulled back`)
						assert(math.abs(step - before[2]) < 0.25, `the {name} foot jumped`)
					end
					last[name] = { -foot.z, step }
				end
			end
			assert(math.abs(-w.left.z - (at + Legs.STANCE)) < 0.25, "the left foot ends in front")
			assert(math.abs(-w.right.z - (at - Legs.STANCE)) < 0.25, "and the right one behind")
		end
	end,
	["a punch that hits nothing doesn't pull his front foot back"] = function()
		local w = Legs.new(0, 0, 0)
		Legs.punch(w, 0, 0, -1, 0)
		local furthest = 0
		for frame = 1, 90 do
			Legs.watch(w, 1 / 60, CFrame.Angles(0, if frame < 26 then 1 else 0.2, 0))
			Legs.update(w, 1 / 60, 0, 0, 0, 0, 0)
			furthest = math.max(furthest, -w.left.z)
		end
		assert(furthest > Legs.STANCE + 0.1, "it still steps")
		assert(furthest + w.left.z < 0.05, "and the foot stays where it landed")
	end,
	["settling after the string's last punch, no foot steps back"] = function()
		-- the owner, 2026-12-06: the legs went back and forward at the end; they settle by stepping forward only
		for _, side in { 1, -1 } do
			local w = Legs.new(0, 0, 0)
			Legs.punch(w, 0, -1.4, side, 0)
			local at, worst = 0, 0
			local last = { right = -w.right.z, left = -w.left.z }
			for frame = 1, 150 do
				local speed = if at < 1.4 then 26 else 0
				at = math.min(at + speed / 60, 1.4)
				Legs.watch(w, 1 / 60, CFrame.Angles(0, if frame < 26 then 1 else 0.2, 0))
				Legs.update(w, 1 / 60, 0, -at, 0, -speed, 0)
				if frame > 30 then
					for name, foot in { right = w.right, left = w.left } do
						worst = math.min(worst, -foot.z - last[name])
					end
				end
				last.right, last.left = -w.right.z, -w.left.z
			end
			assert(worst > -0.02, `a foot stepped back {worst} while settling`)
			assert(w.home, "it did settle")
			-- the foot that was left behind came forward to its place under him
			local trailing = if side == 1
				then -w.left.z - (1.4 + Legs.STANCE)
				else -w.right.z - (1.4 - Legs.STANCE)
			assert(trailing > -0.35, `the foot left behind stepped up ({trailing})`)
		end
	end,
	["settling after the string, the body really steps forward with it"] = function()
		-- the owner, 2026-12-06: "only the leg follows, rest of the body stays", then "A, really move"
		for _, side in { 1, -1 } do
			local w = Legs.new(0, 0, 0)
			Legs.punch(w, 0, -1.4, side, 0)
			local at, moved, back = 0, 0, 0
			for frame = 1, 180 do
				local speed = if at < 1.4 then 26 else 0
				at = math.min(at + speed / 60, 1.4)
				Legs.watch(w, 1 / 60, CFrame.Angles(0, if frame < 26 then 1 else 0.2, 0))
				Legs.update(w, 1 / 60, 0, -(at + moved), 0, -speed, 0)
				local _, dz = Legs.settleStep(w, 1 / 60)
				back = math.max(back, dz)
				moved -= dz
			end
			local body = at + moved
			local front, behind = math.max(-w.left.z, -w.right.z), math.min(-w.left.z, -w.right.z)
			assert(
				moved > 0.3 and moved <= Legs.SETTLE_BODY + 1e-6,
				`the body stepped forward ({moved})`
			)
			assert(back <= 1e-9, "and never back")
			assert(
				behind < body and front > body,
				`and stands between its feet ({behind} {body} {front})`
			)
			assert(-w.left.z > -w.right.z, "the left foot in front again, as in the stance")
		end
	end,
	["a walk that stops is not a settling step"] = function()
		local w = Legs.new(0, 0, 0)
		local at = 0
		for frame = 1, 240 do
			local speed = if frame < 120 then 16 else 0
			at += speed / 60
			w.home = frame >= 120
			Legs.update(w, 1 / 60, 0, -at, 0, -speed, 0)
			local _, dz = Legs.settleStep(w, 1 / 60)
			assert(dz == 0, "no step after a walk")
		end
	end,
	["a punch that cuts a kick short brings the kicking foot down under him"] = function()
		local w = Legs.new(0, 0, 0)
		local home = w.right.z
		Legs.startFrom(w.right, -1, -2.4, 2) -- still out where the kick reached
		Legs.startFrom(w.left, -0.4, -0.2, 0.05) -- standing
		assert(
			w.right.z == home and w.right.x == Legs.WIDTH,
			"the kicking foot is not planted out there"
		)
		assert(w.left.z == -0.2 and w.left.x == -0.4, "and the standing one stays where it is")
		Legs.punch(w, 0, -1, -1, 0)
		for _ = 1, 20 do
			Legs.update(w, 1 / 60, 0, -1, 0, 0, 0)
			assert(math.abs(w.right.z + 1) < 1.6, "no leg goes far from his hips")
		end
	end,
}
