--!strict
-- JumpAnims - piece 4: the jump's hand-keyed clips (art/jump_clips.py in Blender, exported to Study.JumpSquat,
-- JumpArc, JumpLand) on every R6 character in the Workspace, played locally like Locomotion's Idle and Sprint.
--
--   * The crouch (JumpSquat): Space starts it (Moves -> JumpAnims.squat on my own character), played over exactly
--     Jump.SquatSeconds (0.1 s): the body sinks, keeps compressing, then the jump's impulse fires.
--   * In the air (JumpArc): ONE clip SCRUBBED by the body's vertical speed (owner, 2026-11-27: "the arms should change
--     depending on where you are in the jump"): phase = 0.5 x (1 - vy / take-off speed), so 0 is the spring, 0.5 the
--     top, 1 falling as fast as it rose. Whatever the jump's height, rising, top and falling match the body.
--   * Touchdown (JumpLand): the fall's last pose IS the landing's first (the owner: "the falling should lead into the
--     sink"); full weight from a standstill, LAND_RUN_WEIGHT landing at running speed so the Sprint's legs carry on.
--   * Knocked (PlatformStand): no jump clips. Leaving the floor without a jump (an edge, a knock): the arc from its top.
-- Each character's height over the floor is read every frame (a raycast down, characters left out). All Action
-- priority: above the Sprint (Movement), under the punches (Action2). Studio only (registered at run time).
-- Other players' crouch isn't shown yet (only the own client knows Space was pressed); their arc and landing are.

local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Study = ReplicatedStorage:WaitForChild("Study")
local Config = require(Study:WaitForChild("Config"))
local ClipSequence = require(script.Parent:WaitForChild("ClipSequence"))
local DashFx = require(script.Parent:WaitForChild("DashFx"))
local KickFx = require(script.Parent:WaitForChild("KickFx"))
local SquatClip = require(Study:WaitForChild("JumpSquat")) :: any
local ArcClip = require(Study:WaitForChild("JumpArc")) :: any
local LandClip = require(Study:WaitForChild("JumpLand")) :: any
local KickAirClip = require(Study:WaitForChild("KickAir")) :: any
local KickLandClip = require(Study:WaitForChild("KickLand")) :: any
local DashClip = require(Study:WaitForChild("DashLunge")) :: any

local STAND_HEIGHT = 3 -- the R6 root's centre over the floor when standing
local OFF_FLOOR = 0.6 -- studs over standing: in the air
local ON_FLOOR = 0.3 -- studs over standing: down again
local TAKEOFF_VY = 12 -- studs/s up: a jump, not a step off an edge
local EDGE_V0 = 45 -- the take-off speed assumed when leaving the floor without a jump
local LAND_RUN_SPEED = 20 -- studs/s: landing faster than this is a running landing
local LAND_RUN_WEIGHT = 0.35
local LAND_OUT = 0.25 -- s: the landing fades out over its last LAND_OUT into the looping Idle (no cut at its end)
-- anim-6 (owner on anim-5: "its good, but we need to do that for the running anim too"): a running landing keeps
-- full weight through the sink (LAND_RUN_HOLD), then eases slowly (LAND_RUN_EASE) down to LAND_RUN_WEIGHT so the Sprint
-- takes over gradually. The same happens if the player starts running during a standing landing.
local LAND_RUN_HOLD = 0.12
local LAND_RUN_EASE = 0.4
local FADE_SQUAT, FADE_ARC, FADE_LAND = 0.08, 0.04, 0.06
-- The air kick (art/kick_clips.py; owner: falling roundhouse, half twist, then v2 "extra spin at the landing and then
-- ease back forward"): KickAir (Action2, over the arc) from the press, held on its last frame (the over-spin) while
-- still airborne; on the floor, once its strike (f17) has shown, KickLand (the twisted landing easing back to the
-- front) replaces JumpLand. Only the kicker's own client knows the press (like the crouch).
local KICK_STRIKE = 16 / 60 -- s: KickAir's strike frame (f17)
local FADE_KICK, FADE_KICK_LAND = 0.05, 0.1
-- dash-1: the Q dash's lunge (art/dash_clips.py; owner: low lunge, fists up; coil like a sprinter, a long low drive,
-- then a short skid on the lead leg). Played from the press on the floor (not in the air: the skid needs the floor),
-- Action priority over the Sprint, fading into the Idle over its last LAND_OUT. Only the dasher's own client shows it.
local FADE_DASH = 0.04
-- jumpfx-1 (owner: "Jump dust (Recommended)", then "Reuse the dash dust (Recommended)"): a real jump leaving the floor
-- (not a step off an edge) leaves the approved dash dust ring on the floor where it took off; it stays there (the body
-- flies off). Built alone first; the landing ring comes next.
-- jumpfx-4: take-off approved on jumpfx-3 ("Looks good"); off while the landing ring is judged alone.
-- jumpfx-5 (owner on jumpfx-4: "i want the landing dust to not follow your body, also i want both the jumping and
-- landing to only show at a certain speed. or maybe is it possible to scale the size of the smoke and ring based on
-- your momentum?"): both on; the landing ring stays on the floor; both rings and their puffs scale with the flat speed
-- at that moment: none below DUST_MIN_SPEED, DUST_MIN_SCALE of the approved size just above it, the full approved
-- size from DUST_FULL_SPEED (the run's top speed) up.
local JUMP_DUST = { takeoff = true, landing = true }
local DUST_MIN_SPEED = 8
local DUST_FULL_SPEED = 55
local DUST_MIN_SCALE = 0.45
-- The landing ring: the take-off's bigger puffs, a little wider (jumpfx-4 rode on the body; jumpfx-5 stays on the floor).
local LANDING_RING = 2.9
local TAKEOFF_RING = 2.6 -- studs out (jumpfx-2, owner on jumpfx-1: "bigger"; the dash ring is 1.6)
-- jumpfx-3 (owner on jumpfx-2: "the smoke should also be bigger and make the ring a lil bigger to accomodate"): puffs
-- TAKEOFF_PUFF times the dash ring's, ring 2.2 -> 2.6.
local TAKEOFF_PUFF = 1.6
-- dash-2 (owner: "i want the landing to be more smooth and less snappy to cleanly ease into the idle/run anim"): the
-- clip's recovery was made longer (f32-f62), it fades out over its last DASH_OUT, and when running after the skid (DASH_SKID_END)
-- it eases down to LAND_RUN_WEIGHT over DASH_RUN_EASE so the Sprint takes over gradually.
-- dash-3 (owner: "shorten the dash end time so the legs are able to quickly return running"): the recovery is f32-f50,
-- and a running dash hands over from mid-skid, quickly, to a lower weight.
local DASH_OUT = 0.3
local DASH_SKID_END = 27 / 60
local DASH_RUN_EASE = 0.25
local DASH_RUN_WEIGHT = 0.2

local JumpAnims = {}

local function register(clip: any, name: string, priority: Enum.AnimationPriority?): Animation
	local anim = Instance.new("Animation")
	anim.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(
		ClipSequence.build(
			clip.frames,
			name,
			{ loop = false, priority = priority or Enum.AnimationPriority.Action }
		)
	)
	return anim
end

local squatAnim = register(SquatClip, "StudyJumpSquat")
local arcAnim = register(ArcClip, "StudyJumpArc")
local landAnim = register(LandClip, "StudyJumpLand")
local kickAirAnim = register(KickAirClip, "StudyKickAir", Enum.AnimationPriority.Action2)
local kickLandAnim = register(KickLandClip, "StudyKickLand", Enum.AnimationPriority.Action2)
local dashAnim = register(DashClip, "StudyDashLunge")

type State = {
	humanoid: Humanoid,
	root: BasePart,
	squat: AnimationTrack,
	arc: AnimationTrack,
	land: AnimationTrack,
	kickAir: AnimationTrack,
	kickLand: AnimationTrack,
	dash: AnimationTrack,
	dashEased: boolean, -- this dash has started easing into the Sprint
	landing: AnimationTrack, -- the landing playing now: land, or kickLand after a kick
	kicking: boolean, -- KickAir started and its landing not yet handed over
	inAir: boolean,
	v0: number, -- the take-off speed this jump is scrubbed against
	landAt: number, -- os.clock() of the last touchdown
	landEased: boolean, -- this landing has started easing into the Sprint
}
local states: { [Model]: State } = {}

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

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
	local a = animator :: Animator
	local st: State = {
		humanoid = humanoid,
		root = root,
		squat = a:LoadAnimation(squatAnim),
		arc = a:LoadAnimation(arcAnim),
		land = a:LoadAnimation(landAnim),
		kickAir = a:LoadAnimation(kickAirAnim),
		kickLand = a:LoadAnimation(kickLandAnim),
		dash = a:LoadAnimation(dashAnim),
		dashEased = false,
		landing = nil :: any,
		kicking = false,
		inAir = false,
		v0 = EDGE_V0,
		landAt = 0,
		landEased = false,
	}
	st.landing = st.land
	states[model] = st
end

local function detach(model: Model)
	local s = states[model]
	if s then
		s.squat:Stop(0)
		s.arc:Stop(0)
		s.land:Stop(0)
		s.kickAir:Stop(0)
		s.kickLand:Stop(0)
		s.dash:Stop(0)
		states[model] = nil
	end
end

local function watch(child: Instance)
	if not child:IsA("Model") then
		return
	end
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

--- Space was pressed on this character: the crouch, stretched over exactly Jump.SquatSeconds.
function JumpAnims.squat(model: Model)
	local s = states[model]
	local seconds = Config.Jump.SquatSeconds or 0
	if not s or seconds <= 0 then
		return
	end
	s.land:Stop(FADE_SQUAT)
	s.kickLand:Stop(FADE_SQUAT)
	s.dash:Stop(FADE_SQUAT)
	s.squat:Play(FADE_SQUAT, 1, SquatClip.seconds / seconds)
end

--- My air kick started on this character (its timeline's start): KickAir over the jump's arc.
function JumpAnims.kick(model: Model)
	local s = states[model]
	if not s or not s.inAir then
		return
	end
	s.kicking = true
	s.kickLand:Stop(0)
	s.kickAir:Play(FADE_KICK, 1, 1)
	KickFx.swing(model)
end

--- My Q dash fired on this character: the lunge and skid (on the floor only).
function JumpAnims.dash(model: Model)
	local s = states[model]
	if not s or s.inAir or s.humanoid.PlatformStand then
		return
	end
	s.land:Stop(FADE_DASH)
	s.kickLand:Stop(FADE_DASH)
	s.dashEased = false
	s.dash:Play(FADE_DASH, 1, 1)
end

local function startLanding(s: State, track: AnimationTrack, fade: number)
	s.landing = track
	track:Play(fade, 1)
	s.landAt = os.clock()
	s.landEased = false
end

local function heightOf(s: State, models: { Instance }): number
	params.FilterDescendantsInstances = models
	local hit = Workspace:Raycast(s.root.Position, Vector3.new(0, -60, 0), params)
	if not hit then
		return math.huge
	end
	return s.root.Position.Y - hit.Position.Y - STAND_HEIGHT
end

-- The dust's size for this flat speed (nil: no dust).
local function dustScale(v: Vector3): number?
	local speed = Vector2.new(v.X, v.Z).Magnitude
	if speed < DUST_MIN_SPEED then
		return nil
	end
	local k = math.clamp((speed - DUST_MIN_SPEED) / (DUST_FULL_SPEED - DUST_MIN_SPEED), 0, 1)
	return DUST_MIN_SCALE + (1 - DUST_MIN_SCALE) * k
end

local function jumpDust(model: Model, floor: Vector3, v: Vector3, ring: number)
	local k = dustScale(v)
	if k then
		DashFx.dustRing(model, floor, ring * k, false, TAKEOFF_PUFF * k)
	end
end

RunService.Heartbeat:Connect(function()
	local models: { Instance } = {}
	for model in states do
		table.insert(models, model)
	end
	for model, s in states do
		if model.Parent ~= Workspace or s.humanoid.Parent ~= model or s.humanoid.Health <= 0 then
			detach(model)
			continue
		end
		if s.humanoid.PlatformStand then
			if s.inAir or s.squat.IsPlaying or s.kicking then
				s.inAir = false
				s.kicking = false
				s.kickAir:Stop(FADE_LAND)
				s.squat:Stop(FADE_LAND)
				s.arc:Stop(FADE_LAND)
			end
			if s.dash.IsPlaying then
				s.dash:Stop(FADE_LAND)
			end
			continue
		end
		local v = s.root.AssemblyLinearVelocity
		local h = heightOf(s, models)
		if not s.inAir and h > OFF_FLOOR then
			s.inAir = true
			s.v0 = if v.Y > TAKEOFF_VY then v.Y else EDGE_V0
			if JUMP_DUST.takeoff and v.Y > TAKEOFF_VY and h < math.huge then
				jumpDust(
					model,
					s.root.Position - Vector3.new(0, STAND_HEIGHT + h, 0),
					v,
					TAKEOFF_RING
				)
			end
			s.squat:Stop(FADE_ARC)
			s.land:Stop(FADE_ARC)
			s.kickLand:Stop(FADE_ARC)
			s.dash:Stop(FADE_ARC)
			s.arc:Play(FADE_ARC, 1, 0)
		elseif s.inAir and h < ON_FLOOR and v.Y <= 1 then
			s.inAir = false
			if JUMP_DUST.landing then
				jumpDust(
					model,
					s.root.Position - Vector3.new(0, STAND_HEIGHT + h, 0),
					v,
					LANDING_RING
				)
			end
			s.arc:Stop(FADE_LAND)
			-- anim-4 (owner: "the transition between fall and land is not smooth at all"): the arc's last pose IS the
			-- landing's first, so the landing starts at full weight (a running one eases down below).
			if not s.kicking then
				startLanding(s, s.land, FADE_LAND)
			end
		end
		if s.kicking then
			local t = s.kickAir.TimePosition
			if s.inAir and s.kickAir.IsPlaying and t >= s.kickAir.Length * 0.95 then
				s.kickAir:AdjustSpeed(0) -- hold the over-spin until the floor
			end
			if not s.inAir and (t >= KICK_STRIKE or not s.kickAir.IsPlaying) then
				s.kicking = false
				s.kickAir:Stop(FADE_KICK_LAND)
				startLanding(s, s.kickLand, FADE_KICK_LAND)
			end
		end
		if
			s.landing.IsPlaying
			and not s.landEased
			and s.landing.WeightTarget > LAND_RUN_WEIGHT
			and os.clock() - s.landAt >= LAND_RUN_HOLD
			and Vector2.new(v.X, v.Z).Magnitude > LAND_RUN_SPEED
		then
			s.landEased = true
			s.landing:AdjustWeight(LAND_RUN_WEIGHT, LAND_RUN_EASE)
		end
		if
			s.landing.IsPlaying
			and s.landing.WeightTarget > 0
			and s.landing.Length > 0
			and s.landing.TimePosition >= s.landing.Length - LAND_OUT
		then
			s.landing:Stop(LAND_OUT) -- anim-5 (owner: "the body snaps to the idle anim too fast")
		end
		if
			s.dash.IsPlaying
			and not s.dashEased
			and s.dash.WeightTarget > DASH_RUN_WEIGHT
			and s.dash.TimePosition >= DASH_SKID_END
			and Vector2.new(v.X, v.Z).Magnitude > LAND_RUN_SPEED
		then
			s.dashEased = true
			s.dash:AdjustWeight(DASH_RUN_WEIGHT, DASH_RUN_EASE)
		end
		if
			s.dash.IsPlaying
			and s.dash.WeightTarget > 0
			and s.dash.Length > 0
			and s.dash.TimePosition >= s.dash.Length - DASH_OUT
		then
			s.dash:Stop(DASH_OUT)
		end
		if s.inAir then
			local phase = math.clamp(0.5 * (1 - v.Y / s.v0), 0, 1)
			s.arc.TimePosition = phase * ArcClip.seconds * 0.999
		end
	end
end)

--- Is this character in the air (by the jump clips' own reading)?
function JumpAnims.inAir(model: Model): boolean
	local s = states[model]
	return s ~= nil and s.inAir
end

return JumpAnims
