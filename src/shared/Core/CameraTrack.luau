--!strict
-- Bake stage camera samples into the cutscene anchor so they follow the fighters anywhere.
local CameraTrack = {}

local Vec: any = Vector3
local Ultimates: any
if script then
	Ultimates = require((script :: any).Parent.Ultimates)
else
	local beside = "./Ultimates"
	local outside = "@lune/roblox"
	Ultimates = (require :: any)(beside)
	Vec = (require :: any)(outside).Vector3
end

export type Source = {
	name: string,
	fps: number?,
	firstFrame: number,
	start: number?,
	target: { number },
	attacker: { number },
	cutJump: number?,
	rows: { { number } },
}

local function point(values: { number }, i: number): Vector3
	return Vec.new(values[i], values[i + 1], values[i + 2])
end

function CameraTrack.bake(source: Source): { from: number, to: number, frames: { { number } } }
	local target = point(source.target, 1)
	local attacker = point(source.attacker, 1)
	if target == attacker then
		error(`{source.name}: target and attacker are at the same place`)
	end
	local anchor = Ultimates.anchor(target, attacker, nil)
	local fps = source.fps or 60
	local start = source.start or 0
	local cutJump = source.cutJump or 3
	local frames: { { number } } = {}
	local previousEye: Vector3? = nil
	for i, row in ipairs(source.rows) do
		for column = 1, 9 do
			if type(row) ~= "table" or type(row[column]) ~= "number" then
				error(`{source.name}: row {i} needs nine numbers`)
			end
		end
		local frame = row[1]
		if i > 1 and frame ~= source.rows[i - 1][1] + 1 then
			error(`{source.name}: frames must increase by one at row {i}`)
		end
		if frame < source.firstFrame then
			continue
		end
		local eye = point(row, 2)
		local cam = anchor:PointToObjectSpace(eye)
		local look = anchor:PointToObjectSpace(point(row, 5))
		local cut = if previousEye and (eye - previousEye).Magnitude > cutJump then 1 else 0
		local t = start + (frame - source.firstFrame) / fps
		table.insert(
			frames,
			{ t, cam.X, cam.Y, cam.Z, look.X, look.Y, look.Z, row[9], row[8], cut }
		)
		previousEye = eye
	end
	if #frames == 0 then
		error(`{source.name}: no rows at or after firstFrame`)
	end
	return { from = frames[1][1], to = frames[#frames][1] + 1 / fps, frames = frames }
end

--- A baked track at time `t` (seconds from its start), for playback: the camera point, the look point (both in
--- anchor space), the vertical FOV and the roll in degrees. Between two frames it blends, except across a cut (the
--- later frame flagged 1), where it holds the earlier frame until the cut lands. Past either end it holds the end.
function CameraTrack.sample(frames: { { number } }, t: number): { number }
	local count = #frames
	local first = frames[1]
	if t <= first[1] then
		return { first[2], first[3], first[4], first[5], first[6], first[7], first[8], first[9] }
	end
	local low, high = 1, count
	if t >= frames[count][1] then
		low = count
	else
		while high - low > 1 do -- frames are in time order: find the pair around t
			local mid = (low + high) // 2
			if frames[mid][1] <= t then
				low = mid
			else
				high = mid
			end
		end
	end
	local a = frames[low]
	local b = frames[math.min(low + 1, count)]
	if b == a or b[10] == 1 then
		return { a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9] }
	end
	local share = (t - a[1]) / (b[1] - a[1])
	local out = table.create(8)
	for i = 2, 9 do
		out[i - 1] = a[i] + (b[i] - a[i]) * share
	end
	return out
end

return CameraTrack
