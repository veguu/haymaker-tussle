--!strict
-- AfkPlaceholderController - a TEMPORARY AFK button, until the new HUD has its own (owner, 2026-12-05: "i cant go
-- afk anymore"). The old UI, with its AFK tile on the lobby's right edge, was removed on 2026-12-04 so the HUD can be
-- rebuilt from the mock; the server side (RoundService's AfkToggle) was kept. Nothing in the client called it.
--
-- One ScreenGui of its own, "HT_AfkPlaceholder", and one button on the right edge. It touches nothing else. Press it
-- to sit out the next rounds; press again to come back. It reads the player's HT_AFK attribute, so it always shows
-- what the server holds, and it hides during a round because the server refuses the switch there.
-- Delete this file when the new HUD has an AFK control.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Net = require(ReplicatedStorage.Shared.Net)

local AFK = "HT_AFK"
local IN_ROUND = "HT_InRound"
local WIDTH = 104
local HEIGHT = 48 -- a thumb can hit it
local BACK = Color3.fromRGB(20, 20, 24)
local TEXT = Color3.fromRGB(245, 245, 245)
local ON = Color3.fromRGB(255, 208, 64)
local ON_TEXT = Color3.fromRGB(20, 20, 24)

local AfkPlaceholderController = Knit.CreateController({
	Name = "AfkPlaceholderController",
})

function AfkPlaceholderController:KnitStart()
	if not (GameConfig :: any).Round.AfkEnabled then
		return
	end
	local player = Players.LocalPlayer
	local toggle = Net.client("AfkToggle")
	if not toggle then
		return -- no remote arrived: a button that could only error is worse than no button
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "HT_AfkPlaceholder"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 5

	local button = Instance.new("TextButton")
	button.Name = "Afk"
	button.AnchorPoint = Vector2.new(1, 0.5)
	button.Position = UDim2.new(1, -12, 0.62, 0)
	button.Size = UDim2.fromOffset(WIDTH, HEIGHT)
	button.AutoButtonColor = true
	button.BorderSizePixel = 0
	button.Font = Enum.Font.GothamBold
	button.TextSize = 18
	button.Parent = gui

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = button

	local function redraw()
		local on = player:GetAttribute(AFK) == true
		button.Text = if on then "AFK ON" else "AFK"
		button.BackgroundColor3 = if on then ON else BACK
		button.BackgroundTransparency = if on then 0 else 0.15
		button.TextColor3 = if on then ON_TEXT else TEXT
		gui.Enabled = player:GetAttribute(IN_ROUND) ~= true
	end
	player:GetAttributeChangedSignal(AFK):Connect(redraw)
	player:GetAttributeChangedSignal(IN_ROUND):Connect(redraw)
	button.Activated:Connect(function()
		toggle:FireServer() -- no arguments, ever: the server flips it and limits how often
	end)
	redraw()
	gui.Parent = player:WaitForChild("PlayerGui")
end

return AfkPlaceholderController
