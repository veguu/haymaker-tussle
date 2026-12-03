-- 1, 2, 3: look at a station.  0: walk around freely.  Everything loops.
local RunService = game:GetService("RunService")
local Http = game:GetService("HttpService")
local Input = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")
local Player = require(RS:WaitForChild("Player"))
local stage = workspace:WaitForChild("Stage")
local clips = Http:JSONDecode(require(RS:WaitForChild("Clips")))

local function animate(rig, clip, gap)
	local joints = {}
	for _, m in rig:GetDescendants() do
		if m:IsA("Motor6D") and m.Part1 then
			joints[m.Part1.Name] = m
		end
	end
	local n = #clip.Torso
	RunService.PreSimulation:Connect(function()
		local f = (workspace:GetServerTimeNow() * 60 * (workspace:GetAttribute("Speed") or 1)) % (n + gap)
		local i = math.min(math.floor(f), n - 1)
		local k = if i >= n - 1 then 0 else f - i
		for part, frames in clip do
			local m = joints[part]
			if m then
				m.Transform = CFrame.new(table.unpack(frames[i + 1]))
					:Lerp(CFrame.new(table.unpack(frames[math.min(i + 2, n)])), k)
			end
		end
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
						local copy = fx:Clone()
						copy.Parent = workspace
						Player.emit(copy)
						game:GetService("Debris"):AddItem(copy, 6)
					end
				end
				task.wait(holder:GetAttribute("Every"))
			end
		end)
	end
end
local view = workspace:GetAttribute("Start") or 1
RunService:BindToRenderStep("View", Enum.RenderPriority.Last.Value, function()
	local cam = workspace.CurrentCamera
	local at = stage:FindFirstChild("Cam" .. view)
	if at then
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = at.CFrame
		cam.FieldOfView = 60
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
