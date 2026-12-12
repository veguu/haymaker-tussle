--!strict
-- RoundHudController - HUD area 1, the round's information (design/hud-area1-plan.md, agreed 2026-12-11): the top
-- strip, the fighters' row, the knockout feed, the two sign slots (OUT card, PAUSED, ENDS IN; the knockout callout,
-- the last-player calls, the area signs, the AFK note), 3-2-1 and TUSSLE! for fighters, and the end of a round.
--
-- It reads only what the server publishes: HT_RoundState's attributes, its Fighters seats (RoundService header) and
-- the RingOut event, and the player's own attributes. Every rule is in Core/RoundHud (tested); this file draws. Plates
-- are Ui/Candy slabs that do not answer the pointer; words are Ui/SpriteText (Lilita One once the sheet is uploaded).
-- It is cosmetic: every draw is wrapped so a failure can never touch the round.
--
-- NOT YET: the leaned images, crown and silhouette show stand-ins until they are uploaded (LilitaSheet ids are empty);
-- the drifting band and the crossing shine on slabs; the opened-chat rule on touch; the sound beats (plan 6).

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")
local UserInputService = game:GetService("UserInputService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local LilitaSheet = require(ReplicatedStorage.Shared.Config.LilitaSheet)
local PlayerSettings = require(ReplicatedStorage.Shared.Core.PlayerSettings)
local RosterLogic = require(ReplicatedStorage.Shared.Core.RosterLogic)
local RoundHud = require(ReplicatedStorage.Shared.Core.RoundHud)

local Ui = script.Parent.Parent.Ui
local BotPortrait = require(Ui.BotPortrait)
local Candy = require(Ui.Candy)
local SpriteText = require(Ui.SpriteText)

local RoundHudController = Knit.CreateController({ Name = "RoundHudController" })

local player = Players.LocalPlayer
local INK = Color3.fromHex("#151826")
local RED = Color3.fromHex("#F0525A")
local GOLD = Color3.fromHex("#FFD23F")
local GREY = Color3.fromHex("#8A93A6")
local VERB =
	{ KO = Color3.new(1, 1, 1), FELL = Color3.fromHex("#ffb46e"), LEFT = Color3.fromHex("#9be8ee") }

local gui: ScreenGui
local root: Frame
local folder: Instance? = nil
local seats: { [number]: ObjectValue } = {}
local portraits: { [number]: ViewportFrame } = {} -- made once per bot per round, copied where shown
-- each seat's portrait attempt, retried once a second until its bot's body (head, torso, look) has arrived
local portraitTries: { [number]: () -> () } = {}
local store: Folder -- where the stored portraits wait, off screen

-- live state
local said: { [number]: boolean } = {}
local lastAlive = 0
local passing: { RoundHud.Sign } = {}
local callout: RoundHud.Callout? = nil
local calloutSeats: { number } = {}
local outCardUntil = 0
local outPlace = 0
local feed: { { text: string, a: string, verb: string, b: string?, at: number, until_: number } } =
	{}
local roundOverAt: number? = nil
local tussleAt: number? = nil
local lastBeat: number? = nil

local function now(): number
	return os.clock()
end

local function attr(name: string): any
	return if folder then folder:GetAttribute(name) else nil
end

local function settingOn(id: string): boolean
	local ok, off = pcall(PlayerSettings.decode, player:GetAttribute("HT_SettingsOff"))
	return not (ok and off and off[id])
end

local function mySeat(): number?
	for n, seat in seats do
		if seat:GetAttribute("UserId") == player.UserId and player.UserId ~= 0 then
			return n
		end
	end
	return nil
end

local function seatName(n: number?): string
	local seat = if n then seats[n] else nil
	return if seat then tostring(seat:GetAttribute("Name") or "") else ""
end

local function standingSeats(): { number }
	local list = {}
	for n, seat in seats do
		if seat:GetAttribute("Out") == false then
			table.insert(list, n)
		end
	end
	table.sort(list)
	return list
end

local function vibrate(ms: number, strength: number)
	if not settingOn("vibration") then
		return
	end
	pcall(function()
		local effect = Instance.new("HapticEffect")
		effect.Type = Enum.HapticEffectType.Custom
		effect:SetWaveformKeys({
			FloatCurveKey.new(0, strength, Enum.KeyInterpolationMode.Constant),
			FloatCurveKey.new(ms, 0, Enum.KeyInterpolationMode.Constant),
		})
		effect.Parent = workspace
		effect.Ended:Once(function()
			effect:Destroy()
		end)
		effect:Play()
	end)
end

-- ---------------------------------------------------------------- drawing helpers

local function frame(parent: Instance, name: string): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.BackgroundTransparency = 1
	f.BorderSizePixel = 0
	f.Parent = parent
	return f
end

--- A candy slab placed in pixels: centred at (cx, cy), w x h, its look scaled by `s` (units to pixels).
local function slabAt(
	parent: Instance,
	name: string,
	job: string,
	cx: number,
	cy: number,
	w: number,
	h: number,
	s: number
)
	local holder = frame(parent, name)
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromOffset(cx, cy)
	holder.Size = UDim2.fromOffset(w / s, h / s)
	local scale = Instance.new("UIScale")
	scale.Scale = s
	scale.Parent = holder
	local slab = Candy.slab(holder, "Slab", Vector2.new(w / s, h / s), job, false)
	return holder, slab
end

--- Words centred in `parent` (a slab's face, in units: `size` is already divided by the slab's scale).
local function centredWords(parent: Instance, text: string, size: number, colour: Color3?): Frame
	local words = SpriteText.new(parent, "Words")
	local w = words.set(text, size, colour)
	words.gui.AnchorPoint = Vector2.new(0.5, 0.5)
	words.gui.Position = UDim2.fromScale(0.5, 0.5)
	words.gui.Size = UDim2.fromOffset(w, size * 1.2)
	return words.gui
end

--- Words on the world (no plate), left edge at (x, cy).
local function wordsAt(
	parent: Instance,
	text: string,
	size: number,
	x: number,
	cy: number,
	colour: Color3?
): (Frame, number)
	local words = SpriteText.new(parent, "Words")
	local w = words.set(text, size, colour)
	words.gui.AnchorPoint = Vector2.new(0, 0.5)
	words.gui.Position = UDim2.fromOffset(x, cy)
	return words.gui, w
end

--- The red cross over an out fighter's picture: two bars with an ink edge.
local function cross(parent: GuiObject, size: number)
	for i, angle in { 45, -45 } do
		local bar = frame(parent, "Cross" .. i)
		bar.BackgroundTransparency = 0
		bar.BackgroundColor3 = RED
		bar.AnchorPoint = Vector2.new(0.5, 0.5)
		bar.Position = UDim2.fromScale(0.5, 0.5)
		bar.Size = UDim2.fromOffset(size * 1.05, math.max(3, size * 0.1))
		bar.Rotation = angle
		bar.ZIndex = 6
		local edge = Instance.new("UIStroke")
		edge.Color = INK
		edge.Thickness = 2
		edge.Parent = bar
	end
end

--- A fighter's picture: a player's head shot, a bot's stored portrait, or the grey stand-in.
local function picture(parent: Instance, n: number, size: number, you: boolean, out: boolean): Frame
	local box = frame(parent, "Head" .. n)
	box.Size = UDim2.fromOffset(size, size)
	box.BackgroundTransparency = 0
	box.BackgroundColor3 = Color3.fromHex("#2A3150")
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.3, 0)
	corner.Parent = box
	local edge = Instance.new("UIStroke")
	edge.Thickness = if you then 3 else 2.5
	edge.Color = if you then Color3.new(1, 1, 1) else INK
	edge.Parent = box
	local seat = seats[n]
	local uid = if seat then seat:GetAttribute("UserId") else 0
	local inner = frame(box, "Pic")
	inner.AnchorPoint = Vector2.new(0.5, 0.5)
	inner.Position = UDim2.fromScale(0.5, 0.5)
	inner.Size = UDim2.fromScale(0.84, 0.84)
	inner.ClipsDescendants = true
	if typeof(uid) == "number" and uid > 0 then
		local img = Instance.new("ImageLabel")
		img.BackgroundTransparency = 1
		img.Size = UDim2.fromScale(1, 1)
		img.Image = `rbxthumb://type=AvatarHeadShot&id={uid}&w=150&h=150`
		img.ImageRectOffset = Vector2.new(14, 6)
		img.ImageRectSize = Vector2.new(122, 122)
		img.ImageColor3 = if out then Color3.fromRGB(130, 130, 130) else Color3.new(1, 1, 1)
		img.Parent = inner
	elseif portraits[n] then
		local copy = portraits[n]:Clone()
		-- a clone's CurrentCamera comes back nil (checked in Studio 2026-12-11): point it at its own camera again
		copy.CurrentCamera = copy:FindFirstChildOfClass("Camera")
		copy.Size = UDim2.fromScale(1, 1)
		copy.ImageColor3 = if out then Color3.fromRGB(130, 130, 130) else Color3.new(1, 1, 1)
		copy.Parent = inner
	elseif LilitaSheet.BotSilhouette ~= "" then
		local img = Instance.new("ImageLabel")
		img.BackgroundTransparency = 1
		img.Size = UDim2.fromScale(1, 1)
		img.Image = LilitaSheet.BotSilhouette
		img.Parent = inner
	else
		local head = frame(inner, "Stand-in")
		head.BackgroundTransparency = 0
		head.BackgroundColor3 = GREY
		head.AnchorPoint = Vector2.new(0.5, 0)
		head.Position = UDim2.fromScale(0.5, 0.18)
		head.Size = UDim2.fromScale(0.46, 0.46)
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = head
	end
	if out then
		cross(box, size)
	end
	return box
