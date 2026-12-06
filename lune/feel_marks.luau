--!strict
-- Read the feel recorder's marks: `lune run feel_marks <folder of mark_*.json> [full]`
--
-- For every mark in the folder (collected by `lune run feel_pull`) it prints what the recorder can say by itself:
-- how fast the screen was being drawn, the inputs the game turned down and why, each punch's trip to the server and
-- back, where the body's speed jumped in one step, where it was placed instead of moved, how long it hung in the
-- air, and each stretch of movement with its shape. With `full` it adds the whole timeline of the mark.
-- The reading itself is Core/FeelRead (the same code the game can run); this only prints it.

local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local FeelRead = require("../src/shared/Core/FeelRead")

local folder = process.args[1]
local full = process.args[2] == "full"
if not folder or not fs.isDir(folder) then
	print("usage: lune run feel_marks <folder of mark_*.json> [full]")
	process.exit(1)
end

local GRAVITY = 196.2 -- the place's own (Workspace.Gravity)
local SEAM = 15 -- studs a second in one step
local SNAP = 0.5 -- studs further than the speed explains
local POP_DEGREES, POP_RATIO = 25, 2.5

local names = {}
for _, name in fs.readDir(folder) do
	local id = name:match("^mark_(%d+)%.json$")
	if id then
		table.insert(names, { id = tonumber(id) :: number, name = name })
	end
end
table.sort(names, function(a, b)
	return a.id < b.id
end)

for _, item in names do
	local mark = serde.decode("json", fs.readFile(`{folder}/{item.name}`))
	local entries: { FeelRead.Entry } = mark.entries
	local frames = FeelRead.frames(entries)
	local zero: number = mark.t
	print(`\n=== mark {mark.id} ({mark.kind}) ===`)
	print(
		string.format(
			"drawn at %.0f frames a second, physics at %.0f%s%s",
			mark.stats.drawFps,
			mark.stats.fps,
			if mark.stats.drawFps < 30
				then "  << SLOW SCREEN: timings and movement here are the PC's, not only the game's"
				else "",
			if mark.hasServer then "" else "  (no server side)"
		)
	)
	for _, x in FeelRead.refused(entries) do
		print(string.format("  turned down %+.3f  %s: %s", x.t - zero, x.what, x.why))
	end
	for _, trip in FeelRead.trips(entries) do
		if trip.sent then
			print(
				string.format(
					"  punch #%d  heard after %s s, answered after %s s: %s",
					trip.serial,
					if trip.heard then string.format("%.3f", trip.heard - trip.sent) else "?",
					if trip.answered then string.format("%.3f", trip.answered - trip.sent) else "?",
					trip.kind or "no answer in the mark"
				)
			)
		end
	end
	for _, x in FeelRead.seams(frames, SEAM) do
		print(
			string.format(
				"  speed jump  %+.3f  %.0f -> %.0f in one step (%s -> %s)",
				x.t - zero,
				x.from,
				x.to,
				x.was,
				x.mode
			)
		)
	end
	for _, x in FeelRead.snaps(frames, SNAP) do
		print(
			string.format(
				"  placed      %+.3f  moved %.1f studs, its speed explains %.1f (%s)",
				x.t - zero,
				x.moved,
				x.explained,
				x.mode
			)
		)
	end
	for _, x in FeelRead.pops(frames, POP_DEGREES, POP_RATIO) do
		print(
			string.format(
				"  pose pop    %+.3f  %.0f degrees in one step (usual %.0f), part %d",
				x.t - zero,
				x.turned,
				x.usual,
				x.part
			)
		)
	end
	local air = FeelRead.air(frames, GRAVITY)
	if air.air > 0 then
		print(
			string.format(
				"  in the air %.2f s, of which hanging %.2f s and flying level %.2f s",
				air.air,
				air.hung,
				air.level
			)
		)
	end
	for _, stretch in FeelRead.stretches(frames) do
		local path = FeelRead.path(frames, stretch.first, stretch.last)
		if path.length > 0.5 or stretch.mode ~= "run" then
			print(
				string.format(
					"  %-7s %+.3f for %.2f s: %.1f studs, bend %.1f %%, speed %.0f / %.0f / %.0f (%s), turned %.0f deg",
					stretch.mode,
					frames[stretch.first].t - zero,
					path.seconds,
					path.length,
					path.bend * 100,
					path.startSpeed,
					path.peakSpeed,
					path.endSpeed,
					path.shape,
					path.turned
				)
			)
		end
	end
	if full then
		for _, line in FeelRead.timeline(entries, zero) do
			print("    " .. line)
		end
	end
end
print(`\n{#names} mark(s) read from {folder}`)
