--!strict
-- KnockBody - the placeholder knockback as a BUMPER-CAR slide (the owner, 2026-11-23: no ragdoll; "i want a
-- sorta bumper car feel where you just get bounced away and slide in the direction you were knocked").
--
-- All physics: one velocity, then friction. While knocked:
--  * the Humanoid's own control is off (PlatformStand), so it can't brake the push;
--  * an invisible PAD under the feet collides with the floor and holds the body at standing height. Without it
--    the R6 body sank: its legs don't collide, so with the Humanoid's hip support gone the torso dropped to the
--    floor ("dip underground/sit");
--  * the pad's low friction sets how far it slides, its elasticity makes bodies bounce off each other;
--  * an AlignOrientation keeps it upright, facing where it faced when hit. It only turns the body, never moves it.
-- Control comes back when the slide is slow (StopSpeed), between MinSeconds and MaxSeconds.
-- Used by the owning client for players and by the server for the bot. Not in the Lune specs (Instances).

local RunService = game:GetService("RunService")

local Knockback = require(script.Parent:WaitForChild("Knockback"))

local KnockBody = {}

export type Settings = {
	SlideFriction: number,
	Bounce: number,
	StopSpeed: number,
	MinSeconds: number,
	MaxSeconds: number,
	SteerAccel: number,
	[string]: any,
}

local active: { [BasePart]: number } = {}

-- The pad, the attachment and the upright constraint, made once per body and switched on per knock.
local function partsFor(root: BasePart, cfg: Settings): (BasePart, AlignOrientation)
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local pad = root:FindFirstChild("StudyKnockPad") :: BasePart?
	if not pad then
		local p = Instance.new("Part")
		p.Name = "StudyKnockPad"
		p.Shape = Enum.PartType.Cylinder
		-- A cylinder's axis is X: turned to stand on its flat face. 0.6 tall, 2.6 across.
		p.Size = Vector3.new(0.6, 2.6, 2.6)
		p.Transparency = 1
		p.Massless = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CustomPhysicalProperties =
			PhysicalProperties.new(0.7, cfg.SlideFriction, cfg.Bounce, 100, 100)
		-- R6: the root's centre is 3 studs above the soles. The pad's bottom sits 0.05 below them, so the body
		-- rides on the pad and the legs float just clear.
		p.CFrame = root.CFrame * CFrame.new(0, -2.65, 0) * CFrame.Angles(0, 0, math.rad(90))
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = root
		weld.Part1 = p
		weld.Parent = p
		p.Parent = root
		pad = p
	end
	-- lihfolk-ignore: findfirstchild-chain -- nil-checked on the next line
	local align = root:FindFirstChild("StudyKnockUpright") :: AlignOrientation?
	if not align then
		local attachment = Instance.new("Attachment")
		attachment.Name = "StudyKnockAttachment"
		attachment.Parent = root
		local a = Instance.new("AlignOrientation")
		a.Name = "StudyKnockUpright"
		a.Mode = Enum.OrientationAlignmentMode.OneAttachment
		a.RigidityEnabled = true
		a.Attachment0 = attachment
		a.Enabled = false
		a.Parent = root
		align = a
	end
	return pad :: BasePart, align :: AlignOrientation
end

--- `steerInput` returns the steering each frame, -1 (A: the slide's left) to +1 (D: its right); nil for the bot.
--- It is applied as an impulse sideways to the slide (Knockback.steerSide), so steering is physics too.
function KnockBody.apply(
	humanoid: Humanoid,
	root: BasePart,
	velocity: Vector3,
	cfg: Settings,
	steerInput: (() -> number)?
)
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	if flat.Magnitude < 1e-3 then
		flat = Vector3.new(0, 0, -1)
	end
	local facing = CFrame.lookAt(Vector3.zero, flat.Unit)
	local pad, upright = partsFor(root, cfg)

	upright.CFrame = facing
	upright.Enabled = true
	pad.CanCollide = true
	humanoid.PlatformStand = true
	root.AssemblyLinearVelocity = velocity

	-- A new knock takes over from one still sliding.
	local token = (active[root] or 0) + 1
	active[root] = token
	local started = os.clock()
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		if active[root] ~= token or not humanoid.Parent or not root.Parent then
			conn:Disconnect()
			return
		end
		local elapsed = os.clock() - started
		local v = root.AssemblyLinearVelocity
		local speed = Vector3.new(v.X, 0, v.Z).Magnitude
		if steerInput then
			local side = steerInput()
			local dvx, dvz = Knockback.steerSide(v.X, v.Z, side, cfg.SteerAccel, dt)
			if dvx ~= 0 or dvz ~= 0 then
				root:ApplyImpulse(Vector3.new(dvx, 0, dvz) * root.AssemblyMass)
			end
		end
		if elapsed >= cfg.MaxSeconds or (elapsed >= cfg.MinSeconds and speed < cfg.StopSpeed) then
			conn:Disconnect()
			active[root] = nil
			upright.Enabled = false
			pad.CanCollide = false
			humanoid.PlatformStand = false
		end
	end)
end

--- True while this body is sliding from a knock.
function KnockBody.sliding(root: BasePart): boolean
	return active[root] ~= nil
end

return KnockBody
