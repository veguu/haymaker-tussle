--!strict
-- RingOutFinisherController - the ring-out finisher (design/ringout_vfx_plan.md, agreed by the owner 2026-12-11:
-- "Yes, Dragon first"). The moment a body crosses the out line, RoundService fires RingOutFinisher to everyone with
-- the body, where it crossed and the class of whoever knocked it off (nil for a fall nobody is credited with). Every
-- screen then plays that class's scene at the spot, ending in a column of light where they went out; a fall, a class
-- whose scene isn't built yet, or a fifth at once gets the plain light alone (Core/RingOutFinisher decides which).
--
-- Client only, no requests to the server. Cosmetic: every step is in pcall, and a failed finisher never touches the
-- round, the sound (RingOutSoundController) or the victim's camera (CinematicController).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local RingOutFinisher = require(ReplicatedStorage.Shared.Core.RingOutFinisher)

local Common = require(script.Parent.Parent.Fx.RingOut.Common)
local Plain = require(script.Parent.Parent.Fx.RingOut.Plain)

local FOLDER = "HT_RoundState"
local REMOTE = "RingOutFinisher"

-- The built class scenes, by the name Core/RingOutFinisher.look returns.
local Scenes: { [string]: any } = {
	Dragon = require(script.Parent.Parent.Fx.RingOut.Dragon),
}

local RingOutFinisherController = Knit.CreateController({
	Name = "RingOutFinisherController",
})

local playing = 0
local hooked: RemoteEvent? = nil

local function onFinisher(victim: any, crossing: any, class: any)
	if typeof(crossing) ~= "Vector3" then
		return
	end
	local arena = ActiveArena.get()
	local where = RingOutFinisher.place(arena :: any, crossing.X, crossing.Y, crossing.Z)
	if not where then
		return
	end
	local floorY = arena.CenterY
	local look = RingOutFinisher.look(class)
	local scene = Scenes[look]
	if not scene or not RingOutFinisher.admit(playing) then
		Plain.play(where, floorY)
		return
	end
	local copy: Model? = nil
	if typeof(victim) == "Instance" and victim:IsA("Model") then
		copy = Common.copyOf(victim)
		Common.hideBody(victim, scene.LENGTH + 1)
	end
	Common.flash(crossing, 8, Color3.new(1, 1, 1)) -- the catch
	playing += 1
	task.delay(scene.LENGTH, function()
		playing -= 1
	end)
	scene.play(where, floorY, copy)
end

local function hook(folder: Instance)
	local remote = folder:FindFirstChild(REMOTE)
	if remote and remote:IsA("RemoteEvent") and remote ~= hooked then
		hooked = remote
		remote.OnClientEvent:Connect(function(...)
			local ok, problem = pcall(onFinisher, ...)
			if not ok then
				warn("[RingOut] finisher:", problem)
			end
		end)
	end
end

function RingOutFinisherController:KnitStart()
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	if folder then
		hook(folder)
		folder.ChildAdded:Connect(function()
			hook(folder)
		end)
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == FOLDER then
			hook(child)
			child.ChildAdded:Connect(function()
				hook(child)
			end)
		end
	end)
end

return RingOutFinisherController
