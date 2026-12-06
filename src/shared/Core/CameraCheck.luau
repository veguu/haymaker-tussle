--!strict
-- Measure hand-keyed cameras before review. check(camera, subjects, shots?, options?) reads
-- camera.fps and one ordered row per frame { frame, eye, look, roll, fov }. Points are {x,y,z}
-- arrays. Each named subject has one world point per row. Shots give inclusive frame numbers,
-- an optional name, mustSee names and a side { a, b, cameraOn }. Without shots, use all rows.
-- FOV is vertical in degrees. Looking from eye to look, roll rotates right toward level up
-- and up toward negative level right. Screen (0,0) is top left. Only positive depth is visible.
-- An eye jump strictly over cutJump lands a cut. Motion comparisons restart on that frame.

local CameraCheck = {}
type Point = { number }
export type Row = { frame: number, eye: Point, look: Point, roll: number, fov: number }
type Subjects = { [string]: { Point } }
export type Shot = {
	from: number,
	to: number,
	name: string?,
	mustSee: { string }?,
	side: { a: string, b: string, cameraOn: "left" | "right" }?,
}
type Options = {
	aspects: { number }?,
	margin: number?,
	cutJump: number?,
	turnJolt: number?,
	travelJolt: number?,
	movingSpeed: number?,
	stillSpeed: number?,
	maxStillFrames: number?,
	drift: number?,
}
type Range = { min: number, max: number }
type Finding = { check: string, shot: string?, frames: string, detail: string }

local function length(x: number, y: number, z: number): number
	return math.sqrt(x * x + y * y + z * z)
end

local function distance(a: Point, b: Point): number
	return length(a[1] - b[1], a[2] - b[2], a[3] - b[3])
end

local function heading(row: Row): (number, number, number)
	local x, y, z = row.look[1] - row.eye[1], row.look[2] - row.eye[2], row.look[3] - row.eye[3]
	local magnitude = length(x, y, z)
	assert(magnitude > 0, `eye and look coincide at frame {row.frame}`)
	return x / magnitude, y / magnitude, z / magnitude
end

function CameraCheck.project(row: Row, point: Point, aspect: number): (number, number, boolean)
	local x, y, z = heading(row)
	local dx, dy, dz = point[1] - row.eye[1], point[2] - row.eye[2], point[3] - row.eye[3]
	local depth = x * dx + y * dy + z * dz
	if depth <= 0 then
		return 0, 0, false
	end
	local horizontal = math.sqrt(x * x + z * z)
	local rx, rz = 1, 0 -- For a vertical look, keep world +X to the right.
	if horizontal > 0 then
		rx, rz = -z / horizontal, x / horizontal
	end
	local right = rx * dx + rz * dz
	local up = -rz * y * dx + horizontal * dy + rx * y * dz
	local angle = math.rad(row.roll)
	local c, s = math.cos(angle), math.sin(angle)
	local height = 2 * depth * math.tan(math.rad(row.fov) / 2)
	return 0.5 + (right * c + up * s) / (height * aspect), 0.5 - (up * c - right * s) / height, true
end

function CameraCheck.cuts(rows: { Row }, cutJump: number?): { number }
	local frames = {}
	for i = 2, #rows do
		if distance(rows[i].eye, rows[i - 1].eye) > (cutJump or 3) then
			table.insert(frames, rows[i].frame)
		end
	end
	return frames
end

local function runs(frames: { number }): string
	local parts = {}
	local first = frames[1]
	for i, frame in frames do
		if frames[i + 1] ~= frame + 1 then
			table.insert(parts, if first == frame then tostring(frame) else `{first}-{frame}`)
			first = frames[i + 1]
		end
	end
	return table.concat(parts, ", ")
end

local function range(): Range
	return { min = math.huge, max = -math.huge }
end

local function include(r: Range, value: number)
	r.min = math.min(r.min, value)
	r.max = math.max(r.max, value)
end

local function thingName(names: { string }): string?
	if #names == 2 then
		for i, name in names do
			local prefix = name:match("^(.+)Top$")
			if prefix and names[3 - i] == prefix .. "Bottom" then
				return prefix
			end
		end
	end
	return nil
end

local function wrongSide(eye: Point, a: Point, b: Point, side: string): boolean
	-- The right of a horizontal heading (x,z) points along (-z,x).
	local right = (a[3] - b[3]) * (eye[1] - a[1]) + (b[1] - a[1]) * (eye[3] - a[3])
	return if side == "left" then right > 0 else right < 0
end

local function aspectLabel(aspect: number): string
	return ({ [16 / 9] = "16:9", [4 / 3] = "4:3", [19.5 / 9] = "19.5:9" })[aspect]
		or tostring(aspect)
end

