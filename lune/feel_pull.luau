--!strict
-- Collect the feel recorder's marks from Studio's own log files: `lune run feel_pull [out folder] [how many logs]`
--
-- In Studio the recorder prints each finished mark to the Output in pieces (FeelLogController):
--     [MarkData] <session> <mark> <piece>/<pieces> <text>
-- Studio keeps its Output in %LOCALAPPDATA%/Roblox/logs, so the marks are still there after Stop is pressed. This
-- reads the newest log files, joins the pieces, and writes one file per mark:
--     <out folder>/<session>/mark_<n>.json        (default out folder: study/feel/sessions)
-- A mark with pieces missing is reported and not written.

local fs = require("@lune/fs")
local process = require("@lune/process")

local out = process.args[1] or "study/feel/sessions"
local newest = tonumber(process.args[2]) or 8

local home = process.env.LOCALAPPDATA
if not home then
	print("LOCALAPPDATA is not set: cannot find Studio's logs")
	process.exit(1)
end
local folder = `{home}/Roblox/logs`
local names = {}
for _, name in fs.readDir(folder) do
	if name:match("_Studio_") and name:match("%.log$") then
		table.insert(names, name)
	end
end
-- the names carry their date and time, so sorted names are sorted by age
table.sort(names, function(a: string, b: string)
	return a > b
end)

type Parts = { total: number, got: number, text: { [number]: string } }
local marks: { [string]: { [number]: Parts } } = {}

for index = 1, math.min(newest, #names) do
	local text = fs.readFile(`{folder}/{names[index]}`)
	for line in text:gmatch("[^\r\n]+") do
		local at = line:find("[MarkData] ", 1, true)
		if at then
			local session, id, piece, pieces, body =
				line:sub(at):match("^%[MarkData%] (%S+) (%d+) (%d+)/(%d+) (.*)$")
			if session and body then
				local bySession = marks[session] or {}
				marks[session] = bySession
				local n = tonumber(id) :: number
				local entry = bySession[n]
					or { total = tonumber(pieces) :: number, got = 0, text = {} }
				bySession[n] = entry
				local i = tonumber(piece) :: number
				if entry.text[i] == nil then
					entry.got += 1
				end
				entry.text[i] = body -- printed twice (the Test tab's button): the later one wins
			end
		end
	end
end

local written, broken = 0, 0
for session, bySession in marks do
	for id, entry in bySession do
		if entry.got < entry.total then
			broken += 1
			print(`incomplete: session {session} mark {id} has {entry.got} of {entry.total} pieces`)
			continue
		end
		local parts = table.create(entry.total)
		for i = 1, entry.total do
			parts[i] = entry.text[i]
		end
		local dir = `{out}/{session}`
		if not fs.isDir(dir) then
			fs.writeDir(dir)
		end
		fs.writeFile(`{dir}/mark_{id}.json`, table.concat(parts))
		written += 1
	end
end
print(
	`{written} mark(s) written under {out}, {broken} incomplete, from the {math.min(newest, #names)} newest logs`
)
