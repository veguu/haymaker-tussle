--!strict
-- ClipPlayer - plays the JabRight clip so its strike frame meets the server's throw.
--
-- The windup part (0 -> strike) plays at strike / startup speed, then the rest at 1x. Studio only: the clip is
-- registered at run time (KeyframeSequenceProvider), which plays nothing in a live game.
--
--   own punch:   started at the click, so the strike lands `startup` after the click (prediction)
--   others:      started from the server's startAt; when the event arrives late, the clip skips ahead so the
--                strike still lands on the server's activeAt. What's skipped is windup the viewer never saw.

local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Clip = require(ReplicatedStorage:WaitForChild("Study"):WaitForChild("JabRight")) :: any

local ClipPlayer = {}
ClipPlayer.STRIKE_MARKER = "Hit"
ClipPlayer.strike = Clip.strike :: number

local function buildSequence(): KeyframeSequence
	local sequence = Instance.new("KeyframeSequence")
	sequence.Name = "JabRight"
	sequence.Loop = false
	sequence.Priority = Enum.AnimationPriority.Action2
	for _, frame in Clip.frames do
		local keyframe = Instance.new("Keyframe")
		keyframe.Time = frame.t
		if math.abs(frame.t - Clip.strike) < 0.0001 then
			local marker = Instance.new("KeyframeMarker")
			marker.Name = ClipPlayer.STRIKE_MARKER
			keyframe:AddMarker(marker)
		end
		local function poseFor(part: string): Pose
			local pose = Instance.new("Pose")
			pose.Name = part
			pose.EasingStyle = Enum.PoseEasingStyle.Linear
			local v = frame.pose[part]
			if v then
				pose.Weight = 1
				pose.CFrame = CFrame.new(v[4], v[5], v[6])
					* CFrame.Angles(math.rad(v[1]), math.rad(v[2]), math.rad(v[3]))
			else
				pose.Weight = 0
			end
			return pose
		end
		local root = Instance.new("Pose")
		root.Name = "HumanoidRootPart"
		root.Weight = 0
		local torso = poseFor("Torso")
		root:AddSubPose(torso)
		for _, limb in { "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" } do
			if frame.pose[limb] then
				torso:AddSubPose(poseFor(limb))
			end
		end
		keyframe:AddPose(root)
		sequence:AddKeyframe(keyframe)
	end
	return sequence
end

local animation = Instance.new("Animation")
animation.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(buildSequence())

type Entry = { track: AnimationTrack, marker: RBXScriptConnection? }
local tracks: { [Model]: Entry } = {}

local function trackFor(model: Model): AnimationTrack?
	local entry = tracks[model]
	if entry and entry.track.Parent ~= nil then
		return entry.track
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return nil
	end
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local track = (animator :: Animator):LoadAnimation(animation)
	tracks[model] = { track = track }
	model.Destroying:Connect(function()
		tracks[model] = nil
	end)
	return track
end

--- Plays the punch on `model` so the strike frame lands at server time `activeAt`, the windup having begun at
--- `startAt`. `onStrike(serverTime)` fires when the strike frame is reached. Returns how much windup was shown.
function ClipPlayer.playAt(
	model: Model,
	startAt: number,
	activeAt: number,
	onStrike: ((number) -> ())?
): number
	local track = trackFor(model)
	if not track then
		return 0
	end
	local entry = tracks[model]
	if entry.marker then
		entry.marker:Disconnect()
	end
	local startup = math.max(activeAt - startAt, 1e-3)
	local windupSpeed = ClipPlayer.strike / startup
	local elapsed = Workspace:GetServerTimeNow() - startAt
	if elapsed < startup then
		track:Play(0.03, 1, windupSpeed)
		track.TimePosition = math.max(elapsed, 0) * windupSpeed
		entry.marker = track:GetMarkerReachedSignal(ClipPlayer.STRIKE_MARKER):Connect(function()
			track:AdjustSpeed(1)
			if onStrike then
				onStrike(Workspace:GetServerTimeNow())
			end
		end)
	else
		track:Play(0.03, 1, 1)
		track.TimePosition = math.min(ClipPlayer.strike + (elapsed - startup), track.Length - 0.01)
	end
	return math.max(startup - math.max(elapsed, 0), 0)
end

function ClipPlayer.stop(model: Model)
	local entry = tracks[model]
	if entry then
		entry.track:Stop(0.08)
	end
end

return ClipPlayer
