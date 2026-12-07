--!strict
-- SwingSound - which ONE sound a swing makes, pure Luau.
--
-- The owner, 2026-12-07, "Yes, one swing": every swing plays one whole sound, never two layered whooshes (until then
-- every punch played the heavy woosh and the punch swing together, light jabs included: design/sound_moments.md,
-- finding 1). A punch of the string before its last is LIGHT. The string's last punch is HEAVY: the launching hit,
-- and a momentum punch, which the rules count as the last. Every swing that is not a plain left or right punch is
-- HEAVY too: the air shot ("Charged"), the uppercut, a dash punch's strike, a held skill's release.
-- FxController:Swing plays the sound; this only decides which.

local SwingSound = {}

export type Weight = "light" | "heavy"

-- The sides of the string's punches (Core/Combat.comboSwing). Any other side is a move or a skill.
local PUNCH_SIDES: { [string]: boolean } = { Left = true, Right = true }

--- The weight of a swing thrown from `side` at place `step` of a string `comboHits` long. `step` may be nil or 0
--- (a swing that is no step of the string: a move, a skill, an air punch the server sent without one).
function SwingSound.weight(side: string?, step: number?, comboHits: number): Weight
	if side ~= nil and not PUNCH_SIDES[side] then
		return "heavy"
	end
	if step ~= nil and step >= comboHits then
		return "heavy"
	end
	return "light"
end

return SwingSound
