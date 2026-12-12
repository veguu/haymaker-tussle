--!strict
-- KoPredict - will this hit carry the fighter off the arena? (design/kill_mark_plan.md, "When crit_hit plays": the
-- owner, 2026-12-11, "Predict at the hit".) The server asks it on every launch of a standing fighter, and when the
-- answer is yes everyone hears the KO hit (crit_hit) on the frame of the hit, like Smash's KO zoom.
--
-- A prediction, not a verdict: the victim can still steer against the launch (Momentum's KnockbackResist) or be hit
-- again, and a wall or obstacle can stop them. So a crit can come with no knockout, and a drift-out after a weak hit
-- can be a knockout with no crit. The owner chose this over waiting for the crossing. The knockout itself is still
-- decided by Round.credit when the batch settles.
--
-- The model, from Core/Momentum: a launch of v studs/s fades by `groundDecay` studs/s every second on the floor and by
-- `airDecay` in the air. A launch with lift spends 2 x lift / gravity in the air first. The distance it travels with
-- no input is compared with the oval's edge along the launch (BotMind.runway), plus a margin.
--
-- Pure: no Roblox instances.

local BotMind: any
if script then
	BotMind = require((script :: any).Parent.BotMind)
else
	BotMind = (require :: any)("./BotMind") -- the Lune test runner
end

export type Arena = { cx: number, cz: number, semiX: number, semiZ: number }

local KoPredict = {}

export type Physics = {
	groundDecay: number, -- studs/s lost per second sliding on the floor (Movement.KnockbackDecay)
	airDecay: number, -- studs/s lost per second in the air (Movement.KnockbackAirDecay)
	gravity: number, -- studs/s^2 (workspace.Gravity)
	maxSpeed: number?, -- the most knock a body carries (Movement.KnockbackMaxSpeed)
}

--- How far a launch of `speed` studs/s with `lift` studs/s of upward speed carries a body that does nothing.
function KoPredict.travel(phys: Physics, speed: number, lift: number): number
	local v = math.max(speed, 0)
	if phys.maxSpeed then
		v = math.min(v, phys.maxSpeed)
	end
	if v <= 0 then
		return 0
	end
	local airTime = if lift > 0 and phys.gravity > 0 then 2 * lift / phys.gravity else 0
	local landing = v - phys.airDecay * airTime
	if landing <= 0 then
		return v * v / (2 * phys.airDecay) -- it stops before it lands
	end
	local inAir = v * airTime - 0.5 * phys.airDecay * airTime * airTime
	return inAir + landing * landing / (2 * phys.groundDecay)
end

--- Will a body at (x, z) launched along (vx, vz) with `lift` leave the oval? `margin` studs past the edge are needed,
--- so a launch that only just reaches the rim doesn't call a knockout.
function KoPredict.carriesOut(
	phys: Physics,
	arena: Arena,
	x: number,
	z: number,
	vx: number,
	vz: number,
	lift: number,
	margin: number
): boolean
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed <= 0 then
		return false
	end
	local runway = BotMind.runway(arena, x, z, vx, vz)
	return KoPredict.travel(phys, speed, lift) >= runway + margin
end

--- One call per victim per `gap` seconds: a combo of launches each predicted out plays one crit, not a drumroll.
function KoPredict.shouldCall(lastAt: number?, now: number, gap: number): boolean
	return lastAt == nil or now - lastAt >= gap
end

return KoPredict
