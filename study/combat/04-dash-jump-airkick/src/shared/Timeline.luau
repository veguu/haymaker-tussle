--!strict
-- Timeline - one fighter's punch phases as plain maths, no Instances. The server's copy is the one that counts;
-- the client runs the same rules to predict its own windup.
--
--   idle -> startup -> active -> recovery (hit | miss) -> idle
--                 \-> cancelled (any hit in startup; a punch near-tie within TradeGrace counts as thrown)
--
-- Every transition happens at its scheduled time, not at the frame that notices it, so results never depend
-- on the frame rate. Each punch copies the phase lengths it started with, so flipping a preset mid-punch can't
-- bend a punch already in flight.

local Timeline = {}

export type Phase = "idle" | "startup" | "active" | "recovery"
export type Outcome = "hit" | "miss" | "cancelled" | "trade"

export type State = {
	phase: Phase,
	punchId: number,
	startAt: number,
	activeAt: number,
	activeEnd: number,
	readyAt: number,
	outcome: Outcome?,
	bufferedAt: number?,
}

export type Event = {
	kind: "start" | "active" | "miss" | "ready",
	at: number,
	punchId: number,
	buffered: boolean?,
}

-- The fields of Config.Punch the timeline reads.
export type Settings = {
	Startup: number,
	Active: number,
	HitRecovery: number,
	MissRecovery: number,
	Buffer: number,
	TradeGrace: number,
	CancelLockout: number?,
	[string]: any,
}

function Timeline.new(): State
	return {
		phase = "idle",
		punchId = 0,
		startAt = -math.huge,
		activeAt = -math.huge,
		activeEnd = -math.huge,
		readyAt = -math.huge,
		outcome = nil,
		bufferedAt = nil,
	}
end

local function begin(cfg: Settings, s: State, at: number)
	s.phase = "startup"
	s.punchId += 1
	s.startAt = at
	s.activeAt = at + cfg.Startup
	s.activeEnd = s.activeAt + cfg.Active
	-- Until it lands, a punch is assumed to miss.
	s.readyAt = s.activeEnd + cfg.MissRecovery
	s.outcome = nil
	s.bufferedAt = nil
end

--- When this fighter could start a new punch, assuming the current one misses.
function Timeline.readyAt(s: State): number
	return if s.phase == "idle" then -math.huge else s.readyAt
end

--- Runs every transition due by `now`, in order, and returns them. A buffered press is thrown at the exact
--- moment the fighter becomes ready, however late the frame that notices it.
function Timeline.advance(cfg: Settings, s: State, now: number): { Event }
	local events: { Event } = {}
	while true do
		if s.phase == "startup" and now >= s.activeAt then
			s.phase = "active"
			table.insert(events, { kind = "active", at = s.activeAt, punchId = s.punchId })
		elseif s.phase == "active" and now >= s.activeEnd then
			s.phase = "recovery"
			s.outcome = "miss"
			s.readyAt = s.activeEnd + cfg.MissRecovery
			table.insert(events, { kind = "miss", at = s.activeEnd, punchId = s.punchId })
		elseif s.phase == "recovery" and now >= s.readyAt then
			local readyAt = s.readyAt
			local buffered = s.bufferedAt
			s.phase = "idle"
			table.insert(events, { kind = "ready", at = readyAt, punchId = s.punchId })
			if buffered ~= nil and readyAt - buffered <= cfg.Buffer + 1e-9 then
				begin(cfg, s, readyAt)
				table.insert(
					events,
					{ kind = "start", at = readyAt, punchId = s.punchId, buffered = true }
				)
			end
			s.bufferedAt = nil
		else
			break
		end
	end
	return events
end

export type PressResult = "started" | "buffered" | "refused"

--- The player pressed punch at `now`. Call `advance` up to `now` first. Starts a punch when idle, remembers
--- the press when the fighter will be ready within Buffer, and otherwise refuses. A second press while one is
--- already remembered changes nothing, so a buffered punch never comes out twice.
function Timeline.press(cfg: Settings, s: State, now: number): PressResult
	if s.phase == "idle" then
		begin(cfg, s, now)
		return "started"
	end
	if s.phase == "recovery" and s.readyAt - now <= cfg.Buffer + 1e-9 then
		if s.bufferedAt == nil then
			s.bufferedAt = now
		end
		return "buffered"
	end
	return "refused"
end

--- This fighter's punch connected at `at` (it must be active, or a trade's near-tie startup).
function Timeline.land(cfg: Settings, s: State, at: number, outcome: Outcome?)
	s.phase = "recovery"
	s.outcome = outcome or "hit"
	s.readyAt = at + cfg.HitRecovery
end

export type StruckResult = "cancelled" | "throwing" | "none"

--- This fighter was hit at `at` by a punch or a hazard. Returns:
---  "cancelled": it was winding up, so its punch is gone (any remembered press too).
---  "throwing": its punch is being thrown and can't be cancelled. A punch hit counts a windup whose throw was
---              due within TradeGrace as thrown already (a near-tie); a hazard never gets that grace.
---  "none": it wasn't punching.
function Timeline.struck(
	cfg: Settings,
	s: State,
	at: number,
	kind: "punch" | "hazard"
): StruckResult
	if s.phase == "startup" then
		if kind == "punch" and s.activeAt - at <= cfg.TradeGrace + 1e-9 then
			return "throwing"
		end
		-- Piece 2 (User rule): a cancelled windup leaves a short punch lockout (CancelLockout, about the miss
		-- recovery), so the faster hit wins the exchange. A press near its end buffers like any recovery.
		s.phase = "recovery"
		s.outcome = "cancelled"
		s.readyAt = at + (cfg.CancelLockout or 0)
		s.bufferedAt = nil
		return "cancelled"
	elseif s.phase == "active" then
		return "throwing"
	end
	return "none"
end

export type ContactResult = "hit" | "trade"

--- The attacker's active punch reached the target at `at`. `targetReachesBack` says whether the target's own
--- hitbox, at this same moment, contains the attacker. Returns:
---  "trade" when the target's punch is thrown (or a near-tie) and reaches back: both land.
---  "hit" otherwise, with what happened to the target's punch ("cancelled", "throwing" or "none"). A target
---  still "throwing" keeps its punch; if that lands later it is its own hit, not a trade.
function Timeline.contact(
	cfg: Settings,
	attacker: State,
	target: State,
	at: number,
	targetReachesBack: boolean
): (ContactResult, StruckResult)
	local status = Timeline.struck(cfg, target, at, "punch")
	if status == "throwing" and targetReachesBack then
		Timeline.land(cfg, attacker, at, "trade")
		Timeline.land(cfg, target, at, "trade")
		return "trade", status
	end
	Timeline.land(cfg, attacker, at, "hit")
	return "hit", status
end

--- True while this fighter's hitbox is live at `at`.
function Timeline.isActive(s: State, at: number): boolean
	return s.phase == "active" and at >= s.activeAt and at <= s.activeEnd
end

return Timeline
