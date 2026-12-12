--!strict
-- HudPreviewService - STUDIO ONLY. A stand-in for the round service, which doesn't exist yet, so the
-- HUD's round strip, arena-closing chip, ring-out feed and spectating state can be seen and tested.
-- It fills exactly the contract HudController reads (ReplicatedStorage.HT_RoundState, its RingOut
-- remote, and the HT_Eliminated player attribute) and nothing else: no real standings, no arena
-- change, no player is touched beyond that one attribute. In a live server it does nothing at all.
--
-- Drive it from the command bar or MCP with a workspace attribute:
--   workspace:SetAttribute("HT_PreviewRound", "intermission 10")  -- countdown of 10 s
--   "starting 4" | "fight <alive> <total>" | "ringout <victim> [attacker]" | "fell <victim>"
--   "shrink" | "unshrink" | "out" (you're eliminated) | "back" | "over" | "clear"
-- For the round HUD's fighters' row (design/hud-area1-plan.md section 7), fake seats in HT_RoundState.Fighters:
--   "seats <n>"        n fake seats: you first (if a player is in), then bots in the eight looks, in turn
--   "seatout <seat> [knocker seat]"   that seat goes out (its place from those left), the RingOut with seat numbers
--   "ko <seat>"        one more knockout on that seat   |   "winner <seat>"   the winner's seat at round over
-- "clear" puts back exactly what the preview changed: a real round's folder, remote and attributes are restored,
-- never destroyed (it used to destroy them, which broke a play test), and only the fake seats are removed.
-- Each command runs once when the attribute is set; set it again (even to the same text) to repeat.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local BotLooks = require(ReplicatedStorage.Shared.Config.BotLooks)

local HudPreviewService = Knit.CreateService({
	Name = "HudPreviewService",
})

local FOLDER = "HT_RoundState"

function HudPreviewService:KnitStart()
	if not RunService:IsStudio() then
		return
	end
	local folder: Folder? = nil
	local ringOut: RemoteEvent? = nil
	local madeHere = false -- the folder is the preview's own (destroyed on clear), not a real round's
	-- each instance's attributes as they were before the preview first touched them, for "clear"
	local before: { [Instance]: { [string]: any } } = {}
	local fakeSeats: { Instance } = {}
	local batch = 0

	local function set(target: Instance, name: string, value: any)
		local saved = before[target]
		if not saved then
			saved = target:GetAttributes()
			before[target] = saved
		end
		target:SetAttribute(name, value)
	end

	local function ensure(): (Folder, RemoteEvent)
		-- The real round service's folder, when it's running: the preview drives that one, never a second.
		local existing = ReplicatedStorage:FindFirstChild(FOLDER)
		local existingRemote = existing and existing:FindFirstChild("RingOut")
		if not folder and existing and existingRemote then
			folder, ringOut = existing :: Folder, existingRemote :: RemoteEvent
		end
		if not folder then
			local made = Instance.new("Folder")
			made.Name = FOLDER
			local remote = Instance.new("RemoteEvent")
			remote.Name = "RingOut"
			remote.Parent = made
			local seats = Instance.new("Folder")
			seats.Name = "Fighters"
			seats.Parent = made
			made.Parent = ReplicatedStorage
			folder, ringOut, madeHere = made, remote, true
		end
		return folder :: Folder, ringOut :: RemoteEvent
	end

	local function everyone(name: string, value: any)
		for _, player in Players:GetPlayers() do
			set(player, name, value)
		end
	end

	local function fighters(state: Folder): Folder
		local list = state:FindFirstChild("Fighters")
		if not list then
			local made = Instance.new("Folder")
			made.Name = "Fighters"
			made.Parent = state
			table.insert(fakeSeats, made)
			list = made
		end
		return list :: Folder
	end

	local function seatAt(state: Folder, n: number?): Instance?
		return n and fighters(state):FindFirstChild(tostring(n)) or nil
	end

	local function standing(state: Folder): number
		local count = 0
		for _, seat in fighters(state):GetChildren() do
			if seat:GetAttribute("Out") == false then -- the round service sets Out to the cause when one goes
				count += 1
			end
		end
		return count
	end

	workspace:GetAttributeChangedSignal("HT_PreviewRound"):Connect(function()
		local command = workspace:GetAttribute("HT_PreviewRound")
		if type(command) ~= "string" or command == "" then
			return
		end
		workspace:SetAttribute("HT_PreviewRound", nil)
		local words = string.split(command, " ")
		local verb = words[1]
		if verb == "clear" then
			for i = #fakeSeats, 1, -1 do
				fakeSeats[i]:Destroy()
			end
			table.clear(fakeSeats)
			for target, saved in before do
				if target.Parent then
					for name in target:GetAttributes() do
						if saved[name] == nil then
							target:SetAttribute(name, nil)
						end
					end
					for name, value in saved do
						target:SetAttribute(name, value)
					end
				end
			end
			table.clear(before)
			if folder and madeHere then
				folder:Destroy()
			end
			folder, ringOut, madeHere, batch = nil, nil, false, 0
			return
		end
		local state, remote = ensure()
		local now = workspace:GetServerTimeNow()
		set(state, "Round", state:GetAttribute("Round") or 1)
		if verb == "intermission" or verb == "starting" then
			set(state, "ShrinkActive", false)
			set(state, "CountdownEnd", now + (tonumber(words[2]) or 10))
			set(state, "Phase", if verb == "intermission" then "Intermission" else "Starting")
		elseif verb == "fight" then
			set(state, "Total", tonumber(words[3]) or tonumber(words[2]) or 4)
			set(state, "Alive", tonumber(words[2]) or 4)
			set(state, "Phase", "Fighting")
		elseif verb == "ringout" or verb == "fell" then
			local alive = (state:GetAttribute("Alive") or 2) :: number
			set(state, "Alive", math.max(alive - 1, 0))
			if verb == "ringout" then
				remote:FireAllClients(words[2] or "Fighter", words[3], "knocked")
			else
				remote:FireAllClients(words[2] or "Fighter", nil, "fell")
			end
		elseif verb == "shrink" then
			set(state, "ShrinkSeq", ((state:GetAttribute("ShrinkSeq") or 0) :: number) + 1)
			set(state, "ShrinkActive", true)
		elseif verb == "unshrink" then
			set(state, "ShrinkActive", false)
		elseif verb == "out" then
			everyone("HT_Eliminated", true)
		elseif verb == "back" then
			everyone("HT_Eliminated", nil)
		elseif verb == "over" then
			set(state, "ShrinkActive", false)
			set(state, "Phase", "RoundOver")
		elseif verb == "seats" then
			local list = fighters(state)
			local players = Players:GetPlayers()
			local looks = BotLooks.Looks
			local n = math.clamp(tonumber(words[2]) or 8, 1, 40)
			for i = 1, n do
				local seat = Instance.new("ObjectValue")
				seat.Name = tostring(#list:GetChildren() + 1)
				local you = if i == 1 then players[1] else nil
				local look = looks[(i - 1) % #looks + 1]
				seat:SetAttribute("Name", if you then you.DisplayName else look.Id)
				seat:SetAttribute("UserId", if you then you.UserId else 0)
				seat:SetAttribute("Bot", if you then "" else look.Id)
				seat:SetAttribute("KOs", 0)
				seat:SetAttribute("KOSeq", 0)
				seat:SetAttribute("Place", 0)
				seat:SetAttribute("Out", false)
				seat.Parent = list
				table.insert(fakeSeats, seat)
			end
			set(state, "Total", #list:GetChildren())
			set(state, "Alive", standing(state))
		elseif verb == "seatout" then
			local seat = seatAt(state, tonumber(words[2]))
			if seat then
				local knocker = seatAt(state, tonumber(words[3]))
				batch += 1
				local left = standing(state) - 1
				set(seat, "Place", math.max(2, left + 1))
				set(seat, "Out", if knocker then "knocked" else "fell")
				if knocker then
					set(knocker, "KOs", ((knocker:GetAttribute("KOs") or 0) :: number) + 1)
					set(knocker, "KOSeq", batch)
				end
				set(state, "Alive", standing(state))
				local name = seat:GetAttribute("Name") :: string?
				local by = knocker and knocker:GetAttribute("Name") :: string?
				remote:FireAllClients(
					name or "Fighter",
					by,
					if knocker then "knocked" else "fell",
					(seat:GetAttribute("UserId") or 0) :: number,
					nil,
					nil,
					if knocker then (knocker:GetAttribute("UserId") or 0) :: number else 0,
					tonumber(seat.Name),
					if knocker then tonumber(knocker.Name) else nil,
					batch
				)
			end
		elseif verb == "ko" then
			local seat = seatAt(state, tonumber(words[2]))
			if seat then
				batch += 1
				set(seat, "KOs", ((seat:GetAttribute("KOs") or 0) :: number) + 1)
				set(seat, "KOSeq", batch)
			end
		elseif verb == "winner" then
			set(state, "WinnerSeat", tonumber(words[2]) or 1)
		end
	end)
end

return HudPreviewService
