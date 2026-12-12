--!strict
-- ShopPanel - the Shop (design/ui-style-plan-round2.md section 7): tabs down the left (Coins, Emotes) in the panel's
-- red, a grid of pastel tiles on the right. Coin packs prompt a Robux purchase (MarketplaceService; the Coins are
-- granted by the server's receipt, never here); emotes are bought with Coins on a second press (the first arms
-- it, like the kit cards) and equipped with a press once owned. It decides nothing: ShopService checks everything.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local ShopConfig = require(ReplicatedStorage.Shared.Config.Shop)
local Candy = require(script.Parent.Candy)
local CandyLook = require(ReplicatedStorage.Shared.Core.CandyLook)
local Icons = require(script.Parent.Icons)
local Look = require(script.Parent.InterimHud)

local cfg: any = ShopConfig

local ShopPanel = {}

local SPEC = {
	Tab = Vector2.new(140, 52),
	Tile = Vector2.new(140, 184),
	Gap = 16,
	Columns = 3,
	Picture = 96,
	Badge = Vector2.new(116, 34),
}

-- the reference's Exclusive Shop tiles each have their own pastel
local PASTELS = { "#C9B6FF", "#A8DCFF", "#FFB8DA", "#FFE6A8", "#B8F0C8" }

export type ShopUi = {
	panel: Look.Panel,
	render: () -> (),
	tab: (name: string) -> (),
	setSaved: (saved: any, said: string?) -> (),
}

type Tile = {
	slab: Candy.Slab,
	picture: ImageLabel,
	name: TextLabel,
	badge: Candy.Slab,
	word: TextLabel,
	coin: ImageLabel,
}

