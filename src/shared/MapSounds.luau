--!strict
-- MapSounds - a map's sound on THIS client (the medieval map first, map4s-6, 2026-12-05), from the map's `sounds` entry
-- (Config/MapEnvironments: `sounds = { data = "<Config module>" }`, e.g. Config/CastleSounds, which says what it holds).
-- Shared/MapExtras makes one with the map and steps it with the map's life clock, so the sounds keep time with what
-- moves: a cue fires when the clock passes its frame, the dragon's sounds ride with the dragon (its root node's pose,
-- Core/LifeTracks), and a "pass" fires when the dragon crosses a source's bearing. Reduced Motion slows the life clock,
-- and the sounds with it (never the map's theme, `music`, which follows the round). Cosmetic only: sounds hang on Attachments in Terrain on this client, nothing is sent anywhere,
-- and a missing piece is skipped, never an error.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Core = require(script.Parent.Core.MapSounds)
local LifeTracks = require(script.Parent.Core.LifeTracks)

local MapSounds = {}

export type Sounds = {
	step: (self: Sounds, clock: number) -> (),
	destroy: (self: Sounds) -> (),
}

local function vec(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

--- `model` the map, `cfg` its `sounds` entry, `touch` a phone. Nil when the entry or its data is missing.
function MapSounds.new(model: Model, cfg: any, touch: boolean): Sounds?
	local config = ReplicatedStorage:FindFirstChild("Shared")
		and ReplicatedStorage.Shared:FindFirstChild("Config")
	local mod = cfg and config and config:FindFirstChild(cfg.data)
	if not mod or not mod:IsA("ModuleScript") then
		return nil
	end
	local ok, data = pcall(require, mod)
	if not ok or type(data) ~= "table" then
		return nil
	end
	local d = data :: any
	local centre = model:GetPivot()
	local made: { Instance } = {}
	local function voice(spec: any, at: Vector3, looped: boolean): Sound
		local a = Instance.new("Attachment")
		a.Name = "HT_Sound_" .. spec.name
		a.WorldPosition = centre * at
		a.Parent = workspace.Terrain
		local s = Instance.new("Sound")
		s.Name = spec.name
		s.SoundId = "rbxassetid://" .. tostring(spec.id)
		s.Volume = spec.volume
		s.PlaybackSpeed = spec.pitch or 1
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = spec.near
		s.RollOffMaxDistance = spec.far
		s.Looped = looped
		s.Parent = a
		table.insert(made, a)
		return s
	end
	local function keep(spec: any): boolean
		return not (touch and spec.phone == false)
	end

	for _, b in d.beds or {} do
		if keep(b) then
			local s = voice(b, vec(b.at), true)
			s.TimePosition = b.start or 0
			s:Play()
		end
	end

	-- the map's theme (`music`; allowed since 2026-12-11): heard everywhere, not placed in the world. It follows the round:
	-- from the start on FIGHT, rising over `rise` seconds, out over `fall` seconds when the fight is over (Core.musicOn);
	-- `when = "always"` (the lobby) plays the whole time the map is up. A map with music and no cues needs no `fps`/`loop`.
	local music: Sound? = nil
	local musicFall = 1.5
	local musicTween: Tween? = nil
	local phaseWatch: RBXScriptConnection? = nil
	local m = d.music
	if type(m) == "table" and m.id then
		local s = Instance.new("Sound")
		s.Name = "HT_MapMusic_" .. tostring(m.name or "Theme")
		s.SoundId = "rbxassetid://" .. tostring(m.id)
		s.Volume = 0
		s.Looped = true
		-- every theme plays through one group, so the Music setting can silence it without fighting the fades below
		local group = SoundService:FindFirstChild("HT_Music")
		if not (group and group:IsA("SoundGroup")) then
			local newGroup = Instance.new("SoundGroup")
			newGroup.Name = "HT_Music"
			newGroup.Parent = SoundService
			group = newGroup
		end
		s.SoundGroup = group :: SoundGroup
		if m.loopEnd then
			s.PlaybackRegionsEnabled = true
			s.LoopRegion = NumberRange.new(0, m.loopEnd)
		end
		s.Parent = SoundService
		music = s
		musicFall = m.fall or 1.5
		local playing = false
		local function fade(to: number, seconds: number, after: (() -> ())?)
			if musicTween then
				musicTween:Cancel()
			end
			local tw = TweenService:Create(
				s,
				TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out),
				{ Volume = to }
			)
			musicTween = tw
			if after then
				tw.Completed:Connect(function(state: Enum.PlaybackState)
					if state == Enum.PlaybackState.Completed then
						after()
					end
				end)
			end
			tw:Play()
		end
		local function follow(phase: any)
			local want = Core.musicOn(phase, m.when)
			if want and not playing then
				playing = true
				s.TimePosition = 0
				s.Volume = 0
				s:Play()
				fade(m.volume, m.rise or 2.5, nil)
			elseif not want and playing then
				playing = false
				fade(0, m.fall or 1.5, function()
					s:Stop()
				end)
			end
		end
		task.spawn(function()
			local state = ReplicatedStorage:WaitForChild("HT_RoundState", 10)
			if not state or music ~= s then
				return -- no round state, or the map went away while waiting
			end
			phaseWatch = state:GetAttributeChangedSignal("Phase"):Connect(function()
				follow(state:GetAttribute("Phase"))
			end)
			follow(state:GetAttribute("Phase"))
		end)
	end

	-- the dragon's root node, for the sounds that ride with it and the passes
	local dragonNode: any = nil
	if d.dragon then
		local dm = config:FindFirstChild(d.dragon.data)
		local sub = dm and dm:FindFirstChild(d.dragon.module)
		if sub and sub:IsA("ModuleScript") then
			local okNodes, nodes = pcall(require, sub)
			if okNodes and type(nodes) == "table" then
				for _, nd in nodes :: any do
					if nd.n == d.dragon.node then
						dragonNode = nd
					end
				end
			end
		end
	end

	local loop, fps = d.loop, d.fps
	type Cue = { sound: Sound, frames: { number }, follow: boolean, cut: number? }
	local cues: { Cue } = {}
	for _, c in d.cues or {} do
		if keep(c) and (c.follow ~= "dragon" or dragonNode) then
			table.insert(cues, {
				sound = voice(c, if c.at then vec(c.at) else Vector3.zero, false),
				frames = Core.frames(c.frames, c.every, loop),
				follow = c.follow == "dragon",
				cut = c.cut,
			})
		end
	end
	type Pass = { sound: Sound, az: number, length: number? }
	local passes: { Pass } = {}
	if dragonNode then
		for _, p in d.passes or {} do
			if keep(p) then
				local at = vec(p.at)
				local pass: Pass = {
					sound = voice(p, at, false),
					az = Core.bearing(at.X, at.Z),
					length = p.length,
				}
				table.insert(passes, pass)
			end
		end
	end

	local prevU: number? = nil
	local prevAz: number? = nil
	local stops: { [Sound]: number } = {}
	local self = {} :: any

	local function fire(s: Sound, cut: number?)
		s.TimePosition = 0
		s:Play()
		if cut then
			stops[s] = os.clock() + cut
		end
	end

	function self.step(_self: Sounds, clock: number)
		if not (fps and loop) then
			return -- a map with music only (no clock-timed cues)
		end
		local u = (clock * fps) % loop
		local az: number? = nil
		if dragonNode then
			local x, y, z = LifeTracks.pose(dragonNode, u)
			local at = centre * Vector3.new(x, y, z)
			for _, c in cues do
				if c.follow then
					(c.sound.Parent :: Attachment).WorldPosition = at
				end
			end
			az = Core.bearing(x, z)
		end
		do
			for _, c in cues do
				for _, f in c.frames do
					local due = if prevU
						then Core.crossed(prevU :: number, u, f, loop)
						else Core.entered(u, f, loop)
					if due then
						fire(c.sound, c.cut)
						break
					end
				end
			end
		end
		if az and prevAz then
			for _, p in passes do
				if Core.passed(prevAz :: number, az, p.az) then
					fire(p.sound, p.length)
				end
			end
		end
		local now = os.clock()
		for s, at in stops do
			if now >= at then
				s:Stop()
				stops[s] = nil
			end
		end
		prevU, prevAz = u, az
	end

	function self.destroy(_self: Sounds)
		if phaseWatch then
			phaseWatch:Disconnect()
			phaseWatch = nil
		end
		if musicTween then
			musicTween:Cancel()
			musicTween = nil
		end
		if music then
			-- the map is going: its music fades out rather than stopping dead (the Sound lives in SoundService)
			local s = music
			music = nil
			if s.IsPlaying and s.Volume > 0 then
				local tw = TweenService:Create(s, TweenInfo.new(musicFall), { Volume = 0 })
				tw.Completed:Connect(function()
					s:Destroy()
				end)
				tw:Play()
			else
				s:Destroy()
			end
		end
		for _, a in made do
			a:Destroy()
		end
		table.clear(made)
		table.clear(cues)
		table.clear(passes)
		table.clear(stops)
	end

	return self :: Sounds
end

return MapSounds
