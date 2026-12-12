--!strict
-- RingOut/Dragon - the Dragon's ring-out finisher: the dragon eats them (the owner, 2026-12-11: "a dragon player would
-- show the victim getting eaten ... by a dragon"; plan design/ringout_vfx_plan.md, "Dragon"). One reference for the
-- scene, "Dragon's Descent" (YouTube 7p0BEtHAj_U): a spirit dragon's head, one flat colour inked with lines, gold eyes,
-- born out of a smoke burst and gone back into smoke; the strike from high-speed snake footage (s9Eev3Ev1mU).
--
-- The motion is keyed in Blender (design/ringout/dragon_finisher.py) and baked to Config/RingOutDragonTrack: the
-- head, jaw and the body's copy, 60 rows a second in the finisher's anchor space. This module only plays it back and
-- hangs the effects on its beats:
--   0.00  a gold-green smoke burst under the body, the head forming out of it (scale 0.09 to 1.8), eyes lit
--   0.55  rears with its jaws wide; 0.67 strikes up; 0.70 the jaws close on the copy (a flash)
--   0.70 to 1.65  climbs above the rim with it, smoke boiling off the back of its head
--   1.72  gulps (the copy is gone, a gold glow in the throat)
--   2.05 to 2.55  head thrown back, breathes a column of gold-green fire up: the class's light
--   2.55 to 2.95  sinks and fades back into smoke
--
-- The meshes (DragonHead, DragonJaw, DragonEyes) live in ReplicatedStorage.HT_KitModels like the kit models; until
-- they are in the place, green blocks of the same boxes stand in for them.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local Track = require(ReplicatedStorage.Shared.Config.RingOutDragonTrack)
local FxKit = require(script.Parent.Parent.FxKit)
local Common = require(script.Parent.Common)

local Dragon = {}

-- The Dragon palette (Fx/Kits/KitM1Sets, Sets.Dragon.palette).
local PALETTE: Common.Palette = {
	white = Color3.fromRGB(255, 255, 255),
	hot = Color3.fromRGB(255, 235, 170),
	light = Color3.fromRGB(255, 170, 60),
	mid = Color3.fromRGB(40, 180, 110),
	deep = Color3.fromRGB(25, 70, 45),
	dark = Color3.fromRGB(15, 35, 25),
}

local MODELS = "HT_KitModels"
-- The head's and jaw's skin, baked in Blender (design/ringout/dragon_finisher.py), uploaded 2026-12-11 (group 2970443).
local SKIN = "rbxassetid://73177217060609"
-- The meshes as imported (2026-12-11, measured in Studio): each is a Model whose pivot sits on the Blender hinge, in the
-- GLB's axes (Blender's x, z, -y; the importer's part frames were a half turn off those, so the pivots were set by hand
-- from the teeth's place). The track's axes are Blender's (-x, z, y): a half turn about Y from the pivot's.
local MESH_FIX = CFrame.Angles(0, math.pi, 0)
local MOUTH = 6 -- studs along the snout from the hinge to the open mouth, at scale 1
local THROAT = Vector3.new(0, -1, 1.5) -- from the hinge, at scale 1 (behind it, low)

Dragon.LENGTH = Track.length

type Piece = { model: Model, parts: { BasePart }, scale: number }

local function template(name: string): Model?
	local kit = ReplicatedStorage:FindFirstChild(MODELS)
	local found = kit and kit:FindFirstChild(name, true)
	return if found and found:IsA("Model") then found else nil
end

-- A stand-in for a mesh not in the place: one block of its box, its pivot on the hinge.
local function standIn(name: string, colour: Color3): Model
	local box = Track.meshes[name]
	local model = Instance.new("Model")
	local block = Instance.new("Part")
	block.Color = colour
	block.Size = Vector3.new(box[4], box[5], box[6])
	block.CFrame = CFrame.new(box[1], box[2], box[3])
	block.Parent = model
	model.WorldPivot = CFrame.new()
	return model
end

local function piece(
	name: string,
	parent: Instance,
	colour: Color3,
	neon: boolean,
	skin: boolean
): Piece
	local source = template(name)
	local model = if source then source:Clone() else standIn(name, colour)
	model.Name = name
	local parts = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if skin and d:IsA("MeshPart") then
				d.TextureID = SKIN
				d.Material = Enum.Material.SmoothPlastic
				d.Color = Color3.new(1, 1, 1)
			end
			if neon then
				d.Material = Enum.Material.Neon
				d.Color = colour
			end
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = false
			d.Transparency = 1
			table.insert(parts, d)
		end
	end
	model:PivotTo(CFrame.new(0, -1000, 0))
	model.Parent = parent
	return { model = model, parts = parts, scale = 1 }
