--!strict
-- Check the wall stick's look rules (Core/WallStickLook; design/push-dash-restart/wall-stick-plan-draft.md): the crater
-- fits above a floor, the flakes leave from the upper rim and go up, a flight near the camera is caught, the colour rule
-- for pale, dark and white textured walls, the dealing, and the clip's hold speed.
local CombatConfig = require("../src/shared/Config/CombatConfig")
local MoveFxConfig = require("../src/shared/Config/MoveFxConfig")
local MoveFxScale = require("../src/shared/Core/MoveFxScale")
local WallStickLook = require("../src/shared/Core/WallStickLook")

local LOOK = MoveFxConfig.WallStick
local C: any = CombatConfig

local function near(a: number, b: number, tolerance: number?): boolean
	return math.abs(a - b) < (tolerance or 1e-6)
end

return {
	["a grounded body's crater (root 3 up, lift 1, clear 0.3) is 7.4 studs"] = function()
		local size = WallStickLook.fit(3 + 1, 0, LOOK.Diameter, 0.3, LOOK.MinDiameter)
		assert(size and near(size, 7.4), `got {size}`)
	end,

	["in open air the crater keeps its full size"] = function()
		assert(WallStickLook.fit(20, nil, 10, 0.3, 5) == 10)
		assert(WallStickLook.fit(20, 0, 10, 0.3, 5) == 10)
	end,

	["a crater the floor would cut below its least size is skipped"] = function()
		assert(WallStickLook.fit(2, 0, 10, 0.3, 5) == nil)
		assert(WallStickLook.fit(20, 0, 0 / 0, 0.3, 5) == nil)
	end,

	["the stick's band runs from the stick speed to the launch ceiling, smallest and faintest at the slow end"] = function()
		local band = WallStickLook.band(C.Knock, C.Punch, LOOK)
		assert(band.SlowSpeed == C.Knock.WallStickSpeed)
		assert(band.FastSpeed == C.Punch.LaunchCeiling)
		local size, show = MoveFxScale.ofSpeed(band, C.Knock.WallStickSpeed)
		assert(near(size, LOOK.SmallSize) and near(show, LOOK.FaintShow))
		local big, plain = MoveFxScale.ofSpeed(band, 200)
		assert(near(big, LOOK.BigSize) and near(plain, LOOK.FullShow))
	end,

	["of eight rim points the upper five throw"] = function()
		local points = WallStickLook.rimPoints(8)
		assert(#points == 8)
		local throws = 0
		for _, p in points do
			if p.throws then
				throws += 1
			end
		end
		assert(throws == 5, `{throws} throw`)
		assert(points[1].throws and near(points[1].angle, 0)) -- the top
		assert(not points[5].throws) -- the bottom
	end,

	["every throw leaves the wall and goes up, and the top's goes straight up the middle"] = function()
		-- a wall facing +Z, its up +Y
		for _, p in WallStickLook.rimPoints(8) do
			if p.throws then
				local x, y, z =
					WallStickLook.throwWay(0, 0, 1, 0, 1, 0, p.angle, LOOK.UpTilt, LOOK.OutTilt)
				assert(near(x * x + y * y + z * z, 1, 1e-6))
				assert(z > 0.7, "it leaves the wall")
				assert(y > 0, "it goes up")
			end
		end
		local x, y = WallStickLook.throwWay(0, 0, 1, 0, 1, 0, 0, LOOK.UpTilt, LOOK.OutTilt)
		assert(near(x, 0))
		-- 24 degrees above the normal and then some, from the up tilt alone; the top adds its outward lean upward
		assert(math.deg(math.asin(y)) > 24)
	end,

	["the side points lean away from the crater's middle"] = function()
		local right = math.pi / 2
		local x1 = WallStickLook.throwWay(0, 0, 1, 0, 1, 0, right, LOOK.UpTilt, LOOK.OutTilt)
		local x2 = WallStickLook.throwWay(0, 0, 1, 0, 1, 0, -right, LOOK.UpTilt, LOOK.OutTilt)
		assert(x1 * x2 < 0, "the two sides lean opposite ways")
	end,

	["a camera a stud from a flight line is caught; one far off is not"] = function()
		assert(WallStickLook.passesNear(0, 0, 0, 0, 0, 1, 6, 1, 0, 3, LOOK.CameraClear))
		assert(not WallStickLook.passesNear(0, 0, 0, 0, 0, 1, 6, 10, 0, 3, LOOK.CameraClear))
		-- behind the start, past the clear distance: not caught
		assert(not WallStickLook.passesNear(0, 0, 0, 0, 0, 1, 6, 0, 0, -4, LOOK.CameraClear))
	end,

	["a pale wall's pieces are its own colour darkened"] = function()
		local lip, flake =
			WallStickLook.colours(138 / 255, 157 / 255, 181 / 255, false, false, LOOK)
		assert(near(lip[1], 138 / 255 * LOOK.LipDark))
		assert(near(flake[3], 181 / 255 * LOOK.FlakeDark))
	end,

	["a wall at 0.25 brightness gets the lighter broken stone"] = function()
		local lip, flake = WallStickLook.colours(0.25, 0.25, 0.25, false, false, LOOK)
		assert(near(lip[1], LOOK.LightStoneRGB[1] / 255))
		assert(near(flake[2], LOOK.LightFlakeRGB[2] / 255))
	end,

	["a white textured wall with no painted colour counts as rock"] = function()
		local _, _, wall = WallStickLook.colours(1, 1, 1, true, false, LOOK)
		assert(near(wall[1], LOOK.RockRGB[1] / 255))
		-- painted, or not textured: its own white
		local _, _, own = WallStickLook.colours(1, 1, 1, false, false, LOOK)
		assert(near(own[1], 1))
	end,

	["8 slabs at 0.6 quality deal 5; full quality and size deal 8"] = function()
		assert(WallStickLook.total(8, 1, 0.6) == 5)
		assert(WallStickLook.total(8, 1, 1) == 8)
		assert(WallStickLook.total(8, 0.75, 1) == 6)
		assert(WallStickLook.total(8, 0 / 0, 1) == 0)
	end,

	["8 slabs dealt over five points give the first three 2 and the sides 1"] = function()
		local dealt = WallStickLook.deal(8, { 1, 2, 3, 4, 5 })
		assert(dealt[1] == 2 and dealt[2] == 2 and dealt[3] == 2)
		assert(dealt[4] == 1 and dealt[5] == 1)
		assert(next(WallStickLook.deal(3, {})) == nil)
	end,

	["the show rule: full show keeps a value, 0.8 shows less"] = function()
		assert(near(WallStickLook.show(0.45, 1), 0.45))
		assert(near(WallStickLook.show(0.45, 0.8), 0.56))
	end,

	["the clip's middle stretches to fill the hold"] = function()
		local snap, holdEnd = LOOK.ClipSnap, LOOK.ClipHoldEnd
		-- today's 0.4 s hold plays the clip at its own speed
		assert(near(WallStickLook.holdSpeed(0.4, snap, holdEnd), 1))
		-- a 0.6 s hold slows the middle so 0.3 s of clip fills 0.5 s
		assert(near(WallStickLook.holdSpeed(0.6, snap, holdEnd), 0.6))
		-- a hold no longer than the snap leaves it alone
		assert(WallStickLook.holdSpeed(0.05, snap, holdEnd) == 1)
	end,
}
