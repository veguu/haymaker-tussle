--!strict
-- KoCall - the KO hit: everyone hears crit_hit on a hit the server predicts will carry a fighter off the arena
-- (Core/KoPredict; design/kill_mark_plan.md, the owner's "Predict at the hit", 2026-12-11). Starting values, mine,
-- to be set in play.

return {
	-- Studs past the oval's edge a launch must carry a body that does nothing, so a launch that only just reaches the
	-- rim doesn't call a knockout.
	Margin = 3,
	-- One call per victim per this many seconds, so a combo of hard launches plays one crit.
	Gap = 1,
}
