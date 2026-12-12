-- Bruiser uppercut hit sound, round brzup1 (design/kits/bruiser_uppercut_fx_plan_v1.md, "Sound", agreed 2026-12-11):
-- ONE sound at the strike in place of m1_finish + launch: a deep, dull body blow with a short gritty crunch and a
-- rising rush of air, about 0.6 to 0.9 s, "a heavy fist into a body that throws it upward". Stylized game / anime
-- hits, not real foley (the owner, 2026-12-05). Plain words, 40 deep, the creators already marked good searched
-- first. Run in Studio Edit with execute_luau; rows in _G.BRZUPLINES "id|title|artist|dur|word|rank[|G]".
local AS = game:GetService("AssetService")
local WORDS = {
	"uppercut", "heavy punch", "strong punch", "big punch", "punch launch", "launch hit", "heavy hit",
	"heavy impact", "anime punch", "anime hit", "super punch", "power punch", "brutal punch", "knockback",
	"knock up", "launcher", "smash hit", "body blow", "slam punch", "ground punch",
}
local MAIN = { "punch", "hit", "impact", "launch" }
local GOOD = { "GleonoffG", "FooledPulse", "BWMixezz", "Axellatic", "Holtels", "RedCursonGaming" }
local PER, MAXD = 40, 2.5
local seen, out = {}, {}
local function search(word, artist)
	local p = Instance.new("AudioSearchParams")
	p.SearchKeyword = word
	p.AudioSubType = Enum.AudioSubType.SoundEffect
	p.MaxDuration = MAXD
	if artist then p.Artist = artist end
	local ok, pages = pcall(function() return AS:SearchAudio(p) end)
	if not ok then return end
	local rank = 0
	while rank < PER do
		for _, a in pages:GetCurrentPage() do
			rank += 1
			local id = a.Id or a.AssetId
			if id and not seen[id] then
				seen[id] = true
				table.insert(out, { word = word, rank = rank, id = id, title = a.Title or a.Name, artist = a.Artist or a.CreatorName, dur = a.Duration, good = artist ~= nil })
			end
			if rank >= PER then break end
		end
		if pages.IsFinished or rank >= PER then break end
		if not pcall(function() pages:AdvanceToNextPageAsync() end) then break end
	end
end
for _, w in MAIN do for _, g in GOOD do search(w, g) end end
for _, w in WORDS do search(w, nil) task.wait() end
local lines = {}
for _, r in out do
	table.insert(lines, string.format("%s|%s|%s|%.2f|%s|%d%s", tostring(r.id), tostring(r.title), tostring(r.artist), tonumber(r.dur) or 0, r.word, r.rank, if r.good then "|G" else ""))
end
_G.BRZUPLINES = lines
return #lines
