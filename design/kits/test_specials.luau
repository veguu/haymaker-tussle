-- TEST A KIT'S REAL SPECIALS (paste into execute_luau, data model Client, during a Studio play test, in a round; freeze
-- the bots first on the server: workspace:SetAttribute("HT_BotsFrozen", true)).
--   return _G.special("Frost", "r", 8)         wears the kit ON THE SERVER, stands 8 studs from a bot, presses the key
--   return _G.special("Frost", "t", 8, "w")    and the same with W held (the mobility specials go where the keys point)
-- It reports the clip and when its strike frame comes, when the server said each hit landed and on whom (with how far
-- they were from the caster at the press), how far each was thrown, and where the caster ended up.
-- A "miss" while a round counts down means nothing: nobody can be hit then.
-- The kit is saved on the player's profile: wear the one they had (_G.wear("Boxer")) when finished.
local P = game.Players.LocalPlayer
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local VU = game:GetService("VirtualUser")
local NET = game.ReplicatedStorage.HaymakerTussleNet
local log = {}
local started = 0
for _, c in _G.SpecialConns or {} do
	c:Disconnect()
end
local function add(...)
	table.insert(log, { at = os.clock() - started, ... })
end
_G.SpecialConns = {
	NET.HitConfirmed.OnClientEvent:Connect(function(attacker, target, strength)
		if attacker == P.Character then
			add("hit", target, strength)
		end
	end),
	NET.SpecialStarted.OnClientEvent:Connect(function(who, id)
		if who == P.Character then
			add("started", id)
		end
	end),
	NET.SpecialEnded.OnClientEvent:Connect(function(who, id, why)
		if who == P.Character then
			add("ended", id .. " " .. tostring(why))
		end
	end),
	NET.Frozen.OnClientEvent:Connect(function(who)
		add("frozen", who, 0)
	end),
}

_G.wear = function(kit)
	if P:GetAttribute("HT_Kit") ~= kit then
		NET.ClassSelect:FireServer(kit)
	end
	local t0 = os.clock()
	while P:GetAttribute("HT_Kit") ~= kit and os.clock() - t0 < 4 do
		task.wait()
	end
	task.wait(0.5)
	return P:GetAttribute("HT_Kit")
end

local function clear(me, b, look, gap)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = { me }
	for _, m in CollectionService:GetTagged("HT_Combatant") do
		table.insert(ignore, m)
	end
	params.FilterDescendantsInstances = ignore
	for d = -gap - 2, 18, 2 do
		local hit =
			workspace:Raycast(b.Position + look * d + Vector3.yAxis * 2, Vector3.yAxis * -8, params)
		if not hit or math.abs(hit.Position.Y - (b.Position.Y - 3)) > 0.8 then
			return false
		end
	end
	return workspace:Raycast(b.Position - look * (gap + 1), look * 22, params) == nil
end

_G.special = function(kit, key, gap, move, seconds)
	if _G.wear(kit) ~= kit then
		return "could not wear " .. kit
	end
	local me = P.Character
	local root = me.HumanoidRootPart
	local look = (root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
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
	_G.lastBot = bot
	local b = bot.HumanoidRootPart
	root.CFrame = CFrame.lookAt(b.Position - look * gap, b.Position)
	root.AssemblyLinearVelocity = Vector3.zero
	if move then
		VU:SetKeyDown(move)
	end
	task.wait(if move then 0.12 else 0.6)
	local from = {}
	for _, m in CollectionService:GetTagged("HT_Combatant") do
		local r = m:FindFirstChild("HumanoidRootPart")
		if r then
			from[m] = r.Position
		end
	end
	local at0 = root.Position
	local face0 = root.CFrame.LookVector
	table.clear(log)
	started = os.clock()
	local tracks, peak = {}, {}
	local rise, frames, fast = 0, 0, 0
	local conn = me.Humanoid.Animator.AnimationPlayed:Connect(function(t)
		tracks[t] = os.clock() - started
	end)
	local beat = RunService.Heartbeat:Connect(function()
		frames += 1
		rise = math.max(rise, root.Position.Y - at0.Y)
		fast = math.max(fast, (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude)
		for m, p in from do
			local r = m:FindFirstChild("HumanoidRootPart")
			if r then
				local k = peak[m] or { far = 0, up = 0 }
				peak[m] = k
				k.far = math.max(k.far, ((r.Position - p) * Vector3.new(1, 0, 1)).Magnitude)
				k.up = math.max(k.up, r.Position.Y - p.Y)
			end
		end
	end)
	VU:SetKeyDown(key)
	task.wait(0.08)
	VU:SetKeyUp(key)
	task.wait(0.25)
	if move then
		VU:SetKeyUp(move)
	end
	task.wait((seconds or 2.8) - 0.33)
	conn:Disconnect()
	beat:Disconnect()
	local out = { `{kit} {key} gap {gap}, {math.floor(frames / (os.clock() - started))} fps` }
	for t, at in tracks do
		table.insert(out, string.format("  clip %s at %.2f (%.2fs)", t.Name, at, t.Length))
	end
	local counts = {}
	for _, e in log do
		if typeof(e[2]) == "Instance" then
			local m = e[2]
			local d = from[m] and (from[m] - at0) or Vector3.zero
			local k = peak[m] or { far = 0, up = 0 }
			counts[m] = (counts[m] or 0) + 1
			table.insert(
				out,
				string.format(
					"  %.2f %s %s%s strength %.0f | was %.1f away, %.1f ahead | thrown %.0f, up %.0f",
					e.at,
					e[1],
					m.Name,
					m == bot and "*" or "",
					tonumber(e[3]) or 0,
					(d * Vector3.new(1, 0, 1)).Magnitude,
					d:Dot(face0),
					k.far,
					k.up
				)
			)
		else
			table.insert(out, string.format("  %.2f %s %s", e.at, e[1], tostring(e[2])))
		end
	end
	local went = root.Position - at0
	table.insert(
		out,
		string.format(
			"  caster went %.1f ahead, rose %.1f, top speed %.0f",
			went:Dot(face0),
			rise,
			fast
		)
	)
	return table.concat(out, "\n")
end
return "ready"
