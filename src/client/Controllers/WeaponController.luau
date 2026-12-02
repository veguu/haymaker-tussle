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
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local KitWeapons = require(ReplicatedStorage.Shared.Config.KitWeapons)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Net = require(ReplicatedStorage.Shared.Net)
-- The Archer's M1 release and arrow streak (design/kits/m1_vfx_blueprint_v1.md section 8).
local M1Play = require(script.Parent.Parent.Fx.M1.M1Play)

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
	nockedUntil: number, -- the re-nocked arrow stays this long after its clip was last seen holding it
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
	local power: { [Model]: { id: string, aim: Vector3, untilAt: number } } = {}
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
				if piece.Animated then
					-- A weapon the clips move in the hand: a Motor6D, which the Animator drives by the part's
					-- name (Shared/AnimSequence). With no clip posing it, it sits exactly where the weld would.
					local joint = Instance.new("Motor6D")
					joint.Name = "HT_WeaponJoint"
					joint.Part0 = arm
					joint.Part1 = part
					joint.C0 = c0
					joint.Parent = part
					part.CFrame = arm.CFrame * c0
					part.Parent = character
				else
					attach(part, arm, c0, character)
				end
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
					nockedUntil = 0,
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
	): BasePart?
		local part = make(bowConfig.Arrow)
		if not part then
			return nil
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
		return part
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
		local releasedBy: string? = nil -- the bow clip whose arrow left this frame
		local nocked = false
		for clip, times in bowConfig.Clips do
			-- A shot thrown on the run plays the clip's running twin (AnimController: `<clip>Run`), same timing.
			for _, name in { clip, clip .. "Run" } do
				local time: number?, length: number? = anim:ClipTime(character, name)
				if time and length and BowDraw.ended(bow.before[name], time, length) then
					continue -- played out and fading: it shows nothing, and `before` is kept so this stays true
				end
				if time then
					local thisPhase, thisShare = BowDraw.phase(time, times.Nock, times.Drawn)
					if thisPhase ~= "rest" then
						phase, share = thisPhase, thisShare
					end
					if
						BowDraw.crossed(bow.before[name], time, times.Drawn, bowConfig.CrossGrace)
					then
						released = true
						releasedBy = clip
					end
					if BowDraw.renocked(time, times.Renock, times.Away) then
						nocked = true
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
		-- The arrow is on the string while it is drawn, and again once the hand has brought the next one back.
		-- One shot's clip hands over to the next a few frames after it stops, so the re-nocked arrow is kept
		-- for a moment past its clip (NockGrace): it does not blink off between two shots of a chain.
		if released then
			bow.nockedUntil = 0
		elseif nocked then
			bow.nockedUntil = now + bowConfig.NockGrace
		end
		local onString = pulling or now < bow.nockedUntil
		show(bow.arrow, onString)
		if pulling then
			bow.arrowWeld.C0 =
				arrowC0(BowDraw.pull(share, bowConfig.RestString, bowConfig.Draw), bow.arrow.Size.Y)
		elseif onString then
			bow.arrowWeld.C0 = arrowC0(bowConfig.RestString, bow.arrow.Size.Y)
		end
		if not released then
			return
		end
		if (raining[character] or 0) > now then
			return -- the rain's arrows fall on their own beats; its swings loose nothing forward
		end
		local from = bow.arm.CFrame * arrowC0(bowConfig.Draw, bow.arrow.Size.Y)
		-- Sniper arrows are not aimable (the owner, 2026-11-30): level, the way the body faces.
		local root = character:FindFirstChild("HumanoidRootPart")
		local look = if root and root:IsA("BasePart") then root.CFrame.LookVector else from.UpVector
		local ahead = Vector3.new(look.X, 0, look.Z)
		ahead = if ahead.Magnitude > 0.01 then ahead.Unit else from.UpVector
		local shot = power[character]
		if shot and shot.untilAt > now then
			power[character] = nil
			-- The Power Arrow goes the way the body faces; the air shot is the one aimed arrow.
			local cfg = specials[shot.id]
			local way = if shot.id == "AirShot" then shot.aim else ahead
			local arrow = loose(character, from, way, cfg.Speed, cfg.Drop, cfg.Range)
			-- The air shot is the Sniper's M1 held in the air: the charged shot's release and streak.
			if shot.id == "AirShot" then
				M1Play.release(character, from.Position, way, "BowShotFull")
				if arrow then
					M1Play.arrowTrail(arrow, "BowShotFull")
				end
			end
		else
			-- An ordinary shot's arrow stops where its hit does: the punch's range as this class throws it.
			local player = Players:GetPlayerFromCharacter(character)
			local profile =
				Moves.class(CombatConfig.Classes, player and player:GetAttribute("HT_Class"))
			local reach = GameConfig.Punch.Range * profile.Reach
			-- A shot keyed tipped up or down (Bow.Clips `Follow`: the rising shot, the slam's) flies the way its arrow
			-- leaves the string, pitch and all, still the way the body faces; every other shot flies level.
			local times = releasedBy and bowConfig.Clips[releasedBy]
			local way = ahead
			if times and times.Follow then
				local x, y, z = BowDraw.followPitch(ahead.X, ahead.Z, from.UpVector.Y)
				way = Vector3.new(x, y, z)
			end
			local arrow = loose(character, from, way, specials.PowerArrow.Speed, 0, reach)
			-- An M1 shot: the kit's release at the string and its green streak on the arrow (Fx/M1/M1Play).
			M1Play.release(character, from.Position, way, releasedBy)
			if arrow then
				M1Play.arrowTrail(arrow, releasedBy)
			end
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
			if skillId == "AirShot" and typeof(aim) == "Vector3" and aim.Magnitude > 0.5 then
				-- This client's own air shot was aimed here already (Aim): the server's word is for the others.
				if character ~= Players.LocalPlayer.Character then
					power[character] =
						{ id = "AirShot", aim = aim.Unit, untilAt = os.clock() + 0.6 }
				end
			elseif skillId == "PowerArrow" and typeof(aim) == "Vector3" and aim.Magnitude > 0.5 then
				power[character] = {
					id = "PowerArrow",
					aim = aim.Unit,
					untilAt = os.clock() + specials.PowerArrow.Startup + 0.6,
				}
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

	self._aim = function(character: Model, id: string, aim: Vector3)
		if worn[character] and specials[id] and aim.Magnitude > 0.5 then
			power[character] = { id = id, aim = aim.Unit, untilAt = os.clock() + 0.6 }
		end
	end
end

--- This client's own aimed shot: the next arrow this body looses flies along `aim` with that special's speed,
--- drop and range (CombatController, the Sniper's air shot).
function WeaponController:Aim(character: Model, id: string, aim: Vector3)
	if self._aim then
		self._aim(character, id, aim)
	end
end

return WeaponController
