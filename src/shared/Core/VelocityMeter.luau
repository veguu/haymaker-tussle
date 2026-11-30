--!strict
-- VelocityMeter - the 0 to 100 meter that sets how fast a fighter can run, as plain maths with no Roblox
-- instances. (Owner, 2026-11-29, third version: hold Shift to fill it, and it drains when Shift is let go,
-- "but the drain should only be there after 50 speed".)
--
-- HOLD Shift: the meter fills. LET GO: it drains, but only the part that sets more than DrainAboveSpeed
-- (50 studs/s). At or below that it stays exactly where it was left, so a comfortable running speed is
-- kept without holding anything, and only the fast end has to be held.
--
-- The meter is NOT speed. It sets the top running speed a fighter can build toward (MinSpeed at 0, MaxSpeed
-- at Max); Momentum still has to accelerate them there, and a falling meter eases the extra speed off as
-- a coast.

local VelocityMeter = {}

export type Settings = {
	Max: number,
	MinSpeed: number,
	MaxSpeed: number,
	Start: number,
	FillPerSecond: number,
	DrainPerSecond: number,
	DrainAboveSpeed: number,
}

local function valid(value: number): number
	return if value == value then value else 0
end

--- The meter a new body starts with.
function VelocityMeter.start(cfg: Settings): number
	return math.clamp(valid(cfg.Start), 0, cfg.Max)
end

--- The top running speed this meter allows, studs/s.
function VelocityMeter.topSpeed(cfg: Settings, value: number): number
	local share = math.clamp(valid(value) / cfg.Max, 0, 1)
	return cfg.MinSpeed + (cfg.MaxSpeed - cfg.MinSpeed) * share
end

--- The meter that sets this top speed.
function VelocityMeter.forSpeed(cfg: Settings, speed: number): number
	local span = cfg.MaxSpeed - cfg.MinSpeed
	if span <= 0 then
		return cfg.Max
	end
	return math.clamp((valid(speed) - cfg.MinSpeed) / span, 0, 1) * cfg.Max
end

--- The meter itself, held to 0..Max.
function VelocityMeter.meter(cfg: Settings, value: number): number
	return math.clamp(valid(value), 0, cfg.Max)
end

--- One step of `dt` seconds. Held: it fills. Let go: it drains, never below the meter that sets
--- DrainAboveSpeed; a meter already at or below that is left alone.
function VelocityMeter.step(cfg: Settings, value: number, held: boolean, dt: number): number
	local now = VelocityMeter.meter(cfg, value)
	local time = math.max(valid(dt), 0)
	if held then
		return math.min(now + cfg.FillPerSecond * time, cfg.Max)
	end
	local floor = VelocityMeter.forSpeed(cfg, cfg.DrainAboveSpeed)
	if now <= floor then
		return now
	end
	return math.max(now - cfg.DrainPerSecond * time, floor)
end

return VelocityMeter
