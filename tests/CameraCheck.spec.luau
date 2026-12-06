--!strict
-- Synthetic camera paths give known screen positions and frame numbers for checking the measurements.
local Check = require("../src/shared/Core/CameraCheck")

local function row(frame: number, x: number?, z: number?): Check.Row
	return {
		frame = frame,
		eye = { x or 0, 0, z or 0 },
		look = { x or 0, 0, (z or 0) - 1 },
		roll = 0,
		fov = 90,
	}
end

local function near(actual: number, expected: number)
	assert(math.abs(actual - expected) < 1e-8, `expected {expected}, got {actual}`)
end

return {
	["projection follows vertical FOV, screen axes and positive roll"] = function()
		local r = row(1)
		local x, y, front = Check.project(r, { 0, 0, -5 }, 16 / 9)
		assert(front)
		near(x, 0.5)
		near(y, 0.5)
		x, y = Check.project(r, { 1, 1, -2 }, 16 / 9)
		near(y, 0.25)
		assert(x > 0.5)
		local narrowX, narrowY = Check.project(r, { 1, 1, -2 }, 4 / 3)
		assert(narrowX > x)
		near(narrowY, y)
		r.roll = 90
		x, y = Check.project(r, { 1, 0, -2 }, 16 / 9)
		near(x, 0.5)
		near(y, 0.75)
		local _, _, behind = Check.project(r, { 0, 0, 1 }, 1)
		assert(not behind)
	end,
	["a slow dolly watching a point is clean"] = function()
		local rows, points = {}, {}
		for i = 1, 10 do
			rows[i] = row(i, 0, i / 10)
			points[i] = { 0, 0, -5 }
		end
		local result = Check.check(
			{ fps = 60, rows = rows },
			{ cube = points },
			{ { from = 1, to = 10, mustSee = { "cube" } } }
		)
		assert(#result.fails == 0 and #result.warns == 0)
		near(result.report[1].travel.max, 0.1)
		near(result.report[1].seconds, 10 / 60)
	end,
	["out of frame groups the narrow aspect's frames into runs"] = function()
		local rows, points = {}, {}
		for i = 1, 7 do
			rows[i] = row(i + 328)
			points[i] = { if i <= 3 or i == 6 then 1.5 else 0, 0, -1 }
		end
		local result = Check.check(
			{ fps = 60, rows = rows },
			{ head = points },
			{ { from = 329, to = 335, name = "close", mustSee = { "head" } } }
		)
		assert(#result.fails == 1)
		local f = result.fails[1]
		assert(f.check == "out of frame" and f.frames == "329-331, 334" and f.shot == "close")
		assert(f.detail:find("4:3", 1, true))
	end,
	["crossing a line fails only on the opposite side"] = function()
		local rows = { row(20, -1), row(21, 0), row(22, 1) }
		local side: { a: string, b: string, cameraOn: "left" | "right" } =
			{ a = "a", b = "b", cameraOn = "left" }
		local shot: Check.Shot = { from = 20, to = 22, side = side }
		local result = Check.check({ fps = 60, rows = rows }, {
			a = { { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 } },
			b = { { 0, 1, -1 }, { 0, 2, -1 }, {
				0,
				3,
				-1,
			} },
		}, { shot })
		assert(
			#result.fails == 1
				and result.fails[1].check == "wrong side"
				and result.fails[1].frames == "22"
		)
	end,
	["a snap in aim jolts inside a shot and resets across a cut"] = function()
		local rows = { row(10), row(11), row(12), row(13) }
		rows[3].look = { 1, 0, 0 }
		rows[4].look = { 1, 0, 0 }
		local result = Check.check({ fps = 60, rows = rows }, {})
		assert(
			#result.fails == 1
				and result.fails[1].check == "jolt"
				and result.fails[1].frames == "12-13"
		)
		near(result.report[1].turn.max, 90)
		assert(result.report[1].worstTurnJolt.at == 12)
		for i = 3, 4 do
			rows[i].eye = { 4, 0, 0 }
			rows[i].look = { 5, 0, 0 }
		end
		result = Check.check({ fps = 60, rows = rows }, {})
		assert(#result.fails == 0 and #result.report == 1)
		assert(result.report[1].turn.max == 0 and result.report[1].travel.max == 0)
		assert(result.report[1].worstTurnJolt.at == nil)
		local split = Check.check(
			{ fps = 60, rows = rows },
			{},
			{ { from = 10, to = 11 }, { from = 12, to = 13 } }
		)
		assert(not split.report[1].cutIn and split.report[2].cutIn)
	end,
	["cuts use landing frame numbers and a strict threshold"] = function()
		local cuts = Check.cuts({ row(80), row(81, 3), row(82, -1), row(83, -2) })
		assert(#cuts == 1 and cuts[1] == 82)
	end,
	["dead stop marks the still frames between two moves"] = function()
		local rows = { row(1), row(2, 0.1), row(3, 0.1), row(4, 0.1), row(5, 0.1), row(6, 0.2) }
		local result = Check.check({ fps = 60, rows = rows }, {})
		assert(
			#result.warns == 1
				and result.warns[1].check == "dead stop"
				and result.warns[1].frames == "3-5"
		)
		for i = 1, #rows do
			rows[i] = row(i)
		end
		assert(#Check.check({ fps = 60, rows = rows }, {}).warns == 0)
	end,
	["lens, roll, elevation and projected height are measured over the shot"] = function()
		local rows = { row(1), row(2) }
		rows[2].roll = 60
		rows[2].fov = 60
		local subjects = {
			fighterBottom = { { 0, -1, -2 }, { 0, -1, -2 } },
			fighterTop = {
				{ 0, 1, -2 },
				{ 0, 1, -2 },
			},
		}
		local r = Check.check(
			{ fps = 60, rows = rows },
			subjects,
			{ { from = 1, to = 2, mustSee = { "fighterBottom", "fighterTop" } } }
		).report[1]
		assert(r.lens.min == 60 and r.lens.max == 90 and r.roll.min == 0 and r.roll.max == 60)
		assert(r.size)
		near(r.size.fighter.min, math.sqrt(3) / 4)
		near(r.size.fighter.max, 0.5)
		rows[1].look = { 0, -1, -1 }
		rows[2].look = { 0, 1, -1 }
		r = Check.check({ fps = 60, rows = rows }, subjects).report[1]
		near(r.elevation.min, -45)
		near(r.elevation.max, 45)
	end,
	["screen drift warns inside a shot and ignores cuts"] = function()
		local rows = { row(10), row(11), row(12, 4) }
		local result = Check.check(
			{ fps = 60, rows = rows },
			{ cube = { { 0, 0, -1 }, { 0.2, 0, -1 }, { 4, 0, -1 } } },
			{ { from = 10, to = 12, mustSee = { "cube" } } },
			{ aspects = { 1 } }
		)
		assert(#result.fails == 0 and #result.warns == 1)
		assert(result.warns[1].check == "subject drifts" and result.warns[1].frames == "11")
	end,
	["travel jolt uses the change in speed and respects shot boundaries"] = function()
		local camera = { fps = 60, rows = { row(7), row(8), row(9, 2), row(10, 3) } }
		local result = Check.check(camera, {})
		assert(
			#result.fails == 1
				and result.fails[1].check == "jolt"
				and result.fails[1].frames == "9-10"
		)
		local r = result.report[1]
		assert(
			r.travel.max == 2
				and r.travel.at == 9
				and r.worstTravelJolt.value == 2
				and r.worstTravelJolt.at == 9
		)
		assert(#Check.check(camera, {}, { { from = 7, to = 8 }, { from = 9, to = 10 } }).fails == 0)
	end,
}
