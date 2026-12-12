--!strict
-- BotLooks - which look, shirt, skin and name the Nth bot of a round has (Config/BotLooks), as plain maths.

local BotLooks = {}

export type Look = {
	id: string, -- the look
	shirt: string, -- the shirt's id
	colour: { number }, -- its colour
	skin: { number },
	name: string,
	number: number, -- which bot of the dealing this is (deal's n)
}

--- The bot numbered `n` (1, 2, 3 ...). Looks go round in order; shirts and skins step at their own rates, so any 24 in a
--- row are 24 different pairs of look and shirt, three of each colour and never two of one look side by side.
function BotLooks.deal(cfg: any, n: number): Look
	local index = math.max(math.floor(n), 1) - 1
	local looks, shirts, skins = cfg.Looks, cfg.Shirts, cfg.Skins
	local place, lap = index % #looks, index // #looks
	local look = looks[place + 1]
	local shirt = shirts[(place + lap * 3) % #shirts + 1]
	local pattern = cfg.Names[lap % #cfg.Names + 1]
	local round = lap // #cfg.Names -- past every name: numbered, so no two bots ever share one
	return {
		id = look.Id,
		shirt = shirt.Id,
		colour = shirt.Colour,
		skin = skins[(index * 5 + lap) % #skins + 1],
		name = string.format(pattern, look.Id) .. (if round > 0 then ` {round + 1}` else ""),
		number = index + 1,
	}
end

--- The `count` lowest bot numbers nobody holds. `taken` holds the numbers of the bots still here (and any being built),
--- so a new bot never repeats the name and look of one that is alive: a bot that left frees its number.
function BotLooks.free(taken: { [number]: boolean }, count: number): { number }
	local out = {}
	local n = 0
	while #out < count do
		n += 1
		if not taken[n] then
			table.insert(out, n)
		end
	end
	return out
end

--- What a bot with this look wears: the look's own pieces and the trim they all have. Nothing for an unknown look.
function BotLooks.pieces(cfg: any, id: any): { any }
	for _, look in cfg.Looks do
		if look.Id == id then
			local worn = table.clone(look.Pieces)
			table.insert(worn, cfg.Trim)
			return worn
		end
	end
	return {}
end

return BotLooks
