-- castle_life_luau.py's: MAP 4's LIFE into ServerStorage.HT_Maps.Castle (its docstring says what this does). Run in EDIT; a play
-- test's SERVER takes it too (a look before anything in the place changes: work/map4s-2). Safe to run again.
local SS = game:GetService("ServerStorage")
local PLAYING = game:GetService("RunService"):IsRunning()
local CENTER = Vector3.new(3000, 100, 0)
local NODES = @NODES@
local DRAGON = @DRAGON@
local RIBBONS = @RIBBONS@
local AIR = @AIR@
local SHEETS = @SHEETS@
local MODEL = SS.HT_Maps:FindFirstChild("Castle")
assert(MODEL, "no ServerStorage.HT_Maps.Castle")
local PIV = MODEL:GetPivot()
assert((PIV.Position - CENTER).Magnitude < 0.01, "the Castle is not where its build says")
local function V(t)
	return Vector3.new(t[1], t[2], t[3])
end
local function CF(t)
	return CFrame.new(table.unpack(t))
end
local function folder(parent, name)
	local f = parent:FindFirstChild(name)
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = parent
	end
	return f
end
local function fresh(parent, name)
	local f = parent:FindFirstChild(name)
	if f then
		f:Destroy()
	end
	return folder(parent, name)
end
local SHADOW = true -- the dragon's shadow on the fighting floor (about 5 s of its 24 s lap): HIS PICK A, 2026-12-03 (sheet 21)
local report = {}
if not PLAYING and not MODEL:FindFirstChild("HT_Life") then
	local archive = SS:FindFirstChild("HT_MapsArchive") or folder(SS, "HT_MapsArchive")
	local backup = MODEL:Clone()
	backup.Name = "Castle_before_life_" .. os.date("!%Y%m%d%H%M")
	backup.Parent = archive
	table.insert(report, "backup " .. backup.Name)
end
local life = folder(MODEL, "HT_Life")

-- 1. the map's own moving parts
local moved, far = 0, 0
for name, x in NODES do
	local p = MODEL:FindFirstChild(name, true)
	assert(p and p:IsA("BasePart"), "the map has no " .. name)
	local off = (PIV * CF(x[2])):Inverse() * p.CFrame
	p:SetAttribute("HT_PivotOffset", off)
	if x[3] then
		p:SetAttribute("HT_Offset", off.Position)
		p:SetAttribute("HT_BaseSize", p.Size)
	end
	far = math.max(far, off.Position.Magnitude)
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
	p.CastShadow = false
	p.Parent = folder(life, x[1])
	moved += 1
end
table.insert(report, moved .. " parts")

-- 2. the ribbons: beams from the garland (it turns with the dancers) to each hand
local beams = 0
for _, r in RIBBONS do
	local garland, dancer = MODEL:FindFirstChild(r.garland, true), MODEL:FindFirstChild(r.dancer, true)
	local mesh = MODEL:FindFirstChild(r.mesh, true)
	if mesh then
		mesh:Destroy()
	end
	local key = "Ribbon_" .. string.match(r.mesh, "%d+$")
	for _, h in { garland, dancer } do
		for _, c in h:GetChildren() do
			if c.Name == key then
				c:Destroy()
			end
		end
	end
	local top, foot = Instance.new("Attachment"), Instance.new("Attachment")
	top.Name, foot.Name = key, key
	top.Parent, foot.Parent = garland, dancer
	top.WorldPosition, foot.WorldPosition = PIV:PointToWorldSpace(V(r.top)), PIV:PointToWorldSpace(V(r.foot))
	local b = Instance.new("Beam")
	b.Name = key
	b.Attachment0, b.Attachment1 = top, foot
	b.Width0, b.Width1 = r.width * 0.8, r.width * 0.8
	b.FaceCamera = true
	b.Segments = 1
	b.Color = ColorSequence.new(Color3.fromRGB(table.unpack(r.colour)))
	b.Transparency = NumberSequence.new(0)
	b.LightInfluence = 1
	b.LightEmission = 0
	b.Parent = garland
	beams += 1
end
table.insert(report, beams .. " ribbon beams")

