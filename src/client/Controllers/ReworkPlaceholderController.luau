--!strict
-- ReworkPlaceholderController - TEMPORARY stand-in displays for the combat rework, until the real cues
-- (camera, world effects, sound, and whatever the HUD ends up showing) are made.
--
-- Owner's rule (2026-11-29): new placeholder GUI is allowed; no existing GUI is deleted or replaced. So this
-- owns one ScreenGui of its own, "HT_ReworkPlaceholders", and touches nothing else. It only draws: the
-- numbers come from MovementController.Hud. Switch each piece off in Config/CombatConfig.Placeholders.
--
-- Pieces so far:
--   the gear shift: a thin bar, bottom centre, notched at each gear's speed. Fill = the speed your gear sets
--   (tap Shift to go up one; from top gear it drops back to first). The red tick = your real speed against
--   top gear's speed, so the gap between the speed you set and the speed you have built is visible.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)

local BAR_WIDTH = 220
local BAR_HEIGHT = 10
local FILL = Color3.fromRGB(245, 245, 245)
local FILL_FULL = Color3.fromRGB(255, 208, 64)
local BACK = Color3.fromRGB(20, 20, 24)

local ReworkPlaceholderController = Knit.CreateController({
	Name = "ReworkPlaceholderController",
})

function ReworkPlaceholderController:KnitStart()
	if not CombatConfig.Placeholders.MeterBar then
		return
	end
	local player = Players.LocalPlayer
	-- The developer's lines (numbers, states, Bloodlust counts): Studio and the place's admins. Players only see
	-- the bar.
	local developer = RunService:IsStudio() or player:GetAttribute("HT_Admin") == true
	local hud = (Knit.GetController("MovementController") :: any).Hud
	local meterCfg = CombatConfig.Meter

	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_ReworkPlaceholders"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = -1 -- under the real HUD, so it can never cover it

	local bar = Instance.new("Frame")
	bar.Name = "VelocityMeter"
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.new(0.5, 0, 0.74, 0)
	bar.Size = UDim2.fromOffset(BAR_WIDTH, BAR_HEIGHT)
	bar.BackgroundColor3 = BACK
	bar.BackgroundTransparency = 0.35
	bar.BorderSizePixel = 0
	bar.Parent = gui

	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = FILL
	fill.BorderSizePixel = 0
	fill.Parent = bar

	local tick = Instance.new("Frame")
	tick.Name = "RealSpeed"
	tick.AnchorPoint = Vector2.new(0.5, 0.5)
	tick.Position = UDim2.fromScale(0, 0.5)
	tick.Size = UDim2.fromOffset(3, BAR_HEIGHT + 8)
	tick.BackgroundColor3 = Color3.fromRGB(255, 90, 60)
	tick.BorderSizePixel = 0
	tick.ZIndex = 2
	tick.Parent = bar

	local label = Instance.new("TextLabel")
	label.Name = "Label"
	label.AnchorPoint = Vector2.new(0.5, 1)
	label.Position = UDim2.new(0.5, 0, 0, -3)
	label.Size = UDim2.fromOffset(BAR_WIDTH, 14)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextSize = 12
	label.TextColor3 = FILL
	label.TextStrokeTransparency = 0.4
	label.Text = ""
	label.Visible = developer
	label.Parent = bar

	gui.Parent = player:WaitForChild("PlayerGui")

	-- One notch where the drain stops. The fill is the speed the meter sets and the tick the real speed, on
	-- one scale (0 to the fastest speed), so the tick climbs to the edge of the fill as speed builds.
	local topSpeed = math.max(meterCfg.MaxSpeed, 1)
	local notch = Instance.new("Frame")
	notch.Name = "DrainFloor"
	notch.AnchorPoint = Vector2.new(0.5, 0)
	notch.Position = UDim2.fromScale(meterCfg.DrainAboveSpeed / topSpeed, 0)
	notch.Size = UDim2.new(0, 2, 1, 0)
	notch.BackgroundColor3 = BACK
	notch.BorderSizePixel = 0
	notch.ZIndex = 2
	notch.Parent = bar
	tick.ZIndex = 3

	local shownSet, shownSpeed = -1, -1
	RunService.RenderStepped:Connect(function()
		local meter = hud.meter or 0
		local set = math.floor(
			meterCfg.MinSpeed + (meterCfg.MaxSpeed - meterCfg.MinSpeed) * meter / meterCfg.Max + 0.5
		)
		local speed = math.floor((hud.speed or 0) + 0.5)
		if set == shownSet and speed == shownSpeed then
			return
		end
		shownSet, shownSpeed = set, speed
		fill.Size = UDim2.fromScale(math.clamp(set / topSpeed, 0, 1), 1)
		fill.BackgroundColor3 = if meter >= meterCfg.Max then FILL_FULL else FILL
		tick.Position = UDim2.fromScale(math.clamp(speed / topSpeed, 0, 1), 0.5)
		if developer then
			label.Text = `METER {math.floor(meter + 0.5)}   set {set}   speed {speed}`
		end
	end)

	local placeholders: any = CombatConfig.Placeholders
	local moves = (Knit.GetController("MoveController") :: any).State

	-- THE MOVE LINE, above the gear bar: what is charging and how far, blocking, your own airtime (M1 slams),
	-- and for a moment the last block, counter or miss.
	if placeholders.MoveState and developer then
		local status = Instance.new("TextLabel")
		status.Name = "MoveState"
		status.AnchorPoint = Vector2.new(0.5, 1)
		status.Position = UDim2.new(0.5, 0, 0, -20)
		status.Size = UDim2.fromOffset(BAR_WIDTH + 160, 16)
		status.BackgroundTransparency = 1
		status.Font = Enum.Font.GothamBold
		status.TextSize = 14
		status.TextColor3 = FILL_FULL
		status.TextStrokeTransparency = 0.3
		status.Text = ""
		status.Parent = bar

		-- BLOODLUST toward each fighter, right edge: one line each, and "G!" while a finisher is open on them.
		local lust = Instance.new("TextLabel")
		lust.Name = "Bloodlust"
		lust.AnchorPoint = Vector2.new(1, 0.5)
		lust.Position = UDim2.new(1, -12, 0.42, 0)
		lust.Size = UDim2.fromOffset(190, 150)
		lust.BackgroundTransparency = 1
		lust.Font = Enum.Font.GothamBold
		lust.TextSize = 13
		lust.TextColor3 = Color3.fromRGB(255, 120, 120)
		lust.TextStrokeTransparency = 0.3
		lust.TextXAlignment = Enum.TextXAlignment.Right
		lust.TextYAlignment = Enum.TextYAlignment.Center
		lust.Text = ""
		lust.Parent = gui

		local shownStatus, shownLust = "", ""
		RunService.RenderStepped:Connect(function()
			local text = ""
			if moves.note ~= "" then
				text = moves.note
			elseif moves.blocking then
				text = "BLOCKING   (M1 = counter)"
			elseif moves.charging and next(moves.charges) ~= nil then
				local parts = {}
				for _, name in { "M1", "Q", "Space" } do
					local share = moves.charges[name]
					if share then
						table.insert(parts, `{name} {math.floor(share * 100 + 0.5)}%`)
					end
				end
				text = `CHARGING {moves.charging}   {table.concat(parts, "   ")}`
			elseif moves.selfAir then
				text = "YOUR JUMP   (M1 = slam)"
			end
			if text ~= shownStatus then
				shownStatus = text
				status.Text = text
			end
			local lines = {}
			for _, line in moves.bloodlust do
				if line.target and line.target.Parent then
					table.insert(
						lines,
						`{line.target.Name}  {line.value}{if line.open > 0 then "  G!" else ""}`
					)
				end
			end
			local all = if #lines > 0 then "BLOODLUST\n" .. table.concat(lines, "\n") else ""
			if all ~= shownLust then
				shownLust = all
				lust.Text = all
			end
		end)
	end

	-- THE KIT BUTTONS, left edge: a developer's test setting (Studio, or the place's admins) that wears one
	-- of the four active kits at once, even mid-round. Ordinary players pick their kit on the existing
	-- Classes page between rounds; this only saves a trip there while testing. The server checks who may use it.
	if placeholders.ClassButtons and developer then
		local remote = require(ReplicatedStorage.Shared.Net).client("ClassSelect")
		local book: any = require(ReplicatedStorage.Shared.Config.Abilities)
		local buttons: { [string]: TextButton } = {}
		for index, kitId in book.Order do
			local kit = book.Kits[kitId]
			local button = Instance.new("TextButton")
			button.Name = "Kit" .. kitId
			button.AnchorPoint = Vector2.new(0, 0.5)
			button.Position = UDim2.new(0, 10, 0.4, (index - 1) * 26)
			button.Size = UDim2.fromOffset(150, 22)
			button.BackgroundColor3 = BACK
			button.BackgroundTransparency = 0.3
			button.BorderSizePixel = 0
			button.Font = Enum.Font.GothamBold
			button.TextSize = 12
			button.TextColor3 = FILL
			button.TextXAlignment = Enum.TextXAlignment.Left
			button.Text = `  {kit.name} ({kit.class})`
			button.Parent = gui
			button.Activated:Connect(function()
				if remote then
					remote:FireServer(kitId)
				end
			end)
			buttons[kitId] = button
		end
		local function showKit()
			local worn = player:GetAttribute("HT_Kit")
			for kitId, button in buttons do
				local kit = book.Kits[kitId]
				button.TextColor3 = if kitId == worn then FILL_FULL else FILL
				button.Text = `{if kitId == worn then "> " else "  "}{kit.name} ({kit.class})`
			end
		end
		player:GetAttributeChangedSignal("HT_Kit"):Connect(showKit)
		showKit()
	end
end

return ReworkPlaceholderController
