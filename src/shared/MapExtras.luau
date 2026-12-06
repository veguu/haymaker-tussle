--!strict
-- MapExtras - small per-map touches on THIS client, from the map's MapEnvironments entry:
--   * spinners: parts moved about a hub, by Core/MapMotion: spin (Map 1's windmill sails, owner 2026-11-20:
--     "everything should feel like the wind is blowing on it"), swing (Map 2's derrick boom), bob (Map 3's kite).
--     One BulkMoveTo a frame for all of them; a few parts per map (about 5 microseconds a part, measured).
--   * phoneHide: on phones (touch, no keyboard) the map's parts, Textures and Decals whose names contain any of these
--     (plain substrings: `_FarN` also takes `_FarNE`) are taken out of
--     this client's copy (never replicated back), so far detail costs nothing there (the phone path).
--   * life: the map's small life (butterflies, bees, birds, balloons, animals, vines, dandelions, splashes, cloud
--     shadows, petals; Map 1 since 2026-11-26), Shared/MapLife, stepped here in the same frame.
--   * waterfalls (HT_Waterfalls, design/maps/suite/studio_falls.py; map2s-3): they move by themselves (the Beams'
--     TextureSpeed, the particles' own clock), so nothing is stepped; only Reduced Motion touches them, set once and
--     again when the setting changes, never per frame.
--   * beam: Map 3's lighthouse light roaming the arena (Shared/MapBeam; map3s-2), stepped here in the same frame.
-- Reduced Motion: movers, and the waterfalls' flow and spray, run at a third of the speed. Missing parts are skipped;
-- nothing errors.

local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local MapBeam = require(script.Parent.MapBeam)
local MapSounds = require(script.Parent.MapSounds)
local MapLife = require(script.Parent.MapLife)
local MapMotion = require(script.Parent.Core.MapMotion)

local MapExtras = {}

export type Extras = {
	step: (self: Extras, t: number) -> (),
	destroy: (self: Extras) -> (),
}

type Spinner = {
	parts: { BasePart },
	homes: { CFrame },
	hub: Vector3,
	axis: Vector3,
	mover: MapMotion.Mover,
}

--- Extras for `model` (the live map, pivoted on the arena's centre) from its entry, or nil when it has none.
function MapExtras.new(model: Instance?, entry: any): Extras?
	if
		not (
			model
			and model:IsA("Model")
			and entry
			and (entry.spinners or entry.phoneHide or entry.life or entry.beam or entry.sounds)
		)
	then
		return nil
	end
	local centre = (model :: Model):GetPivot().Position
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	if touch and entry.phoneHide then
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then -- (a Texture is a Decal)
				for _, key in entry.phoneHide do
					if string.find(d.Name, key, 1, true) then
						d.Parent = nil
						break
					end
				end
			end
		end
	end
	local spinners: { Spinner } = {}
	for _, s in entry.spinners or {} do
		if #MapMotion.problems(s) > 0 then
			continue -- a bad entry (tests/MapMotion.spec checks every map's) never stops the map's binding
		end
		local parts, homes = {}, {}
		for _, name in s.parts do
			local p = model:FindFirstChild(name, true)
			if p and p:IsA("BasePart") then
				table.insert(parts, p)
				table.insert(homes, p.CFrame)
			end
		end
		if #parts > 0 then
			table.insert(spinners, {
				parts = parts,
				homes = homes,
				hub = centre + Vector3.new(s.hub[1], s.hub[2], s.hub[3]),
				axis = Vector3.new(s.axis[1], s.axis[2], s.axis[3]).Unit,
				mover = s,
			})
		end
	end
	local life = if entry.life then MapLife.new(model :: Model, entry, touch) else nil
	local beam = if entry.beam then MapBeam.new(model :: Model, entry, touch) else nil
	-- the map's sound (map4s-6), on the life's clock (or its own, for a map with sound and no life)
	local sounds = if entry.sounds then MapSounds.new(model :: Model, entry.sounds, touch) else nil
	local soundClock, soundLast = 0, nil :: number?
	-- the waterfalls: their own speeds kept, so Reduced Motion scales them and turning it off puts them back exactly
	local falls = model:FindFirstChild("HT_Waterfalls")
	local fallBeams: { [Beam]: number } = {}
	local fallEmitters: { ParticleEmitter } = {}
	local fallWatch: RBXScriptConnection? = nil
	if falls then
		for _, d in falls:GetDescendants() do
			if d:IsA("Beam") then
				fallBeams[d] = d.TextureSpeed
			elseif d:IsA("ParticleEmitter") then
				table.insert(fallEmitters, d)
			end
		end
		local function pace()
			local k = if GuiService.ReducedMotionEnabled then MapMotion.REDUCED else 1
			for b, speed in fallBeams do
				b.TextureSpeed = speed * k
			end
			for _, e in fallEmitters do
				e.TimeScale = k
			end
		end
		pace()
		fallWatch = GuiService:GetPropertyChangedSignal("ReducedMotionEnabled"):Connect(pace)
	end
	local moveParts: { BasePart } = {}
	local clock, last = 0, nil :: number?
	local moveFrames: { CFrame } = {}
	local self = {} :: any

	function self.step(_self: Extras, t: number)
		if life then
			life:step(t)
		end
		if beam then
			beam:step(t)
		end
		if sounds then
			if life then
				sounds:step(life:clock())
			else
				soundClock =
					MapMotion.advance(soundClock, soundLast, t, GuiService.ReducedMotionEnabled)
				soundLast = t
				sounds:step(soundClock)
			end
		end
		if #spinners == 0 then
			return
		end
		table.clear(moveParts)
		table.clear(moveFrames)
		-- the movers' clock is accumulated, so switching Reduced Motion slows them instead of snapping them
		clock = MapMotion.advance(clock, last, t, GuiService.ReducedMotionEnabled)
		last = t
		for _, s in spinners do
			local angle, rise = MapMotion.pose(s.mover, clock)
			local turn = CFrame.new(s.hub + Vector3.new(0, rise, 0))
				* CFrame.fromAxisAngle(s.axis, angle)
				* CFrame.new(-s.hub)
			for i, p in s.parts do
				table.insert(moveParts, p)
				table.insert(moveFrames, turn * s.homes[i])
			end
		end
		workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end

	function self.destroy(_self: Extras)
		if life then
			life:destroy()
			life = nil
		end
		if beam then
			beam:destroy()
			beam = nil
		end
		if sounds then
			sounds:destroy()
			sounds = nil
		end
		if fallWatch then
			fallWatch:Disconnect()
			fallWatch = nil
		end
		for _, s in spinners do
			for i, p in s.parts do
				if p.Parent then
					p.CFrame = s.homes[i]
				end
			end
		end
		table.clear(spinners)
	end

	return self :: Extras
end

return MapExtras
