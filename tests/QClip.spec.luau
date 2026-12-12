--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Which part of a Q move's own clip shows when its run ends (Core/QClip), and the Blender-made Q clips tied to their
-- runs' shapes (design/kits/ringout_mobility_anims_v1.md, section 6): if a shape is tuned in play, this says which
-- clip's beats are now off.
local QClip = require("../src/shared/Core/QClip")
local QShape = require("../src/shared/Core/QShape")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local BlenderMoves = require("../src/shared/Config/KitMoves/BlenderMoves")

local S = (CombatConfig :: any).Specials
local JET: any = { strike = 5 / 60, free = 38 / 60, seconds = 54 / 60 }

return {
	["a run that goes its whole way lets the clip play on"] = function()
		local what, to = QClip.onRunEnd(JET, "arrived", 0.5)
		assert(what == "keep" and to == nil)
	end,
	["a run cut short jumps the clip to its arrival"] = function()
		for _, reason in { "blocked", "landed", "contact" } do
			local what, to = QClip.onRunEnd(JET, reason, 0.2)
			assert(what == "jump" and to == JET.free, reason)
		end
	end,
	["a run cut short after the arrival began plays on"] = function()
		local what = QClip.onRunEnd(JET, "blocked", 0.7)
		assert(what == "keep")
	end,
	["a clip that runs on into the Sprint fades out when its run is cut short"] = function()
		local clip: any = { strike = 5 / 60, free = 38 / 60, seconds = 50 / 60, early = "stop" }
		for _, reason in { "blocked", "landed", "contact" } do
			local what, fade = QClip.onRunEnd(clip, reason, 0.2)
			assert(what == "stop" and fade == QClip.EarlyStopFade, reason)
		end
		assert(QClip.onRunEnd(clip, "blocked", 0.7) == "keep")
		assert(QClip.onRunEnd(clip, "arrived", 0.2) == "keep")
	end,
	["the Jet Dash fades out when cut short, never jumps"] = function()
		assert(BlenderMoves.InfT and (BlenderMoves.InfT :: any).early == "stop")
	end,
	["a stun or a knock takes the body from the clip"] = function()
		for _, reason in { "stunned", "knocked" } do
			assert(QClip.onRunEnd(JET, reason, 0.2) == "stop", reason)
		end
	end,
	["a clip with no arrival marker plays on"] = function()
		assert(QClip.onRunEnd({ strike = 0.1, seconds = 1 }, "blocked", 0.2) == "keep")
	end,
	["the Jet Dash clip's travel ends where its run does"] = function()
		local clip = BlenderMoves.InfT
		assert(clip, "InfT is not in KitMoves/BlenderMoves")
		local cfg = S.Combust
		-- it sets off on the frame the startup ends
		assert(
			math.abs(clip.strike - cfg.Startup) <= 1 / 60,
			`strike {clip.strike * 60} vs startup {cfg.Startup * 60}`
		)
		-- its arrival starts once the flight (the shape and its extra) is over, and not long after
		local ends = QClip.travelEnd(clip.strike, QShape.seconds(cfg))
		local free = clip.free * 60
		assert(
			free >= ends - 1 and free <= ends + 8,
			`free {free} vs the run ending at frame {ends}`
		)
		-- and a recovery follows the arrival
		assert(clip.seconds * 60 >= free + 12, "no room for the arrival and recovery")
	end,
	["the Blender-made clips are not also in another KitMoves module"] = function()
		local fs = require("@lune/fs")
		for _, file in fs.readDir("src/shared/Config/KitMoves") do
			if file ~= "BlenderMoves.luau" and string.match(file, "%.luau$") then
				local other: any = (require :: any)(
					"../src/shared/Config/KitMoves/" .. string.gsub(file, "%.luau$", "")
				)
				for name in BlenderMoves :: any do
					assert(other[name] == nil, `{name} is in both BlenderMoves and {file}`)
				end
			end
		end
	end,
}
