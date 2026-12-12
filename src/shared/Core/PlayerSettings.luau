--!strict
-- PlayerSettings - the switches of the Settings page, as plain data. Every switch starts ON, so only the ones a player
-- turned off are kept: in their saved profile (AbilityKit.Profile.off), and as one line of text on the player
-- (HT_SettingsOff) for their own client to read.

local PlayerSettings = {}

export type Off = { [string]: boolean }

-- What can be switched off. Anything else in a save or a request is dropped.
local KNOWN: { [string]: boolean } = {
	roster = true,
	shake = true,
	flash = true,
	effects = true,
	cinematics = true, -- the round-end camera (design/combat-cinematics-plan.md M4, M5)
	music = true, -- the maps' themes (MapSounds' HT_Music group, muted by CinematicController)
	vibration = true, -- HUD area 1's pulses on TUSSLE! and knockouts (design/hud-area1-plan.md section 6, Q8)
}

--- The switched-off settings in `raw` (a save, or anything), with everything that isn't one left out. Nil for none.
function PlayerSettings.sanitize(raw: any): Off?
	if typeof(raw) ~= "table" then
		return nil
	end
	local off: Off = {}
	for id in KNOWN do
		if raw[id] == true then
			off[id] = true
		end
	end
	return if next(off) then off else nil
end

--- `off` with one switch changed; nil when that would change nothing, or it is not a switch. `off` itself is untouched.
function PlayerSettings.set(off: Off?, id: any, on: any): (boolean, Off?)
	if typeof(id) ~= "string" or not KNOWN[id] or typeof(on) ~= "boolean" then
		return false, off
	end
	local was = off ~= nil and off[id] == true
	if was == not on then
		return false, off
	end
	local nextOff: Off = if off then table.clone(off) else {}
	nextOff[id] = if on then nil else true
	return true, if next(nextOff) then nextOff else nil
end

--- As one line of text, for a player attribute.
function PlayerSettings.encode(off: Off?): string
	local ids = {}
	for id in off or {} do
		table.insert(ids, id)
	end
	table.sort(ids)
	return table.concat(ids, ",")
end

--- Back from that text.
function PlayerSettings.decode(text: any): Off
	local off: Off = {}
	if typeof(text) == "string" then
		for id in string.gmatch(text, "[^,]+") do
			if KNOWN[id] then
				off[id] = true
			end
		end
	end
	return off
end

return PlayerSettings