local function measure(
	rows: { Row },
	fps: number,
	subjects: Subjects,
	shot: Shot,
	first: number,
	last: number,
	cutAt: { [number]: boolean },
	options: Options,
	fails: { Finding },
	warns: { Finding }
)
	local summary = {
		name = shot.name,
		from = rows[first].frame,
		to = rows[last].frame,
		frames = last - first + 1,
		seconds = (last - first + 1) / fps,
		cutIn = cutAt[rows[first].frame] == true,
		lens = range(),
		roll = range(),
		elevation = range(),
		size = nil :: { [string]: Range }?,
		travel = { max = 0, at = nil :: number? },
		turn = { max = 0, at = nil :: number? },
		worstTravelJolt = { value = 0, at = nil :: number? },
		worstTurnJolt = { value = 0, at = nil :: number? },
	}
	local groups: { { list: { Finding }, check: string, detail: string, frames: { number } } } = {}
	local function record(list: { Finding }, check: string, detail: string, frame: number)
		for _, group in groups do
			if group.check == check and group.detail == detail then
				table.insert(group.frames, frame)
				return
			end
		end
		table.insert(groups, { list = list, check = check, detail = detail, frames = { frame } })
	end
	local names: { string } = shot.mustSee or {}
	local thing = thingName(names)
	local margin = options.margin or 0.02
	local aspects: { number } = options.aspects or { 16 / 9, 4 / 3, 19.5 / 9 }
	local previousTravel: number?, previousTurn: number? = nil, nil
	local stillStart: number? = nil
	for i = first, last do
		local row = rows[i]
		local frame = row.frame
		local continuous = i > first and not cutAt[frame]
		local x, y, z = heading(row)
		include(summary.elevation, math.deg(math.atan2(-y, math.sqrt(x * x + z * z))))
		include(summary.roll, row.roll)
		include(summary.lens, row.fov)
		if continuous then
			local previous = rows[i - 1]
			local px, py, pz = heading(previous)
			local turn = math.deg(
				math.atan2(
					length(y * pz - z * py, z * px - x * pz, x * py - y * px),
					x * px + y * py + z * pz
				)
			)
			local travel = distance(row.eye, previous.eye)
			if not summary.travel.at or travel > summary.travel.max then
				summary.travel = { max = travel, at = frame }
			end
			if not summary.turn.at or turn > summary.turn.max then
				summary.turn = { max = turn, at = frame }
			end
			if previousTurn and previousTravel then
				local tj, sj = math.abs(turn - previousTurn), math.abs(travel - previousTravel)
				if not summary.worstTurnJolt.at or tj > summary.worstTurnJolt.value then
					summary.worstTurnJolt = { value = tj, at = frame }
				end
				if not summary.worstTravelJolt.at or sj > summary.worstTravelJolt.value then
					summary.worstTravelJolt = { value = sj, at = frame }
				end
				if tj > (options.turnJolt or 1) then
					record(fails, "jolt", "Turn rate changed", frame)
				end
				if sj > (options.travelJolt or 0.3) then
					record(fails, "jolt", "Travel speed changed", frame)
				end
			end
			local moving = options.movingSpeed or 0.05
			if travel < (options.stillSpeed or 0.005) then
				if previousTravel and previousTravel > moving then
					stillStart = i
				end
			else
				if
					stillStart
					and travel > moving
					and i - stillStart <= (options.maxStillFrames or 6)
				then
					for j = stillStart, i - 1 do
						record(warns, "dead stop", "Travel paused between moves", rows[j].frame)
					end
				end
				stillStart = nil
			end
			previousTravel, previousTurn = travel, turn
		else
			previousTravel, previousTurn, stillStart = nil, nil, nil
		end
		local side = shot.side
		if side and wrongSide(row.eye, subjects[side.a][i], subjects[side.b][i], side.cameraOn) then
			record(
				fails,
				"wrong side",
				`Eye should be {side.cameraOn} facing from {side.a} to {side.b}`,
				frame
			)
		end
		for _, name in names do
			local points = subjects[name]
			for _, aspect in aspects do
				local sx, sy, front = CameraCheck.project(row, points[i], aspect)
				local label = `{name} at {aspectLabel(aspect)}`
				if
					not front
					or sx < margin
					or sx > 1 - margin
					or sy < margin
					or sy > 1 - margin
				then
					record(fails, "out of frame", label, frame)
				end
				if continuous and front then
					local ox, oy, wasFront = CameraCheck.project(rows[i - 1], points[i - 1], aspect)
					if wasFront and length(sx - ox, sy - oy, 0) > (options.drift or 0.06) then
						record(warns, "subject drifts", label, frame)
					end
				end
			end
		end
		if thing then
			local _, top, topFront = CameraCheck.project(row, subjects[thing .. "Top"][i], 16 / 9)
			local _, bottom, bottomFront =
				CameraCheck.project(row, subjects[thing .. "Bottom"][i], 16 / 9)
			if topFront and bottomFront then
				local size = summary.size or { [thing] = range() }
				include(size[thing], math.abs(bottom - top))
				summary.size = size
			end
		end
	end
	for _, group in groups do
		table.insert(group.list, {
			check = group.check,
			shot = shot.name,
			frames = runs(group.frames),
			detail = group.detail,
		})
	end
	return summary
end

function CameraCheck.check(
	camera: { fps: number, rows: { Row } },
	subjects: Subjects,
	shots: { Shot }?,
	options: Options?
)
	local settings: Options = options or {}
	local rows = camera.rows
	local result = { fails = {} :: { Finding }, warns = {} :: { Finding }, report = {} }
	if #rows == 0 then
		return result
	end
	local cutAt = {}
	for _, frame in CameraCheck.cuts(rows, settings.cutJump) do
		cutAt[frame] = true
	end
	local indices = {}
	for i, row in rows do
		indices[row.frame] = i
	end
	local ranges: { Shot } = shots or { { from = rows[1].frame, to = rows[#rows].frame } }
	for _, shot in ranges do
		local first, last = indices[shot.from], indices[shot.to]
		assert(first and last and first <= last, "shot needs an inclusive range of camera frames")
		table.insert(
			result.report,
			measure(
				rows,
				camera.fps,
				subjects,
				shot,
				first,
				last,
				cutAt,
				settings,
				result.fails,
				result.warns
			)
		)
	end
	return result
end

return CameraCheck
