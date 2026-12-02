--!strict
-- NOT IN USE (owner, 2026-11-25: "lets just remove this for now alongside the trails, ill think of something to
-- replace this at another time"). Speed.luau no longer calls it; kept here as the record of v1-v12.
-- GroundStreak - run effects at the feet (owner, 2026-11-25, from the Sonic boost board frames 3 and 4 and two foot
-- pictures in data/run_fx_refs/). History, all owner verdicts:
--   v1  one 1.8-stud glowing streak under the runner (library trails "12 fist trail (wind)" + "1 projectile trail")
--   v2  one streak PER LEG, much thinner; white metal-grinding sparks shot up from the floor
--   v3  streaks "a little thicker and even shorter, just right behind the foot"; sparks made a directional fan
--   v4  "not welded to the foot so it just goes away when i run": welded to the leg, particles LockedToPart
--   v5  "shouldnt be welded in the foot but rather right behind it": BEHIND studs behind the heel
--   v6  "constantly emitting ... right now it just bursts": fixed rate, longer-lived particles
--   v7-v10 a filled right-triangle of spikes and thick flames behind the heel
--   v11 (this) "lets just drop the triangle flames and just make them flowing sparks comming from behind your heels and
--       also in different angles like this /_|_\ ... thats just the area of where they are gonna be coming out, they
--       will all be flowing backwards from behind the heels ... left foot has some sparks going leftwards and right
--       goes rightwards"
--
-- So now, per foot (welded right behind the heel, as v5):
--   * the short floor STREAK (two flat Trails, kept from v3)
--   * FLOWING SPARKS: a steady stream of thin streak sparks, every one flowing BACKWARD from the heel, each emitter
--     point aimed back and tipped out to a different angle inside the /_|_\ fan seen from behind: from SPARK_LOW
--     degrees above the floor on one side, through straight up, to the other side. Each foot covers its own side of
--     the fan plus a little of the other (left foot leans left, right foot right). The sparks are locked to the foot
--     so they stream off it, drift UPWARD as they go ("theyll also be flowing up too") and fade. Blue-white, as the owner's foot pictures.
-- Everything shows from SpeedCam's LinesFrom share of top speed (like the speed lines).

local Workspace = game:GetService("Workspace")

local GroundStreak = {}

local CORE_TEX = "rbxassetid://9035707329"
local WIND_TEX = "rbxassetid://14050906710"
local CORE_WIDTH = 0.2 -- floor streak, studs across
local WIND_WIDTH = 0.55
local LIFE = 0.08 -- seconds each bit of a floor streak lasts
local LIFT = 0.08 -- studs above the floor
local BEHIND = 0.35 -- studs behind the heel
local FLOOR_REACH = 4 -- studs down from the leg to look for the floor
local LINES_FULL = 0.7 -- SpeedCam's lines value at top speed
local LEGS = { "Left Leg", "Right Leg" }

-- The spark fan, seen from behind the runner: angles measured from straight up, toward the foot's own side positive.
local SPARK_RATE = 240 -- sparks per second per foot while running
local SPARK_POINTS = 11 -- emitter directions per foot
local SPARK_OUT = 85 -- furthest out to the foot's own side, degrees from straight up (v12, owner: "i dont want them to go ONLY
-- up, they should fill all the space to the ground in a triangular area": was 60; 85 is just above the floor)
local SPARK_IN = 20 -- how far over to the OTHER side the foot's fan reaches
local SPARK_RISE = 1 -- how much each spark climbs/spreads for each stud it flows back
local DEEP_BLUE = Color3.fromRGB(40, 95, 255)
local PALE_BLUE = Color3.fromRGB(195, 230, 255)
local WHITE = Color3.new(1, 1, 1)

type SparkLook = {
	name: string,
	tex: string,
	share: number,
	life: { number },
	speed: { number },
	size: number,
	colour: ColorSequence,
	brightness: number,
}
local SPARK_LOOKS: { SparkLook } = {
	{
		name = "HeelSparks", -- Spec38, the hit's thin spark streak
		tex = "rbxassetid://16879836402",
		share = 0.65,
		life = { 0.25, 0.4 },
		speed = { 6, 10 },
		size = 0.22,
		colour = ColorSequence.new({
			ColorSequenceKeypoint.new(0, WHITE),
			ColorSequenceKeypoint.new(0.5, PALE_BLUE),
			ColorSequenceKeypoint.new(1, DEEP_BLUE),
		}),
		brightness = 6,
	},
	{
		name = "HeelSparksLong", -- Euphoric pack streak, longer and sharper
		tex = "rbxassetid://8121601945",
		share = 0.35,
		life = { 0.2, 0.3 },
		speed = { 8, 12 },
		size = 0.3,
		colour = ColorSequence.new({
			ColorSequenceKeypoint.new(0, PALE_BLUE),
			ColorSequenceKeypoint.new(1, WHITE),
		}),
		brightness = 5,
	},
}

type Spark = { e: ParticleEmitter, rate: number }
type Foot = {
	leg: BasePart,
	proxy: Part,
	trails: { Trail },
	sparks: { Spark },
}
type Streak = {
	feet: { Foot },
	params: RaycastParams,
}
local current: Streak? = nil
local currentRoot: BasePart? = nil

local function makeTrail(
	proxy: Part,
	name: string,
	tex: string,
	width: number,
	brightness: number
): Trail
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(-width / 2, 0, 0)
	a0.Parent = proxy
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(width / 2, 0, 0)
	a1.Parent = proxy
	local t = Instance.new("Trail")
	t.Name = name
	t.Texture = tex
	t.TextureMode = Enum.TextureMode.Stretch
	t.Lifetime = LIFE
	t.MinLength = 0.05
	t.FaceCamera = false
	t.LightEmission = 1
	t.LightInfluence = 0
	t.Brightness = brightness
	t.Color = ColorSequence.new(Color3.new(1, 1, 1))
	t.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.7, 0.75),
		NumberSequenceKeypoint.new(1, 0),
	})
	t.Enabled = false
	t.Attachment0 = a0
	t.Attachment1 = a1
	t.Parent = proxy
	return t
