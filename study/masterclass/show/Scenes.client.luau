-- Plays whole performances: body, weapon, camera, screen colours and every effect on its own frame.
-- Number keys pick a scene, F = slow motion, C = free camera. For filming: set workspace.Fire to a scene's name.
local RunService = game:GetService("RunService")
local Http = game:GetService("HttpService")
local Input = game:GetService("UserInputService")
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local Player = require(RS:WaitForChild("Player"))
local Flower = require(RS:WaitForChild("Flower"))
local data = { looks = Http:JSONDecode(require(RS:WaitForChild("Looks"))), clips = {} }
for _, m in RS:WaitForChild("Clips"):GetChildren() do
	data.clips[m.Name] = Http:JSONDecode(require(m))
end
local scenes = workspace:WaitForChild("Scenes")
local props = RS:WaitForChild("Props")

local function screen(class)
	local x = Lighting:FindFirstChildOfClass(class) or Instance.new(class)
	x.Parent = Lighting
	return x
end
local blur, grade, bloom = screen("BlurEffect"), screen("ColorCorrectionEffect"), screen("BloomEffect")
local day = { Lighting.ClockTime, Lighting.Ambient, Lighting.OutdoorAmbient, Lighting.ExposureCompensation }
local made -- everything the running scene put in the world

local function eased(name, k)
	local style, dir = string.match(name or "Linear", "(%a+) ?(%a*)")
	style = ({ Circ = "Circular", Quint = "Quint", Sextic = "Exponential", Expo = "Exponential" })[style] or style
	return game:GetService("TweenService")
		:GetValue(k, Enum.EasingStyle[style], Enum.EasingDirection[if dir == "" then "In" else dir])
end
local function at(track, f) -- keys are {frame, value, ease out of this key}
	local a = track[1]
	for i, b in track do
		if b[1] > f then
			if i == 1 then
				return b[2]
			end
			local k = eased(a[3], (f - a[1]) / (b[1] - a[1]))
			if type(a[2]) == "table" then
				local out = {}
				for n, v in a[2] do
					out[n] = v + (b[2][n] - v) * k
				end
				return out
			end
			return a[2] + (b[2] - a[2]) * k
		end
		a = b
	end
	return a[2]
