--!strict
-- Bakes the remade elemental kits' keyed clips (Config/AnimClipsKit<Kit>) with the game's own Shared/KitClipBake and
-- writes them as JSON for the onion-skin study renders (animations/hand/onion.py):
--   { <clip>: { strike = seconds?, frames = { { t, pose = { [joint] = { rx, ry, rz, px, py, pz } } } } } }
--
--   lune run dump_kit_clips [out path]     (default animations/hand/out/kit_clips.json)
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local net = require("@lune/net")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local env = setmetatable({ CFrame = roblox.CFrame }, { __index = getfenv() })
local KitClipBake = luau.load(
	fs.readFile("src/shared/KitClipBake.luau"),
	{ debugName = "KitClipBake", environment = env }
)() :: any

local out = {}
for _, kitId in { "Inferno", "Frost", "Tempest", "Trickster", "Beast", "Dragon", "Bruiser", "Styles" } do
	local path = `src/shared/Config/AnimClipsKit{kitId}.luau`
	if fs.isFile(path) then
		for name, keyed in require(`../{path}`) :: any do
			local clip = if keyed.keys then KitClipBake.bake(keyed) else keyed
			out[name] = { strike = clip.strike, frames = clip.frames, kit = kitId }
		end
	end
end
local target = process.args[1] or "animations/hand/out/kit_clips.json"
fs.writeFile(target, net.jsonEncode(out))
local n = 0
for _ in out do
	n += 1
end
print(`{n} clips written to {target}`)
