-- Look test for the giant flower: stills in Edit mode, nothing plays. Run it whole in Studio's command bar (Favourites.rbxl).
local old = workspace:FindFirstChild("LookTest")
if old then
	old:Destroy()
end
local f = Instance.new("Folder")
f.Name = "LookTest"
f.Parent = workspace
local U = Vector3.yAxis
local rad = math.rad
local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end
local function host(p)
	local h = Instance.new("Part")
	h.Anchored, h.Transparency, h.Size, h.CFrame = true, 1, Vector3.one, CFrame.new(p)
	h.Parent = f
	return h
end
local function axis(h, pos, x)
	x = x.Unit
	local up = if math.abs(x.Y) > 0.98 then Vector3.xAxis else U
	local a = Instance.new("Attachment")
	a.Parent = h
	a.WorldCFrame = CFrame.fromMatrix(pos, x, (up - x * up:Dot(x)).Unit)
	return a
end
local function ribbon(h, p, w0, w1, colour, bright, emission, z, tex) -- tex = one drawing stretched along the whole length
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = axis(h, p[1], p[2] - p[1]), axis(h, p[4], p[4] - p[3])
	b.CurveSize0, b.CurveSize1 = (p[2] - p[1]).Magnitude, (p[4] - p[3]).Magnitude
	b.Width0, b.Width1, b.Segments = w0, w1, 70
	b.Color = if typeof(colour) == "Color3" then ColorSequence.new(colour) else colour
	b.Brightness, b.LightEmission, b.LightInfluence = bright, emission, 0
	b.FaceCamera, b.ZOffset, b.Transparency = true, z, NumberSequence.new(0)
	if tex then
		b.Texture, b.TextureMode = "rbxassetid://" .. tex, Enum.TextureMode.Stretch
		b.TextureLength, b.TextureSpeed = 1, 0
	end
	b.Parent = h
end
-- how a petal stands, as {out, up}: closed like a bud, half closed like a claw, or thrown open
local SHAPE = {
	bud = { { 0.5, 0 }, { 8, 0.3 }, { 5.4, 9 }, { 0.5, 19 } },
	claw = { { 0.8, 0 }, { 9, 0 }, { 10.5, 8 }, { 5.2, 17.5 } },
	open = { { 0.6, 0.5 }, { 2.6, 9 }, { 12.5, 15 }, { 18, 3 } },
	inner = { { 0.4, 0.5 }, { 1.2, 10 }, { 7, 17 }, { 12, 13.5 } },
}
local DROP, VEIN = "7104844885", "17259245248" -- a teardrop for the petal and its outline, a veined leaf over it
local function petal(h, c, turn, shape, width, scale, tone)
	local o = Vector3.new(math.cos(turn), 0, math.sin(turn))
	local p = {}
	for i, v in SHAPE[shape] do
		p[i] = c + (o * v[1] + U * v[2]) * scale
	end
	local w = width * scale / 0.62 -- the drawing fills that much of its picture
	local near = o.Z * 0.9 -- petals on the camera's side draw in front
	local deep, main, tip = rgb(70, 0, 14), rgb(196, 0, 26), rgb(255, 36, 74)
	local colour = ColorSequence.new({
		ColorSequenceKeypoint.new(0, deep:Lerp(main, tone)),
		ColorSequenceKeypoint.new(0.45, main),
		ColorSequenceKeypoint.new(1, tip),
	})
	ribbon(h, p, w * 1.16 + 0.35, w * 1.16 + 0.35, rgb(22, 0, 5), 0, 0, near - 0.2, DROP)
	ribbon(h, p, w, w, colour, 1.5, 0, near, DROP)
	ribbon(h, p, w * 0.9, w * 0.9, rgb(255, 96, 128), 0.9, 0.1, near + 0.1, VEIN)
end
local function flower(c, shape, n, width, scale, inner)
	local h = host(c)
	for i = 0, n - 1 do
		petal(h, c, (i + 0.5) / n * 2 * math.pi, shape, width, scale, 0.5)
	end
	if inner then
		for i = 0, n - 1 do
			petal(h, c, i / n * 2 * math.pi, "inner", width * 0.85, scale, 0.9)
		end
		for i = 0, 9 do
			local t = (i + 0.5) / 10 * 2 * math.pi
			local o = Vector3.new(math.cos(t), 0, math.sin(t))
			local p = {}
			for k, v in { { 0.2, 1 }, { 2, 14 }, { 9, 15 }, { 14, 23 } } do
				p[k] = c + (o * v[1] + U * v[2]) * scale
			end
			ribbon(h, p, 0.3 * scale, 0.22 * scale, rgb(255, 150, 110), 3, 0.4, 0.4)
			local b = Instance.new("Part")
			b.Shape, b.Material, b.Color = Enum.PartType.Ball, Enum.Material.Neon, rgb(255, 225, 190)
			b.Size, b.Position, b.Anchored, b.CastShadow = Vector3.one * 0.75 * scale, p[4], true, false
			b.Parent = f
		end
	end
	return h
