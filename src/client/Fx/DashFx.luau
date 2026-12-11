--!strict
-- DashFx - what a dash looks like: short-lived after-images of the body as it looks, left along the path, thin speed lines
-- trailing off it, streaks of wind peeling away and a puff of dust at the feet. All of it is Trails,
-- particles and faded copies of the character's own parts. Decoration on this client only: nothing here
-- can collide, block a ray or affect gameplay.
--
-- HOW IT'S BUILT. Each character gets one kit the first time it dashes, kept until it's gone: the
-- Trails and emitters sit on its root part, switched on for the length of a dash. The after-images are
-- a few sets of copies of its visible parts, made once and reused: every DashGhostEvery seconds the
-- oldest set is moved to where the body is right now, then fades. So a dash creates no new instances
-- after the first. One Heartbeat connection runs all of it and disconnects when nothing is showing.
--
-- Far from the camera it does less: past DashGhostRange no after-images, past DashFxRange nothing.
-- Touch devices get fewer lines, streaks and after-image parts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)

local cfg = GameConfig.Effects

local DashFx = {}

local FxKit = require(script.Parent.FxKit)

local WHITE = Color3.new(1, 1, 1)
local PALE = Color3.fromRGB(240, 242, 245)
-- A dash is coloured by how charged it is: white for a tap, through pale gold, to a bright neon orange
-- at full. Even the full colour stays light, so it glows rather than going dark.
-- HEAD is where a line or streak starts and what an after-image is when it appears; TAIL is what each
-- fades to.
local COOL_TAIL = Color3.fromRGB(208, 211, 216)
local WARM_HEAD = Color3.fromRGB(255, 255, 255)
local WARM_TAIL = Color3.fromRGB(224, 227, 232)
local HOT_HEAD = Color3.fromRGB(255, 255, 255)
local HOT_TAIL = Color3.fromRGB(238, 240, 244)
local STREAK_TEXTURE = FxKit.Tex.Needle -- the plain white spike, laid along its flight
local DUST_TEXTURE = FxKit.Tex.SwirlPuff -- flipbook, 4 x 4: one drawn puff, upright, played once
-- The puff (the owner's pick, 2026-11-22: "One puff"). A particle is drawn twice its Size across, and the
-- puff's foot is PUFF_FOOT of the image below its middle, so the emitter sits that far above the floor.
local PUFF_SIZE = 2.75 -- the image is 5.5 studs across; the swirl at its biggest about 4
local PUFF_SECONDS = 0.9 -- the reference plays in 0.93 s
local PUFF_FOOT = 0.378
local ROOT_TO_FLOOR = 3 -- R6: the root's middle is 3 studs above the soles
local PARK = CFrame.new(0, -1000, 0)
-- Where each speed line leaves the body, in the root's space (R6: the torso is 2 wide and 2 tall round the
-- root, the legs hang below it): four on the back of the torso, then one at the top of each leg.
local LINE_SEATS = {
	Vector3.new(-0.7, 0.65, 0),
	Vector3.new(0.6, 0.2, 0),
	Vector3.new(-0.3, -0.4, 0),
	Vector3.new(0.75, -0.8, 0),
	Vector3.new(-0.5, -1.5, 0),
	Vector3.new(0.5, -1.8, 0),
}
local LINE_BEHIND = 0.55 -- studs behind the root's middle: just off the torso's back face
local FIRST_GHOST_DELAY = 0.03
local GHOST_SHOW_DELAY = 0.045 -- at dash speed the body is about 4 studs clear by then
local QUALITY = if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	then 0.6
	else 1

type Ghost = {
	parts: { BasePart },
	pictures: { Decal }, -- the face and any other picture on the copies: they fade with the parts
	sources: { BasePart },
	bornAt: number,
	live: boolean,
}

type Kit = {
	root: BasePart,
	trails: { Trail },
	streaks: ParticleEmitter,
	dust: ParticleEmitter,
	charge: ParticleEmitter,
	head: Color3,
	tail: Color3,
	ghosts: { Ghost },
	ghostSources: number,
	holder: Folder?,
	nextGhost: number,
	nextGhostAt: number,
	ghosting: boolean,
	endsAt: number,
	running: boolean,
}

