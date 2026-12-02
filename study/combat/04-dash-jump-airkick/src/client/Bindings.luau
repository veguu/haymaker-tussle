--!strict
-- Bindings - the punch's inputs, rebindable at run time.
--
-- Default: Config.Binding.Punch (left click, R2). To rebind, set the LocalPlayer attribute "PunchBinding" to a
-- comma list of Enum.UserInputType or Enum.KeyCode names, e.g. "MouseButton1,ButtonR2" or "F,ButtonX". From the
-- command bar in the Client view:  game.Players.LocalPlayer:SetAttribute("PunchBinding", "F,ButtonR2")

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")

local Bindings = {}

local ACTION = "StudyPunch"

local function parse(names: { string }): { Enum.UserInputType | Enum.KeyCode }
	local inputs: { Enum.UserInputType | Enum.KeyCode } = {}
	for _, raw in names do
		local name = string.gsub(raw, "%s", "")
		local okType, inputType = pcall(function()
			return (Enum.UserInputType :: any)[name]
		end)
		if okType and inputType then
			table.insert(inputs, inputType)
		else
			local okKey, keyCode = pcall(function()
				return (Enum.KeyCode :: any)[name]
			end)
			if okKey and keyCode then
				table.insert(inputs, keyCode)
			else
				warn(`[STUDY] unknown input name "{name}" in PunchBinding`)
			end
		end
	end
	return inputs
end

--- Binds `onPress` to the punch inputs and keeps it bound to whatever "PunchBinding" says. Returns the names
--- currently bound, through `onChanged`.
function Bindings.start(defaults: { string }, onPress: () -> (), onChanged: (string) -> ())
	local player = Players.LocalPlayer
	local function apply()
		local text = player:GetAttribute("PunchBinding")
		local names = if typeof(text) == "string" and text ~= ""
			then string.split(text, ",")
			else defaults
		local inputs = parse(names)
		ContextActionService:UnbindAction(ACTION)
		ContextActionService:BindAction(ACTION, function(_, state)
			if state == Enum.UserInputState.Begin then
				onPress()
			end
			return Enum.ContextActionResult.Pass
		end, false, table.unpack(inputs))
		onChanged(table.concat(names, ", "))
	end
	player:GetAttributeChangedSignal("PunchBinding"):Connect(apply)
	apply()
end

return Bindings