end
local function glow(c, size, colour)
	local b = Instance.new("Part")
	b.Shape, b.Material, b.Color, b.Anchored, b.CastShadow = Enum.PartType.Ball, Enum.Material.Neon, colour, true, false
	b.Size, b.Position, b.Parent = Vector3.one * size, c, f
end
local source = workspace.Scenes.RedOriginal.Rig
local function man(root, torso, hr, hl, fr, fl, head, tint)
	local r = source:Clone()
	for _, k in r:GetChildren() do
		if
			k:IsA("Model")
			or (
				tint
				and (k:IsA("Humanoid") or k:IsA("Accessory") or k:IsA("Shirt") or k:IsA("Pants") or k:IsA("BodyColors"))
			)
		then
			k:Destroy()
		elseif tint and k:IsA("BasePart") then
			k.Color = tint
		end
	end
	r.Parent = f
	r.HumanoidRootPart.CFrame = root
	local T, joints = root * torso, {}
	for _, m in r:GetDescendants() do
		if m:IsA("Motor6D") and m.Part1 then
			joints[m.Part1.Name] = m
		end
	end
	local function set(n, base, want)
		joints[n].C0 = base:Inverse() * want * joints[n].C1
	end
	set("Torso", root, T)
	local function limb(n, s, hand)
		local S = T * s
		local d = (hand - S).Unit
		set(n, T, CFrame.fromMatrix(S + d * 0.55, (T.RightVector + d * -d:Dot(T.RightVector)).Unit, -d))
	end
	limb("Right Arm", Vector3.new(1.35, 0.55, 0), hr)
	limb("Left Arm", Vector3.new(-1.35, 0.55, 0), hl)
	limb("Right Leg", Vector3.new(0.5, -1, 0), fr)
	limb("Left Leg", Vector3.new(-0.5, -1, 0), fl)
	set("Head", T, T * CFrame.new(0, 1.5, 0) * (head or CFrame.new()))
end
local V = Vector3.new
local GREY = rgb(205, 208, 214)
local function fighter(o, pull) -- back to the flower, facing the camera
	man(
		CFrame.new(o + V(0, pull and 2.7 or 3, 0)) * CFrame.Angles(0, rad(180 + (pull and 24 or 8)), 0),
		pull and CFrame.Angles(rad(-10), rad(-10), 0) or CFrame.new(),
		o + (pull and V(-2.7, 4.3, -0.6) or V(-2, 1.6, 0.2)),
		o + (pull and V(2.6, 2.2, 1.4) or V(1.7, 1.7, 0.6)),
		o + V(pull and -1.7 or -0.6, 0, -0.4),
		o + V(pull and 1.5 or 0.6, 0, 0.6)
	)
end
local Z = -600
-- 1 the touch
do
	local o = V(0, 0, Z)
	local seed = o + V(0.1, 3.5, -0.72)
	man(
		CFrame.new(o + V(0, 3, 0)),
		CFrame.new(),
		o + V(1.7, 1.3, 0.2),
		o + V(-1.7, 1.3, 0.2),
		o + V(0.5, 0, 0),
		o + V(-0.5, 0, 0),
		nil,
		GREY
	)
	man(
		CFrame.new(o + V(0.5, 3, -4)) * CFrame.Angles(0, rad(180 - 28), 0),
		CFrame.Angles(rad(-5), 0, 0),
		seed + V(0, 0, -0.1),
		o + V(2.1, 1.7, -4.6),
		o + V(-0.3, 0, -3.4),
		o + V(1.1, 0, -5)
	)
	glow(seed, 0.55, rgb(255, 40, 25))
end
-- 2 the petals come up round them
do
	local o = V(200, 0, Z)
	flower(o, "claw", 7, 3.6, 1)
	man(
		CFrame.new(o + V(0, 3, 0)) * CFrame.Angles(0, rad(180), 0),
		CFrame.Angles(rad(6), 0, 0),
		o + V(-2.2, 4.6, 1),
		o + V(2.2, 4.4, 1),
		o + V(-0.8, 0, 0.4),
		o + V(0.8, 0, 0),
		CFrame.Angles(rad(-20), rad(25), 0),
		GREY
	)
	fighter(o + V(-9.5, 0, 17))
end
-- 3 shut
do
	local o = V(400, 0, Z)
	flower(o, "bud", 7, 5, 1)
	fighter(o + V(-9.5, 0, 17))
end
-- 4 it opens
do
	local o = V(600, 0, Z)
	flower(o, "open", 8, 4.2, 1, true)
	glow(o + V(0, 6.5, 1), 5, rgb(255, 240, 220))
	man(
		CFrame.new(o + V(0, 19, 2)) * CFrame.Angles(rad(60), rad(160), 0),
		CFrame.new(),
		o + V(-2.5, 21, 2.5),
		o + V(2.5, 20.6, 3),
		o + V(-1, 16.5, 4),
		o + V(1.2, 16.2, 3.4),
		nil,
		GREY
	)
	fighter(o + V(-9.5, 0, 17), true)
end
task.wait(1)
return #f:GetDescendants()