local kits: { [Model]: Kit } = setmetatable({}, { __mode = "k" }) :: any
local live: { Kit } = {}
local connection: RBXScriptConnection? = nil
local random = Random.new()

-- The two colours of a dash this charged, 0 to 1.
local function coloursFor(power: number): (Color3, Color3)
	local share = math.clamp(power, 0, 1)
	if share <= 0.5 then
		return WHITE:Lerp(WARM_HEAD, share * 2), COOL_TAIL:Lerp(WARM_TAIL, share * 2)
	end
	return WARM_HEAD:Lerp(HOT_HEAD, share * 2 - 1), WARM_TAIL:Lerp(HOT_TAIL, share * 2 - 1)
end

local function attachmentAt(root: BasePart, name: string, offset: Vector3): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Position = offset
	attachment.Parent = root
	return attachment
end

-- One speed line: a thin ribbon that always faces the camera, tapering to nothing behind the body.
local function lineTrail(
	root: BasePart,
	x: number,
	y: number,
	width: number,
	seconds: number
): Trail
	local top = attachmentAt(root, "HT_DashLineA", Vector3.new(x, y + width / 2, LINE_BEHIND))
	local bottom = attachmentAt(root, "HT_DashLineB", Vector3.new(x, y - width / 2, LINE_BEHIND))
	local trail = Instance.new("Trail")
	trail.Name = "HT_DashLine"
	trail.Attachment0 = top
	trail.Attachment1 = bottom
	trail.FaceCamera = true
	trail.Lifetime = seconds
	trail.MinLength = 0.05
	trail.Color = ColorSequence.new(WHITE, COOL_TAIL)
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.6, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	trail.WidthScale = NumberSequence.new(1, 0.15)
	trail.LightEmission = 1
	trail.LightInfluence = 0
	trail.Enabled = false
	trail.Parent = root
	return trail
end

