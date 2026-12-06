--!strict
-- DashDetailFx - the small coloured pieces that make one kit's dash its own. Decoration on this client only.
--
-- WHY. Every dash draws the same white things (the shockwave, the wind lines, the floor ring), and the owner
-- ruled, 2026-12-06, that those stay white for everyone: "shockwaves should always be the same color, white. what
-- seperates each dash should not be recoloring the shockwaves but by different colored additional effects like
-- sparks, dust, anything detail". This module is those additional effects, one set per kit.
--
-- THE SHAPE, the same for every kit, from the owner's foot picture of 2026-11-25
-- (study/combat/03-speed-and-hitbox/data/run_fx_refs/foot_ref_blue_spikes.png: pieces rising off the back foot
-- and leaning back). Which material each kit sheds, and the split below, are Claude's design, agreed as a plan:
--   set-off   where the dash begins, a short spray of the kit's material leaves the back foot, up and back. It
--             stays where the dash began, so the body is seen to leave it.
--   wake      along the path, a smaller spray or two left behind the body. The quieter of the two.
-- Both are sized by the dash's charge (Core/MoveFxScale), like the dash's other effects.
--
-- HOW IT IS MADE: each kit's pieces are an artist's ORIGINAL effect, recoloured and resized (Fx/Pack/PackFx), not
-- emitters typed here.
--
-- BUILT SO FAR: NOTHING. No kit has a set yet, so every dash is the plain white one. Four builds of the Bruiser's
-- were thrown away on 2026-12-06, each failed by the reviewer before the owner saw it:
--   1. grey stone chips and cream dust, typed here: the colour of the floor, the dash read as nobody's
--   2. glowing chips, typed here: head-high pale yellow lumps that popped out of existence
--   3. the fire streaks of the dash in Marcid's "Double Fire Slash", recoloured orange at half size: a slash's
--      thrown streak hanging at waist height, 4 to 7 studs long, louder than the white; it read as a fire kit
--   4. the orange and yellow sparks of the day2 file's "golden vow" aura (the owner: "try the day2 sparks"): the
--      right shape at last, thin spikes rooted on the floor and leaning back, but an aura's slow risers: they
--      sprouted in place and were biggest half a second in, after the body had gone; gold on a sand floor, hip
--      high, combed like bristles, and the wake was the same tuft twice more
-- What the next one must be from its first take: a ONE-SHOT burst off a surface (biggest in its first frames,
-- then decaying), in the Quake orange, fanned and uneven, knee high, with a wake that is a different and smaller
-- thing than the set-off.

local Players = game:GetService("Players")

local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local DashDetailFx = {}

local FLOOR_REACH = 7 -- how far under the body a floor is looked for
local HEEL = 0.15 -- studs above the floor the spray leaves from: it is rooted on the floor
local BEHIND = 0.6 -- studs behind the body's middle: where the back foot pushes off
local LEAN = 30 -- degrees the rising pieces lean back from straight up
local WAKE_DROPS = 2 -- how many smaller sprays the body leaves along one dash
local WAKE_SIZE = 0.55 -- of the set-off's

-- The pack effect (Fx/Pack/PackFx) of each kit that has one.
local SETS: { [string]: string } = {}

local function kitOf(character: Model): string?
	local player = Players:GetPlayerFromCharacter(character)
	local kit = player and player:GetAttribute("HT_Kit")
	return if typeof(kit) == "string" then kit else nil
end

-- The pack's pieces rise along its own up, so facing a little upward leans that up back, away from the dash.
local function facing(ahead: Vector3): Vector3
	return (ahead + Vector3.yAxis * math.tan(math.rad(LEAN))).Unit
end

--- The kit's own pieces on a dash by `character`, setting off along `way` (flat) and lasting `seconds`. `scale`
--- is the dash's size (Core/MoveFxScale). `kit` is the kit to draw as; if nil it is the one the character's
--- player wears. Nothing for a kit with no set, or off the floor.
function DashDetailFx.play(
	character: Model,
	way: Vector3,
	seconds: number,
	scale: number,
	kit: string?
)
	local wears = kit or kitOf(character)
	local effect = wears and SETS[wears]
	local root = character:FindFirstChild("HumanoidRootPart")
	if not effect or not root or not root:IsA("BasePart") or way.Magnitude < 0.01 then
		return
	end
	local ahead = way.Unit
	local from = FxKit.floorUnder(root.Position, FLOOR_REACH)
	if from then
		PackFx.play(effect, from + Vector3.yAxis * HEEL - ahead * BEHIND, scale, facing(ahead))
	end
	for drop = 1, WAKE_DROPS do
		task.delay(seconds * drop / (WAKE_DROPS + 1), function()
			if not root.Parent then
				return
			end
			local under = FxKit.floorUnder(root.Position, FLOOR_REACH)
			if under then
				PackFx.play(
					effect,
					under + Vector3.yAxis * HEEL - ahead * BEHIND,
					scale * WAKE_SIZE,
					facing(ahead)
				)
			end
		end)
	end
end

return DashDetailFx
