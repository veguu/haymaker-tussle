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
--   wake      planned as a few pieces left along the path; NOT BUILT: a smaller copy of the set-off read as the
--             same tuft three times, so a wake waits for a piece of its own.
-- Both are sized by the dash's charge (Core/MoveFxScale), like the dash's other effects.
--
-- HOW IT IS MADE: each kit's pieces are an artist's ORIGINAL effect, recoloured and resized (Fx/Pack/PackFx), not
-- emitters typed here.
--
-- BUILT SO FAR: NOTHING. No kit has a set yet, so every dash is the plain white one. Five sources for the
-- Bruiser's were tried and thrown away on 2026-12-06, each failed by the reviewer before the owner saw it:
--   1. grey stone chips and cream dust, typed here: the colour of the floor, the dash read as nobody's
--   2. glowing chips, typed here: head-high pale yellow lumps that popped out of existence
--   3. the fire streaks of the dash in Marcid's "Double Fire Slash", recoloured orange at half size: a slash's
--      thrown streak hanging at waist height, 4 to 7 studs long, louder than the white; it read as a fire kit
--   4. the orange and yellow sparks of the day2 file's "golden vow" aura (the owner: "try the day2 sparks"): the
--      right shape at last, thin spikes rooted on the floor and leaning back, but an aura's slow risers: they
--      sprouted in place and were biggest half a second in, after the body had gone; gold on a sand floor, hip
--      high, combed like bristles, and the wake was the same tuft twice more
--   5. the ground-hit sparks of Marcid's "Arrow Rain" (the owner: "Try Arrow Rain"), orange at two fifths: a
--      one-shot burst at last, biggest at once and gone in 0.4 s, but a scatter thrown ALL ROUND: loose flecks up
--      to head height and 4 to 5 studs out, no lean, no base, and still measuring yellow-gold on film although
--      recoloured orange (the glow lifts orange toward yellow)
-- What they taught: nothing in the library has the reference's silhouette (tongues rising from a bright base,
-- leaning one way), and no edit of size or colour gives a scatter, a streak or an aura that silhouette. The piece
-- needs an original, or a texture, that is already that shape. Measure height in studs and colour against
-- 255,140,30 on the first film, before anything else.

local Players = game:GetService("Players")

local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local DashDetailFx = {}

local FLOOR_REACH = 7 -- how far under the body a floor is looked for
local HEEL = 0.15 -- studs above the floor the spray leaves from: it is rooted on the floor
local BEHIND = 0.6 -- studs behind the body's middle: where the back foot pushes off
local LEAN = 30 -- degrees the rising pieces lean back from straight up

-- The pack effect (Fx/Pack/PackFx) of each kit that has one.
local SETS: { [string]: string } = {}

local function kitOf(character: Model): string?
	local player = Players:GetPlayerFromCharacter(character)
	local kit = if player then player:GetAttribute("HT_Kit") else character:GetAttribute("HT_Kit") -- a round's bot wears its kit on its body (DummyService)
	return if typeof(kit) == "string" then kit else nil
end

-- The pack's pieces rise along its own up, so facing a little upward leans that up back, away from the dash.
local function facing(ahead: Vector3): Vector3
	return (ahead + Vector3.yAxis * math.tan(math.rad(LEAN))).Unit
end

--- The kit's own pieces on a dash by `character`, setting off along `way` (flat). `scale`
--- is the dash's size (Core/MoveFxScale). `kit` is the kit to draw as; if nil it is the one the character's
--- player wears. Nothing for a kit with no set, or off the floor.
function DashDetailFx.play(
	character: Model,
	way: Vector3,
	_seconds: number,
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
end

return DashDetailFx
