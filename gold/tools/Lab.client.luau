-- The lab: mixes layers from the artists' originals by texture id, from a JSON recipe in workspace attribute "Recipe".
local RS, TS, Http, Debris =
	game:GetService("ReplicatedStorage"),
	game:GetService("TweenService"),
	game:GetService("HttpService"),
	game:GetService("Debris")
local L = game.Lighting
for _, e in L:GetChildren() do
	e:Destroy()
end
L.Brightness, L.Ambient, L.OutdoorAmbient =
	2.2, Color3.fromRGB(88, 98, 122), Color3.fromRGB(114, 126, 154)
L.ClockTime, L.ExposureCompensation, L.FogEnd = 15, -0.15, 1e6
local bloom = Instance.new("BloomEffect")
bloom.Intensity, bloom.Size, bloom.Threshold, bloom.Parent = 0.35, 24, 1.6, L
local src, meshes = {}, {}
for _, d in RS:WaitForChild("Show"):GetDescendants() do
	if d:IsA("ParticleEmitter") then
		local id = d.Texture:match("%d+$")
		local c, r = tostring(d:GetAttribute("Grid")):match("^(%d+)x(%d+)$")
		if c then
			d.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom;
			(d :: any).FlipbookSizeX = tonumber(c);
			(d :: any).FlipbookSizeY = tonumber(r)
		end
		if id and not src[id] then
			src[id] = d
		end
	end
end
for _, m in RS:WaitForChild("Meshes"):GetChildren() do
	meshes[tostring(tonumber(m.Name))] = m
end
local function floor(x, c)
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.Position, p.Color, p.Material =
		true, Vector3.new(150, 2, 300), Vector3.new(x, 499, 0), c, Enum.Material.SmoothPlastic
	p.Parent = workspace
end
floor(-75, Color3.fromRGB(110, 168, 92))
floor(75, Color3.fromRGB(236, 238, 242))
local function rig(x, c)
	local function b(s, o)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.Size, p.Position, p.Color, p.Material =
			true, false, s, Vector3.new(x, 500, 0) + o, c, Enum.Material.SmoothPlastic
		p.TopSurface = 0
		p.Parent = workspace
	end
	b(Vector3.new(2, 2, 1), Vector3.new(0, 3, 0))
	b(Vector3.new(1, 2, 1), Vector3.new(-1.5, 3, 0))
	b(Vector3.new(1, 2, 1), Vector3.new(1.5, 3, 0))
	b(Vector3.new(0.96, 2, 1), Vector3.new(-0.5, 1, 0))
	b(Vector3.new(0.96, 2, 1), Vector3.new(0.5, 1, 0))
	b(Vector3.new(1.2, 1.2, 1.2), Vector3.new(0, 4.6, 0))
end
rig(-30, Color3.fromRGB(240, 150, 30))
rig(30, Color3.fromRGB(240, 150, 30))
rig(-38, Color3.fromRGB(60, 60, 66))
rig(22, Color3.fromRGB(60, 60, 66))
workspace:SetAttribute("X", -30)
workspace:SetAttribute("V", 30)
for _, g in game.Players.LocalPlayer:WaitForChild("PlayerGui"):GetChildren() do
	if g:IsA("ScreenGui") then
		g.Enabled = false
	end
end
game:GetService("RunService"):BindToRenderStep("Lab", Enum.RenderPriority.Last.Value + 9, function()
	local v, x = workspace:GetAttribute("V"), workspace:GetAttribute("X")
	local at = Vector3.new(x, 503, 0)
	workspace.CurrentCamera.FieldOfView = 70
	workspace.CurrentCamera.CFrame =
		CFrame.lookAt(at + Vector3.new(v * 0.25, v * 0.28, v), at + Vector3.new(0, 1, 0))
end)
local function hex(h)
	return Color3.fromHex(h)
