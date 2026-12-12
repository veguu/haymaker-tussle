--!strict
-- LiveLegs - poses every fighter's legs on top of the animations, each frame, only for what this client shows.
--
-- Every leg keeps its foot behind its knee (Core/Legs.bend), whatever clip is playing. While a fighter walks, or throws a
-- basic punch that steps (AnimController's STEPPING), the feet take real steps instead: planted ones stay where they are in
-- the world. Runs in PreSimulation: the animations have set the joints by then and the physics has not used them yet.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Legs = require(ReplicatedStorage.Shared.Core.Legs)

local LiveLegs = {}

local FADE_IN, FADE_OUT = 0.05, 0.15 -- seconds the walking feet take over in, and hand back in
-- ... or take over in after a kick that kept its own legs: its standing foot is pivoted round under him, and turning it
-- straight in 3 frames spun the whole leg (the owner, 2026-12-05, on the Frost's kick: "just snaps back in place")
local FADE_IN_AFTER_KICK = 0.15
-- A planting kick's standing foot counts as lifted once its clip has the foot's LOWEST CORNER this far off the floor
-- (studs). Not the sole's centre: a tilted foot has its centre 0.1 up while a corner still stands, and letting it go
-- then slid it along the floor as the step-in carried the body (the Tempest's roundhouse review, 2026-12-06).
local PLANT_LIFT = 0.15
local CORNERS = {
	Vector3.new(0.5, -1, 0.5),
	Vector3.new(-0.5, -1, 0.5),
	Vector3.new(0.5, -1, -0.5),
	Vector3.new(-0.5, -1, -0.5),
}

-- The height of a leg's lowest corner, in the frame the leg's CFrame is given in.
local function lowest(leg: CFrame): number
	local y = math.huge
	for _, corner in CORNERS do
		y = math.min(y, (leg * corner).Y)
	end
	return y
end
local FAR = 110 -- studs from the camera: past this nobody sees a foot
-- Nor behind the camera or well off the side of the screen (the share of the way it looks), unless right beside it.
local NEAR, ASIDE = 14, 0.3
local CHECK_SECONDS = 0.5 -- how often a known body's joints are looked at again

-- `own`: 1 while a kick has the leg (it keeps the clip's motion), 0 otherwise. `released`: a planting kick's clip has
-- lifted this foot, so from then to the kick's end the clip has it, landing included
type Leg = {
	joint: Motor6D,
	side: number,
	written: CFrame?,
	animated: CFrame,
	own: number,
	kicked: CFrame?,
	released: boolean?,
}
type Body = {
	root: BasePart,
	rootJoint: Motor6D,
	legs: { Leg },
	walker: any?,
	weight: number,
	written: CFrame?, -- the root joint as this module last left it, and the animation's own
	animated: CFrame,
	checkedAt: number,
}
local bodies: { [Model]: Body } = setmetatable({}, { __mode = "k" }) :: any

local function motor(parent: Instance?, name: string): Motor6D?
	local found = parent and parent:FindFirstChild(name)
	return if found and found:IsA("Motor6D") then found else nil
end

local function bodyOf(model: Model): Body?
	local known = bodies[model]
	local now = os.clock()
	if known then
		if now - known.checkedAt < CHECK_SECONDS then
			return known
		elseif known.rootJoint.Parent and known.legs[1].joint.Parent then
			known.checkedAt = now
			return known
		end
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	local torso = model:FindFirstChild("Torso")
	local rootJoint, right, left =
		motor(root, "RootJoint"), motor(torso, "Right Hip"), motor(torso, "Left Hip")
	if not root or not root:IsA("BasePart") or not rootJoint or not right or not left then
		return nil
	end
	local body: Body = {
		root = root,
		rootJoint = rootJoint,
		legs = {
			{ joint = right, side = 1, animated = CFrame.identity, own = 0 },
			{ joint = left, side = -1, animated = CFrame.identity, own = 0 },
		},
		weight = 0,
		animated = CFrame.identity,
		checkedAt = now,
	}
	bodies[model] = body
	return body
end

local function headingOf(root: BasePart): number
	local look = root.CFrame.LookVector
	return math.atan2(-look.X, -look.Z)
end

-- Starts the feet walking from wherever the animation has them.
local function begin(body: Body)
	local at = body.root.Position
	local walker = Legs.new(at.X, at.Z, headingOf(body.root))
	for _, leg in body.legs do
		local part = leg.joint.Part1
		if part and leg.own <= 0 then -- (a kicking foot comes down to its own place in the stance)
			local sole = part.CFrame * Vector3.new(0, -part.Size.Y / 2, 0)
			local foot = if leg.side > 0 then walker.right else walker.left
			Legs.startFrom(foot, sole.X, sole.Z, sole.Y - (at.Y - 3))
		end
	end
	walker.home = true -- standing (a held punch), they keep to the stance however he turns
	body.walker = walker
end

--- A punch that steps was thrown. `travel` is how far, in studs, it will carry the body the way it faces, and `side` is the
--- punching arm's: 1 right, -1 left. A `kick` stands on that side's leg.
function LiveLegs.punch(model: Model, travel: number, side: number, kick: boolean?)
	local body = bodyOf(model)
	if not body then
		return
	end
	if not body.walker or body.weight <= 0 then
		begin(body)
	end
	local at, look = body.root.Position, body.root.CFrame.LookVector
	Legs.punch(
		body.walker,
		at.X + look.X * travel,
		at.Z + look.Z * travel,
		side,
		headingOf(body.root),
		kick
	)
end

--- One fighter's legs, this frame. `stepping`: its feet walk (a punch that steps, or a walk). `kicking`: the leg a kick is
--- thrown with, which is left as it was keyed. `planting`: that kick's clip plants (its `plant`): thrown while the feet
--- were walking, they stay where they stand in the world until the clip lifts its standing foot, so the step-in carries
--- the body over them instead of dragging them along the floor (the Tempest's roundhouse, 2026-12-06). `ownLegs`: the
--- clip keeps BOTH its legs as keyed, the way a kick keeps its kicking leg (AnimController's OWN_LEGS).
function LiveLegs.update(
	model: Model,
	dt: number,
	stepping: boolean,
	kicking: string?,
	planting: boolean?,
	ownLegs: boolean?
)
	local body = bodyOf(model)
	local camera = workspace.CurrentCamera
	if not body then
		return
	end
	-- Far or out of view, a body's legs aren't worked out, but never the player's own: its settle step moves it (below).
	local own = Players.LocalPlayer ~= nil and model == Players.LocalPlayer.Character
	if camera and not own then
		local to = body.root.Position - camera.CFrame.Position
		local away = to.Magnitude
		if away > FAR or (away > NEAR and to:Dot(camera.CFrame.LookVector) < away * ASIDE) then
			-- seen again, he starts afresh: not with his feet where he left view, or a leg in an old kick
			body.walker, body.weight = nil, 0
			for _, leg in body.legs do
				leg.own, leg.kicked = 0, nil
			end
			return
		end
	end
	local rootJoint, root = body.rootJoint, body.root
	local held = { false, false } -- by leg: a planting kick's foot its clip still has on the floor, which the walker keeps
	if not planting then
		for _, leg in body.legs do
			leg.released = nil
		end
	elseif kicking then
		local posed = if body.written and rootJoint.Transform:FuzzyEq(body.written, 1e-4)
			then body.animated
			else rootJoint.Transform
		local torso = rootJoint.C0 * posed * rootJoint.C1:Inverse()
		for i, leg in body.legs do
			local joint = leg.joint
			if joint.Part1 and not leg.released then
				local pose = if leg.written and joint.Transform:FuzzyEq(leg.written, 1e-4)
					then leg.animated
					else joint.Transform
				local low = lowest(torso * joint.C0 * pose * joint.C1:Inverse())
				-- the floor is 3 below the root; with no walking feet to hold it, the clip has it at once
				held[i] = low < PLANT_LIFT - 3 and body.walker ~= nil and body.weight > 0
				leg.released = not held[i] or nil
				stepping = stepping or held[i]
			end
		end
	end
	if stepping and not body.walker then
		begin(body)
	end
	body.weight = if stepping and body.walker
		then math.min(
			body.weight
				+ dt
					/ (if body.legs[1].own > 0 or body.legs[2].own > 0
						then FADE_IN_AFTER_KICK
						else FADE_IN),
			1
		)
		else math.max(body.weight - dt / FADE_OUT, 0)
	local walker = if body.weight > 0 then body.walker else nil
	if not walker then
		body.walker = nil
	end
	if not (body.written and rootJoint.Transform:FuzzyEq(body.written, 1e-4)) then
		body.animated = rootJoint.Transform
	end
	body.written = nil
	local torso = rootJoint.C0 * body.animated * rootJoint.C1:Inverse()
	local at = root.CFrame + root.AssemblyLinearVelocity * dt -- where the physics is about to put it
	if walker then
		local v = root.AssemblyLinearVelocity
		local x, z, up = Legs.ride(walker, dt, v.X, v.Z)
		Legs.watch(walker, dt, torso)
		Legs.update(walker, dt, at.X + x, at.Z + z, v.X, v.Z, headingOf(root))
		-- settling after a string the body really steps forward (Core/Legs.settleStep); only its owner moves it, here
		-- the player's own character (the server moves the bots)
		local player = Players.LocalPlayer
		if player and model == player.Character then
			local dx, dz = Legs.settleStep(walker, dt)
			if dx ~= 0 or dz ~= 0 then
				root.CFrame += Vector3.new(dx, 0, dz)
			end
		end
		local seen = at:VectorToObjectSpace(Vector3.new(x, 0, z)) + Vector3.new(0, up, 0)
		torso = CFrame.new(seen * body.weight) * torso
		rootJoint.Transform = rootJoint.C0:Inverse() * torso * rootJoint.C1
		body.written = rootJoint.Transform
	elseif not rootJoint.Transform:FuzzyEq(body.animated, 1e-4) then
		rootJoint.Transform = body.animated
	end
	for i, leg in body.legs do
		local joint = leg.joint
		local part = joint.Part1
		if not joint.Enabled or not part then
			continue
		end
		-- Nothing animated it since last frame (a far body's clips are played less often): start from the same pose again.
		if not (leg.written and joint.Transform:FuzzyEq(leg.written, 1e-4)) then
			leg.animated = joint.Transform
		end
		local keyed = torso * joint.C0 * leg.animated * joint.C1:Inverse()
		local kicks = (part.Name == kicking or ownLegs == true or leg.released == true)
			and not held[i]
		leg.own = if kicks then math.min(leg.own + dt * 12, 1) else math.max(leg.own - dt * 7, 0)
		local posed = Legs.bend(torso, keyed)
		if kicks then
			leg.kicked = keyed
		end
		if leg.own > 0 then
			-- a punch that cuts a kick short: the leg comes down from where the kick had it, not from the punch's own pose
			posed = posed:Lerp(if walker and not kicks then leg.kicked or keyed else keyed, leg.own)
		end
		if walker then
			local foot = if leg.side > 0 then walker.right else walker.left
			local sole = at:PointToObjectSpace(Vector3.new(foot.x, at.Y, foot.z))
			local walking = Legs.pose(torso, leg.side, sole.X, sole.Z, foot.up, foot.step)
			if kicks then
				-- it comes down under him and walks on from there, not out where the kick reached
				local out = keyed * Vector3.new(0, -1, 0)
				local down = at
					* Vector3.new(leg.side * Legs.WIDTH, 0, math.clamp(out.Z, -0.8, 0.8))
				foot.x, foot.z, foot.swing, foot.up, foot.step, foot.drag =
					down.X, down.Z, nil, 0, 0, 0
			end
			posed = posed:Lerp(walking, body.weight * (1 - leg.own))
		end
		if posed ~= keyed then
			joint.Transform = (torso * joint.C0):Inverse() * posed * joint.C1
			leg.written = joint.Transform
		else
			if leg.written then -- a paused clip doesn't write it again
				joint.Transform = leg.animated
			end
			leg.written = nil
		end
	end
end

return LiveLegs
