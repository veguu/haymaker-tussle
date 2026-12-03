-- Plays an effect the way the artists' files describe it: particles, Start/End solid pieces, flying pieces, beams and lights.
-- Attributes read: EmitCount, EmitDelay, EmitDuration, EffectDuration, *_Curve (bezier nodes), Part_Transparency_*.
local RunService = game:GetService("RunService")
local Player = { slow = 1 } -- 8 = everything eight times slower
local DEFAULT = { 0.215, 0.39, 0.355, 0 }

local function curve(ref, name, other)
	local raw = ref:GetAttribute(name)
	if type(raw) ~= "string" or #raw < 48 then
		return other or DEFAULT
	end
	local _, _, x1, y1, x2, y2 = string.unpack("<ffffff", raw)
	return { x1, y1, x2, y2 }
end
local function ease(c, t) -- 0..1 of the way from Start to End
	local lo, hi = 0, 1
	for _ = 1, 14 do
		local u = (lo + hi) / 2
		local w = 1 - u
		if 3 * w * w * u * c[1] + 3 * w * u * u * c[3] + u ^ 3 < t then
			lo = u
		else
			hi = u
		end
	end
	local u = (lo + hi) / 2
	local w = 1 - u
	return 1 - (w ^ 3 + 3 * w * w * u * c[2] + 3 * w * u * u * c[4])
end
local function over(seconds, step, done)
	seconds *= Player.slow
	local t = 0
	step(0)
	local link
	link = RunService.RenderStepped:Connect(function(dt)
		t += dt
		step(math.min(t / seconds, 1))
		if t >= seconds then
			link:Disconnect()
			if done then
				done()
			end
		end
	end)
end
Player.over = over
local function span(ref, name, default)
	local v = ref:GetAttribute(name)
	if typeof(v) == "NumberRange" then
		return v.Min + (v.Max - v.Min) * math.random()
	end
	return if type(v) == "number" then v else default
end
local function lerp(a, b, k)
	return a + (b - a) * k
end
local function later(ref, f)
	task.delay((ref:GetAttribute("EmitDelay") or 0) * Player.slow, f)
end

local function particle(e)
	e.Enabled = false
	local own = e:GetAttribute("OwnSpeed") or e.TimeScale -- effects on a body are played again and again
	e:SetAttribute("OwnSpeed", own)
	e.TimeScale = own / Player.slow
	later(e, function()
		if not e.Parent then
			return
		end
		local long = e:GetAttribute("EmitDuration") or 0
		local n = e:GetAttribute("EmitCount")
		e:Emit(if n == nil then 1 else n)
		if long > 0 then
			e.Enabled = true
			task.wait(long * Player.slow)
			e.Enabled = false
		end
	end)
end
local function pictures(d) -- the pictures a painted solid runs through, one or many
	local raw = d and d:GetAttribute("FlipbookTextures")
	local list = {}
	if type(raw) == "string" then
		for i = 1, #raw - 7, 8 do
			table.insert(list, string.format("rbxassetid://%.0f", (string.unpack("<d", raw, i))))
		end
	end
	return list
