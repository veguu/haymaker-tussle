--!strict
-- Icons - every illustrated icon the interface uses, by name, in ONE place (2026-11-16).
--
-- ALL OF THESE ARE PLACEHOLDERS (the owner, 2026-11-16: "all icons are placeholders and will be replaceable").
-- They are quick stand-ins drawn for the Ringside prototype; the sources are assets/icons/ringside/<name>.png
-- (256 px, transparent, a dark outline drawn in). TO REPLACE ONE: upload the new image, then change its id
-- here. Nothing else in the code names an icon's asset id. Keep new art square with a little margin; the
-- screens size icons by their box, not by the image.
--
-- A name that isn't listed draws nothing rather than erroring, so a screen can ask for an icon before its art
-- exists.

local Icons = {}

-- (Retro Comic, ui-22a, 2026-11-20: the baked images were redrawn and re-uploaded; the ids in the comments beside
-- them are the ui-20f and older versions, in order)
Icons.ids = {
	-- navigation
	shop = "rbxassetid://113266493401732",
	classes = "rbxassetid://95701023459752",
	ranked = "rbxassetid://106397322036189",
	cosmetics = "rbxassetid://132105443304348",
	settings = "rbxassetid://80492183215704",
	codes = "rbxassetid://112467006408071",
	training = "rbxassetid://74489692582456",
	profile = "rbxassetid://116383598506720",
	leaders = "rbxassetid://95283884191071",
	emote = "rbxassetid://122330428408319",
	more = "rbxassetid://112543406430112",
	afk = "rbxassetid://96445063426004",
	spectate = "rbxassetid://125959764951345",
	coin = "rbxassetid://71757211516933",
	-- the lobby tools' LINE icons (2026-11-18): the mockup's own drawings, white on clear, so the tile tints them
	-- (design/ui/make_tool_icons.py; assets/icons/poster). These are not placeholders.
	toolSettings = "rbxassetid://118279305149410", -- a cog wheel (the first drawing, 84689908232322, read as a sun)
	toolSpectate = "rbxassetid://137196821444275",
	toolAfk = "rbxassetid://113101514810430",
	-- skills: one generic drawing per slot until each class skill has its own
	dash = "rbxassetid://125091513698034", -- ui-20f palette (pastel 81201255540202, first 94822682143267) -- Q, mobility
	punch = "rbxassetid://128270995338570", -- ui-20f palette (pastel 128200783139350, first 110847993507835) -- R, attack
	jump = "rbxassetid://74172471855716", -- ui-20f palette (pastel 83962124185633, first 132051153313434)
	-- class emblems, by kit id
	class_Base = "rbxassetid://129522498789082",
	class_Tempest = "rbxassetid://75604246553728",
	class_Inferno = "rbxassetid://101291242552236",
	class_Frost = "rbxassetid://106363290527341",
	class_Beast = "rbxassetid://76182956327998",
	class_Dragon = "rbxassetid://70409806648846",
	class_Bruiser = "rbxassetid://107428366750681",
	class_Trickster = "rbxassetid://93530568999006",
	-- THE CANDY LOOK (design/ui-style-plan.md, 2026-12-11): glossy icons, the ray burst and the kit card portraits,
	-- made in Blender (design/ui_style/icons/make_icons.py, portraits.py; renders in design/ui_style/icons/out).
	-- Empty until uploaded: a screen asking for one draws nothing.
	candyCoin = "rbxassetid://126706562019745",
	candyGlove = "rbxassetid://86961797262618",
	candyGear = "rbxassetid://110581725868363",
	candyMoon = "rbxassetid://77030028862223",
	candyLock = "rbxassetid://96905547530455",
	candyTick = "rbxassetid://91413773953823",
	rays = "rbxassetid://86744553940800",
	portrait_Boxer = "rbxassetid://109791715694710",
	portrait_Tempest = "rbxassetid://96179570334752",
	portrait_Bruiser = "rbxassetid://116082986939628",
	portrait_Inferno = "rbxassetid://115008327106338",
	portrait_Frost = "rbxassetid://130772759164357",
	portrait_Trickster = "rbxassetid://73842088008643",
	portrait_Beast = "rbxassetid://105381980442579",
	portrait_Dragon = "rbxassetid://120754160763581",
} :: { [string]: string }

-- Until a candy icon is uploaded, the older art it replaces stands in, so no button goes blank.
Icons.standIns = {
	-- round 2 (design/ui-style-plan-round2.md): until the art session uploads these, round 1's art stands in
	strip_kits = "candyGlove",
	strip_settings = "candyGear",
	strip_afk = "candyMoon",
	strip_shop = "candyCoin",
	strip_quests = "candyTick",
	strip_codes = "candyLock",
	coins_1 = "candyCoin",
	coins_2 = "candyCoin",
	coins_3 = "candyCoin",
	coins_4 = "candyCoin",
	emote_Wave = "candyGlove",
	emote_Flex = "candyGlove",
	emote_Beckon = "candyGlove",
	emote_Victory = "candyGlove",
	emote_Floss = "candyGlove",
	candyCoin = "coin",
	candyGear = "toolSettings",
	candyMoon = "toolAfk",
	candyGlove = "classes",
} :: { [string]: string }

--- The asset id for an icon name (or its stand-in while it has no art yet), or "" when there is none.
function Icons.id(name: string): string
	local id = Icons.ids[name] or ""
	if id == "" and Icons.standIns[name] then
		return Icons.ids[Icons.standIns[name]] or ""
	end
	return id
end

--- An ImageLabel showing the icon, `size` units square, centred on `position` (a UDim2) in its parent.
function Icons.image(parent: Instance, name: string, size: number, position: UDim2?): ImageLabel
	local image = Instance.new("ImageLabel")
	image.Name = "Icon"
	image.BackgroundTransparency = 1
	image.AnchorPoint = Vector2.new(0.5, 0.5)
	image.Position = position or UDim2.fromScale(0.5, 0.5)
	image.Size = UDim2.fromOffset(size, size)
	image.Image = Icons.id(name)
	image.ScaleType = Enum.ScaleType.Fit
	image.Parent = parent
	return image
end

return Icons
