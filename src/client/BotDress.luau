--!strict
-- BotDress - the pieces a bot wears (Config/BotLooks), ready to be put on: by WeaponController on its body, and by
-- BotPortrait on its picture in the fighters' row.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BotLooks = require(ReplicatedStorage.Shared.Core.BotLooks)
local Config = require(ReplicatedStorage.Shared.Config.BotLooks)
local KitWeapons = require(ReplicatedStorage.Shared.Config.KitWeapons)

local BotDress = {}

export type Worn = { part: BasePart, on: string, c0: CFrame }

--- A copy of the model `name` from the place, as a bare part that touches nothing. Nil when it isn't there.
function BotDress.copy(name: string): BasePart?
	local folder = ReplicatedStorage:FindFirstChild((KitWeapons :: any).Folder)
	local kept = folder and folder:FindFirstChild(name)
	local source = if kept and kept:IsA("MeshPart")
		then kept
		else kept and kept:FindFirstChildWhichIsA("MeshPart", true)
	if not source then
		return nil
	end
	local part = source:Clone()
	part.Anchored = false
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Massless = true
	for _, child in part:GetChildren() do
		if child:IsA("JointInstance") or child:IsA("Constraint") then
			child:Destroy()
		end
	end
	return part
end

--- Everything this body's look wears (its HT_Look and HT_Shirt attributes), each with the body part it goes on and how
--- it sits there. Nothing for a body with no look.
function BotDress.worn(character: Instance): { Worn }
	local list: { Worn } = {}
	local shirt = character:GetAttribute("HT_Shirt")
	for _, piece in BotLooks.pieces(Config, character:GetAttribute("HT_Look")) do
		local part = BotDress.copy(piece.Model)
		if part then
			local hood = (Config.HoodTextures :: any)[shirt]
			if piece.Model == "Bot_Hush" and hood and part:IsA("MeshPart") then
				part.TextureID = hood
			end
			part.Name = piece.Model
			local at = piece.At
			-- (the models face the other way: their front is the back of the part they are worn on)
			table.insert(list, {
				part = part,
				on = piece.On,
				c0 = CFrame.new(at[1], at[2], at[3]) * CFrame.Angles(0, math.pi, 0),
			})
		end
	end
	return list
end

return BotDress
