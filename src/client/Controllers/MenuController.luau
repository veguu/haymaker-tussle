--!strict
-- MenuController - NO SCREEN. The old menu went with the rest of the old UI (the owner, 2026-12-04: "delete ALL the ui
-- currently in the game ... we're rebuilding it"); the new HUD brings its own menu.
--
-- What stays is only what other code still asks of it, so nothing that is not UI breaks:
--   GetSetting(id)   the player's saved settings ("roster", "shake", "flash", "effects", "cinematics", "vibration": on unless the profile says
--                    off), read from the player attribute HT_SettingsOff (Core/PlayerSettings, saved by the server).
--                    spicycaik's CombatController, FxController and StaggerFeelController read them.
--   SettingChanged   (id, on) when a saved setting changes.
--   Changed          never fires (no page ever opens); Open, Close, SetOpen, OpenSettings and Toast do nothing.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Signal = require(ReplicatedStorage.Packages.Signal)

local SETTING_IDS = { "roster", "shake", "flash", "effects", "cinematics", "music", "vibration" }

local MenuController = Knit.CreateController({
	Name = "MenuController",
	-- (entry: string?) when a page opens or closes: never, with no menu
	Changed = Signal.new(),
	-- (id: string, on: boolean) when a saved setting changes
	SettingChanged = Signal.new(),
})

function MenuController:KnitInit()
	local state: { [string]: boolean } = {}
	for _, id in SETTING_IDS do
		state[id] = true
	end
	self._settings = state
end

function MenuController:KnitStart()
	local player = Players.LocalPlayer
	local module = ReplicatedStorage.Shared.Core:FindFirstChild("PlayerSettings")
	if not module or not module:IsA("ModuleScript") then
		return -- no saved settings in this build: everything stays on
	end
	local PlayerSettings = require(module) :: any
	local function read()
		local ok, off = pcall(PlayerSettings.decode, player:GetAttribute("HT_SettingsOff"))
		if not ok or type(off) ~= "table" then
			return
		end
		for _, id in SETTING_IDS do
			local on = not off[id]
			if self._settings[id] ~= on then
				self._settings[id] = on
				self.SettingChanged:Fire(id, on)
			end
		end
	end
	player:GetAttributeChangedSignal("HT_SettingsOff"):Connect(read)
	task.defer(read)
end

function MenuController:GetSetting(id: string): boolean?
	local state = self._settings
	return if state then state[id] else nil
end

function MenuController:GetEntry(): string?
	return nil
end

function MenuController:SetOpen(_open: boolean) end

function MenuController:Open(_tab: string) end

function MenuController:Close() end

function MenuController:OpenSettings() end

function MenuController:Toast(_message: string) end

return MenuController
