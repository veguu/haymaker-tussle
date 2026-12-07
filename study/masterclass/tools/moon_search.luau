-- Moonburst sound search (plans/08 Moonburst - rebuild.md, "The sound, beat by beat"). Run in Studio, Edit mode, with execute_luau.
-- Plain words, all creators, 35 results deep per word; returns JSON rows {beat, word, rank, id, title, artist, dur}.
-- The owner's good creators (GleonoffG, BWMixezz, FooledPulse) are searched by name too, so they come first when picking.
local AS = game:GetService("AssetService")
local H = game:GetService("HttpService")
local BEATS = {
	{ "charge", 4.5, { "celestial", "celestial charge", "moon", "star charge", "magic charge", "cosmic charge", "holy charge", "charge up magic" } },
	{ "throw", 2.0, { "magic slash", "crescent", "moon slash", "magic swoosh", "energy slash" } },
	{ "clash", 3.0, { "energy clash", "magic block", "energy hold", "energy shield", "beam clash" } },
	{ "burst", 7.0, { "celestial explosion", "star explosion", "cosmic explosion", "galaxy", "magic explosion", "holy explosion" } },
	{ "twinkle", 4.0, { "twinkle", "sparkle", "glitter" } },
}
local GOOD = { "GleonoffG", "BWMixezz", "FooledPulse" }
local PER = 35
local seen, out = {}, {}
local function search(beat, maxd, word, artist)
	local p = Instance.new("AudioSearchParams")
	p.SearchKeyword = word
	p.AudioSubType = Enum.AudioSubType.SoundEffect
	p.MaxDuration = maxd
	if artist then
		p.Artist = artist
	end
	local ok, pages = pcall(function()
		return AS:SearchAudio(p)
	end)
	if not ok then
		table.insert(out, { error = word .. ": " .. tostring(pages) })
		return
	end
	local rank = 0
	while rank < PER do
		for _, a in pages:GetCurrentPage() do
			rank += 1
			local id = a.Id or a.AssetId
			local key = beat .. ":" .. tostring(id)
			if id and not seen[key] then
				seen[key] = true
				table.insert(out, { beat = beat, word = word, rank = rank, id = id, title = a.Title or a.Name, artist = a.Artist or a.CreatorName, dur = a.Duration, good = artist ~= nil })
			end
			if rank >= PER then
				break
			end
		end
		if pages.IsFinished or rank >= PER then
			break
		end
		if not pcall(function()
			pages:AdvanceToNextPageAsync()
		end) then
			break
		end
	end
end
for _, b in BEATS do
	for _, w in b[3] do
		for _, g in GOOD do
			search(b[1], b[2], w, g)
		end
		search(b[1], b[2], w, nil)
		task.wait()
	end
end
_G.MOONSEARCH = H:JSONEncode(out)
return #out .. " rows, " .. #_G.MOONSEARCH .. " characters (read them with string.sub(_G.MOONSEARCH, a, b))"