end
local function solid(ref)
	local a, b = ref.Start, ref.End
	a.Transparency, b.Transparency = 1, 1
	for _, d in { a, b } do
		for _, k in d:GetDescendants() do
			if k:IsA("Decal") then
				k.Transparency = 1
			end
		end
	end
	local times =
		math.max(1, math.round((ref:GetAttribute("Rate") or 0) * math.min(ref:GetAttribute("EmitDuration") or 0, 0.5)))
	for i = 0, times - 1 do
		task.delay(
			((ref:GetAttribute("EmitDelay") or 0) + i / math.max(ref:GetAttribute("Rate") or 1, 1)) * Player.slow,
			function()
				local p = a:Clone()
				for _, k in p:GetDescendants() do
					if k:IsA("JointInstance") or k:IsA("Constraint") or k:IsA("WeldConstraint") then
						k:Destroy()
					end
				end
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
				local spread = ref:GetAttribute("SpreadAngle") or Vector3.zero
				local turn = CFrame.Angles(
					math.rad((math.random() * 2 - 1) * spread.X),
					math.rad((math.random() * 2 - 1) * spread.Y),
					0
				)
				local from, stay = a.CFrame, not ref:GetAttribute("SyncPosition")
				local rest = a.CFrame:ToObjectSpace(b.CFrame)
				local m0, m1, mp =
					a:FindFirstChildOfClass("SpecialMesh"),
					b:FindFirstChildOfClass("SpecialMesh"),
					p:FindFirstChildOfClass("SpecialMesh")
				local decal = p:FindFirstChildOfClass("Decal")
				local t0 = ref:GetAttribute("Part_Transparency_Start") or (if decal then 1 else 0)
				local t1 = ref:GetAttribute("Part_Transparency_End") or 1
				local d0 = a:FindFirstChildOfClass("Decal")
				local d0s, d0e =
					d0 and d0:GetAttribute("Transparency_Start") or 0, d0 and d0:GetAttribute("Transparency_End") or 1
				local dt = d0 and curve(d0, "Transparency_Curve") or DEFAULT
				local shown = pictures(d0)
				local cf, cs, ct, cm =
					curve(ref, "Part_CFrame_Curve"),
					curve(ref, "Part_Size_Curve"),
					curve(ref, "Part_Transparency_Curve"),
					curve(ref, "Mesh_Scale_Curve")
				p.Parent = workspace.Terrain
				over(span(ref, "EffectDuration", 0.4), function(k)
					p.CFrame = (if stay then from else a.CFrame) * turn * CFrame.new():Lerp(rest, ease(cf, k))
					p.Size = a.Size:Lerp(b.Size, ease(cs, k))
					p.Transparency = if decal and t0 == 1 then 1 else math.clamp(lerp(t0, t1, ease(ct, k)), 0, 1)
					if decal then
						decal.Transparency = lerp(d0s, d0e, ease(dt, k))
						if shown[1] then
							decal.Texture = shown[math.clamp(math.ceil(k * #shown), 1, #shown)]
						end
					end
					if m0 and m1 and mp then
						mp.Scale = m0.Scale:Lerp(m1.Scale, ease(cm, k))
					end
				end, function()
					p:Destroy()
				end)
			end
		)
	end
end
-- pieces that fly along a drawn path, with whatever they carry: trails, sparks
local LINEAR = { 0.25, 0.75, 0.75, 0.25 }
local function ribbon(at)
	local piece, points = at:FindFirstChildWhichIsA("BasePart"), at.Points
	if not piece then
		return
	end
	local list = {}
	for i = 1, 4 do
		local p = points:FindFirstChild(tostring(i))
		list[i] = p and p.WorldPosition
	end
	if not list[3] then -- the artists' form: two ends, each with its own handle
		local one, two = points["1"], points["2"]
		local out, into = one:FindFirstChild("T0") or one, two:FindFirstChild("T1") or two
		list = { one.WorldPosition, out.WorldPosition, into.WorldPosition, two.WorldPosition }
	end
	local spread = at:GetAttribute("SpreadAngle") or Vector3.zero
	local go = curve(at, "Easing_Curve", LINEAR)
	later(at, function()
		for _ = 1, at:GetAttribute("EmitCount") or 1 do
			local path = list
			local home, room = at:FindFirstChild("End"), at.Parent
			if home and room:IsA("BasePart") then -- gathers: from anywhere in the part's ball, curving in to one point
				local a = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5).Unit
				local turn = CFrame.lookAt(Vector3.zero, a)
					+ room.Position
					+ a * room.Size.X / 2 * math.random() ^ (1 / 3)
				path = { turn.Position, turn * (list[2] - list[1]), home.WorldPosition, home.WorldPosition }
			elseif spread.Magnitude > 0 then
				local turn = CFrame.new(list[1])
					* CFrame.Angles(0, math.rad((math.random() * 2 - 1) * spread.X / 2), 0)
					* CFrame.Angles(math.rad((math.random() * 2 - 1) * spread.Y / 2), 0, 0)
				path = {}
				for i, v in list do
					path[i] = turn * (v - list[1])
				end
			end
			local p = piece:Clone()
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.CFrame = CFrame.new(path[1])
			local tumble = if p.Transparency < 1 then Random.new():NextUnitVector() * 11 else nil -- real lumps turn over
			local last = 0
			for _, t in p:GetDescendants() do
				if t:IsA("Trail") then
					t.Lifetime *= Player.slow
					last = math.max(last, t.Lifetime)
				elseif t:IsA("ParticleEmitter") then
					last = math.max(last, t.Lifetime.Max * Player.slow)
				end
			end
			p.Parent = workspace.Terrain
			Player.emit(p)
			over(span(at, "Duration", 0.3), function(k)
				k = ease(go, k)
				local w = 1 - k
				p.CFrame =
					CFrame.new(w ^ 3 * path[1] + 3 * w * w * k * path[2] + 3 * w * k * k * path[3] + k ^ 3 * path[4])
				if tumble then
					p.CFrame *= CFrame.Angles(tumble.X * k, tumble.Y * k, tumble.Z * k)
				end
			end, function()
				task.delay(last, p.Destroy, p)
			end)
		end
	end)
end
local function beam(b)
	b.Enabled = false
	local w0, w1 = b:GetAttribute("Width0_Start") or b.Width0, b:GetAttribute("Width1_Start") or b.Width1
	local from, to = b:GetAttribute("Transparency_Scale_Start") or 1, b:GetAttribute("Transparency_Scale_End") or 1
	local whole = b.Transparency.Keypoints
	later(b, function()
		b.Enabled = true
		over(span(b, "EffectDuration", 0.3), function(k)
			b.Width0 = lerp(w0, b:GetAttribute("Width0_End") or w0, ease(curve(b, "Width0_Curve"), k))
			b.Width1 = lerp(w1, b:GetAttribute("Width1_End") or w1, ease(curve(b, "Width1_Curve"), k))
			if from ~= to then
				local s = lerp(from, to, ease(curve(b, "Transparency_Scale_Curve"), k)) -- 1 = as drawn, 2 = gone
				local keys = {}
				for i, v in whole do
					local x = if s > 1 then v.Value + (1 - v.Value) * (s - 1) else v.Value * s
					keys[i] = NumberSequenceKeypoint.new(v.Time, math.clamp(x, 0, 1), 0)
				end
				b.Transparency = NumberSequence.new(keys)
			end
		end, function()
			b.Enabled = false
			b.Transparency = NumberSequence.new(whole)
		end)
	end)
end
-- a flash that dies away, or a nervous flicker while something gathers
local function light(x)
	local full, seconds = x:GetAttribute("Full") or x.Brightness, span(x, "EffectDuration", 0.25)
	x.Brightness = 0
	later(x, function()
		if not x:GetAttribute("Flicker") then
			over(seconds, function(k)
				x.Brightness = full * (1 - k) ^ 2
			end)
			return
		end
		local now = 0
		for _ = 1, seconds / 0.065 do
			local new = full * math.random()
			if math.abs(new - now) < full * 0.28 then
				new = if now > full / 2 then now - full * 0.4 else now + full * 0.4
			end
			now = new
			x.Brightness = now
			task.wait(0.065 * Player.slow)
		end
		x.Brightness = 0
	end)
end
function Player.emit(x)
	if x:IsA("Model") and x:FindFirstChild("Start") and x:FindFirstChild("End") and x.Start:IsA("BasePart") then
		solid(x)
		return
	elseif x:IsA("Attachment") and x:FindFirstChild("Points") then
		ribbon(x)
		return
	elseif x:IsA("ParticleEmitter") then
		particle(x)
	elseif x:IsA("Beam") then
		beam(x)
	elseif x:IsA("PointLight") then
		light(x)
	end
	for _, k in x:GetChildren() do
		Player.emit(k)
	end
end
return Player