end
local function seq(list)
	if #list == 1 then
		return ColorSequence.new(hex(list[1]))
	end
	local k = {}
	for i, h in list do
		k[i] = ColorSequenceKeypoint.new((i - 1) / (#list - 1), hex(h))
	end
	return ColorSequence.new(k)
end
local function build(l, at)
	local s = src[tostring(l.t)]
	if not s then
		warn("LAB no texture " .. tostring(l.t))
		return
	end
	local e = s:Clone()
	local peak = 0
	for _, k in e.Size.Keypoints do
		peak = math.max(peak, k.Value)
	end
	if l.s then
		if l.curve then
			local k = {}
			for i, v in l.curve do
				k[i] = NumberSequenceKeypoint.new(v[1], v[2] * l.s)
			end
			e.Size = NumberSequence.new(k)
		else
			local f, k = l.s / math.max(peak, 0.01), {}
			for i, v in e.Size.Keypoints do
				k[i] = NumberSequenceKeypoint.new(v.Time, v.Value * f, v.Envelope * f)
			end
			e.Size = NumberSequence.new(k)
			e.Speed = NumberRange.new(e.Speed.Min * f, e.Speed.Max * f)
			e.Acceleration *= f
		end
	end
	if l.c then
		e.Color = seq(l.c)
	end
	if l.glow then
		e.LightEmission = l.glow
	end
	if l.b then
		e.Brightness = l.b
	end
	if l.life then
		e.Lifetime = NumberRange.new(l.life[1], l.life[2] or l.life[1])
	end
	e.Speed = if l.speed then NumberRange.new(l.speed[1], l.speed[2]) else NumberRange.new(0)
	if l.o == "VelocityPerpendicular" or l.o == "VelocityParallel" then
		if not l.speed then
			e.Speed = NumberRange.new(0.01)
		end
	end
	if l.drag then
		e.Drag = l.drag
	end
	if l.spread then
		e.SpreadAngle = Vector2.new(l.spread[1], l.spread[2])
	end
	if l.acc then
		e.Acceleration = Vector3.new(l.acc[1], l.acc[2], l.acc[3])
	end
	if l.rot then
		e.Rotation = NumberRange.new(l.rot[1], l.rot[2])
	end
	if l.spin then
		e.RotSpeed = NumberRange.new(l.spin[1], l.spin[2])
	end
	if l.o then
		e.Orientation = (Enum.ParticleOrientation :: any)[l.o]
	end
	if l.a then
		local k = {}
		for i, v in l.a do
			k[i] = NumberSequenceKeypoint.new(v[1], v[2])
		end
		e.Transparency = NumberSequence.new(k)
	end
	if l.sq then
		local k = {}
		for i, v in l.sq do
			k[i] = NumberSequenceKeypoint.new(v[1], v[2])
		end
		e.Squash = NumberSequence.new(k)
	end
	e.ZOffset, e.LockedToPart, e.Enabled, e.TimeScale, e.LightInfluence =
		l.z or 0, false, false, 1, 0
	e.EmissionDirection = Enum.NormalId.Top
	local a = Instance.new("Attachment")
	a.Parent = workspace.Terrain
	a.WorldCFrame = CFrame.new(at + Vector3.new(l.x or 0, l.y or 3, l.zz or 0))
		* CFrame.Angles(0, 0, -math.rad(l.dir or 0))
		* CFrame.new(0, l.off or 0, 0)
	e.Parent = a
	Debris:AddItem(a, 5)
	return e, l.n or 1, l.d or 0
end
local function mesh(m, at)
	local s = meshes[tostring(m.m)]
	if not s then
		warn("LAB no mesh " .. m.m)
		return
	end
	task.delay(m.d or 0, function()
		local p = s.End:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CastShadow = true, false, false, false
		p.Color, p.Material, p.Transparency =
			hex(m.c), (Enum.Material :: any)[m.mat or "Neon"], m.tr[1]
		p.Size = Vector3.new(unpack(m.s))
		local base = CFrame.new(at + Vector3.new(0, m.y or 1, 0))
			* CFrame.Angles(math.rad(m.tilt or 0), math.rad(m.yaw or 0), 0)
		p.CFrame, p.Parent = base, workspace
		local i = TweenInfo.new(m.time, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
		TS:Create(p, i, { Size = Vector3.new(unpack(m.e)), Color = hex(m.c2 or m.c) }):Play()
		TS:Create(
			p,
			TweenInfo.new(m.time, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Transparency = m.tr[2] }
		):Play()
		local t0 = os.clock()
		while os.clock() - t0 < m.time do
			local k = 1 - (1 - (os.clock() - t0) / m.time) ^ 3
			p.CFrame = base
				* CFrame.new(0, (m.rise or 0) * k, 0)
				* CFrame.Angles(0, math.rad((m.turn or 0) * k), 0)
			task.wait()
		end
		p:Destroy()
	end)
end
local function play(r, at)
	local made = {}
	local all = {}
	for _, l in r.layers or {} do
		if l.wings then -- { angle from straight up, size, how far out it starts, delay } on both sides
			for _, w in l.wings do
				for _, side in { -1, 1 } do
					local c = table.clone(l)
					c.dir, c.s, c.off, c.d = w[1] * side, w[2], w[3], w[4] or l.d
					table.insert(all, c)
				end
			end
		else
			table.insert(all, l)
		end
	end
	for _, l in all do
		local e, n, d = build(l, at)
		if e then
			table.insert(made, { e, n, d })
		end
	end
	for _, m in r.meshes or {} do
		mesh(m, at)
	end
	for _, q in made do
		if q[3] > 0 then
			task.delay(q[3], function()
				q[1]:Emit(q[2])
			end)
		else
			q[1]:Emit(q[2])
		end
	end
end
workspace:GetAttributeChangedSignal("Go"):Connect(function()
	local r = Http:JSONDecode(workspace:GetAttribute("Recipe"))
	play(r, Vector3.new(workspace:GetAttribute("X"), 500, 0))
end)
workspace:SetAttribute("Ready", true)
