--!strict
-- KitFx - the remade elemental kits' specials on screen (design/kits/elemental_kits_blueprint_v1.md, each kit's R and T).
-- Every client plays a special for every fighter, from the same call: the thrower's own client at the press
-- (SpecialController), everyone else's on SpecialStarted. What lands is the server's (SpecialService); this only
-- shows it, timed by the same numbers (Config/CombatConfig.Specials), so a fireball bursts here where it bursts there.
--
-- Built from the M1 effects runtime (Fx/M1/M1Fx: layers of emitters on a carrier, emitted once, cleaned up together)
-- on small invisible anchored parts placed in the world, and from the owner-approved solid pieces (Fx/KitModels: the
-- ice spikes erupting and breaking). Textures: Config/VfxLibrary only. Sounds: Shared/Sfx, the bank's existing roles
-- (new designed sounds are a later sourcing pass: blueprint section 13).

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local FxKit = require(script.Parent.Parent.FxKit)
local Crater = require(script.Parent.Crater)
local AirFx = require(script.Parent.Parent.AirFx)
local DashFx = require(script.Parent.Parent.DashFx)
local StepBurstFx = require(script.Parent.Parent.StepBurstFx)
local Tornado = require(script.Parent.Tornado)
local FrostFx = require(script.Parent.Parent.FrostFx)
local M1Fx = require(script.Parent.Parent.M1.M1Fx)
local PackFx = require(script.Parent.Parent.Pack.PackFx)
local Sets = require(script.Parent.KitM1Sets)

local specials: any = CombatConfig.Specials
local COMBATANT_TAG = "HT_Combatant"
local UP = Vector3.yAxis

local KitFx = {}

-- Which kit's palette each special uses.
local KIT_OF: { [string]: string } = {
	Fireball = "Inferno",
	Combust = "Inferno",
	IceWall = "Frost",
	FrostDash = "Frost",
	Twister = "Tempest",
	GaleStep = "Tempest",
	Feint = "Trickster",
	FeintEvade = "Trickster",
	FlipTrap = "Trickster",
	Maul = "Beast",
	BeastLeap = "Beast",
	DragonBreath = "Dragon",
	Wingbeat = "Dragon",
	Quake = "Bruiser",
	Tackle = "Bruiser",
}

local function paletteOf(skillId: string): { [string]: Color3 }
	return (Sets :: any)[KIT_OF[skillId] or "Inferno"].palette
end

local function flat(v: Vector3): Vector3
	local level = Vector3.new(v.X, 0, v.Z)
	return if level.Magnitude > 0.01 then level.Unit else Vector3.new(0, 0, -1)
end

local function solidParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(COMBATANT_TAG)
	params.RespectCanCollide = true
	params.IgnoreWater = true
	return params
end

-- A small invisible anchored part at `cf`, gone after `life` seconds: a carrier for effects that stay in the world.
local function spot(cf: CFrame, life: number): BasePart
	local part = Instance.new("Part")
	part.Name = "HT_KitFxSpot"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.new(0.2, 0.2, 0.2)
	part.CFrame = cf
	part.Parent = workspace
	Debris:AddItem(part, life * FxKit.slowness() + 0.5)
	return part
end

-- Plays `layers` at `cf` (its +Y is the way speeds go) on `on` (welded to it) or on a new spot in the world.
local function burst(
	skillId: string,
	cf: CFrame,
	layers: { any },
	scale: number?,
	on: BasePart?,
	ending: number?
): { ParticleEmitter }
	local finish = ending or 0.9
	local body = on or spot(cf, finish)
	return M1Fx.play(body, layers, paletteOf(skillId), { here = { cframe = cf } }, {
		unit = 1,
		scale = scale or 1,
		countScale = 1,
		hot = 1,
		finisher = true,
		spinSign = 1,
		ending = finish,
		name = "HT_KitFx",
		quality = FxKit.QUALITY,
	})
end

-- A layer, with defaults (sizes in studs, at the "here" anchor).
local function L(t: { [string]: any }): any
	t.at = t.at or "here"
	t.count = t.count or 1
	t.bright = t.bright or 2
	t.life = t.life or { 0.3 }
	t.colour = t.colour or "light"
	return t
end

local function floorAt(position: Vector3): Vector3
	return FxKit.floorUnder(position + UP * 2, 12) or (position - UP * 3)
end

local function sound(role: string, at: Instance?, options: { [string]: any }?)
	Sfx.play(role, at, 0.06, options)
end

