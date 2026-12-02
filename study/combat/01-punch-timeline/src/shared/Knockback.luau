--!strict
-- Knockback - PLACEHOLDER launch maths for the study (piece 2 tunes the real one). Plain numbers in and out.
--
--   hit:   speed = Base + attacker's horizontal speed x SpeedScale
--   trade: speed = Base + the OTHER fighter's horizontal speed x SpeedScale x TradeSpeedShare (0.5)
--
-- The push is along the flat line from the puncher to the one pushed, plus a fixed Up, capped at MaxSpeed.

local Knockback = {}

export type Settings = {
	Base: number,
	SpeedScale: number,
	Up: number,
	MaxSpeed: number,
	[string]: any,
}

-- A flat unit direction from (fx, fz) to (tx, tz); the fallback (a facing) when they coincide.
local function flatDir(
	fx: number,
	fz: number,
	tx: number,
	tz: number,
	ax: number,
	az: number
): (number, number)
	local dx, dz = tx - fx, tz - fz
	local len = math.sqrt(dx * dx + dz * dz)
	if len < 0.05 then
		local alen = math.sqrt(ax * ax + az * az)
		if alen < 1e-6 then
			return 0, -1
		end
		return ax / alen, az / alen
	end
	return dx / len, dz / len
end

--- The launch speed for a punch from a fighter moving at `speed` (studs/s), with `share` of the scaling.
function Knockback.strength(cfg: Settings, speed: number, share: number): number
	return math.min(cfg.Base + math.max(speed, 0) * cfg.SpeedScale * share, cfg.MaxSpeed)
end

--- The velocity (x, y, z) for the fighter at (tx, tz), pushed by the one at (fx, fz). `fallbackX/Z` is the
--- puncher's facing, used when the two are on top of each other.
function Knockback.velocity(
	cfg: Settings,
	fx: number,
	fz: number,
	tx: number,
	tz: number,
	fallbackX: number,
	fallbackZ: number,
	strength: number
): (number, number, number)
	local dx, dz = flatDir(fx, fz, tx, tz, fallbackX, fallbackZ)
	return dx * strength, cfg.Up, dz * strength
end

--- Steering while sliding: the change in flat velocity (dvx, dvz) for one step of `dt` seconds. Only the part of
--- the move input (ix, iz; length up to 1) SIDEWAYS to the slide counts, at up to `accel` studs/s^2, so it bends
--- the path but can't speed the slide up or brake it. No input, or no slide, gives nothing.
function Knockback.steer(
	vx: number,
	vz: number,
	ix: number,
	iz: number,
	accel: number,
	dt: number
): (number, number)
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed < 1e-3 then
		return 0, 0
	end
	local ux, uz = vx / speed, vz / speed
	local along = ix * ux + iz * uz
	local px, pz = ix - along * ux, iz - along * uz
	local plen = math.sqrt(px * px + pz * pz)
	if plen > 1 then
		px, pz = px / plen, pz / plen
	end
	return px * accel * dt, pz * accel * dt
end

--- Which way D should steer so it matches the SCREEN: +1 if the slide's own right points to the camera's right,
--- -1 if it points to the camera's left (sliding back toward the camera, the usual case after a hit: the owner
--- found A and D "swapped" without this). Sliding almost straight across the screen, left and right are
--- ambiguous, so it falls back to +1 (D = the slide's own right). Worked out once per slide.
function Knockback.screenSign(vx: number, vz: number, camRightX: number, camRightZ: number): number
	local speed = math.sqrt(vx * vx + vz * vz)
	local clen = math.sqrt(camRightX * camRightX + camRightZ * camRightZ)
	if speed < 1e-3 or clen < 1e-3 then
		return 1
	end
	local rx, rz = -vz / speed, vx / speed -- the slide's own right
	local d = (rx * camRightX + rz * camRightZ) / clen
	if math.abs(d) < 0.2 then
		return 1
	end
	return if d > 0 then 1 else -1
end

--- Steering relative to the SLIDE (the owner, 2026-11-23: A/D steer left/right relative to the slide, whatever way
--- the camera faces). `side` is -1 (A, the slide's left) to +1 (D, its right). The push is always fully sideways,
--- so holding it bends the slide in an arc that tightens as it slows.
function Knockback.steerSide(
	vx: number,
	vz: number,
	side: number,
	accel: number,
	dt: number
): (number, number)
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed < 1e-3 or side == 0 then
		return 0, 0
	end
	local ux, uz = vx / speed, vz / speed
	-- Roblox is Y-up with -Z forward: a body facing (0, -1) has its right at (1, 0), i.e. (-uz, ux).
	local s = math.clamp(side, -1, 1)
	return Knockback.steer(vx, vz, -uz * s, ux * s, accel, dt)
end

return Knockback
