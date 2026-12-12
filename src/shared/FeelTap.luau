--!strict
-- FeelTap - the one line other scripts use to tell the feel recorder that something happened
-- (design/combat-feel-plan.md). Client: FeelLogController listens. Server: FeelLogService listens.
--
-- Nothing here is a game rule. With nobody listening, `note` does nothing, and a caller that would have to build a
-- table first checks `FeelTap.on` so that costs nothing either:
--
--     if FeelTap.on then FeelTap.note("punch", { act = "blocked", why = "stunned" }) end
--
-- A fault in the listener is swallowed here, so the recorder can never stop a punch.

local FeelTap = {
	on = false, -- is anyone listening? Read it; only `listen` sets it.
}

local sink: ((kind: string, data: any) -> ())? = nil

--- Start listening (a function taking the kind and its details), or stop (nil).
function FeelTap.listen(listener: ((kind: string, data: any) -> ())?)
	sink = listener
	FeelTap.on = listener ~= nil
end

--- Something happened. `kind` is a short name; `data` a small table of plain values (no Instances: names instead).
function FeelTap.note(kind: string, data: any)
	local to = sink
	if to then
		pcall(to, kind, data)
	end
end

return FeelTap