-- Runs `step(t)` every frame for `seconds` (scaled by the review's slow motion), while `alive()` holds.
local function every(seconds: number, step: (t: number, dt: number) -> boolean?)
	task.spawn(function()
		local started = os.clock()
		local last = started
		while true do
			RunService.Heartbeat:Wait()
			local now = os.clock()
			local t = (now - started) / FxKit.slowness()
			if t > seconds then
				return
			end
			if step(t, (now - last) / FxKit.slowness()) == false then
				return
			end
			last = now
		end
	end)
end

local function later(seconds: number, f: () -> ())
	task.delay(seconds * FxKit.slowness(), f)
end

-- ---- shared pieces -------------------------------------------------------------------------------------------------

local function flash(size: number): any
	return L({
		name = "flash",
		tex = Lib.Flare134New,
		size = size,
		life = { 0.05 },
		colour = "white",
		bright = 5,
		emit = 1,
		z = 2,
	})
end

local function groundRing(tex: any, from: number, to: number, colour: string, life: number): any
	return L({
		name = "ground ring",
		tex = tex,
		orient = "flat",
		size = { { 0, from }, { 0.35, to * 0.85 }, { 1, to } },
		life = { life },
		colour = colour,
		bright = 2,
		emit = 0.5,
		transp = { { 0, 0.1 }, { 0.6, 0.3 }, { 1, 1 } },
		z = 0.5,
	})
end

local function smoke(tex: any, size: number, colour: string, life: number, count: number?): any
	return L({
		name = "smoke",
		tex = tex,
		size = size,
		life = { life * 0.8, life },
		count = count or 2,
		colour = colour,
		bright = 0.9, -- a dark colour dimmed as well draws as a flat black blob (seen in game)
		emit = 0,
		speed = { 2, 5 },
		drag = 3,
		spread = { 70, 70 },
		rot = { 0, 360 },
		transp = { { 0, 0.15 }, { 0.6, 0.3 }, { 1, 1 } },
		z = -0.5,
	})
end

-- Dust rolling out over the floor: shaded puffs thrown sideways to about `reach` studs. (GroundDustWide, used here
-- before, has no transparency: without additive light it paints a solid square on the floor, seen in game.)
local function rollDust(reach: number, colour: string, life: number): any
	return L({
		name = "rolling dust",
		tex = Lib.VsCloudPuffs,
		size = { { 0, 1 }, { 0.4, 1.6 + reach * 0.14 }, { 1, 2 + reach * 0.2 } },
		life = { life * 0.8, life },
		count = math.round(7 + reach * 0.7),
		colour = colour,
		bright = 0.9,
		emit = 0,
		speed = { reach * 2.4, reach * 4.2 },
		drag = 4,
		spread = { 88, 88 },
		accel = Vector3.new(0, -30, 0),
		rot = { 0, 360 },
		transp = { { 0, 0.1 }, { 0.5, 0.3 }, { 1, 1 } },
		z = -0.3,
	})
end

local function sparks(tex: any, count: number, speed: number, colour: string): any
	return L({
		name = "sparks",
		tex = tex,
		size = { { 0, 0.35 }, { 1, 0 } },
		life = { 0.25, 0.45 },
		count = count,
		colour = colour,
		bright = 8,
		emit = 1,
		speed = { speed * 0.6, speed },
		drag = 5,
		spread = { 80, 80 },
		accel = Vector3.new(0, -20, 0),
		z = 1,
	})
end

-- ---- INFERNO -------------------------------------------------------------------------------------------------------

local function fireBlast(at: Vector3, radius: number)
	local cf = CFrame.new(at)
	-- REDO v2: the fire references' explosion (the fire moveset wauPbM7qSWE;
	-- research v1 section 2): a big billowing cream-to-orange puff, long rays, then a DARK smoke puff rolling up after
	-- the bright part is gone, and the screen warmed for a moment.
	Crater.tint(at, Color3.fromRGB(255, 150, 70), 0.3, 0.25, 40)
	-- An artist's original explosion in fire colours, made for a blast of radius 9 (owner 2026-12-02: "Yes, put it in").
	-- What follows is the old blast, for a place that has the scripts but not the model.
	if PackFx.play("InfernoBlast", at, radius / 9) then
		return
	end
	burst("Fireball", cf, {
		L({
			name = "billow",
			tex = Lib.VsCartoonSmoke,
			size = { { 0, radius * 0.6 }, { 0.4, radius * 1.0 }, { 1, radius * 1.15 } },
			life = { 0.45, 0.6 },
			count = 4,
			colour = "mid",
			bright = 1.2,
			emit = 0.5,
			speed = { 6, 12 },
			drag = 4,
			spread = { 180, 180 },
			z = 0.8,
		}),
		L({
			name = "blast rays",
			orient = "along",
			tex = Lib.CapsuleStreak,
			size = { { 0, 0.6 }, { 1, 0.1 } },
			life = { 0.12, 0.18 },
			count = 10,
			colour = "white",
			bright = 8,
			emit = 1,
			speed = { 90, 130 },
			drag = 12,
			spread = { 180, 180 },
			squash = { { 0, 3 }, { 1, 2.5 } }, -- positive = long along the flight (measured)
			z = 1.5,
		}),
		flash(radius * 0.7),
		L({
			name = "fire ball",
			tex = Lib.VsFlamePuffs,
			size = { { 0, radius * 0.5 }, { 0.3, radius * 0.9 }, { 1, radius } },
			life = { 0.45, 0.6 },
			count = 6,
			colour = "light",
			bright = 2.2,
			emit = 0.6,
			speed = { 4, 10 },
			drag = 6,
			spread = { 180, 180 },
			rot = { 0, 360 },
			z = 1,
		}),
		L({
			name = "fire core",
			tex = Lib.VsPuffExplosion,
			size = radius * 0.8,
			life = { 0.4 },
			count = 1,
			colour = "hot",
			bright = 5,
			emit = 1,
			z = 1.2,
		}),
		L({
			name = "fire dark",
			tex = Lib.VsFlamePuffs,
			size = radius * 0.95,
			life = { 0.5 },
			count = 3,
			colour = "dark",
			bright = 0,
			emit = 0,
			speed = { 2, 6 },
			spread = { 180, 180 },
			rot = { 0, 360 },
			z = 0.2,
		}),
		sparks(Lib.CapsuleStreak, 14, 45, "hot"),
		L({
			name = "embers",
			tex = Lib.GlowingEmbers,
			size = { { 0, 0.5 }, { 1, 0 } },
			life = { 0.6, 0.9 },
			count = 10,
			colour = "hot",
			bright = 6,
			emit = 1,
			speed = { 12, 24 },
			drag = 3,
			spread = { 90, 90 },
			accel = Vector3.new(0, 6, 0),
			z = 1,
		}),
		smoke(Lib.SmokeInkBurst, radius * 1.1, "smoke", 0.9, 3),
	}, 1, nil, 1)
	local floor = floorAt(at)
	burst("Fireball", CFrame.new(floor + UP * 0.15), {
		groundRing(Lib.RingBurstTwotone, 1, radius * 2.4, "light", 0.45),
		L({
			name = "scorch",
			tex = Lib.SmokeInkBurst,
			orient = "flat",
			size = radius * 1.4,
			life = { 1.2 },
			colour = "dark",
			bright = 0,
			emit = 0,
			static = true,
			transp = { { 0, 0.2 }, { 0.7, 0.4 }, { 1, 1 } },
			z = -1,
		}),
	}, 1, nil, 1.3)
	-- the dark smoke after the fire (the reference's last beat: a charcoal puff rolling up as the orange dies)
	later(0.15, function()
		burst("Fireball", CFrame.new(at), {
			L({
				name = "after smoke",
				tex = Lib.VsCloudPuffs,
				size = { { 0, radius * 0.9 }, { 1, radius * 1.5 } },
				life = { 0.9, 1.2 },
				count = 5,
				colour = "smoke", -- near-black flattened the puffs' shading into blots
				bright = 1,
				emit = 0,
				speed = { 3, 7 },
				drag = 2,
				spread = { 60, 60 },
				accel = Vector3.new(0, 4, 0),
				rot = { 0, 360 },
				transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
				z = 0.2,
			}),
		}, 1, nil, 1.4)
	end)
end

local function fireball(character: Model, root: BasePart, look: Vector3)
	local cfg = specials.Fireball
	local arm = character:FindFirstChild("Right Arm")
	if arm and arm:IsA("BasePart") then
		-- the tell: flames swelling round the drawn-back fist
		burst("Fireball", arm.CFrame * CFrame.new(0, -1, 0), {
			L({
				name = "fist flames",
				tex = Lib.FlameTongue,
				size = { { 0, 0.6 }, { 1, 1.4 } },
				life = { 0.18, 0.24 },
				count = 4,
				colour = "light",
				bright = 4,
				emit = 0.7,
				speed = { 2, 4 },
				spread = { 180, 180 },
				rot = { 0, 360 },
				z = 1,
			}),
			L({
				name = "fist core",
				tex = Lib.LensGlint,
				size = { { 0, 0.6 }, { 1, 1.1 } },
				life = { cfg.Startup },
				colour = "hot",
				bright = 6,
				emit = 1,
				z = 1.2,
			}),
		}, 1, arm, cfg.Startup + 0.1)
	end
	sound("swing_heavy", root, { pitch = 0.8, volume = 0.9 })
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		local at = root.Position + Vector3.new(0, 1, 0) + look * 2
		local ball = spot(CFrame.new(at), cfg.Range / cfg.Speed + 1)
		local travelled = 0
		local done = false
		local params = solidParams()
		local nextPuff = 0
		every(cfg.Range / cfg.Speed + 0.1, function(t, dt)
			if done then
				return false
			end
			local step = math.min(cfg.Speed * dt, cfg.Range - travelled)
			local wall = workspace:Raycast(at, look * step, params)
			local nextAt = if wall then wall.Position else at + look * step
			local met = false
			for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
				local theirs = other ~= character and other:FindFirstChild("HumanoidRootPart")
				if theirs and theirs:IsA("BasePart") then
					local p = theirs.Position
					local line = nextAt - at
					local len = line:Dot(line)
					local u = if len > 1e-6 then math.clamp((p - at):Dot(line) / len, 0, 1) else 0
					if (p - (at + line * u)).Magnitude <= cfg.Radius then
						nextAt = p
						met = true
						break
					end
				end
			end
			at = nextAt
			travelled += step
			ball.CFrame = CFrame.new(at)
			if t >= nextPuff then
				nextPuff = t + 0.035
				burst(
					"Fireball",
					CFrame.lookAt(at, at - look) * CFrame.Angles(-math.pi / 2, 0, 0),
					{
						L({
							name = "ball",
							tex = Lib.VsFlamePuffs,
							size = { { 0, 2.6 }, { 1, 1.2 } },
							life = { 0.22 },
							count = 1,
							colour = "light",
							bright = 3.5,
							emit = 0.6,
							rot = { 0, 360 },
							z = 1,
						}),
						L({
							name = "ball core",
							tex = Lib.LensGlint,
							size = 1.6,
							life = { 0.06 },
							count = 1,
							colour = "hot",
							bright = 6,
							emit = 1,
							z = 1.3,
						}),
						L({
							name = "ball smoke",
							tex = Lib.VsCartoonSmoke,
							size = { { 0, 1.4 }, { 1, 2.2 } },
							life = { 0.35 },
							count = 1,
							colour = "dark",
							bright = 0,
							emit = 0,
							speed = { 4, 6 },
							transp = { { 0, 0.3 }, { 1, 1 } },
							z = -0.5,
						}),
					},
					1,
					nil,
					0.4
				)
			end
			if met or wall or travelled >= cfg.Range then
				done = true
				-- off the wall it hit, or half the burst draws inside it (seen in Studio 2026-12-03)
				fireBlast(if wall then at + wall.Normal * 1.6 else at, cfg.Blast)
				sound("fire_blast", ball)
				return false
			end
			return true
		end)
	end)