local function buildKit(root: BasePart): Kit
	local trails: { Trail } = {}
	-- The lines leave the BACK of the torso, and the last ones the tops of the legs: never the head, and never
	-- wider than the body. The first build spread ten of them from the feet to above the head and out past the
	-- arms (the owner, 2026-12-05: "the trail lines are too much. should be connected to the torso and maybe the
	-- upper legs but definitely not the head. and also they poke out of the front").
	local count = math.clamp(math.floor(cfg.DashLineCount * QUALITY + 0.5), 3, #LINE_SEATS)
	for index = 1, count do
		local seat = LINE_SEATS[index]
		local width = cfg.DashLineWidth * (0.7 + random:NextNumber() * 0.6)
		local seconds = cfg.DashLineSeconds * (0.7 + random:NextNumber() * 0.6)
		table.insert(trails, lineTrail(root, seat.X, seat.Y, width, seconds))
	end

	-- Streaks of wind peeling off the body: sprites squashed thin and laid along the way they fly.
	local streaks = Instance.new("ParticleEmitter")
	streaks.Name = "HT_DashStreaks"
	streaks.Texture = STREAK_TEXTURE
	streaks.Orientation = Enum.ParticleOrientation.VelocityParallel
	streaks.EmissionDirection = Enum.NormalId.Back
	streaks.Rate = cfg.DashStreakRate * QUALITY
	streaks.Lifetime = NumberRange.new(0.18, 0.34)
	streaks.Speed = NumberRange.new(24, 44)
	streaks.SpreadAngle = Vector2.new(12, 12)
	streaks.Drag = 2
	streaks.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.4),
		NumberSequenceKeypoint.new(1, 0.4),
	})
	-- A negative squash stretches the sprite along its flight; a positive one stands it on end.
	streaks.Squash = NumberSequence.new(-cfg.DashStreakSquash)
	streaks.Color = ColorSequence.new(WHITE, COOL_TAIL)
	streaks.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(0.7, 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	streaks.LightEmission = 1
	streaks.LightInfluence = 0
	streaks.Brightness = 2
	streaks.Enabled = false
	streaks.Parent = root

	-- One puff of dust standing where the dash starts. It is a drawn flipbook: it never spins, grows or fades.
	local feet = attachmentAt(
		root,
		"HT_DashFeet",
		Vector3.new(0, -ROOT_TO_FLOOR + 2 * PUFF_SIZE * PUFF_FOOT, 0.6)
	)
	local dust = Instance.new("ParticleEmitter")
	dust.Name = "HT_DashDust"
	dust.Texture = DUST_TEXTURE
	dust.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	dust.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	dust.FlipbookBlendFrames = false -- the drawings swap; cross-fading shows two of them as ghosts
	dust.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp -- upright: its foot stays on the floor
	dust.Lifetime = NumberRange.new(PUFF_SECONDS)
	dust.Speed = NumberRange.new(0)
	dust.Rotation = NumberRange.new(0)
	dust.RotSpeed = NumberRange.new(0)
	dust.Size = NumberSequence.new(PUFF_SIZE)
	dust.Color = ColorSequence.new(PALE)
	dust.Transparency = NumberSequence.new(0)
	dust.LightEmission = 0
	dust.LightInfluence = 0 -- flat white as drawn, in sun and in shade
	dust.Rate = 0
	dust.Enabled = false
	dust.Parent = feet

	-- Sparks drawn up off the floor while a dash is being charged, thicker and hotter as it builds.
	local charge = Instance.new("ParticleEmitter")
	charge.Name = "HT_DashCharge"
	charge.Texture = STREAK_TEXTURE
	charge.Orientation = Enum.ParticleOrientation.VelocityParallel
	charge.EmissionDirection = Enum.NormalId.Top
	charge.Lifetime = NumberRange.new(0.2, 0.4)
	charge.Speed = NumberRange.new(8, 18)
	charge.SpreadAngle = Vector2.new(55, 55)
	charge.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.9),
		NumberSequenceKeypoint.new(1, 0.2),
	})
	charge.Squash = NumberSequence.new(-2)
	charge.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	charge.LightEmission = 1
	charge.LightInfluence = 0
	charge.Brightness = 2
	charge.Rate = 0
	charge.Enabled = false
	charge.Parent = attachmentAt(root, "HT_DashChargeAt", Vector3.new(0, -cfg.FootDrop + 0.3, 0))

	return {
		root = root,
		trails = trails,
		streaks = streaks,
		dust = dust,
		charge = charge,
		head = WHITE,
		tail = COOL_TAIL,
		ghosts = {},
		ghostSources = 0,
		holder = nil,
		nextGhost = 1,
		nextGhostAt = 0,
		ghosting = false,
		endsAt = 0,
		running = false,
	}
end

-- The parts an after-image copies: everything visible on the body, hair and hats included.
local function sourcesOf(character: Model, root: BasePart): { BasePart }
	local limit = math.max(6, math.floor(cfg.DashGhostMaxParts * QUALITY + 0.5))
	local list: { BasePart } = {}
	for _, item in character:GetDescendants() do
		if #list >= limit then
			break
		end
		if
			item:IsA("BasePart")
			and item ~= root
			and item.Transparency < 0.9
			and item.Archivable
		then
			table.insert(list, item)
		end
	end
	return list
end

-- What a copy keeps from the part it copies: its mesh and its pictures (the face). Everything else inside it
-- (joints, attachments, sounds, emitters, scripts) is taken out.
local function strip(copy: BasePart, pictures: { Decal })
	for _, child in copy:GetChildren() do
		if child:IsA("Decal") then
			table.insert(pictures, child)
		elseif not child:IsA("DataModelMesh") then
			child:Destroy()
		end
	end
end

