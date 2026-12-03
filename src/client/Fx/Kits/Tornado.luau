--!strict
-- Tornado - the Tempest's Twister (redo v2). Decoration on this client only.
--
-- Built from what the references share (study/refs/combat_games/sheets: tsb_tornado_overview = TSB's "Terrible
-- Tornado" jR6sVC5OhTw, sand_tornado_overview = g4zzsvxhxpw, mana_tornado_overview = LoAPoulqIBw):
--   bands   streaks of wind that really go ROUND the funnel, at many heights, each its own speed and width (TSB).
--           Trails on points that orbit, so they wrap in 3D; the old one was flat discs dropped at three heights.
--   rings   thin uneven crescents stacked up the funnel, spinning (all three).
--   sweeps  long thin crescents running wide round the foot, outside the funnel (the sand and mana tornadoes).
--   foot    puffs rolling out along the floor (sand, TSB).
--   rocks   solid pieces of the floor carried round and round, let go outward when it ends (TSB).
-- The funnel is narrow at the floor and widest at the top. Nothing is random: each band has its own fixed numbers.

local Workspace = game:GetService("Workspace")

local FxKit = require(script.Parent.Parent.FxKit)
local Crater = require(script.Parent.Crater)

local Tornado = {}
Tornado.__index = Tornado

type Band = { up: number, speed: number, wide: number, phase: number, wobble: number, colour: string }

-- up: how far up the funnel (0 to 1); speed: radians a second; wide: the band's height in studs.
local BANDS: { Band } = {
	{ up = 0.04, speed = 19, wide = 0.9, phase = 0.0, wobble = 0.02, colour = "white" },
	{ up = 0.11, speed = 17, wide = 1.3, phase = 2.2, wobble = 0.03, colour = "light" },
	{ up = 0.19, speed = 18, wide = 0.9, phase = 4.1, wobble = 0.05, colour = "hot" },
	{ up = 0.27, speed = 16, wide = 1.8, phase = 1.1, wobble = 0.04, colour = "deep" },
	{ up = 0.34, speed = 17, wide = 1.4, phase = 5.3, wobble = 0.06, colour = "white" },
	{ up = 0.42, speed = 15, wide = 2.0, phase = 3.0, wobble = 0.05, colour = "light" },
	{ up = 0.49, speed = 16, wide = 1.1, phase = 0.7, wobble = 0.07, colour = "hot" },
	{ up = 0.57, speed = 14, wide = 2.3, phase = 4.6, wobble = 0.05, colour = "mid" },
	{ up = 0.64, speed = 15, wide = 1.3, phase = 2.7, wobble = 0.06, colour = "white" },
	{ up = 0.72, speed = 13, wide = 2.5, phase = 5.9, wobble = 0.05, colour = "deep" },
	{ up = 0.80, speed = 14, wide = 1.6, phase = 1.7, wobble = 0.06, colour = "light" },
	{ up = 0.87, speed = 13, wide = 2.2, phase = 3.8, wobble = 0.05, colour = "hot" },
	{ up = 0.94, speed = 13, wide = 1.5, phase = 0.3, wobble = 0.04, colour = "white" },
	{ up = 1.02, speed = 12, wide = 2.0, phase = 4.9, wobble = 0.04, colour = "light" },
}
local ROCKS = 7
local GROW = 0.18 -- seconds to wind up to full size

local function radiusAt(up: number, top: number): number
	return top * (0.22 + 0.78 * up ^ 1.25)
end

local function emitter(parent: Attachment, tex: any, set: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = tex.id
	if tex.cols == 4 and tex.rows == 4 then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	e.LightInfluence = 0
	e.TimeScale = 1 / FxKit.slowness()
	for key, value in set do
		(e :: any)[key] = value
	end
	e.Parent = parent
	return e
end

local function seq(points: { { number } }): NumberSequence
	local out = {}
	for i, p in points do
		out[i] = NumberSequenceKeypoint.new(p[1], p[2])
	end
	return NumberSequence.new(out)
end

--- A tornado standing at `centre` (on the floor), `top` studs in radius at the top and `tall` studs high.
function Tornado.new(
	centre: Vector3,
	top: number,
	tall: number,
	palette: { [string]: Color3 },
	lib: any
)
	local part = Instance.new("Part")
	part.Name = "HT_Tornado"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.new(0.2, 0.2, 0.2)
	part.CFrame = CFrame.new(centre)
	part.Parent = Workspace
	local self = setmetatable({
		part = part,
		top = top,
		tall = tall,
		centre = centre,
		bands = {} :: { { low: Attachment, high: Attachment, trail: Trail } },
		emitters = {} :: { ParticleEmitter },
		rocks = Crater.rocks(centre, ROCKS, 1),
	}, Tornado)

	for i, band in BANDS do
		local low, high = Instance.new("Attachment"), Instance.new("Attachment")
		low.Parent, high.Parent = part, part
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = low, high
		trail.Texture = lib.TrailFullWind2.id
		trail.TextureMode = Enum.TextureMode.Stretch
		trail.Lifetime = (0.28 + 0.04 * (i % 3)) * FxKit.slowness()
		trail.Color = ColorSequence.new(palette[band.colour] or Color3.new(1, 1, 1))
		trail.Transparency = seq({ { 0, 0.05 }, { 0.55, 0.25 }, { 1, 1 } })
		trail.WidthScale = seq({ { 0, 1 }, { 1, 0.25 } })
		trail.LightInfluence = 0
		trail.LightEmission = if band.colour == "deep" then 0 else 0.45
		trail.Brightness = if band.colour == "hot"
			then 4
			elseif band.colour == "deep" then 1
			else 2.6
		trail.Parent = part
		self.bands[i] = { low = low, high = high, trail = trail }
	end

	-- the stacked rings: flat, spinning, kept on the funnel as it travels
	local flat = {
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		Speed = NumberRange.new(0.001),
		LockedToPart = true,
	}
	for level = 1, 4 do
		local up = level / 4
		local at = Instance.new("Attachment")
		at.Position = Vector3.yAxis * tall * up * 0.92
		at.Parent = part
		local size = radiusAt(up, top) * 1.15
		local e = emitter(at, if level % 2 == 0 then lib.Wind2 else lib.Wind5, {
			Rate = 12,
			Lifetime = NumberRange.new(0.22, 0.28),
			Size = seq({ { 0, size * 0.85 }, { 1, size * 1.1 } }),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(620, 820),
			Transparency = seq({ { 0, 1 }, { 0.2, 0.25 }, { 0.6, 0.4 }, { 1, 1 } }),
			Color = ColorSequence.new(palette.light),
			Brightness = 1.8,
			LightEmission = 0.3,
		})
		for key, value in flat do
			(e :: any)[key] = value
		end
		table.insert(self.emitters, e)
	end

	local foot = Instance.new("Attachment")
	foot.Position = Vector3.yAxis * 0.35
	foot.Parent = part
	-- long thin sweeps running wide round the foot
	local sweep = emitter(foot, lib.LibWindC, {
		Rate = 9,
		Lifetime = NumberRange.new(0.3, 0.4),
		Size = seq({ { 0, top * 0.8 }, { 1, top * 1.35 } }),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(480, 620),
		Transparency = seq({ { 0, 1 }, { 0.2, 0.15 }, { 1, 1 } }),
		Color = ColorSequence.new(palette.hot),
		Brightness = 2,
		LightEmission = 0.5,
	})
	for key, value in flat do
		(sweep :: any)[key] = value
	end
	table.insert(self.emitters, sweep)
	-- the soft volume: pale torn wisps turning inside the funnel, so the hard bands have something behind them
	for level = 1, 3 do
		local at = Instance.new("Attachment")
		at.Position = Vector3.yAxis * tall * (0.12 + 0.28 * level)
		at.Parent = part
		local size = radiusAt(0.12 + 0.28 * level, top) * 2.1
		table.insert(
			self.emitters,
			emitter(at, lib.VsCloud, {
				Rate = 14,
				Lifetime = NumberRange.new(0.35, 0.45),
				LockedToPart = true,
				Speed = NumberRange.new(0),
				Size = seq({ { 0, size * 0.8 }, { 1, size * 1.15 } }),
				Rotation = NumberRange.new(0, 360),
				RotSpeed = NumberRange.new(300, 460),
				Transparency = seq({ { 0, 1 }, { 0.3, 0.72 }, { 0.7, 0.78 }, { 1, 1 } }),
				Color = ColorSequence.new(palette.white:Lerp(palette.light, 0.35)),
				Brightness = 1.4,
				LightEmission = 0.1,
				ZOffset = -0.6,
			})
		)
	end
	-- puffs rolling out along the floor, left behind as it travels
	table.insert(
		self.emitters,
		emitter(foot, lib.VsCloudPuffs, {
			Rate = 26,
			Lifetime = NumberRange.new(0.5, 0.8),
			Size = seq({ { 0, 1.2 }, { 0.4, 2.6 }, { 1, 3.2 } }),
			Speed = NumberRange.new(9, 16),
			Drag = 4,
			SpreadAngle = Vector2.new(86, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(60, 140),
			Transparency = seq({ { 0, 0.2 }, { 0.6, 0.5 }, { 1, 1 } }),
			Color = ColorSequence.new(palette.white:Lerp(palette.light, 0.25)),
			Brightness = 2.4,
			LightEmission = 0,
			ZOffset = -0.5,
		})
	)
	return self
end

--- Every frame: `t` seconds since it formed, standing at `centre`.
function Tornado.step(self: any, t: number, centre: Vector3)
	if self.stopped then
		return -- the last frame can come after the end: the rocks are no longer ours
	end
	self.centre = centre
	self.part.CFrame = CFrame.new(centre)
	local grown = math.min(t / GROW, 1)
	grown = 1 - (1 - grown) ^ 2
	for i, band in BANDS do
		local angle = band.phase + band.speed * t
		local up = band.up + band.wobble * math.sin(angle * 0.5 + i) -- tilted, uneven loops
		local y = math.max(up * self.tall * grown, 0.2)
		local half = band.wide / 2
		local r = radiusAt(math.max(up, 0), self.top) * (0.4 + 0.6 * grown)
		local way = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local lean = half * self.top / self.tall * 0.6 -- the band follows the funnel's slope
		self.bands[i].low.Position = way * (r - lean) + Vector3.yAxis * (y - half)
		self.bands[i].high.Position = way * (r + lean) + Vector3.yAxis * (y + half)
	end
	for i, rock in self.rocks do
		local angle = i * 2.4 + (9 + i % 3) * t
		local up = (0.15 + 0.11 * i + 0.25 * t) % 0.95 -- carried upward as they go round
		local r = radiusAt(up, self.top) * (1.02 + 0.06 * (i % 3))
		rock.CFrame = CFrame.new(
			centre
				+ Vector3.new(
					math.cos(angle) * r,
					up * self.tall * grown + 0.3,
					math.sin(angle) * r
				)
		) * CFrame.Angles(t * (3 + i), t * 5, i)
	end
end

--- The end: the wind dies away and the rocks are let go, outward and round.
function Tornado.stop(self: any)
	self.stopped = true
	for _, band in self.bands do
		band.trail.Enabled = false
	end
	for _, e in self.emitters do
		e.Enabled = false
	end
	for i, rock in self.rocks do
		local out = (rock.Position - self.centre) * Vector3.new(1, 0, 1)
		out = if out.Magnitude > 0.01 then out.Unit else Vector3.xAxis
		local round = Vector3.new(-out.Z, 0, out.X)
		Crater.release(rock, out * 18 + round * 16 + Vector3.yAxis * (14 + 3 * (i % 4)), i)
	end
	task.delay(2.5 * FxKit.slowness(), function() -- the fling sound plays from it
		self.part:Destroy()
	end)
end

return Tornado
