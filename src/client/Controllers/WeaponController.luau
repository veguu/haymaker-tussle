--!strict
-- WeaponController - each kit's weapon in its fighter's hands, on this screen only
-- (design/kits/three-weapon-art-brief.txt; what is worn and where: Config/KitWeapons).
--
-- LOOKS ONLY. Every piece is made here, on this client, welded to the arm, and can't collide, be touched or
-- block a ray. The server never sees one, so reach, hitboxes, hits and move timing are exactly what they were.
--
--   Boxer     a glove on each arm
--   Samurai   the katana in the right hand
--   Greataxe  the axe in the right hand
--   Archer    the bow in the left hand. It is two models (at rest, at full draw): while a bow clip pulls the
--             string the drawn one shows, and ONE held arrow rides the string back with the drawing hand. The
--             frame the hand lets go, the held arrow goes and a flight arrow leaves from exactly where it was
--             (Core/BowDraw). R's arrow flies the server's own path (speed, drop and range from
--             CombatConfig.Specials.PowerArrow, along the aim the server announced); T's arrows fall straight
--             down under the archer on its beats; an ordinary shot is a short straight arrow.
--
-- The models live in the place under ReplicatedStorage.HT_KitModels. A missing one is skipped without a word.

local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local BowDraw = require(ReplicatedStorage.Shared.Core.BowDraw)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local KitWeapons = require(ReplicatedStorage.Shared.Config.KitWeapons)
local Net = require(ReplicatedStorage.Shared.Net)

local COMBATANT_TAG = "HT_Combatant"
local PIECE_PREFIX = "HT_Weapon_"
local config: any = KitWeapons
local bowConfig: any = KitWeapons.Bow
local specials: any = CombatConfig.Specials

-- A model's Blender axes in the arm's space, as the check renders place it (punch_clip.add_weapon): the weapon's
-- length (model z) along the arm's front (-Z), its edge (model -y) down the arm (-Y), model x across.
-- A MeshPart's own axes are the model's (x, z, -y), and it sits by the middle of its box.
local MODEL_TO_ARM = CFrame.fromMatrix(
	Vector3.zero,
	Vector3.new(-1, 0, 0),
	Vector3.new(0, 0, -1),
	Vector3.new(0, -1, 0)
)

local function vec(list: { number }): Vector3
	return Vector3.new(list[1], list[2], list[3] or 0)
end

-- A direction or offset in a model's Blender axes, measured from its grip, in the arm's space.
local function fromGrip(v: Vector3): Vector3
	return Vector3.new(-v.X, v.Y, -v.Z)
end

local function handPoint(): Vector3
	return Vector3.new(0, -1 + config.Hand, 0)
end

-- Where a held piece's part sits on the arm: `grip` (a point of the model) in the hand.
local function heldC0(grip: Vector3, height: number, beside: number): CFrame
	return CFrame.new(handPoint() + Vector3.new(beside + grip.X, -grip.Y, grip.Z))
		* MODEL_TO_ARM
		* CFrame.new(0, height / 2, 0)
end

-- A glove: the model's own up runs up the arm, its `armEnd` on the arm's end face.
local function gloveC0(height: number, armEnd: number): CFrame
	return CFrame.new(0, -1 + height / 2 - armEnd, 0) * CFrame.Angles(0, math.pi, 0)
end

-- The held arrow's part on the bow arm, its nock `pull` studs behind the grip on the string: the shaft passes
-- the grip on the bow's outer side, the blue feather up the bow.
local function arrowC0(pull: number, height: number): CFrame
	local nock = Vector3.new(0, pull, 0)
	local forward = (Vector3.new(bowConfig.ArrowPass, 0, 0) - nock).Unit
	local side = Vector3.new(0, 0, 1):Cross(forward).Unit
	local up = forward:Cross(side)
	local axis = bowConfig.ArrowAxis
	local centre = nock - side * axis[1] - up * axis[2] + forward * (height / 2)
	return CFrame.fromMatrix(
		handPoint() + Vector3.new(bowConfig.Beside, 0, 0) + fromGrip(centre),
		fromGrip(side),
		fromGrip(forward),
		-fromGrip(up)
	)
