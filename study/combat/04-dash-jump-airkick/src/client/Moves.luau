--!strict
-- Moves - piece 4's Q dash and Space arc jump on the client: input, the predicted move (Drive does the physics at
-- once), the request to the server, and the HUD cue. The server checks both cooldowns on its own clock.
--
-- The not-ready cue (User rule: "a clear cue when Q is pressed but not ready"): the Q bar under the speed readout
-- flashes red and shakes, and "Q NOT READY 2.4 s" flashes in the middle of the screen.

local ContextActionService = game:GetService("ContextActionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Study")
local Config = require(Shared:WaitForChild("Config"))
local Dash = require(Shared:WaitForChild("Dash"))

local Moves = {}

export type Deps = {
	drive: () -> any,
	gui: ScreenGui,
	flash: (string, Color3) -> (),
	report: (string) -> (),
	dashed: () -> (),
	squat: () -> (), -- piece 4: the crouch before a jump started (play the crouch clip)
}

local net = ReplicatedStorage:WaitForChild("StudyNet")
local DashRequest = net:WaitForChild("DashRequest") :: RemoteEvent
local JumpRequest = net:WaitForChild("JumpRequest") :: RemoteEvent
local MoveReply = net:WaitForChild("MoveReply") :: RemoteEvent

local function keyList(names: { string }): { Enum.KeyCode }
	local out = {}
	for _, name in names do
		local ok, key = pcall(function()
			return (Enum.KeyCode :: any)[name]
		end)
		if ok and key then
			table.insert(out, key)
		end
	end
	return out
end

-- A bar per move under the speed readout: fills as the cooldown runs out.
local function makeBar(gui: ScreenGui, label: string, x: number): (Frame, Frame, TextLabel)
	local back = Instance.new("Frame")
	back.AnchorPoint = Vector2.new(0.5, 1)
	back.Position = UDim2.new(0.5, x, 1, -90)
	back.Size = UDim2.fromOffset(120, 16)
	back.BackgroundColor3 = Color3.fromRGB(25, 25, 30)
	back.BackgroundTransparency = 0.3
	back.BorderSizePixel = 0
	back.Parent = gui
	local fill = Instance.new("Frame")
	fill.Size = UDim2.fromScale(1, 1)
	fill.BackgroundColor3 = Color3.fromRGB(120, 220, 255)
	fill.BorderSizePixel = 0
	fill.Parent = back
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(1, 1)
	text.Font = Enum.Font.GothamBold
	text.TextSize = 13
	text.TextColor3 = Color3.fromRGB(255, 255, 255)
	text.TextStrokeTransparency = 0.4
	text.Text = label
	text.ZIndex = 2
	text.Parent = back
	return back, fill, text
end

function Moves.start(deps: Deps)
	local dashBack, dashFill, dashText = makeBar(deps.gui, "Q dash", -70)
	local _, jumpFill, jumpText = makeBar(deps.gui, "Space jump", 70)
	local shakeUntil = 0
	local seq = 0

	local function notReady(left: number)
		shakeUntil = os.clock() + 0.35
		deps.flash(string.format("Q NOT READY  %.1f s", left), Color3.fromRGB(255, 120, 80))
	end

	local function onDash()
		local d = deps.drive()
		if not d then
			return
		end
		local speed = d.state.speed
		local r = d:tapDash()
		if r == "cooldown" then
			notReady(Dash.remaining(d.dash, os.clock()))
			deps.report(
				string.format(
					"dash refused locally: cooldown, %.2f s left",
					Dash.remaining(d.dash, os.clock())
				)
			)
			return
		elseif r == "blocked" then
			deps.flash(
				"NO DASH (" .. (if d.jump.airborne then "in the air" else "knocked") .. ")",
				Color3.fromRGB(200, 200, 200)
			)
			return
		end
		deps.dashed()
		seq += 1
		DashRequest:FireServer(seq)
		deps.report(
			string.format(
				"dash: running %.1f studs/s, burst +%.1f for %.2f s",
				speed,
				d.dash.strength,
				Config.Dash.HoldSeconds
			)
		)
	end

	local function onJump()
		local d = deps.drive()
		if not d then
			return
		end
		local speed = d.state.speed
		-- The server hears of the jump at TAKE-OFF (the end of the crouch), so its jump record starts when the body leaves
		-- the ground.
		d.onTakeoff = function(result: string)
			if result == "started" then
				seq += 1
				JumpRequest:FireServer(seq)
				deps.report(string.format("jump: took off at %.1f studs/s", d.state.speed))
			end
		end
		local r = d:tapJump()
		if r == "cooldown" then
			deps.flash(
				string.format("JUMP NOT READY  %.1f s", math.max(d.jump.readyAt - os.clock(), 0)),
				Color3.fromRGB(255, 200, 80)
			)
			return
		elseif r == "squat" then
			deps.squat()
			deps.report(string.format("jump: crouching at %.1f studs/s", speed))
		end
	end

	ContextActionService:BindAction("StudyDash", function(_, state)
		if state == Enum.UserInputState.Begin then
			onDash()
		end
		return Enum.ContextActionResult.Sink
	end, false, table.unpack(keyList(Config.Dash.Keys)))
	ContextActionService:BindAction("StudyJump", function(_, state)
		if state == Enum.UserInputState.Begin then
			onJump()
		end
		return Enum.ContextActionResult.Sink
	end, false, table.unpack(keyList(Config.Jump.Keys)))

	MoveReply.OnClientEvent:Connect(function(what: string, _seq: number, ok: boolean, why: string?)
		if not ok then
			deps.flash(string.upper(what) .. " REFUSED BY SERVER", Color3.fromRGB(255, 60, 60))
			deps.report(string.format("%s refused by the server: %s", what, why or "?"))
		end
	end)

	RunService.RenderStepped:Connect(function()
		local d = deps.drive()
		if not d then
			return
		end
		local t = os.clock()
		local left = Dash.remaining(d.dash, t)
		local cd = math.max(Config.Dash.Cooldown, 1e-3)
		dashFill.Size = UDim2.fromScale(1 - left / cd, 1)
		local shaking = t < shakeUntil
		dashFill.BackgroundColor3 = if shaking
			then Color3.fromRGB(255, 70, 60)
			elseif left > 0 then Color3.fromRGB(90, 110, 140)
			else Color3.fromRGB(120, 220, 255)
		dashBack.Position =
			UDim2.new(0.5, -70 + (if shaking then math.sin(t * 90) * 6 else 0), 1, -90)
		dashText.Text = if left > 0 then string.format("Q %.1f", left) else "Q dash"
		local jleft = math.max(d.jump.readyAt - t, 0)
		local jcd = math.max(Config.Jump.Cooldown, 1e-3)
		jumpFill.Size = UDim2.fromScale(if Config.Jump.Cooldown <= 0 then 1 else 1 - jleft / jcd, 1)
		jumpFill.BackgroundColor3 = if d.jump.airborne
			then Color3.fromRGB(255, 220, 120)
			elseif jleft > 0 then Color3.fromRGB(90, 110, 140)
			else Color3.fromRGB(120, 255, 170)
		jumpText.Text = if d.jump.airborne
			then "in the air"
			elseif jleft > 0 then string.format("Space %.1f", jleft)
			else "Space jump"
	end)
end

return Moves
