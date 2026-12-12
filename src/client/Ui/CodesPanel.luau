--!strict
-- CodesPanel - type a code, press REDEEM (design/ui-style-plan-round2.md section 6). It only sends the typed string
-- (CodeRedeem) and shows the server's answer line (CodeResult): gold when it paid, red when not. Every rule (case,
-- once only, expiry, how often) is the server's (CodesService, Core/Codes).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Candy = require(script.Parent.Candy)
local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local Icons = require(script.Parent.Icons)
local Look = require(script.Parent.InterimHud)

local CodesPanel = {}

local SPEC = {
	Width = 460,
	Box = 56,
	Redeem = Vector2.new(140, 56),
	Answer = 30,
	Between = 12,
	Words = 22,
}

export type CodesUi = {
	panel: Look.Panel,
	clear: () -> (), -- empty the box and the answer (on open)
}

function CodesPanel.build(parent: Instance, spec: any): CodesUi
	local pad = spec.Panel.Pad
	local top = Look.top()
	local body = SPEC.Box + SPEC.Between + SPEC.Answer
	local panel =
		Look.panel(parent, "Codes", "CODES", SPEC.Width, body, "codes", Icons.id("strip_codes"))
	local redeemRemote = Net.client("CodeRedeem")
	local resultRemote = Net.client("CodeResult")

	-- the box: a block of the panel's pink holding a white-on-ink text box
	local block = Candy.block(panel.gui, "Entry", panel.tones)
	block.Position = UDim2.fromOffset(pad - 8, top)
	block.Size = UDim2.new(1, -(pad - 8) * 2 - SPEC.Redeem.X - SPEC.Between, 0, SPEC.Box)
	local box = Instance.new("TextBox")
	box.Name = "Box"
	box.BackgroundTransparency = 1
	box.Position = UDim2.fromOffset(14, 0)
	box.Size = UDim2.new(1, -28, 1, 0)
	box.ClearTextOnFocus = false
	box.PlaceholderText = "Type a code"
	box.PlaceholderColor3 = Color3.fromHex(CandyLook.Panels.codes.lit)
	box.Text = ""
	box.TextColor3 = Color3.fromHex(CandyLook.Word)
	box.FontFace = Font.new(Candy.DisplayFamily, Enum.FontWeight.Bold)
	box.TextSize = SPEC.Words
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.ZIndex = 4
	box.Parent = block
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	stroke.Color = Color3.fromHex(CandyLook.Ink)
	stroke.Thickness = 2.5
	stroke.Parent = box

	local redeem = Candy.slab(panel.gui, "Redeem", SPEC.Redeem, "go", true)
	redeem.gui.AnchorPoint = Vector2.new(1, 0)
	redeem.gui.Position = UDim2.new(1, -(pad - 8), 0, top)
	local redeemWord = Candy.words(redeem.face, "Word", 22)
	redeemWord.Text = "REDEEM"
	redeemWord.Size = UDim2.fromScale(1, 1)
	redeemWord.ZIndex = 5

	local answer = Candy.words(panel.gui, "Answer", SPEC.Words)
	answer.Position = UDim2.fromOffset(pad, top + SPEC.Box + SPEC.Between)
	answer.Size = UDim2.new(1, -pad * 2, 0, SPEC.Answer)
	answer.Text = ""
	answer.ZIndex = 4

	local busy = false
	local function send()
		if busy or not redeemRemote or box.Text == "" then
			return
		end
		busy = true
		answer.Text = "..."
		answer.TextColor3 = Color3.fromHex(CandyLook.Word)
		redeemRemote:FireServer(string.sub(box.Text, 1, 80))
		task.delay(3, function()
			busy = false -- the answer never came: let them try again
		end)
	end
	redeem.gui.Activated:Connect(send)
	box.FocusLost:Connect(function(enter: boolean)
		if enter then
			send()
		end
	end)
	if resultRemote then
		resultRemote.OnClientEvent:Connect(function(words: any, paid: any)
			busy = false
			answer.Text = if typeof(words) == "string" then words else ""
			answer.TextColor3 = Color3.fromHex(
				if paid == true then CandyLook.Jobs.money.base else CandyLook.Jobs.no.base
			)
			if paid == true then
				box.Text = ""
				local pop = answer:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
				pop.Parent = answer
				Candy.pop(pop :: UIScale, 1)
			end
		end)
	end

	return {
		panel = panel,
		clear = function()
			box.Text = ""
			answer.Text = ""
		end,
	}
end

return CodesPanel
