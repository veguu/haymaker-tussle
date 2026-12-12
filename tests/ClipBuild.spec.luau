--!strict
-- The clip table built from the real clip modules (Shared/ClipBuild), and the timings-only copy a live game gets
-- (Shared/ClipData sends it to players as JSON): nothing the game reads may be lost or changed on the way.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local ClipBuild = require("../src/shared/ClipBuild")

local CONFIG = "../src/shared/Config/"
local kitMoves = {}
for _, file in fs.readDir("src/shared/Config/KitMoves") do
	if string.match(file, "%.luau$") then
		table.insert(
			kitMoves,
			(require :: any)(CONFIG .. "KitMoves/" .. string.gsub(file, "%.luau$", ""))
		)
	end
end
local kitStyles = require("../src/shared/Config/AnimClipsKitStyles")
local sources: any = {
	clips = require("../src/shared/Config/AnimClips"),
	ultimate = require("../src/shared/Config/AnimClipsUltimate"),
	hand = require("../src/shared/Config/AnimClipsHand"),
	handMirror = require("../src/shared/Config/AnimClipsHandMirror"),
	boxer = {
		require("../src/shared/Config/AnimClipsBoxer"),
		require("../src/shared/Config/AnimClipsBoxerPunches"),
	},
	kitMoves = kitMoves,
	kitStyles = kitStyles,
}
local ids = require("../src/shared/Config/AnimAssetIds")

local function all(_name: string): boolean
	return true
end
local function uploaded(name: string): boolean
	return (ids :: any)[name] ~= nil
end

local function same(a: any, b: any, path: string)
	if type(a) == "number" and type(b) == "number" then
		assert(math.abs(a - b) < 1e-9, `{path}: {a} became {b}`)
		return
	end
	assert(type(a) == type(b), `{path}: a {type(a)} became a {type(b)}`)
	if type(a) == "table" then
		for key, value in a do
			same(value, b[key], `{path}.{key}`)
		end
		for key in b do
			assert(a[key] ~= nil, `{path}.{key} appeared`)
		end
	else
		assert(a == b, `{path}: {a} became {b}`)
	end
end

return {
	["every clip has the timings the game reads"] = function()
		local count = 0
		for name, clip in ClipBuild.build(sources, all) do
			count += 1
			assert(type(clip.seconds) == "number", `{name} has no length`)
			assert(type(clip.priority) == "string", `{name} has no priority`)
			assert(type(clip.frames) == "table" and #clip.frames > 0, `{name} has no keyframes`)
		end
		assert(count > 100, `only {count} clips`)
	end,

	["a live game gets the same clips, every timing kept, no keyframes"] = function()
		local built = ClipBuild.build(sources, uploaded)
		local wire = serde.decode("json", serde.encode("json", ClipBuild.slim(built)))
		for name, clip in built do
			local sent = wire[name]
			assert(sent, `{name} was not sent`)
			assert(sent.frames == nil, `{name} still carries its keyframes`)
			for key, value in clip do
				if key ~= "frames" then
					same(value, sent[key], `{name}.{key}`)
				end
			end
		end
		for name in wire do
			assert(built[name], `{name} was sent but isn't a clip`)
		end
	end,

	["the slim copy leaves the built clips whole"] = function()
		local built = ClipBuild.build(sources, all)
		ClipBuild.slim(built)
		for name, clip in built do
			assert(clip.frames, `{name} lost its keyframes`)
		end
	end,

	["only uploaded hand-keyed and kit clips are used in a live game"] = function()
		local live = ClipBuild.build(sources, uploaded)
		for name in kitStyles do
			if not uploaded(name) then
				assert(live[name] == nil, `{name} isn't uploaded but is in the live table`)
			end
		end
	end,

	["Run twins have no legs and keep the standing clip's timings"] = function()
		local built = ClipBuild.build(sources, all)
		local twins = 0
		for name, clip in built do
			local standing = string.match(name, "^(.+)Run$")
			-- (a `whole` one is a keyed twin of its own, legs and all: the Wingbeat's DrgTRun)
			if
				standing
				and built[standing]
				and not clip.whole
				and #clip.frames == #built[standing].frames
			then
				twins += 1
				assert(clip.seconds == built[standing].seconds, `{name} changed length`)
				for _, frame in clip.frames do
					assert(
						frame.pose["Right Leg"] == nil and frame.pose["Left Leg"] == nil,
						`{name} has legs`
					)
				end
			end
		end
		assert(twins >= 9, `only {twins} Run twins`)
	end,

	["a Blender clip no kit has (own) is played as it is, and only once uploaded in a live game"] = function()
		local built = ClipBuild.build(sources, all)
		local live = ClipBuild.build(sources, uploaded)
		local found = 0
		for _, module in kitMoves do
			for name, clip in module do
				if clip.own then
					found += 1
					assert(kitStyles[name] == nil, `{name} is own but a kit has it`)
					assert(built[name] == clip, `{name} is not played as it is`)
					assert(built[`{name}Run`] == nil, `{name} got a Run twin`)
					assert(
						(live[name] ~= nil) == uploaded(name),
						`{name}: live table and upload disagree`
					)
				end
			end
		end
		assert(found >= 1, "no own clip (HardLand) in KitMoves")
		assert(
			built.HardLand and built.HardLand.priority == "Action",
			"HardLand missing or not Action"
		)
	end,

	["the M1 effects get every kit clip's landing limb"] = function()
		local limbs = ClipBuild.limbs(kitStyles)
		for name, clip in kitStyles :: any do
			assert(limbs[name] == clip.limb, `{name}: {clip.limb} became {limbs[name]}`)
		end
	end,
}
