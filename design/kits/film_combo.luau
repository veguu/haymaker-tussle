-- FILM A REAL COMBO (paste into execute_luau, data model Client, during a Studio play test, in a round; freeze the bots
-- first on the server: workspace:SetAttribute("HT_BotsFrozen", true)).
--   _G.film("Frost", 1.7, 5.2, 0.16)   mashes M1 for 1.7 s at a bot 5.2 studs away, a click every 0.16 s; returns the
--                                      clips that played and the gap between the fighters over time
--   _G.strip("Frost", 0.1, 0.042)      lays that take out as a filmstrip in profile (then take a screen capture)
-- The clicks are real (VirtualUser), so the whole client path runs, the step-in included. The kit is set on this client
-- only: nothing is saved. It works while another window covers Studio, when video capture does not, because it records
-- the bodies and not the picture. Never shipped with the game.
local P = game.Players.LocalPlayer
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local VU = game:GetService("VirtualUser")
local PARTS = { "Head", "Torso", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }
_G.Film = {}

-- open floor round the bot and 22 studs on: a fighter stood against something never steps in
local function clear(me, b, look, gap)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = { me }
	for _, m in CollectionService:GetTagged("HT_Combatant") do
		table.insert(ignore, m)
	end
	params.FilterDescendantsInstances = ignore
	for d = -gap - 2, 22, 2 do
		local hit =
			workspace:Raycast(b.Position + look * d + Vector3.yAxis * 2, Vector3.yAxis * -8, params)
		if not hit or math.abs(hit.Position.Y - (b.Position.Y - 3)) > 0.8 then
			return false
		end
	end
	return workspace:Raycast(b.Position - look * (gap + 1), look * 26, params) == nil
end

_G.film = function(kit, seconds, gap, every)
	local me = P.Character
	local root = me.HumanoidRootPart
	P:SetAttribute("HT_Kit", kit)
	local look = (root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit -- the game turns the body back to this
	local bot
	for _, m in CollectionService:GetTagged("HT_Combatant") do
		local r, h = m:FindFirstChild("HumanoidRootPart"), m:FindFirstChildOfClass("Humanoid")
		if
			string.match(m.Name, "^Bot %d")
			and r
			and h
			and h.Health > 0
			and r.AssemblyLinearVelocity.Magnitude < 2
			and clear(me, r, look, gap)
		then
			bot = m
			break
		end
	end
	if not bot then
		return kit .. ": no bot with open floor ahead"
	end
	local b = bot.HumanoidRootPart
	local face = CFrame.lookAt(b.Position - look * gap, b.Position)
	root.CFrame, root.AssemblyLinearVelocity = face, Vector3.zero
	local cam = workspace.CurrentCamera
	cam.CFrame =
		CFrame.lookAt(root.Position - look * 12 + Vector3.yAxis * 5, root.Position + look * 10)
	task.wait(0.6)
	local frames, swings, t0 = {}, {}, os.clock()
	local played = me.Humanoid.Animator.AnimationPlayed:Connect(function(tr)
		if string.find(tr.Animation.Name, "Hit%d") then
			table.insert(swings, string.format("%s@%.2f", tr.Animation.Name, os.clock() - t0))
		end
	end)
	local beat = RunService.Heartbeat:Connect(function()
		local f =
			{ t = os.clock() - t0, me = {}, bot = {}, gap = (b.Position - root.Position):Dot(look) }
		for i, n in PARTS do
			local p, q = me:FindFirstChild(n), bot:FindFirstChild(n)
			f.me[i] = p and face:ToObjectSpace(p.CFrame)
			f.bot[i] = q and face:ToObjectSpace(q.CFrame)
		end
		f.stun = bot:GetAttribute("HT_Stunned") ~= nil
		table.insert(frames, f)
	end)
	local clickAt = 0
	while os.clock() - t0 < seconds do
		if os.clock() - t0 >= clickAt then
			clickAt += every
			VU:Button1Down(cam.ViewportSize / 2, cam.CFrame)
			task.wait(0.05)
			VU:Button1Up(cam.ViewportSize / 2, cam.CFrame)
		end
		task.wait()
	end
	task.wait(0.4)
	beat:Disconnect()
	played:Disconnect()
	_G.Film[kit] = { frames = frames, swings = swings }
	local line, last = "", -1
	for _, f in frames do
		if f.t - last >= 0.15 then
			last = f.t
			line ..= string.format("%.1f ", f.gap)
		end
	end
	return string.format("%s vs %s: %s | gap %s", kit, bot.Name, table.concat(swings, " "), line)
end

local SIZE = { Vector3.one * 1.2, Vector3.new(2, 2, 1) }
local COLOUR = { Color3.fromRGB(245, 210, 170), Color3.fromRGB(60, 65, 80) } -- head, torso; then right red, left blue
local base = Vector3.new(3000, 900, 300)
_G.strip = function(kit, from, step)
	local old = workspace:FindFirstChild("HT_Strip")
	if old then
		old:Destroy()
	end
	local atmosphere = game.Lighting:FindFirstChildOfClass("Atmosphere")
	if atmosphere then
		atmosphere.Density = 0
	end
	local folder = Instance.new("Folder")
	folder.Name = "HT_Strip"
	local function part(size, colour, cf)
		local p = Instance.new("Part")
		p.Anchored, p.CastShadow, p.Material = true, false, Enum.Material.SmoothPlastic
		p.Size, p.Color, p.CFrame, p.Parent = size, colour, cf, folder
	end
	part(
		Vector3.new(400, 200, 1),
		Color3.fromRGB(205, 208, 214),
		CFrame.new(base - Vector3.zAxis * 12)
	)
	for k = 0, 38 do
		local f
		for _, g in _G.Film[kit].frames do
			if g.t >= from + k * step then
				f = g
				break
			end
		end
		if f and f.me[2] then
			local shift = f.me[2].Position.Z
			local cell = CFrame.new(
				base + Vector3.new((k % 13 - 6) * 11 - 3, (1 - k // 13) * 10, 0)
			) * CFrame.Angles(0, math.rad(-90), 0)
			for who, set in { f.me, f.bot } do
				for i = 1, 6 do
					if set[i] and math.abs(set[i].Position.Z - shift) < 8.5 then
						local colour = COLOUR[i]
							or (
								if i % 2 == 1
									then Color3.fromRGB(230, 80, 70)
									else Color3.fromRGB(70, 120, 230)
							)
						if who == 2 then -- the victim: yellow while stunned
							colour = if f.stun
								then Color3.fromRGB(230, 200, 80)
								else Color3.fromRGB(150, 155, 165)
						end
						part(
							SIZE[i] or Vector3.new(1, 2, 1),
							colour,
							cell * (CFrame.new(0, 0, -shift) * set[i])
						)
					end
				end
			end
		end
	end
	folder.Parent = workspace
	RunService:BindToRenderStep("HT_Strip", 3000, function()
		local cam = workspace.CurrentCamera
		cam.CameraType, cam.FieldOfView = Enum.CameraType.Scriptable, 16
		cam.CFrame = CFrame.lookAt(base + Vector3.zAxis * 178, base)
	end)
	return "take a screen capture; RunService:UnbindFromRenderStep('HT_Strip') gives the camera back"
end
return "ready"