end

local function turnBetween(from: Vector3, to: Vector3): CFrame
	local axis = from:Cross(to)
	if axis.Magnitude < 1e-5 then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(from:Dot(to), -1, 1)))
end

type BowState = {
	arm: BasePart,
	rest: BasePart,
	drawn: BasePart,
	arrow: BasePart,
	arrowWeld: Weld,
	before: { [string]: number },
}
type Worn = {
	kit: string?,
	pieces: { Instance },
	bow: BowState?,
}
type Flight = {
	part: BasePart,
	owner: Model,
	from: CFrame,
	aim: Vector3,
	speed: number,
	drop: number,
	range: number,
	startAt: number,
	last: Vector3,
	stuckAt: number?,
}

local WeaponController = Knit.CreateController({
	Name = "WeaponController",
})

function WeaponController:KnitStart()
	local anim = Knit.GetController("AnimController")
	local worn: { [Model]: Worn } = {}
	local flights: { Flight } = {}
	-- A special the server announced for a body, so its next loosed arrow is that special's arrow.
	local power: { [Model]: { aim: Vector3, untilAt: number } } = {}
	local raining: { [Model]: number } = {}

	local folder = ReplicatedStorage:FindFirstChild(config.Folder)
	if folder then
		task.spawn(function()
			pcall(function()
				ContentProvider:PreloadAsync({ folder })
			end)
		end)
	end

	local function make(name: string): BasePart?
		local kept = folder and folder:FindFirstChild(name)
		local source = if kept and kept:IsA("MeshPart")
			then kept
			else kept and kept:FindFirstChildWhichIsA("MeshPart", true)
		if not source then
			return nil
		end
		local part = source:Clone()
		part.Name = PIECE_PREFIX .. name
		part.Anchored = false
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Massless = true
		for _, child in part:GetChildren() do
			if child:IsA("JointInstance") or child:IsA("Constraint") then
				child:Destroy()
			end
		end
		return part
	end

	local function attach(part: BasePart, arm: BasePart, c0: CFrame, character: Model): Weld
		local weld = Instance.new("Weld")
		weld.Name = "HT_WeaponWeld"
		weld.Part0 = arm
		weld.Part1 = part
		weld.C0 = c0
		weld.Parent = part
		part.CFrame = arm.CFrame * c0
		part.Parent = character
		return weld
	end

	local function show(part: BasePart, shown: boolean)
		part.Transparency = if shown then 0 else 1
	end

	local function takeOff(character: Model)
		local had = worn[character]
		if had then
			for _, piece in had.pieces do
				piece:Destroy()
			end
		end
		worn[character] = nil
	end

	local function armOf(character: Model, name: string): BasePart?
		local arm = character:FindFirstChild(name)
		return if arm and arm:IsA("BasePart") then arm else nil
	end

	local function putOn(character: Model, kit: string?)
		takeOff(character)
		local entry = kit and config.Kits[kit]
		local now: Worn = { kit = kit, pieces = {} }
		worn[character] = now
		if not entry then
			return
		end
		for _, piece in entry.Pieces or {} do
			local arm = armOf(character, piece.Arm)
			local part = arm and make(piece.Model)
			if arm and part then
				local c0 = if piece.ArmEnd
					then gloveC0(part.Size.Y, piece.ArmEnd)
					else heldC0(vec(piece.Grip), part.Size.Y, 0)
				attach(part, arm, c0, character)
				table.insert(now.pieces, part)
			end
		end
		if entry.Bow then
			local arm = armOf(character, bowConfig.Arm)
			local rest, drawn, arrow =
				make(bowConfig.Rest), make(bowConfig.Drawn), make(bowConfig.Arrow)
			if arm and rest and drawn and arrow then
				attach(
					rest,
					arm,
					heldC0(vec(bowConfig.RestGrip), rest.Size.Y, bowConfig.Beside),
					character
				)
				attach(
					drawn,
					arm,
					heldC0(vec(bowConfig.DrawnGrip), drawn.Size.Y, bowConfig.Beside),
					character
				)
				local weld =
					attach(arrow, arm, arrowC0(bowConfig.RestString, arrow.Size.Y), character)
				show(drawn, false)
				show(arrow, false)
				now.bow = {
					arm = arm,
					rest = rest,
					drawn = drawn,
					arrow = arrow,
					arrowWeld = weld,
					before = {},
				}
				now.pieces = { rest, drawn, arrow }
			else
				for _, part in { rest, drawn, arrow } do
					if part then
						part:Destroy()
					end
				end
			end
		end
	end

	local function kitOf(character: Model): string?
		local player = Players:GetPlayerFromCharacter(character)
		local kit = player and player:GetAttribute("HT_Kit")
		return if typeof(kit) == "string" then kit else nil
	end

	local function refresh(character: Model)
		if not character.Parent then
			takeOff(character)
			return
		end
		local kit = kitOf(character)
		local had = worn[character]
		if not had or had.kit ~= kit then
			putOn(character, kit)
		end
	end

	-- ---- the flight arrows
	local function loose(
		owner: Model,
		from: CFrame,
		aim: Vector3,
		speed: number,
		drop: number,
		range: number
	)
		local part = make(bowConfig.Arrow)
		if not part then
			return
		end
		part.Anchored = true
		-- The held arrow's own pose, turned only as far as the aim asks: same place, same size, same roll.
		local start = turnBetween(from.UpVector, aim) * from.Rotation + from.Position
		part.CFrame = start
		part.Parent = workspace
		table.insert(flights, {
			part = part,
			owner = owner,
			from = start,
			aim = aim,
			speed = speed,
			drop = drop,
			range = range,
			startAt = os.clock(),
			last = start.Position,
		})
	end

	local function stepFlights(now: number)
		for index = #flights, 1, -1 do
			local flight = flights[index]
			if flight.stuckAt then
				if now - flight.stuckAt >= bowConfig.StuckSeconds then
					flight.part:Destroy()
					table.remove(flights, index)
				end
				continue
			end
			local seconds = now - flight.startAt
			local along, fall = BowDraw.flight(seconds, flight.speed, flight.drop)
			local reached = along >= flight.range
			if reached then
				along = flight.range
			end
			local at = flight.from.Position + flight.aim * along - Vector3.new(0, fall, 0)
			local heading = flight.aim * flight.speed - Vector3.new(0, flight.drop * seconds, 0)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { flight.owner }
			params.IgnoreWater = true
			local step = at - flight.last
			local hit = if step.Magnitude > 1e-3
				then workspace:Raycast(flight.last, step, params)
				else nil
			if hit then
				at = hit.Position
			end
			flight.part.CFrame = turnBetween(flight.aim, heading.Unit) * flight.from.Rotation + at
			flight.last = at
			if hit then
				flight.stuckAt = now
			elseif reached then
				flight.part:Destroy()
				table.remove(flights, index)
			end
		end
	end

	-- ---- the bow, every frame
	local function stepBow(character: Model, bow: BowState, now: number)
		local phase: BowDraw.Phase, share = "rest", 0
		local released = false
		for clip, times in bowConfig.Clips do
			-- A shot thrown on the run plays the clip's running twin (AnimController: `<clip>Run`), same timing.
			for _, name in { clip, clip .. "Run" } do
				local time: number? = anim:ClipTime(character, name)
				if time then
					local thisPhase, thisShare = BowDraw.phase(time, times.Nock, times.Drawn)
					if thisPhase ~= "rest" then
						phase, share = thisPhase, thisShare
					end
					if
						BowDraw.crossed(bow.before[name], time, times.Drawn, bowConfig.CrossGrace)
					then
						released = true
					end
					bow.before[name] = time
				else
					bow.before[name] = nil
				end
			end
		end
		local pulling = phase == "pull"
		show(bow.drawn, pulling and share >= bowConfig.SwapAt)
		show(bow.rest, not (pulling and share >= bowConfig.SwapAt))
		show(bow.arrow, pulling)
		if pulling then
			bow.arrowWeld.C0 =
				arrowC0(BowDraw.pull(share, bowConfig.RestString, bowConfig.Draw), bow.arrow.Size.Y)
		end
		if not released then
			return
		end
		if (raining[character] or 0) > now then
			return -- the rain's arrows fall on their own beats; its swings loose nothing forward
		end
		local from = bow.arm.CFrame * arrowC0(bowConfig.Draw, bow.arrow.Size.Y)
		local shot = power[character]
		if shot and shot.untilAt > now then
			power[character] = nil
			local cfg = specials.PowerArrow
			loose(character, from, shot.aim, cfg.Speed, cfg.Drop, cfg.Range)
		else
			loose(character, from, from.UpVector, specials.PowerArrow.Speed, 0, bowConfig.TapRange)
		end
	end

	local function rain(character: Model)
		local cfg = specials.ArrowRain
		local now = os.clock()
		raining[character] = now + cfg.Startup + cfg.FirstBeat + cfg.Beats * cfg.BeatSeconds + 0.3
		for beat = 1, cfg.Beats do
			task.delay(cfg.Startup + cfg.FirstBeat + (beat - 1) * cfg.BeatSeconds, function()
				local root = character:FindFirstChild("HumanoidRootPart")
				if
					not character.Parent
					or not root
					or not root:IsA("BasePart")
					or not worn[character]
				then
					return
				end
				local angle = beat * 2.4
				local spread = bowConfig.RainSpread * (if beat == 1 then 0 else 1)
				local from = root.Position
					+ Vector3.new(math.cos(angle) * spread, -1.5, math.sin(angle) * spread)
				-- A part's own +Y is the arrow's point: straight down.
				loose(
					character,
					CFrame.new(from) * CFrame.Angles(math.pi, 0, 0),
					-Vector3.yAxis,
					specials.PowerArrow.Speed,
					0,
					cfg.Below
				)
			end)
		end
	end

	local started = Net.client("SpecialStarted")
	if started then
		started.OnClientEvent:Connect(function(character: any, skillId: any, aim: any)
			if
				typeof(character) ~= "Instance"
				or not character:IsA("Model")
				or not worn[character]
			then
				return
			end
			if skillId == "PowerArrow" and typeof(aim) == "Vector3" and aim.Magnitude > 0.5 then
				power[character] =
					{ aim = aim.Unit, untilAt = os.clock() + specials.PowerArrow.Startup + 0.6 }
			elseif skillId == "ArrowRain" and worn[character].bow then
				rain(character)
			end
		end)
	end

	local function watch(character: Instance)
		if not character:IsA("Model") then
			return
		end
		-- A body can be tagged before its arms have arrived.
		if
			not character:WaitForChild("Right Arm", 5) or not character:WaitForChild("Left Arm", 5)
		then
			return
		end
		refresh(character)
		local player = Players:GetPlayerFromCharacter(character)
		if player then
			local changed
			changed = player:GetAttributeChangedSignal("HT_Kit"):Connect(function()
				if character.Parent and CollectionService:HasTag(character, COMBATANT_TAG) then
					refresh(character)
				else
					changed:Disconnect()
				end
			end)
		end
	end

	for _, character in CollectionService:GetTagged(COMBATANT_TAG) do
		task.spawn(watch, character)
	end
	CollectionService:GetInstanceAddedSignal(COMBATANT_TAG):Connect(function(character: Instance)
		task.spawn(watch, character)
	end)
	CollectionService:GetInstanceRemovedSignal(COMBATANT_TAG):Connect(function(character: Instance)
		if character:IsA("Model") then
			takeOff(character)
			power[character] = nil
			raining[character] = nil
		end
	end)

	RunService.RenderStepped:Connect(function()
		local now = os.clock()
		for character, entry in worn do
			if not character.Parent then
				takeOff(character)
			elseif entry.bow then
				stepBow(character, entry.bow, now)
			end
		end
		stepFlights(now)
	end)
end

return WeaponController