function ShopPanel.build(parent: Instance, spec: any): ShopUi
	local player = Players.LocalPlayer
	local pad = spec.Panel.Pad
	local top = Look.top()
	local rows = math.ceil(math.max(#cfg.Packs, #cfg.Emotes) / SPEC.Columns)
	local body = rows * SPEC.Tile.Y + (rows - 1) * SPEC.Gap
	local width = SPEC.Tab.X + SPEC.Gap + SPEC.Columns * SPEC.Tile.X + (SPEC.Columns - 1) * SPEC.Gap
	local panel =
		Look.panel(parent, "Shop", "SHOP", width + pad * 2, body, "shop", Icons.id("strip_shop"))
	local buy = Net.client("ShopBuy")
	local equip = Net.client("ShopEquip")

	local state =
		{ tab = "coins", armed = nil :: string?, saved = { owned = {}, equipped = {} } :: any }

	-- THE TABS: a block of the panel's colour down the left with two slabs on it
	local side = Candy.block(panel.gui, "Tabs", panel.tones)
	side.Position = UDim2.fromOffset(pad - 8, top)
	side.Size = UDim2.fromOffset(SPEC.Tab.X + 16, body)
	local tabs: { [string]: Candy.Slab } = {}
	for index, entry in { { "coins", "COINS" }, { "emotes", "EMOTES" } } do
		local slab =
			Candy.slab(side, "Tab_" .. entry[1], SPEC.Tab - Vector2.new(0, 0), "plain", true)
		slab.gui.Position = UDim2.fromOffset(8, 8 + (index - 1) * (SPEC.Tab.Y + 10))
		slab.gui.ZIndex = 3
		local word = Candy.words(slab.face, "Word", 20)
		word.Text = entry[2]
		word.Size = UDim2.fromScale(1, 1)
		word.ZIndex = 5
		tabs[entry[1]] = slab
	end

	-- THE GRID: tiles laid out once; each tab fills them
	local grid = Instance.new("Frame")
	grid.Name = "Grid"
	grid.BackgroundTransparency = 1
	grid.Position = UDim2.fromOffset(pad + SPEC.Tab.X + SPEC.Gap, top)
	grid.Size = UDim2.fromOffset(SPEC.Columns * SPEC.Tile.X + (SPEC.Columns - 1) * SPEC.Gap, body)
	grid.Parent = panel.gui
	local layout = Instance.new("UIGridLayout")
	layout.CellSize = UDim2.fromOffset(SPEC.Tile.X, SPEC.Tile.Y)
	layout.CellPadding = UDim2.fromOffset(SPEC.Gap, SPEC.Gap)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid

	local tiles: { Tile } = {}
	local count = math.max(#cfg.Packs, #cfg.Emotes)
	for index = 1, count do
		local holder = Instance.new("Frame")
		holder.Name = "Tile" .. index
		holder.BackgroundTransparency = 1
		holder.LayoutOrder = index
		holder.Parent = grid
		local slab = Candy.slab(holder, "Tile", SPEC.Tile, "menu", true)
		slab.tint(PASTELS[(index - 1) % #PASTELS + 1])
		local picture = Icons.image(slab.face, "candyCoin", SPEC.Picture)
		picture.AnchorPoint = Vector2.new(0.5, 0)
		picture.Position = UDim2.new(0.5, 0, 0, 10)
		picture.ZIndex = 5
		local name = Candy.words(slab.face, "Name", 20)
		name.Position = UDim2.fromOffset(6, 10 + SPEC.Picture)
		name.Size = UDim2.new(1, -12, 0, 26)
		name.ZIndex = 5
		local badge = Candy.slab(slab.face, "Badge", SPEC.Badge, "money", false)
		badge.gui.AnchorPoint = Vector2.new(0.5, 1)
		badge.gui.Position = UDim2.new(0.5, 0, 1, -8)
		badge.gui.ZIndex = 5
		local content = Instance.new("Frame")
		content.Name = "Content"
		content.BackgroundTransparency = 1
		content.Size = UDim2.fromScale(1, 1)
		content.ZIndex = 6
		content.Parent = badge.face
		local across = Instance.new("UIListLayout")
		across.FillDirection = Enum.FillDirection.Horizontal
		across.HorizontalAlignment = Enum.HorizontalAlignment.Center
		across.VerticalAlignment = Enum.VerticalAlignment.Center
		across.Padding = UDim.new(0, 4)
		across.SortOrder = Enum.SortOrder.LayoutOrder
		across.Parent = content
		local coin = Icons.image(content, "candyCoin", 20)
		coin.LayoutOrder = 1
		coin.ZIndex = 7
		local word = Candy.words(content, "Word", 17)
		word.LayoutOrder = 2
		word.AutomaticSize = Enum.AutomaticSize.X
		word.Size = UDim2.fromOffset(0, SPEC.Badge.Y - 8)
		word.TextTruncate = Enum.TextTruncate.None
		word.ZIndex = 7
		tiles[index] =
			{ slab = slab, picture = picture, name = name, badge = badge, word = word, coin = coin }
	end

	local function render()
		for id, slab in tabs do
			slab.set(if state.tab == id then "go" else "plain")
		end
		local coins = player:GetAttribute("HT_Coins") or 0
		for index, tile in tiles do
			local holder = tile.slab.gui.Parent :: GuiObject
			if state.tab == "coins" then
				local pack = cfg.Packs[index]
				holder.Visible = pack ~= nil
				if pack then
					tile.picture.Image = Icons.id(pack.picture)
					tile.name.Text = `{pack.coins} COINS`
					tile.name.TextColor3 = Color3.fromHex(CandyLook.Jobs.money.lit)
					tile.coin.Visible = false
					tile.badge.set(if pack.product > 0 then "go" else "plain")
					tile.word.Text = if pack.product > 0 then `R$ {pack.robux}` else "SOON"
				end
			else
				local def = cfg.Emotes[index]
				holder.Visible = def ~= nil
				if def then
					local owned = state.saved.owned[def.id] == true
					local on = table.find(state.saved.equipped, def.id) ~= nil
					tile.picture.Image = Icons.id("emote_" .. def.id)
					tile.name.Text = string.upper(def.name)
					tile.name.TextColor3 = Color3.fromHex(CandyLook.Word)
					tile.coin.Visible = not owned and state.armed ~= def.id
					if owned then
						tile.badge.set(if on then "go" else "menu")
						tile.word.Text = if on then "ON WHEEL" else "EQUIP"
					elseif state.armed == def.id then
						tile.badge.set("go")
						tile.word.Text = "BUY!"
					else
						tile.badge.set(if coins >= def.price then "money" else "plain")
						tile.word.Text = tostring(def.price)
					end
				end
			end
		end
	end

	for id, slab in tabs do
		slab.gui.Activated:Connect(function()
			state.tab, state.armed = id, nil
			render()
		end)
	end
	for index, tile in tiles do
		tile.slab.gui.Activated:Connect(function()
			if state.tab == "coins" then
				local pack = cfg.Packs[index]
				if pack and pack.product > 0 then
					MarketplaceService:PromptProductPurchase(player, pack.product)
				end
				return
			end
			local def = cfg.Emotes[index]
			if not def then
				return
			end
			if state.saved.owned[def.id] then
				if equip then
					equip:FireServer(def.id)
				end
			elseif state.armed == def.id then
				state.armed = nil
				if buy then
					buy:FireServer(def.id)
				end
			else
				state.armed = def.id
				panel.foot.Text = `Press again to buy {def.name} for {def.price} Coins.`
			end
			render()
		end)
	end
	player:GetAttributeChangedSignal("HT_Coins"):Connect(render)

	render()
	return {
		panel = panel,
		render = render,
		tab = function(name: string)
			state.tab, state.armed = name, nil
			if buy then
				buy:FireServer(nil) -- "send me the shop"
			end
			panel.foot.Text = Look.Hint
			render()
		end,
		setSaved = function(saved: any, said: string?)
			state.saved = saved
			if said then
				panel.foot.Text = said
			end
			render()
		end,
	}
end

return ShopPanel
