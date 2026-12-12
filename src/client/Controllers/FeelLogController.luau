--!strict
-- FeelLogController - this player's half of the feel recorder (design/combat-feel-plan.md. Rules: Core/FeelLog).
--
-- For someone who has the admin panel it keeps the last few seconds of the fight in memory: every physics step (where
-- the body is, how it moves, how far its pose changed, where the other fighter is) and everything that happened (a
-- key, what the game made of it or why it refused, a clip starting, a message from the server). The other scripts
-- tell it through shared/FeelTap; it also watches the keys, the body's state flags and its animations itself.
--
-- A tap of X ("that felt bad") or C ("that felt good") keeps the moments round the tap as a numbered mark, asks the
-- server for its side of the same moments, and shows "marked 3". In Studio each finished mark is printed to the
-- Output, which Studio keeps in a log file on disk, so marks outlive pressing Stop (`lune run feel_pull` collects
-- them). They can also be read out of the running game through ReplicatedStorage.HT_FeelExport (a BindableFunction).
--
-- It only listens. Nothing here changes a rule, a number or what anyone sees, apart from the small "marked" label.

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local FeelLogConfig = require(ReplicatedStorage.Shared.Config.FeelLog)
local FeelLog = require(ReplicatedStorage.Shared.Core.FeelLog)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Net = require(ReplicatedStorage.Shared.Net)

local cfg: any = FeelLogConfig

local ADMIN = "HT_Admin"
local COMBATANT_TAG = "HT_Combatant"
local EXPORT_NAME = "HT_FeelExport"
local OTHER_EVERY = 0.25 -- seconds between looks for who the other fighter is
local FLAGS_PER_SECOND = 30 -- the most state-flag changes written down per body each second
-- The body parts whose turning against the root is the "pose" number, in Core/FeelLog.FRAME's order.
local PARTS = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

type Mark = {
	id: number,
	kind: string, -- "bad" or "good"
	t: number, -- when it was tapped, on the shared clock
	client: { FeelLog.Entry }?, -- nil until the moments after the tap have passed
	server: { FeelLog.Entry }?, -- nil until the server has answered
	stats: any,
	parts: { string }?, -- its text, cut up, once it has been asked for
	printed: boolean?,
}

local FeelLogController = Knit.CreateController({
	Name = "FeelLogController",
})

local player = Players.LocalPlayer
local log = FeelLog.new(cfg.KeepSeconds, cfg.MaxEntries)
local marks: { Mark } = {}
local wanted = RunService:IsStudio() and cfg.StudioAuto == true -- the switch; it also needs the panel
local running = false
local lastMarkAt: number? = nil
local lastLine = "no marks yet"
local markRemote: RemoteEvent? = nil
local label: TextLabel? = nil
local labelUntil = 0
-- Which play session these marks are from, so marks of different sessions in one log file stay apart.
local SESSION = string.format("%d-%04d", os.time(), math.random(0, 9999))

local function r(value: number, places: number): number
	return FeelLog.round(value, places)
end

local function remember(kind: string, data: any)
	FeelLog.push(log, workspace:GetServerTimeNow(), kind, data)
end

local function allowed(): boolean
	return player:GetAttribute(ADMIN) == true
end

--- Is it recording right now?
function FeelLogController:IsOn(): boolean
	return running
end

--- How many marks this session, and a line about the last one.
function FeelLogController:Status(): (number, string)
	return #marks, lastLine
end