-- 3. the dragon: two skinned meshes riding on its Body's node, a bone a piece (Shared/MapLifeTracks turns them)
local imp = SS:FindFirstChild("CastleDragonImport")
if imp then
	local f = fresh(life, "Dragon")
	for _, s in DRAGON.skins do
		local p
		for _, d in imp:GetDescendants() do
			if d:IsA("MeshPart") and string.gsub(d.Name, "%.%d%d%d$", "") == s.name then
				p = d
			end
		end
		assert(p, "the dragon's import has no " .. s.name)
		assert(p.HasSkinnedMesh, s.name .. " came in without its bones")
		-- Roblox's importer hangs every bone on the model's RootPart (seen 2026-12-03): each mesh takes its own, where they stand
		for _, x in DRAGON.bones do
			if x.skin == s.name then
				for _, d in imp:GetDescendants() do
					if d:IsA("Bone") and d.Name == x.name and not d.Parent:IsA("Bone") and d.Parent ~= p then
						local at = p.CFrame:ToObjectSpace(d.WorldCFrame)
						d.Parent = p
						d.CFrame = at
					end
				end
			end
		end
		local q = p:Clone()
		for _, d in q:GetDescendants() do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") then
				d:Destroy()
			end
		end
		local made = {}
		for _, d in q:GetDescendants() do
			if d:IsA("Bone") then
				d.Name = string.gsub(d.Name, "%.%d%d%d$", "")
				made[d.Name] = d
			end
		end
		local built = false
		if next(made) == nil then -- (a play test's in-memory mesh: its bones by hand, about the mesh's middle)
			built = true
			local places = {}
			for _, x in DRAGON.bones do
				if x.skin == s.name then
					local bone = Instance.new("Bone")
					bone.Name = x.name
					local par = made[x.parent]
					local from = if par then places[x.parent] else V(s.mid)
					places[x.name] = V(x.at)
					bone.CFrame = CFrame.new(V(x.at) - from)
					bone.Parent = par or q
					made[x.name] = bone
				end
			end
		end
		-- where the mesh stands from the Body's node: its bones' rest places against the model's (one turn about y, one move)
		local A, E, ca, ce = {}, {}, Vector3.zero, Vector3.zero
		for _, x in DRAGON.bones do
			if x.skin == s.name then
				local bone = assert(made[x.name], s.name .. " has no bone " .. x.name)
				table.insert(A, q.CFrame:PointToObjectSpace(bone.WorldPosition))
				table.insert(E, V(x.at))
			end
		end
		for i = 1, #A do
			ca += A[i] / #A
			ce += E[i] / #A
		end
		local sd, sc = 0, 0
		for i = 1, #A do
			local u, e = A[i] - ca, E[i] - ce
			sd += u.X * e.X + u.Z * e.Z
			sc += u.Z * e.X - u.X * e.Z
		end
		local off = CFrame.new(ce) * CFrame.Angles(0, math.atan2(sc, sd), 0) * CFrame.new(-ca)
		local worst = 0
		for i = 1, #A do
			worst = math.max(worst, (off * A[i] - E[i]).Magnitude)
		end
		assert(worst < 0.05, string.format("%s: its bones do not sit on the model's, worst %.3f", s.name, worst))
		q.Name = s.name
		q.Anchored = true
		q.CanCollide, q.CanQuery, q.CanTouch = false, false, false
		q.CastShadow = SHADOW
		q.Color = Color3.new(1, 1, 1)
		q.Material = Enum.Material.SmoothPlastic
		if SHEETS[s.sheet] ~= "" then
			q.TextureID = "rbxassetid://" .. SHEETS[s.sheet]
		end
		if not PLAYING then
			q.RenderFidelity = Enum.RenderFidelity.Precise
			q.CollisionFidelity = Enum.CollisionFidelity.Box
		end
		q:SetAttribute("HT_Skin", "Dragon_Body")
		q:SetAttribute("HT_PivotOffset", off)
		q.CFrame = PIV * CF(DRAGON.at) * off
		q.Parent = f
		table.insert(
			report,
			string.format(
				"%s %d bones%s, worst %.4f",
				s.name,
				#A,
				if built then " (by hand)" else "",
				worst
			)
		)
	end
	if not PLAYING then
		imp:Destroy()
	end
elseif life:FindFirstChild("Dragon") then
	table.insert(report, "the dragon stays as it was")
else
	table.insert(report, "NO dragon (no CastleDragonImport)")
end

