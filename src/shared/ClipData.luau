--!strict
-- ClipData - where the clip table comes from, on either side (Shared/ClipBuild says why there are two ways).
--
-- SLIM (a live game, or Studio with ReplicatedStorage's HT_SlimClips attribute set to try it): the server builds the
-- table from the keyframe modules, writes its timings into ReplicatedStorage.HT_ClipInfo for players and takes the
-- keyframe modules out of ReplicatedStorage, so no player downloads them. Clients read HT_ClipInfo. Only uploaded
-- clips are in the table, as in any live game.
-- FULL (Studio): each client builds the whole table from the modules, keyframes and all, and plays a clip that isn't
-- uploaded yet from them.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = if RunService:IsServer() then game:GetService("ServerStorage") else nil

local AnimAssetIds = require(script.Parent.Config.AnimAssetIds)
local ClipBuild = require(script.Parent.ClipBuild)

local ClipData = {}

local INFO = "HT_ClipInfo" -- the StringValue in ReplicatedStorage holding the timings, as JSON
local KEPT = "HT_ClipFrames" -- the folder in ServerStorage the keyframe modules move to
-- The modules in Shared.Config that hold keyframes. ClassIdleClips isn't read by the game at all.
local MODULES = {
	"AnimClips",
	"AnimClipsUltimate",
	"AnimClipsHand",
	"AnimClipsHandMirror",
	"AnimClipsBoxer",
	"AnimClipsBoxerPunches",
	"AnimClipsKitStyles",
	"KitMoves",
	"ClassIdleClips",
}

export type Data = { clips: { [string]: any }, limbs: { [string]: string } }

local function slim(): boolean
	return not RunService:IsStudio() or ReplicatedStorage:GetAttribute("HT_SlimClips") == true
end

local function wanted(name: string): boolean
	return (RunService:IsStudio() and not slim()) or AnimAssetIds[name] ~= nil
end

local function fromModules(config: Instance): Data
	local function load(name: string): any
		local module = config:FindFirstChild(name)
		assert(module, `Shared.Config.{name} is missing`)
		return (require :: any)(module)
	end
	local kitMoves = {}
	local folder = config:FindFirstChild("KitMoves")
	assert(folder, "Shared.Config.KitMoves is missing")
	for _, module in folder:GetChildren() do
		table.insert(kitMoves, (require :: any)(module))
	end
	local kitStyles = load("AnimClipsKitStyles")
	return {
		clips = ClipBuild.build({
			clips = load("AnimClips"),
			ultimate = load("AnimClipsUltimate"),
			hand = load("AnimClipsHand"),
			handMirror = load("AnimClipsHandMirror"),
			boxer = { load("AnimClipsBoxer"), load("AnimClipsBoxerPunches") },
			kitMoves = kitMoves,
			kitStyles = kitStyles,
		}, wanted),
		limbs = ClipBuild.limbs(kitStyles),
	}
end

local cached: Data? = nil

--- The clip table and the kits' landing limbs, for this client. Waits for the server's timings when slim.
function ClipData.get(): Data
	if cached then
		return cached
	end
	local data: Data
	if slim() then
		local value = ReplicatedStorage:WaitForChild(INFO) :: StringValue
		data = HttpService:JSONDecode(value.Value)
	else
		data = fromModules(script.Parent.Config)
	end
	cached = data
	return data
end

--- SERVER, once, before players arrive: in slim mode, publish the timings and keep the keyframes on the server.
function ClipData.publish()
	if not slim() or ReplicatedStorage:FindFirstChild(INFO) then
		return
	end
	local config = script.Parent.Config
	local data = fromModules(config)
	local value = Instance.new("StringValue")
	value.Name = INFO
	value.Value = HttpService:JSONEncode({ clips = ClipBuild.slim(data.clips), limbs = data.limbs })
	value.Parent = ReplicatedStorage
	local kept = Instance.new("Folder")
	kept.Name = KEPT
	kept.Parent = ServerStorage
	for _, name in MODULES do
		local module = config:FindFirstChild(name)
		if module then
			module.Parent = kept
		end
	end
end

return ClipData
