--!strict
-- Check that stage samples bake into the same camera the timeline plays.
local CameraTrack = require("../src/shared/Core/CameraTrack")
local Ultimates = require("../src/shared/Core/Ultimates")
local Vector3 = require("@lune/roblox").Vector3

local function source(): CameraTrack.Source
	return {
		name = "TestTrack",
		firstFrame = 0,
		target = { 1, 2, 3 },
		attacker = { 1, 2, 5 },
		rows = {
			{ 0, 3, 5, 7, 1, 2, 3, -12, 65 },
			{ 1, 7, 5, 7, 3, 4, 5, 12, 70 },
			{ 2, 8, 5, 7, 3, 4, 5, 12, 70 },
		},
	}
end

local function movePoint(values: { number }, i: number)
	local x, y, z = values[i], values[i + 1], values[i + 2]
	values[i], values[i + 1], values[i + 2] = 12 - z, 9 + y, 3 + x
end

local function fails(input: CameraTrack.Source, reason: string)
	local ok, message = pcall(CameraTrack.bake, input)
	assert(not ok and tostring(message):find(input.name, 1, true), tostring(message))
	assert(tostring(message):find(reason, 1, true), tostring(message))
end

return {
	["the target root is the origin and the lens precedes the roll"] = function()
		local row = CameraTrack.bake(source()).frames[1]
		assert(#row == 10 and row[5] == 0 and row[6] == 0 and row[7] == 0)
		assert(row[8] == 65 and row[9] == -12)
	end,
	["turning and moving the whole stage preserves the baked rows"] = function()
		local input = source()
		local original = CameraTrack.bake(input)
		movePoint(input.target, 1)
		movePoint(input.attacker, 1)
		for _, row in input.rows do
			movePoint(row, 2)
			movePoint(row, 5)
		end
		local moved = CameraTrack.bake(input)
		for i, row in original.frames do
			for j, value in row do
				assert(math.abs(value - moved.frames[i][j]) < 1e-4)
			end
		end
	end,
	["trimming sets the time window and clears the first cut"] = function()
		local input = source()
		input.firstFrame, input.start, input.fps = 1, 3, 8
		local track = CameraTrack.bake(input)
		assert(#track.frames == 2 and track.frames[1][10] == 0)
		assert(track.from == 3 and track.frames[1][1] == 3)
		assert(track.frames[2][1] == 3 + 1 / 8 and track.to == 3 + 2 / 8)
	end,
	["only eye travel strictly above the threshold marks the arriving frame"] = function()
		local input = source()
		local track = CameraTrack.bake(input)
		assert(track.frames[1][10] == 0 and track.frames[2][10] == 1 and track.frames[3][10] == 0)
		assert(track.from == 0 and track.frames[2][1] == 1 / 60)
		input.cutJump = 4
		assert(CameraTrack.bake(input).frames[2][10] == 0)
	end,
	["playback holds the previous eye until the cut and lands on every sampled eye"] = function()
		local track = CameraTrack.bake(source())
		local line = { track = track }
		local function checkEye(t: number, row: { number })
			local eye = Ultimates.shot(line, t)
			assert((eye - Vector3.new(row[2], row[3], row[4])).Magnitude < 1e-4)
		end
		for _, row in track.frames do
			checkEye(row[1], row)
		end
		checkEye((track.frames[1][1] + track.frames[2][1]) / 2, track.frames[1])
	end,
	["empty or fully trimmed tracks name the error"] = function()
		local input = source()
		input.firstFrame = 3
		fails(input, "no rows")
		input.rows = {}
		fails(input, "no rows")
	end,
	["gaps and repeated frames name the error even in the trimmed prefix"] = function()
		local input = source()
		input.firstFrame = 2
		for _, frame in { 0, 3 } do
			input.rows[2][1] = frame
			fails(input, "increase by one")
		end
	end,
	["incomplete and nonnumeric rows name the error"] = function()
		local input = source()
		table.remove(input.rows[2])
		fails(input, "nine numbers")
		input.rows[2][9] = "65" :: any
		fails(input, "nine numbers")
	end,
	["coincident roots name the error"] = function()
		local input = source()
		input.attacker = table.clone(input.target)
		fails(input, "same place")
	end,
	["sample: blends between frames and holds across a cut"] = function()
		local frames = {
			{ 0, 0, 0, 0, 0, 0, -1, 50, 0, 0 },
			{ 1, 2, 0, 0, 0, 0, -1, 40, 2, 0 },
			{ 2, 2, 0, 0, 0, 0, -1, 40, 2, 0 },
			{ 3, 9, 9, 9, 0, 0, -1, 30, 0, 1 },
		}
		local mid = CameraTrack.sample(frames, 0.5)
		assert(
			math.abs(mid[1] - 1) < 1e-9 and math.abs(mid[7] - 45) < 1e-9,
			"halfway blends camera and fov"
		)
		local held = CameraTrack.sample(frames, 2.9)
		assert(held[1] == 2 and held[7] == 40, "no blend into a cut")
		local after = CameraTrack.sample(frames, 3.5)
		assert(after[1] == 9 and after[7] == 30, "past the end holds the last frame")
		local before = CameraTrack.sample(frames, -1)
		assert(before[1] == 0 and before[7] == 50, "before the start holds the first frame")
	end,
	["sample: the baked round-end tracks start and end where they were keyed"] = function()
		local tracks = require("../src/shared/Config/CameraTracksEclipse")
		for _, name in { "RoundEndLastBlow", "RoundEndWinner" } do
			local track = tracks[name]
			assert(track, `{name} is baked`)
			local first = CameraTrack.sample(track.frames, 0)
			assert(first[7] > 20 and first[7] < 90, `{name} starts with a sane fov`)
		end
	end,
}
