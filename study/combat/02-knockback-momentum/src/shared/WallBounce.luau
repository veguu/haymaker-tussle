--!strict
-- WallBounce - the bumper-car wall bounce (piece 2), as plain maths plus one raycast helper.
--
-- The owner tried a physics bounce (wall elasticity 0.9): "bouncy is not enough i just rapidly bounce back slightly
-- into the wall repeatedly". Physics only reflected a little, then the running driver pushed the body back in. So the
-- bounce is scripted: when a body moving at least MinImpact into a wall is about to touch it, it is sent off as a
-- SLIDE (a knock, so the driver lets go), keeping its speed along the wall and leaving the wall at
-- max(impact x Restitution, MinRebound). Run by whoever simulates the body: the owning client for a player, the
-- server for the bot.

local WallBounce = {}

export type Settings = {
	Scripted: boolean,
	Restitution: number,
	MinRebound: number,
	MinImpact: number,
	[string]: any,
}

--- Flat velocity (vx, vz) meeting a wall with flat unit normal (nx, nz) pointing out of the wall. Returns the new
--- velocity, or nil when it isn't moving into the wall at least MinImpact.
function WallBounce.reflect(
	cfg: Settings,
	vx: number,
	vz: number,
	nx: number,
	nz: number
): (number?, number?)
	local vn = vx * nx + vz * nz -- negative = into the wall
	if -vn < cfg.MinImpact then
		return nil, nil
	end
	local tx, tz = vx - vn * nx, vz - vn * nz
	local out = math.max(-vn * cfg.Restitution, cfg.MinRebound)
	return tx + nx * out, tz + nz * out
end

--- Looks ahead of `root` along its flat velocity for a part tagged "StudyWall" within this frame's travel plus
--- `reach`. Returns the wall's flat outward normal, or nil.
function WallBounce.ahead(
	root: BasePart,
	vx: number,
	vz: number,
	dt: number,
	reach: number
): (number?, number?)
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed < 1e-3 then
		return nil, nil
	end
	local CollectionService = game:GetService("CollectionService")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = CollectionService:GetTagged("StudyWall")
	local dir = Vector3.new(vx, 0, vz) / speed
	local hit = workspace:Raycast(root.Position, dir * (speed * dt + reach), params)
	if not hit then
		return nil, nil
	end
	local n = Vector3.new(hit.Normal.X, 0, hit.Normal.Z)
	if n.Magnitude < 1e-3 then
		return nil, nil
	end
	n = n.Unit
	return n.X, n.Z
end

return WallBounce
