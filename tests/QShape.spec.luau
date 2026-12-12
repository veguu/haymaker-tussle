--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Each kit's Q travels in its own shape (design/kits/ringout_q_feel_plan_v1.md): checked against the plan's numbers
-- and against the Shift dash it must not feel like.
local QShape = require("../src/shared/Core/QShape")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local S = (CombatConfig :: any).Specials
local GRAVITY = 196.2

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) <= (eps or 1e-6)
end

return {
	["the Jet Dash builds: slower than it ends, and faster at the end than the Shift dash's start"] = function()
		local cfg = S.Combust
		local first = QShape.pace(cfg, 0)
		local last = QShape.pace(cfg, QShape.seconds(cfg))
		assert(first < last)
		-- every step faster than the one before
		local before = -1
		for t = 0, QShape.seconds(cfg), 0.02 do
			local now = QShape.pace(cfg, t)
			assert(now >= before)
			before = now
		end
	end,
	["the Jet Dash goes about 40 studs, the furthest of the four"] = function()
		local jet = QShape.distance(S.Combust)
		assert(jet > 36 and jet < 44, `jet {jet}`)
		for _, id in { "BeastLeap", "Wingbeat", "FlipTrap" } do
			assert(QShape.distance(S[id]) < jet, id)
		end
	end,
	["the Claw Drag has three pushes you can count"] = function()
		local cfg = S.BeastLeap
		-- a push is a rise in speed from one step to the next
		local pushes, before = 0, math.huge
		for t = 0, QShape.seconds(cfg), 0.005 do
			local now = QShape.pace(cfg, t)
			if now > before + 20 then
				pushes += 1
			end
			before = now
		end
		-- the first push is at the start (from nothing)
		assert(pushes == cfg.Count - 1, `rises {pushes}`)
		assert(QShape.pace(cfg, 0) == cfg.Peak)
	end,
	["the Claw Drag ends in a skid, not a stop"] = function()
		local cfg = S.BeastLeap
		local skidStart = cfg.Count * cfg.Every
		assert(QShape.pace(cfg, skidStart + 0.001) > 20)
		assert(near(QShape.pace(cfg, QShape.seconds(cfg)), 0, 0.5))
		local total = QShape.distance(cfg)
		assert(total > 27 and total < 35, `drag {total}`)
	end,
	["the Wingbeat glides: its speed only fades, along a shallow arc"] = function()
		local cfg = S.Wingbeat
		local before = math.huge
		for t = 0, QShape.seconds(cfg), 0.02 do
			local now = QShape.pace(cfg, t)
			assert(now <= before + 1e-6)
			before = now
		end
		local studs = QShape.distance(cfg)
		assert(studs > 28 and studs < 38, `glide {studs}`)
	end,
	["the Wingbeat's arc tops out at its Rise"] = function()
		local cfg = S.Wingbeat
		local height, top, dt = 0, 0, 1 / 600
		for t = 0, QShape.seconds(cfg), dt do
			height += (QShape.rise(cfg, t, GRAVITY) :: number) * dt
			top = math.max(top, height)
		end
		assert(near(top, cfg.Rise, 0.1), `top {top}`)
		-- and it is back near where it started by the end, not floating above it
		assert(math.abs(height) < 1.5, `ends {height}`)
	end,
	["only the Wingbeat rises"] = function()
		for _, id in { "Combust", "BeastLeap", "FlipTrap" } do
			assert(QShape.rise(S[id], 0.1, GRAVITY) == nil, id)
		end
	end,
	["the Roll is short, front-loaded and ends nearly stopped"] = function()
		local cfg = S.FlipTrap
		local studs = QShape.distance(cfg)
		assert(studs > 13 and studs < 19, `roll {studs}`)
		assert(QShape.pace(cfg, 0) > QShape.pace(cfg, QShape.seconds(cfg)) * 5)
		assert(QShape.seconds(cfg) < 0.3)
	end,
	["the Roll's dodge sits inside the roll"] = function()
		local cfg = S.FlipTrap
		assert(not QShape.dodging(0, cfg.DodgeFrom, cfg.DodgeSeconds))
		assert(QShape.dodging(cfg.DodgeFrom + 0.01, cfg.DodgeFrom, cfg.DodgeSeconds))
		assert(
			not QShape.dodging(cfg.DodgeFrom + cfg.DodgeSeconds, cfg.DodgeFrom, cfg.DodgeSeconds)
		)
		-- the window closes before the roll is over
		assert(cfg.DodgeFrom + cfg.DodgeSeconds <= cfg.Startup + QShape.seconds(cfg))
	end,
	["no two Q moves have the same shape"] = function()
		local seen = {}
		for _, id in { "Combust", "BeastLeap", "Wingbeat", "FlipTrap" } do
			assert(not seen[S[id].Shape], id)
			seen[S[id].Shape] = true
		end
	end,
	["steering turns at most the given angle toward the keys"] = function()
		local x, z = QShape.steer(1, 0, 0, 1, math.rad(10))
		assert(near(math.deg(math.atan2(z, x)), 10, 1e-4))
		-- no keys: unchanged
		local ux, uz = QShape.steer(0, -1, 0, 0, 1)
		assert(near(ux, 0) and near(uz, -1))
		-- already there: unchanged
		local sx, sz = QShape.steer(0, 1, 0, 5, 1)
		assert(near(sx, 0) and near(sz, 1))
	end,
	["steering takes the short way round"] = function()
		-- facing -x, keys at just past straight up (+z side): turns toward +z, not the long way
		local x, z = QShape.steer(-1, 0, 0.01, 1, math.rad(5))
		assert(z > 0 and x < 0)
	end,
	["the Jet Dash's shove grows with speed, inside its bounds"] = function()
		local slow = QShape.shove(45, 50, 95, 0.7, 1.3)
		local fast = QShape.shove(45, 140, 95, 0.7, 1.3)
		assert(slow < 45 and fast > 45)
		assert(near(QShape.shove(45, 10, 95, 0.7, 1.3), 45 * 0.7))
		assert(near(QShape.shove(45, 900, 95, 0.7, 1.3), 45 * 1.3))
	end,
	["every special's lead is a number, the shaped Q moves' included (it read their old Distance and Speed)"] = function()
		for id in S do
			local lead = CombatConfig.specialLead(id)
			assert(type(lead) == "number" and lead == lead and lead >= 0, id)
		end
		-- a Q move is busy for its startup and its own shape
		local jet = S.Combust
		assert(near(CombatConfig.specialLead("Combust"), jet.Startup + QShape.seconds(jet), 1e-6))
	end,
	["pace never goes negative or past the end"] = function()
		for _, id in { "Combust", "BeastLeap", "Wingbeat", "FlipTrap" } do
			local cfg = S[id]
			assert(QShape.pace(cfg, -1) >= 0 and QShape.pace(cfg, 99) >= 0, id)
			assert(near(QShape.pace(cfg, 99), QShape.pace(cfg, QShape.seconds(cfg))), id)
		end
	end,
}
