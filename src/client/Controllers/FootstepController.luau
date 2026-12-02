--!strict
-- FootstepController - steps that land on the feet and match the floor (design/footsteps/PLAN.md, 2026-12-01).
--
-- Our run clips have no footstep markers, so a step is read from the body: every frame, for each fighter near
-- the camera, the bottom of each R6 leg is measured against the root. A step is the frame a foot stops going
-- down and starts coming up (its lowest point), when that point is near the lowest either foot has been lately,
-- the body is on the floor and moving across it, and that foot hasn't stepped just now. A short ray from above
-- the foot finds the floor point and its material; FootstepFx shows it and Sfx plays the surface's role.
--
-- A hard landing throws a bigger one at both feet; leaving the floor upward throws a small scuff.
-- Roblox's stock Running, Jumping and Landing sounds (RbxCharacterSounds) are held silent on every character
-- (muteStock below), or every step would be doubled.
--
-- Client only, every fighter on this client, no remotes. Cosmetic: every step is pcall-isolated.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local FootstepFx = require(script.Parent.Parent.Fx.FootstepFx)

local COMBATANT_TAG = "HT_Combatant"
local RANGE = 80 -- studs from the camera; past this nothing is measured
local SOUND_RANGE = 60
local MIN_SPEED = 6 -- studs/s across the floor
local FOOT_GAP = 0.16 -- seconds before the same foot can step again
local ANY_GAP = 0.07 -- seconds between any two steps of one fighter
local LOW_TOLERANCE = 0.45 -- studs above the recent lowest a turning point may be
local LOW_RISE = 0.6 -- studs/s the remembered lowest creeps back up, so a new clip's range is learnt
local LIFT = 0.8 -- studs above the recent lowest a foot must rise before it can step again (a planted foot rocks)
local SAME_FOOT_GAP = 0.45 -- seconds before one foot may step twice running
local LAND_SPEED = 20 -- studs/s falling for a landing burst
local JUMP_SPEED = 6 -- studs/s rising for a take-off scuff (12 missed this game's jump, 2026-12-01)
local CAP = 10 -- steps across every fighter in any CAP_WINDOW
local CAP_WINDOW = 0.25
local PITCH_VARY = 0.06

type Foot = {
	leg: BasePart?,
	name: string,
	last: number,
	prev: number?,
	falling: boolean,
	armed: boolean,
	lastStep: number,
}
type Fighter = {
	feet: { Foot },
	low: number,
	lastStep: number,
	lastFoot: string?, -- steps alternate: the same foot again only after SAME_FOOT_GAP (a missed step)
	grounded: boolean,
	riseY: number,
}

local FootstepController = Knit.CreateController({
	Name = "FootstepController",
})

local fighters: { [Model]: Fighter } = {}
local recent: { number } = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.IgnoreWater = true

local function capped(now: number): boolean
	while recent[1] and now - recent[1] > CAP_WINDOW do
		table.remove(recent, 1)
	end
	if #recent >= CAP then
		return true
	end
	table.insert(recent, now)
	return false
end

local function ignoreList(): { Instance }
	local list: { Instance } = CollectionService:GetTagged(COMBATANT_TAG)
	for _, name in { "HT_FootstepFx", "HT_PunchHitFx", "HT_StepBurstFx", "HT_ClashFx", "HT_Fx" } do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(list, found)
		end
	end
	return list
end

-- The floor under `from`, or nil.
local function floorAt(from: Vector3): RaycastResult?
	rayParams.FilterDescendantsInstances = ignoreList()
	return workspace:Raycast(from + Vector3.new(0, 1.5, 0), Vector3.new(0, -4, 0), rayParams)
end

local function kick(
	_model: Model,
	at: Vector3,
	heading: Vector3,
	scale: number,
	volume: number,
	soundOn: Instance?,
	near: boolean
)
	local hit = floorAt(at)
	if not hit or not hit.Instance then
		return
	end
	local surface = FootstepFx.surfaceOf(hit.Material, hit.Instance)
	FootstepFx.play(surface, hit.Position, heading, scale)
	if near and soundOn then
		Sfx.play(FootstepFx.SOUND[surface], soundOn, PITCH_VARY, { volume = volume })
	end
end

local function fighterFor(model: Model): Fighter
	local fighter = fighters[model]
	if fighter then
		return fighter
	end
	fighter = {
		feet = {
			{ name = "Left Leg", last = 0, falling = false, armed = true, lastStep = 0 },
			{ name = "Right Leg", last = 0, falling = false, armed = true, lastStep = 0 },
		},
		low = math.huge,
		lastStep = 0,
		grounded = true,
		riseY = 0,
	}
	fighters[model] = fighter
	return fighter
end

local function update(model: Model, fighter: Fighter, now: number, dt: number, distance: number)
	local root = model:FindFirstChild("HumanoidRootPart")
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if not (root and root:IsA("BasePart") and humanoid) or humanoid.Health <= 0 then
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local flat = Vector3.new(velocity.X, 0, velocity.Z)
	local speed = flat.Magnitude
	local heading = if speed > 0.1 then flat / speed else Vector3.zero
	local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
	local near = distance <= SOUND_RANGE

	-- landing and take-off
	if grounded and not fighter.grounded and fighter.riseY <= -LAND_SPEED then
		if not capped(now) then
			local strength = math.clamp(-fighter.riseY / 60, 0, 1)
			local base = root.Position - Vector3.new(0, 3, 0)
			local side = root.CFrame.RightVector * 0.5
			kick(
				model,
				base + side,
				heading,
				1.4 + strength * 0.5,
				1.3 + strength * 0.7,
				root,
				near
			)
			kick(model, base - side, heading, 1.4 + strength * 0.5, 0, nil, false)
			fighter.lastStep = now
		end
	elseif not grounded and fighter.grounded and velocity.Y >= JUMP_SPEED then
		if not capped(now) then
			kick(model, root.Position - Vector3.new(0, 3, 0), heading, 0.7, 0.6, root, near)
		end
	end
	fighter.grounded = grounded
	fighter.riseY = velocity.Y

	-- the feet
	local rootY = root.Position.Y
	fighter.low = math.min(fighter.low + LOW_RISE * dt, math.huge)
	for _, foot in fighter.feet do
		local leg = foot.leg
		if not leg or leg.Parent ~= model then
			local found = model:FindFirstChild(foot.name)
			leg = if found and found:IsA("BasePart") then found else nil
			foot.leg = leg
			foot.prev = nil
		end
		if not leg then
			continue
		end
		local bottom = leg.CFrame:PointToWorldSpace(Vector3.new(0, -leg.Size.Y / 2, 0))
		local height = bottom.Y - rootY
		if height > fighter.low + LIFT then
			foot.armed = true
		end
		if height < fighter.low then
			fighter.low = height
		end
		local prev = foot.prev
		foot.prev = height
		if prev == nil then
			continue
		end
		if height < prev - 0.002 then
			foot.falling = true
			foot.last = prev
		elseif height > prev + 0.002 and foot.falling then
			-- the lowest point was last frame
			foot.falling = false
			if
				grounded
				and speed >= MIN_SPEED
				and prev <= fighter.low + LOW_TOLERANCE
				and now - foot.lastStep >= FOOT_GAP
				and foot.armed
				and (fighter.lastFoot ~= foot.name or now - foot.lastStep >= SAME_FOOT_GAP)
				and now - fighter.lastStep >= ANY_GAP
				and not capped(now)
			then
				foot.lastStep = now
				foot.armed = false
				fighter.lastStep = now
				fighter.lastFoot = foot.name
				local volume = 0.75 + 0.35 * math.clamp((speed - MIN_SPEED) / 30, 0, 1)
				kick(model, bottom, heading, 1, volume, leg, near)
			end
		end
	end
end

-- The stock character sounds this controller replaces. RbxCharacterSounds can't be switched off by shipping an
-- empty script of that name (tested 2026-12-01: the engine put the stock one back at play start), so its three
-- sounds are held at Volume 0 on every character instead. The others (climbing, splash...) stay.
local MUTED = { Running = true, Jumping = true, Landing = true }

local function muteOne(sound: Instance)
	if sound:IsA("Sound") and MUTED[sound.Name] then
		sound.Volume = 0
		sound:GetPropertyChangedSignal("Volume"):Connect(function()
			if sound.Volume ~= 0 then
				sound.Volume = 0
			end
		end)
	end
end

local function muteStock(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root then
		return
	end
	for _, child in root:GetChildren() do
		muteOne(child)
	end
	root.ChildAdded:Connect(muteOne)
end

local function watchPlayer(player: Player)
	if player.Character then
		task.spawn(muteStock, player.Character)
	end
	player.CharacterAdded:Connect(muteStock)
end

function FootstepController:KnitStart()
	for _, player in Players:GetPlayers() do
		watchPlayer(player)
	end
	Players.PlayerAdded:Connect(watchPlayer)
	RunService.RenderStepped:Connect(function(dt: number)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local eye = camera.CFrame.Position
		local now = os.clock()
		local seen: { [Model]: boolean } = {}
		for _, instance in CollectionService:GetTagged(COMBATANT_TAG) do
			if instance:IsA("Model") then
				local root = instance:FindFirstChild("HumanoidRootPart")
				if root and root:IsA("BasePart") then
					local distance = (root.Position - eye).Magnitude
					if distance <= RANGE then
						seen[instance] = true
						local fighter = fighterFor(instance)
						local ok, problem = pcall(update, instance, fighter, now, dt, distance)
						if not ok then
							warn(`[Footstep] {problem}`)
						end
					end
				end
			end
		end
		for model in fighters do
			if not seen[model] then
				fighters[model] = nil
			end
		end
	end)
end

return FootstepController
