--!strict
-- Net - the ONLY networking transport for gameplay and cross-client paths.
--
-- Knit's auto-generated remotes are deliberately NOT used here. When play-mode
-- introspection is unreachable, the most primitive debuggable transport wins:
-- one folder of plain RemoteEvents, created server-side, awaited client-side,
-- every name declared in this file and nowhere else.
--
-- Server: Net.server("EventName") -> RemoteEvent (creates on first use)
-- Client: Net.client("EventName") -> RemoteEvent? (nil on timeout - callers
--         must fail inert, never error)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FOLDER_NAME = "HaymakerTussleNet"
local CLIENT_WAIT_TIMEOUT = 10

-- Every remote in the game is declared here. A name not on this list is a bug.
export type EventName =
	"PunchRequest" -- client to server: I pressed punch (M1): throw it. No arguments, ever.
	| "SkillChargeStart" -- client to server: I started holding my attack skill (R). No arguments, ever.
	| "UltimateWindow" -- server to one client: your meter is full and you just threw this fighter: G within this many seconds
	| "UltimateRequest" -- client to server: I pressed G (the ultimate). No arguments, ever.
	| "UltimateStarted" -- server to all: attacker, target, kit, anchor CFrame, attacker start (anchor space), server start time, flight end
	| "UltimateEnded" -- server to all: this attacker's ultimate on this target is over
	| "UppercutRequest" -- client to server: I released the Uppercut. No arguments, ever.
	| "PunchStarted" -- server to all: this character started a swing (Left, Right, Uppercut, Cyclone or a kit swing's skill id), its place in the M1 string (0 for a skill), and a skill's windup
	| "HitConfirmed" -- server to all: this character's swing hit this target: strength (0 for a stunning punch), the string step, and true when a special shows its own hit (no punch burst or sound)
	| "Knockback" -- server to the target's client: launch velocity, and lift if airborne
	| "KoHit" -- server to all: this standing fighter was just launched hard enough to be carried off (Core/KoPredict); everyone hears the KO hit
	| "BumpHappened" -- server to all: these two characters bumped
	| "PropelRequest" -- client to server: I propelled, and how charged it was (0 to 1, only for how it looks)
	| "PropelStarted" -- server to other clients: this player propelled, this charged (0 to 1)
	| "TutorialDone" -- client to server: I finished or skipped the tutorial. No arguments, ever.
	| "PunchResult" -- server to client(s): this character's swing was hit, miss, cancelled, refused or clash
	| "PunchDebug" -- server to all, for the hitbox display: a swing going live (and for how long) or ending, with its verdicts
	| "ClashStarted" -- server to all: these two characters are clashing, for up to this many seconds
	| "ClashTap" -- client to server: I pressed punch during a clash. No arguments, ever.
	| "ClashEnded" -- server to all: this clash is over: winner (or nil), reason, and both final scores
	| "ClashRepelled" -- server to all: this character's punch bounced off this clashing target
	| "BodyReset" -- server to a player's client: you've been moved: drop all momentum, face this way, and why
	| "AfkToggle" -- client to server: switch my AFK (sit out rounds) on or off. No arguments, ever.
	| "BotsFreezeToggle" -- client to server: stop or restart every bot (inspection; Studio or the place's owner only). No arguments, ever.
	| "AdminCommand" -- client to server: an admin panel command (a name from Core/Admin.COMMANDS) and at most one value; the owner or a Studio test only (Config/Admin), checked on every call
	| "AdminState" -- server to the admin's client only: the panel's state (a table) and a line saying what the last command did
	| "AbilityBuy" -- client to server: buy this ability kit (a kit id string) with Coins
	| "AbilityEquip" -- client to server: wear this owned ability kit (a kit id string)
	| "AbilityResult" -- server to client: how your buy or equip went: action, kit id, "ok" or why not
	| "BlinkRequest" -- client to server: I blinked (Tempest's Q). No arguments, ever.
	| "BlinkStarted" -- server to other clients: this character blinked
	| "CycloneRequest" -- client to server: I released the Cyclone (Tempest's R). No arguments, ever.
	| "KitSwingRequest" -- client to server: I released my kit's attack skill. No arguments, ever: the server knows the kit.
	| "KitMoveRequest" -- client to server: I used my kit's mobility skill (Jet, Slide, Pounce, Ascend). No arguments, ever: the server knows the kit.
	| "KitMoveStarted" -- server to other clients: this character used this mobility skill (a skill id)
	| "WallStuckRequest" -- client to server: my knock has stuck me in a wall. No arguments, ever: the server finds the wall itself
	| "WallStuck" -- server to all: this character is stuck in a wall at this point, the wall's face along this normal, arriving this fast (studs/s)
	| "KitLanded" -- server to all: this character's leaping skill (a skill id) came down and slammed
	| "KitCast" -- server to all: this character threw this attack skill (a skill id), and it will land at this position
	| "Frozen" -- server to all: this character was frozen in ice (the Frost kit's Frostbite), for this many seconds
	| "Thawed" -- server to all: this character's ice is gone, and whether a hit broke it
	| "CoinsEarned" -- server to client: what the round just paid you: total Coins, and each line (label, Coins)
	| "QuestState" -- server to one client: your daily quest board (Core/Quests.view) and a line for the toast, or nil
	| "QuestClaim" -- client to server: claim this daily quest (its id string), or nil for "send me my board"
	| "CodeRedeem" -- client to server: the code the player typed (a string, checked by Core/Codes on the server)
	| "CodeResult" -- server to one client: the answer's line (Core/Codes.words) and whether it paid
	| "ShopState" -- server to one client: the shop as this player sees it (Core/Emotes view: owned, equipped)
	| "ShopBuy" -- client to server: buy this emote with Coins (its id), or nil for "send me the shop"
	| "ShopEquip" -- client to server: put this owned emote on the wheel or take it off (its id)
	| "EmotePlay" -- client to server: play this equipped emote (its id), or nil to stop; the server checks and tells all
	| "EmoteShown" -- server to all: this player plays this emote (its id), or nil when it stops
	| "LobbyFlight" -- server to one client: the Haymaker glove threw you: from, to, apex, seconds (your client flies you); nil = stop
	| "LobbyFx" -- server to all: a lobby set piece moved: "bell" (it rang) or "glove" (it punched); to one: "stand" (get up off your seat)
	| "LobbyStand" -- client to server: get me up off this lobby seat. No arguments, ever.
	| "MoveInput" -- client to server (the rework): "down" or "up" and a key (M1, Space, Q, F), or "move", a move name and an aim (a Vector3 or nil). The server times every hold itself.
	| "MoveStarted" -- server to all: this character began this rework move (a name), with one number (its charge, strength or radius) and a point or direction
	| "DefenceResult" -- server to all: this defender met this attacker's hit with "block", "counter" or "counterMiss"
	| "BloodlustState" -- server to one client: your Bloodlust toward each fighter: a list of { target, value 0 to 100, open seconds left }
	| "SettingSet" -- client to server: this Settings switch (its id) is now on or off; saved with the profile
	| "ClassSelect" -- client to server: wear this ACTIVE KIT now, even mid-round (a kit id); a developer's test setting, Studio and admins only
	| "SpecialRequest" -- client to server: I pressed my kit's special ("attack" = R, "mobility" = T), with an aim (a Vector3 or nil). The server knows the kit.
	| "SpecialStarted" -- server to all: this character began this special (a skill id), aimed this way (a Vector3)
	| "SpecialEnded" -- server to all: this character's special (a skill id) is over: "done", "cancelled" (a counter or a hit), "stopped" (by its owner) or "defused" (a counter put out the Trickster's laid bombs)
	| "FeelMark" -- client to server: I tapped the feel recorder's mark key: the mark's number (1 to Config/FeelLog.MaxMarks) and nothing else; only someone who may have the admin panel is answered
	| "FeelMarkData" -- server to that client only: the mark's number and what the server did in the moments round it (a list of Core/FeelLog entries)

local Net = {}

local function serverFolder(): Folder
	assert(RunService:IsServer(), "Net.server is server-only")
	local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = FOLDER_NAME
		folder.Parent = ReplicatedStorage
	end
	return folder :: Folder
end

--- Server side: get (or create) the RemoteEvent for `name`.
function Net.server(name: EventName): RemoteEvent
	local folder = serverFolder()
	local existing = folder:FindFirstChild(name)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = name
	remote.Parent = folder
	return remote
end

--- Client side: wait for the RemoteEvent for `name`. Returns nil rather than
--- erroring, so a missing remote degrades one feature instead of the client.
function Net.client(name: EventName): RemoteEvent?
	local folder = ReplicatedStorage:WaitForChild(FOLDER_NAME, CLIENT_WAIT_TIMEOUT)
	if not folder then
		warn(`[Net] no {FOLDER_NAME} folder after {CLIENT_WAIT_TIMEOUT}s`)
		return nil
	end
	local remote = folder:WaitForChild(name, CLIENT_WAIT_TIMEOUT)
	if not remote or not remote:IsA("RemoteEvent") then
		warn(`[Net] remote {name} never arrived`)
		return nil
	end
	return remote
end

return Net
