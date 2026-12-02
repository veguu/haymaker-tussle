--!strict
-- Turns the [STUDY-RUN] lines saved in data/run_tests.jsonl into the report's running table.
--   lune run study/combat/02-knockback-momentum/specs/runtable.luau
local fs = require("@lune/fs")
local serde = require("@lune/serde")

local path = "study/combat/02-knockback-momentum/data/run_tests.jsonl"
local rows: { [string]: { [string]: any } } = {}
local order: { string } = {}
for line in string.gmatch(fs.readFile(path), "[^\n]+") do
	local json = line:match("(%b{})")
	if json then
		local r = serde.decode("json", json)
		local key = r.mode .. " | " .. r.preset
		if not rows[key] then
			rows[key] = { turn = {} }
			table.insert(order, key)
		end
		if r.kind == "turn" then
			table.insert(rows[key].turn, r)
		else
			rows[key][r.kind] = r
		end
	end
end

local function f(n: number?, fmt: string): string
	return if n then string.format(fmt, n) else "-"
end

print(
	"| Drive | Preset | to 95% top | coast from top | brake from top | turn radius @15 | @30 | @top |"
)
print("|---|---|---|---|---|---|---|---|")
for _, key in order do
	local r = rows[key]
	local mode, preset = key:match("^(.-) | (.*)$")
	local radii = {}
	for _, t in r.turn do
		table.insert(
			radii,
			f(t.radius, "%.1f")
				.. string.format(" (%.0f st/s, %.0f deg/s)", t.held or 0, t.degPerSec or 0)
		)
	end
	print(
		string.format(
			"| %s | %s | %s s | %s studs, %s s | %s studs, %s s | %s | %s | %s |",
			mode or "",
			preset or "",
			f(r.accel and r.accel.t95, "%.2f"),
			f(r.coast and r.coast.dist, "%.1f"),
			f(r.coast and r.coast.seconds, "%.2f"),
			f(r.brake and r.brake.dist, "%.1f"),
			f(r.brake and r.brake.seconds, "%.2f"),
			radii[1] or "-",
			radii[2] or "-",
			radii[3] or "-"
		)
	)
end
