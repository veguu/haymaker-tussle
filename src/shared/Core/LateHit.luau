--!strict
-- LateHit - which swing a hit confirmation belongs to, as plain logic with no Roblox instances.
--
-- A fighter's hit is drawn in the look of the swing that landed (Fx/M1/M1Play: its layers, its cut direction). The
-- server's confirmation can arrive late, after the fighter has already started the NEXT punch of the chain, and then
-- the latest swing is the wrong one: hit 3 was drawn with hit 4's cut. Both the swing and the confirmation carry the
-- chain step, so a confirmation whose step is not the latest swing's, but is the one before it, belongs to that one.
-- Anything unsure keeps the latest swing, which is what was always done. Specs: tests/LateHit.spec.luau.

local LateHit = {}

--- Whether a confirmation for chain step `step` belongs to the swing BEFORE the fighter's latest one.
--- `latestStep`, `previousStep`: the steps those two swings were thrown as (nil when not known: not a chain punch).
--- `sinceStrike`: seconds since the previous swing reached its strike (nil: it never did, so it cannot have landed).
--- `window`: how late a confirmation may be and still be for it.
function LateHit.previous(
	latestStep: number?,
	previousStep: number?,
	sinceStrike: number?,
	step: number?,
	window: number
): boolean
	if step == nil or previousStep == nil or sinceStrike == nil then
		return false
	end
	if latestStep == step then
		return false -- the latest swing is this step: the usual case, and a repeated step (a new chain) stays with it
	end
	return previousStep == step and sinceStrike >= 0 and sinceStrike <= window
end

return LateHit
