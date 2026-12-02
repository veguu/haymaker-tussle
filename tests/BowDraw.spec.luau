--!strict
-- The Archer's bow on screen: when the held arrow shows, when it leaves, and the flight arrow's path.
local BowDraw = require("../src/shared/Core/BowDraw")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local KitWeapons = require("../src/shared/Config/KitWeapons")

local NOCK, DRAWN = 0.1, 0.2

return {
	["no arrow before the hand reaches the string, or with no clip playing"] = function()
		local phase, share = BowDraw.phase(nil, NOCK, DRAWN)
		assert(phase == "rest" and share == 0)
		assert(BowDraw.phase(0.05, NOCK, DRAWN) == "rest")
		assert(BowDraw.phase(0 / 0, NOCK, DRAWN) == "rest", "NaN is no clip")
	end,

	["the arrow is pulled from the string's rest to full draw, never past either"] = function()
		local bow: any = KitWeapons.Bow
		local phase, half = BowDraw.phase(0.15, NOCK, DRAWN)
		assert(phase == "pull" and math.abs(half - 0.5) < 1e-6)
		local _, start = BowDraw.phase(NOCK, NOCK, DRAWN)
		assert(BowDraw.pull(start, bow.RestString, bow.Draw) == bow.RestString)
		assert(BowDraw.pull(1, bow.RestString, bow.Draw) == bow.Draw)
		assert(BowDraw.pull(7, bow.RestString, bow.Draw) == bow.Draw)
		assert(BowDraw.phase(DRAWN, NOCK, DRAWN) == "loosed")
	end,

	["one shot looses exactly one arrow"] = function()
		local fired = 0
		local before: number? = nil
		for frame = 0, 40 do
			local now = frame / 60 * 0.6
			if BowDraw.crossed(before, now, DRAWN, 0.05) then
				fired += 1
			end
			before = now
		end
		assert(fired == 1, `fired {fired}`)
	end,

	["a swing too fast for the frame rate still looses; a clip met halfway does not"] = function()
		assert(BowDraw.crossed(nil, DRAWN + 0.03, DRAWN, 0.05), "first seen just past the draw")
		assert(not BowDraw.crossed(nil, DRAWN + 0.3, DRAWN, 0.05), "met in its follow-through")
		assert(not BowDraw.crossed(0.25, 0.3, DRAWN, 0.05), "already loosed")
		assert(not BowDraw.crossed(0.05, 0.15, DRAWN, 0.05), "still drawing")
	end,

	["rapid shots: a clip that starts again is a new arrow"] = function()
		assert(BowDraw.crossed(0.3, DRAWN + 0.01, DRAWN, 0.05))
	end,

	["a quick shot ends with the next arrow on the string, until it goes home"] = function()
		assert(not BowDraw.renocked(0.2, 0.3, 0.42), "the hand is still away")
		assert(BowDraw.renocked(0.3, 0.3, 0.42) and BowDraw.renocked(0.41, 0.3, 0.42))
		assert(not BowDraw.renocked(0.42, 0.3, 0.42), "gone home to the guard")
		assert(not BowDraw.renocked(0.5, nil, nil), "a clip with no re-nock")
		assert(not BowDraw.renocked(nil, 0.3, 0.42) and not BowDraw.renocked(0 / 0, 0.3, 0.42))
		for name, times in KitWeapons.Bow.Clips :: any do
			if times.Renock then
				assert(times.Drawn < times.Renock and times.Renock < times.Away, name)
			end
		end
	end,

	["a clip that has played out shows nothing while it fades, but one thrown again does"] = function()
		assert(BowDraw.ended(0.8, 0, 0.817), "finished and reading 0")
		assert(BowDraw.ended(0.8, 0.01, 0.817))
		assert(not BowDraw.ended(0.8, 0.05, 0.817), "thrown again: it has moved on")
		assert(not BowDraw.ended(nil, 0, 0.817), "a fresh start")
		assert(not BowDraw.ended(0.3, 0, 0.817), "restarted from the middle")
	end,

	["every bow clip nocks before it is drawn, and is drawn before its strike"] = function()
		local clips = require("../src/shared/Config/AnimClipsHandArcher") :: any
		for name, times in KitWeapons.Bow.Clips :: any do
			assert(clips[name], `no clip called {name}`)
			assert(times.Nock < times.Drawn and times.Drawn <= clips[name].strike, name)
		end
	end,

	["a Follow shot keeps the body's facing and takes the arrow's pitch; the rest stay level"] = function()
		local x, y, z = BowDraw.followPitch(0, -1, math.sin(math.rad(20)))
		assert(math.abs(x) < 1e-9 and z < 0, "still the way the body faces")
		assert(math.abs(y - math.sin(math.rad(20))) < 1e-9, "the arrow's own pitch")
		assert(math.abs(x * x + y * y + z * z - 1) < 1e-9, "a unit direction")
		local _, steep, flat = BowDraw.followPitch(3, 4, -1)
		assert(steep == -0.95 and flat ~= 0, "never straight down: it still goes forward")
		local _, level = BowDraw.followPitch(1, 0, 0 / 0)
		assert(level == 0, "no pitch: level")
		for name, times in KitWeapons.Bow.Clips :: any do
			if times.Follow then
				assert(
					name == "BowRise" or name == "BowSlam",
					`{name} flies level by the Sniper rule`
				)
			end
		end
	end,

	["the flight arrow moves as the server's arrow does"] = function()
		local cfg: any = CombatConfig.Specials.PowerArrow
		local along, fall = BowDraw.flight(0.1, cfg.Speed, cfg.Drop)
		assert(math.abs(along - cfg.Speed * 0.1) < 1e-6)
		assert(math.abs(fall - 0.5 * cfg.Drop * 0.01) < 1e-6)
		local zero, none = BowDraw.flight(-1, cfg.Speed, cfg.Drop)
		assert(zero == 0 and none == 0)
	end,

	["every kit names pieces for an arm the R6 body has"] = function()
		for kit, entry in KitWeapons.Kits :: any do
			for _, piece in entry.Pieces or {} do
				assert(piece.Arm == "Left Arm" or piece.Arm == "Right Arm", kit)
				assert(type(piece.Model) == "string", kit)
			end
		end
	end,
}
