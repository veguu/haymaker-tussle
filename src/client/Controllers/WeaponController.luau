--!strict
-- WeaponController - what each kit wears on its fighter's hands, on this screen only (Config/KitWeapons): today the
-- Boxer's gloves. And a round's bots: the same gloves, and the pieces of their look (Config/BotLooks, BotDress).
--
-- LOOKS ONLY. Every piece is made here, on this client, welded to the arm, and can't collide, be touched or
-- block a ray. The server never sees one, so reach, hitboxes, hits and move timing are exactly what they were.
--
-- The models live in the place under ReplicatedStorage.HT_KitModels. A missing one is skipped without a word.

local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local KitWeapons = require(ReplicatedStorage.Shared.Config.KitWeapons)
local BotDress = require(script.Parent.Parent.BotDress)

local COMBATANT_TAG = "HT_Combatant"
local PIECE_PREFIX = "HT_Weapon_"
local config: any = KitWeapons

-- A glove: the model's own up runs up the arm, its `armEnd` on the arm's end face.
local function gloveC0(height: number, armEnd: number): CFrame
	return CFrame.new(0, -1 + height / 2 - armEnd, 0) * CFrame.Angles(0, math.pi, 0)
end

type Worn = {
	kit: string?,
	pieces: { Instance },
}
local WeaponController = Knit.CreateController({
	Name = "WeaponController",
})

function WeaponController:KnitStart()
	local worn: { [Model]: Worn } = {}

	local folder = ReplicatedStorage:FindFirstChild(config.Folder)
	if folder then
		local wornModels = {}
		for _, entry in config.Kits do
			for _, piece in entry.Pieces or {} do
				table.insert(wornModels, folder:FindFirstChild(piece.Model))
			end
		end
		task.spawn(function()
			pcall(function()
				ContentProvider:PreloadAsync(wornModels)
			end)
		end)
	end

	local function make(name: string): BasePart?
		local part = BotDress.copy(name)
		if part then
			part.Name = PIECE_PREFIX .. name
		end
		return part
	end

	local function attach(part: BasePart, arm: BasePart, c0: CFrame, character: Model): Weld
		local weld = Instance.new("Weld")
		weld.Name = "HT_WeaponWeld"
		weld.Part0 = arm
		weld.Part1 = part
		weld.C0 = c0
		weld.Parent = part
		part.CFrame = arm.CFrame * c0
		part.Parent = character
		return weld
	end

	local function takeOff(character: Model)
		local had = worn[character]
		if had then
			for _, piece in had.pieces do
				piece:Destroy()
			end
		end
		worn[character] = nil
	end

	local function armOf(character: Model, name: string): BasePart?
		local arm = character:FindFirstChild(name)
		return if arm and arm:IsA("BasePart") then arm else nil
	end

	local function putOn(character: Model, kit: string?)
		takeOff(character)
		local entry = kit and config.Kits[kit]
		local now: Worn = { kit = kit, pieces = {} }
		worn[character] = now
		for _, piece in BotDress.worn(character) do
			local body = armOf(character, piece.on)
			if body then
				piece.part.Name = PIECE_PREFIX .. piece.part.Name
				attach(piece.part, body, piece.c0, character)
				table.insert(now.pieces, piece.part)
			else
				piece.part:Destroy()
			end
		end
		if not entry then
			return
		end
		for _, piece in entry.Pieces or {} do
			local arm = armOf(character, piece.Arm)
			local part = arm and make(piece.Model)
			if arm and part then
				attach(part, arm, gloveC0(part.Size.Y, piece.ArmEnd), character)
				table.insert(now.pieces, part)
			end
		end
	end

	local function kitOf(character: Model): string?
		if character:GetAttribute("HT_FillBot") ~= nil then
			return "Boxer" -- what a bot fights like
		end
		local player = Players:GetPlayerFromCharacter(character)
		local kit = player and player:GetAttribute("HT_Kit")
		return if typeof(kit) == "string" then kit else nil
	end

	local function refresh(character: Model)
		if not character.Parent then
			takeOff(character)
			return
		end
		local kit = kitOf(character)
		local had = worn[character]
		if not had or had.kit ~= kit then
			putOn(character, kit)
		end
	end

	local function watch(character: Instance)
		if not character:IsA("Model") then
			return
		end
		-- A body can be tagged before its parts have arrived: wait for them for as long as it is here (a part that
		-- came after a fixed wait used to leave that body bare on this screen for good).
		for _, name in { "Right Arm", "Left Arm", "Head", "Torso" } do
			while not character:WaitForChild(name, 5) do
				if not character.Parent then
					return
				end
			end
		end
		if not CollectionService:HasTag(character, COMBATANT_TAG) then
			return
		end
		refresh(character)
		local player = Players:GetPlayerFromCharacter(character)
		if player then
			local changed
			changed = player:GetAttributeChangedSignal("HT_Kit"):Connect(function()
				if character.Parent and CollectionService:HasTag(character, COMBATANT_TAG) then
					refresh(character)
				else
					changed:Disconnect()
				end
			end)
		end
	end

	for _, character in CollectionService:GetTagged(COMBATANT_TAG) do
		task.spawn(watch, character)
	end
	CollectionService:GetInstanceAddedSignal(COMBATANT_TAG):Connect(function(character: Instance)
		task.spawn(watch, character)
	end)
	CollectionService:GetInstanceRemovedSignal(COMBATANT_TAG):Connect(function(character: Instance)
		if character:IsA("Model") then
			takeOff(character)
		end
	end)
end

return WeaponController
