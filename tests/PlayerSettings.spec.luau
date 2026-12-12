--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
local Abilities = require("../src/shared/Config/Abilities")
local AbilityKit = require("../src/shared/Core/AbilityKit")
local PlayerSettings = require("../src/shared/Core/PlayerSettings")

local BOOK: any = Abilities

return {
	["every switch starts on, and only the ones turned off are kept"] = function()
		assert(PlayerSettings.encode(nil) == "")
		local changed, off = PlayerSettings.set(nil, "shake", false)
		assert(changed and off and off.shake == true)
		local again = PlayerSettings.set(off, "shake", false)
		assert(not again, "already off: nothing to save")
		local back, none = PlayerSettings.set(off, "shake", true)
		assert(back and none == nil, "all on again keeps nothing")
		assert(off and off.shake == true, "the old table is never changed")
	end,

	["a request for something that isn't a switch changes nothing"] = function()
		assert(not PlayerSettings.set(nil, "coins", false))
		assert(not PlayerSettings.set(nil, 5, false))
		assert(not PlayerSettings.set(nil, "shake", "no"))
		assert(PlayerSettings.sanitize({ shake = true, coins = true, flash = 1 }) ~= nil)
		assert(PlayerSettings.encode(PlayerSettings.sanitize({ coins = true })) == "")
	end,

	["they survive the trip to the client and back"] = function()
		local _, off = PlayerSettings.set(nil, "shake", false)
		local _, both = PlayerSettings.set(off, "effects", false)
		local text = PlayerSettings.encode(both)
		assert(text == "effects,shake", text)
		local read = PlayerSettings.decode(text .. ",coins")
		assert(read.effects and read.shake and not read.coins)
	end,

	["they are saved with the profile, and kept through every other change to it"] = function()
		local profile = AbilityKit.newProfile(BOOK)
		assert(profile.off == nil, "a new player has nothing switched off")
		profile.off = { shake = true }
		local loaded = AbilityKit.sanitize(BOOK, profile)
		assert(loaded.off and loaded.off.shake)
		local richer = AbilityKit.addCoins(loaded, 5)
		assert(richer and richer.off and richer.off.shake, "a Coins change keeps them")
		assert(AbilityKit.sanitize(BOOK, { off = "junk" }).off == nil)
	end,
	["the music switch is a setting (combat-cinematics plan, the Music control)"] = function()
		local changed, off = PlayerSettings.set(nil, "music", false)
		assert(changed and off and off.music == true)
	end,
	["the vibration switch is a setting (HUD area 1, plan section 6)"] = function()
		local changed, off = PlayerSettings.set(nil, "vibration", false)
		assert(changed and off and off.vibration == true)
	end,
}
