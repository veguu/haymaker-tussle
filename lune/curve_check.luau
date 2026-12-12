--!nocheck
-- curve_check - finds NumberSequence curves that Rojo will refuse ("NumberSequence must end at time=1.0").
--
-- Why: on 2026-12-02 an emitter carried Studio-beta settings (AlphaErosion, WarpSize...) whose curves never reached
-- time 1. `rojo build` and Studio opened it without complaint, but live sync stopped for everyone. Lune's Roblox library
-- hides properties it does not know, so this reads the files' own bytes and checks every NumberSequence by its data
-- type, whatever the property is called. Changes nothing.
--
--   lune run lune/curve_check                 every .rbxm and .rbxmx Rojo syncs (src/)
--   lune run lune/curve_check -- a.rbxm b.rbxm only these files
--   lune run lune/curve_check -- --selftest   proves it catches a bad curve
--
-- Exit code: 0 = all curves start at 0 and end at 1, 1 = a bad curve (listed), 2 = a file could not be read
-- (never read that as "fine"). tools/sync_guard.py runs it before a sync.
local fs = require("@lune/fs")
local process = require("@lune/process")

local NUMBER_SEQUENCE = 0x15
local EPS = 1e-4

-- LZ4 block (no frame), as Roblox writes its chunks.
local function lz4Block(src: buffer, start: number, length: number, outSize: number): buffer
	local out = buffer.create(outSize)
	local i, o, stop = start, 0, start + length
	while i < stop do
		local token = buffer.readu8(src, i)
		i += 1
		local lit = bit32.rshift(token, 4)
		if lit == 15 then
			repeat
				local b = buffer.readu8(src, i)
				i += 1
				lit += b
			until b ~= 255
		end
		buffer.copy(out, o, src, i, lit)
		i += lit
		o += lit
		if i >= stop then
			break
		end
		local offset = buffer.readu16(src, i)
		i += 2
		local len = bit32.band(token, 15)
		if len == 15 then
			repeat
				local b = buffer.readu8(src, i)
				i += 1
				len += b
			until b ~= 255
		end
		len += 4
		for _ = 1, len do -- byte by byte: the copy may overlap itself
			buffer.writeu8(out, o, buffer.readu8(out, o - offset))
			o += 1
		end
	end
	return out
end

type Chunk = { name: string, data: buffer }

local function readChunks(b: buffer): ({ Chunk }?, string?)
	if buffer.len(b) < 32 or buffer.readstring(b, 0, 8) ~= "<roblox!" then
		return nil, "not a binary Roblox file"
	end
	local chunks, pos = {}, 32
	while pos + 16 <= buffer.len(b) do
		local name = buffer.readstring(b, pos, 4)
		local clen, ulen = buffer.readu32(b, pos + 4), buffer.readu32(b, pos + 8)
		local body = pos + 16
		local data
		if clen == 0 then
			data = buffer.create(ulen)
			buffer.copy(data, 0, b, body, ulen)
			pos = body + ulen
		else
			if clen >= 4 and buffer.readu32(b, body) == 0xFD2FB528 then
				return nil, "chunk " .. name .. " is zstd-compressed (saved by Studio); save it with Lune or Rojo to check it"
			end
			local ok, made = pcall(lz4Block, b, body, clen, ulen)
			if not ok then
				return nil, "chunk " .. name .. " did not decompress: " .. tostring(made)
			end
			data = made
			pos = body + clen
		end
		table.insert(chunks, { name = name, data = data })
		if name == "END\0" then
			break
		end
	end
	return chunks
end

local function readString(d: buffer, p: number): (string, number)
	local n = buffer.readu32(d, p)
	return buffer.readstring(d, p + 4, n), p + 4 + n
end

-- Returns a list of problems, or nil and an error.
local function checkBinary(b: buffer): ({ string }?, string?)
	local chunks, err = readChunks(b)
	if not chunks then
		return nil, err
	end
	local classes = {}
	for _, c in chunks do
		if c.name == "INST" then
			local id = buffer.readu32(c.data, 0)
			local className, p = readString(c.data, 4)
			classes[id] = { name = className, count = buffer.readu32(c.data, p + 1) }
		end
	end
	local problems, seen = {}, 0
	for _, c in chunks do
		if c.name == "PROP" then
			local id = buffer.readu32(c.data, 0)
			local prop, p = readString(c.data, 4)
			local kind = buffer.readu8(c.data, p)
			p += 1
			local class = classes[id]
			if kind == NUMBER_SEQUENCE and class then
				for index = 1, class.count do
					local n = buffer.readu32(c.data, p)
					p += 4
					seen += 1
					local first = buffer.readf32(c.data, p)
					local last = buffer.readf32(c.data, p + (n - 1) * 12)
					p += n * 12
					if n < 2 or math.abs(first) > EPS or math.abs(last - 1) > EPS then
						table.insert(
							problems,
							string.format(
								"%s #%d .%s: %d keys, from time %.4f to %.4f (must be 0 to 1)",
								class.name,
								index,
								prop,
								n,
								first,
								last
							)
						)
					end
				end
			end
		end
	end
	problems.seen = seen
	return problems
