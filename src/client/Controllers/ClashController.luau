--!strict
-- ClashController - what a clash looks like on this client: the barrage on both fighters, the impacts
-- between them, the winner's finishing swing and the bounce off a third party. The server decides all of it.
-- The tapping itself comes through CombatController, because it's the same button as punching. (The contest
-- bar for the two in it went with the old UI, the owner 2026-12-04: the new HUD brings its own.)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Net = require(ReplicatedStorage.Shared.Net)

local cfg = GameConfig.Clash
local FINISH_SWING = "Right"

local ClashController = Knit.CreateController({
	Name = "ClashController",
})

type Showing = { a: Model, b: Model, nextPulse: number, sounded: boolean }

function ClashController:KnitStart()
	local started = Net.client("ClashStarted")
	local ended = Net.client("ClashEnded")
	local repelled = Net.client("ClashRepelled")
	if not started or not ended or not repelled then
		warn("[Haymaker Tussle] clash remotes missing; clashes won't show")
		return
	end
	local anim = Knit.GetController("AnimController")
	local fx = Knit.GetController("FxController")

	local showing: { Showing } = {}

	local function stopShowing(a: Model, b: Model)
		for index = #showing, 1, -1 do
			if showing[index].a == a and showing[index].b == b then
				table.remove(showing, index)
			end
		end
		anim:SetBarrage(a, false)
		anim:SetBarrage(b, false)
	end

	started.OnClientEvent:Connect(function(a: Model, b: Model, _seconds: number)
		if not a or not b then
			return
		end
		anim:CancelSwing(a)
		anim:CancelSwing(b)
		-- Half a loop apart, so the fists alternate across the pair.
		anim:SetBarrage(a, true, 0)
		anim:SetBarrage(b, true, 0.5)
		table.insert(showing, { a = a, b = b, nextPulse = os.clock(), sounded = false })
	end)

	ended.OnClientEvent:Connect(
		function(
			a: Model,
			b: Model,
			winner: Model?,
			_reason: string,
			_scoreA: number,
			_scoreB: number
		)
			if not a or not b then
				return
			end
			stopShowing(a, b)
			if winner and winner.Parent then
				anim:PlaySwing(winner, FINISH_SWING)
				-- the blow that ends a clash is a finisher: the heavy swing sound (Core/SwingSound)
				fx:Swing(winner, "heavy")
			end
		end
	)

	repelled.OnClientEvent:Connect(function(attacker: Model, target: Model)
		if attacker and target and attacker.Parent and target.Parent then
			fx:ClashRepel(target, attacker)
			anim:HitLanded(nil, attacker, GameConfig.Knockback.BaseSpeed / 2)
		end
	end)

	RunService.Heartbeat:Connect(function()
		if #showing == 0 then
			return
		end
		local now = os.clock()
		for index = #showing, 1, -1 do
			local one = showing[index]
			if not one.a.Parent or not one.b.Parent then
				table.remove(showing, index)
			elseif now >= one.nextPulse then
				one.nextPulse = now + cfg.PulseSeconds
				-- ONE sound for the whole barrage, at its first pulse, left to ring (the owner, 2026-12-11: never
				-- match the sound to the combat timings; a bump every 0.14 s read as drums).
				fx:ClashPulse(one.a, one.b, one.sounded)
				one.sounded = true
			end
		end
	end)
end

return ClashController
