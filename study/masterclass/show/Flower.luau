-- The giant flower of "Bloom". Every petal is one drawing stretched along a curve, and the curve is blended between shapes.
-- Flower.new(parent, centre) gives back a function: call it every frame with the frame number (60 a second).
local TweenService = game:GetService("TweenService")
local Flower = {}

local DROP, VEIN = "rbxassetid://7104844885", "rbxassetid://17259245248" -- a teardrop for the petal and its outline, a veined leaf over it
local PETALS, STAMENS = 7, 10
local WAY_OUT = math.rad(124) -- where the fighter leaves: no petal stands there, and the last two close behind them
local ORDER, GAP = { 6, 3, 1, 0, 2, 4, 5 }, 2.8
local FALLS = { 1, 3, 5, 6, 4, 2, 0 } -- the petals between the lens and the fighter let go first
local BEATS = { 48, 70, 146, 158, 167, 174 } -- the seed's heartbeats
Flower.RISE, Flower.SHUT, Flower.BLOOM = 88, 138, 180 -- the frames everything else is timed to

-- how a petal stands, as {out, up} for the four points of its curve, in studs
local SHAPE = {
	low = { { 1, -1 }, { 5, 0.5 }, { 8.5, 4 }, { 10, 11 } }, -- just out of the floor, leaning away
	splay = { { 0.8, -0.5 }, { 7, 0 }, { 10.5, 8 }, { 12.5, 16 } },
	claw = { { 0.8, -0.5 }, { 9.5, 0 }, { 10.5, 9 }, { 5, 18 } },
	bud = { { 0.5, -0.5 }, { 8.2, 0.3 }, { 5.6, 9.5 }, { 0.4, 19 } },
	tight = { { 0.4, -0.5 }, { 6.4, 0.3 }, { 4.6, 10.5 }, { 0.3, 21 } },
	flung = { { 0.6, 0.5 }, { 5, 8 }, { 15, 12 }, { 24, 8 } },
	open = { { 0.6, 0.5 }, { 3, 9 }, { 12, 15 }, { 18.5, 6.5 } },
	inner = { { 0.4, 0.5 }, { 1.4, 10 }, { 7, 17.5 }, { 13, 15.5 } },
	innerflung = { { 0.4, 0.5 }, { 2, 12 }, { 10, 20 }, { 18, 19 } },
	fallen = { { 2, 0.2 }, { 7, 3 }, { 12, 2 }, { 16, 0.15 } },
	innerfallen = { { 2, 0.2 }, { 5, 3 }, { 8, 2 }, { 10.5, 0.2 } },
	innerlow = { { 0.5, -2 }, { 3, -1 }, { 5, 1 }, { 6, 4 } }, -- a second, darker row that closes the gaps of the bud
	innerbud = { { 0.4, -0.5 }, { 6.6, 0 }, { 5, 9 }, { 0.3, 17.5 } },
	innertight = { { 0.4, -0.5 }, { 5.2, 0 }, { 4, 10 }, { 0.3, 19 } },
	leak = { { 0.5, 0.2 }, { 7.6, 0.3 }, { 5.3, 9 }, { 0.4, 18 } },
	stamen = { { 0.2, 1 }, { 1.5, 14 }, { 8, 17 }, { 14, 25 } },
}
local function value(style, k)
	local name, dir = string.match(style, "(%a+) (%a+)")
	return TweenService:GetValue(math.clamp(k, 0, 1), Enum.EasingStyle[name], Enum.EasingDirection[dir])
end
local function blend(a, b, k)
	local out = {}
	for i = 1, 4 do
		out[i] = { a[i][1] + (b[i][1] - a[i][1]) * k, a[i][2] + (b[i][2] - a[i][2]) * k }
	end
	return out
end
-- a track is {frame, shape, the easing that led there}
local function at(track, f)
	local last = track[1]
	for i = 2, #track do
		local key = track[i]
		if f < key[1] then
			return blend(SHAPE[last[2]], SHAPE[key[2]], value(key[3], (f - last[1]) / (key[1] - last[1])))
		end
		last = key
	end
	return SHAPE[last[2]]
end
local function ramp(f, from, to, style)
	return value(style or "Linear In", (f - from) / (to - from))
end

local function beam(host, a, b, colour, brightness, emission, texture)
	local x = Instance.new("Beam")
	x.Attachment0, x.Attachment1, x.Segments, x.FaceCamera = a, b, 60, true
	x.Color, x.Brightness, x.LightEmission, x.LightInfluence = colour, brightness, emission, 0
	if texture then
		x.Texture, x.TextureMode, x.TextureLength, x.TextureSpeed = texture, Enum.TextureMode.Stretch, 1, 0
	end
	x.Parent = host
	return x
