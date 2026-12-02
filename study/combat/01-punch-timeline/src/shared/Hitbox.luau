--!strict
-- Hitbox - the punch's box in the puncher's own frame, and the body history the server sweeps it through.
-- No Instances: CFrame and Vector3 values only, so Lune (with @lune/roblox values) runs the same code.

local Hitbox = {}

type Vec = { x: number, y: number, z: number }
export type Settings = {
	HitboxSize: Vec,
	HitboxOffset: Vec,
	TargetRadius: number,
	[string]: any,
}

--- Is `targetPos` inside the puncher's box (grown by the target's radius)?
function Hitbox.contains(cfg: Settings, rootCF: CFrame, targetPos: Vector3): boolean
	local p = rootCF:PointToObjectSpace(targetPos)
	local o, size, r = cfg.HitboxOffset, cfg.HitboxSize, cfg.TargetRadius
	return math.abs(p.X - o.x) <= size.x / 2 + r
		and math.abs(p.Y - o.y) <= size.y / 2 + r
		and math.abs(p.Z - o.z) <= size.z / 2 + r
end

-- A short history of one body's CFrame, sampled by the server every Heartbeat.
export type Sample = { t: number, cf: CFrame }
export type History = { samples: { Sample }, keep: number }

function Hitbox.history(keepSeconds: number): History
	return { samples = {}, keep = keepSeconds }
end

function Hitbox.record(h: History, t: number, cf: CFrame)
	local samples = h.samples
	table.insert(samples, { t = t, cf = cf })
	while #samples > 2 and t - samples[1].t > h.keep do
		table.remove(samples, 1)
	end
end

--- The body's CFrame at time `t`, interpolated between samples, clamped to the oldest and newest.
function Hitbox.at(h: History, t: number): CFrame?
	local samples = h.samples
	local n = #samples
	if n == 0 then
		return nil
	end
	if t <= samples[1].t then
		return samples[1].cf
	end
	if t >= samples[n].t then
		return samples[n].cf
	end
	for i = n, 2, -1 do
		local a, b = samples[i - 1], samples[i]
		if a.t <= t and t <= b.t then
			local alpha = (t - a.t) / math.max(b.t - a.t, 1e-6)
			return a.cf:Lerp(b.cf, alpha)
		end
	end
	return samples[n].cf
end

--- Horizontal speed (studs/s) over the last `window` seconds of the server's own samples. Never the body's
--- reported velocity, which the owning client controls.
function Hitbox.speed(h: History, window: number): (number, number, number)
	local samples = h.samples
	local n = #samples
	if n < 2 then
		return 0, 0, 0
	end
	local newest = samples[n]
	local oldest = newest
	for i = n - 1, 1, -1 do
		oldest = samples[i]
		if newest.t - oldest.t >= window then
			break
		end
	end
	local dt = newest.t - oldest.t
	if dt <= 1e-6 then
		return 0, 0, 0
	end
	local dx = (newest.cf.Position.X - oldest.cf.Position.X) / dt
	local dz = (newest.cf.Position.Z - oldest.cf.Position.Z) / dt
	return math.sqrt(dx * dx + dz * dz), dx, dz
end

--- The moments to check between `from` and `to`, no more than `step` apart, `to` always included.
function Hitbox.sweepTimes(from: number, to: number, step: number): { number }
	local times = {}
	if to < from then
		return times
	end
	local count = math.max(1, math.ceil((to - from) / step - 1e-9))
	for i = 1, count do
		table.insert(times, from + (to - from) * i / count)
	end
	return times
end

return Hitbox
