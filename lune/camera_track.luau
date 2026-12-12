--!strict
-- Generate the Eclipse camera module from the animator's exported stage samples.
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local CameraTrack = require("../src/shared/Core/CameraTrack")

local folder = "animations/camera/tracks"
local output = "src/shared/Config/CameraTracksEclipse.luau"
local header = [[--!strict
-- GENERATED from animations/camera/tracks by lune run lune/camera_track. Do not edit by hand.
-- Anchor-space rows: { t, camX, camY, camZ, lookX, lookY, lookZ, fov, roll, cut }.
]]
local files = fs.readDir(folder)
table.sort(files)
local lines = {}
local names = {}
local keywords =
	" and break do else elseif end false for function if in local nil not or repeat return then true until while "
for _, file in files do
	local path = folder .. "/" .. file
	if not file:match("%.json$") or not fs.isFile(path) then
		continue
	end
	local source = serde.decode("json", fs.readFile(path))
	local name = source.name
	assert(not names[name], `{file}: duplicate track name {name}`)
	names[name] = true
	local track = CameraTrack.bake(source)
	local key = if name:match("^[%a_][%w_]*$")
			and not keywords:find(" " .. name .. " ", 1, true)
		then name
		else string.format("[%q]", name)
	table.insert(lines, `\t{key} = \{`)
	table.insert(lines, string.format("\t\tfrom = %.4f,", track.from))
	table.insert(lines, string.format("\t\tto = %.4f,", track.to))
	table.insert(lines, "\t\tframes = {")
	for _, row in track.frames do
		table.insert(
			lines,
			string.format(
				"\t\t\t{ %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.3f, %.3f, %d },",
				table.unpack(row)
			)
		)
	end
	table.insert(lines, "\t\t},")
	table.insert(lines, "\t},")
end
-- Preserve one fixed-precision row per line even for coordinates wider than the formatter limit.
local content = header
	.. if #lines == 0
		then "return {}\n"
		else "-- stylua: ignore\nreturn {\n" .. table.concat(lines, "\n") .. "\n}\n"
if process.args[1] == "--check" then
	if not fs.isFile(output) or fs.readFile(output) ~= content then
		print(`{output} is out of date. Run lune run lune/camera_track.`)
		process.exit(1)
	end
else
	fs.writeFile(output, content)
end
