local MapSounds = require("../src/shared/Core/MapSounds")

local function eq(a: any, b: any, msg: string)
	assert(a == b, `{msg}: expected {tostring(b)}, got {tostring(a)}`)
end

return {
	["crossed: a frame inside the step fires, outside does not"] = function()
		eq(MapSounds.crossed(130, 145, 140, 576), true, "140 in 130..145")
		eq(MapSounds.crossed(140, 145, 140, 576), false, "the start itself was passed before")
		eq(MapSounds.crossed(130, 140, 140, 576), true, "the end is inside")
		eq(MapSounds.crossed(141, 150, 140, 576), false, "already past")
	end,
	["crossed: wraps past the loop's end"] = function()
		eq(MapSounds.crossed(570, 3, 0, 576), true, "0 between 570 and 3")
		eq(MapSounds.crossed(570, 3, 574, 576), true, "574 between 570 and 3")
		eq(MapSounds.crossed(570, 3, 10, 576), false, "10 not between")
	end,
	["crossed: a jump of half a loop or more fires nothing"] = function()
		eq(MapSounds.crossed(0, 300, 140, 576), false, "a jump")
		eq(MapSounds.crossed(5, 5, 5, 576), false, "no step")
	end,
	["entered: the first reading fires a cue on its own frame, and no other"] = function()
		eq(MapSounds.entered(0, 0, 576), true, "starting on the cue")
		eq(MapSounds.entered(0.4, 0, 576), true, "less than a frame past it")
		eq(MapSounds.entered(1, 0, 576), false, "a whole frame past")
		eq(MapSounds.entered(0, 288, 576), false, "a cue half a loop away")
		eq(MapSounds.entered(575.5, 0, 576), false, "just before the cue")
	end,
	["frames: every repeats through the loop"] = function()
		local f = MapSounds.frames({ 140 }, 192, 576)
		eq(#f, 3, "three a loop")
		eq(f[1], 140, "first")
		eq(f[2], 332, "second")
		eq(f[3], 524, "third")
		local g = MapSounds.frames({ 600, 20 }, nil, 576)
		eq(g[1], 20, "kept")
		eq(g[2], 24, "wrapped into the loop")
	end,
	["passed: a bearing crossed either way round"] = function()
		eq(MapSounds.passed(0.1, 0.3, 0.2), true, "forward")
		eq(MapSounds.passed(0.3, 0.1, 0.2), true, "backward")
		eq(MapSounds.passed(0.1, 0.15, 0.2), false, "not reached")
		eq(MapSounds.passed(3.1, -3.1, math.pi), true, "across the half turn")
		eq(MapSounds.passed(0, 2, 1), false, "a jump")
	end,
	["musicOn: the theme plays while fighting, and only then"] = function()
		eq(MapSounds.musicOn("Fighting"), true, "fighting")
		eq(MapSounds.musicOn("Starting"), false, "the countdown")
		eq(MapSounds.musicOn("RoundOver"), false, "the round's end")
		eq(MapSounds.musicOn("Intermission"), false, "between rounds")
		eq(MapSounds.musicOn(nil), false, "no round state")
	end,
	["musicOn: the lobby's music (when = always) plays in every phase"] = function()
		eq(MapSounds.musicOn("Intermission", "always"), true, "between rounds")
		eq(MapSounds.musicOn("Fighting", "always"), true, "fighting")
		eq(MapSounds.musicOn(nil, "always"), true, "no round state")
		eq(MapSounds.musicOn("Starting", "fight"), false, "an unknown `when` is the fight rule")
	end,
	["bearing: x is 0, z is a quarter turn"] = function()
		eq(MapSounds.bearing(1, 0), 0, "x")
		assert(math.abs(MapSounds.bearing(0, 1) - math.pi / 2) < 1e-9, "z")
	end,
}
