--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The admin panel's Feel tab (design/feel-panel-plan.md): values are clamped, bad text and people without the panel are
-- refused, and untouched it changes nothing. Checked against the real numbers.
local Admin = require("../src/shared/Core/Admin")
local AdminConfig = require("../src/shared/Config/Admin")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local GameConfig = require("../src/shared/Config/GameConfig")
local Endlag = require("../src/shared/Core/Endlag")
local Feel = require("../src/shared/Core/Feel")
local FeelConfig = require("../src/shared/Config/Feel")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")

local CFG: any = FeelConfig
local combat: any = CombatConfig

-- Its own copy: the other specs read GameConfig as it is generated.
local function copyOf(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local made = {}
	for key, held in value do
		made[key] = copyOf(held)
	end
	return made
end
local game_: any = copyOf(GameConfig)
CombatConfig.applyOverrides(game_)
local DEFAULTS = Feel.read(CFG, combat)

-- Every number in a config, as one text (the weak tables of copies left out).
local function snapshot(value: any, skip: any?): string
	if type(value) ~= "table" then
		return tostring(value)
	end
	local keys = {}
	for key in value do
		if value[key] ~= skip then
			table.insert(keys, tostring(key))
		end
	end
	table.sort(keys)
	local words = {}
	for _, key in keys do
		local held = value[key]
		if held == nil then
			held = value[tonumber(key)]
		end
		table.insert(words, `{key}:{snapshot(held, skip)}`)
	end
	return `\{{table.concat(words, ",")}}`
end

local function back()
	Feel.apply(CFG, combat, game_, DEFAULTS, {})
end

return {
	["every slider is a real number in the config, and the game's own value is on it"] = function()
		local items = Feel.items(CFG)
		-- the plan's fifteen, and four from 2026-12-05: the dash's on-the-clock switch, the knock lock's speed,
		-- whether a punch holds back a jump and a block, and the beat before a launch; and seven from 2026-12-06
		-- (design/cooldowns-plan.md): the miss's recovery, the last hit's startup and recovery, the string rest, the dash's
		-- cooldown and endlag, and free practice's no-cooldowns switch; and six from 2026-12-07 (design/push-dash-plan.md):
		-- the push dash's switch, push, top, push from rest, drag and extra drag at speed
		assert(#items == 35, `{#items} sliders`)
		for _, item in items do
			local value = DEFAULTS[item.path]
			assert(type(value) == "number", item.path)
			assert(math.abs(Feel.clamp(item, value) :: number - value) < 1e-6, item.path)
			for _, also in item.also or {} do
				assert(
					math.abs(DEFAULTS[also[1]] - (value + also[2])) < 1e-6,
					`{also[1]} must start {also[2]} above {item.path}`
				)
			end
		end
	end,

	["untouched, nothing changes"] = function()
		local before = snapshot(combat, combat.Copies) .. snapshot(game_)
		back()
		assert(snapshot(combat, combat.Copies) .. snapshot(game_) == before)
		assert(
			combat.Punch.FistSpeedMax == 1 and combat.Punch.HitShake == 0,
			"the new two start off"
		)
	end,

	["values are brought inside the slider's range, and onto its step"] = function()
		for _, item in Feel.items(CFG) do
			assert(Feel.clamp(item, 1e9) == item.max, item.path)
			assert(Feel.clamp(item, -1e9) == item.min, item.path)
			assert(Feel.clamp(item, 0 / 0) == nil and Feel.clamp(item, math.huge) == nil)
			assert(Feel.clamp(item, "5") == nil and Feel.clamp(item, nil) == nil)
		end
		local set =
			Feel.parse(CFG, DEFAULTS, "Dash.BurstBase=99999 Timing.Light.Startup=0.0833") :: any
		assert(set["Dash.BurstBase"] == 110)
		assert(set["Timing.Light.Startup"] == 0.08)
	end,

	["bad text is refused whole"] = function()
		for _, text in
			{
				"Dash.TapSeconds=0",
				"Punch.SpeedTrustCap=9999",
				"Dash.BurstBase",
				"Dash.BurstBase=nan",
				"Dash.BurstBase=1.2.3",
				"Dash.BurstBase=80 Dash.BurstBase=90",
				"Dash.BurstBase=80 print(1)",
				"__index=1",
				string.rep("Dash.BurstBase=80 ", 100),
			}
		do
			local set, why = Feel.parse(CFG, DEFAULTS, text)
			assert(set == nil and why ~= "", text)
		end
		assert(Feel.parse(CFG, DEFAULTS, 5) == nil)
		assert(Feel.parse(CFG, DEFAULTS, nil) == nil)
	end,

	["only the admin panel's own people can send a set, as one text"] = function()
		local admin: any = AdminConfig
		assert(not Admin.allowed(admin, 1, false), "a stranger has no panel, so no Feel tab")
		assert(Admin.allowed(admin, admin.UserIds[1], false))
		assert(Admin.check(admin, "feel.set", "Dash.BurstBase=80", 1))
		assert(Admin.check(admin, "feel.set", "", 1))
		assert(not (Admin.check(admin, "feel.set", 5, 1)))
		assert(not (Admin.check(admin, "feel.set", { "Dash.BurstBase=80" }, 1)))
		assert(not (Admin.check(admin, "feel.set", "Dash.BurstBase=80", 2)))
		assert(not (Admin.check(admin, "feel.set", nil, 0)))
		assert(not (Admin.check(admin, "feel.set", string.rep("a", 5000), 1)))
	end,

	["a public server is refused, Studio and a private one aren't"] = function()
		assert(Feel.placeAllowed(true, 0))
		assert(Feel.placeAllowed(false, 12345))
		assert(not Feel.placeAllowed(false, 0))
		assert(not Feel.placeAllowed(false, nil))
	end,

	["a copied set loads back as the same numbers"] = function()
		local set: any = {}
		for _, item in Feel.items(CFG) do
			set[item.path] = if DEFAULTS[item.path] == item.max then item.min else item.max
		end
		local text = Feel.format(CFG, set, "snappy one")
		assert(#text <= CFG.MaxText, `{#text} characters`)
		local again, name = Feel.parse(CFG, DEFAULTS, text)
		assert(again and name == "snappy one", name)
		assert(Feel.format(CFG, again :: any) == Feel.format(CFG, set))
		-- the name can't break the line, and no name is fine
		local odd = Feel.format(CFG, { ["Dash.BurstBase"] = 80 }, 'a"b=c\n')
		assert((Feel.parse(CFG, DEFAULTS, odd) :: any)["Dash.BurstBase"] == 80, odd)
		assert((Feel.parse(CFG, DEFAULTS, Feel.format(CFG, {}, "")) :: any) ~= nil)
	end,

	["the next punch and the next dash use the new numbers, and reset puts them back"] = function()
		local endlag = Endlag.with(game_.Endlag, {})
		combat.Copies.Endlag[endlag] = true
		local mover = CombatConfig.movementSettings(game_.Movement)
		local set = Feel.parse(
			CFG,
			DEFAULTS,
			"Timing.Light.Startup=0.2 Timing.Light.Recovery=0.3 Dash.BurstBase=100 Movement.Acceleration=90 Overrides.Punch.BufferSeconds=0.2 Overrides.Animation.HitStopMin=0.1"
		) :: any
		Feel.apply(CFG, combat, game_, DEFAULTS, set)
		assert(HitRules.timing(combat.Timing, "chain", 1, 4).startup == 0.2)
		assert(Endlag.recovery(endlag, "PunchLight", true) == 0.3)
		assert(
			Endlag.recovery(game_.Endlag, "PunchLight", false) == 0.22,
			"a miss keeps its own recovery (Timing.Light.RecoveryMiss)"
		)
		assert(Moves.burstSpeed(combat.Dash, 0) == 100)
		assert(mover.Acceleration == 90)
		assert(game_.Punch.BufferSeconds == 0.2)
		assert(math.abs(game_.Animation.HitStopMax - 0.14) < 1e-6, "strong hits keep their extra")
		back()
		assert(HitRules.timing(combat.Timing, "chain", 1, 4).startup == 0.12)
		assert(Endlag.recovery(endlag, "PunchLight", true) == 0.18)
		assert(Moves.burstSpeed(combat.Dash, 0) == 70 and mover.Acceleration == 45)
		assert(game_.Punch.BufferSeconds == 0.15 and game_.Animation.HitStopMax == 0.09) -- (0.12 until the flow plan)
	end,

	["the combo line: fine today, and it says when a string breaks"] = function()
		local brawler = combat.Classes.Brawler
		local state, spare = Feel.combo(CFG, combat, brawler)
		assert(state == "ok" and math.abs(spare - 0.09) < 0.001, `{state} {spare}`)
		for _, kit in { "Inferno", "Frost", "Tempest", "Trickster", "Beast", "Dragon", "Bruiser" } do
			assert(Feel.combo(CFG, combat, combat.Classes[kit]) == "ok", kit)
		end
		Feel.apply(CFG, combat, game_, DEFAULTS, { ["Timing.Light.Recovery"] = 0.3 })
		assert(Feel.combo(CFG, combat, brawler) == "escape")
		back()
	end,

	["which saved set is playing"] = function()
		assert(Feel.slotOf("x", "x", "y") == "A")
		assert(Feel.slotOf("y", "x", "y") == "B")
		assert(Feel.slotOf("z", "x", "y") == nil)
		assert(Feel.slotOf("", nil, nil) == nil)
		assert(Feel.slotOf("", "", "y") == "A", "the game's own numbers can be a saved set")
	end,
}
