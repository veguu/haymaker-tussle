--!strict
-- The remade elemental kits' keyed clips (Config/AnimClipsKitStyles; Shared/KitClipBake turns
-- them into frames). Checks their shape: what the baker needs and what AnimController looks them up by.
local KitClipBake = require("../src/shared/KitClipBake")

local JOINTS = {
	Torso = true,
	Head = true,
	["Right Arm"] = true,
	["Left Arm"] = true,
	["Right Leg"] = true,
	["Left Leg"] = true,
}
local PREFIXES = {
	Inferno = "Inf",
	Frost = "Frs",
	Tempest = "Tmp",
	Trickster = "Trk",
	Beast = "Bst",
	Dragon = "Drg",
	Bruiser = "Brz",
}
local STYLES = require("../src/shared/Config/AnimClipsKitStyles") :: any
local EASES = { Sine = true, Quad = true, Cubic = true, Quart = true, Quint = true, Linear = true }
local DIRECTIONS = { In = true, Out = true, InOut = true }

return {
	["every keyed clip starts at frame 0, ends on its length, keys in order, every joint at both ends"] = function()
		for kitId, prefix in PREFIXES do
			local count = 0
			local clips = {}
			for name, def in STYLES do
				if string.sub(name, 1, #prefix) == prefix then
					clips[name] = def
				end
			end
			for name, def in clips do
				count += 1
				assert(
					string.sub(name, 1, #prefix) == prefix,
					`{kitId}: {name} has the kit's prefix`
				)
				assert(type(def.frames) == "number" and def.frames > 0, `{name} has a length`)
				local keys = def.keys
				assert(keys[1][1] == 0, `{name} starts at frame 0`)
				assert(keys[#keys][1] == def.frames, `{name} ends on its last frame`)
				for i, key in keys do
					if i > 1 then
						assert(key[1] > keys[i - 1][1], `{name}: keys in order`)
					end
					local style, direction = string.match(key[2], "^(%a+)/(%a+)$")
					assert(
						style and EASES[style] and DIRECTIONS[direction],
						`{name}: easing {key[2]}`
					)
					for joint, value in key[3] do
						assert(JOINTS[joint], `{name}: {joint} is an R6 joint`)
						assert(#value == 6, `{name}: {joint} has rotation and position`)
					end
				end
				local legless = string.sub(name, -8) == "BlockRun" -- a blocker can step
				for joint in JOINTS do
					assert(
						(legless and string.find(joint, "Leg"))
							or keys[1][3][joint] and keys[#keys][3][joint],
						`{name}: {joint} keyed at both ends`
					)
				end
				if def.strike then
					assert(
						def.strike > 0 and def.strike < def.frames,
						`{name}: strike inside the clip`
					)
				end
			end
			assert(count >= 8, `{kitId} has its stance, block, chain and both specials`)
		end
	end,

	["the baker's easing curves are Roblox's"] = function()
		local ease = KitClipBake.ease
		local function near(a: number, b: number): boolean
			return math.abs(a - b) < 1e-6
		end
		assert(
			near(ease("Sine", "InOut", 1 / 3), 0.25) and near(ease("Sine", "InOut", 2 / 3), 0.75)
		)
		assert(near(ease("Quad", "In", 0.5), 0.25) and near(ease("Quad", "Out", 0.5), 0.75))
		assert(
			near(ease("Cubic", "Out", 0.5), 0.875) and near(ease("Cubic", "InOut", 0.25), 0.0625)
		)
		for _, style in { "Sine", "Quad", "Cubic", "Quart", "Quint", "Linear" } do
			for _, direction in { "In", "Out", "InOut" } do
				assert(near(ease(style, direction, 0), 0) and near(ease(style, direction, 1), 1))
			end
		end
	end,
}
