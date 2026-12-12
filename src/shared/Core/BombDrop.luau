--!strict
-- BombDrop - where the Trickster's bombs are and when they go off (design/kits/plans_v2/trickster_bombs_plan_v1.md,
-- sections 0 and 2), pure Luau. The Roll drops its bombs where it set off; the server hits from their blasts and every
-- client draws them, so both read this one rule and a bomb goes off where it is drawn.
--
-- The owner, 2026-12-11: "round bombs", "three the same", "0.15 is fine" (the spacing). Real bombs fall: they leave a
-- hand low by the hip, drop to the floor under the take-off point, bounce once and sit; in the air they fall to the
-- floor below, and over the void they keep falling and go off wherever they are. Each fuse burns at one speed, so a
-- fuse's laid length is how long its bomb has left: the shortest goes first.

local BombDrop = {}

export type Numbers = {
	Startup: number,
	Fuse: number,
	Pops: number,
	PopSeconds: number,
	Bombs: {
		Release: number,
		HandBelowRoot: number,
		Bounce: number,
		FloorReach: number,
		CentreUp: number,
		Size: number,
		Spacing: number,
		FuseSpeed: number,
	},
}

--- Seconds after the press that bomb `index` (1 first) goes off: the first Fuse after the startup, then one every
--- PopSeconds.
function BombDrop.bangAt(numbers: Numbers, index: number): number
	return numbers.Startup + numbers.Fuse + (index - 1) * numbers.PopSeconds
end

--- How far above its floor a bomb's bottom is, `t` seconds after it left a hand `dropFrom` studs above that floor:
--- falling under `gravity`, one bounce `bounce` studs high, then still on the floor. Never below 0.
function BombDrop.height(dropFrom: number, bounce: number, gravity: number, t: number): number
	if t <= 0 then
		return math.max(dropFrom, 0)
	end
	local start = math.max(dropFrom, 0)
	local landed = math.sqrt(2 * start / gravity)
	if t < landed then
		return start - gravity * t * t / 2
	end
	if bounce <= 0 then
		return 0
	end
	local up = math.sqrt(2 * gravity * bounce)
	local since = t - landed
	if since >= 2 * up / gravity then
		return 0
	end
	return math.max(up * since - gravity * since * since / 2, 0)
end

--- How far a bomb with no floor under it has fallen `t` seconds after it left the hand.
function BombDrop.fallen(gravity: number, t: number): number
	return if t > 0 then gravity * t * t / 2 else 0
end

--- The height (Y) of a bomb's bottom `t` seconds after the press, for a roll that set off with its root at
--- `fromY`. `floorY`: the floor under the take-off point (nil over the void).
function BombDrop.bottomY(
	numbers: Numbers,
	fromY: number,
	floorY: number?,
	gravity: number,
	t: number
): number
	local bombs = numbers.Bombs
	local hand = fromY - bombs.HandBelowRoot
	local since = t - bombs.Release
	if floorY == nil then
		return hand - BombDrop.fallen(gravity, since)
	end
	-- (a hand already under the floor, on a slope: the bomb starts on the floor)
	return floorY + BombDrop.height(hand - floorY, bombs.Bounce, gravity, since)
end

--- The middle of bomb `index`'s blast (its Y; the X and Z are the take-off point's), where the server measures who
--- it reaches from: CentreUp over the bomb's bottom when it goes off.
function BombDrop.blastY(
	numbers: Numbers,
	index: number,
	fromY: number,
	floorY: number?,
	gravity: number
): number
	return BombDrop.bottomY(numbers, fromY, floorY, gravity, BombDrop.bangAt(numbers, index))
		+ numbers.Bombs.CentreUp
end

--- How far bomb `index` sits from the row's middle, across the roll (studs; negative to the left). The look only.
function BombDrop.across(numbers: Numbers, index: number): number
	return (index - (numbers.Pops + 1) / 2) * numbers.Bombs.Spacing
end

--- The length of bomb `index`'s fuse `t` seconds after the press: laid long enough to burn down exactly at its bang,
--- burning from the moment the bomb leaves the hand. 0 once it has gone off.
function BombDrop.fuseLeft(numbers: Numbers, index: number, t: number): number
	local bombs = numbers.Bombs
	local left = bombs.FuseSpeed * (BombDrop.bangAt(numbers, index) - math.max(t, bombs.Release))
	return math.max(left, 0)
end

return BombDrop