end
local function frame(clip, part, f) -- one part's place, between two frames
	local list = clip[part]
	local i = math.clamp(math.floor(f), 0, #list - 1)
	local j = math.min(i + 1, #list - 1)
	local a, b = CFrame.new(table.unpack(list[i + 1])), CFrame.new(table.unpack(list[j + 1]))
	if part == "CamPart" and (a.Position - b.Position).Magnitude > 2.5 then
		return a -- a cut: nothing in between
	end
	return a:Lerp(b, math.clamp(f - i, 0, 1))
end

-- the two pieces of redcube that its timeline makes from code instead of from an effect
local special = {}
local function prop(scene, name) -- a scene may bring its own set of pieces
	return props[name .. (scene:GetAttribute("Pieces") or "")]:Clone()
end
function special.cubes(scene, colour) -- cubes rise out of the floor in a ring, overshoot, then shrink to nothing
	local g = scene.Fx[scene:GetAttribute("CubesAt") or "ground"].CFrame
	for _ = 1, 35 do
		local a, r = math.random() * 2 * math.pi, 3 + math.random()
		local eye = workspace.CurrentCamera.CFrame.Position
		for _ = 1, 8 do -- never right in front of the lens
			if (g * CFrame.new(math.cos(a) * r, 0, math.sin(a) * r).Position - eye).Magnitude > 3.5 then
				break
			end
			a = math.random() * 2 * math.pi
		end
		local up, size, life = 2 + 3 * math.random(), 0.5 + 1.5 * math.random(), 0.5 + 1.5 * math.random()
		local c = prop(scene, "Cube")
		local from = g * CFrame.new(math.cos(a) * r, 0, math.sin(a) * r) + Vector3.new(0, up, 0)
		c.Parent = made
		local own = {}
		for _, p in c:GetChildren() do
			own[p] = p.Color
		end
		Player.over(life, function(k)
			local rise = eased("Quad Out", math.min(k * 2.5, 1))
			for p, col in own do
				local extra = if p.Name == "Cube2" then 0.2 else 0
				p.Size = Vector3.one * math.max((size + extra) * (1 - k), 0.01)
				p.CFrame = from - Vector3.new(0, (up + 0.5) * rise, 0)
				p.Color = col:Lerp(colour or Color3.fromRGB(255, 89, 89), k)
			end
		end, function()
			c:Destroy()
		end)
	end
end
function special.blocks(scene, colour) -- long blocks shoot backwards out of a jump, one every 0.05 s
	local b = scene.Fx[scene:GetAttribute("BlocksAt") or "Boost"].CFrame
	for i = 0, 4 do
		task.delay(i * 0.05 * Player.slow, function()
			local p = prop(scene, "Block")
			local r = function()
				return (math.random() * 2 - 1) * 3
			end
			local from, away = b * CFrame.new(r(), r(), r()) * CFrame.Angles(0, math.rad(90), 0), -math.random(5, 10)
			local own = p.Color
			p.Parent = made
			Player.over(0.5, function(k)
				local e = eased("Quad Out", k)
				p.Size = Vector3.new(16, 1, 1) * math.max(1 - e, 0.005)
				p.CFrame = from * CFrame.new(away * e, 0, 0)
				p.Color = own:Lerp(colour or Color3.fromRGB(85, 20, 20), e)
			end, function()
				p:Destroy()
			end)
		end)
	end
end

-- solid glowing pieces: place, size and see-through value written down for every frame
local baked = {}
local function solids(scene)
	local out, box = {}, scene:FindFirstChild("Solids")
	for _, p in box and box:GetChildren() or {} do
		local key = scene.Name .. "/" .. p.Name
		if not baked[key] then
			for name, clip in data.clips do
				if string.find(name, scene.Name .. "Solids", 1, true) == 1 and clip[p.Name] then
					local rows = {}
					for i, v in clip[p.Name].rows do
						rows[i] = {
							CFrame.new(table.unpack(v, 1, 12)),
							Vector3.new(v[13], v[14], v[15]),
							v[16],
						}
					end
					baked[key] = { from = clip[p.Name].from, rows = rows }
				end
			end
		end
		p.Transparency = 1
		local light = p:FindFirstChildOfClass("PointLight")
		if light then
			light:SetAttribute("Own", light:GetAttribute("Own") or light.Brightness)
			light.Brightness = 0
		end
		local marks, full = {}, p:GetAttribute("FullX") -- what hangs on it keeps its place when the piece grows or shrinks
		if full then
			full = Vector3.new(full, p:GetAttribute("FullY"), p:GetAttribute("FullZ"))
			for _, a in p:GetDescendants() do
				if a:IsA("Attachment") and a.Parent == p or a:IsA("Attachment") and a.Parent.Parent == p then
					a:SetAttribute("At", a:GetAttribute("At") or a.Position)
					table.insert(marks, { a, a:GetAttribute("At") / full })
				end
			end
		end
		table.insert(out, { part = p, marks = marks, light = light, from = baked[key].from, rows = baked[key].rows })
	end
	return out
end
local function moveSolids(list, clock)
	for _, s in list do
		local f = clock - s.from
		local i = math.floor(f)
		local a, b = s.rows[i + 1], s.rows[i + 2]
		if f < 0 or not a then
			if s.part.Transparency < 1 then
				s.part.Transparency = 1
			end
			if s.light then
				s.light.Brightness = 0
			end
		else
			b = b or a
			local k = f - i
			s.part.CFrame = a[1]:Lerp(b[1], k)
			s.part.Size = a[2]:Lerp(b[2], k)
			for _, m in s.marks do
				m[1].Position = m[2] * s.part.Size
			end
			local t = a[3] + (b[3] - a[3]) * k
			if s.light then
				s.light.Brightness = s.light:GetAttribute("Own") * math.max(1 - t, 0)
			end
			s.part.Transparency = if s.part:GetAttribute("Unseen") then 1 else t
		end
	end
end
local now -- the scene being played
local clock = 0
local function fire(scene, name)
	if string.sub(name, 1, 1) == "!" then
		local last = scene:GetAttribute("PieceEnd") -- the colour its solid pieces die in
		special[string.sub(name, 2)](scene, last and Color3.new(last.X, last.Y, last.Z))
	elseif string.sub(name, 1, 1) == "@" then -- worn by the body: played where it is
		local x = scene
		for step in string.gmatch(string.sub(name, 2), "[^/]+") do
			x = x[step]
		end
		Player.emit(x)
	else
		local fx = scene.Fx[name]:Clone()
		fx.Parent = made
		Player.emit(fx)
		local to = scene.Fx:FindFirstChild(name .. "To") -- some effects travel while they play
		if to then
			local a = fx.CFrame
			Player.over(to:GetAttribute("Seconds"), function(k)
				fx.CFrame = a:Lerp(to.CFrame, eased(to:GetAttribute("Ease"), k))
			end)
		end
	end
end
local function start(name)
	local scene = scenes:FindFirstChild(name or "")
	if not scene then
		return
	end
	if made then
		made:Destroy()
	end
	made = Instance.new("Folder")
	made.Name = "Playing"
	made.Parent = workspace
	local cues, joints, ribbons = {}, {}, {}
	for f, list in Http:JSONDecode(scene:GetAttribute("Cues")) do
		table.insert(cues, { tonumber(f), list })
	end
	table.sort(cues, function(a, b)
		return a[1] < b[1]
	end)
	for _, m in scene:GetDescendants() do
		if m:IsA("Motor6D") and m.Part1 then
			local rig = m:FindFirstAncestorOfClass("Model") -- with two people in a scene, each brings a clip of their own
			local clip = data.clips[rig and rig:GetAttribute("Clip") or scene:GetAttribute("Clip") or ""]
			if clip and clip[m.Part1.Name] then
				table.insert(joints, { m, clip })
			end
		elseif
			m:IsA("Trail")
			and not m:FindFirstAncestor("Piece")
			and not m:FindFirstAncestor("Bezier")
			and not m:FindFirstAncestor("Fx")
		then -- flying pieces slow their own
			m:SetAttribute("Own", m:GetAttribute("Own") or m.Lifetime)
			m.Lifetime = m:GetAttribute("Own") * Player.slow
			m:Clear()
			if m:GetAttribute("From") then -- a ribbon that only draws during the strike
				m.Enabled = false
				table.insert(ribbons, m)
			end
		end
	end
	now = {
		scene = scene,
		cues = cues,
		joints = joints,
		solids = solids(scene),
		ribbons = ribbons,
		cam = data.clips[scene:GetAttribute("CamClip") or ""],
		look = data.looks[scene:GetAttribute("Look") or ""] or {},
		length = scene:GetAttribute("Length"),
		next = 1,
		flower = if scene:FindFirstChild("FlowerAt")
			then Flower.new(made, scene.FlowerAt.Position, scene.FlowerAt:GetAttributes())
			else nil,
	}
	local hour = scene:GetAttribute("Clock") -- some scenes play at night
	Lighting.ClockTime = hour or day[1]
	Lighting.Ambient = if hour then Color3.fromRGB(74, 84, 120) else day[2]
	Lighting.OutdoorAmbient = if hour then Color3.fromRGB(120, 134, 185) else day[3]
	Lighting.ExposureCompensation = if hour then 0.35 else day[4]
	clock = 0
	bloom.Size, bloom.Intensity = scene:GetAttribute("BloomSize") or 24, scene:GetAttribute("Bloom") or 1
end
local looping = true
local before = os.clock()
RunService.PreSimulation:Connect(function()
	local dt = os.clock() - before -- real time: the engine's own step is capped when a scene is heavy, and the body falls behind its effects
	before += dt
	local speed = workspace:GetAttribute("Speed") or 1
	Player.slow = 1 / speed
	if not now then
		return
	end
	clock += dt * 60 * speed
	for _, j in now.joints do
		j[1].Transform = frame(j[2], j[1].Part1.Name, clock)
	end
	moveSolids(now.solids, clock)
	for _, m in now.ribbons do
		m.Enabled = clock >= m:GetAttribute("From") and clock <= m:GetAttribute("To")
	end
	while now.cues[now.next] and clock >= now.cues[now.next][1] do
		for _, name in now.cues[now.next][2] do
			fire(now.scene, name)
		end
		now.next += 1
	end
	if now.flower then
		now.flower(clock)
	end
	if clock > now.length and looping then
		start(now.scene.Name)
	end
end)
local free = false
RunService:BindToRenderStep("View", Enum.RenderPriority.Last.Value, function()
	local cam = workspace.CurrentCamera
	local me = game:GetService("Players").LocalPlayer.Character
	for _, p in me and me:GetDescendants() or {} do
		if p:IsA("BasePart") or p:IsA("Decal") then
			p.LocalTransparencyModifier = if free then 0 else 1
		end
	end
	if free or not now then
		cam.CameraType = Enum.CameraType.Custom
		return
	end
	local look, f = now.look, clock
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = if now.cam then now.scene.Cam.CFrame * frame(now.cam, "CamPart", f) else now.scene.Cam.CFrame
	cam.FieldOfView = if look.Fov then at(look.Fov, f) else 70
	blur.Size = if look.Blur then at(look.Blur, f) else 0
	for _, p in { "Brightness", "Contrast", "Saturation" } do
		grade[p] = if look[p] then at(look[p], f) else 0
	end
	local t = if look.Tint then at(look.Tint, f) else { 1, 1, 1 }
	grade.TintColor = Color3.new(t[1], t[2], t[3])
end)
Input.InputBegan:Connect(function(i, typed)
	if typed then
		return
	end
	if i.KeyCode == Enum.KeyCode.F then
		workspace:SetAttribute("Speed", if (workspace:GetAttribute("Speed") or 1) == 1 then 0.2 else 1)
	elseif i.KeyCode == Enum.KeyCode.C then
		free = not free
	end
	local n = i.KeyCode.Value - Enum.KeyCode.Zero.Value
	for _, s in scenes:GetChildren() do
		if s:GetAttribute("Key") == n then
			start(s.Name)
		end
	end
end)
workspace:GetAttributeChangedSignal("Fire"):Connect(function()
	looping = false
	start(workspace:GetAttribute("Fire"))
end)
start(workspace:GetAttribute("First") or "RedOriginal")

local gui = Instance.new("ScreenGui")
local text = Instance.new("TextLabel")
text.Text = "1 2 3  the originals: ink, slash, cubes      4 5 6  mine      F  slow      C  free camera"
text.Size, text.Position, text.BackgroundTransparency = UDim2.new(1, 0, 0, 28), UDim2.new(0, 0, 1, -40), 1
text.TextColor3, text.TextStrokeTransparency, text.TextSize, text.Font =
	Color3.new(1, 1, 1), 0.3, 18, Enum.Font.GothamBold
text.Parent = gui
gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
