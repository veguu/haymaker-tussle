--!strict
-- EnvironmentKit - turns a resolved environment preset (Core/Environment.resolve over Config/MapEnvironments)
-- into the place: Lighting and its effects, the wind (GlobalWind and the grass, GrassField), the
-- drifting cartoon clouds, the falling leaves, and the slow bob of a map's floating scenery. Used by EnvironmentController at runtime and by the Edit-mode preview.
--
-- ONE OWNER: this is the only thing that writes Lighting. It adopts the first Sky / Atmosphere / Bloom /
-- ColorCorrection / SunRays / DepthOfField it finds in Lighting (creating HT_* ones if missing) and switches off any
-- extra copies of the post effects, so two systems never fight over the look.
--
-- A Scene is everything one map adds to the world. It's built unparented (so an incoming map's sky can be
-- made while the screen is still covered), shown in one step, moved by `step(t)` from the shared server
-- clock, and destroyed whole, so nothing from an outgoing map can survive into the next.
--
-- EDIT-MODE PREVIEW (Studio command bar or MCP, no Play needed):
--   local Kit = require(game.ReplicatedStorage.Shared.EnvironmentKit)
--   Kit.preview("meadow", Vector3.new(0, 100, 0))   -- lighting snapshot taken, clouds/leaves built
--   Kit.endPreview()                                  -- Lighting restored, preview parts removed
-- Run endPreview before saving: the preview is for looking, not for keeping in the place.

local Lighting = game:GetService("Lighting")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Environment = require(script.Parent.Core.Environment)
local FieldGrassField = require(script.Parent.FieldGrassField)
local GrassField = require(script.Parent.GrassField)
local MapExtras = require(script.Parent.MapExtras)
local PlantField = require(script.Parent.PlantField)
local Envs = require(script.Parent.Config.MapEnvironments)

local EnvironmentKit = {}

-- the player's graphics slider (1..10), nil on Automatic or where it can't be read (Core/Environment.hazeDensity)
local function savedQuality(): number?
	local ok, v = pcall(function()
		return (UserSettings():GetService("UserGameSettings") :: any).SavedQualityLevel
	end)
	if not ok or typeof(v) ~= "EnumItem" or v == Enum.SavedQualitySetting.Automatic then
		return nil
	end
	return (v :: EnumItem).Value
end

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

-- The Lighting children this kit owns, by class.
local OWNED = {
	{ class = "Sky", name = "HT_Sky", effect = false },
	{ class = "Atmosphere", name = "HT_Atmosphere", effect = false },
	{ class = "BloomEffect", name = "HT_Bloom", effect = true },
	{ class = "ColorCorrectionEffect", name = "HT_Grade", effect = true },
	{ class = "SunRaysEffect", name = "HT_SunRays", effect = true },
	{ class = "DepthOfFieldEffect", name = "HT_DistanceBlur", effect = true },
}

local LIGHTING_PROPS = {
	"ClockTime",
	"GeographicLatitude",
	"Brightness",
	"ColorShift_Top",
	"ColorShift_Bottom",
	"Ambient",
	"OutdoorAmbient",
	"ShadowSoftness",
	"EnvironmentDiffuseScale",
	"EnvironmentSpecularScale",
	"ExposureCompensation",
	"GlobalShadows",
}
local CHILD_PROPS: { [string]: { string } } = {
	Sky = {
		"SunAngularSize",
		"SkyboxBk",
		"SkyboxDn",
		"SkyboxFt",
		"SkyboxLf",
		"SkyboxRt",
		"SkyboxUp",
	},
	Atmosphere = { "Density", "Offset", "Color", "Decay", "Glare", "Haze" },
	BloomEffect = { "Enabled", "Intensity", "Size", "Threshold" },
	ColorCorrectionEffect = { "Enabled", "Brightness", "Contrast", "Saturation", "TintColor" },
	SunRaysEffect = { "Enabled", "Intensity", "Spread" },
	DepthOfFieldEffect = {
		"Enabled",
		"FarIntensity",
		"NearIntensity",
		"FocusDistance",
		"InFocusRadius",
	},
}