end

local function combust(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.Combust
	local start = root.Position
	later(cfg.Startup, function()
		local floor = floorAt(start)
		-- REDO v2: the launch cracks the floor under it (the references' ground hits: solid chunks, a warm tint)
		Crater.ring(floor, 1.4, 4.5, 9, 1.2, 0.8)
		Crater.tint(floor, Color3.fromRGB(255, 140, 60), 0.28, 0.25, 40)
		-- an artist's original pillar of fire, not layers of ours
		PackFx.play("FirePillar", floor + UP * 3.9)
		sound("fire_launch", root)
		-- a fire trail off the feet while rising
		every(0.45, function(t)
			if not root.Parent then
				return false
			end
			if math.floor(t / 0.05) ~= math.floor((t - 1 / 60) / 0.05) then
				burst("Combust", CFrame.new(root.Position - UP * 2.5), {
					L({
						name = "trail",
						tex = Lib.VsFlamePuffs,
						size = { { 0, 1.6 }, { 1, 0.4 } },
						life = { 0.3 },
						colour = "light",
						bright = 3,
						emit = 0.6,
						rot = { 0, 360 },
					}),
				}, 1, nil, 0.4)
			end
			return true
		end)
	end)
end

-- ---- FROST ---------------------------------------------------------------------------------------------------------

local function glacier(_character: Model, root: BasePart, look: Vector3)
	local cfg = specials.IceWall
	sound("ice_whoosh", root, { pitch = 0.8 })
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		local start = root.Position
		local floor = floorAt(start)
		burst("IceWall", CFrame.new(floor + UP * 0.2), {
			flash(4),
			groundRing(Lib.RingGlowWhite, 1, 9, "light", 0.35),
			L({
				name = "stomp shards",
				tex = Lib.VsShardBurst,
				size = 4.5,
				life = { 0.35 },
				count = 1,
				colour = "hot",
				bright = 3,
				emit = 0.6,
				z = 1,
			}),
			smoke(Lib.SmokeSwirlPale, 4, "light", 0.6, 2),
		}, 1, nil, 0.8)
		-- one sound for the whole run of spikes (it rings the length of the run)
		sound("ice_wall", root)
		-- The archived Frost kit's Glacier eruption (Fx/FrostFx.strike, reviewed with the owner over ice-1 to ice-17):
		-- about twenty crystals of very different sizes leaning OUT of one white flash, the PSYCHIS "Ice Eruption"
		-- fan (YouTube nOloysSOoGY; design/kits/combat_research_v1.md section 2).
		-- GONE 2026-12-06: the run of crystals past the fan. Only two or three of them fitted inside the move's reach,
		-- so they stood beside the eruption as a few stray spikes. The owner, seeing them on film: "the weird small
		-- spikes on the stomp have to go". Nothing is drawn along the rest of the move's reach now.
		FrostFx.strike(root, look)
	end)
end

-- The low cold mist beside Frost's slide (PackFx's WhiteFog, see frostDash).
local FROST_MIST_STEP = 1.5 -- studs slid between puffs, as on the board the owner picked from
local FROST_MIST_MOVING = 20 -- studs a second: the approved ice trail's own measure of the slide (FrostFx TRAIL_MOVING)
local FROST_MIST_HOST = Vector3.new(2, 0.4, 2) -- the flat part each edge's fog sits on, as on the board
local FROST_MIST_SIDE = 3 -- studs from the path's middle to where the mist rises: the ice trail is about 6 wide
local FROST_MIST_HOSTS = 6 -- parts the puffs come off in turn: a slow frame (5 studs) lets out about 4 puffs
local FROST_MIST_LONGEST = 1.5 -- seconds: the mist gives up if the slide somehow never ends

