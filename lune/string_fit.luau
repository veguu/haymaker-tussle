--!nocheck
-- How each kit's M1 string clips fit the punch startups (design/cooldowns-plan.md piece 4, 2026-12-06). An M1 clip plays
-- at min(strike / windup, Punch.FistSpeedMax) of its drawn speed (AnimController.PlaySwing), so a clip whose fist lands
-- before the startup is SLOWED to land on the hit, and one that lands after it plays as drawn and its fist arrives late.
-- For each kit and each of the four hits: the clip's strike time, the windup at the old and the new timings, and what
-- that does to the clip (its speed, or how late its fist is).
--   lune run lune/string_fit
local CombatConfig = require("../src/shared/Config/CombatConfig")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")
local sources = {
	require("../src/shared/Config/AnimClips"),
	require("../src/shared/Config/AnimClipsBoxer"),
	require("../src/shared/Config/AnimClipsBoxerPunches"),
	require("../src/shared/Config/AnimClipsKitStyles"),
}

local function clip(name)
	for _, source in sources do
		if type(source) == "table" and type(source[name]) == "table" then
			return source[name]
		end
	end
	return nil
end

local OLD = { Light = 0.1, Finisher = 0.18 }
local PREFIX = {
	Boxer = { "JabLeft", "JabRight", "BoxHookLeft", "StraightRight" },
	Inferno = "Inf",
	Frost = "Frs",
	Tempest = "Tmp",
	Trickster = "Trk",
	Beast = "Bst",
	Dragon = "Drg",
	Bruiser = "Brz",
}
-- the classes the elemental kits play as (Config/CombatConfig.Classes); the Boxer is the Brawler
local CLASS = { Boxer = "Brawler" }

local function describe(strike, windup)
	local speed = math.min(strike / windup, CombatConfig.Punch.FistSpeedMax)
	if speed < 1 then
		return string.format("slowed to %.2fx", speed)
	elseif strike > windup + 1e-6 then
		return string.format("fist %.3f s late", strike - windup)
	end
	return "on time"
end

for _, kit in { "Boxer", "Inferno", "Frost", "Tempest", "Trickster", "Beast", "Dragon", "Bruiser" } do
	local class = Moves.class(CombatConfig.Classes, CLASS[kit] or kit)
	local names = PREFIX[kit]
	for step = 1, 4 do
		local name = if type(names) == "table" then names[step] else `{names}Hit{step}`
		local data = clip(name)
		local timing = HitRules.timing(CombatConfig.Timing, "chain", step, 4, 0)
		local pace = HitRules.pace(class, "chain", false, step)
		local key = if step == 4 then "Finisher" else "Light"
		local oldPace = pace
		if kit == "Inferno" and step == 4 then
			oldPace = 1.3 -- its StepWindup before 2026-12-06
		end
		local before = OLD[key] * oldPace
		local after = timing.startup * pace
		if data and type(data.strike) == "number" then
			-- the elemental kits' keyed clips count frames at 60 a second (Shared/KitClipBake); the others are in seconds
			local strike = if data.strike >= 1 then data.strike / 60 else data.strike
			data = { strike = strike }
			print(
				string.format(
					"%-9s hit %d %-14s strike %.3f | before %.3f: %-16s | now %.3f: %s",
					kit,
					step,
					name,
					data.strike,
					before,
					describe(data.strike, before),
					after,
					describe(data.strike, after)
				)
			)
		else
			print(string.format("%-9s hit %d %-14s no strike time found", kit, step, name))
		end
	end
end