end

local function checkXml(text: string): { string }
	local problems, seen = {}, 0
	for prop, body in text:gmatch('<NumberSequence name="([^"]+)">([^<]*)</NumberSequence>') do
		seen += 1
		local values = {}
		for v in body:gmatch("%S+") do
			table.insert(values, tonumber(v))
		end
		local n = #values // 3
		local first, last = values[1] or -1, values[(n - 1) * 3 + 1] or -1
		if n < 2 or math.abs(first) > EPS or math.abs(last - 1) > EPS then
			table.insert(problems, string.format(".%s: %d keys, from time %.4f to %.4f (must be 0 to 1)", prop, n, first, last))
		end
	end
	problems.seen = seen
	return problems
end

local function check(path: string): ({ string }?, string?)
	if path:lower():match("%.rbxmx$") or path:lower():match("%.rbxlx$") then
		return checkXml(fs.readFile(path))
	end
	return checkBinary(buffer.fromstring(fs.readFile(path)))
end

local function walk(dir: string, into: { string })
	for _, name in fs.readDir(dir) do
		local path = dir .. "/" .. name
		if fs.isDir(path) then
			walk(path, into)
		elseif name:lower():match("%.rbxmx?$") then
			table.insert(into, path)
		end
	end
end

-- Builds a model with one good and one bad curve, written uncompressed, and checks that only the bad one is caught.
local function selftest(): number
	local roblox = require("@lune/roblox")
	local e = roblox.Instance.new("ParticleEmitter")
	e.Size = roblox.NumberSequence.new({
		roblox.NumberSequenceKeypoint.new(0, 1),
		roblox.NumberSequenceKeypoint.new(1, 2),
	})
	e.Transparency = roblox.NumberSequence.new({
		roblox.NumberSequenceKeypoint.new(0, 0),
		roblox.NumberSequenceKeypoint.new(0.5, 0.5),
		roblox.NumberSequenceKeypoint.new(1, 1),
	})
	local good = buffer.fromstring(roblox.serializeModel({ e }))
	local ok = checkBinary(good)
	assert(ok and #ok == 0 and ok.seen >= 2, "a good model was flagged or not read")
	-- Rewrite every chunk uncompressed, moving the Transparency curve's last time from 1 to 0.9.
	local chunks = assert(readChunks(good))
	local parts = { buffer.readstring(good, 0, 32) }
	for _, c in chunks do
		if c.name == "PROP" then
			local prop = readString(c.data, 4)
			if prop == "Transparency" then
				local p = 4 + 4 + #prop + 1
				local n = buffer.readu32(c.data, p)
				buffer.writef32(c.data, p + 4 + (n - 1) * 12, 0.9)
			end
		end
		table.insert(parts, c.name .. string.pack("<I4I4I4", 0, buffer.len(c.data), 0) .. buffer.tostring(c.data))
	end
	local bad = checkBinary(buffer.fromstring(table.concat(parts)))
	assert(bad and #bad == 1 and bad[1]:find("Transparency"), "the bad curve was not caught")
	local xmlBad = checkXml('<NumberSequence name="AlphaErosion">0 0 0 0.5 1 0 </NumberSequence>')
	assert(#xmlBad == 1, "the bad XML curve was not caught")
	print("curve_check selftest: passed (a good model passes, a curve ending at 0.9 is caught, binary and XML)")
	return 0
end

local args = process.args
if args[1] == "--selftest" then
	process.exit(selftest())
end
local files = {}
if #args > 0 then
	files = table.clone(args)
else
	walk("src", files)
end
table.sort(files)
local bad, unreadable, curves = 0, 0, 0
for _, path in files do
	local problems, err = check(path)
	if not problems then
		unreadable += 1
		print("CANNOT CHECK " .. path .. ": " .. err)
	else
		curves += problems.seen
		for _, line in ipairs(problems) do
			bad += 1
			print("BAD CURVE " .. path .. ": " .. line)
		end
	end
end
print(string.format("curve_check: %d files, %d curves, %d bad, %d unreadable", #files, curves, bad, unreadable))
process.exit(if unreadable > 0 then 2 elseif bad > 0 then 1 else 0)
