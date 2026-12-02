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
	Cap: number?,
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
--- Piece 2: min(Base + speed x SpeedScale x share, Cap), times the target's stagger multiplier `mult` (1 if
--- left out), never above MaxSpeed.
function Knockback.strength(cfg: Settings, speed: number, share: number, mult: number?): number
	local raw = cfg.Base + math.max(speed, 0) * cfg.SpeedScale * share
	return math.min(math.min(raw, cfg.Cap or math.huge) * (mult or 1), cfg.MaxSpeed)
end

-- Stagger (piece 2) ----------------------------------------------------------------------------------------------
export type StaggerSettings = {
	PerHit: number,
	Max: number,
	MaxMultiplier: number,
	RecoverDelay: number,
	RecoverPerSecond: number,
	[string]: any,
}
export type Stagger = { value: number, lastHit: number }

function Knockback.newStagger(): Stagger
	return { value = 0, lastHit = -math.huge }
end

--- The knockback multiplier for this meter value.
function Knockback.staggerMultiplier(cfg: StaggerSettings, value: number): number
	if cfg.Max <= 0 then
		return 1
	end
	return 1 + (cfg.MaxMultiplier - 1) * math.clamp(value / cfg.Max, 0, 1)
end

--- A hit taken at `at`: returns the multiplier from the meter BEFORE this hit, then adds PerHit.
function Knockback.staggerHit(cfg: StaggerSettings, s: Stagger, at: number): number
	local mult = Knockback.staggerMultiplier(cfg, s.value)
	s.value = math.min(s.value + cfg.PerHit, cfg.Max)
	s.lastHit = at
	return mult
end

--- Recovery up to `now`, over a step of `dt`: nothing until RecoverDelay after the last hit.
function Knockback.staggerRecover(cfg: StaggerSettings, s: Stagger, now: number, dt: number)
	if s.value <= 0 or now - s.lastHit < cfg.RecoverDelay then
		return
	end
	local into = math.min(dt, now - s.lastHit - cfg.RecoverDelay)
	s.value = math.max(s.value - cfg.RecoverPerSecond * into, 0)
end

-- Bumps (piece 2) ------------------------------------------------------------------------------------------------
export type BumpSettings = {
	Transfer: number,
	Keep: number,
	Rebound: number,
	MinClosing: number,
	[string]: any,
}

--- A slider at (sx, sz) moving (svx, svz) meets a body at (tx, tz) moving (tvx, tvz). Returns nil if they
--- aren't closing faster than MinClosing, else the slider's new flat velocity and the push for the other body.
function Knockback.bump(
	cfg: BumpSettings,
	sx: number,
	sz: number,
	svx: number,
	svz: number,
	tx: number,
	tz: number,
	tvx: number,
	tvz: number
): (number?, number?, number?, number?)
	local dx, dz = tx - sx, tz - sz
	local len = math.sqrt(dx * dx + dz * dz)
	if len < 1e-3 then
		return nil
	end
	local nx, nz = dx / len, dz / len
	local closing = (svx - tvx) * nx + (svz - tvz) * nz
	if closing < cfg.MinClosing then
		return nil
	end
	local vn = svx * nx + svz * nz
	local sideX, sideZ = svx - nx * vn, svz - nz * vn
	local keep = cfg.Keep - cfg.Rebound
	return sideX + nx * vn * keep,
		sideZ + nz * vn * keep,
		nx * vn * cfg.Transfer,
		nz * vn * cfg.Transfer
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

--- Piece 2: the share of the slide steering allowed at `speed` in a slide launched at `launch`: SteerMin at the
--- start, rising to 1 as the slide fades (the owner: "start minimal and become more free as the knockback fades").
function Knockback.steerShare(
	speed: number,
	launch: number,
	minShare: number,
	power: number
): number
	if launch <= 1e-3 then
		return 1
	end
	local faded = 1 - math.clamp(speed / launch, 0, 1)
	return minShare + (1 - minShare) * faded ^ power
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