-- 4. smoke, sparks (castle_life.py air(): puffs a second, how high, how big, the wind's pull)
local old = life:FindFirstChild("Fx")
if old then
	old:Destroy()
end
local fx = Instance.new("Part")
fx.Name = "Fx"
fx.Size = Vector3.one
fx.Transparency = 1
fx.Anchored = true
fx.CanCollide, fx.CanQuery, fx.CanTouch, fx.CastShadow = false, false, false, false
fx.CFrame = PIV
fx.Parent = life
local WIND = Vector3.new(1, 0, -0.35).Unit
local function seq(t)
	local k = {}
	for _, q in t do
		table.insert(k, NumberSequenceKeypoint.new(q[1], q[2], q[3] or 0))
	end
	return NumberSequence.new(k)
end
local function at(name, p)
	local a = Instance.new("Attachment")
	a.Name = name
	a.Position = V(p)
	a.Parent = fx
	return a
end
local function scaled(list, k)
	local out = {}
	for i, q in list do
		out[i] = { q[1], q[2] * k }
	end
	return out
end
for i, s in AIR.smoke do
	local e = Instance.new("ParticleEmitter")
	e.Name = "Smoke"
	local big = s.big
	local life_, rise, r = if big then 8 else 6, if big then 130 else 36, if big then 32 else 7.4
	e.Texture = "rbxassetid://97818702295807" -- Maps 1 and 3's smoke: a flipbook, 4 x 4, a puff fraying into wisps
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.Color = ColorSequence.new(if big then Color3.fromRGB(88, 82, 94) else Color3.fromRGB(236, 234, 234))
	e.LightInfluence = 0.3
	-- (the forge's plume is 900 studs off in the haze: darker and thicker than the preview's 150 grey, which vanished there)
	e.Rate = if big then 3 else 10 / 6
	e.Lifetime = NumberRange.new(life_)
	e.Speed = NumberRange.new(rise / life_ * 0.94, rise / life_ * 1.06)
	e.SpreadAngle = Vector2.new(3, 3)
	e.EmissionDirection = Enum.NormalId.Top
	e.Acceleration = WIND * (2 * rise * 0.75 / life_ ^ 2)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-8, 8)
	e.Size = seq(scaled({ { 0, 0.3 }, { 0.14, 1.1 }, { 0.55, 1.85 }, { 1, 2.3 } }, r))
	e.Transparency = seq(if big
		then { { 0, 1 }, { 0.1, 0.12 }, { 0.55, 0.4 }, { 1, 1 } }
		else { { 0, 1 }, { 0.12, 0.5 }, { 0.55, 0.68 }, { 1, 1 } })
	e.Parent = at(string.format("Smoke_%02d", i), s.at)
end
local sparks = 0
for _, list in { AIR.fire, AIR.forge } do
	for _, s in list do
		sparks += 1
		local e = Instance.new("ParticleEmitter")
		e.Name = "Sparks"
		e.Texture = "rbxassetid://119052464621710" -- FxKit Glow
		e.Color = ColorSequence.new(Color3.fromRGB(255, 176, 70))
		e.LightEmission = 1
		e.LightInfluence = 0
		e.Brightness = 2
		e.Rate = 4
		e.Lifetime = NumberRange.new(1.6, 2.2)
		e.Speed = NumberRange.new(13, 18)
		e.SpreadAngle = Vector2.new(12, 12)
		e.EmissionDirection = Enum.NormalId.Top
		e.Acceleration = WIND * 2
		e.Size = seq({ { 0, 1 }, { 0.3, 3 }, { 1, 0.3 } })
		e.Transparency = seq({ { 0, 0.1 }, { 0.6, 0.2 }, { 1, 1 } })
		e.Parent = at(string.format("Sparks_%02d", sparks), s.at)
	end
end
table.insert(report, string.format("%d smokes, %d sparks", #AIR.smoke, sparks))

-- the birds: shapes the game already has, plain white and plain black, bigger (castle_life.py: 12-stud doves, 14-stud ravens)
local birds = fresh(life, "Birds")
local function flock(src, scale, colour, first, rows)
	local made = 0
	for k, count in rows do
		for b = 1, count do
			local f = Instance.new("Folder")
			f.Name = string.format("Bird_%d_%02d", first + k - 1, b)
			f:SetAttribute("HT_Flock", first + k - 1)
			f:SetAttribute("HT_Bird", b)
			for _, p in src:GetChildren() do
				if p:IsA("MeshPart") then
					local q = p:Clone()
					q.Size = p.Size * scale
					q.TextureID = ""
					q.Color = colour
					q.Material = Enum.Material.SmoothPlastic
					q.CastShadow = false
					local o = p:GetAttribute("HT_PivotOffset")
					q:SetAttribute("HT_PivotOffset", CFrame.new(o.Position * scale) * o.Rotation)
					local h = p:GetAttribute("HT_Hinge")
					if h then
						q:SetAttribute("HT_Hinge", h * scale)
					end
					q.CFrame = PIV * CFrame.new(V(if first == 1 then AIR.dove else AIR.raven))
					q.Parent = f
				end
			end
			f.Parent = birds
			made += 1
		end
	end
	return made
end
local MAPS = SS.HT_Maps
local doves = flock(MAPS.Meadow.HT_Life.Birds.Bird_1_01, 2.3, Color3.fromRGB(250, 248, 242), 1, { 3, 3, 3 })
local ravens = flock(MAPS.Quarry.HT_Life.Birds.Jackdaw_1, 1.4, Color3.fromRGB(46, 42, 52), 4, { 3, 3 })
table.insert(report, doves .. " doves, " .. ravens .. " ravens")
return table.concat(report, "; ")
