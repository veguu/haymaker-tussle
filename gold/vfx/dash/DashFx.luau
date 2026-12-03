--!strict
-- DashFx - piece 4: the Q dash's VFX, built ONE LAYER AT A TIME (owner rule: each layer approved alone in Play).
--
-- Layer 1, WIND STREAKS (build dashfx-1): the owner's reference is RSB Studios "NEW dash VFX" (xMybWUghySg, vault VFX
-- Reference Library "Dash pose"): thin white wavy lines streaming behind the body and legs, two to three body lengths,
-- fading out. Owner picks: "Wind streaks (Recommended)" as the first layer, texture "C study Trail" (Config.Vfx.Trail:
-- a bright centre line with faint thin lines round it) from the library board (art/out/dash_streak_board.jpg). Briefly
-- asked for a "sonic boom" instead, then: "actually nvm, rsb is fine".
--
-- Five Trails on the dasher's body (torso, both arms, both legs), each a thin upright band between two attachments,
-- so it streams out horizontally behind the body while the dash moves it. On from the press for ON_SECONDS (the burst
-- and its fade), then off; what is already drawn fades over LIFETIME. Only the dasher's own client shows it for now.

local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local DashFx = {}

-- Which layers show. A new layer is judged ALONE (owner rule), then they all go on together.
-- dashfx-3: streaks APPROVED on dashfx-2 ("Looks good"); off while the foot puff is judged.
-- dashfx-12: streaks (dashfx-2) and dust (dashfx-11) approved together ("Looks good"). dashfx-13: both off while the
-- after-images are judged alone.
local SHOW = { streaks = true, puff = true, ghosts = true } -- dashfx-17: all three approved, together

-- Layer 3, AFTER-IMAGES (dashfx-13, owner pick "Dash after-images (Recommended)"): from the RSB reference, faded copies
-- of the body left along the dash path, in the body's own colours. Built like the main game's dash ghosts
-- (src/client/Fx/DashFx.luau): sets of plain copies of the visible parts (no clothes textures, face or joints), made
-- once per character and reused; every GHOST_EVERY s through the burst one set is stamped where the body is, shown
-- GHOST_SHOW_DELAY later (the body is clear of it by then) at GHOST_START transparency and faded out over GHOST_LIFE.
local GHOST_EVERY = 0.06
local GHOST_FOR = 0.26 -- s of stamping from the press (the burst)
local GHOST_SHOW_DELAY = 0.04
local GHOST_START = 0.55
local GHOST_LIFE = 0.3
local GHOST_SETS = 6
local GHOST_PARK = CFrame.new(0, -10000, 0)
-- dashfx-16 (owner on dashfx-15: "i think the after images should only show at a certain speed, looks weird when they
-- show up when ur standing still"): a stamp is made only while the body moves at least GHOST_MIN_SPEED (flat). Measured:
-- a dash from a standstill peaks ~70 studs/s, from a full run ~155, so a standing dash leaves none.
local GHOST_MIN_SPEED = 90

-- Layer 2, FOOT PUFF (owner pick "Foot puff (Recommended)"): from the RSB reference, dust at the feet on the push-off
-- and where the lead foot plants into the skid. dashfx-3 used the game's SwirlPuff: "i dont like the puff, can you check
-- our library for smt good". dashfx-4: the owner's pick from the library board (art/out/dash_dust_board.jpg), "16 Yona
-- Smoke2 4x4" (Yona pack, Electricity Impact, a 4 x 4 flipbook of drawn puffs bursting into wisps). The pack fires 12 dark
-- puffs at 169 studs/s with Drag 10; here they are pale and unlit (our white palette), fewer, kicked out along the floor:
-- back and to the sides at the push-off, forward and to the sides at the skid.
local PUFF_TEXTURE = "rbxassetid://13568844574"
local PUFF_COUNT = 6
local PUFF_SIZE = NumberRange.new(1.6, 2.4)
local PUFF_LIFE = NumberRange.new(0.6, 0.9)
local PUFF_SPEED = NumberRange.new(18, 30)
local PUFF_DRAG = 8
local PUFF_COLOUR = Color3.fromRGB(240, 242, 245)
local PUFF_LIFT = 0.7 -- studs above the floor
local ROOT_TO_FLOOR = 3
local PUFF_BEHIND = 0.6 -- studs behind the root for the push-off puff
local SKID_AT = 23 / 60 -- s from the press: DashLunge's lead foot plants at f24

-- dashfx-18 (owner 2026-11-28: "get rid of all our blender made vfx, should focus just on our library"): Config.Vfx.Trail
-- was our own Blender texture; now the studied library's slash-blue wind trail (board pick "T8 slash-blue wind").
local TEXTURE = "rbxassetid://14050906710"
local LIFETIME = 0.16 -- s each bit of streak lasts: at ~140 studs/s burst speed that is ~2-3 body lengths
local ON_SECONDS = 0.3 -- s the streaks draw from the press (Dash.HoldSeconds 0.08 + FadeSeconds 0.12, a little more)
-- dashfx-2 (first look in Play: thick solid white bands, the texture's thin lines washed out): thinner bands,
-- less glow, so each streak reads as a line.
local BRIGHTNESS = 2
-- part name, height on the part (studs from its centre), band width (studs)
local STREAKS: { { any } } = {
	{ "Torso", 0.4, 0.22 },
	{ "Right Arm", -0.6, 0.12 },
	{ "Left Arm", -0.6, 0.12 },
	{ "Right Leg", -0.5, 0.16 },
	{ "Left Leg", -0.5, 0.16 },
}

local function makeTrail(part: BasePart, height: number, width: number): Trail
	local a0 = Instance.new("Attachment")
	a0.Name = "DashStreakTop"
	a0.Position = Vector3.new(0, height + width / 2, 0)
	a0.Parent = part
	local a1 = Instance.new("Attachment")
	a1.Name = "DashStreakBottom"
	a1.Position = Vector3.new(0, height - width / 2, 0)
	a1.Parent = part
	local trail = Instance.new("Trail")
	trail.Name = "DashStreak"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Texture = TEXTURE
	trail.TextureMode = Enum.TextureMode.Stretch
	trail.Lifetime = LIFETIME
	trail.MinLength = 0.05
	trail.FaceCamera = true
	trail.LightEmission = 1
	trail.Brightness = BRIGHTNESS
	trail.Color = ColorSequence.new(Color3.new(1, 1, 1))
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(0.6, 0.5),
		NumberSequenceKeypoint.new(1, 1),
	})
	trail.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(1, 0.35),
	})
	trail.Enabled = false
	trail.Parent = part
	return trail
