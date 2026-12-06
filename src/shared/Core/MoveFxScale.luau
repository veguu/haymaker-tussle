--!strict
-- MoveFxScale - how big and how visible a movement effect is, from the speed or power of the movement that
-- made it. A slow step gets a small faint effect, a fast or fully charged one a big plain one; nothing in
-- between jumps. Pure numbers: the effect modules do the drawing.

local MoveFxScale = {}

export type Config = {
	SlowSpeed: number,
	FastSpeed: number,
	SmallSize: number,
	BigSize: number,
	FaintShow: number,
	FullShow: number,
}

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

--- Size and visibility for `share`, 0 (the weakest movement) to 1 (the strongest). Anything else, a number
--- that is not a number included, is taken as the nearest end.
function MoveFxScale.ofShare(cfg: Config, share: number): (number, number)
	local t = if share ~= share then 0 else math.clamp(share, 0, 1)
	return lerp(cfg.SmallSize, cfg.BigSize, t), lerp(cfg.FaintShow, cfg.FullShow, t)
end

--- Size and visibility for a body moving at `speed` studs a second.
function MoveFxScale.ofSpeed(cfg: Config, speed: number): (number, number)
	local span = cfg.FastSpeed - cfg.SlowSpeed
	if span <= 0 then
		return MoveFxScale.ofShare(cfg, if speed >= cfg.FastSpeed then 1 else 0)
	end
	return MoveFxScale.ofShare(cfg, (speed - cfg.SlowSpeed) / span)
end

return MoveFxScale
