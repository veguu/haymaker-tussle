--!strict
-- Bloodlust - one meter per attacker AND target, as plain maths with no Roblox instances.
-- (design/combat-rework-prompt.md, section 7. Numbers: Config/CombatConfig.Bloodlust.)
--
-- My hits on fighter A fill MY meter toward A, and nothing else. After DecayDelay seconds without a hit
-- on A, only that meter fades; a fresh hit on A starts the wait again. At Max, G can finish A, but only
-- inside an opening my own strong hit just made.

local Bloodlust = {}

export type Settings = {
	Max: number,
	DecayDelay: number,
	DecayPerSecond: number,
}

export type Meter = { value: number, lastHit: number }

--- What a meter reads at `now`: its value, less what has faded since the wait ran out.
function Bloodlust.value(cfg: Settings, meter: Meter?, now: number): number
	if not meter then
		return 0
	end
	local idle = now - meter.lastHit - cfg.DecayDelay
	if idle <= 0 then
		return math.clamp(meter.value, 0, cfg.Max)
	end
	return math.clamp(meter.value - idle * cfg.DecayPerSecond, 0, cfg.Max)
end

--- A hit worth `amount` at `now`: the meter after it. The wait before fading starts over.
function Bloodlust.gain(cfg: Settings, meter: Meter?, amount: number, now: number): Meter
	local add = if amount == amount and amount > 0 then amount else 0
	return { value = math.min(Bloodlust.value(cfg, meter, now) + add, cfg.Max), lastHit = now }
end

function Bloodlust.ready(cfg: Settings, meter: Meter?, now: number): boolean
	return Bloodlust.value(cfg, meter, now) >= cfg.Max
end

--- What one LAUNCHING punch is worth (Config/CombatConfig.Bloodlust): HeavyGain for an attack skill's swing (`skill`:
--- the uppercut, a kit swing) or a launch of HeavyLaunch or more, LaunchGain for any other launch. A running punch is
--- worth what its launch is worth (balance pass 3, 2026-12-11): it used to count as heavy whatever its speed, so one
--- tap at running speed filled as much as the whole string's last hit, and running in and tapping filled the meter
--- fastest.
function Bloodlust.launchGain(cfg: { [string]: any }, skill: boolean, launch: number): number
	if skill or (launch == launch and launch >= cfg.HeavyLaunch) then
		return cfg.HeavyGain
	end
	return cfg.LaunchGain
end

--- Of several fighters a finisher could take, the one being aimed at: the index of the offset (flat,
--- from the attacker) most nearly along the aim. Nil for an empty list. Someone on top of the attacker
--- counts as dead ahead.
function Bloodlust.aimed(aimX: number, aimZ: number, offsets: { { x: number, z: number } }): number?
	local size = math.sqrt(aimX * aimX + aimZ * aimZ)
	local best: number? = nil
	local bestDot = -math.huge
	for index, offset in offsets do
		local length = math.sqrt(offset.x * offset.x + offset.z * offset.z)
		local dot = if length < 0.01 or size < 0.001
			then 1
			else (offset.x * aimX + offset.z * aimZ) / (length * size)
		if dot > bestDot then
			best, bestDot = index, dot
		end
	end
	return best
end

return Bloodlust