local function frostDash(_character: Model, root: BasePart, look: Vector3)
	local cfg = specials.FrostDash
	sound("ice_freeze", root)
	-- The archived Frost kit's Frostbite (Fx/FrostFx, owner-reviewed): a burst of ice where it sets off, and the
	-- approved trail of flat ice laid behind it.
	FrostFx.frostbite(root, look, cfg.Seconds)
	-- NOT YET: real smoke in icy white where it sets off, in place of the navy blob the burst used to leave (the owner,
	-- 2026-12-06: "Icy white real smoke"). Three builds from the Bruiser's cloud ("Cloud1" of DustBlast) failed review:
	-- too faint; then rising into curls 2.4 character heights tall; then, slowed, a still cream ball (the texture is tan
	-- under any tint). The source is wrong for a cold white smoke; the owner picks one from the filmed fog board.
	-- GONE 2026-12-06: three layers fired every 0.04 s along the path ("frost trail", "frost glints", "frost sheet",
	-- added 2026-12-03 on top of the approved trail). With the wake in FrostFx they made the row of glowing blue balls
	-- behind the body.
	-- The low cold mist: ONE layer of an artist's effect, fog A of the board the owner picked from ("A follows the
	-- body", 2026-12-06), a third stronger ("A third stronger"), rising from the ice trail's two edges and drifting out
	-- over the grass ("Beside the trail"), since on the white ice it cannot be seen. One puff for every FROST_MIST_STEP
	-- studs slid, from the left and right edge in turn, from the moment the body starts sliding until it slows out of
	-- the slide: the same measure the approved trail uses, so the mist runs the trail's whole length. Each puff comes
	-- off a flat part on the floor at the edge, facing away from the path: its box spreads the puffs and its front
	-- throws them outward. The parts take turns (odd ones the right edge, even ones the left), so no part is moved
	-- twice in one frame even when a slow frame lets out several puffs, which would pile them where it last stood.
	local edges: { BasePart } = {}
	for _ = 1, FROST_MIST_HOSTS do
		local fog = PackFx.layer("WhiteFog")
		if not fog then
			for _, edge in edges do
				edge:Destroy()
			end
			return
		end
		local host = Instance.new("Part")
		host.Name = "HT_FrostMist"
		host.Anchored = true
		host.CanCollide = false
		host.CanQuery = false
		host.CanTouch = false
		host.Transparency = 1
		host.Size = FROST_MIST_HOST
		host.CFrame = CFrame.new(floorAt(root.Position) + UP * 0.4)
		fog.Parent = host
		host.Parent = Workspace
		table.insert(edges, host)
	end
	-- Counted from where the body stood at the key, and each puff let out at its own point along the path: one frame
	-- can carry the body 5 studs (measured at the start of the slide), and counting from the first frame's spot left
	-- the slide's first stretch bare.
	local last = root.Position
	local owed = 0 -- studs along the path to the next puff
	local slid = false
	local turn = 1
	every(FROST_MIST_LONGEST, function()
		if not root.Parent then
			return false
		end
		local moving = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local at = root.Position
		if moving.Magnitude <= FROST_MIST_MOVING then
			if slid then
				return false -- slowed out of the slide: the mist ends where the trail does
			end
			return
		end
		slid = true
		local path = (at - last) * Vector3.new(1, 0, 1)
		local length = path.Magnitude
		local ahead = if length > 0.01 then path.Unit else moving.Unit
		local right = ahead:Cross(UP)
		while owed <= length do
			local out = right * (if turn % 2 == 1 then 1 else -1)
			local edge = floorAt(last + ahead * owed) + UP * 0.4 + out * FROST_MIST_SIDE
			local host = edges[turn]
			host.CFrame = CFrame.lookAt(edge, edge + out)
			local fog = host:FindFirstChildWhichIsA("ParticleEmitter")
			if fog then
				fog:Emit(1)
			end
			turn = turn % FROST_MIST_HOSTS + 1
			owed += FROST_MIST_STEP
		end
		owed -= length
		last = at
		return
	end)
	-- the last puffs live 1.3 s
	later(FROST_MIST_LONGEST + 1.5, function()
		for _, edge in edges do
			edge:Destroy()
		end
	end)
end

-- ---- TEMPEST -------------------------------------------------------------------------------------------------------

local function twister(_character: Model, root: BasePart, look: Vector3)
	local cfg = specials.Twister
	sound("dash", root, { pitch = 0.7, volume = 0.8 })
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		local centre = floorAt(root.Position + look * cfg.Ahead)
		local params = solidParams()
		-- REDO v2: the funnel is its own module (Kits/Tornado): wind bands that orbit it in 3D, stacked rings, rocks
		-- carried round, from TSB's and two showcase tornadoes. It stands a little taller than it hits.
		local tornado = Tornado.new(centre, cfg.Radius, cfg.Tall * 1.5, paletteOf("Twister"), Lib)
		Crater.ring(centre, 1.2, 3.6, 8, 0.6, 0.6) -- the floor breaks where it forms
		sound("wind_twister", tornado.part, { cut = cfg.Seconds + 0.2 })
		tornado:step(0, centre)
		every(cfg.Seconds, function(t, dt)
			local move = look * cfg.Speed * dt
			if not workspace:Raycast(centre + UP * 2, move, params) then
				centre += move
			end
			tornado:step(t, centre)
			return true
		end)
		later(cfg.Seconds, function()
			tornado:stop()
			burst("Twister", CFrame.new(centre + UP * 2), {
				flash(4),
				L({
					name = "fling ring",
					tex = Lib.LibShockFlip,
					orient = "flat",
					size = { { 0, 2 }, { 1, 12 } },
					life = { 0.35 },
					colour = "light",
					bright = 2,
					emit = 1,
					z = 0.5,
				}),
				smoke(Lib.SmokePuffRing, 4, "light", 0.6, 3),
				sparks(Lib.LibLight, 10, 40, "hot"),
			}, 1, nil, 0.8)
			sound("launch", tornado.part, { volume = 0.8 })
		end)
	end)
end

local function galeStep(_character: Model, root: BasePart, look: Vector3)
	local cfg = specials.GaleStep
	local from = root.Position
	sound("dash", root, { pitch = 1.3, volume = 0.8 })
	later(cfg.Startup, function()
		burst("GaleStep", CFrame.new(from), {
			L({
				name = "vanish puff",
				tex = Lib.SmokePuffRing,
				size = 4,
				life = { 0.4 },
				colour = "light",
				bright = 1,
				emit = 0.2,
				z = 0.5,
			}),
			L({
				name = "vanish wisps",
				tex = Lib.WispTornGrey,
				size = 3,
				life = { 0.35 },
				count = 3,
				colour = "hot",
				bright = 1.5,
				emit = 0.3,
				speed = { 3, 6 },
				spread = { 90, 90 },
				rot = { 0, 360 },
			}),
		}, 1, nil, 0.6)
		burst("GaleStep", CFrame.lookAt(from, from + look) * CFrame.Angles(-math.pi / 2, 0, 0), {
			L({
				name = "path streaks",
				tex = Lib.LibLight,
				orient = "along",
				size = { { 0, 0.6 }, { 1, 0 } },
				life = { 0.2 },
				count = 6,
				colour = "hot",
				bright = 5,
				emit = 1,
				speed = { 60, 90 },
				drag = 4,
				spread = { 6, 6 },
				squash = { { 0, 3 }, { 1, 2 } }, -- positive = long along the flight (measured)
			}),
		}, 1, nil, 0.4)
	end)
	later(cfg.Startup + cfg.Seconds + 0.06, function()
		if not root.Parent then
			return
		end
		sound("wind_pop", root)
		-- an artist's original slash as green wind; what follows is the old arrival, for a place without the model
		if PackFx.play("GaleSlash", root.Position, 1) then
			return
		end
		burst("GaleStep", CFrame.new(root.Position), {
			L({
				name = "vacuum",
				tex = Lib.LibShockFlip,
				orient = "flat",
				size = { { 0, cfg.Radius * 2.2 }, { 1, 1 } },
				life = { 0.3 },
				colour = "light",
				bright = 2.5,
				emit = 1,
				z = 0.5,
			}),
			L({
				name = "vacuum halo",
				tex = Lib.VsGroundWind,
				orient = "flat",
				size = { { 0, cfg.Radius * 2.6 }, { 1, 2 } },
				life = { 0.35 },
				colour = "mid",
				bright = 1.5,
				emit = 0.5,
				spin = { -500, -400 },
				z = 0.4,
			}),
			L({
				name = "inflow",
				tex = Lib.VsCrescents,
				size = { { 0, 3 }, { 1, 1 } },
				life = { 0.3 },
				count = 4,
				colour = "hot",
				bright = 3,
				emit = 0.6,
				rot = { 0, 360 },
				spin = { -400, -300 },
				z = 0.8,
			}),
		}, 1, nil, 0.6)
	end)
end

-- ---- TRICKSTER -----------------------------------------------------------------------------------------------------