end

--- The flowing spark fan for one foot. `side` is -1 for the left foot, +1 for the right (the proxy's +X is the
--- runner's right, +Z is backward).
local function makeSparks(proxy: Part, side: number): { Spark }
	local list = {}
	for i = 1, SPARK_POINTS do
		local t = (i - 1) / math.max(SPARK_POINTS - 1, 1)
		-- From SPARK_IN over the other side to SPARK_OUT on this foot's side (degrees from straight up).
		local angle = math.rad(-SPARK_IN + (SPARK_IN + SPARK_OUT) * t)
		local out = Vector3.new(math.sin(angle) * side, math.cos(angle), 0) -- in the /_|_\ fan, seen from behind
		local dir = (Vector3.new(0, 0, 1) + out * SPARK_RISE).Unit -- flowing back, tipped out along `out`
		local point = Instance.new("Attachment")
		point.Name = "HeelSpark"
		-- Point the attachment's +Z (Back face) along `dir`.
		point.CFrame = CFrame.lookAt(Vector3.zero, -dir)
		point.Parent = proxy
		for _, look in SPARK_LOOKS do
			local e = Instance.new("ParticleEmitter")
			e.Name = look.name
			e.Texture = look.tex
			e.Rate = 0
			e.EmissionDirection = Enum.NormalId.Back
			e.SpreadAngle = Vector2.new(6, 6)
			e.Speed = NumberRange.new(look.speed[1], look.speed[2])
			e.Drag = 3
			e.Acceleration = Vector3.new(0, 3, 0) -- a slight drift up (was 10, which lifted the low ones off the floor)
			e.Lifetime = NumberRange.new(look.life[1], look.life[2])
			e.LockedToPart = true -- they stream off the foot and move with it
			e.Orientation = Enum.ParticleOrientation.VelocityParallel
			e.Rotation = NumberRange.new(90, 90) -- lays the upright spindle along its flight
			e.Squash = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1.5),
				NumberSequenceKeypoint.new(1, 0.6),
			})
			e.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, look.size * 0.4),
				NumberSequenceKeypoint.new(0.25, look.size, look.size * 0.25),
				NumberSequenceKeypoint.new(1, 0),
			})
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0),
				NumberSequenceKeypoint.new(0.7, 0.15),
				NumberSequenceKeypoint.new(1, 1),
			})
			e.LightEmission = 1
			e.LightInfluence = 0
			e.Brightness = look.brightness
			e.Color = look.colour
			e.Parent = point
			table.insert(list, { e = e, rate = SPARK_RATE * look.share / SPARK_POINTS })
		end
	end
	return list