end

local function frame(row: { number }, at: number): CFrame
	return CFrame.new(
		row[at],
		row[at + 1],
		row[at + 2],
		row[at + 3],
		row[at + 4],
		row[at + 5],
		row[at + 6],
		row[at + 7],
		row[at + 8],
		row[at + 9],
		row[at + 10],
		row[at + 11]
	)
end

type Pose = { head: CFrame, jaw: CFrame, copy: CFrame, scale: number, show: number, copyShow: number }

-- The track at `t` seconds, between its two nearest rows.
local function pose(t: number): Pose
	local rows = Track.rows
	local f = math.clamp(t * Track.fps, 0, #rows - 1)
	local i = math.floor(f)
	local a = rows[i + 1]
	local b = rows[math.min(i + 2, #rows)]
	local k = f - i
	return {
		head = frame(a, 2):Lerp(frame(b, 2), k),
		jaw = frame(a, 14):Lerp(frame(b, 14), k),
		copy = frame(a, 26):Lerp(frame(b, 26), k),
		scale = a[38] + (b[38] - a[38]) * k,
		show = a[39] + (b[39] - a[39]) * k,
		copyShow = a[40] + (b[40] - a[40]) * k,
	}
end

local function place(p: Piece, at: CFrame, scale: number, show: number)
	scale = math.max(scale, 0.02)
	if math.abs(scale - p.scale) > 0.001 then
		p.model:ScaleTo(scale) -- about the pivot, the hinge
		p.scale = scale
	end
	p.model:PivotTo(at * MESH_FIX)
	for _, part in p.parts do
		part.Transparency = 1 - show
	end
end

--- Plays the Dragon's finisher. `place` from Core/RingOutFinisher.place; `copy` the body's posed copy (or nil).
function Dragon.play(where: any, floorY: number, copy: Model?)
	local out = Vector3.new(where.outX, 0, where.outZ)
	local origin = Vector3.new(where.x, where.y, where.z)
	local anchor = CFrame.lookAt(origin, origin - out) -- -Z toward the arena
	local folder = Instance.new("Folder")
	folder.Name = "HT_RingOutDragon"
	folder.Parent = Common.folder()

	local head = piece("DragonHead", folder, PALETTE.mid, false, true)
	local jaw = piece("DragonJaw", folder, PALETTE.mid, false, true)
	local eyes = piece("DragonEyes", folder, PALETTE.hot, true, false)

	-- smoke and fire hang on hosts that follow the head
	local back = Common.host("HT_DragonBack", anchor, folder)
	local trail = Common.emitter(
		back,
		Lib.MxSmokeRollA,
		ColorSequence.new(PALETTE.mid, PALETTE.deep),
		FxKit.fade(0, 4, 1, 9),
		NumberRange.new(0.5, 0.8),
		NumberRange.new(2, 5)
	)
	trail.LightEmission = 0.3
	trail.Transparency = FxKit.fade(0, 0.3, 0.6, 0.55, 1, 1)
	trail.Rate = 28 * FxKit.QUALITY
	trail.SpreadAngle = Vector2.new(40, 40)

	local mouth = Common.host("HT_DragonMouth", anchor, folder)
	local fire = Common.emitter(
		mouth,
		Lib.VsFlameBurst,
		ColorSequence.new({
			ColorSequenceKeypoint.new(0, PALETTE.hot),
			ColorSequenceKeypoint.new(0.45, PALETTE.light),
			ColorSequenceKeypoint.new(1, PALETTE.mid),
		}),
		FxKit.fade(0, 7, 1, 20),
		NumberRange.new(0.45, 0.6),
		NumberRange.new(60, 85)
	)
	-- half light emission: at 1 the gold and green add up to white puffs (film 2026-12-11)
	fire.LightEmission = 0.45
	fire.Transparency = FxKit.fade(0, 0.1, 0.6, 0.3, 1, 1)
	fire.EmissionDirection = Enum.NormalId.Top
	fire.SpreadAngle = Vector2.new(8, 8)
	fire.Rate = 70 * FxKit.QUALITY
	local embers = Common.emitter(
		mouth,
		Lib.GlowingEmbers,
		ColorSequence.new(PALETTE.hot, PALETTE.light),
		FxKit.fade(0, 1.2, 1, 0),
		NumberRange.new(0.6, 1),
		NumberRange.new(30, 60)
	)
	embers.EmissionDirection = Enum.NormalId.Top
	embers.SpreadAngle = Vector2.new(25, 25)
	embers.Rate = 30 * FxKit.QUALITY

	-- 0.00: the burst the head forms out of, and the glow of its eyes inside it
	local start = pose(0)
	local born = anchor * start.head
	local burst = Common.host("HT_DragonBurst", born, folder)
	local smoke = Common.emitter(
		burst,
		Lib.MxSmokeRollA,
		ColorSequence.new(PALETTE.mid, PALETTE.deep),
		FxKit.fade(0, 7, 1, 16),
		NumberRange.new(0.7, 1.1),
		NumberRange.new(10, 18)
	)
	smoke.LightEmission = 0.3
	smoke.SpreadAngle = Vector2.new(180, 180)
	smoke.Transparency = FxKit.fade(0, 0.2, 0.7, 0.5, 1, 1)
	Common.emit(smoke, 14)
	local glint = Common.emitter(
		burst,
		Lib.GlowingEmbers,
		ColorSequence.new(PALETTE.hot, PALETTE.light),
		FxKit.fade(0, 1.5, 1, 0),
		NumberRange.new(0.4, 0.7),
		NumberRange.new(12, 24)
	)
	glint.SpreadAngle = Vector2.new(180, 180)
	Common.emit(glint, 10)

	local copyStart = if copy then copy:GetPivot() else nil
	local closed, gulped, fired, faded, lit = false, false, false, false, false
	local started = os.clock()
	local connection: RBXScriptConnection? = nil
	local function finish()
		if connection then
			connection:Disconnect()
			connection = nil
		end
		trail.Enabled = false
		fire.Enabled = false
		embers.Enabled = false
		task.delay(1.2, function()
			folder:Destroy()
			if copy then
				copy:Destroy()
			end
		end)
	end
	connection = RunService.Heartbeat:Connect(function()
		local ok, problem = pcall(function()
			local t = os.clock() - started
			if t >= Track.length then
				for _, made in { head, jaw, eyes } do
					for _, part in made.parts do
						part.Transparency = 1
					end
				end
				finish()
				return
			end
			local p = pose(t)
			local headAt = anchor * p.head
			place(head, headAt, p.scale, p.show)
			place(jaw, anchor * p.jaw, p.scale, p.show)
			place(eyes, headAt, p.scale, p.show)
			back.CFrame = headAt * CFrame.new(0, 1.5 * p.scale, 3 * p.scale)
			-- the mouth host's +Y runs along the snout (the head's -Z), so fire leaves the open jaws
			mouth.CFrame = headAt
				* CFrame.new(0, 0, -MOUTH * p.scale)
				* CFrame.Angles(-math.pi / 2, 0, 0)
			trail.Enabled = t > 0.3 and t < Track.beats.fade

			if copy and copyStart then
				if p.copyShow > 0.01 then
					copy:PivotTo(anchor * p.copy)
				end
				Common.fadeCopy(copy, 1 - p.copyShow)
			end
			if not closed and t >= Track.beats.close then
				closed = true
				Common.flash((anchor * p.copy).Position, 10, PALETTE.hot)
			end
			if not gulped and t >= Track.beats.gulp then
				gulped = true
				Common.flash((headAt * CFrame.new(THROAT * p.scale)).Position, 7, PALETTE.light)
			end
			if not fired and t >= Track.beats.fireStart then
				fired = true
				fire.Enabled = true
				embers.Enabled = true
			end
			if not lit and t >= Track.beats.fireStart then
				lit = true
				-- the fire IS the class light: the column stands on the open mouth, leaning as the place's light does,
				-- up to the usual height above the floor (film 2026-12-11: from the crossing it read as a second thing)
				local at = mouth.Position
				local up = Vector3.new(where.upX, where.upY, where.upZ)
				local rise = math.max(20, floorY + Common.LIGHT_ABOVE_FLOOR - at.Y)
				Common.light(at, up, rise / math.max(up.Y, 0.2), PALETTE)
			end
			if not faded and t >= Track.beats.fireEnd then
				faded = true
				fire.Enabled = false
				embers.Enabled = false
				burst.CFrame = headAt -- it sinks back into smoke where it is
				Common.emit(smoke, 8)
			end
		end)
		if not ok then
			warn("[RingOut] Dragon:", problem)
			finish()
		end
	end)
end

return Dragon