-- The first child of a class (adopted), or a new HT_ one; extra post effects of that class are switched off.
local function own(spec: any, created: { Instance }?): Instance
	local first: Instance? = nil
	for _, child in Lighting:GetChildren() do
		if child.ClassName == spec.class then
			if not first then
				first = child
			elseif spec.effect then
				(child :: any).Enabled = false
			end
		end
	end
	if first then
		return first
	end
	local made = Instance.new(spec.class)
	made.Name = spec.name
	made.Parent = Lighting
	if created then
		table.insert(created, made)
	end
	return made
end

--- Apply a resolved preset's lighting. Instant: call it while the screen is covered.
function EnvironmentKit.applyLighting(p: any, created: { Instance }?)
	local L = Lighting :: any
	L.GlobalShadows = true
	L.ClockTime = p.sun.clockTime
	L.GeographicLatitude = p.sun.latitude
	L.Brightness = p.sun.brightness
	L.ColorShift_Top = rgb(p.sun.colour)
	L.ColorShift_Bottom = rgb(p.ambient.bottom)
	L.Ambient = rgb(p.ambient.ambient)
	L.OutdoorAmbient = rgb(p.ambient.outdoor)
	L.ShadowSoftness = p.ambient.shadowSoftness
	L.EnvironmentDiffuseScale = p.ambient.diffuse
	L.EnvironmentSpecularScale = p.ambient.specular
	L.ExposureCompensation = p.exposure
	local gx, gz = Environment.wind(p.wind.direction)
	workspace.GlobalWind = Vector3.new(gx, 0, gz) * (p.wind.global or 0)

	local sky = own(OWNED[1], created) :: Sky
	sky.SunAngularSize = p.sky.sunAngularSize
	-- the sky's own pictures (a preset's sky.textures: side, up, down); none keeps the place's
	local tex = p.sky.textures
	if tex then
		sky.SkyboxBk, sky.SkyboxFt, sky.SkyboxLf, sky.SkyboxRt =
			tex.side, tex.side, tex.side, tex.side
		sky.SkyboxUp, sky.SkyboxDn = tex.up, tex.down
	end
	local atmo = own(OWNED[2], created) :: Atmosphere
	atmo.Density = p.atmosphere.density
	atmo.Offset = p.atmosphere.offset
	atmo.Color = rgb(p.atmosphere.colour)
	atmo.Decay = rgb(p.atmosphere.decay)
	atmo.Glare = p.atmosphere.glare
	atmo.Haze = p.atmosphere.haze
	local bloom = own(OWNED[3], created) :: BloomEffect
	bloom.Enabled = true
	bloom.Intensity = p.bloom.intensity
	bloom.Size = p.bloom.size
	bloom.Threshold = p.bloom.threshold
	local grade = own(OWNED[4], created) :: ColorCorrectionEffect
	grade.Enabled = true
	grade.Brightness = p.grade.brightness
	grade.Contrast = p.grade.contrast
	grade.Saturation = p.grade.saturation
	grade.TintColor = rgb(p.grade.tint)
	local rays = own(OWNED[5], created) :: SunRaysEffect
	rays.Enabled = p.sunRays.intensity > 0
	rays.Intensity = p.sunRays.intensity
	rays.Spread = p.sunRays.spread
	-- the distance blur (owner 2026-11-26: "some sort of blur in the distance so it makes the isaldns from far out
	-- hard to see, this should apply to everything"): sharp out to `inFocusRadius` studs from the camera, softening
	-- past it; off on phones when the preset says so (the atmosphere's haze still softens the far islands there)
	local blur = own(OWNED[6], created) :: DepthOfFieldEffect
	local b = p.blur
	local phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	blur.Enabled = b ~= nil and b.farIntensity > 0 and not (phone and b.phone == false)
	if b then
		blur.FarIntensity = b.farIntensity
		blur.NearIntensity = 0
		blur.FocusDistance = b.focusDistance or 0
		blur.InFocusRadius = b.inFocusRadius
	end
	EnvironmentKit.applyHaze(p, created)
end

--- The haze's density for this player's graphics (Core/Environment.hazeDensity): thicker where the distance blur can't
--- draw, if the preset says so. Run again when the player moves the graphics slider (EnvironmentController).
function EnvironmentKit.applyHaze(p: any, created: { Instance }?)
	local atmo = own(OWNED[2], created) :: Atmosphere
	local blur = own(OWNED[6], created) :: DepthOfFieldEffect
	atmo.Density = Environment.hazeDensity(p.atmosphere, savedQuality(), blur.Enabled)
end

--- Everything applyLighting can change, recorded so `restore()` puts it back (the Edit preview uses it).
function EnvironmentKit.snapshotLighting(): () -> ()
	local saved: { [Instance]: { [string]: any } } = {}
	local function keep(inst: Instance, props: { string })
		local t = {}
		for _, name in props do
			t[name] = (inst :: any)[name]
		end
		saved[inst] = t
	end
	keep(Lighting, LIGHTING_PROPS)
	keep(workspace, { "GlobalWind" })
	for _, child in Lighting:GetChildren() do
		local props = CHILD_PROPS[child.ClassName]
		if props then
			keep(child, props)
		end
	end
	return function()
		for inst, t in saved do
			if inst.Parent or inst == Lighting or inst == workspace then
				for name, value in t do
					(inst :: any)[name] = value
				end
			end
		end
	end
end

local function plain(part: BasePart, colour: Color3)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Locked = true
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Color = colour
end

local function ball(name: string, r: number, colour: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.one * (2 * r)
	plain(part, colour)
	return part
end

-- An ellipsoid: a block with a sphere mesh filling it.
local function ellipsoid(name: string, size: Vector3, colour: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	plain(part, colour)
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = part
	return part
end

type Piece = { part: BasePart, offset: Vector3, role: string? }
type Cloud = { entry: any, pieces: { Piece } }
type Mote = { part: BasePart, spot: any, spotIndex: number, i: number }
type Bob = { part: BasePart, home: CFrame, rule: any, phase: number }

export type Scene = {
	folder: Folder,
	show: (self: Scene, parent: Instance) -> (),
	bind: (self: Scene, mapModel: Instance?) -> (),
	step: (self: Scene, t: number) -> (),
	destroy: (self: Scene) -> (),
	counts: (self: Scene) -> (number, number, number, number),
}

-- One cloud from rounded parts: white masses over a pale-blue flattened base, the base's top hidden inside
-- the masses so it shows as the underside and a thin blue band at the flat line. Far clouds are softened.
local function buildCloud(
	entry: any,
	index: number,
	clouds: any,
	atmoColour: Color3,
	folder: Folder
): { Piece }
	local d = math.sqrt(entry.x * entry.x + entry.z * entry.z)
	local fade = Environment.cloudFade(clouds, d)
	local top = rgb(clouds.top)
	local under = rgb(clouds.under):Lerp(top, fade)
	top = top:Lerp(atmoColour, fade * 0.35)
	under = under:Lerp(atmoColour, fade * 0.35)
	local model = Instance.new("Model")
	model.Name = `Cloud_{index}`
	local pieces: { Piece } = {}
	for k, m in Environment.cloudMasses(entry, index) do
		if m.wisp then
			local w =
				ellipsoid(`Wisp{k}`, Vector3.new(m.r * 3, m.r * 0.9, m.r * 2), top:Lerp(under, 0.5))
			w.Parent = model
			table.insert(
				pieces,
				{ part = w, offset = Vector3.new(m.x, m.y + m.r * 0.15, m.z), role = "wisp" }
			)
		else
			local b = ball(`Mass{k}`, m.r, top)
			b.Parent = model
			table.insert(pieces, { part = b, offset = Vector3.new(m.x, m.y, m.z), role = "top" })
			local flat = m.y - m.r * 0.55
			local base = ellipsoid(`Under{k}`, Vector3.new(m.r * 1.8, m.r * 0.94, m.r * 1.8), under)
			base.Parent = model
			table.insert(
				pieces,
				{ part = base, offset = Vector3.new(m.x, flat, m.z), role = "under" }
			)
		end
	end
	model.Parent = folder
	return pieces
end

-- A drifting cloud's colours for its distance now (it changes as it crosses): the same softening as a fixed one.
local function recolour(pieces: { Piece }, d: number, clouds: any, atmoColour: Color3)
	local fade = Environment.cloudFade(clouds, d)
	local top = rgb(clouds.top)
	local under = rgb(clouds.under):Lerp(top, fade)
	top = top:Lerp(atmoColour, fade * 0.35)
	under = under:Lerp(atmoColour, fade * 0.35)
	for _, piece in pieces do
		piece.part.Color = if piece.role == "under"
			then under
			elseif piece.role == "wisp" then top:Lerp(under, 0.5)
			else top
	end
end

-- A cloud mesh supplied with the map (ReplicatedStorage.HT_MapAssets.<id>.Clouds.Cloud_<n>), placed whole.
local function assetCloud(template: Instance, index: number, folder: Folder): { Piece }
	local copy = template:Clone()
	copy.Name = `Cloud_{index}`
	local pieces: { Piece } = {}
	local pivot = if copy:IsA("Model")
		then copy:GetPivot()
		elseif copy:IsA("BasePart") then copy.CFrame
		else CFrame.identity
	for _, part in copy:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
			part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
				false, false, false, false
			table.insert(pieces, { part = part, offset = part.Position - pivot.Position })
		end
	end
	if copy:IsA("BasePart") then
		copy.Anchored = true
		copy.CanCollide, copy.CanQuery, copy.CanTouch, copy.CastShadow = false, false, false, false
		table.insert(pieces, { part = copy, offset = Vector3.zero })
	end
	copy.Parent = folder
	return pieces
end

--- Build a map's scene, unparented. `anchor` is the arena's centre on its surface; `mapId` finds supplied
--- assets. Call `bind(mapModel)` once the map's model is in, so its floating scenery bobs.
function EnvironmentKit.newScene(p: any, anchor: Vector3, mapId: string?): Scene
	local folder = Instance.new("Folder")
	folder.Name = "HT_Environment"
	local wx, wz = Environment.wind(p.wind.direction)
	local atmoColour = rgb(p.atmosphere.colour)

	local assets = mapId and ReplicatedStorage:FindFirstChild("HT_MapAssets")
	local supplied = assets and assets:FindFirstChild(mapId :: string)
	local cloudAssets = supplied and supplied:FindFirstChild("Clouds")

	local clouds: { Cloud } = {}
	for index, entry in p.clouds.list do
		local template = cloudAssets and cloudAssets:FindFirstChild(`Cloud_{index}`)
		local pieces = if template
			then assetCloud(template, index, folder)
			else buildCloud(entry, index, p.clouds, atmoColour, folder)
		table.insert(clouds, { entry = entry, pieces = pieces })
	end

	-- drifting clouds (Environment.driftCloud): one per lane, rebuilt as a new cloud each crossing
	type Drifter = {
		lane: any,
		index: number,
		cycle: number,
		pieces: { Piece },
		model: Instance?,
		alpha: number,
	}
	local drift = p.clouds.drift
	local drifters: { Drifter } = {}
	if drift then
		for li, lane in drift.lanes do
			local d: Drifter = {
				lane = lane,
				index = li,
				cycle = -math.huge,
				pieces = {},
				model = nil,
				alpha = -1,
			}
			table.insert(drifters, d)
		end
	end
	local driftParts: { BasePart } = {}
	local driftFrames: { CFrame } = {}
	local nextRecolour = -math.huge

	local motes: { Mote } = {}
	for si, spot in p.motes.list do
		for i = 1, spot.count do
			local colours = spot.colours or { { 110, 170, 80 } }
			local colour = rgb(colours[(i - 1) % #colours + 1])
			local part = Instance.new("Part")
			part.Name = `Mote{si}_{i}`
			part.Size = if spot.kind == "petal"
				then Vector3.new(0.55, 0.06, 0.4)
				else Vector3.new(0.9, 0.08, 0.55)
			plain(part, colour)
			part.Parent = folder
			table.insert(motes, { part = part, spot = spot, spotIndex = si, i = i })
		end
	end

	local bobs: { Bob } = {}
	local grass: GrassField.Field? = nil
	-- the field grass a fighter runs through (a map whose entry has `fieldGrass`; Shared/FieldGrassField)
	local fieldGrass: FieldGrassField.Field? = nil
	-- a map's spinners and phone path (Shared/MapExtras)
	local extras: MapExtras.Extras? = nil
	local plants: PlantField.Field? = nil
	-- the lobby is always there (LobbyService), so its plants keep moving while an arena is up, for everyone
	-- waiting or spectating in it; out of the camera's range they cost a distance check 4 times a second
	local lobbyPlants: PlantField.Field? = nil
	local lobbyWind: any = nil -- set by bind; while the lobby model hasn't reached this client, retried each second
	local lobbyRetryAt = 0
	local plantSpent, plantPeak, plantFrames, plantReportAt = 0, 0, 0, 0

	-- every moving part, in one list for a single BulkMoveTo per frame
	local parts: { BasePart } = {}
	local frames: { CFrame } = {}
	for _, c in clouds do
		for _, piece in c.pieces do
			table.insert(parts, piece.part)
			table.insert(frames, CFrame.identity)
		end
	end
	for _, m in motes do
		table.insert(parts, m.part)
		table.insert(frames, CFrame.identity)
	end

	local scene = {} :: any
	scene.folder = folder

	function scene.step(_self: Scene, t: number)
		local n = 0
		for _, c in clouds do
			local x, y, z = Environment.cloudCentre(c.entry, wx, wz, t)
			local centre = anchor + Vector3.new(x, y, z)
			for _, piece in c.pieces do
				n += 1
				frames[n] = CFrame.new(centre + piece.offset)
			end
		end
		for _, m in motes do
			n += 1
			local x, y, z, spin, alpha = Environment.mote(m.spot, m.spotIndex, m.i, t, wx, wz)
			frames[n] = CFrame.new(anchor + Vector3.new(x, y, z))
				* CFrame.Angles(spin, spin * 0.7, spin * 0.4)
			m.part.Transparency = 1 - alpha
		end
		if n > 0 then
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end
		if drift then
			local recolourNow = t >= nextRecolour or t < nextRecolour - 2
			if recolourNow then
				nextRecolour = t + 0.5
			end
			local dn = 0
			for _, d in drifters do
				local entry, alpha, cycle =
					Environment.driftCloud(drift, d.lane, d.index, wx, wz, t)
				if cycle ~= d.cycle then
					-- a new crossing: a new cloud (the old one had faded to nothing at the far end)
					if d.model then
						d.model:Destroy()
					end
					local holder = Instance.new("Folder")
					holder.Name = `Drift_{d.index}`
					d.pieces = buildCloud(
						entry,
						d.index * 1000 + cycle % 997,
						p.clouds,
						atmoColour,
						holder
					)
					holder.Parent = folder
					d.model = holder
					d.cycle = cycle
					d.alpha = -1
					recolour(
						d.pieces,
						math.sqrt(entry.x * entry.x + entry.z * entry.z),
						p.clouds,
						atmoColour
					)
				elseif recolourNow then
					recolour(
						d.pieces,
						math.sqrt(entry.x * entry.x + entry.z * entry.z),
						p.clouds,
						atmoColour
					)
				end
				-- fade in and out at the ends (only touched while it changes)
				if
					math.abs(alpha - d.alpha) > 0.02
					or (alpha >= 1 and d.alpha < 1)
					or (alpha <= 0 and d.alpha > 0)
				then
					d.alpha = alpha
					for _, piece in d.pieces do
						piece.part.Transparency = 1 - alpha
					end
				end
				local centre = anchor + Vector3.new(entry.x, entry.y, entry.z)
				for _, piece in d.pieces do
					dn += 1
					driftParts[dn] = piece.part
					driftFrames[dn] = CFrame.new(centre + piece.offset)
				end
			end
			for k = #driftParts, dn + 1, -1 do
				driftParts[k] = nil
				driftFrames[k] = nil
			end
			if dn > 0 then
				workspace:BulkMoveTo(driftParts, driftFrames, Enum.BulkMoveMode.FireCFrameChanged)
			end
		end
		for _, b in bobs do
			local w = 2 * math.pi * t / b.rule.period + b.phase
			local rise = (b.rule.rise or 0) * math.sin(w)
			local sway = (b.rule.sway or 0) * math.sin(w * 0.5)
			b.part.CFrame = b.home + Vector3.new(wx * sway, rise, wz * sway)
		end
		if not lobbyPlants and lobbyWind and t >= lobbyRetryAt then
			lobbyRetryAt = t + 1
			local lobbyFolder = workspace:FindFirstChild("HT_Lobby")
			local lobbyModel = lobbyFolder and lobbyFolder:FindFirstChild("Model")
			if lobbyModel then
				lobbyPlants = PlantField.new(lobbyModel, lobbyWind)
			end
		end
		if extras then
			extras:step(t)
		end
		if grass or fieldGrass or plants or lobbyPlants then
			local camera = workspace.CurrentCamera
			local at = camera and camera.CFrame.Position
			if grass then
				grass:step(t, at)
			end
			if fieldGrass then
				fieldGrass:step(t, at)
			end
			if plants or lobbyPlants then
				local clock = os.clock()
				if plants then
					plants:step(t, at)
				end
				if lobbyPlants then
					lobbyPlants:step(t, at)
				end
				-- What the moving plants cost, for the owner's testing: the scene folder's PlantAvgMs and
				-- PlantPeakMs attributes, about once a second (like HT_BarrierFx's AvgMs / PeakMs).
				local spent = os.clock() - clock
				plantSpent += spent
				plantPeak = math.max(plantPeak, spent)
				plantFrames += 1
				if clock >= plantReportAt then
					folder:SetAttribute("PlantAvgMs", plantSpent / plantFrames * 1000)
					folder:SetAttribute("PlantPeakMs", plantPeak * 1000)
					plantSpent, plantPeak, plantFrames, plantReportAt = 0, 0, 0, clock + 1
				end
			end
		end
	end

	function scene.show(self: Scene, parent: Instance)
		self:step(workspace:GetServerTimeNow())
		folder.Parent = parent
	end

	-- The active map's floating scenery that this preset bobs (bound once the map's model has arrived).
	function scene.bind(_self: Scene, mapModel: Instance?)
		for _, b in bobs do
			if b.part.Parent then
				b.part.CFrame = b.home
			end
		end
		table.clear(bobs)
		if grass then
			grass:destroy()
		end
		-- the map's low grass tufts, built on this client from its layout (nil when the map has none)
		grass = GrassField.new(mapModel, mapId, p.wind)
		if fieldGrass then
			fieldGrass:destroy()
			fieldGrass = nil
		end
		local fieldEntry = mapId and Envs.Maps[mapId :: string]
		if extras then
			extras:destroy()
			extras = nil
		end
		extras = MapExtras.new(mapModel, fieldEntry)
		if fieldEntry and fieldEntry.fieldGrass and fieldEntry.arena then
			fieldGrass = FieldGrassField.new(
				mapModel,
				fieldEntry.fieldGrass,
				p.wind,
				fieldEntry.arena.semiX,
				fieldEntry.arena.semiZ
			)
		end
		-- its flowers, plants, bushes, tree crowns and lilies, moved in the same wind (nil when it has none)
		if plants then
			plants:destroy()
		end
		if lobbyPlants then
			lobbyPlants:destroy()
		end
		-- The lobby's plants are its own kit dressing (LobbyService's persistent workspace.HT_Lobby.Model, folder
		-- Dressing), always in the lobby preset's wind. In the lobby state (no arena: workspace.HT_Map is there
		-- but empty) that is the only field; with an arena up, the arena's plants get their own in its wind.
		local entry = mapId and Envs.Maps[mapId :: string]
		local lobbyFolder = workspace:FindFirstChild("HT_Lobby")
		local lobbyModel = lobbyFolder and lobbyFolder:FindFirstChild("Model")
		local lobbyId: string? = nil
		for id, e in Envs.Maps do
			if (e :: any).lobby then
				lobbyId = id
				break
			end
		end
		lobbyWind = if lobbyId then Environment.resolve(Envs, lobbyId).wind else nil
		lobbyPlants = if lobbyModel and lobbyWind
			then PlantField.new(lobbyModel, lobbyWind)
			else nil
		plants = if entry and entry.lobby then nil else PlantField.new(mapModel, p.wind)
		if not mapModel then
			return
		end
		for _, inst in mapModel:GetDescendants() do
			if inst:IsA("BasePart") then
				local owner = inst.Name:gsub("_Line$", "")
				for _, rule in p.scenery.bob do
					if owner:match(rule.match) then
						-- ONE phase per rule, so every piece a rule moves (a balloon's envelope colours, basket,
						-- trim, ropes and burner are separate parts) bobs as one assembly. Fixed 2026-11-10: the
						-- phase came from each part's own name, so the pieces drifted apart as they bobbed.
						local phase = Environment.hash(#rule.match, rule.match:byte(-1) or 0, 5)
							* 2
							* math.pi
						table.insert(
							bobs,
							{ part = inst, home = inst.CFrame, rule = rule, phase = phase }
						)
						break
					end
				end
			end
		end
	end

	function scene.destroy(_self: Scene)
		for _, b in bobs do
			if b.part.Parent then
				b.part.CFrame = b.home
			end
		end
		table.clear(bobs)
		if grass then
			grass:destroy()
			grass = nil
		end
		if fieldGrass then
			fieldGrass:destroy()
			fieldGrass = nil
		end
		if extras then
			extras:destroy()
			extras = nil
		end
		if plants then
			plants:destroy()
			plants = nil
		end
		if lobbyPlants then
			lobbyPlants:destroy()
			lobbyPlants = nil
		end
		folder:Destroy()
	end

	function scene.counts(_self: Scene): (number, number, number, number)
		local tufts = 0
		if grass then
			tufts = grass:count()
		end
		return #clouds + #drifters, #motes, #bobs, tufts
	end

	return scene :: Scene
end

--- The resolved preset for a map id (the shared default for an unknown one).
function EnvironmentKit.preset(mapId: string?): any
	return Environment.resolve(Envs, mapId)
end

-- Edit-mode preview ------------------------------------------------------------------------------------
local PREVIEW = "HT_EnvPreview_TEMP"
-- the preview in progress (module state: Studio's command bar keeps required modules between runs)
local G = { HT_EnvPreviewState = nil :: any }

--- Show a map's environment in Edit mode around `anchor`. Takes a Lighting snapshot first.
function EnvironmentKit.preview(mapId: string, anchor: Vector3, mapModel: Instance?): string
	EnvironmentKit.endPreview()
	local restore = EnvironmentKit.snapshotLighting()
	local created: { Instance } = {}
	local p = EnvironmentKit.preset(mapId)
	EnvironmentKit.applyLighting(p, created)
	local scene = EnvironmentKit.newScene(p, anchor, mapId)
	scene:bind(mapModel)
	scene.folder.Name = PREVIEW
	scene:show(workspace)
	G.HT_EnvPreviewState = { restore = restore, created = created, scene = scene }
	local c, m, b, g = scene:counts()
	return `previewing {mapId}: {c} clouds, {m} leaves, {b} bobbing parts, {g} grass tufts`
end

--- Move the Edit preview's clouds and leaves to time `t` (to look at another moment of the sway).
function EnvironmentKit.previewAt(t: number)
	local state = G.HT_EnvPreviewState
	if state then
		state.scene:step(t)
	end
end

--- Put Lighting back as it was and remove the preview parts.
function EnvironmentKit.endPreview(): string
	local stray = workspace:FindFirstChild(PREVIEW)
	local previewState = G.HT_EnvPreviewState
	if not previewState then
		if stray then
			stray:Destroy()
		end
		return "no preview"
	end
	previewState.scene:destroy()
	previewState.restore()
	for _, inst in previewState.created do
		inst:Destroy()
	end
	G.HT_EnvPreviewState = nil
	return "preview ended, Lighting restored"
end

return EnvironmentKit
