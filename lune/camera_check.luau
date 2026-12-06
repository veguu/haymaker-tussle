--!strict
-- Read an exported camera and print its framing and motion so the maker can review it.
-- Run from the project root with lune run lune/camera_check <file.json>.
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local Check = require("../src/shared/Core/CameraCheck")

local path = assert(process.args[1], "Usage: lune run lune/camera_check <file.json>")
local input = serde.decode("json", fs.readFile(path))
local result = Check.check(input.camera, input.subjects, input.shots, input.options)

local function findings(title: string, list: typeof(result.fails))
	print(`{title} ({#list})`)
	for _, f in list do
		local shot = if f.shot then ` in {f.shot}` else ""
		print(`  {f.check}{shot}, frames {f.frames}: {f.detail}`)
	end
end

local function span(r: { min: number, max: number }): string
	return string.format("%.3g to %.3g", r.min, r.max)
end

local function peak(value: number, at: number?, unit: string): string
	return if at
		then string.format("%.3g %s at frame %d", value, unit, at)
		else "no comparable frames"
end

findings("Failures", result.fails)
findings("Warnings", result.warns)
print("Shot report")
for _, r in result.report do
	local parts = {
		string.format(
			"%s, frames %d-%d (%d frames, %.3g seconds)%s",
			r.name or "Shot",
			r.from,
			r.to,
			r.frames,
			r.seconds,
			if r.cutIn then ", starts on a cut" else ""
		),
		`lens {span(r.lens)} deg`,
		`roll {span(r.roll)} deg`,
		`elevation {span(r.elevation)} deg`,
		`peak travel {peak(r.travel.max, r.travel.at, "studs/frame")}`,
		`peak turn {peak(r.turn.max, r.turn.at, "deg/frame")}`,
		`worst travel jolt {peak(r.worstTravelJolt.value, r.worstTravelJolt.at, "studs/frame²")}`,
		`worst turn jolt {peak(r.worstTurnJolt.value, r.worstTurnJolt.at, "deg/frame²")}`,
	}
	for name, size in r.size or {} do
		table.insert(parts, `{name} height {span(size)} of frame height`)
	end
	print(table.concat(parts, ", "))
end
process.exit(if #result.fails > 0 then 1 else 0)