-- One set of copies of the body AS IT LOOKS: each part with its own colour, material, mesh texture and face,
-- inside a model that also holds copies of the shirt and trousers, so the clothes are drawn on it. Parked out
-- of sight until it is placed.
-- The first after-images were plain white glowing shapes. The owner, 2026-12-05: "i dont really like the after
-- images, they look cheap. i think if were gonna keep them we should make them vanish faster and also copy the
-- players clothes and stuff".
local function makeGhost(sources: { BasePart }, holder: Folder, character: Model): Ghost
	local parts: { BasePart } = {}
	local from: { BasePart } = {}
	local pictures: { Decal } = {}
	local body = Instance.new("Model")
	body.Name = "HT_DashGhost"
	-- Clothes are drawn on parts named like limbs that share a model with a Humanoid, so the copy has one. It
	-- does nothing: no state machine, no name or health over it, and the parts are anchored.
	local stand = Instance.new("Humanoid")
	stand.EvaluateStateMachine = false
	stand.BreakJointsOnDeath = false
	stand.RequiresNeck = false
	stand.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	stand.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	stand.Parent = body
	for _, worn in character:GetChildren() do
		if worn:IsA("Clothing") or worn:IsA("ShirtGraphic") then
			local ok, copy = pcall(function(): Instance
				return worn:Clone()
			end)
			if ok and copy then
				copy.Parent = body
			end
		end
	end
	for _, source in sources do
		local ok, copy = pcall(function(): BasePart
			return source:Clone()
		end)
		if ok and copy then
			strip(copy, pictures)
			copy.Anchored = true
			copy.CanCollide = false
			copy.CanQuery = false
			copy.CanTouch = false
			copy.CastShadow = false
			copy.Massless = true
			copy.Transparency = 1
			copy.CFrame = PARK
			copy.Parent = body
			table.insert(parts, copy)
			table.insert(from, source)
		end
	end
	for _, picture in pictures do
		picture.Transparency = 1
	end
	body.Parent = holder
	return { parts = parts, pictures = pictures, sources = from, bornAt = 0, live = false }
end

local function dropGhosts(kit: Kit)
	if kit.holder then
		kit.holder:Destroy()
	end
	kit.holder = nil
	kit.ghosts = {}
	kit.ghostSources = 0
	kit.nextGhost = 1
end

-- Makes this character's sets of copies, or keeps the ones it has if its body hasn't changed.
local function ensureGhosts(kit: Kit, character: Model)
	local sources = sourcesOf(character, kit.root)
	if kit.holder and kit.ghostSources == #sources then
		return
	end
	dropGhosts(kit)
	if #sources == 0 then
		return
	end
	local holder = Instance.new("Folder")
	holder.Name = "HT_DashGhosts"
	holder.Parent = workspace
	kit.holder = holder
	kit.ghostSources = #sources
	-- Enough sets that the oldest has faded out by the time it's needed again.
	local sets =
		math.clamp(math.ceil(cfg.DashGhostSeconds / math.max(cfg.DashGhostEvery, 0.02)) + 1, 2, 8)
	for _ = 1, sets do
		table.insert(kit.ghosts, makeGhost(sources, holder, character))
	end
end

-- Puts the oldest set where the body is right now, in its pose. It stays hidden for a moment (the
-- step shows it after GHOST_SHOW_DELAY), so it never sits on top of the body it was copied from.
local function stamp(kit: Kit, now: number)
	local ghost = kit.ghosts[kit.nextGhost]
	if not ghost then
		return
	end
	kit.nextGhost = kit.nextGhost % #kit.ghosts + 1
	for _, picture in ghost.pictures do
		picture.Transparency = 1
	end
	for index, part in ghost.parts do
		local source = ghost.sources[index]
		part.Transparency = 1
		if source.Parent then
			part.Size = source.Size
			part.Color = source.Color
			part.CFrame = source.CFrame
		else
			part.CFrame = PARK
		end
	end
	ghost.bornAt = now
	ghost.live = true
end

local function stop(kit: Kit)
	kit.running = false
	for _, trail in kit.trails do
		trail.Enabled = false
	end
	kit.streaks.Enabled = false
end