end
local function solid(c)
	return ColorSequence.new(c)
end

function Flower.new(parent, centre, look)
	look = look or {}
	local deep, main, tip =
		look.deep or Color3.fromRGB(88, 0, 18),
		look.main or Color3.fromRGB(210, 0, 30),
		look.tip or Color3.fromRGB(255, 44, 82)
	local host = Instance.new("Part")
	host.Name, host.Anchored, host.CanCollide, host.CanQuery, host.Transparency = "Flower", true, false, false, 1
	host.Size, host.CFrame, host.Parent = Vector3.one, CFrame.new(centre), parent
	local strips = {}
	local function strip(angle, track, width, inner, order)
		local a, b, c = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent, c.Parent = host, host, host
		local colour = ColorSequence.new({
			ColorSequenceKeypoint.new(0, deep:Lerp(main, if inner then 0.8 else 0.35)),
			ColorSequenceKeypoint.new(0.5, main),
			ColorSequenceKeypoint.new(1, tip),
		})
		table.insert(strips, {
			angle = angle,
			turn = if inner then 0 elseif order == 5 then -0.75 else math.sin(order * 5) * 0.2, -- they twist as they fall
			dropAt = Flower.BLOOM
				+ 30
				+ FALLS[math.round((angle - WAY_OUT) / (2 * math.pi) * PETALS - 0.5) % PETALS + 1] * 6,
			a = a,
			b = b,
			c = c,
			track = track,
			width = width,
			inner = inner,
			order = order,
			own = colour,
			edge = beam(host, a, c, solid(Color3.fromRGB(20, 0, 5)), 0, 0, DROP),
			face = beam(host, a, b, colour, 1.6, 0.02, DROP),
			vein = beam(host, a, b, solid(Color3.fromRGB(255, 110, 138)), 0.9, 0.12, VEIN),
		})
	end
	local R, S, B = Flower.RISE, Flower.SHUT, Flower.BLOOM
	for i = 0, PETALS - 1 do
		local order = ORDER[i + 1] -- the far side comes up first, the two beside the fighter last
		local d, drop = order * GAP, FALLS[i + 1] * 6
		strip(WAY_OUT + (i + 0.5) / PETALS * 2 * math.pi, {
			{ R + d, "low" },
			{ R + d + 12, "splay", "Back Out" },
			{ S - 13, "splay", "Linear In" },
			{ S, "bud", "Quart In" },
			{ S + 4, "tight", "Quad Out" },
			{ S + 12, "bud", "Sine InOut" },
			{ B - 6, "bud", "Linear In" },
			{ B, "tight", "Quad In" },
			{ B + 3, "flung", "Quart Out" },
			{ B + 26, "open", "Sine InOut" },
			{ B + 30 + drop, "open", "Linear In" },
			{ B + 56 + drop, "fallen", "Quad In" },
		}, 3.7, false, order)
		strip(WAY_OUT + i / PETALS * 2 * math.pi, {
			{ S - 20, "innerlow" },
			{ S - 1, "innerbud", "Quart In" },
			{ S + 4, "innertight", "Quad Out" },
			{ S + 12, "innerbud", "Sine InOut" },
			{ B - 6, "innerbud", "Linear In" },
			{ B, "innertight", "Quad In" },
			{ B + 3, "innerflung", "Quart Out" },
			{ B + 28, "inner", "Sine InOut" },
			{ B + 34 + drop, "inner", "Linear In" },
			{ B + 58 + drop, "innerfallen", "Quad In" },
		}, 3.1, true, order)
	end
	local leaks = {} -- light between the shut petals
	for i = 0, PETALS - 1 do
		local t = WAY_OUT + i / PETALS * 2 * math.pi
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = host, host
		local colour = ColorSequence.new(Color3.fromRGB(255, 226, 196), Color3.fromRGB(255, 70, 60))
		table.insert(leaks, {
			out = Vector3.new(math.cos(t), 0, math.sin(t)),
			a = a,
			b = b,
			line = beam(host, a, b, colour, 5, 0.6, DROP),
		})
	end
	local glow = Instance.new("PointLight")
	glow.Color, glow.Shadows, glow.Parent = Color3.fromRGB(255, 60, 50), false, host
	local threads = {}
	for i = 0, STAMENS - 1 do
		local t = (i + 0.5) / STAMENS * 2 * math.pi
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = host, host
		local ball = Instance.new("Part")
		ball.Shape, ball.Material, ball.Color =
			Enum.PartType.Ball, Enum.Material.Neon, look.light or Color3.fromRGB(255, 214, 150)
		ball.Anchored, ball.CanCollide, ball.CanQuery, ball.CastShadow = true, false, false, false
		ball.Parent = host
		table.insert(threads, {
			out = Vector3.new(math.cos(t), 0, math.sin(t)),
			a = a,
			b = b,
			ball = ball,
			tall = 0.86 + ((i * 7) % 5) * 0.07,
			line = beam(host, a, b, ColorSequence.new(main, look.light or Color3.fromRGB(255, 190, 150)), 2.6, 0.4),
			seed = i * 1.7,
		})
	end

	local last -- the light that starts nearest the fighter
	if look.Home then
		local way = look.Home - centre
		for _, s in threads do
			if not last or s.out:Dot(way) > last.out:Dot(way) then
				last = s
			end
		end
	end

	local up = Vector3.yAxis
	local function lay(s, p, grow, beams, rim)
		-- keep only the first part of the curve while a petal is still growing
		local q = { p[1], p[2], p[3], p[4] }
		if grow < 1 then
			local a, b, c = p[1]:Lerp(p[2], grow), p[2]:Lerp(p[3], grow), p[3]:Lerp(p[4], grow)
			local d, e = a:Lerp(b, grow), b:Lerp(c, grow)
			q = { p[1], a, d, d:Lerp(e, grow) }
		end
		local function face(pos, dir)
			local x = if dir.Magnitude < 1e-3 then up else dir.Unit
			local ref = if math.abs(x.Y) > 0.98 then Vector3.xAxis else up
			return CFrame.fromMatrix(pos, x, (ref - x * ref:Dot(x)).Unit)
		end
		s.a.WorldCFrame, s.b.WorldCFrame = face(q[1], q[2] - q[1]), face(q[4], q[4] - q[3])
		for _, b in beams do
			b.CurveSize0, b.CurveSize1 = (q[2] - q[1]).Magnitude, (q[4] - q[3]).Magnitude
		end
		if rim then -- the outline runs a little past the tip, so it goes all the way round
			s.c.WorldCFrame = s.b.WorldCFrame * CFrame.new(rim, 0, 0)
		end
		return q[4]
	end

	return function(f)
		local eye = workspace.CurrentCamera.CFrame.Position - centre
		eye = Vector3.new(eye.X, 0, eye.Z).Unit
		local beat = 0
		for _, b in BEATS do
			if f >= b then
				beat = math.max(beat, math.exp(-(f - b) / 5) * math.min(1, (f - b + 1) / 2))
			end
		end
		for _, s in strips do
			local start = if s.inner then S - 20 else R + s.order * GAP
			local finish = s.track[#s.track][1]
			local shown = f >= start and f < finish + 26
			s.edge.Enabled, s.face.Enabled, s.vein.Enabled = shown, shown, shown
			if not shown then
				continue
			end
			local shape, p = at(s.track, f), {}
			local angle = s.angle + s.turn * ramp(f, s.dropAt, s.dropAt + 24, "Sine InOut")
			s.out = Vector3.new(math.cos(angle), 0, math.sin(angle))
			s.side = Vector3.new(-s.out.Z, 0, s.out.X)
			-- never quite still: the tips breathe, more when the flower is open
			local calm = if f > S and f < B then 0.12 else 0.5
			local wave = math.noise(f * 0.02, s.order * 3.1, if s.inner then 5 else 0) * calm
			-- an inner petal that leans at the lens looks chopped off: the more it faces us, the straighter it stands
			local lean = if s.inner and f > B and f < s.dropAt then 1 - 0.6 * math.max(0, s.out:Dot(eye)) ^ 3 else 1
			for i, v in shape do
				p[i] = centre
					+ s.out * v[1] * lean
					+ up * (v[2] + wave * (i - 1) * 0.5)
					+ s.side * (wave * (i - 1) * 0.6)
			end
			if f > S and f < B then -- the whole bud swells a little with each beat
				for i = 2, 3 do
					p[i] += s.out * beat * 0.5
				end
			end
			local grow = math.max(0.02, ramp(f, start, start + 11, "Quad Out"))
			lay(s, p, grow, { s.edge, s.face, s.vein }, 0.75 * grow)
			local width = s.width / 0.62 * (if f > B and f < B + 26 then 1.08 else 1)
			if not s.inner and f > S - 10 and f < B + 2 then
				width *= 1 + 0.34 * ramp(f, S - 10, S) -- shut petals overlap, so no one can see in
			end
			width *= 0.35 + 0.65 * grow
			s.edge.Width0, s.edge.Width1 = width * 1.14 + 0.4, width * 1.14 + 0.4
			s.face.Width0, s.face.Width1 = width, width
			s.vein.Width0, s.vein.Width1 = width * 0.9, width * 0.9
			local near = s.out:Dot(eye) * 0.9 + (if s.inner then -0.3 else 0)
			-- the outline is longer than the petal, so it can come out nearer the lens: push it back just enough to stay behind
			local away = workspace.CurrentCamera.CFrame.Position - s.b.WorldPosition
			local back = (if f > B and f < B + 14 then 1.1 else 0.2) + 0.75 * math.max(0, s.b.WorldAxis:Dot(away.Unit))
			s.edge.ZOffset, s.face.ZOffset, s.vein.ZOffset = near - back, near, near + 0.1
			local dying = ramp(f, finish - 10, finish + 8)
			local gone = ramp(f, finish + 4, finish + 26)
			local lit = if s.inner and f < B then 0.45 else 1 -- the inner row stays in the shade until it opens
			s.face.Brightness, s.vein.Brightness = 1.6 * lit * (1 - 0.85 * dying), 0.9 * lit * (1 - dying)
			s.edge.Transparency, s.face.Transparency = NumberSequence.new(gone), NumberSequence.new(gone)
			s.vein.Transparency = NumberSequence.new({ -- the veins stop before the tip, or they stick out past it
				NumberSequenceKeypoint.new(0, gone),
				NumberSequenceKeypoint.new(0.7, gone),
				NumberSequenceKeypoint.new(0.9, 1),
				NumberSequenceKeypoint.new(1, 1),
			})
		end
		local shut = f > S - 6 and f < B + 2
		for _, s in leaks do
			s.line.Enabled = shut
			if shut then
				local k = math.max(0.16 * ramp(f, S, S + 10), beat) + ramp(f, B - 6, B, "Quad In")
				local p = {}
				for i, v in SHAPE.leak do
					p[i] = centre + s.out * v[1] + up * v[2]
				end
				lay(s, p, 1, { s.line })
				s.line.Width0, s.line.Width1 = 0.3 + 1.5 * k, 0.3 + 1.5 * k
				s.line.Brightness, s.line.ZOffset = 1 + 5 * k, s.out:Dot(eye) * 0.9 - 0.05
				s.line.Transparency = NumberSequence.new(math.clamp(0.9 - k, 0, 1))
			end
		end
		glow.Brightness = if f < B then beat * 0.9 else 1.2 * (1 - ramp(f, B, B + 40))
		glow.Range = if f < S then 10 elseif f < B then 13 else 34
		local shot = ramp(f, B, B + 6, "Quart Out")
		local wilt = ramp(f, B + 40, B + 62, "Quad In")
		for _, s in threads do
			local shown = f >= B and f < B + 64
			s.line.Enabled = shown
			local p = {}
			for i, v in SHAPE.stamen do
				p[i] = centre + s.out * v[1] * (1 + 0.1 * wilt) + up * v[2] * s.tall * (1 - 0.25 * wilt)
			end
			if shown then
				lay(s, p, math.max(shot, 0.03), { s.line })
				s.line.Width0, s.line.Width1 = 0.34 * (1 - 0.6 * wilt), 0.2 * (1 - 0.6 * wilt)
				s.line.Transparency = NumberSequence.new(wilt)
			end
			-- the lights on their tips let go and drift down like lanterns
			local free = math.max(0, f - (B + 34 + s.seed)) / 60
			local tipAt = if shown and free == 0 then s.b.WorldPosition else p[4]
			local fall = math.min(free * free * 2.2, free * 5.5)
			local drift = Vector3.new(math.noise(free, s.seed) * 5, 0, math.noise(free, s.seed + 9) * 5)
				* math.min(free, 1.5)
			local size = 0.75 * math.min(1, shot * 1.4) * (1 - ramp(f, B + 96, B + 122))
			local place = tipAt - up * fall + drift
			if s == last then -- this one finds its way into the fighter's hand and goes out there
				local k = ramp(f, B + 34, look.HomeAt, "Sine InOut")
				place = place:Lerp(look.Home, k)
				size = 0.75 * math.min(1, shot * 1.4) * (1 - ramp(f, look.HomeAt + 6, look.HomeAt + 16, "Quad In"))
			end
			s.ball.Transparency = if f >= B and size > 0.03 then 0 else 1
			s.ball.Size = Vector3.one * math.max(size, 0.05)
			s.ball.Position = place
		end
	end
end

return Flower
