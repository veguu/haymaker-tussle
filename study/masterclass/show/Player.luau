-- Plays an effect the way the artists' files describe it: particles, Start/End solid pieces, beams and lights.
-- Attributes read: EmitCount, EmitDelay, EmitDuration, EffectDuration, *_Curve (bezier nodes), Part_Transparency_*.
local RunService = game:GetService("RunService")
local Player = { slow = 1 } -- 8 = everything eight times slower
local DEFAULT = { 0.215, 0.39, 0.355, 0 }

local function curve(ref, name)
	local raw = ref:GetAttribute(name)
	if type(raw) ~= "string" or #raw < 48 then
		return DEFAULT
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

local function particle(e)
	e.Enabled = false
	e.TimeScale /= Player.slow
	task.delay((e:GetAttribute("EmitDelay") or 0) * Player.slow, function()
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
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
				local spread = ref:GetAttribute("SpreadAngle") or Vector3.zero
				local turn = CFrame.Angles(
					math.rad((math.random() * 2 - 1) * spread.X),
					math.rad((math.random() * 2 - 1) * spread.Y),
					0
				)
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
				local pictures = d0 and d0:GetAttribute("FlipbookTextures") -- a list of picture ids, one or many
				if type(pictures) == "string" and #pictures >= 8 then
					decal.Texture = string.format("rbxassetid://%.0f", (string.unpack("<d", pictures)))
				end
				local cf, cs, ct =
					curve(ref, "Part_CFrame_Curve"),
					curve(ref, "Part_Size_Curve"),
					curve(ref, "Part_Transparency_Curve")
				p.Parent = workspace.Terrain
				over(span(ref, "EffectDuration", 0.4), function(k)
					p.CFrame = a.CFrame * turn * CFrame.new():Lerp(rest, ease(cf, k))
					p.Size = a.Size:Lerp(b.Size, ease(cs, k))
					p.Transparency = if decal and t0 == 1 then 1 else math.clamp(lerp(t0, t1, ease(ct, k)), 0, 1)
					if decal then
						decal.Transparency = lerp(d0s, d0e, ease(dt, k))
					end
					if m0 and m1 and mp then
						mp.Scale = m0.Scale:Lerp(m1.Scale, ease(cs, k))
					end
				end, function()
					p:Destroy()
				end)
			end
		)
	end
end
-- a piece that flies along a drawn path and leaves trails behind it
local function ribbon(at)
	local piece, points = at:FindFirstChildWhichIsA("BasePart"), at.Points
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
	task.delay((at:GetAttribute("EmitDelay") or 0) * Player.slow, function()
		local p = piece:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.CFrame = CFrame.new(list[1])
		local last = 0
		for _, t in p:GetDescendants() do
			if t:IsA("Trail") then
				t.Lifetime *= Player.slow
				last = math.max(last, t.Lifetime)
			end
		end
		p.Parent = workspace.Terrain
		over(span(at, "Duration", 0.3), function(k)
			local w = 1 - k
			p.CFrame = CFrame.new(w ^ 3 * list[1] + 3 * w * w * k * list[2] + 3 * w * k * k * list[3] + k ^ 3 * list[4])
		end, function()
			task.delay(last, p.Destroy, p)
		end)
	end)
end
local function beam(b)
	b.Enabled = false
	local w0, w1 = b:GetAttribute("Width0_Start") or b.Width0, b:GetAttribute("Width1_Start") or b.Width1
	task.delay((b:GetAttribute("EmitDelay") or 0) * Player.slow, function()
		b.Enabled = true
		over(span(b, "EffectDuration", 0.3), function(k)
			local e = ease(curve(b, "Width0_Curve"), k)
			b.Width0 = lerp(w0, b:GetAttribute("Width0_End") or w0, e)
			b.Width1 = lerp(w1, b:GetAttribute("Width1_End") or w1, e)
		end, function()
			b.Enabled = false
		end)
	end)
end
-- a flash that dies away, or a nervous flicker while something gathers
local function light(x)
	local full, seconds = x:GetAttribute("Full") or x.Brightness, span(x, "EffectDuration", 0.25)
	x.Brightness = 0
	task.delay((x:GetAttribute("EmitDelay") or 0) * Player.slow, function()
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
function Player.emit(root)
	for _, x in root:GetDescendants() do
		if x:FindFirstAncestor("Start") or x:FindFirstAncestor("End") or x:FindFirstAncestor("Points") then
			continue
		end
		if x:IsA("Attachment") and x:FindFirstChild("Points") then
			ribbon(x)
			continue
		end
		if x:IsA("ParticleEmitter") then
			particle(x)
		elseif x:IsA("Model") and x:FindFirstChild("Start") and x:FindFirstChild("End") and x.Start:IsA("BasePart") then
			solid(x)
		elseif x:IsA("Beam") then
			beam(x)
		elseif x:IsA("PointLight") then
			light(x)
		end
	end
end
return Player
