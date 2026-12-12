--!strict
-- KitThrow - the ring-out rework's rules for the kits' skills (design/kits/ringout_rework_plan_v1.md), pure Luau.
--
-- The owner, 2026-12-06: every kit's T is a mobility move ("Keys may aim them", travelling "forwards" along the
-- ground, not up) and its R an attack that sends people off the map. Three rules come out of that:
-- * aim: which flat way a mobility move travels (the movement keys, else the facing, or straight back for a flip);
-- * away: a throw goes away from whoever threw it, not out from a blast's middle, so a fighter caught on the near
--   side of a blast is not thrown back over the thrower;
-- * carry: how far a throw takes a fighter who does nothing (its flight, then its slide), the measure the skills'
--   bands are held to in tests/KitThrow.spec.luau and tests/Balance.spec.luau. An estimate: steering, air recovery
--   and bumps change it in a real fight.

local KitThrow = {}

local function unit(x: number, z: number): (number, number, boolean)
	local length = math.sqrt(x * x + z * z)
	if length < 1e-4 then
		return 0, 0, false
	end
	return x / length, z / length, true
end

--- The flat way a mobility move travels: the movement keys when any is held; with none, the facing, or straight
--- back from it when `backWithNoKeys` (the Trickster's roll, where a flip used to go). Always a unit vector.
function KitThrow.aim(
	keysX: number,
	keysZ: number,
	faceX: number,
	faceZ: number,
	backWithNoKeys: boolean?
): (number, number)
	local kx, kz, keyed = unit(keysX, keysZ)
	if keyed then
		return kx, kz
	end
	local fx, fz, faced = unit(faceX, faceZ)
	if not faced then
		fx, fz = 0, -1
	end
	if backWithNoKeys then
		return -fx, -fz
	end
	return fx, fz
end

--- The flat way to throw a fighter at (toX, toZ) away from a thrower at (fromX, fromZ). On top of the thrower (or
--- with no thrower), the fallback way. Always a unit vector.
function KitThrow.away(
	fromX: number,
	fromZ: number,
	toX: number,
	toZ: number,
	fallbackX: number,
	fallbackZ: number
): (number, number)
	local x, z, ok = unit(toX - fromX, toZ - fromZ)
	if ok then
		return x, z
	end
	local fx, fz, fine = unit(fallbackX, fallbackZ)
	if fine then
		return fx, fz
	end
	return 0, -1
end

--- How far a throw of `out` studs/s outward and `up` studs/s upward carries a fighter who does nothing: its flight
--- (under `gravity`, the outward speed fading by `airDecay` each second) and then its slide (fading by
--- `groundDecay` each second). Studs.
function KitThrow.carry(
	out: number,
	up: number,
	gravity: number,
	airDecay: number,
	groundDecay: number
): number
	out = math.max(out, 0)
	up = math.max(up, 0)
	local air = if gravity > 0 then 2 * up / gravity else 0
	-- in the air the outward speed fades, but never below nothing
	local fadesAt = if airDecay > 0 then out / airDecay else math.huge
	local flying = math.min(air, fadesAt)
	local flown = out * flying - airDecay * flying * flying / 2
	local landing = math.max(out - airDecay * flying, 0)
	local slid = if groundDecay > 0 then landing * landing / (2 * groundDecay) else 0
	return flown + slid
end

return KitThrow
