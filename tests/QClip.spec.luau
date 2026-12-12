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
	-- THE WINGBEAT (design/kits/plans_v2/wingbeat_plan.md section 6.2): its flight clip has no `free`; the rule ends it.
	["a knocked run on a clip with no free stops"] = function()
		assert(QClip.onRunEnd(BlenderMoves.DrgT :: any, "knocked", 0.3) == "stop")
		assert(QClip.onRunEnd(BlenderMoves.DrgT :: any, "blocked", 0.3) == "keep")
	end,
	["the latch: only a real flight sets it, and only from the set-off"] = function()
		local s = QClip.newWing()
		QClip.latch(s, 3, 80, 0, true) -- before frame 6 (a Shift dash's exit speed)
		assert(not s.flown)
		QClip.latch(s, 6, 50, 0, true) -- a run
		assert(not s.flown)
		QClip.latch(s, 7, 88, -10, false)
		assert(s.flown and s.airSeen and not s.touched)
		QClip.latch(s, 46, 25, -2, true)
		assert(s.touched)
	end,
	["a standing press plays on: the floor alone is no landing"] = function()
		local clip: any = BlenderMoves.DrgT
		local s = QClip.newWing()
		QClip.latch(s, 2, 0, 0, true)
		local input =
			{ knocked = false, grounded = true, blocking = false, flat = 0, rise = 0, t = 0 }
		assert(QClip.wing(clip, 2, s, input) == "play")
	end,
	["a floor wingbeat lands through the Land piece out of the flare"] = function()
		local clip: any = BlenderMoves.DrgT
		local s = QClip.newWing()
		QClip.latch(s, 8, 88, -5, false)
		QClip.latch(s, 46, 26, 4, true) -- the flip
		local what, piece = QClip.wing(
			clip,
			46,
			s,
			{ knocked = false, grounded = true, blocking = false, flat = 26, rise = -4, t = 4.2 }
		)
		assert(what == "land" and piece == "Land", `{what} {piece}`)
	end,
	["a slow touchdown lands on both feet, from anywhere"] = function()
		local clip: any = BlenderMoves.DrgT
		local s = QClip.newWing()
		s.flown, s.touched = true, true
		local input =
			{ knocked = false, grounded = true, blocking = false, flat = 10, rise = -3, t = 1 }
		local what, piece = QClip.wing(clip, 70, s, input)
		assert(what == "land" and piece == "Stop")
		input.flat = 30
		what, piece = QClip.wing(clip, 70, s, input)
		assert(what == "land" and piece == "LandFall")
	end,
	["a wall stops the flight before frame 40, and only then"] = function()
		local clip: any = BlenderMoves.DrgT
		local s = QClip.newWing()
		s.flown = true
		s.ended = "blocked"
		local input =
			{ knocked = false, grounded = false, blocking = false, flat = 2, rise = 5, t = nil }
		local what, to = QClip.wing(clip, 20, s, input)
		assert(what == "wall" and to == "DrgTWall", what)
		-- on another screen: slow twice inside frames 8 to 30
		local other = QClip.newWing()
		QClip.latch(other, 8, 85, -5, false)
		QClip.latch(other, 18, 3, -2, false)
		QClip.latch(other, 19, 2, -2, false)
		assert(QClip.wing(clip, 19, other, input) == "wall")
		-- the flight's own slowing after frame 30 is no wall
		local late = QClip.newWing()
		late.flown = true
		QClip.latch(late, 38, 25, 5, false)
		QClip.latch(late, 39, 24, 6, false)
		assert(QClip.wing(clip, 39, late, input) == "play")
	end,
	["the fall loop wraps in the air, keeping the overshoot"] = function()
		local clip: any = BlenderMoves.DrgT
		local s = QClip.newWing()
		s.flown = true
		local input =
			{ knocked = false, grounded = false, blocking = false, flat = 10, rise = -40, t = nil }
		local what, to = QClip.wing(clip, 97, s, input)
		assert(what == "wrap" and math.abs(to - 57) < 1e-6, `{what} {to}`)
	end,
	["a landing splits at its frame 8 by the speed"] = function()
		local piece: any = BlenderMoves.DrgTLand
		local function at(flat: number): (string, any)
			local s = QClip.newWing()
			QClip.newPiece(s)
			s.stood = true
			return QClip.wing(
				piece,
				8.2,
				s,
				{ knocked = false, grounded = true, blocking = false, flat = flat, rise = 0, t = 0 }
			)
		end
		assert(at(30) == "play")
		local what, to = at(20)
		assert(what == "coast" and to == "DrgTLandCoast")
		assert(at(5) == "release")
	end,
	["a landing piece ends on a jump or a block, never before it has stood"] = function()
		local piece: any = BlenderMoves.DrgTStop
		local s = QClip.newWing()
		QClip.newPiece(s)
		local input =
			{ knocked = false, grounded = false, blocking = true, flat = 0, rise = 30, t = 2 }
		assert(QClip.wing(piece, 1, s, input) == "play") -- still reaching for the floor
		s.stood = true
		assert(QClip.wing(piece, 20, s, input) == "leave")
		input.rise = 0
		input.grounded = true
		assert(QClip.wing(piece, 20, s, input) == "block")
	end,
	["a settle taken over by a key hands the body back"] = function()
		local piece: any = BlenderMoves.DrgTStop
		local s = QClip.newWing()
		QClip.newPiece(s)
		for i, flat in { 5, 6, 7, 8 } do
			QClip.latch(s, 12 + i, flat, 0, true, true)
		end
		local what = QClip.wing(
			piece,
			16,
			s,
			{ knocked = false, grounded = true, blocking = false, flat = 8, rise = 0, t = 0 }
		)
		assert(what == "release", what)
	end,
	["the touchdown time: the flight's pull and its cut, then full gravity"] = function()
		-- a floor wingbeat on the flip frame: 0.78 up, falling 20 a second, the flight over
		local t = QClip.touchdown(0.78, 20, false, true) :: number
		assert(t > 1.5 and t < 3, `{t}`)
		-- one frame before, still flying: the cut to a fifth makes the rest slower
		local before = QClip.touchdown(1.12, 19.3, true, false) :: number
		assert(before > 4 and before < 7, `{before}`)
		assert(QClip.touchdown(nil, 10, true, false) == nil)
		assert(QClip.landSpeed(4) == 1 and QClip.landSpeed(1) == 1.4 and QClip.landSpeed(20) == 0.7)
	end,
	["the Wingbeat's markers sit on its run's shape"] = function()
		local clip: any = BlenderMoves.DrgT
		local cfg = S.Wingbeat
		assert(math.abs(clip.strike - cfg.Startup) <= 1 / 60, "it sets off when the startup ends")
		local ends = QClip.travelEnd(clip.strike, QShape.seconds(cfg))
		assert(
			clip.land * 60 > clip.strike * 60 and clip.land * 60 < ends,
			"its landing opens during the flight"
		)
		assert(
			clip.stopBefore * 60 < ends and clip.loopStart * 60 >= ends,
			"the wall before the end, the loop after"
		)
		assert(clip.loopEnd < clip.seconds, "the loop sits inside the clip")
		for _, name in
			{ "DrgTRun", "DrgTWall", "DrgTLand", "DrgTLandFall", "DrgTLandCoast", "DrgTStop" }
		do
			assert((BlenderMoves :: any)[name], `{name} is not in BlenderMoves`)
		end
		for _, name in { "DrgTLand", "DrgTLandFall", "DrgTLandCoast", "DrgTStop" } do
			local piece = (BlenderMoves :: any)[name]
			assert(piece.landing and piece.contact and piece.free and piece.ownUntil, name)
		end
	end,
	-- THE CLAW DRAG (claw_drag_plan.md sections 8 and 12; Core/QClip.claw)
	["the Claw Drag's run ended by a wall swaps in its stop, never a jump"] = function()
		local run: any = BlenderMoves.BstT
		for _, reason in { "blocked", "short", "contact", "landed" } do
			local what, fade = QClip.onRunEnd(run, reason, 20 / 60)
			assert(what == "swap" and fade == QClip.Claw.WallFade, reason)
		end
		assert(QClip.onRunEnd(run, "blocked", 39 / 60) == "keep", "past free it plays on")
		assert(QClip.onRunEnd(run, "arrived", 39 / 60) == "keep", "arrived on time")
		assert(QClip.onRunEnd(run, "arrived", 30 / 60) == "swap", "arrived early")
		assert(QClip.onRunEnd(run, "knocked", 20 / 60) == "stop")
	end,
	["the Claw Drag's run swaps to the carry when it meets a fighter before its arrival"] = function()
		local run: any = BlenderMoves.BstT
		local s = QClip.newClaw()
		local what, name, at = QClip.claw(run, 14, s, { ahead = 4, flat = 80, dt = 1 / 60 })
		assert(what == "swap" and name == run.drag and at == 0)
		assert(
			QClip.claw(run, 14, s, { ahead = 8, flat = 80, dt = 1 / 60 }) == "play",
			"too far ahead"
		)
		assert(QClip.claw(run, 40, s, { ahead = 4, flat = 5, dt = 1 / 60 }) == "play", "past free")
	end,
	["another screen's Claw Drag seen standing before its arrival shows the stop"] = function()
		local run: any = BlenderMoves.BstT
		local s = QClip.newClaw()
		assert(QClip.claw(run, 20, s, { flat = 2, dt = 1 / 60, remote = true }) == "swap")
		assert(
			QClip.claw(run, 20, s, { flat = 2, dt = 1 / 60 }) == "play",
			"its own screen hears the run end"
		)
		assert(
			QClip.claw(run, 8, s, { flat = 2, dt = 1 / 60, remote = true }) == "play",
			"still setting off"
		)
	end,
	["the close press hands over to the carry's slam"] = function()
		local close: any = BlenderMoves.BstTClose
		local s = QClip.newClaw()
		local what, name, at =
			QClip.claw(close, close.seconds * 60, s, { ahead = 2, flat = 0, dt = 1 / 60 })
		assert(what == "swap" and name == close.drag and at == close.dragAt * 60)
	end,
	["the carry waits on still ground, then gives up into the stop"] = function()
		local drag: any = BlenderMoves.BstTDrag
		local s = QClip.newClaw()
		local wrapped = 0
		for _ = 1, 20 do
			local what, value =
				QClip.claw(drag, drag.waitEnd * 60 - 0.5, s, { ahead = 3, flat = 0, dt = 0.1 })
			if what == "wrap" then
				assert(value == drag.waitStart * 60)
				wrapped += 1
			else
				assert(what == "swap" and value == drag.stop, what)
				break
			end
		end
		assert(
			wrapped >= 1 and wrapped * (drag.waitEnd - drag.waitStart) <= QClip.Claw.WaitMax + 0.11
		)
	end,
	["the carry plays by the distance carried and loops"] = function()
		local drag: any = BlenderMoves.BstTDrag
		local s = QClip.newClaw()
		local what, rate = QClip.claw(drag, 20, s, { ahead = 3, flat = 45, dt = 1 / 60 })
		assert(what == "rate" and math.abs(rate - 45 * 2 / 60) < 1e-6)
		local w, to =
			QClip.claw(drag, drag.loopEnd * 60 - 2, s, { ahead = 3, flat = 45, dt = 1 / 60 })
		assert(w == "wrap" and math.abs(to - (drag.loopEnd * 60 - 2 - 16)) < 1e-6)
	end,
	["a carried fighter thrown off ends the carry in the heave, and the heave goes back into the run's skid"] = function()
		local drag: any = BlenderMoves.BstTDrag
		local s = QClip.newClaw()
		local what, name = QClip.claw(drag, 30, s, { ahead = nil, flat = 40, dt = 1 / 60 })
		assert(what == "swap" and name == drag.heave)
		local heave: any = BlenderMoves.BstTHeave
		local w, back, at = QClip.claw(heave, 10, s, { flat = 20, dt = 1 / 60 })
		assert(w == "swap" and back == "BstT" and at == 29)
		assert(QClip.claw(heave, 6, s, { flat = 20, dt = 1 / 60 }) == "play")
	end,
	["a carry that stands in the drive with nobody thrown ends in the stop"] = function()
		local drag: any = BlenderMoves.BstTDrag
		local s = QClip.newClaw()
		local what, name
		for _ = 1, 30 do
			what, name = QClip.claw(drag, 30, s, { ahead = 3, flat = 1, dt = 1 / 60 })
			if what == "swap" then
				break
			end
		end
		assert(what == "swap" and name == drag.stop)
	end,
	["the Claw Drag's clips match the plan's markers"] = function()
		local run: any = BlenderMoves.BstT
		assert(math.abs(run.strike * 60 - 6) <= 1, "strike")
		assert(run.free * 60 > 35.9 and run.free < run.arriveAt, "free")
		-- an uncut run arrives by its distance (30.66 studs) at 40.3, before its clock's cap (claw_drag_plan.md 2.2)
		assert(math.abs(run.arriveAt * 60 - 40.3) <= 1, "arrive")
		assert(
			run.arriveAt * 60 < QClip.travelEnd(run.strike, QShape.seconds(S.BeastLeap)),
			"inside the run's cap"
		)
		assert(run.seconds * 60 >= 74, "length")
		assert(run.limb == "Left Arm", "the left claw bites first")
		local drag: any = BlenderMoves.BstTDrag
		assert(math.abs((drag.loopEnd - drag.loopStart) * 60 - 16) < 1e-6, "the loop is 16 frames")
		assert(math.abs((drag.waitEnd - drag.waitStart) * 60 - 6) < 1e-6, "the wait is 6 frames")
		for _, name in { "BstTStop", "BstTClose", "BstTDrag", "BstTHeave" } do
			assert((BlenderMoves :: any)[name], `{name} is not in BlenderMoves`)
		end
	end,
}
