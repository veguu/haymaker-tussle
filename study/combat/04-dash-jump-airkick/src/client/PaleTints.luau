--!strict
-- PALE TINTS for the mono punch VFX (owner, 2026-11-25: "right now all of them are bright white which makes them all
-- kinda blend into a white glow, i think that we can combine like bluish white, reddish white, greenish white,
-- yellowish white, etc throhout the different particles to make it all stand out while still more or less appearing
-- black and white").
-- Each layer's grey is MULTIPLIED by one of these, so whites become faintly coloured whites, greys faintly coloured
-- greys and black stays black. Layers take them in turn (`forLayers`), so neighbouring layers never share a tint.
-- Strength: about a quarter off one or two channels, enough to survive glow (LightEmission 1, high Brightness pushes
-- colours toward white) while still reading as white at a glance.

local PaleTints = {}

PaleTints.LIST = {
	Color3.fromRGB(196, 222, 255), -- bluish white
	Color3.fromRGB(255, 208, 204), -- reddish white
	Color3.fromRGB(208, 255, 214), -- greenish white
	Color3.fromRGB(255, 244, 190), -- yellowish white
	Color3.fromRGB(226, 204, 255), -- violet white
	Color3.fromRGB(196, 255, 250), -- cyan white
	Color3.fromRGB(255, 220, 186), -- warm (peach) white
}

--- Multiplies a colour by a tint (black stays black).
function PaleTints.apply(c: Color3, tint: Color3): Color3
	return Color3.new(c.R * tint.R, c.G * tint.G, c.B * tint.B)
end

--- Hands out the tints in turn, one per layer, starting at `offset` (so two effects start on different tints).
function PaleTints.forLayers(groups: { { any } }, offset: number?)
	local i = offset or 0
	for _, group in groups do
		for _, l in group do
			l.tint = PaleTints.LIST[i % #PaleTints.LIST + 1]
			i += 1
		end
	end
end

--- The tint that comes `n` places after the layers' turn ends (for pieces made outside the layer tables).
function PaleTints.at(n: number): Color3
	return PaleTints.LIST[n % #PaleTints.LIST + 1]
end

return PaleTints