local function feint(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.Feint
	local nextAt = 0
	every(cfg.Startup + cfg.Window, function(t)
		if not root.Parent or root.Parent:GetAttribute("HT_Casting") == nil and t > 0.2 then
			return false
		end
		if t >= nextAt then
			nextAt = t + 0.12
			burst("Feint", root.CFrame, {
				L({
					name = "shimmer",
					tex = Lib.VsSparkles,
					size = { { 0, 0.5 }, { 1, 0 } },
					life = { 0.4 },
					count = 2,
					colour = if math.random() > 0.5 then "light" else "mid",
					bright = 4,
					emit = 1,
					speed = { 2, 4 },
					spread = { 180, 180 },
					accel = Vector3.new(0, 5, 0),
				}),
			}, 1, root, 0.5)
		end
		return true
	end)
end

local function feintEvade(character: Model, foeAt: Vector3)
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		burst("FeintEvade", CFrame.new(root.Position), {
			L({
				name = "afterimage pop",
				tex = Lib.SmokePuffRing,
				size = 4.5,
				life = { 0.45 },
				colour = "mid",
				bright = 1.2,
				emit = 0.2,
				z = 0.5,
			}),
			L({
				name = "confetti",
				tex = Lib.VsConfetti,
				size = { { 0, 0.4 }, { 1, 0.2 } },
				life = { 0.5, 0.7 },
				count = 12,
				colour = "hot",
				bright = 4,
				emit = 1,
				speed = { 8, 16 },
				drag = 4,
				spread = { 180, 180 },
				accel = Vector3.new(0, -12, 0),
				spin = { 120, 300 },
			}),
			L({
				name = "sparkle burst",
				tex = Lib.VsSparkles,
				size = 2.5,
				life = { 0.35 },
				colour = "light",
				bright = 5,
				emit = 1,
				z = 1,
			}),
		}, 1, nil, 0.8)
		sound("trick_whoosh", root)
	end
	later(specials.Feint.Punish, function()
		PackFx.play("VioletHit", foeAt)
	end)
end

local function flipTrap(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.FlipTrap
	local at = floorAt(root.Position) + UP * 0.6
	sound("dash", root, { pitch = 1.6, volume = 0.7 })
	burst("FlipTrap", CFrame.new(at), {
		L({
			name = "laid sparks",
			tex = Lib.VsSparkles,
			size = { { 0, 0.6 }, { 1, 0 } },
			life = { 0.45 },
			count = 5,
			colour = "hot",
			bright = 5,
			emit = 1,
			speed = { 1, 3 },
			spread = { 90, 90 },
		}),
		L({
			name = "fuse",
			tex = Lib.LibSpark,
			size = { { 0, 0.3 }, { 1, 0 } },
			life = { cfg.Fuse },
			count = 3,
			colour = "hot",
			bright = 8,
			emit = 1,
			speed = { 4, 8 },
			drag = 2,
			spread = { 40, 40 },
			accel = Vector3.new(0, -15, 0),
		}),
	}, 1, nil, cfg.Startup + cfg.Fuse + 0.1)
	for pop = 1, cfg.Pops do
		later(cfg.Startup + cfg.Fuse + (pop - 1) * cfg.PopSeconds, function()
			local last = pop == cfg.Pops
			local jitter = Vector3.new(math.random() - 0.5, 0, math.random() - 0.5)
				* (if last then 0 else 4)
			burst("FlipTrap", CFrame.new(at + jitter + UP * 0.6), {
				flash(if last then 5 else 3),
				L({
					name = "pop",
					tex = Lib.VsSparkles,
					size = if last then 5 else 3,
					life = { 0.25 },
					colour = if pop % 2 == 0 then "light" else "hot",
					bright = 5,
					emit = 1,
					z = 1,
				}),
				L({
					name = "pop star",
					tex = Lib.Star149,
					size = { { 0, if last then 3 else 2 }, { 1, 0 } },
					life = { 0.12 },
					colour = "hot",
					bright = 7,
					emit = 1,
					rot = { 0, 90 },
					z = 1.2,
				}),
				L({
					name = "pop smoke",
					tex = Lib.SmokePuffRing,
					size = if last then 4 else 2.5,
					life = { 0.45 },
					colour = "deep",
					bright = 0.9,
					emit = 0,
					z = -0.3,
				}),
				sparks(Lib.VsConfetti, if last then 12 else 5, 22, "light"),
			}, 1, nil, 0.6)
			if pop == 1 then
				-- one sound holds all the pops
				sound("trick_pops", nil)
			end
		end)
	end
end

-- ---- BEAST ---------------------------------------------------------------------------------------------------------

-- The claw marks (owner 2026-12-02: "straight or diagonal facing forward, centered to aim at the torso", smaller, and "red
-- is better than orange"). Three short parallel lines in front of the Beast at torso height, swiped from one end to the
-- other and wiped off the same way. They hang on the Beast's own root, so a lunge can't smear them.
local CLAW_AHEAD = 2.6 -- studs in front: the chest of the one it claws
local CLAW_LENGTH = 3.2 -- long enough for the ends to show past the Beast from behind
local CLAW_GAP = 0.55 -- between neighbouring lines
local CLAW_SWIPE, CLAW_HOLD, CLAW_WIPE = 0.06, 0.05, 0.1 -- s
local CLAW_LOOKS = {
	-- { width, colour, brightness, glow, how far toward the camera }: a dark edge, then the red line on top
	{ 0.42, Color3.fromRGB(70, 0, 8), 1, 0, 0.1 },
	{ 0.24, Color3.fromRGB(255, 30, 36), 2.5, 0.4, 0.2 },
}

local function clawMarks(root: BasePart, slant: number, size: number)
	local holder = Instance.new("Folder")
	holder.Name = "HT_ClawMarks"
	holder.Parent = root
	local way = Vector3.new(math.sin(math.rad(slant)), -math.cos(math.rad(slant)), 0) -- the swipe, always downward
	local side = Vector3.new(-way.Y, way.X, 0)
	local lines = {}
	for index = -1, 1 do
		-- the middle claw is the longest
		local half = way * CLAW_LENGTH * size * (if index == 0 then 0.5 else 0.41)
		local middle = side * index * CLAW_GAP * size + Vector3.new(0, 0, -CLAW_AHEAD)
		local ends: { Attachment } = {} -- tail, widest point, tip
		for i = 1, 3 do
			local point = Instance.new("Attachment")
			point.Name = "HT_Claw"
			point.Position = middle - half
			point.Parent = root
			ends[i] = point
		end
		for _, look in CLAW_LOOKS do
			for i = 1, 2 do -- two halves, so a line is thin at both ends
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = ends[i], ends[i + 1]
				beam.FaceCamera = true
				beam.Segments = 1
				beam.Width0 = if i == 1 then 0 else look[1] * size
				beam.Width1 = if i == 1 then look[1] * size else 0
				beam.Color = ColorSequence.new(look[2])
				beam.Brightness, beam.LightEmission, beam.ZOffset = look[3], look[4], look[5]
				beam.LightInfluence = 0
				beam.Transparency = NumberSequence.new(0)
				beam.Parent = holder
			end
		end
		table.insert(lines, { ends = ends, from = middle - half, to = middle + half })
	end
	local total = CLAW_SWIPE + CLAW_HOLD + CLAW_WIPE
	every(total, function(t)
		local drawn = math.clamp(t / CLAW_SWIPE, 0, 1)
		local wiped = math.clamp((t - CLAW_SWIPE - CLAW_HOLD) / CLAW_WIPE, 0, 1)
		for _, line in lines do
			line.ends[1].Position = line.from:Lerp(line.to, wiped)
			line.ends[2].Position = line.from:Lerp(line.to, (wiped + drawn) / 2)
			line.ends[3].Position = line.from:Lerp(line.to, drawn)
		end
		return true
	end)
	later(total, function()
		holder:Destroy()
		for _, line in lines do
			for _, point in line.ends do
				point:Destroy()
			end
		end
	end)
end

local function rake(root: BasePart, index: number, last: boolean)
	-- the right hand swipes down to the left, the left hand down to the right; the last one is bigger
	clawMarks(root, if index % 2 == 1 then -38 else 38, if last then 1.35 else 1)
	sound("beast_rake", root, { pitch = 1 + index * 0.04 })
end

local function maul(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.Maul
	for index = 1, cfg.Rakes do
		later(cfg.Startup + (index - 1) * cfg.RakeSeconds, function()
			if root.Parent then
				rake(root, index, index == cfg.Rakes)
			end
		end)
	end
end

local function beastLeap(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.BeastLeap
	sound("swing_heavy", root, { pitch = 1.2, volume = 0.8 })
	later(cfg.Startup, function()
		burst("BeastLeap", CFrame.new(floorAt(root.Position) + UP * 0.2), {
			rollDust(3.5, "deep", 0.6),
		}, 1, nil, 0.7)
		local wasUp = false
		local params = solidParams()
		every(cfg.WatchSeconds, function()
			if not root.Parent then
				return false
			end
			local grounded = workspace:Raycast(root.Position, Vector3.new(0, -3.6, 0), params)
				~= nil
			if not grounded then
				wasUp = true
				return true
			end
			if not wasUp then
				return true
			end
			local floor = floorAt(root.Position)
			-- REDO v2: the landing breaks the floor (TSB's downslam slabs, HBG's chunks)
			Crater.ring(floor, 1.8, 5.5, 10, 1.4, 0.9)
			Crater.throw(floor, 5, 26, 0.8)
			burst("BeastLeap", CFrame.new(floor + UP * 0.3), {
				flash(5),
				groundRing(Lib.RingBurstInk, 1, cfg.Radius * 2.3, "dark", 0.5),
				groundRing(Lib.RingBurstTwotone, 1, cfg.Radius * 2, "light", 0.45),
				L({
					name = "crack",
					tex = Lib.VsCrack,
					orient = "flat",
					size = cfg.Radius * 1.4,
					life = { 0.9 },
					colour = "dark",
					bright = 0,
					emit = 0,
					static = true,
					transp = { { 0, 0 }, { 0.7, 0.3 }, { 1, 1 } },
					z = -0.6,
				}),
				L({
					name = "rocks",
					tex = Lib.VsRocks,
					size = { { 0, 0.9 }, { 1, 0.5 } },
					life = { 0.5, 0.7 },
					count = 8,
					colour = "mid",
					bright = 1.5,
					emit = 0,
					speed = { 18, 28 },
					drag = 2,
					spread = { 50, 50 },
					accel = Vector3.new(0, -60, 0),
					static = true,
					spin = { 200, 400 },
					z = 1,
				}),
				smoke(Lib.VsDust, 6, "deep", 0.8, 4),
			}, 1, nil, 1)
			sound("boom_low", root, { pitch = 1.1, volume = 0.9 })
			return false
		end)
	end)
end

-- ---- DRAGON --------------------------------------------------------------------------------------------------------

local DRAGON_FIRE = {
	Color3.fromRGB(255, 246, 216),
	Color3.fromRGB(255, 176, 48),
	Color3.fromRGB(224, 64, 26),
	Color3.fromRGB(122, 15, 12),
}
local COIL_BURST = 0.31 -- s from the coil's start to its burst

-- Wraps each fighter the breath has really hit (the server has stunned them) in the fire coil, once a breath.
local function coilCaught(root: BasePart, look: Vector3, caught: { [Instance]: boolean })
	local cfg = specials.DragonBreath
	for _, other in CollectionService:GetTagged(COMBATANT_TAG) do
		local body = other:FindFirstChild("HumanoidRootPart")
		if
			caught[other]
			or other == root.Parent
			or not body
			or not body:IsA("BasePart")
			or other:GetAttribute("HT_Stunned") == nil
		then
			continue
		end
		local offset = body.Position - root.Position
		local along = offset:Dot(look)
		local side = (Vector3.new(offset.X, 0, offset.Z) - look * along).Magnitude
		if along > 0 and along < cfg.Length + 3 and side < cfg.EndWidth / 2 + 1 then
			caught[other] = true
			PackFx.play("DragonCoil", body.Position - UP * 3, 1, nil, body)
			later(COIL_BURST, function()
				if body.Parent then
					sound("fire_blast", body)
				end
			end)
		end
	end
end

local function dragonBreath(character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.DragonBreath
	local head = character:FindFirstChild("Head")
	burst("DragonBreath", root.CFrame, {
		L({
			name = "draw in",
			tex = Lib.GlowingEmbers,
			size = { { 0, 0.6 }, { 1, 0 } },
			life = { cfg.Startup },
			count = 8,
			colour = "hot",
			bright = 6,
			emit = 1,
			speed = { -8, -5 },
			spread = { 180, 180 },
		}),
	}, 1, if head and head:IsA("BasePart") then head else root, cfg.Startup + 0.1)
	later(cfg.Startup, function()
		local nextAt = 0
		sound("dragon_roar", root, { cut = cfg.Seconds })
		local caught: { [Instance]: boolean } = {} -- who this breath has wrapped in fire
		-- REDO v2: the screen warms as the fire pours (HBG's and JJS's big moves tint the screen)
		Crater.tint(root.Position, Color3.fromRGB(255, 150, 70), 0.22, cfg.Seconds, 40)
		every(cfg.Seconds, function(t)
			if not root.Parent or root.Parent:GetAttribute("HT_Casting") == nil and t > 0.15 then
				return false
			end
			local look = flat(root.CFrame.LookVector)
			local mouth = (
				if head and head:IsA("BasePart") then head.Position else root.Position + UP * 1.5
			) + look * 1.2
			if t >= cfg.Seconds - COIL_BURST then
				coilCaught(root, look, caught) -- so that its burst ends the breath
			end
			if t >= nextAt then
				nextAt = t + 0.04
				local frame = CFrame.lookAt(mouth, mouth + look) * CFrame.Angles(-math.pi / 2, 0, 0)
				burst("DragonBreath", frame, {
					L({
						name = "flame",
						tex = Lib.UniqueFire,
						size = { { 0, 2 }, { 0.5, 6 }, { 1, 8 } },
						life = { 0.4, 0.5 },
						count = 1,
						over = DRAGON_FIRE,
						bright = 2.5,
						emit = 0, -- solid: glow turned the overlapping puffs into one yellow blob
						speed = { 44, 54 },
						drag = 1.2,
						spread = { 7, 7 },
						rot = { 0, 360 },
						spin = { -90, 90 },
					}),
					L({
						name = "flame core",
						tex = Lib.UniqueFire,
						size = { { 0, 1 }, { 1, 4 } },
						life = { 0.28 },
						count = 1,
						colour = "white",
						bright = 2.5,
						emit = 0.2,
						speed = { 50, 58 },
						drag = 1.2,
						spread = { 3, 3 },
						rot = { 0, 360 },
						z = 0.4,
					}),
					L({
						name = "flame smoke",
						tex = Lib.VsCloudPuffs,
						size = { { 0, 1.5 }, { 1, 6 } },
						life = { 0.55, 0.65 },
						count = 1,
						over = { Color3.fromRGB(96, 50, 34), Color3.fromRGB(40, 34, 34) },
						bright = 0.9,
						emit = 0,
						speed = { 32, 38 },
						drag = 1.5,
						spread = { 10, 10 },
						accel = Vector3.new(0, 6, 0),
						transp = { { 0, 1 }, { 0.3, 0.45 }, { 1, 1 } },
						z = -0.5,
					}),
					L({
						name = "flame embers",
						tex = Lib.GlowingEmbers,
						size = { { 0, 0.4 }, { 1, 0 } },
						life = { 0.6 },
						count = 1,
						colour = "hot",
						bright = 6,
						emit = 1,
						speed = { 30, 40 },
						drag = 1.5,
						spread = { 14, 14 },
						accel = Vector3.new(0, -10, 0),
					}),
				}, 1, nil, 0.75)
			end
			return true
		end)
	end)
end

local function wingbeat(_character: Model, root: BasePart, look: Vector3)
	local cfg = specials.Wingbeat
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		local right = Vector3.new(-look.Z, 0, look.X)
		for side = -1, 1, 2 do
			local at = root.Position + right * side * 2.2 + UP * 1
			burst("Wingbeat", CFrame.lookAt(at, at - UP) * CFrame.Angles(-math.pi / 2, 0, 0), {
				L({
					name = "wing",
					tex = Lib.VsCrescents,
					size = 6,
					life = { 0.25 },
					colour = "mid",
					bright = 3,
					emit = 0.5,
					rot = if side > 0 then { 30, 30 } else { 150, 150 }, -- a mirrored pair
					speed = { 12, 16 },
					drag = 4,
					z = 1,
				}),
				L({
					name = "feathers",
					tex = Lib.VsFeathers,
					size = { { 0, 0.8 }, { 1, 0.4 } },
					life = { 0.7, 0.9 },
					count = 5,
					colour = "mid",
					bright = 1.5,
					emit = 0.3,
					speed = { 8, 14 },
					drag = 4,
					spread = { 60, 60 },
					accel = Vector3.new(0, -8, 0),
					static = true,
					spin = { 100, 260 },
				}),
			}, 1, nil, 1)
		end
		local floor = floorAt(root.Position)
		if (root.Position - floor).Magnitude <= cfg.Depth + 3 then
			later(0.08, function()
				burst("Wingbeat", CFrame.new(floor + UP * 0.2), {
					L({
						name = "downdraft",
						tex = Lib.LibShockFlip,
						orient = "flat",
						size = { { 0, 3 }, { 1, cfg.Radius * 2.4 } },
						life = { 0.35 },
						colour = "light",
						bright = 2,
						emit = 1,
						z = 0.5,
					}),
					rollDust(cfg.Radius, "dust", 0.7),
				}, 1, nil, 0.7)
			end)
		end
		sound("dragon_wing", root)
	end)
end

-- ---- BRUISER -------------------------------------------------------------------------------------------------------

local QUAKE_SMOKE_AFTER = 0.18 -- seconds after the slam: when the flash has gone
local QUAKE_SMOKE_SPOTS = 5 -- clouds in the ring
local QUAKE_SMOKE_OUT = 0.42 -- of the move's radius: just outside the heaved floor
local QUAKE_SMOKE_SIZE = 0.6 -- the size the owner picked the cloud at

local function quake(_character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.Quake
	sound("swing_heavy", root, { pitch = 0.7, volume = 0.9 })
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		local floor = floorAt(root.Position)
		local cf = CFrame.new(floor + UP * 0.2)
		-- REMADE 2026-12-05 from ONE reference, layer by layer, filmed at real speed beside it: the "Ground Slam" of
		-- the "Roblox Anime VFX Showcase" (YouTube jLa_4IxpUxc, 17.3 to 24 s; frames, both films and the comparison in
		-- study/refs/vfx_specials/bruiser/). The owner: "yes build it from that reference".
		-- WHAT THE REFERENCE IS: a white-hot burst with a narrow spray of long thin rays shooting UP, about two
		-- character heights; a warm wash over the floor for a few frames; a ball of puffy shaded cream smoke, and more
		-- of it rolling out low; glowing branching cracks across the floor that stay for seconds; heaved slabs and a
		-- few rocks tossed up.
		-- WHAT WAS HERE BEFORE (v2, mixed from three references): filmed at real speed it showed a ring of dark chunks
		-- and a brown see-through dust swirl, and none of its flash, rays or glowing cracks.
		-- KEPT from it: the floor heaving up in solid chunks (Kits/Crater) and the screen tint. GONE: the brown dust
		-- swirl, which the reference does not have. Colours are the Bruiser's own gold and dust, not the reference's
		-- orange-red.
		Crater.ring(floor, 2.6, 9.5, 18, 1.8, 1.25)
		Crater.throw(floor, 9, 34, 1)
		Crater.tint(floor, Color3.fromRGB(255, 170, 90), 0.35, 0.3, 45)
		burst("Quake", cf, {
			L({
				name = "floor wash",
				tex = Lib.MxGlow,
				orient = "flat",
				size = { { 0, 10 }, { 0.2, 17 }, { 1, 18 } },
				life = { 0.3 },
				colour = "wash",
				bright = 2,
				emit = 1,
				transp = { { 0, 0.25 }, { 1, 1 } },
				z = -0.3,
			}),
			L({
				-- the cracks: there at nearly full size at once, and the last thing to go
				name = "cracks",
				tex = Lib.VsCrackWeb,
				orient = "flat",
				size = { { 0, 8 }, { 0.06, 14 }, { 1, 14 } },
				life = { 2.4 },
				count = 3,
				colour = "crack",
				bright = 3,
				emit = 0.8,
				static = true,
				transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
				rot = { -180, 180 },
				z = -0.4,
			}),
			L({
				name = "crack core",
				tex = Lib.VsCrackWeb,
				orient = "flat",
				size = { { 0, 5 }, { 0.06, 8 }, { 1, 8 } },
				life = { 1.3 },
				colour = "crackHot",
				bright = 5,
				emit = 1,
				static = true,
				transp = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
				rot = { -180, 180 },
				z = -0.35,
			}),
			L({
				name = "flash",
				tex = Lib.MxGlow,
				size = { { 0, 5 }, { 0.3, 9 }, { 1, 10 } },
				life = { 0.14 },
				colour = "white",
				bright = 6,
				emit = 1,
				transp = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
				z = 2,
			}),
			L({
				name = "burst",
				tex = Lib.PfChunkStar,
				size = { { 0, 5 }, { 0.25, 8.5 }, { 1, 9 } },
				life = { 0.2 },
				colour = "white",
				bright = 6,
				emit = 1,
				transp = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
				rot = { -180, 180 },
				z = 2.2,
			}),
			L({
				-- the spray of rays straight up: long, thin, fast, in a narrow cone
				name = "rays up",
				tex = Lib.PfStreak,
				orient = "along",
				size = { { 0, 5 }, { 0.5, 4 }, { 1, 0 } },
				squash = { { 0, 2.2 }, { 1, 1.6 } },
				life = { 0.2, 0.38 },
				count = 36,
				colour = "hot",
				bright = 6,
				emit = 1,
				speed = { 90, 170 },
				drag = 7,
				spread = { 11, 11 },
				z = 1.5,
			}),
			L({
				-- a few rocks tossed up. In the first try they were the palette's darkest colour and big, and read
				-- as black blobs in front of the smoke: smaller and stone grey now.
				name = "rocks",
				tex = Lib.VsRocks,
				size = { { 0, 0.8 }, { 1, 0.5 } },
				life = { 0.7, 0.9 },
				count = 10,
				colour = "mid",
				bright = 1.5,
				emit = 0,
				speed = { 34, 50 },
				drag = 1.5,
				spread = { 35, 35 },
				accel = Vector3.new(0, -80, 0),
				spin = { 200, 420 },
				z = 1,
			}),
		}, 1, nil, 2.6)
		-- the smoke: one layer of an artist's original (Fx/Pack/PackFx), a soft cloud in pale stone dust, in place
		-- of two layers of cartoon cloud puffs. It is thrown out LOW, in a ring round the heaved floor, a moment
		-- AFTER the flash, at the size the owner picked it at. (Played once at the middle at full size, its dense
		-- opening was spent under the flash and behind the rubble, and only thin plumes rising showed.)
		later(QUAKE_SMOKE_AFTER, function()
			for index = 1, QUAKE_SMOKE_SPOTS do
				local angle = math.rad(20 + (index - 1) * 360 / QUAKE_SMOKE_SPOTS)
				local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
					* (cfg.Radius * QUAKE_SMOKE_OUT)
				PackFx.play(
					"StoneSmoke",
					floorAt(floor + out + UP * 3) + UP * 0.4,
					QUAKE_SMOKE_SIZE
				)
			end
		end)
		sound("bruiser_quake", root)
	end)
end

-- THE CHARGE, remade 2026-12-05 from ONE reference: RSB Studios' "NEW dash VFX, is it clean?" (YouTube xMybWUghySg,
-- the side view at 5.5 to 6.9 s; frames in study/refs/vfx_specials/bruiser/charge_ref_side.jpg), which the owner
-- sent for the dash. What it shows: three to five long thin white wind lines trailing off the body, one
-- see-through after-image of the body just behind it, and a small white puff of dust at the back foot, with a
-- bigger puff where it sets off. That is what the game's own approved dash draws (Fx/DashFx), so the Charge IS
-- that dash, at a charge that gives the Bruiser's pale gold, with the drive-off burst and a stomp under each
-- footfall. (Small cream foot puffs were tried too: filmed, they hung at head height, so they were taken out.)
-- GONE: the grey dust clouds every 0.07 s and the "air smear" pushed ahead of the body, which the reference does
-- not have.
local TACKLE_DASH_POWER = 0.6 -- DashFx colours a dash by its charge: 0.6 is pale gold, not the full neon orange
local TACKLE_PUFF_EVERY = 0.14 -- seconds between footfalls: about one a stride
-- Each footfall STOMPS (the owner, 2026-12-05: "the charge is supposed to be heavy so maybe there should be like
-- stomp effects on the ground under his feet while he runs"): the game's floor burst (Fx/StepBurstFx, the ring and
-- crescents of a hard step) under the foot that lands, left then right.
local TACKLE_STOMP_SCALE = 0.85 -- against a landing's burst (0.6 read as thin little rings, not as a heavy foot)
local TACKLE_STOMP_SIDE = 0.55 -- studs from the body's middle to the foot

local function tackle(character: Model, root: BasePart, _look: Vector3)
	local cfg = specials.Tackle
	sound("dash", root, { pitch = 0.7, volume = 0.9 })
	later(cfg.Startup, function()
		if not root.Parent then
			return
		end
		-- the shoulder drives off (no contact cue reaches the client, so the thud lands on the drive)
		sound("bruiser_tackle", root)
		-- the drive-off: a white shock ring round the feet and a burst of pale smoke
		burst("Tackle", CFrame.new(floorAt(root.Position) + UP * 0.2), {
			groundRing(Lib.VsRingShock, 1, 7, "light", 0.3),
		}, 1, nil, 0.8)
		-- real smoke kicked up as it drives off (an artist's layer, small), not cartoon puffs: two small clouds side
		-- by side just behind the feet, so it opens as a low wide bank and not as one round ball
		local behind = floorAt(root.Position) - flat(root.CFrame.LookVector) * 0.8 + UP * 0.4
		local across = root.CFrame.RightVector
		PackFx.play("StoneSmoke", behind + across * 1.1, 0.36)
		PackFx.play("StoneSmoke", behind - across * 1.1, 0.36)
		-- the shockwave of a heavy body setting off (Fx/AirFx): white, as for every dash
		AirFx.boom(root.Position, flat(root.CFrame.LookVector), 1.15, 1)
		-- the wind lines and the after-images, for as long as it runs
		DashFx.play(character, cfg.Seconds, TACKLE_DASH_POWER)
		local nextAt = 0
		local foot = 1
		every(cfg.Seconds, function(t)
			if not root.Parent then
				return false
			end
			if t >= nextAt then
				nextAt = t + TACKLE_PUFF_EVERY
				foot = -foot
				StepBurstFx.play(
					root.Position + root.CFrame.RightVector * (foot * TACKLE_STOMP_SIDE),
					TACKLE_STOMP_SCALE
				)
			end
			return true
		end)
	end)
end

local PLAYERS: { [string]: (Model, BasePart, Vector3) -> () } = {
	Fireball = fireball,
	Combust = combust,
	IceWall = glacier,
	FrostDash = frostDash,
	Twister = twister,
	GaleStep = galeStep,
	Feint = feint,
	FlipTrap = flipTrap,
	Maul = maul,
	BeastLeap = beastLeap,
	DragonBreath = dragonBreath,
	Wingbeat = wingbeat,
	Quake = quake,
	Tackle = tackle,
}

--- Is this one of the remade kits' specials (or one of their moments, like "FeintEvade")?
function KitFx.has(skillId: string): boolean
	return PLAYERS[skillId] ~= nil or skillId == "FeintEvade"
end

--- Shows `character`'s special `skillId` starting now. `way` is the flat way it faces (a direction) or, for
--- "FeintEvade", the evaded attacker's position.
function KitFx.play(character: Model, skillId: string, way: Vector3)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	if skillId == "FeintEvade" then
		feintEvade(character, way)
		return
	end
	local player = PLAYERS[skillId]
	if player then
		local ok, problem = pcall(player, character, root, flat(way))
		if not ok then
			warn(`[KitFx] {skillId}: {problem}`)
		end
	end
end

--- Every texture these effects use, to preload.
function KitFx.textures(): { string }
	local list = {}
	for _, entry in Lib :: any do
		if entry.source == "vfxstudio" then
			table.insert(list, entry.id)
		end
	end
	return list
end

return KitFx