-- The toast shares one slot with the Studio move readout (MovementController's HT_MoveReadout): directly above the
-- developer readouts over the speed bar, since the round HUD's fighters' row owns the top centre
-- (design/hud-area1-plan.md section 7). While the toast shows, the readout steps aside.
local function readoutShown(on: boolean)
	local gui = player:FindFirstChild("PlayerGui")
	local readout = gui and gui:FindFirstChild("HT_MoveReadout")
	if readout and readout:IsA("ScreenGui") then
		readout.Enabled = on
	end
end

local function hideToast()
	if label then
		label.Visible = false
	end
	readoutShown(true)
end

local function toast(words: string)
	local shown = label
	if not shown then
		local gui = Instance.new("ScreenGui")
		gui.Name = "HT_FeelMark"
		gui.ResetOnSpawn = false
		gui.DisplayOrder = 50
		gui.Parent = player:WaitForChild("PlayerGui")
		local made = Instance.new("TextLabel")
		made.AnchorPoint = Vector2.new(0.5, 1)
		made.Position = UDim2.new(0.5, 0, 0.92, -66)
		made.Size = UDim2.fromOffset(220, 30)
		made.BackgroundColor3 = Color3.new(0, 0, 0)
		made.BackgroundTransparency = 0.35
		made.TextColor3 = Color3.new(1, 1, 1)
		made.Font = Enum.Font.GothamBold
		made.TextSize = 18
		made.Visible = false
		made.Parent = gui
		label = made
		shown = made
	end
	shown.Text = words
	shown.Visible = true
	readoutShown(false)
	labelUntil = os.clock() + cfg.ToastSeconds
end

-- A mark as one text: its entries from both sides in time order, and what the frame numbers are.
local function textOf(mark: Mark): string
	local entries = FeelLog.merge(mark.client or {}, mark.server or {})
	local ok, text = pcall(function()
		return HttpService:JSONEncode({
			id = mark.id,
			kind = mark.kind,
			t = mark.t,
			stats = mark.stats,
			frame = FeelLog.FRAME,
			hasServer = mark.server ~= nil,
			entries = entries,
		})
	end)
	return if ok then text else `\{"id":{mark.id},"error":"could not be written as text"\}`
end

local function partsOf(mark: Mark, size: number): { string }
	return FeelLog.chunks(textOf(mark), size)
end

-- One mark to the Output, in pieces: `[MarkData] <session> <mark> <piece>/<pieces> <text>`.
local function printMark(mark: Mark)
	local parts = partsOf(mark, cfg.PrintChars)
	mark.printed = true
	for index, part in parts do
		print(`[MarkData] {SESSION} {mark.id} {index}/{#parts} {part}`)
		if index % 8 == 0 then
			task.wait() -- a few lines a frame: printing a whole mark at once would stall the fight
		end
	end
end

--- Keep the moments round now as a mark. `kind` is "bad" or "good".
function FeelLogController:Mark(kind: string)
	if not running then
		return
	end
	local ok, why = FeelLog.canMark(cfg, #marks, lastMarkAt, os.clock())
	if not ok then
		if why == "full" then
			toast("marks are full")
		end
		return
	end
	lastMarkAt = os.clock()
	local at = workspace:GetServerTimeNow()
	local mark: Mark = { id = #marks + 1, kind = kind, t = at }
	marks[mark.id] = mark
	remember("mark", { id = mark.id, kind = kind })
	lastLine = `last: {mark.id} ({kind})`
	toast(`marked {mark.id}`)
	print(`[Mark] {mark.id} {kind} (session {SESSION})`)
	if markRemote then
		markRemote:FireServer(mark.id)
	end
	task.delay(cfg.AfterSeconds + 0.05, function()
		local from, to = FeelLog.window(cfg, at)
		mark.client = FeelLog.slice(log, from, to)
		mark.stats = FeelLog.frameStats(cfg, mark.client :: { FeelLog.Entry })
	end)
	-- Printed once the server's side is in, or without it if that never comes.
	if RunService:IsStudio() and cfg.StudioPrint == true then
		task.delay(cfg.ServerWaitSeconds, function()
			if marks[mark.id] == mark and not mark.printed then
				printMark(mark)
			end
		end)
	end
end

--- Throw every mark away.
function FeelLogController:Clear()
	table.clear(marks)
	lastMarkAt = nil
	lastLine = "no marks yet"
end

--- Print every mark to the Output again (each is printed by itself in Studio as it is made).
function FeelLogController:Print()
	for _, mark in marks do
		printMark(mark)
		task.wait() -- not all in one frame
	end
	print(`[Mark] printed {#marks} mark(s) of session {SESSION}`)
end

-- What the Studio tools ask for: "count"; "mark", its number -> how many pieces; "chunk", its number, which piece;
-- "tap", "bad" or "good" -> make a mark now, as the key would (a scripted test run marks its own end with this).
local function export(what: any, id: any, index: any): any
	if what == "count" then
		return #marks
	elseif what == "tap" then
		FeelLogController:Mark(if id == "good" then "good" else "bad")
		return #marks
	elseif what == "session" then
		return SESSION
	end
	local mark = if type(id) == "number" then marks[id] else nil
	if not mark then
		return nil
	end
	if what == "mark" then
		mark.parts = partsOf(mark, cfg.ChunkChars)
		return #(mark.parts :: { string })
	elseif what == "chunk" then
		return if mark.parts and type(index) == "number" then mark.parts[index] else nil
	end
	return nil
end

function FeelLogController:KnitStart()
	local movement = Knit.GetController("MovementController")
	local lockOn = Knit.GetController("LockOnController")
	markRemote = Net.client("FeelMark")
	local markData = Net.client("FeelMarkData")

	if markData then
		markData.OnClientEvent:Connect(function(id: any, entries: any)
			local mark = if type(id) == "number" then marks[id] else nil
			if mark and type(entries) == "table" then
				mark.server = entries
				mark.parts = nil
			end
		end)
	end

	local exporter = Instance.new("BindableFunction")
	exporter.Name = EXPORT_NAME
	exporter.OnInvoke = export
	exporter.Parent = ReplicatedStorage

	-- THE KEYS, as they physically went down and up, whatever the game made of them.
	local function keyName(input: InputObject): string?
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			return "M1"
		elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
			return "M2"
		elseif input.KeyCode ~= Enum.KeyCode.None then
			return input.KeyCode.Name
		end
		return nil
	end
	local function keyCode(name: string): Enum.KeyCode?
		local found, code = pcall(function()
			return (Enum.KeyCode :: any)[name]
		end)
		return if found then code else nil
	end
	local badKey, goodKey = keyCode(cfg.BadKey), keyCode(cfg.GoodKey)
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if not running then
			return
		end
		local typing = UserInputService:GetFocusedTextBox() ~= nil
		if not processed and not typing and input.KeyCode ~= Enum.KeyCode.None then
			if input.KeyCode == badKey then
				self:Mark("bad")
				return
			elseif input.KeyCode == goodKey then
				self:Mark("good")
				return
			end
		end
		local name = keyName(input)
		if name then
			remember("key", { key = name, down = true, ui = processed or nil })
		end
	end)
	UserInputService.InputEnded:Connect(function(input: InputObject)
		local name = if running then keyName(input) else nil
		if name and input.KeyCode ~= badKey and input.KeyCode ~= goodKey then
			remember("key", { key = name, down = false })
		end
	end)
	-- A window that lost the keyboard drops every held key: a run with this in it proves nothing.
	UserInputService.WindowFocusReleased:Connect(function()
		if running then
			remember("focus", { on = false })
		end
	end)
	UserInputService.WindowFocused:Connect(function()
		if running then
			remember("focus", { on = true })
		end
	end)

	-- A BODY'S STATE FLAGS (the HT_ attributes the services set) and the clips it plays.
	local function watch(model: Model, who: string): { RBXScriptConnection }
		local made: { RBXScriptConnection } = {}
		local windowAt, inWindow = 0, 0
		table.insert(
			made,
			model.AttributeChanged:Connect(function(name: string)
				if not running or string.sub(name, 1, 3) ~= "HT_" then
					return
				end
				local now = os.clock()
				if now - windowAt >= 1 then
					windowAt, inWindow = now, 0
				end
				inWindow += 1
				if inWindow > FLAGS_PER_SECOND then
					return
				end
				local value = model:GetAttribute(name)
				remember("flag", {
					who = who,
					flag = name,
					v = if value == nil
						then nil
						elseif type(value) == "number" then r(value, 3)
						else tostring(value),
				})
			end)
		)
		local humanoid = model:FindFirstChildOfClass("Humanoid")
		local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
		if humanoid and who == "me" then
			table.insert(
				made,
				humanoid.StateChanged:Connect(
					function(old: Enum.HumanoidStateType, new: Enum.HumanoidStateType)
						if running then
							remember("body", { from = old.Name, to = new.Name })
						end
					end
				)
			)
		end
		if animator then
			table.insert(
				made,
				animator.AnimationPlayed:Connect(function(track: AnimationTrack)
					if not running then
						return
					end
					local animation = track.Animation
					local name = if animation then animation.Name else track.Name
					remember("clip", {
						who = who,
						clip = name,
						len = r(track.Length, 3),
						speed = r(track.Speed, 2),
						pri = track.Priority.Name,
					})
					if who == "me" then
						track.Stopped:Once(function()
							if running then
								remember("clipEnd", { clip = name, at = r(track.TimePosition, 3) })
							end
						end)
					end
				end)
			)
		end
		return made
	end
	local function unwatch(made: { RBXScriptConnection })
		for _, connection in made do
			connection:Disconnect()
		end
		table.clear(made)
	end

	local mine: { RBXScriptConnection } = {}
	local theirs: { RBXScriptConnection } = {}
	local watched: Model? = nil -- my own body, as last wired
	local other: Model? = nil
	local otherAt = 0
	local lastPose: { [number]: CFrame } = {}

	-- Who the other fighter is: the lock-on target, or else the nearest fighter close by.
	local function findOther(root: BasePart): Model?
		local locked = lockOn:GetTarget()
		if locked and locked.Parent then
			return locked
		end
		local best: Model? = nil
		local bestGap = cfg.NearStuds
		for _, tagged in CollectionService:GetTagged(COMBATANT_TAG) do
			if tagged ~= player.Character and tagged:IsA("Model") then
				local theirRoot = tagged:FindFirstChild("HumanoidRootPart")
				if theirRoot and theirRoot:IsA("BasePart") then
					local gap = (theirRoot.Position - root.Position).Magnitude
					if gap < bestGap then
						best, bestGap = tagged, gap
					end
				end
			end
		end
		return best
	end

	-- How long the latest drawn frame took. Physics keeps its own pace when the screen is drawn slowly (a Studio
	-- window that is not in front draws at a quarter of its rate), and movement is stepped as the screen is drawn.
	local lastDraw = 0
	RunService.RenderStepped:Connect(function(dt: number)
		lastDraw = dt
	end)
	local stepping: RBXScriptConnection? = nil

	-- ONE PHYSICS STEP, after the bodies have moved.
	local function frame(dt: number)
		if label and label.Visible and os.clock() >= labelUntil then
			hideToast()
		end
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not character or not root or not root:IsA("BasePart") or not humanoid then
			return
		end
		if character ~= watched then
			unwatch(mine)
			mine = watch(character, "me")
			watched = character
			table.clear(lastPose)
			remember("spawn", {})
		end
		local now = os.clock()
		if now - otherAt >= OTHER_EVERY or (other and other.Parent == nil) then
			otherAt = now
			local found = findOther(root)
			if found ~= other then
				unwatch(theirs)
				other = found
				if found then
					theirs = watch(found, "other")
				end
				remember("other", { name = if found then found.Name else nil })
			end
		end

		local most, which = 0, 0
		for index, name in PARTS do
			local part = character:FindFirstChild(name)
			if part and part:IsA("BasePart") then
				local pose = root.CFrame:ToObjectSpace(part.CFrame)
				local before = lastPose[index]
				if before then
					local _, angle = before:ToObjectSpace(pose):ToAxisAngle()
					local degrees = math.deg(angle)
					if degrees > 180 then
						degrees = 360 - degrees
					end
					if degrees > most then
						most, which = degrees, index
					end
				end
				lastPose[index] = pose
			end
		end

		local at, speed = root.Position, root.AssemblyLinearVelocity
		local look = root.CFrame.LookVector
		local floor = humanoid.FloorMaterial ~= Enum.Material.Air
		local mode = (movement.Hud :: any).mode or (if floor then "run" else "air")
		local otherRoot = other and other:FindFirstChild("HumanoidRootPart")
		local oAt, oSpeed = Vector3.zero, Vector3.zero
		if otherRoot and otherRoot:IsA("BasePart") then
			oAt, oSpeed = otherRoot.Position, otherRoot.AssemblyLinearVelocity
		end
		-- (the same order as Core/FeelLog.FRAME)
		remember("f", {
			r(dt, 4),
			r(at.X, 2),
			r(at.Y, 2),
			r(at.Z, 2),
			r(speed.X, 1),
			r(speed.Y, 1),
			r(speed.Z, 1),
			r(math.deg(math.atan2(-look.X, -look.Z)), 1),
			if floor then 1 else 0,
			mode,
			r(most, 1),
			which,
			r(oAt.X, 2),
			r(oAt.Y, 2),
			r(oAt.Z, 2),
			r(oSpeed.X, 1),
			r(oSpeed.Y, 1),
			r(oSpeed.Z, 1),
			r(lastDraw, 4),
		})
	end

	local function apply()
		local should = wanted and allowed()
		if should == running then
			return
		end
		running = should
		if should then
			FeelLog.clear(log)
			FeelTap.listen(remember)
			stepping = RunService.Heartbeat:Connect(frame)
		else
			if stepping then
				stepping:Disconnect()
				stepping = nil
			end
			FeelTap.listen(nil)
			unwatch(mine)
			unwatch(theirs)
			watched, other = nil, nil
			hideToast()
		end
	end
	--- Switch the recorder on or off (it still needs the admin panel).
	self._setOn = function(on: boolean)
		wanted = on
		apply()
	end
	player:GetAttributeChangedSignal(ADMIN):Connect(apply)
	apply()
end

--- Switch the recorder on or off. Without the admin panel it stays off.
function FeelLogController:SetOn(on: boolean)
	if self._setOn then
		self._setOn(on)
	end
end

--- Has it been switched on (whether or not this player may use it)?
function FeelLogController:Wanted(): boolean
	return wanted
end

return FeelLogController
