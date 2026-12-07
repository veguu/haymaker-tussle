--!nocheck
-- Dumps every clip the fighters play (built exactly as the game builds it, Shared/ClipBuild) to one JSON file in the
-- format gold/tools/r6_clips.py reads, with the module each clip's playing version comes from. Used to measure all
-- the game's clips at once (the animation triage, 2026-12-06). Nothing is changed.
--   lune run lune/clip_dump <out.json>
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local roblox = require("@lune/roblox")
local CFrame = roblox.CFrame

local ClipBuild = require("../src/shared/ClipBuild")
local C = "../src/shared/Config/"
local sources = {
	clips = require(C .. "AnimClips"),
	ultimate = require(C .. "AnimClipsUltimate"),
	hand = require(C .. "AnimClipsHand"),
	handMirror = require(C .. "AnimClipsHandMirror"),
	boxer = { require(C .. "AnimClipsBoxer"), require(C .. "AnimClipsBoxerPunches") },
	kitMoves = {},
	kitStyles = require(C .. "AnimClipsKitStyles"),
}
local origin = {}
local function mark(module, label)
	for name in module do
		origin[name] = label
	end
end
mark(sources.clips, "AnimClips (baked base)")
mark(sources.ultimate, "AnimClipsUltimate (build_strikes)")
mark(sources.hand, "AnimClipsHand (Blender hand-keyed)")
mark(sources.handMirror, "AnimClipsHandMirror (mirrored)")
mark(sources.boxer[1], "AnimClipsBoxer (gold/anim)")
mark(sources.boxer[2], "AnimClipsBoxerPunches (Eclipse punch builder)")
mark(sources.kitStyles, "AnimClipsKitStyles (typed poses)")
for _, file in fs.readDir("src/shared/Config/KitMoves") do
	local module = require(C .. "KitMoves/" .. string.gsub(file, "%.luau$", ""))
	table.insert(sources.kitMoves, module)
	mark(module, "KitMoves/" .. file .. " (gold/anim, Eclipse)")
end

local clips = ClipBuild.build(sources, function()
	return true
end)
local out = {}
for name, clip in clips do
	if clip.frames then
		local keys = {}
		for _, frame in clip.frames do
			local poses = {}
			for part, v in frame.pose do
				local c = CFrame.new(v[4], v[5], v[6])
					* CFrame.Angles(math.rad(v[1]), math.rad(v[2]), math.rad(v[3]))
				local comps = { c:GetComponents() }
				poses[part] = { cf = comps, style = "Linear", dir = "In" }
			end
			table.insert(keys, { t = frame.t, poses = poses })
		end
		local base = if string.sub(name, -3) == "Run" and clips[string.sub(name, 1, -4)]
			then string.sub(name, 1, -4)
			else name
		table.insert(out, {
			id = name,
			name = origin[base] or "variant (AnimVariants)",
			loop = clip.loop,
			priority = clip.priority,
			keys = keys,
		})
	end
end
fs.writeFile(process.args[1], serde.encode("json", out))
print(#out .. " clips written")
