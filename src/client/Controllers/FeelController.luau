--!strict
-- FeelController - plays this client by the admin panel's Feel tab numbers. The server decides them (AdminService
-- feel.set) and publishes them as workspace HT_Feel; every client applies the same ones, because the server and everyone
-- in it must agree when a punch hits. With no HT_Feel (always, unless an admin used the tab) nothing is touched.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local FeelConfig = require(ReplicatedStorage.Shared.Config.Feel)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Feel = require(ReplicatedStorage.Shared.Core.Feel)

local ATTRIBUTE = "HT_Feel"

local FeelController = Knit.CreateController({
	Name = "FeelController",
	Defaults = Feel.read(FeelConfig, CombatConfig), -- the game's own numbers
})

--- The set in force, as text ("" for the game's own numbers).
function FeelController:Text(): string
	local text = workspace:GetAttribute(ATTRIBUTE)
	return if type(text) == "string" then text else ""
end

--- The set in force: only what differs from the game's own numbers.
function FeelController:Set(): Feel.Set
	return Feel.parse(FeelConfig, self.Defaults, self:Text()) or {}
end

function FeelController:KnitStart()
	local function apply()
		Feel.apply(FeelConfig, CombatConfig, GameConfig, self.Defaults, self:Set())
	end
	workspace:GetAttributeChangedSignal(ATTRIBUTE):Connect(apply)
	if self:Text() ~= "" then
		apply()
	end
end

return FeelController