end

local trailsOf: { [Model]: { Trail } } = setmetatable({}, { __mode = "k" }) :: any
local tokenOf: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

local function trails(model: Model): { Trail }
	local list = trailsOf[model]
	if list and #list > 0 and list[1].Parent then
		return list
	end
	list = {}
	for _, spec in STREAKS do
		local part = model:FindFirstChild(spec[1])
		if part and part:IsA("BasePart") then
			table.insert(list, makeTrail(part, spec[2], spec[3]))
		end
	end
	trailsOf[model] = list
	return list
end

local function puffAt(position: Vector3, toward: Vector3)
	local flat = Vector3.new(toward.X, 0, toward.Z)
	if flat.Magnitude < 1e-3 then
		flat = Vector3.new(0, 0, -1)
	end
	local holder = Instance.new("Attachment")
	holder.Name = "DashPuff"
	-- the attachment faces `toward`; the puffs go out of its Front face, fanned sideways and a little up
	holder.WorldCFrame = CFrame.lookAt(
		position + Vector3.new(0, PUFF_LIFT, 0),
		position + Vector3.new(0, PUFF_LIFT, 0) + flat
	)
	holder.Parent = Workspace.Terrain
	local dust = Instance.new("ParticleEmitter")
	dust.Texture = PUFF_TEXTURE
	dust.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	dust.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	dust.FlipbookBlendFrames = true
	dust.Orientation = Enum.ParticleOrientation.FacingCamera
	dust.EmissionDirection = Enum.NormalId.Front
	dust.SpreadAngle = Vector2.new(15, 70)
	dust.Lifetime = PUFF_LIFE
	dust.Speed = PUFF_SPEED
	dust.Drag = PUFF_DRAG
	dust.Rotation = NumberRange.new(-180, 180)
	dust.RotSpeed = NumberRange.new(0)
	dust.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, PUFF_SIZE.Min),
		NumberSequenceKeypoint.new(1, PUFF_SIZE.Max),
	})
	dust.Color = ColorSequence.new(PUFF_COLOUR)
	dust.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.05, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	dust.LightEmission = 0
	dust.LightInfluence = 0
	dust.Rate = 0
	dust.Enabled = false
	dust.Parent = holder
	dust:Emit(PUFF_COUNT)
	task.delay(PUFF_LIFE.Max + 0.2, function()
		holder:Destroy()
	end)
end

