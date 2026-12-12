--!strict
-- KitClipBake - turns a KEYED clip (the remade elemental kits' clips, keyed in Eclipse Animator) into the game's clip
-- format (Config/AnimClips: frames every 1/60 s of each joint's Transform as { rx, ry, rz, px, py, pz }, degrees and
-- studs). The keys are the ones in the Eclipse projects saved in the place (ServerStorage."Eclipse Animator Saves"),
-- in Eclipse's RestDelta space, which is the Motor6D Transform. Between two keys a joint moves as Eclipse plays it,
-- measured 2026-12-02 to three decimals: CFrame:Lerp from the earlier key to the later one, by the EARLIER key's
-- easing (a Roblox easing style and direction) of the time between them.
--
-- A keyed clip: { frames = <length in frames at 60 fps>, strike = <frame>?, priority = "Action2", loop = false,
--   keys = { { <frame>, "<Style>/<Direction>", { [joint] = { rx, ry, rz, px, py, pz } } }, ... } }
-- A joint missing from a key holds its last keyed value there.

local KitClipBake = {}

-- Roblox's own CFrame in the game; Lune's copy when the tests run outside it.
local CFrame: any = CFrame
if CFrame == nil then
	local outside = "@lune/roblox"
	CFrame = (require :: any)(outside).CFrame
end

local FPS = 60
local JOINTS = { "Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }

-- Roblox's easing curves (TweenService:GetValue), for the styles the kits use; Linear for anything else.
local function ease(style: string, direction: string, t: number): number
	local function inn(x: number): number
		if style == "Sine" then
			return 1 - math.cos(x * math.pi / 2)
		elseif style == "Quad" then
			return x * x
		elseif style == "Cubic" then
			return x * x * x
		elseif style == "Quart" then
			return x * x * x * x
		elseif style == "Quint" then
			return x * x * x * x * x
		end
		return x
	end
	if direction == "In" then
		return inn(t)
	elseif direction == "Out" then
		return 1 - inn(1 - t)
	elseif direction == "InOut" then
		return if t < 0.5 then inn(2 * t) / 2 else 1 - inn(2 - 2 * t) / 2
	end
	return t
end
KitClipBake.ease = ease

local function toCFrame(v: { number }): CFrame
	return CFrame.new(v[4] or 0, v[5] or 0, v[6] or 0)
		* CFrame.Angles(math.rad(v[1]), math.rad(v[2]), math.rad(v[3]))
end

local function round(x: number, places: number): number
	local m = 10 ^ places
	return math.floor(x * m + 0.5) / m
end

local function fromCFrame(c: CFrame): { number }
	local rx, ry, rz = c:ToEulerAnglesXYZ()
	return {
		round(math.deg(rx), 3),
		round(math.deg(ry), 3),
		round(math.deg(rz), 3),
		round(c.X, 3),
		round(c.Y, 3),
		round(c.Z, 3),
	}
end

--- The keyed clip `def` as the game's clip format.
function KitClipBake.bake(def: any): any
	local keys = def.keys
	local frames = {}
	for frame = 0, def.frames do
		local pose = {}
		for _, joint in JOINTS do
			-- the last key at or before this frame that keys this joint, and the next one after it
			local before, after = nil, nil
			for _, key in keys do
				if key[3][joint] then
					if key[1] <= frame then
						before = key
					elseif not after then
						after = key
					end
				end
			end
			if before then
				local from = toCFrame(before[3][joint])
				if after then
					local span = after[1] - before[1]
					local style, direction = string.match(before[2], "^(%a+)/(%a+)$")
					local alpha =
						ease(style or "Linear", direction or "In", (frame - before[1]) / span)
					pose[joint] = fromCFrame(from:Lerp(toCFrame(after[3][joint]), alpha))
				else
					pose[joint] = fromCFrame(from)
				end
			end
		end
		table.insert(frames, { t = round(frame / FPS, 4), pose = pose })
	end
	return {
		loop = def.loop == true,
		priority = def.priority or "Action2",
		seconds = def.frames / FPS,
		strike = if def.strike then round(def.strike / FPS, 4) else nil,
		limb = def.limb,
		whole = def.whole,
		frames = frames,
	}
end

return KitClipBake
