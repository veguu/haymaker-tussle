--!strict
-- ClipPlayer - plays the punch clips so their strike frame meets the server's throw. Since 2026-11-26: JabRight and
-- JabLeft, ALTERNATING per character (right, left, right...). The punching arm is written to the model's "PunchArm"
-- attribute so the swing VFX follows it. While the character runs (Locomotion.isRunning) the jab is torso and arms
-- only, over the Sprint's legs.
--
-- The windup part (0 -> strike) plays at strike / startup speed, then the rest at 1x. Studio only: the clip is
-- registered at run time (KeyframeSequenceProvider), which plays nothing in a live game.
--
-- 2026-11-24 (owner, swing VFX, startup 0.45: "instead of slowing down the animation you should just make it wind back
-- further"): when the startup is longer than the clip's windup, the clip is NOT slowed. Its own coil (0 -> 0.10 s)
-- plays at 1x, the extra time is spent coiling FURTHER (to a deep pose 50% past the clip's coil), then the throw
-- (0.10 -> strike) plays at 1x. One sequence per startup length ("wound" variants), cached.
--
--   own punch:   started at the click, so the strike lands `startup` after the click (prediction)
--   others:      started from the server's startAt; when the event arrives late, the clip skips ahead so the
--                strike still lands on the server's activeAt. What's skipped is windup the viewer never saw.

local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Study = ReplicatedStorage:WaitForChild("Study")
-- 2026-11-26 (owner: "maybe could we just go back to the original jab that we made from the blender tutorial
-- practice"): only the practice JabRight again. The parked CrossRight/PunchRight/PunchLeft were deleted the same day
-- (owner: "you can delete the punches were not using").
local Clips = {
	{ arm = "Right Arm", clip = require(Study:WaitForChild("JabRight")) :: any },
	-- owner: "ok now could you mirror that" - JabLeft is the right jab mirrored, on the same Guard; alternates
	{ arm = "Left Arm", clip = require(Study:WaitForChild("JabLeft")) :: any },
}
local Clip = Clips[1].clip

local ClipPlayer = {}
ClipPlayer.STRIKE_MARKER = "Hit"
ClipPlayer.strike = Clip.strike :: number

local ClipSequence = require(script.Parent:WaitForChild("ClipSequence"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))

local function buildSequence(frames: { any }, strikeAt: number, name: string): KeyframeSequence
	return ClipSequence.build(
		frames,
		name,
		{ markerAt = strikeAt, markerName = ClipPlayer.STRIKE_MARKER }
	)
end

-- 2026-11-26 (owner: "adjust them to fit the punching animations if its needed"): a jab thrown while running is the
-- ARMS only; the Sprint keeps the torso, legs and head.
--   v2 (owner: "running while punching makes the arms go off course"): the arms rode the Sprint's torso, which
--      twists +-14 degrees every stride (about 8 times a second at 55 studs/s). v2 held the torso steady in the clip.
--   v3 (owner: "the legs ... sorta just go randomly"): the legs hang off the torso, so a steady torso threw them
--      sideways. Now the clip is arms only again, built for the Sprint's AVERAGE torso (lean kept, twist out), and
--      every frame (PreSimulation, after the Animator) the arms are turned by the difference between the torso the
--      Sprint is really showing and that average - so the twist reaches the body and legs but not the punch.
-- The arms are turned about the shoulder (rotation only, so they stay on it). R6 joint frames are read once.
local joints: { rootC1: CFrame, right: CFrame, left: CFrame }? = nil

local function readJoints(model: Model)
	if joints then
		return
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	local torso = model:FindFirstChild("Torso")
	local rootJoint = root and root:FindFirstChild("RootJoint") :: Motor6D?
	local right = torso and torso:FindFirstChild("Right Shoulder") :: Motor6D?
	local left = torso and torso:FindFirstChild("Left Shoulder") :: Motor6D?
	if rootJoint and right and left then
		joints =
			{ rootC1 = rootJoint.C1.Rotation, right = right.C0.Rotation, left = left.C0.Rotation }
	end
end

--- Turns an arm Transform about its shoulder by `q`, a rotation in torso space.
local function turnArm(c0: CFrame, q: CFrame, transform: CFrame): CFrame
	return c0:Inverse() * q * c0 * transform
end

local function runningFrames(frames: { any }): { any }
	local j = joints
	local sprintTorso = Locomotion.sprintTorso()
	if not j or not sprintTorso then
		return frames
	end
	local steady = ClipSequence.values(sprintTorso).Rotation
	local out = {}
	for _, frame in frames do
		local jab = ClipSequence.values(frame.pose.Torso or sprintTorso).Rotation
		local q = j.rootC1 * steady:Inverse() * jab * j.rootC1:Inverse()
		local pose: { [string]: { number } } = {}
		for _, arm in { "Right Arm", "Left Arm" } do
			local v = frame.pose[arm]
			if v then
				local c0 = if arm == "Right Arm" then j.right else j.left
				pose[arm] = ClipSequence.fromCFrame(turnArm(c0, q, ClipSequence.values(v)))
			end
		end
		table.insert(out, { t = frame.t, pose = pose })
	end
	return out
end

-- The running punches being steadied: model -> its punch track.
local steadying: { [Model]: AnimationTrack } = {}

RunService.PreSimulation:Connect(function()
	local j = joints
	local sprintTorso = Locomotion.sprintTorso()
	if not j or not sprintTorso then
		return
	end
	local steady = ClipSequence.values(sprintTorso).Rotation
	for model, track in steadying do
		if not track.IsPlaying or model.Parent == nil then
			steadying[model] = nil
			continue
		end
		local w = track.WeightCurrent
		local root = model:FindFirstChild("HumanoidRootPart")
		local torso = model:FindFirstChild("Torso")
		local rootJoint = root and root:FindFirstChild("RootJoint") :: Motor6D?
		local right = torso and torso:FindFirstChild("Right Shoulder") :: Motor6D?
		local left = torso and torso:FindFirstChild("Left Shoulder") :: Motor6D?
		if w <= 0.001 or not rootJoint or not right or not left then
			continue
		end
		-- The torso the Animator is showing vs the average the clip was built for, as a turn in torso space.
		local shown = rootJoint.Transform.Rotation
		local q = j.rootC1 * shown:Inverse() * steady * j.rootC1:Inverse()
		q = CFrame.new():Lerp(q, math.min(w, 1))
		right.Transform = turnArm(j.right, q, right.Transform)
		left.Transform = turnArm(j.left, q, left.Transform)
	end
end)

local COIL_END = 0.1 -- the clip's coil ends here (torso twisted back, arm drawn); the throw follows
local DEEPER = 0.5 -- how much further than the clip's coil the deep pose goes (share of its coil)

--- The clip's frames for a windup of `startup` seconds: unchanged when the startup fits the clip, else the coil at
--- 1x, a deeper coil reached over the extra time, and the throw and follow-through at 1x shifted later.
local WIND_DEEPER = false -- v53's deeper coil; off since v54 (= v46): long windups slow the clip again

local function framesFor(startup: number, clip: any): ({ any }, number)
	local extra = startup - clip.strike
	if extra <= 0.01 or not WIND_DEEPER then
		return clip.frames, clip.strike
	end
	local first, coil
	for _, frame in clip.frames do
		if not first then
			first = frame
		end
		if math.abs(frame.t - COIL_END) < 0.0001 then
			coil = frame
		end
	end
	local out = {}
	for _, frame in clip.frames do
		if frame.t <= COIL_END + 0.0001 then
			table.insert(out, frame)
		end
	end
	if coil and first then
		local deep = {}
		for part, v in coil.pose do
			local v0 = first.pose[part] or v
			local d = {}
			for i = 1, 6 do
				d[i] = v[i] + (v[i] - v0[i]) * DEEPER
			end
			deep[part] = d
		end
		table.insert(out, { t = COIL_END + extra, pose = deep })
	end
	for _, frame in clip.frames do
		if frame.t > COIL_END + 0.0001 then
			table.insert(out, { t = frame.t + extra, pose = frame.pose })
		end
	end
	return out, clip.strike + extra
end

local animations: { [number]: Animation } = {}
--- The Animation of hand `hand` (1 right, 2 left) for a windup of `startup` seconds (rounded to 0.01 s), standing or
--- running (arms only), and the time its strike frame is at.
local function animationFor(startup: number, hand: number, running: boolean): (Animation, number)
	local stepKey = math.floor(startup * 100 + 0.5)
	local key = hand * 100000 + stepKey + (if running then 50000 else 0)
	local frames, strikeAt = framesFor(stepKey / 100, Clips[hand].clip)
	if running then
		frames = runningFrames(frames)
	end
	local anim = animations[key]
	if not anim then
		anim = Instance.new("Animation")
		anim.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(
			buildSequence(frames, strikeAt, "Punch" .. hand)
		)
		animations[key] = anim
	end
	return anim, strikeAt
end

local nextHand: { [Model]: number } = {}

type Entry = { track: AnimationTrack, key: Animation, marker: RBXScriptConnection? }
local tracks: { [Model]: Entry } = {}

local function trackFor(model: Model, anim: Animation): AnimationTrack?
	local entry = tracks[model]
	if entry and entry.track.Parent ~= nil and entry.key == anim then
		return entry.track
	end
	if entry then
		if entry.marker then
			entry.marker:Disconnect()
		end
		entry.track:Stop(0)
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
	local track = (animator :: Animator):LoadAnimation(anim)
	local fresh = tracks[model] == nil
	tracks[model] = { track = track, key = anim }
	if fresh then
		model.Destroying:Connect(function()
			tracks[model] = nil
			nextHand[model] = nil
		end)
	end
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
	local startup = math.max(activeAt - startAt, 1e-3)
	local hand = nextHand[model] or 1
	nextHand[model] = hand % #Clips + 1 -- cycles through the clips (one clip: always it)
	model:SetAttribute("PunchArm", Clips[hand].arm)
	readJoints(model)
	local running = Locomotion.isRunning(model)
	local anim, strikeAt = animationFor(startup, hand, running)
	local track = trackFor(model, anim)
	if not track then
		return 0
	end
	steadying[model] = if running then track else nil
	local entry = tracks[model]
	if entry.marker then
		entry.marker:Disconnect()
	end
	local windupSpeed = strikeAt / startup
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
		track.TimePosition = math.min(strikeAt + (elapsed - startup), track.Length - 0.01)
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
