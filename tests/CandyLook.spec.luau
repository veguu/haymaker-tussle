--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The game UI's chunky simulator look (design/ui-style-plan.md): colours by job, the word outline, the press.
local CandyLook = require("../src/shared/Core/CandyLook")

local function isHex(s: string): boolean
	return string.match(s, "^#%x%x%x%x%x%x$") ~= nil
end

local function brightness(hex: string): number
	local r = tonumber(string.sub(hex, 2, 3), 16) :: number
	local g = tonumber(string.sub(hex, 4, 5), 16) :: number
	local b = tonumber(string.sub(hex, 6, 7), 16) :: number
	return 0.299 * r + 0.587 * g + 0.114 * b
end

return {
	["every job has a lit top lighter than its base and a lip darker than it"] = function()
		for job, t in CandyLook.Jobs do
			assert(isHex(t.lit) and isHex(t.base) and isHex(t.lip), job)
			assert(brightness(t.lit) > brightness(t.base), job .. ": the top is lit")
			assert(
				brightness(t.lip) < brightness(t.base),
				job .. ": the lip is darker, so it reads as depth"
			)
		end
	end,

	["the jobs are exactly go, no, menu, money, plain, and HUD area 1's fact and train (one meaning per colour)"] = function()
		local names = {}
		for job in CandyLook.Jobs do
			table.insert(names, job)
		end
		table.sort(names)
		assert(
			table.concat(names, ",") == "fact,go,menu,money,no,plain,train",
			table.concat(names, ",")
		)
	end,

	["a pointed slab lightens, a locked one goes flat stone, a pressed one keeps its colours"] = function()
		local rest = CandyLook.tones("go", "rest")
		local pointed = CandyLook.tones("go", "pointed")
		assert(brightness(pointed.base) > brightness(rest.base), "the pointer lightens the face")
		assert(pointed.lip == rest.lip, "the lip does not change under the pointer")
		local locked = CandyLook.tones("money", "locked")
		assert(locked.lit == locked.base, "a locked face has no gradient")
		assert(CandyLook.tones("no", "pressed").base == CandyLook.tones("no", "rest").base)
	end,

	["a tinted slab keeps its colour as the base, lit above it, lip below it, stone when locked"] = function()
		local t = CandyLook.tinted("#FF7A2F", "rest")
		assert(t.base == "#FF7A2F")
		assert(brightness(t.lit) > brightness(t.base) and brightness(t.lip) < brightness(t.base))
		local p = CandyLook.tinted("#FF7A2F", "pointed")
		assert(brightness(p.base) > brightness(t.base), "the pointer lightens a tinted face too")
		assert(CandyLook.tinted("#FF7A2F", "locked") == CandyLook.Locked)
	end,

	["every panel colour has a lit top lighter than its base and a darker lip"] = function()
		for name, t in CandyLook.Panels do
			assert(
				brightness(t.lit) > brightness(t.base) and brightness(t.lip) < brightness(t.base),
				name
			)
		end
	end,

	["an unknown job is an error, not a silent colour"] = function()
		assert(not pcall(CandyLook.tones, "kitTempest", "rest"))
	end,

	["mix runs from one colour to the other"] = function()
		assert(CandyLook.mix("#000000", "#FFFFFF", 0) == "#000000")
		assert(CandyLook.mix("#000000", "#FFFFFF", 1) == "#FFFFFF")
		assert(CandyLook.mix("#000000", "#FFFFFF", 0.5) == "#808080")
	end,

	["the word outline is a ninth of the size in half-unit steps, never under 1.5"] = function()
		assert(CandyLook.stroke(9) == 1.5)
		assert(CandyLook.stroke(18) == 2)
		assert(CandyLook.stroke(27) == 3)
		assert(CandyLook.stroke(40) == 4.5)
		for size = 10, 60 do
			local s = CandyLook.stroke(size)
			assert(s * 2 == math.floor(s * 2), "half-unit steps")
			assert(s <= size / 6, "never thick enough to fill the counters")
		end
	end,

	["a pressed face sinks into its lip, and never past it"] = function()
		assert(CandyLook.faceDrop("rest") == 0)
		assert(CandyLook.faceDrop("pressed") == CandyLook.Sink)
		assert(CandyLook.Sink < CandyLook.Lip, "some lip still shows under a pressed face")
	end,
}
