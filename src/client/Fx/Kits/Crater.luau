--!strict
-- Crater - solid floor chunks for the remade kits' ground hits (redo v2, design/kits/combat_research_v1.md section 2).
--
-- The references build a ground impact out of the FLOOR ITSELF: Heroes Battlegrounds' explosion slam leaves a ring
-- of tilted floor-coloured blocks round a scorched middle (sheet hbg_explosion_slam_6fps), TSB's downslam throws
-- slabs of the floor up round the victim, JJS breaks a wall into a crater of cubes. So a chunk here takes the
-- material and colour of the floor it bursts out of. Each chunk bursts UP out of the floor in a few frames, already
-- tilted its own way (bigger toward the rim), stands, then SINKS back into the floor (memory "debris splits, not
-- shrinks": nothing here shrinks). A few smaller pieces are thrown up and out on an arc and sink where they land.
--
-- Decoration on this client only: anchored, no collision, no touch, invisible to rays.

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local FxKit = require(script.Parent.Parent.FxKit)

local Crater = {}

local RISE = 0.07 -- seconds to burst out of the floor
local SINK = 0.45 -- seconds to sink away
local GRAVITY = 120 -- for the thrown pieces, studs/s^2

-- A fixed jumble (no random): every chunk its own size, tilt and turn, never repeating in step with its neighbours.
local SIZES = { 1.0, 1.6, 0.8, 2.2, 1.3, 1.9, 0.9, 2.5, 1.1, 1.7 }
local TILTS = { 28, 44, 18, 52, 35, 24, 47, 31, 40, 22 }
local TURNS = { 13, 71, 152, 233, 301, 37, 194, 268, 110, 340 }

local function floorParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = CollectionService:GetTagged("HT_Combatant") -- every fighter, wherever it sits in the Workspace
	local fx = Workspace:FindFirstChild("HT_Fx")
	if fx then
		table.insert(ignore, fx)
	end
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	return params
end

local function folder(): Instance
	local fx = Workspace:FindFirstChild("HT_Fx")
	if not fx then
		fx = Instance.new("Folder")
		fx.Name = "HT_Fx"
		fx.Parent = Workspace
	end
	return fx :: Instance
end

-- The floor under a spot: where it is, and what it looks like.
local function floorAt(spot: Vector3, params: RaycastParams): (Vector3?, Enum.Material, Color3)
	local hit = Workspace:Raycast(spot + Vector3.yAxis * 4, Vector3.yAxis * -14, params)
	if not hit then
		return nil, Enum.Material.Slate, Color3.fromRGB(120, 116, 110)
	end
	local colour = Color3.fromRGB(120, 116, 110)
	local material = hit.Material
	if hit.Instance:IsA("BasePart") then
		colour = hit.Instance.Color
	end
	if material == Enum.Material.Air or material == Enum.Material.Water then
		material = Enum.Material.Slate
	end
	return hit.Position, material, colour
end

local function block(size: Vector3, material: Enum.Material, colour: Color3): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = true
	part.Size = size
	part.Material = material
	-- a touch darker than the floor, so the chunks read against it
	part.Color = colour:Lerp(Color3.new(0, 0, 0), 0.18)
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = folder()
	return part
end

-- Runs `step(t)` every frame until it returns false. Every piece shares the one frame loop, which only runs while there
-- are pieces (a Quake's 27 chunks had a loop each).
type Step = { run: (t: number) -> boolean, started: number }
local steps: { Step } = {}
local running: RBXScriptConnection? = nil
local function animate(step: (t: number) -> boolean)
	table.insert(steps, { run = step, started = os.clock() })
	if running then
		return
	end
	running = RunService.RenderStepped:Connect(function()
		local now, slowness = os.clock(), FxKit.slowness()
		for index = #steps, 1, -1 do
			local one = steps[index]
			-- (one that fails is dropped, and never takes the others with it)
			local ok, more = pcall(one.run, (now - one.started) / slowness)
			if not ok or not more then
				if not ok then
					warn(`[Crater] {more}`)
				end
				-- (a step may have added others at the end: this one's place is still its own)
				steps[index] = steps[#steps]
				steps[#steps] = nil
			end
		end
		if #steps == 0 and running then
			running:Disconnect()
			running = nil
		end
	end)
end

--- A ring of chunks bursting out of the floor round `centre`: `count` chunks between `inner` and `outer` studs out,
--- standing `hold` seconds, `scale` times the base size. Chunks over no floor (an edge) are not made.
function Crater.ring(
	centre: Vector3,
	inner: number,
	outer: number,
	count: number,
	hold: number,
	scale: number
)
	local params = floorParams()
	for i = 1, count do
		local k = 1 + (i - 1) % #SIZES
		local angle = math.rad((i - 1) * 360 / count + TURNS[k] * 0.15)
		local reach = inner + (outer - inner) * ((i * 7) % count) / math.max(count - 1, 1)
		local spot = centre + Vector3.new(math.cos(angle), 0, math.sin(angle)) * reach
		local ground, material, colour = floorAt(spot, params)
		if ground then
			local rim = (reach - inner) / math.max(outer - inner, 0.01) -- 0 near the middle, 1 at the rim
			local s = SIZES[k] * scale * (0.7 + 0.6 * rim)
			local size = Vector3.new(s * 1.2, s * 0.9, s)
			local part = block(size, material, colour)
			-- tilted AWAY from the middle (the floor heaved up and outward), turned its own way
			local out = (spot - centre) * Vector3.new(1, 0, 1)
			local axis = if out.Magnitude > 0.01
				then out.Unit:Cross(Vector3.yAxis)
				else Vector3.xAxis
			local tilt = CFrame.fromAxisAngle(axis, -math.rad(TILTS[k]))
			local standing = CFrame.new(ground) * tilt * CFrame.Angles(0, math.rad(TURNS[k]), 0)
			local buried = standing * CFrame.new(0, -s * 1.1, 0)
			local up = standing * CFrame.new(0, s * 0.15, 0)
			part.CFrame = buried
			local delay = rim * 0.05
			animate(function(t)
				local time = t - delay
				if not part.Parent then
					return false
				end
				if time < 0 then
					return true
				elseif time < RISE then
					local a = time / RISE
					part.CFrame = buried:Lerp(up, 1 - (1 - a) ^ 3)
				elseif time < RISE + hold then
					part.CFrame = up
				elseif time < RISE + hold + SINK then
					local a = (time - RISE - hold) / SINK
					part.CFrame = up:Lerp(buried, a * a)
				else
					part:Destroy()
					return false
				end
				return true
			end)
		end
	end
end

-- One loose piece `part` (size about `s`) flying from where it is at `velocity` under gravity, turning its own way
-- (`k` picks the turn), until it lands; it lies there a moment, then sinks into the floor.
local function fly(part: BasePart, s: number, velocity: Vector3, k: number, params: RaycastParams)
	local start = part.Position
	local spin = part.CFrame.Rotation
	local landed: CFrame? = nil
	local landedAt = 0
	local lookedAt = 0 -- the floor is looked for 30 times a second, whatever the frame rate
	animate(function(t)
		if not part.Parent then
			return false
		end
		if not landed then
			local p = start + velocity * t + Vector3.yAxis * (-0.5 * GRAVITY * t * t)
			local turn = CFrame.Angles(math.rad(TILTS[k] * 6 * t), math.rad(TURNS[k] * 2 * t), 0)
			part.CFrame = CFrame.new(p) * turn * spin
			if t > 0.1 and velocity.Y - GRAVITY * t < 0 and t - lookedAt >= 1 / 30 then
				lookedAt = t
				local ground = floorAt(p, params)
				if ground and p.Y <= ground.Y + s * 0.3 then
					landed = CFrame.new(ground) * turn * spin
					landedAt = t
					part.CFrame = landed :: CFrame
				end
			end
			if t > 3 then
				part:Destroy()
				return false
			end
		else
			local since = t - landedAt
			if since > 1.2 then
				local a = math.min((since - 1.2) / SINK, 1)
				-- straight down into the floor, whichever way the piece happens to lie
				part.CFrame = (landed :: CFrame) - Vector3.yAxis * s * 1.2 * a * a
				if a >= 1 then
					part:Destroy()
					return false
				end
			end
		end
		return true
	end)
end

--- `count` smaller pieces thrown up and out from `centre`, `speed` studs/s, landing and sinking.
function Crater.throw(centre: Vector3, count: number, speed: number, scale: number)
	local params = floorParams()
	local _, material, colour = floorAt(centre, params)
	for i = 1, count do
		local k = 1 + (i * 3 - 1) % #SIZES
		local s = SIZES[k] * 0.45 * scale
		local part = block(Vector3.new(s, s * 0.8, s * 1.1), material, colour)
		part.CFrame = CFrame.new(centre + Vector3.yAxis * 0.5)
			* CFrame.Angles(math.rad(TILTS[k] * 6), math.rad(TURNS[k]), 0)
		local angle = math.rad(TURNS[k] + i * 29)
		local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local velocity = out * speed * (0.5 + 0.1 * (k % 5))
			+ Vector3.yAxis * speed * (0.9 + 0.08 * (k % 4))
		fly(part, s, velocity, k, params)
	end
end

--- `count` loose rocks made of the floor at `centre`, for an effect that moves them itself (the tornado's orbit).
function Crater.rocks(centre: Vector3, count: number, scale: number): { BasePart }
	local _, material, colour = floorAt(centre, floorParams())
	local rocks = {}
	for i = 1, count do
		local s = SIZES[1 + (i * 3 - 1) % #SIZES] * 0.5 * scale
		rocks[i] = block(Vector3.new(s, s * 0.8, s * 1.1), material, colour)
	end
	return rocks
end

--- Lets such a rock go at `velocity`: it flies, lands and sinks like any thrown piece.
function Crater.release(rock: BasePart, velocity: Vector3, index: number)
	fly(rock, rock.Size.X, velocity, 1 + index % #TILTS, floorParams())
end

--- A short screen tint for the biggest hits (HBG turns the screen orange for its biggest blows, JJS's Red tints it
--- red): only for this client, only when the hit is within `range` studs of the camera.
function Crater.tint(at: Vector3, colour: Color3, strength: number, seconds: number, range: number)
	local camera = Workspace.CurrentCamera
	if not camera or (camera.CFrame.Position - at).Magnitude > range then
		return
	end
	local effect = Instance.new("ColorCorrectionEffect")
	effect.Name = "HT_KitTint"
	effect.TintColor = Color3.new(1, 1, 1):Lerp(colour, strength)
	effect.Brightness = 0.06 * strength
	effect.Parent = game:GetService("Lighting")
	animate(function(t)
		local a = math.min(t / seconds, 1)
		effect.TintColor = Color3.new(1, 1, 1):Lerp(colour, strength * (1 - a) ^ 2)
		effect.Brightness = 0.06 * strength * (1 - a)
		if a >= 1 then
			effect:Destroy()
			return false
		end
		return true
	end)
end

return Crater