local function onFloor(model: Model): boolean
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.FloorMaterial ~= Enum.Material.Air
end

-- dashfx-5 (owner on dashfx-4: "i dont think the landing should have smoke. if you want though, you can add a small ring
-- dust around the legs that quickly dissappear, dont think it needs to be a flipbook though just regular clouds that
-- take the color of whatever youre standing on"): the skid gets no smoke; instead a RING of plain cloud puffs (a single
-- soft cloud image from the library: cyncxx explosions "smoke") pushed out round the legs along the floor, coloured
-- like the floor under the feet and lit like it, gone in about a third of a second.
local RING_TEXTURE = "rbxassetid://1084987899"
-- dashfx-6 (owner on dashfx-5: "its a little too thick, i want it to be an actual ring but just around the legs.
-- shouldnt bee too thick and should just be comprised of a bunch of little dust clouds"): many more, much smaller
-- puffs, all at the same distance round the legs, drifting out only a little and all at the same speed, so they keep
-- a thin ring shape.
-- dashfx-7 (owner on dashfx-6: "its too small, its be wide enough to be around both legs at the start and then slightly
-- expand. also, i dont want it to be in a perfect ring shape cuz it looks unnatural. also its a bit hard to see right
-- now"): wider (round both legs), expanding ~1 stud; each puff's angle, distance, height, size and speed varied so the
-- ring is ragged, not a perfect circle; lighter than the floor (RING_LIGHTEN of the way to white) and more opaque.
-- dashfx-8 (owner on dashfx-7: "i dont want it to move so fast, and also the individual dust should be darker and also
-- smaller"): slower drift (same ~1 stud spread, reached gently), a little longer life, smaller puffs (more of them so
-- the ring stays full), and DARKER than the floor instead of lighter.
-- dashfx-9 (owner on dashfx-8: "its too dark now, also the ring itsself is too big, i just want it to be BARELY big
-- enough to cover both legs. also i want it to follow your legs so that the dust doesnt get left behind when you run. it
-- should stop following your legs after the dash anim finishes though"): a little darker than the floor only; the ring
-- starts just outside both legs; the puffs ride on the root (LockedToPart) and their lives end before DashLunge does
-- (0.83 s from the press; the ring starts at the skid, 0.38 s), so nothing is left following after the clip.
-- dashfx-10 (owner on dashfx-9: "i think its a little misplaced, should be directly under the center of the torso, or
-- between the 2 legs. also its just a little too small rn and a little too dark"): centred under the root, a bit wider,
-- slightly LIGHTER than the floor (RING_TINT toward white).
local RING_COUNT = 36
local RING_START = 1.6 -- studs out from under the torso (dashfx-11, owner on dashfx-10: "a little bigger")
local RING_START_JITTER = 0.12 -- +- studs
local RING_ANGLE_JITTER = 0.45 -- share of the gap between neighbours
local RING_SPEED = NumberRange.new(1.1, 1.8)
local RING_DRAG = 3
local RING_LIFE = NumberRange.new(0.32, 0.42) -- ends before the clip: 0.38 + 0.42 < 0.83
local RING_LIFT = NumberRange.new(0.15, 0.5)
local RING_SIZE = { 0.28, 0.5 } -- studs, start and end before the per-puff scale (drawn twice this across)
local RING_SCALE = NumberRange.new(0.75, 1.35)
local RING_TINT = 0.1 -- share of the way from the floor colour to white

local floorParams = RaycastParams.new()
floorParams.FilterType = Enum.RaycastFilterType.Exclude

local function floorColour(model: Model, from: Vector3): Color3
	floorParams.FilterDescendantsInstances = { model }
	local hit = Workspace:Raycast(from, Vector3.new(0, -6, 0), floorParams)
	if not hit then
		return Color3.fromRGB(150, 150, 150)
	end
	if hit.Instance == Workspace.Terrain then
		return Workspace.Terrain:GetMaterialColor(hit.Material)
	end
	local part = hit.Instance
	return if part:IsA("BasePart") then part.Color else Color3.fromRGB(150, 150, 150)
end

-- `start`: studs out from the centre (default RING_START). `follow`: ride on the root (the dash skid) or stay on the floor
-- where it was made (the jump take-off: the body leaves the floor).
local function dustRing(
	model: Model,
	root: BasePart,
	centre: Vector3,
	start: number?,
	follow: boolean?,
	puffScale: number?
)
	local ringStart = start or RING_START
	local grow = puffScale or 1
	local anchor: Instance = if follow == false then Workspace.Terrain else root
	local colour =
		floorColour(model, centre + Vector3.new(0, 2, 0)):Lerp(Color3.new(1, 1, 1), RING_TINT)
	local holder = Instance.new("Attachment")
	holder.Name = "DashDustRing"
	holder.Parent = anchor
	holder.WorldPosition = centre
	local spin = math.random() * math.pi * 2
	for i = 1, RING_COUNT do
		local step = math.pi * 2 / RING_COUNT
		local angle = spin + (i - 1) * step + (math.random() * 2 - 1) * RING_ANGLE_JITTER * step
		local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local reach = ringStart + (math.random() * 2 - 1) * RING_START_JITTER
		local lift =
			Vector3.new(0, RING_LIFT.Min + math.random() * (RING_LIFT.Max - RING_LIFT.Min), 0)
		local scale = RING_SCALE.Min + math.random() * (RING_SCALE.Max - RING_SCALE.Min)
		local point = Instance.new("Attachment")
		point.Parent = anchor
		point.WorldCFrame =
			CFrame.lookAt(centre + out * reach + lift, centre + out * (reach + 1) + lift)
		local dust = Instance.new("ParticleEmitter")
		dust.Texture = RING_TEXTURE
		dust.LockedToPart = follow ~= false -- rides with the body through the skid
		dust.Orientation = Enum.ParticleOrientation.FacingCamera
		dust.EmissionDirection = Enum.NormalId.Front
		dust.SpreadAngle = Vector2.new(0, 0)
		dust.Lifetime = RING_LIFE
		dust.Speed = RING_SPEED
		dust.Drag = RING_DRAG
		dust.Rotation = NumberRange.new(-180, 180)
		dust.RotSpeed = NumberRange.new(-40, 40)
		dust.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, RING_SIZE[1] * scale * grow),
			NumberSequenceKeypoint.new(1, RING_SIZE[2] * scale * grow),
		})
		dust.Color = ColorSequence.new(colour)
		dust.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.02),
			NumberSequenceKeypoint.new(0.55, 0.25),
			NumberSequenceKeypoint.new(1, 1),
		})
		dust.LightEmission = 0
		dust.LightInfluence = 1 -- lit like the floor it came off
		dust.Rate = 0
		dust.Enabled = false
		dust.Parent = point
		dust:Emit(1)
		task.delay(RING_LIFE.Max + 0.2, function()
			point:Destroy()
		end)
	end
	task.delay(RING_LIFE.Max + 0.2, function()
		holder:Destroy()
	end)
