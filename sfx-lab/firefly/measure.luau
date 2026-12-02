-- Measures every Firefly clip in sfx-lab/firefly/raw (decoded to mono 8 kHz float by ffmpeg into raw/_pcm): when it
-- starts (first 5 ms window within 20 dB of its peak), where it peaks, how loud (peak and RMS, dBFS), how long it rings
-- (time from the onset until it stays 30 dB under the peak), and its tail share (energy after onset+0.25 s over all:
-- a wet, reverberant take keeps a big tail). Prints one line per file as CSV.
local fs = require("@lune/fs")
local process = require("@lune/process")

local dir = process.args[1]
local RATE = 8000
local WIN = 40 -- 5 ms

print("file,onset,peakAt,peakDb,rmsDb,ring,tailShare,crestDb")
for _, name in fs.readDir(dir) do
	if string.sub(name, -4) == ".f32" then
		local data = fs.readFile(dir .. "/" .. name)
		local n = #data // 4
		local env = {}
		local total, sumSq, peak, peakAt = 0, 0, 0, 0
		for w = 0, n // WIN - 1 do
			local sq = 0
			for i = 0, WIN - 1 do
				local v = string.unpack("<f", data, (w * WIN + i) * 4 + 1)
				sq += v * v
				local a = math.abs(v)
				if a > peak then
					peak, peakAt = a, (w * WIN + i) / RATE
				end
			end
			env[w + 1] = math.sqrt(sq / WIN)
			sumSq += sq
			total += WIN
		end
		local envPeak = 0
		for _, e in env do
			envPeak = math.max(envPeak, e)
		end
		local onset, last = nil, 0
		for i, e in env do
			if not onset and e >= envPeak * 0.1 then
				onset = (i - 1) * WIN / RATE
			end
			if e >= envPeak * 0.0316 then
				last = i * WIN / RATE
			end
		end
		onset = onset or 0
		local tail, all = 0, 0
		for i, e in env do
			local t = (i - 1) * WIN / RATE
			all += e * e
			if t > onset + 0.25 then
				tail += e * e
			end
		end
		local rms = math.sqrt(sumSq / math.max(total, 1))
		local function db(x)
			return 20 * math.log10(math.max(x, 1e-9))
		end
		print(string.format("%s,%.3f,%.3f,%.1f,%.1f,%.2f,%.2f,%.1f", name, onset, peakAt, db(peak), db(rms), last - onset, tail / math.max(all, 1e-12), db(peak) - db(rms)))
	end
end
