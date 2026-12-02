--!strict
-- Locomotion - the boxer Idle and the fists-up Sprint on every R6 character in the Workspace (own, other players,
-- the sparring bots), played locally like the punches. Owner, 2026-11-26, after the previews of the old clips:
-- "adjust them to fit the punching animations if its needed ... otherwise its fine".
--
--   * Idle (priority Idle) under everything; Sprint (Movement) once the character moves. The idle's first frame is
--     the jab's Guard (measured within 0.5 degrees), so a punch starts and ends on it.
--   * Sprint plays at run speed / Sprint.groundSpeed (25.4 studs/s, how fast its planted foot sweeps back), so the
--     feet keep up with the ground. At the study's 55 studs/s that is about 2.2x.
--   * Knocked back (Humanoid.PlatformStand, the upright bumper-car slide): Idle, not Sprint.
--   * Punches while running: ClipPlayer asks isRunning and plays the arms-only running jab over the Sprint,
--     steadying the arms against the stride's torso twist every frame.
-- Studio only, like ClipPlayer: the clips are registered at run time.

local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Study = ReplicatedStorage:WaitForChild("Study")
local ClipSequence = require(script.Parent:WaitForChild("ClipSequence"))
local IdleClip = require(Study:WaitForChild("Idle")) :: any
local SprintClip = require(Study:WaitForChild("Sprint")) :: any

local RUN_FROM = 3 -- studs/s: start running above this
local STOP_BELOW = 2 -- studs/s: back to Idle below this (a gap, so it doesn't flicker at one speed)
local FADE = 0.15
local MIN_RATE, MAX_RATE = 0.4, 3

local Locomotion = {}

local function register(clip: any, name: string, priority: Enum.AnimationPriority): Animation
	local anim = Instance.new("Animation")
	anim.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(
		ClipSequence.build(clip.frames, name, { loop = true, priority = priority })
	)
	return anim
end

local idleAnim = register(IdleClip, "StudyIdle", Enum.AnimationPriority.Idle)
local sprintAnim = register(SprintClip, "StudySprint", Enum.AnimationPriority.Movement)

type State = {
	humanoid: Humanoid,
	root: BasePart,
	idle: AnimationTrack,
	sprint: AnimationTrack,
	running: boolean,
}
local states: { [Model]: State } = {}

local function attach(model: Model)
	if states[model] then
		return
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	-- lihfolk-ignore: findfirstchild-chain (a type cast, checked for nil on the next line)
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not root or humanoid.RigType ~= Enum.HumanoidRigType.R6 then
		return
	end
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local idle = (animator :: Animator):LoadAnimation(idleAnim)
	local sprint = (animator :: Animator):LoadAnimation(sprintAnim)
	idle:Play(FADE)
	states[model] =
		{ humanoid = humanoid, root = root, idle = idle, sprint = sprint, running = false }
end

local function detach(model: Model)
	local s = states[model]
	if s then
		s.idle:Stop(0)
		s.sprint:Stop(0)
		states[model] = nil
	end
end

local function watch(child: Instance)
	if not child:IsA("Model") then
		return
	end
	-- Characters arrive before their parts sometimes: wait for the root, without blocking.
	task.spawn(function()
		local root = child:WaitForChild("HumanoidRootPart", 10)
		if root and child.Parent == Workspace then
			attach(child)
		end
	end)
end

for _, child in Workspace:GetChildren() do
	watch(child)
end
Workspace.ChildAdded:Connect(watch)
Workspace.ChildRemoved:Connect(function(child)
	if child:IsA("Model") then
		detach(child)
	end
end)

RunService.Heartbeat:Connect(function()
	for model, s in states do
		if model.Parent ~= Workspace or s.humanoid.Parent ~= model or s.humanoid.Health <= 0 then
			detach(model)
			continue
		end
		local v = s.root.AssemblyLinearVelocity
		local speed = Vector2.new(v.X, v.Z).Magnitude
		local wants = not s.humanoid.PlatformStand
			and (if s.running then speed > STOP_BELOW else speed > RUN_FROM)
		if wants ~= s.running then
			s.running = wants
			if wants then
				s.sprint:Play(FADE)
			else
				s.sprint:Stop(FADE)
			end
		end
		if s.running then
			s.sprint:AdjustSpeed(math.clamp(speed / SprintClip.groundSpeed, MIN_RATE, MAX_RATE))
		end
	end
end)

--- Is the Sprint playing on this model (so a punch should be the running version)?
function Locomotion.isRunning(model: Model): boolean
	local s = states[model]
	return s ~= nil and s.running
end

-- The Sprint's torso averaged over the loop: the lean with the stride's twist and bob taken out (the last frame
-- repeats the first, so it's left out).
local steadyTorso: { number }? = nil
do
	local sum, count = { 0, 0, 0, 0, 0, 0 }, 0
	for i = 1, #SprintClip.frames - 1 do
		local v = SprintClip.frames[i].pose.Torso
		if v then
			for k = 1, 6 do
				sum[k] += v[k]
			end
			count += 1
		end
	end
	if count > 0 then
		for k = 1, 6 do
			sum[k] /= count
		end
		steadyTorso = sum
	end
end

--- The Sprint's steady torso, which the running jab holds so its arms don't ride the stride's twist.
function Locomotion.sprintTorso(): { number }?
	return steadyTorso
end

return Locomotion
