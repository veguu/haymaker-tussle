--!strict
-- ClipInfoService - in a live game, sends players the clips' timings instead of their keyframes (Shared/ClipData).
-- The keyframe modules are about 4 MB compiled and 9 MB in memory on every player's device, and a live game only plays
-- the uploaded animations, so the server keeps them and players get a small table. In Studio nothing changes unless
-- ReplicatedStorage's HT_SlimClips attribute is set, to try the live way.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local ClipData = require(ReplicatedStorage.Shared.ClipData)

local ClipInfoService = Knit.CreateService({
	Name = "ClipInfoService",
	Client = {},
})

function ClipInfoService:KnitInit()
	ClipData.publish()
end

return ClipInfoService
