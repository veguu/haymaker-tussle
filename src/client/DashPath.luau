--!strict
-- DashPath - how far a dash can go before something solid (MoveController's dashes, SpecialController's blinks and
-- runs). The whole path is swept with the body's width before the body moves, and its centre line too (for anything
-- it already overlaps at the start), so even a near-instant dash stops at a thin wall.
--
-- A floor steep enough to walk up is not a wall: the sweep carries on up it. (Both used to sweep dead level, so a ramp
-- counted as a wall and a dash uphill was refused or cut to nothing.)

local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local DashPath = {}

local BODY_RADIUS = 1.4
local WALKABLE = 0.7 -- a surface's upward share: about 45 degrees
local SLOPES = 4 -- slope changes followed at most

--- Solid things only: fighters are looked past.
function DashPath.solidParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged("HT_Combatant")
	params.RespectCanCollide = true
	params.IgnoreWater = true
	return params
end

--- How far along `dir` (flat, unit) from `from` the first wall is, within `reach` studs; nil when the way is clear.
function DashPath.wall(from: Vector3, dir: Vector3, reach: number): number?
	local params = DashPath.solidParams()
	local at, along = from, dir
	local gone = 0 -- flat studs so far
	for _ = 1, SLOPES do
		local left = reach - gone
		local hit = Workspace:Spherecast(at, BODY_RADIUS, along * left, params)
		local line = Workspace:Raycast(at, along * left, params)
		if line and (not hit or line.Distance < hit.Distance) then
			hit = line
		end
		if not hit then
			return nil
		end
		local flat = hit.Distance * Vector3.new(along.X, 0, along.Z).Magnitude
		if hit.Normal.Y < WALKABLE then
			return gone + flat
		end
		-- A slope: on up it, just clear of its surface.
		gone += flat
		at += along * math.max(hit.Distance - 0.1, 0) + hit.Normal * 0.2
		local up = along - hit.Normal * along:Dot(hit.Normal)
		if up.Magnitude < 0.01 or gone >= reach then
			return nil
		end
		along = up.Unit
	end
	return nil
end

return DashPath