local function step()
	local now = os.clock()
	for index = #live, 1, -1 do
		local kit = live[index]
		local busy = false
		if kit.running then
			if now >= kit.endsAt or kit.root.Parent == nil then
				stop(kit)
			else
				busy = true
				if kit.ghosting and now >= kit.nextGhostAt then
					stamp(kit, now)
					kit.nextGhostAt = math.max(kit.nextGhostAt + cfg.DashGhostEvery, now)
				end
			end
		end
		for _, ghost in kit.ghosts do
			if ghost.live then
				local age = (now - ghost.bornAt) / cfg.DashGhostSeconds
				if age >= 1 then
					ghost.live = false
					for _, part in ghost.parts do
						part.Transparency = 1
						part.CFrame = PARK
					end
					for _, picture in ghost.pictures do
						picture.Transparency = 1
					end
				else
					busy = true
					if now - ghost.bornAt >= GHOST_SHOW_DELAY then
						-- Keeps the body's own look and only fades.
						local start = cfg.DashGhostTransparency
						local transparency = start + (1 - start) * age
						for _, part in ghost.parts do
							part.Transparency = transparency
						end
						for _, picture in ghost.pictures do
							picture.Transparency = transparency
						end
					end
				end
			end
		end
		if not busy then
			table.remove(live, index)
		end
	end
	if #live == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

-- This character's kit, made the first time it's needed.
local function kitFor(character: Model, root: BasePart): Kit
	local kit = kits[character]
	if kit and kit.root == root then
		return kit
	end
	local made = buildKit(root)
	kits[character] = made
	-- A body that leaves the world takes its after-images with it.
	character.AncestryChanged:Connect(function()
		if not character:IsDescendantOf(workspace) then
			stop(made)
			made.charge.Enabled = false
			dropGhosts(made)
		end
	end)
	return made
end

--- A dash being charged on `character`: sparks off the floor in the colour it has built up to, `power`
--- 0 to 1. Nil ends it, whether the dash went or the charge was dropped.
function DashFx.charge(character: Model, power: number?)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	if power == nil then
		local kit = kits[character]
		if kit then
			kit.charge.Enabled = false
		end
		return
	end
	local kit = kitFor(character, root)
	local head, tail = coloursFor(power)
	kit.charge.Color = ColorSequence.new(head, tail)
	kit.charge.Rate = (cfg.DashChargeRate + cfg.DashChargeRate * 3 * power) * QUALITY
	kit.charge.Enabled = true
end

--- Shows a dash on `character` for `seconds`: speed lines and wind streaks for as long as it runs,
--- after-images left along the way, and dust at the feet if it starts on the ground. `power` is how
--- charged it is, 0 to 1: it sets the colour, white for a tap to a fiery orange at full, and a charged
--- one throws more streaks. `noDust` skips the dust at the feet (a push dash has its own kick-off dust,
--- Fx/PushFloorFx, MoveFxConfig.KickDustHidesPuff).
function DashFx.play(character: Model, seconds: number, power: number?, noDust: boolean?)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local camera = workspace.CurrentCamera
	local distance = if camera then (camera.CFrame.Position - root.Position).Magnitude else 0
	if distance > cfg.DashFxRange then
		return
	end

	local kit = kitFor(character, root)
	local charge = math.clamp(power or 0, 0, 1)
	local head, tail = coloursFor(charge)
	kit.head, kit.tail = head, tail
	kit.charge.Enabled = false

	local now = os.clock()
	for _, trail in kit.trails do
		trail:Clear()
		trail.Color = ColorSequence.new(head, tail)
		trail.Enabled = true
	end
	kit.streaks.Color = ColorSequence.new(head, tail)
	kit.streaks.Rate = cfg.DashStreakRate * QUALITY * (1 + charge)
	kit.streaks.Enabled = true
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not noDust and humanoid and humanoid.FloorMaterial ~= Enum.Material.Air then
		kit.dust:Emit(1)
	end

	kit.ghosting = distance <= cfg.DashGhostRange
	if kit.ghosting then
		ensureGhosts(kit, character)
	end
	kit.endsAt = now + seconds
	kit.nextGhostAt = now + FIRST_GHOST_DELAY
	kit.running = true
	if not table.find(live, kit) then
		table.insert(live, kit)
	end
	if not connection then
		connection = RunService.Heartbeat:Connect(step)
	end
end

return DashFx
