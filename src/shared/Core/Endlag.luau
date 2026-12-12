--!strict
-- Endlag - recovery after every move, as plain maths with no Roblox instances (user, 2026-11-13: "give
-- endlag to all moves, so you can't just chain them"). The numbers are GameConfig.Endlag.
--
-- A fighter has one `busyUntil` time. While now is before it, no new move may START (a punch, the
-- launching kick, the Uppercut, the Cyclone, a dash, a blink, a jump). Running is untouched.
--
-- An ATTACK ("Punch", "Kick", "Uppercut", "Cyclone") locks from its press until its strike is over
-- (`lead`: its windup plus the active window) plus its Miss seconds. If it lands, that is cut to its
-- Hit seconds after the hit: landing is rewarded, whiffing punished.
-- Anything else ("Dash", "Blink") locks for its one number from the moment given.
--
-- The client (EndlagController) and the server (EndlagService) both keep a busyUntil on these rules;
-- the server's is the one that counts for attacks.

local Endlag = {}

export type Settings = {
	Enabled: boolean,
	Tolerance: number,
	[string]: any,
}

local ATTACKS = { Punch = true, Kick = true, Uppercut = true, Cyclone = true }

local function seconds(value: any): number
	if typeof(value) ~= "number" or value ~= value or value < 0 or value == math.huge then
		return 0
	end
	return value
end

--- Is this move an attack (one with Hit and Miss numbers)? With `cfg`, a move that isn't one of the
--- built-in four counts too if the settings give it a Miss number (a kit's attack skill).
function Endlag.isAttack(move: string, cfg: Settings?): boolean
	return ATTACKS[move] == true or (cfg ~= nil and cfg[move .. "Miss"] ~= nil)
end

--- The settings with `extra` numbers laid over them (Config/Abilities.Endlag: the kits' skills). A
--- new table; neither is changed. `extra` never switches endlag on or off or changes the tolerance.
function Endlag.with(cfg: Settings, extra: { [string]: number }?): Settings
	local merged = table.clone(cfg) :: any
	if extra then
		for name, value in extra do
			if name ~= "Enabled" and name ~= "Tolerance" and typeof(value) == "number" then
				merged[name] = value
			end
		end
	end
	return merged
end

--- The recovery a move owes once it's over: an attack's Miss (or Hit, with `hit`) seconds, anything
--- else's one number. 0 for a move with no setting, or with endlag off.
function Endlag.recovery(cfg: Settings, move: string, hit: boolean?): number
	if not cfg.Enabled then
		return 0
	end
	if Endlag.isAttack(move, cfg) then
		return seconds(cfg[move .. (if hit then "Hit" else "Miss")])
	end
	return seconds(cfg[move])
end

--- When a move started at `startAt` stops locking, assuming it hits nobody. `lead` is how long until
--- its strike is over (windup plus active window; 0 for a dash or blink). Never earlier than a lock
--- already running (`busyUntil`).
function Endlag.started(
	cfg: Settings,
	move: string,
	startAt: number,
	lead: number?,
	busyUntil: number?
): number
	local current = busyUntil or -math.huge
	if not cfg.Enabled then
		return current
	end
	return math.max(current, startAt + seconds(lead) + Endlag.recovery(cfg, move, false))
end

--- An attack landed at `hitAt`: its lock is cut to its Hit seconds from then. It only ever shortens
--- the lock, and never to before `hitAt` itself.
function Endlag.landed(cfg: Settings, move: string, busyUntil: number, hitAt: number): number
	if not cfg.Enabled or not Endlag.isAttack(move, cfg) then
		return busyUntil
	end
	return math.min(busyUntil, hitAt + Endlag.recovery(cfg, move, true))
end

--- Is this move a punch: any of the M1's punches (PunchLight, PunchFinisher, PunchMomentum, PunchCharged, the old
--- Punch) or the Uppercut? A punch's lock also holds back a jump and a block (`punchBusy`).
function Endlag.isPunch(move: any): boolean
	return type(move) == "string" and (string.sub(move, 1, 5) == "Punch" or move == "Uppercut")
end

--- Is a fighter still inside a PUNCH's lock at `now`? `move` is the move the lock is for. A jump and a block wait
--- for this, as a dash and the next punch always have (the owner, 2026-12-05: "Yes, make them wait"); a dash's
--- own lock, a slam's or a skill's does not hold them back.
function Endlag.punchBusy(
	cfg: Settings,
	move: any,
	busyUntil: number?,
	now: number,
	tolerance: number?
): boolean
	return Endlag.isPunch(move) and Endlag.busy(cfg, busyUntil, now, tolerance)
end

--- THE HIT-CONFIRM CANCEL (design/flow-plan.md, agreed 2026-12-06): may `wanted` cut a lock for `move` short? Only a
--- PUNCH's lock, only once that punch has LANDED, and only for the moves `cancels` names (Config/CombatConfig.Input.
--- HitCancels: "Dash", "Jump", "Skill"). A miss still waits its whole recovery out.
function Endlag.hitCancels(
	move: any,
	landed: boolean?,
	wanted: string?,
	cancels: { [string]: any }?
): boolean
	return landed == true
		and Endlag.isPunch(move)
		and wanted ~= nil
		and cancels ~= nil
		and cancels[wanted] == true
end

--- THE DASH'S END (design/flow-plan.md, rule C3; the owner, 2026-12-06): from this moment `wanted` may cut a plain dash
--- short, replacing the rest of its flight and its recovery. `share` of the dash's flight seconds (`flies`) after it
--- started (Config/CombatConfig.Input.DashEndCancels: "Skill", both kit skills). Nil when it never may: not a dash's
--- lock, a move the table doesn't name, or no flight known.
function Endlag.dashCancelAt(
	move: any,
	startAt: number?,
	flies: number?,
	wanted: string?,
	cancels: { [string]: any }?
): number?
	if move ~= "Dash" or startAt == nil or flies == nil or wanted == nil or cancels == nil then
		return nil
	end
	local share = cancels[wanted]
	if type(share) ~= "number" or share ~= share then
		return nil
	end
	return startAt + seconds(flies) * math.clamp(share, 0, 1)
end

--- Is a fighter still in endlag at `now`? `tolerance` is the slack the server gives a client's clock.
function Endlag.busy(cfg: Settings, busyUntil: number?, now: number, tolerance: number?): boolean
	if not cfg.Enabled or busyUntil == nil then
		return false
	end
	return now < busyUntil - seconds(tolerance)
end

-- THE CANCEL DECISION, ONE COPY FOR BOTH SIDES. The server (EndlagService) and the client (EndlagController) each keep
-- a fighter's lock, and both ask these, so a move the client lets through is never one the server turns down.

--- What a lock needs to be judged: the move it is for, whether that attack landed, when it started and, for a dash,
--- its flight seconds. `answerBy` (the client only): until when the server's word on whether this punch landed is
--- still expected.
export type Lock = {
	move: string?,
	landed: boolean?,
	startAt: number?,
	flies: number?,
	answerBy: number?,
}
--- The two cancel lists (Config/CombatConfig.Input): HitCancels, and DashEndCancels with each move's share of a flight.
export type Lists = { hit: { [string]: any }?, dashEnd: { [string]: any }? }

--- From when `wanted` may cut this lock short: -math.huge when a landed punch lets it through at once (hitCancels), a
--- plain dash's cut point for a move its list names (dashCancelAt), or nil when nothing lets it cut.
function Endlag.cutAt(lock: Lock?, wanted: string?, lists: Lists): number?
	if lock == nil or wanted == nil then
		return nil
	end
	if Endlag.hitCancels(lock.move, lock.landed, wanted, lists.hit) then
		return -math.huge
	end
	return Endlag.dashCancelAt(lock.move, lock.startAt, lock.flies, wanted, lists.dashEnd)
end

--- Does this lock let `wanted` cut it at `now`? `tolerance` is the server's slack, as for `busy`.
function Endlag.cuts(
	lock: Lock?,
	wanted: string?,
	lists: Lists,
	now: number,
	tolerance: number?
): boolean
	local at = Endlag.cutAt(lock, wanted, lists)
	return at ~= nil and now + seconds(tolerance) >= at
end

--- Is a fighter too busy at `now` to start `wanted`? As `busy`, except where the lock lets that move cut it.
function Endlag.busyFor(
	cfg: Settings,
	busyUntil: number?,
	lock: Lock?,
	wanted: string?,
	lists: Lists,
	now: number,
	tolerance: number?
): boolean
	if Endlag.cuts(lock, wanted, lists, now, tolerance) then
		return false
	end
	return Endlag.busy(cfg, busyUntil, now, tolerance)
end

--- WAITING FOR THE ANSWER (the client only): should a press of `wanted` that the lock turns down right now be held
--- instead of dropped? Yes while the server's answer to the punch is still expected (`answerBy`) and a hit would let
--- `wanted` cut it. The player reacts to the contact this screen shows, which comes before the server's "hit"; a press
--- in between was thrown away (Studio, 2026-12-06). Once the answer is in, the press is judged as usual.
function Endlag.holdsForAnswer(lock: Lock?, wanted: string?, lists: Lists, now: number): boolean
	return lock ~= nil
		and lock.answerBy ~= nil
		and now <= lock.answerBy
		and lock.landed ~= true
		and Endlag.hitCancels(lock.move, true, wanted, lists.hit)
end

--- From when `wanted` may start, as far as the lock goes: the earlier of its cut point and the lock's end; -math.huge
--- when nothing holds it.
function Endlag.freeAt(
	cfg: Settings,
	busyUntil: number?,
	lock: Lock?,
	wanted: string?,
	lists: Lists
): number
	local ends = if cfg.Enabled and busyUntil ~= nil then busyUntil else -math.huge
	local at = Endlag.cutAt(lock, wanted, lists)
	return if at ~= nil then math.min(at, ends) else ends
end

return Endlag