end

local function puffs(model: Model)
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local floor = root.Position - Vector3.new(0, ROOT_TO_FLOOR, 0)
	local look = root.CFrame.LookVector
	puffAt(floor - look * PUFF_BEHIND, -look)
	task.delay(SKID_AT, function()
		if not root.Parent or not onFloor(model) then
			return
		end
		dustRing(model, root, root.Position - Vector3.new(0, ROOT_TO_FLOOR, 0))
	end)
end

-- dashfx-14 (owner on dashfx-13: "clothes are not there and also the limbs have a weird lego texture thing"): a set is
-- now a copy of the WHOLE character model (Humanoid, Shirt, Pants, BodyColors, face, accessories kept), so R6 clothing
-- draws on it; joints, scripts, sounds and effects are stripped, every part anchored and posed on its own, surfaces
-- smooth. The face and clothes fade with the parts (decals tweened too).
type GhostSet = { parts: { BasePart }, sources: { BasePart }, decals: { Decal }, model: Model }
local ghostsOf: { [Model]: { sets: { GhostSet }, next: number, holder: Folder } } = setmetatable(
	{},
	{ __mode = "k" }
) :: any

local STRIP = {
	"ControllerManager",
	"ControllerBase",
	"ControllerSensor",
	"JointInstance",
	"WeldConstraint",
	"LuaSourceContainer",
	"Sound",
	"ParticleEmitter",
	"Trail",
	"Beam",
	"Attachment",
	"ForceField",
	"Animator",
	"BillboardGui",
	"Highlight",
}

