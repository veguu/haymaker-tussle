--!strict
-- SpeedAuditService - what the server itself measures about each character.
--
-- Clients own their characters, so nothing they report is believed. This samples
-- positions on a timer to get real speed and velocity, and keeps a short history so a
-- punch can look back at where a target was when the attacker saw it (lag compensation).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Combatants = require(script.Parent.Parent.Combatants)

local cfg = GameConfig.Security

-- `jumped`: it got here faster than any run or knockback (a big charged dash). Where it has been still counts for
-- looking back; only its speed is measured from here on.
type Sample = { t: number, pos: Vector3, jumped: boolean? }

local SpeedAuditService = Knit.CreateService({
	Name = "SpeedAuditService",
})

local histories: { [Model]: { Sample } } = {}

local function sampleAll()
	local now = os.clock()
	local seen: { [Model]: boolean } = {}
	for _, model in Combatants.all() do
		seen[model] = true
		local root = Combatants.rootOf(model)
		if root then
			local history = histories[model]
			if not history then
				history = {}
				histories[model] = history
			end
			local last = history[#history]
			-- Too fast to be running or knockback: it doesn't count as speed. And this far in one sample is a teleport
			-- (ours, a round's start or end), so the old samples describe somewhere else altogether. A full dash used to
			-- count as one, and punches at whoever had just dashed missed.
			local moved = if last then (root.Position - last.pos).Magnitude else 0
			if moved > cfg.TeleportStuds then
				table.clear(history)
				last = nil
			end
			table.insert(history, {
				t = now,
				pos = root.Position,
				jumped = last ~= nil and moved / math.max(now - last.t, 0.001) > cfg.TeleportSpeed,
			})
			while #history > 1 and now - history[1].t > cfg.HistorySeconds do
				table.remove(history, 1)
			end
		end
	end
	for model in histories do
		if not seen[model] then
			histories[model] = nil
		end
	end
end

--- Measured flat velocity over the recent window, as (x, z).
function SpeedAuditService:GetVelocity(model: Model): (number, number)
	local history = histories[model]
	if not history or #history < 2 then
		return 0, 0
	end
	local last = history[#history]
	local index = math.max(#history - cfg.SpeedSampleWindow, 1)
	for later = #history, index + 1, -1 do
		if history[later].jumped then
			index = later
			break
		end
	end
	local first = history[index]
	local dt = last.t - first.t
	if dt <= 0 then
		return 0, 0
	end
	return (last.pos.X - first.pos.X) / dt, (last.pos.Z - first.pos.Z) / dt
end

--- Measured flat speed, never above the trust cap, whatever a client does.
function SpeedAuditService:GetTrustedSpeed(model: Model): number
	local x, z = self:GetVelocity(model)
	return math.min(math.sqrt(x * x + z * z), cfg.SpeedTrustCap)
end

--- Where the model was at `when`, on os.clock(). The newest point is where it is right now, so a moment
--- after the last stored sample is drawn between that sample and the live position, not held at the
--- sample. Falls back to the oldest sample.
function SpeedAuditService:PositionAtTime(model: Model, when: number): Vector3?
	local root = Combatants.rootOf(model)
	local live = root and root.Position or nil
	local history = histories[model]
	if not history or #history == 0 then
		return live
	end
	local last = history[#history]
	if when >= last.t then
		if not live then
			return last.pos
		end
		local span = os.clock() - last.t
		if span <= 0 then
			return live
		end
		return last.pos:Lerp(live, math.clamp((when - last.t) / span, 0, 1))
	end
	local target = when
	for i = #history, 1, -1 do
		local sample = history[i]
		if sample.t <= target then
			local nextSample = history[i + 1]
			if not nextSample then
				return sample.pos
			end
			local span = nextSample.t - sample.t
			local alpha = if span > 0 then (target - sample.t) / span else 0
			return sample.pos:Lerp(nextSample.pos, alpha)
		end
	end
	return history[1].pos
end

--- Where the model was, this many seconds ago.
function SpeedAuditService:PositionAt(model: Model, secondsAgo: number): Vector3?
	return self:PositionAtTime(model, os.clock() - secondsAgo)
end

function SpeedAuditService:KnitStart()
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed >= cfg.SpeedSampleSeconds then
			elapsed = 0
			sampleAll()
		end
	end)
end

return SpeedAuditService
