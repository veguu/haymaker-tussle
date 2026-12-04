--!strict
-- BotPortrait - a bot's picture for the fighters' row (Ui/Roster): its own head and shoulders with whatever its look
-- wears, drawn by the game from the real body. Nothing moves in it, so it is drawn once.

local BotDress = require(script.Parent.Parent.BotDress)

local BotPortrait = {}

--- Fills `parent` with this bot's picture. Nil (and nothing made) when its head hasn't arrived or it has no look.
function BotPortrait.make(parent: GuiObject, model: Model, zIndex: number): ViewportFrame?
	local head, torso = model:FindFirstChild("Head"), model:FindFirstChild("Torso")
	if
		typeof(model:GetAttribute("HT_Look")) ~= "string"
		or not head
		or not head:IsA("BasePart")
		or not torso
		or not torso:IsA("BasePart")
	then
		return nil
	end
	local frame = Instance.new("ViewportFrame")
	frame.Name = "Bot"
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromScale(1, 1)
	frame.ZIndex = zIndex
	frame.Ambient = Color3.fromRGB(200, 200, 205)
	frame.LightColor = Color3.new(1, 1, 1)
	frame.LightDirection = Vector3.new(0.4, -1, 0.6)

	local bodies: { [string]: BasePart } = {}
	for name, at in { Head = CFrame.new(0, 1.5, 0), Torso = CFrame.identity } do
		local copy = ((if name == "Head" then head else torso) :: BasePart):Clone()
		for _, child in copy:GetDescendants() do
			if
				not (
					child:IsA("Decal")
					or child:IsA("SpecialMesh")
					or child:IsA("SurfaceAppearance")
				)
			then
				child:Destroy()
			end
		end
		copy.Anchored = true
		copy.CFrame = at
		copy.Parent = frame
		bodies[name] = copy
	end
	for _, worn in BotDress.worn(model) do
		worn.part.Anchored = true
		worn.part.CFrame = bodies[worn.on].CFrame * worn.c0
		worn.part.Parent = frame
	end

	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	-- in front of the face (it looks along -Z), a little to one side, the head and its shape filling the tile
	camera.CFrame = CFrame.lookAt(Vector3.new(1.6, 2.2, -7.4), Vector3.new(0, 1.72, 0))
	camera.Parent = frame
	frame.CurrentCamera = camera
	frame.Parent = parent
	return frame
end

return BotPortrait