local function makeSet(model: Model, holder: Folder): GhostSet?
	local was = model.Archivable
	model.Archivable = true
	local ok, copy = pcall(function(): Model
		return model:Clone()
	end)
	model.Archivable = was
	if not ok or not copy then
		return nil
	end
	-- pair copy parts with the originals by their path inside the model, before anything is removed
	local byPath: { [string]: BasePart } = {}
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			byPath[item:GetFullName():sub(#model:GetFullName() + 1)] = item
		end
	end
	local pairsList: { { BasePart } } = {}
	for _, item in copy:GetDescendants() do
		if item:IsA("BasePart") then
			local source = byPath[item:GetFullName():sub(#copy:GetFullName() + 1)]
			if source then
				table.insert(pairsList, { item, source })
			end
		end
	end
	for _, item in copy:GetDescendants() do
		for _, class in STRIP do
			if item:IsA(class) then
				item:Destroy()
				break
			end
		end
	end
	local humanoid = copy:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		humanoid.EvaluateStateMachine = false
		humanoid.RequiresNeck = false
	end
	local set: GhostSet = { parts = {}, sources = {}, decals = {}, model = copy }
	for _, pair in pairsList do
		local part, source = pair[1], pair[2]
		if source.Name == "HumanoidRootPart" or source.Transparency >= 0.9 then
			part.Transparency = 1
			part.Anchored = true
			part.CanCollide = false
			continue
		end
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Massless = true
		for _, face in Enum.NormalId:GetEnumItems() do
			(part :: any)[face.Name .. "Surface"] = Enum.SurfaceType.Smooth
		end
		part.Transparency = 1
		part.CFrame = GHOST_PARK
		table.insert(set.parts, part)
		table.insert(set.sources, source)
	end
	for _, item in copy:GetDescendants() do
		if item:IsA("Decal") then
			item.Transparency = 1
			table.insert(set.decals, item)
		end
	end
	copy.Name = "Ghost"
	copy.Parent = holder
	return set
end

local function ghostKit(model: Model)
	local kit = ghostsOf[model]
	if kit and kit.holder.Parent then
		return kit
	end
	local holder = Instance.new("Folder")
	holder.Name = "StudyDashGhosts"
	holder.Parent = Workspace
	model.Destroying:Connect(function()
		holder:Destroy()
	end)
	local sets = {}
	for _ = 1, GHOST_SETS do
		local set = makeSet(model, holder)
		if set then
			table.insert(sets, set)
		end
	end
	kit = { sets = sets, next = 1, holder = holder }
	ghostsOf[model] = kit
	return kit
end

local fadeInfo = TweenInfo.new(GHOST_LIFE, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

local function stampGhost(model: Model)
	local kit = ghostKit(model)
	local set = kit.sets[kit.next]
	if not set then
		return
	end
	kit.next = kit.next % #kit.sets + 1
	for i, part in set.parts do
		local source = set.sources[i]
		part.Transparency = 1
		if source.Parent then
			part.Size = source.Size
			part.CFrame = source.CFrame
		else
			part.CFrame = GHOST_PARK
		end
	end
	task.delay(GHOST_SHOW_DELAY, function()
		for _, part in set.parts do
			part.Transparency = GHOST_START
			TweenService:Create(part, fadeInfo, { Transparency = 1 }):Play()
		end
		for _, decal in set.decals do
			decal.Transparency = GHOST_START
			TweenService:Create(decal, fadeInfo, { Transparency = 1 }):Play()
		end
	end)
end

local function ghosts(model: Model)
	local t = 0
	while t <= GHOST_FOR + 1e-6 do
		task.delay(t, function()
			local root = model:FindFirstChild("HumanoidRootPart")
			if not model.Parent or not root or not root:IsA("BasePart") then
				return
			end
			local v = root.AssemblyLinearVelocity
			if Vector3.new(v.X, 0, v.Z).Magnitude >= GHOST_MIN_SPEED then
				stampGhost(model)
			end
		end)
		t += GHOST_EVERY
	end
end

--- The dash fired on this character: the wind streaks draw for ON_SECONDS; the foot puffs; the after-images.
function DashFx.burst(model: Model)
	if SHOW.ghosts then
		ghosts(model)
	end
	if SHOW.puff then
		puffs(model)
	end
	if not SHOW.streaks then
		return
	end
	local list = trails(model)
	local token = (tokenOf[model] or 0) + 1
	tokenOf[model] = token
	for _, trail in list do
		trail:Clear()
		trail.Enabled = true
	end
	task.delay(ON_SECONDS, function()
		if tokenOf[model] ~= token then
			return
		end
		for _, trail in list do
			trail.Enabled = false
		end
	end)
end

--- The approved dust ring, for other moves (the jump). `floor`: the floor point under the body.
function DashFx.dustRing(
	model: Model,
	floor: Vector3,
	start: number?,
	follow: boolean?,
	puffScale: number?
)
	local root = model:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		dustRing(model, root, floor, start, follow, puffScale)
	end
end

return DashFx
