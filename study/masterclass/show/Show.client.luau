-- 1, 2, 3: look at a station.  0: walk around freely.  Everything loops.
local RunService = game:GetService("RunService")
local Http = game:GetService("HttpService")
local Input = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")
local Player = require(RS:WaitForChild("Player"))
local stage = workspace:WaitForChild("Stage")
local clips = Http:JSONDecode(require(RS:WaitForChild("Clips")))

local clock = 0 -- frames since the start; workspace.Speed slows everything together
local kick, kicked = 0, -9 -- how hard the last hit pushes the camera, and when it landed
local function play(fx, now)
	if not now and string.find(workspace:GetAttribute("Mute") or "", fx.Parent.Name, 1, true) then
		return
	end
	local copy = fx:Clone()
	local only = workspace:GetAttribute("Only") -- play a single layer, by name
	if only and only ~= "" then
		for _, x in copy:GetDescendants() do
			if
				(x:IsA("ParticleEmitter") or x:IsA("Beam") or (x:IsA("Model") and x:FindFirstChild("Start")))
				and x.Name ~= only
			then
				x:Destroy()
			end
		end
	end
	copy.Parent = workspace
	Player.emit(copy)
	for when, strength in string.gmatch(fx:GetAttribute("Kicks") or "", "([%d%.]+):([%d%.]+)") do
		task.delay(tonumber(when) * Player.slow, function()
			kick, kicked = tonumber(strength), clock / 60
		end)
	end
	game:GetService("Debris"):AddItem(copy, 6 * Player.slow)
end
RunService.PreSimulation:Connect(function(dt)
	local speed = workspace:GetAttribute("Speed") or 1
	Player.slow = 1 / speed
	clock += dt * 60 * speed
end)
local function animate(rig, clip, gap)
	local joints, cues, last = {}, {}, -1
	for _, m in rig:GetDescendants() do
		if m:IsA("Motor6D") and m.Part1 then
			joints[m.Part1.Name] = m
		end
	end
	for frame, name in string.gmatch(rig:GetAttribute("Cues") or "", "(%d+):(%w+)") do
		cues[tonumber(frame)] = name
	end
	local fx = stage:FindFirstChild(rig:GetAttribute("Effects") or "")
	local n = #clip.Torso
	RunService.PreSimulation:Connect(function()
		local f = clock % (n + gap)
		local i = math.min(math.floor(f), n - 1)
		local k = if i >= n - 1 then 0 else f - i
		for part, frames in clip do
			local m = joints[part]
			if m then
				m.Transform = CFrame.new(table.unpack(frames[i + 1]))
					:Lerp(CFrame.new(table.unpack(frames[math.min(i + 2, n)])), k)
			end
		end
		if fx then
			for frame, name in cues do
				if last < frame and f >= frame and f - last < 30 then
					play(fx[name])
				end
			end
		end
		last = f
	end)
end
for _, rig in stage:GetDescendants() do
	local id = rig:GetAttribute("Clip")
	if id and clips[id] then
		animate(rig, clips[id], 40)
	end
end
for _, holder in stage:GetChildren() do
	if holder:GetAttribute("Every") then
		task.spawn(function()
			while true do
				for _, fx in holder:GetChildren() do
					if fx:GetAttribute("Effect") then
						play(fx)
					end
				end
				task.wait(holder:GetAttribute("Every") * Player.slow)
			end
		end)
	end
end
-- for filming: workspace.Fire = "Pillar" plays that station once, at once, even when it is muted
workspace:GetAttributeChangedSignal("Fire"):Connect(function()
	local holder = stage:FindFirstChild(workspace:GetAttribute("Fire") or "")
	for _, fx in holder and holder:GetChildren() or {} do
		play(fx, true)
	end
end)
local view = workspace:GetAttribute("Start") or 1
RunService:BindToRenderStep("View", Enum.RenderPriority.Last.Value, function()
	local cam = workspace.CurrentCamera
	local at = stage:FindFirstChild("Cam" .. view)
	if at then
		cam.CameraType = Enum.CameraType.Scriptable
		-- in a tenth of a second the view closes in, then takes half a second to settle; the shake dies with it
		local t = clock / 60 - kicked
		local closed = if t < 0.1 then t / 0.1 else math.max(0, 1 - (t - 0.1) / 0.5) ^ 2
		local shake = kick * math.max(0, 1 - t / 0.55) ^ 2 * math.rad(1.4)
		local n = t * 25
		cam.CFrame = at.CFrame
			* CFrame.Angles(math.noise(n, 1) * shake * 2, math.noise(n, 7) * shake * 2, math.noise(n, 13) * shake)
		cam.FieldOfView = 60 - 8 * kick * closed
	elseif cam.CameraType == Enum.CameraType.Scriptable then
		cam.CameraType = Enum.CameraType.Custom
		cam.FieldOfView = 70
	end
	local me = game:GetService("Players").LocalPlayer.Character
	if me then
		for _, p in me:GetDescendants() do
			if p:IsA("BasePart") or p:IsA("Decal") then
				p.LocalTransparencyModifier = if at then 1 else 0
			end
		end
	end
end)
Input.InputBegan:Connect(function(i, typed)
	if typed then
		return
	end
	if i.KeyCode == Enum.KeyCode.F then
		workspace:SetAttribute("Speed", if (workspace:GetAttribute("Speed") or 1) == 1 then 0.2 else 1)
	end
	local n = i.KeyCode.Value - Enum.KeyCode.Zero.Value
	if n >= 0 and n <= 9 then
		view = n
	end
end)
workspace:GetAttributeChangedSignal("Start"):Connect(function()
	view = workspace:GetAttribute("Start")
end)
for _, p in stage:GetDescendants() do
	local text = p:GetAttribute("Label")
	if text then
		local g = Instance.new("BillboardGui")
		g.Size, g.AlwaysOnTop, g.Adornee = UDim2.fromScale(9, 1.6), true, p
		local t = Instance.new("TextLabel")
		t.Size, t.BackgroundTransparency, t.TextScaled = UDim2.fromScale(1, 1), 1, true
		t.Text, t.TextColor3, t.Font, t.TextStrokeTransparency = text, Color3.new(1, 1, 1), Enum.Font.GothamBold, 0.3
		t.Parent = g
		g.Parent = p
	end
end
