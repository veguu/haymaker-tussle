--!strict
-- ClipSequence - turns a study clip's frames ({ t, pose = { [joint] = { rx, ry, rz, px, py, pz } } }, degrees and
-- studs) into a KeyframeSequence. Joints a frame leaves out get Weight 0, so a track playing it leaves them to the
-- tracks under it (the running jab is arms only and the Sprint keeps the legs). Shared by ClipPlayer (punches) and
-- Locomotion (Idle, Sprint). Moved out of ClipPlayer 2026-11-26.

local ClipSequence = {}

export type Options = {
	loop: boolean?,
	priority: Enum.AnimationPriority?,
	markerAt: number?, -- a KeyframeMarker on the frame at this time
	markerName: string?,
}

local LIMBS = { "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }

function ClipSequence.values(v: { number }): CFrame
	return CFrame.new(v[4], v[5], v[6])
		* CFrame.Angles(math.rad(v[1]), math.rad(v[2]), math.rad(v[3]))
end

function ClipSequence.fromCFrame(cf: CFrame): { number }
	local rx, ry, rz = cf:ToEulerAnglesXYZ()
	return { math.deg(rx), math.deg(ry), math.deg(rz), cf.X, cf.Y, cf.Z }
end

function ClipSequence.build(frames: { any }, name: string, options: Options?): KeyframeSequence
	local o: Options = options or {}
	local sequence = Instance.new("KeyframeSequence")
	sequence.Name = name
	sequence.Loop = o.loop == true
	sequence.Priority = o.priority or Enum.AnimationPriority.Action2
	for _, frame in frames do
		local keyframe = Instance.new("Keyframe")
		keyframe.Time = frame.t
		if o.markerAt and math.abs(frame.t - o.markerAt) < 0.0001 then
			local marker = Instance.new("KeyframeMarker")
			marker.Name = o.markerName or "Hit"
			keyframe:AddMarker(marker)
		end
		local function poseFor(part: string): Pose
			local pose = Instance.new("Pose")
			pose.Name = part
			pose.EasingStyle = Enum.PoseEasingStyle.Linear
			local v = frame.pose[part]
			if v then
				pose.Weight = 1
				pose.CFrame = ClipSequence.values(v)
			else
				pose.Weight = 0
			end
			return pose
		end
		local root = Instance.new("Pose")
		root.Name = "HumanoidRootPart"
		root.Weight = 0
		-- The Torso pose is always there (the limbs hang under it); Weight 0 when the frame leaves it out.
		local torso = poseFor("Torso")
		root:AddSubPose(torso)
		for _, limb in LIMBS do
			if frame.pose[limb] then
				torso:AddSubPose(poseFor(limb))
			end
		end
		keyframe:AddPose(root)
		sequence:AddKeyframe(keyframe)
	end
	return sequence
end

return ClipSequence