end

local function build(root: BasePart): Streak?
	local character = root.Parent
	if not character then
		return nil
	end
	local feet = {}
	local skip: { Instance } = { character }
	for index, legName in LEGS do
		local leg = character:FindFirstChild(legName)
		if leg and leg:IsA("BasePart") then
			local proxy = Instance.new("Part")
			proxy.Name = "StudyGroundStreak"
			proxy.Anchored = false
			proxy.Massless = true
			proxy.CanCollide = false
			proxy.CanQuery = false
			proxy.CanTouch = false
			proxy.Transparency = 1
			proxy.Size = Vector3.new(0.1, 0.1, 0.1)
			-- Right behind the heel, riding the foot (the leg's +Z is backward; half its depth reaches the heel).
			proxy.CFrame = leg.CFrame
				* CFrame.new(0, -leg.Size.Y / 2 + LIFT, leg.Size.Z / 2 + BEHIND)
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = leg
			weld.Part1 = proxy
			weld.Parent = proxy
			local trails = {
				makeTrail(proxy, "GroundStreakWind", WIND_TEX, WIND_WIDTH, 3),
				makeTrail(proxy, "GroundStreakCore", CORE_TEX, CORE_WIDTH, 5),
			}
			local sparks = makeSparks(proxy, if index == 1 then -1 else 1)
			proxy.Parent = character
			table.insert(feet, { leg = leg, proxy = proxy, trails = trails, sparks = sparks })
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	return { feet = feet, params = params }
end

--- One frame: `strength` is SpeedCam's speed-line value (0-0.7).
function GroundStreak.update(strength: number, root: BasePart?)
	if root ~= currentRoot then
		if current then
			for _, foot in current.feet do
				foot.proxy:Destroy()
			end
		end
		current = if root then build(root) else nil
		currentRoot = root
	end
	local s = current
	if not s or not root then
		return
	end
	local k = math.clamp(strength / LINES_FULL, 0, 1)
	local fade = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1 - (0.3 + 0.6 * k)),
		NumberSequenceKeypoint.new(0.6, 1 - (0.15 + 0.4 * k)),
		NumberSequenceKeypoint.new(1, 1),
	})
	for _, foot in s.feet do
		local on = k > 0.01 and foot.leg.Parent ~= nil
		-- The proxy rides the foot; the floor check only decides whether the foot is down (a jump: nothing).
		local hit = Workspace:Raycast(foot.leg.Position, Vector3.new(0, -FLOOR_REACH, 0), s.params)
		if not hit then
			on = false
		end
		for _, t in foot.trails do
			t.Enabled = on
			t.Transparency = fade
		end
		-- A steady stream: a fixed rate while running, written only when it changes.
		for _, spark in foot.sparks do
			local rate = if on then spark.rate else 0
			if math.abs(spark.e.Rate - rate) > 0.01 then
				spark.e.Rate = rate
			end
		end
	end
end

return GroundStreak