end

local function crownAt(parent: Instance, cx: number, bottom: number, size: number)
	if LilitaSheet.Crown ~= "" then
		local img = Instance.new("ImageLabel")
		img.Name = "Crown"
		img.BackgroundTransparency = 1
		img.Image = LilitaSheet.Crown
		img.AnchorPoint = Vector2.new(0.5, 1)
		img.Position = UDim2.fromOffset(cx, bottom)
		img.Size = UDim2.fromOffset(size, size)
		img.Parent = parent
		return
	end
	local c = frame(parent, "Crown")
	c.BackgroundTransparency = 0
	c.BackgroundColor3 = GOLD
	c.AnchorPoint = Vector2.new(0.5, 1)
	c.Position = UDim2.fromOffset(cx, bottom)
	c.Size = UDim2.fromOffset(size, size * 0.45)
	local edge = Instance.new("UIStroke")
	edge.Color = INK
	edge.Thickness = 2
	edge.Parent = c
end

-- ---------------------------------------------------------------- the layout, redrawn from the state

local layer: Frame

local function draw()
	if layer then
		layer:Destroy()
	end
	layer = frame(root, "Area1")
	layer.Size = UDim2.fromScale(1, 1)
	if not folder then
		return
	end
	local W, H = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
	if W < 10 then
		return
	end
	local inset = GuiService.TopbarInset
	local topbar = if inset.Height > 0 then inset.Height else RoundHud.TOPBAR
	local buttons = if inset.Min.X > 0 then inset.Min.X else 164
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local phone = RoundHud.isPhone(W, H, touch)
	local k = RoundHud.scale(W, H, phone)
	local s = if phone then k else 1.5 * k -- Candy units to pixels
	local floor = if phone then RoundHud.EM_FLOOR_PHONE else RoundHud.EM_FLOOR_WIDE
	local t = now()
	local phase = attr("Phase")
	local you = mySeat()
	local inRound = player:GetAttribute("HT_InRound") == true

	-- the top piece
	local top = topbar
	local alive = standingSeats()
	local n = #alive
	local cardNeed = 0
	for _, seat in alive do
		cardNeed = math.max(cardNeed, SpriteText.measure(seatName(seat), RoundHud.EM_FLOOR_WIDE))
	end
	local beat = if phase == "RoundOver" and roundOverAt
		then RoundHud.endBeat(t - roundOverAt, (attr("WinnerSeat") or 0) > 0)
		else nil
	local rowOn = settingOn("roster")
		and (phase == "Starting" or phase == "Fighting" or beat == "hold")
		and n > 0
	local row = if rowOn
		then RoundHud.row(n, W, k, buttons, 0, 0, phone, cardNeed, phase ~= "Starting", topbar)
		else nil
	local stripWords: string? = nil
	local stripJob = "fact"
	if phase == "Intermission" and attr("CountdownEnd") then
		local left =
			math.max(math.ceil((attr("CountdownEnd") :: number) - workspace:GetServerTimeNow()), 0)
		stripWords = string.format("NEXT ROUND %d:%02d", left // 60, left % 60)
	elseif phase == "Fighting" and (not row or row.mode == "count") then
		local total = attr("Total") or n
		stripWords = if n == 2
			then "FINAL TWO"
			elseif n <= 1 then "LAST ONE"
			else `{n} / {total} STANDING`
	elseif beat == "over" then
		stripWords, stripJob = "ROUND OVER", "plain"
	end
	if stripWords then
		local wide = string.find(stripWords, "STANDING") ~= nil
		local sw, sh, fs = 440, 60, 27
		if stripWords == "FINAL TWO" or stripWords == "LAST ONE" or stripWords == "ROUND OVER" then
			sw, sh, fs = 300, 56, 25
		elseif wide then
			sw, sh, fs = 420, 56, 25
		end
		if phone then
			sw, sh, fs = 246, 32, 15
		end
		local pw, ph = sw * k, sh * k
		local o = if phone then 3 * k else 4.5 * k
		local under = pw + 2 * o > RoundHud.bandRoom(W, 0, buttons)
		local cy = if under
			then topbar + 4 + o + ph / 2
			else math.max((if phone then 24 else 54) * k, ph / 2 + o + 2)
		local _, slab = slabAt(layer, "Strip", stripJob, W / 2, cy, pw, ph, s)
		centredWords(slab.face, stripWords, math.max(fs * 1.04 * k, floor) / s)
		top = cy + ph / 2 + o
	elseif row and row.mode ~= "none" and row.mode ~= "count" then
		local order = RoundHud.rowOrder(alive, you, nil, row.shown)
		local kills, since = {}, {}
		for _, seat in alive do
			kills[seat] = seats[seat]:GetAttribute("KOs") or 0
			since[seat] = seats[seat]:GetAttribute("KOSeq") or math.huge
		end
		local crowned = RosterLogic.leader(order, kills, since)
		local count = #order + (if row.more > 0 then 1 else 0)
		for i, seat in order do
			local cx = W / 2 + RosterLogic.slot(i, count, row.pitch)
			if row.mode == "cards" then
				local holder, slab = slabAt(
					layer,
					"Card" .. seat,
					"plain",
					cx,
					row.centreY,
					row.cardWidth,
					row.size,
					s
				)
				local head = picture(slab.face, seat, 0.72 * row.size / s, seat == you, false)
				head.AnchorPoint = Vector2.new(0, 0.5)
				head.Position = UDim2.fromOffset(9 * k / s, (row.size / s - 5) / 2)
				local nameEm = math.max(19.3 * k, floor)
				local room = row.cardWidth - (24 * k + 0.72 * row.size)
				local fitted, em =
					RoundHud.fitName(seatName(seat), room, nameEm, floor, SpriteText.measure)
				local x = (9 + 6) * k / s + 0.72 * row.size / s
				wordsAt(slab.face, fitted or "", em / s, x, (row.size / s - 5) * 0.34)
				wordsAt(
					slab.face,
					`{kills[seat]} KO`,
					math.max(15.5 * k, floor) / s,
					x,
					(row.size / s - 5) * 0.72
				)
				if seat == crowned and kills[seat] > 0 then
					crownAt(
						layer,
						cx + row.cardWidth / 2 - 16 * k,
						row.centreY - row.size / 2 + 4,
						22 * k
					)
				end
				holder.ZIndex = 2
			else
				local head = picture(layer, seat, row.size, seat == you, false)
				head.AnchorPoint = Vector2.new(0.5, 0.5)
				head.Position = UDim2.fromOffset(cx, row.centreY)
				if row.mode ~= "heads" or not phone then
					local tabSize = math.max(0.8 * row.size / 2, RoundHud.TAB_FLOOR)
					local tab = frame(head, "KOs")
					tab.BackgroundTransparency = 0
					tab.BackgroundColor3 = Color3.new(1, 1, 1)
					tab.AnchorPoint = Vector2.new(0.5, 0.5)
					tab.Position = UDim2.new(0.5, 0.36 * row.size, 0.5, 0.36 * row.size)
					tab.Size = UDim2.fromOffset(tabSize, tabSize)
					tab.ZIndex = 5
					local rc = Instance.new("UICorner")
					rc.CornerRadius = UDim.new(0.35, 0)
					rc.Parent = tab
					local label = Instance.new("TextLabel")
					label.BackgroundTransparency = 1
					label.Size = UDim2.fromScale(1, 1)
					label.FontFace = Font.new(Candy.DisplayFamily, Enum.FontWeight.Bold)
					label.TextColor3 = INK
					label.TextSize = 0.62 * tabSize
					label.Text = tostring(kills[seat])
					label.ZIndex = 6
					label.Parent = tab
				end
				if seat == crowned and kills[seat] > 0 then
					crownAt(layer, cx, row.centreY - row.size / 2 - 2, row.crown + row.size * 0.2)
				end
			end
		end
		if row.more > 0 then
			wordsAt(
				layer,
				`+{row.more}`,
				math.max(0.5 * row.size, floor),
				W / 2 + RosterLogic.slot(count, count, row.pitch) - row.size / 2,
				row.centreY
			)
		end
		top = row.bottom
	end
	top = math.max(top, topbar)

	-- the feed (right edge, under the top piece)
	if phase == "Starting" or phase == "Fighting" or phase == "RoundOver" then
		local em = math.max(19.8 * k, floor)
		local y = top + 8 * k
		local right = W - 28 * k
		local room = right - (W / 2 + math.max(0.3 * W / 2, 160 * k) + 16 * k)
		for i = #feed, math.max(1, #feed - RoundHud.FEED_MAX + 1), -1 do
			local line = feed[i]
			if t < line.until_ then
				local fitted = RoundHud.fitLine(
					line.a,
					line.verb,
					line.b,
					room,
					em,
					5 * k,
					floor,
					SpriteText.measure
				)
				if fitted then
					local x = right - fitted.width
					local _, w1 = wordsAt(layer, fitted.a, fitted.em, x, y + fitted.em / 2)
					local _, w2 = wordsAt(
						layer,
						fitted.verb,
						fitted.em,
						x + w1 + 5 * k,
						y + fitted.em / 2,
						VERB[fitted.verb]
					)
					if fitted.b then
						wordsAt(layer, fitted.b, fitted.em, x + w1 + w2 + 10 * k, y + fitted.em / 2)
					end
				end
				y += em + 10 * k
			end
		end
	end

	-- the signs: one state slot, one passing slot
	local states = {}
	if t < outCardUntil then
		table.insert(states, "out")
	end
	local paused = attr("Paused") or 0
	if paused > 0 then
		table.insert(states, "paused")
	elseif attr("FightEnd") and phase == "Fighting" then
		table.insert(states, "ends")
	end
	for i = #passing, 1, -1 do
		if t >= passing[i].at + passing[i].life then
			table.remove(passing, i)
		end
	end
	local calling = (tussleAt ~= nil and t - tussleAt < 1.4) or beat == "call"
	local oneSlot = phone and top > topbar + 0.5
	local state, pass = RoundHud.slots(states, passing, calling, oneSlot)
	local y = top + (if phone then 3 else 10 * k)
	local ss = if phone then 0.72 * k else k
	local function sign(words: string, job: string, w: number, h: number, fs: number)
		local em = math.max(fs * 1.04 * ss, floor)
		local pw = math.max(w * ss, SpriteText.measure(words, em) + 40 * ss)
		local holder, slab = slabAt(layer, "Sign", job, W / 2, y + h * ss / 2, pw, h * ss, s)
		centredWords(slab.face, words, em / s)
		y += h * ss + (if phone then 3 else 9 * k) + 9 * ss
		return holder
	end
	if state == "out" then
		local holder = sign(
			if outPlace > 0 then `OUT  ·  {RoundHud.ordinal(outPlace)}` else "OUT",
			"plain",
			300,
			56,
			25
		)
		if you then
			local head = picture(holder, you, math.max(24, 0.62 * 56 * ss) / s, true, true)
			head.AnchorPoint = Vector2.new(0, 0.5)
			head.Position = UDim2.new(0, 10 * ss / s, 0.5, 0)
		end
	elseif state == "paused" then
		sign("PAUSED", "plain", 200, 42, 20)
	elseif state == "ends" then
		local left =
			math.max(math.ceil((attr("FightEnd") :: number) - workspace:GetServerTimeNow()), 0)
		sign(string.format("ENDS IN %d:%02d", left // 60, left % 60), "plain", 280, 42, 20)
	end
	if pass then
		if pass.kind == "callout" and callout then
			local cem = math.max((if phone then 17 else 30) * k, floor)
			local pic = math.max(24, (if phone then 26 else 44) * k)
			local text = RoundHud.calloutWords(#callout.victims, seatName(callout.victims[1]))
			local w = pic + 8 * k + SpriteText.measure(text, cem)
			local x = W / 2 - w / 2
			local head = picture(layer, callout.victims[1], pic, false, true)
			head.AnchorPoint = Vector2.new(0, 0.5)
			head.Position = UDim2.fromOffset(x, y + pic / 2)
			wordsAt(layer, text, cem, x + pic + 8 * k, y + pic / 2)
		elseif pass.kind == "call" then
			local num, word = RoundHud.callWords(tonumber(pass.key) or 0)
			sign(`{num} {word}`, "fact", 300, 50, 25)
		elseif pass.kind == "area" then
			sign(pass.key, if pass.key == "TRAINING AREA" then "train" else "fact", 280, 42, 20)
		else
			sign(pass.key, "plain", 0, 40, 16)
		end
	end
	local bandTop = y + 6
	local bandBottom = RoundHud.FIGHTER_TOP * H - 4

	-- the big calls
	if phase == "Starting" and inRound then
		local held = player.Character and player.Character:GetAttribute("HT_RoundHold") == true
		if
			RoundHud.countFor(inRound, held == true, phase, paused > 0)
			and lastBeat
			and lastBeat > 0
		then
			local em = 0.36 * H
			local img = LilitaSheet.Count[tostring(lastBeat)]
			if img and img.Image ~= "" then
				local l = Instance.new("ImageLabel")
				l.BackgroundTransparency = 1
				l.Image = img.Image
				l.AnchorPoint = Vector2.new(0.5, 0.5)
				l.Position = UDim2.fromOffset(W / 2, 0.46 * H)
				l.Size = UDim2.fromOffset(em * img.Size / 880, em * img.Size / 880)
				l.Parent = layer
			else
				local g = wordsAt(
					layer,
					tostring(lastBeat),
					em,
					W / 2 - SpriteText.measure(tostring(lastBeat), em) / 2,
					0.46 * H
				)
				g.Rotation = -0
			end
		end
	end
	if tussleAt and t - tussleAt < 1.4 then
		local band = math.max(bandBottom - bandTop, 40)
		local em = math.min(0.202 * H, (0.56 * W - 12) / 3.6, band / 1.0)
		local w = SpriteText.measure("TUSSLE!", em)
		local g = wordsAt(layer, "TUSSLE!", em, W / 2 - w / 2, bandTop + band / 2)
		g.Rotation = -4
	end
	if beat == "call" then
		local band = math.max(bandBottom - bandTop, 40)
		local ws = attr("WinnerSeat") or 0
		if ws > 0 and ws == you then
			local em = math.min(0.16 * H, band / 0.9)
			local w = SpriteText.measure("YOU WIN!", em)
			wordsAt(layer, "YOU WIN!", em, W / 2 - w / 2, bandTop + band / 2)
		elseif ws > 0 then
			local emN, emW = 0.075 * H, 0.13 * H
			local f = math.min(1, band / (1.3 * emN + 0.25 * emN + 0.9 * emW))
			emN, emW = emN * f, emW * f
			local p = 1.3 * emN
			local fitted, em = RoundHud.fitName(
				seatName(ws),
				0.5 * W - p - 0.4 * emN,
				emN,
				if phone then 14 else 16,
				SpriteText.measure
			)
			local lineW = p + 0.4 * emN + SpriteText.measure(fitted or "", em)
			local x = W / 2 - lineW / 2
			local head = picture(layer, ws, p, false, false)
			head.Position = UDim2.fromOffset(x, bandTop)
			wordsAt(layer, fitted or "", em, x + p + 0.4 * emN, bandTop + p / 2)
			local w = SpriteText.measure("WINS!", emW)
			wordsAt(layer, "WINS!", emW, W / 2 - w / 2, bandTop + p + 0.25 * emN + emW / 2)
		end
	end
end

local function safeDraw()
	local ok, err = pcall(draw)
	if not ok then
		warn("RoundHud draw:", err)
	end
end

-- ---------------------------------------------------------------- events

local function addFeed(victim: number?, attacker: number?, cause: string)
	local you = mySeat()
	local function nameOf(n: number?): string
		return if n and n == you then "YOU" else seatName(n)
	end
	local verb = if cause == "knocked" and attacker
		then "KO"
		elseif cause == "left" then "LEFT"
		else "FELL"
	local a, b = nameOf(victim), nil :: string?
	if verb == "KO" then
		a, b = nameOf(attacker), nameOf(victim)
	end
	local text = `{a} {verb} {b or ""}`
	table.insert(
		feed,
		{ text = text, a = a, verb = verb, b = b, at = now(), until_ = now() + RoundHud.FEED_LIFE }
	)
	while #feed > 12 do
		table.remove(feed, 1)
	end
end

local pendingBatch: { [number]: { victims: { number }, credits: { number }, lines: { { number? } } } } =
	{}

local function flushBatch(batch: number)
	local b = pendingBatch[batch]
	pendingBatch[batch] = nil
	if not b then
		return
	end
	local you = mySeat()
	local inRound = player:GetAttribute("HT_InRound") == true
	local calling = (tussleAt ~= nil and now() - tussleAt < 1.4) or attr("Phase") == "RoundOver"
	if #b.credits > 0 then
		vibrate(90, 0.7)
	end
	local toFeed: { [number]: boolean } = {}
	if #b.credits > 0 and you then
		local before = callout
		local c, back = RoundHud.calloutTake(callout, b.credits, now(), inRound and not calling)
		callout = c
		for _, v in back do
			toFeed[v] = true
		end
		if c and c ~= before then
			table.insert(
				passing,
				{ kind = "callout", key = "ko", at = now(), life = RoundHud.CALLOUT_LIFE }
			)
		end
		calloutSeats = if c then c.victims else {}
	end
	-- credited knockouts first, then the rest; your own named one is held back while the callout names it
	table.sort(b.lines, function(x, y)
		return (x[2] ~= nil) and (y[2] == nil)
	end)
	for _, line in b.lines do
		local victim, attacker, cause = line[1], line[2], line[3] :: any
		local mine = attacker == you and you ~= nil
		if
			not mine
			or toFeed[victim :: number]
			or not table.find(calloutSeats, victim :: number)
			or #calloutSeats > 1
		then
			addFeed(victim, attacker, cause)
		end
	end
	safeDraw()
end

local function onRingOut(...)
	local args = table.pack(...)
	local cause = args[3]
	local victimSeat, attackerSeat, batch = args[8], args[9], args[10] or 0
	if typeof(batch) ~= "number" then
		return
	end
	local b = pendingBatch[batch]
	if not b then
		b = { victims = {}, credits = {}, lines = {} }
		pendingBatch[batch] = b
		task.defer(function()
			task.wait() -- one frame-group: everything of this batch arrives together
			flushBatch(batch)
		end)
	end
	table.insert(b.lines, { victimSeat, attackerSeat, cause } :: any)
	if typeof(victimSeat) == "number" then
		table.insert(b.victims, victimSeat)
	end
	if attackerSeat ~= nil and attackerSeat == mySeat() and typeof(victimSeat) == "number" then
		table.insert(b.credits, victimSeat)
	end
end

local function watchSeat(seat: ObjectValue)
	local n = tonumber(seat.Name)
	if not n then
		return
	end
	seats[n] = seat
	local function tryPortrait()
		if portraits[n] or seat:GetAttribute("UserId") ~= 0 then
			return
		end
		local model = seat.Value
		if model and model:IsA("Model") then
			local ok, made = pcall(BotPortrait.make, store, model, 3)
			if ok and made then
				portraits[n] = made
				task.defer(draw)
			end
		end
	end
	tryPortrait()
	portraitTries[n] = tryPortrait
	seat.Changed:Connect(tryPortrait)
	seat:GetAttributeChangedSignal("Out"):Connect(function()
		if seat:GetAttribute("Out") ~= false and n == mySeat() then
			outCardUntil = now() + RoundHud.OUT_LIFE
			outPlace = seat:GetAttribute("Place") or 0
			vibrate(150, 0.35)
		end
		safeDraw()
	end)
	seat:GetAttributeChangedSignal("Place"):Connect(function()
		if n == mySeat() then
			outPlace = seat:GetAttribute("Place") or 0
		end
	end)
	seat:GetAttributeChangedSignal("KOs"):Connect(safeDraw)
end

local function setPlayerList(phase: string?)
	local on = not (phase == "Starting" or phase == "Fighting" or phase == "RoundOver")
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.PlayerList, on)
end

local function onPhase()
	local phase = attr("Phase")
	setPlayerList(phase)
	if phase == "Starting" then
		said = {}
		passing = {}
		callout = nil
		feed = {}
		tussleAt = nil
		lastAlive = attr("Alive") or 0
	elseif phase == "Fighting" then
		if not tussleAt and player:GetAttribute("HT_InRound") == true then
			tussleAt = now()
			vibrate(60, 0.4)
		end
	elseif phase == "RoundOver" then
		roundOverAt = now()
	elseif phase == "Intermission" then
		feed = {}
		roundOverAt = nil
		table.clear(portraits)
		table.clear(portraitTries)
		store:ClearAllChildren()
	end
	safeDraw()
end

local function onAlive()
	local alive = attr("Alive") or 0
	if attr("Phase") == "Fighting" then
		local call = RoundHud.lastCall(lastAlive, alive, said)
		if call then
			said[call] = true
			for i = #passing, 1, -1 do
				if passing[i].kind == "call" then
					table.remove(passing, i) -- a call whose moment has passed is dropped
				end
			end
			table.insert(
				passing,
				{ kind = "call", key = tostring(call), at = now(), life = RoundHud.CALL_LIFE }
			)
		end
	end
	lastAlive = alive
	safeDraw()
end

local function hook(made: Instance)
	folder = made
	local remote = made:WaitForChild("RingOut", 10)
	if remote and remote:IsA("RemoteEvent") then
		remote.OnClientEvent:Connect(onRingOut)
	end
	local list = made:WaitForChild("Fighters", 10)
	if list then
		for _, seat in list:GetChildren() do
			if seat:IsA("ObjectValue") then
				watchSeat(seat)
			end
		end
		list.ChildAdded:Connect(function(seat)
			if seat:IsA("ObjectValue") then
				watchSeat(seat)
				safeDraw()
			end
		end)
		list.ChildRemoved:Connect(function(seat)
			local n = tonumber(seat.Name)
			if n then
				seats[n] = nil
			end
			safeDraw()
		end)
	end
	made:GetAttributeChangedSignal("Phase"):Connect(onPhase)
	made:GetAttributeChangedSignal("Alive"):Connect(onAlive)
	for _, name in { "CountdownEnd", "Paused", "FightEnd", "WinnerSeat", "Total" } do
		made:GetAttributeChangedSignal(name):Connect(safeDraw)
	end
	onPhase()
end

function RoundHudController:KnitStart()
	gui = Instance.new("ScreenGui")
	gui.Name = "HT_Round"
	gui.DisplayOrder = 4
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.Parent = player:WaitForChild("PlayerGui")
	root = frame(gui, "Root")
	root.Size = UDim2.fromScale(1, 1)
	-- Kept out of the game tree: a Folder does not hide GUI, so stored portraits under the ScreenGui drew full-screen
	-- (seen in a play test, 2026-12-11). Only their clones in the row are shown.
	store = Instance.new("Folder")
	store.Name = "Portraits"
	-- Roblox's chat goes to the lower left on screens without touch (the owner's pick, design/hud-area1-plan.md
	-- section 7), freeing the top left for the row; on touch it stays where Roblox puts it, since the lower left is
	-- where the thumb steers.
	local function placeChat()
		pcall(function()
			local window = TextChatService:FindFirstChildOfClass("ChatWindowConfiguration")
			if window then
				local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
				window.VerticalAlignment = if touch
					then Enum.VerticalAlignment.Top
					else Enum.VerticalAlignment.Bottom
			end
		end)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(placeChat)
	placeChat()
	local existing = ReplicatedStorage:FindFirstChild("HT_RoundState")
	if existing then
		task.spawn(hook, existing)
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == "HT_RoundState" then
			task.spawn(hook, child)
		end
	end)
	-- the area signs and the AFK note (plan 5.5): from the player's own attributes
	local wasTraining = player:GetAttribute("HT_TrainingFree") == true
	player:GetAttributeChangedSignal("HT_TrainingFree"):Connect(function()
		local on = player:GetAttribute("HT_TrainingFree") == true
		if on and not wasTraining then
			table.insert(
				passing,
				{ kind = "area", key = "TRAINING AREA", at = now(), life = RoundHud.AREA_LIFE }
			)
		elseif not on and wasTraining and player:GetAttribute("HT_InLobby") == true then
			table.insert(
				passing,
				{ kind = "area", key = "LOBBY AREA", at = now(), life = RoundHud.AREA_LIFE }
			)
		end
		wasTraining = on
		safeDraw()
	end)
	player:GetAttributeChangedSignal("HT_AFK"):Connect(function()
		local on = player:GetAttribute("HT_AFK") == true
		table.insert(passing, {
			kind = "note",
			key = if on
				then "AFK on. You'll sit out the next round."
				else "AFK off. You're in for the next round.",
			at = now(),
			life = if on then 3 else 2.25,
		})
		safeDraw()
	end)
	-- the hold clearing starts TUSSLE! on the frame you can move (plan 5.6)
	local function watchHold(character: Model)
		character:GetAttributeChangedSignal("HT_RoundHold"):Connect(function()
			if
				character:GetAttribute("HT_RoundHold") ~= true
				and attr("Phase") == "Starting"
				and player:GetAttribute("HT_InRound") == true
			then
				if not tussleAt then
					tussleAt = now()
					vibrate(60, 0.4)
				end
				safeDraw()
			end
		end)
	end
	if player.Character then
		watchHold(player.Character)
	end
	player.CharacterAdded:Connect(watchHold)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(safeDraw)
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if gui.Enabled then
			setPlayerList(attr("Phase")) -- the cutscene or the admin hide-HUD switch may have put the list back
		end
	end)
	-- timers: the clocks, the countdown beat and lifetimes, ten times a second
	local acc = 0
	local tryClock = 0
	local wasTimed = false
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.1 then
			return
		end
		acc = 0
		tryClock += 1
		if tryClock >= 10 then
			tryClock = 0
			for n, try in portraitTries do
				if portraits[n] then
					portraitTries[n] = nil
				else
					try()
				end
			end
		end
		local finish = attr("CountdownEnd")
		if attr("Phase") == "Starting" and typeof(finish) == "number" then
			local beatNow = math.ceil(finish - workspace:GetServerTimeNow())
			if beatNow ~= lastBeat then
				lastBeat = if beatNow >= 1 and beatNow <= 3 then beatNow else nil
			end
		else
			lastBeat = nil
		end
		-- only redraw while something on screen runs on a clock (rebuilding the row costs portraits)
		local t = now()
		local timed = lastBeat ~= nil
			or #passing > 0
			or t < outCardUntil
			or (tussleAt ~= nil and t - tussleAt < 1.6)
			or (roundOverAt ~= nil and t - roundOverAt < 4.5)
			or (attr("Phase") == "Intermission" and attr("CountdownEnd") ~= nil)
			or attr("FightEnd") ~= nil
		for _, line in feed do
			timed = timed or t < line.until_ + 0.2
		end
		-- and once more on the tick after the last timed thing ends: a slow frame can step past an end's short grace,
		-- which left TUSSLE! on screen until the next event (seen in a bot play test, 2026-12-11)
		if timed or wasTimed then
			safeDraw()
		end
		wasTimed = timed
	end)
end

return RoundHudController
