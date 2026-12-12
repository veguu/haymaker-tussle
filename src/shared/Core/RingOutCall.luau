--!strict
-- RingOutCall - when the ring-out sound plays (design/sound_ringout_plan.md, agreed by the owner 2026-12-11:
-- "Yes, all your picks").
--
-- The server's RingOut remote fires once per player who is out, and outs are settled in batches, so two players
-- knocked off together arrive in the same moment. The call is the round's big moment: it plays once for the
-- batch, not once per body. "knocked" and "fell" sound the same; a player who left plays nothing.

local RingOutCall = {}

--- True when this out should play the call. `lastAt` is when the call last played (nil: never), `gap` how long
--- after it the next out still counts as the same batch.
function RingOutCall.shouldPlay(cause: string?, now: number, lastAt: number?, gap: number): boolean
	if cause ~= "knocked" and cause ~= "fell" then
		return false
	end
	return lastAt == nil or now - lastAt >= gap
end

return RingOutCall
