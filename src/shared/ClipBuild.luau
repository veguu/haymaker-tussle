--!strict
-- ClipBuild - the table of every clip the fighters play (AnimController), made from the clip modules in Config, and
-- the same table without its keyframes.
--
-- WHY TWO: the keyframes (Config/AnimClips*, Config/KitMoves, about 4 MB compiled) are only needed in Studio, to
-- preview a clip that isn't uploaded yet. A live game plays the uploaded animations and reads a handful of timings
-- from each clip (strike, hold, seconds, loop, ...). So in a live game the SERVER builds the table, keeps the
-- keyframes and sends players the timings alone (Services/ClipInfoService); in Studio each client builds it whole,
-- as before (Shared/ClipData). Both come from build() below, so the two can't disagree.
--
-- Pure: the clip modules are passed in.

-- (in the game beside this script; under Lune beside this file)
local AnimVariants: any, KitClipBake: any
if script then
	AnimVariants = require((script :: any).Parent.AnimVariants)
	KitClipBake = require((script :: any).Parent.KitClipBake)
else
	local variants, bake = "./AnimVariants", "./KitClipBake"
	AnimVariants, KitClipBake = (require :: any)(variants), (require :: any)(bake)
end

local ClipBuild = {}

export type Sources = {
	clips: any, -- Config/AnimClips: the baked base set
	ultimate: any, -- Config/AnimClipsUltimate
	hand: any, -- Config/AnimClipsHand
	handMirror: any, -- Config/AnimClipsHandMirror
	boxer: { any }, -- Config/AnimClipsBoxer, Config/AnimClipsBoxerPunches: the Boxer's remade moves
	kitMoves: { any }, -- Config/KitMoves/*: the elemental kits' remade clips
	kitStyles: any, -- Config/AnimClipsKitStyles: the elemental kits' keyed clips
}

-- The Boxer's swings that get a legless twin for throwing on the move (`<name>Run`).
local BOXER_RUN = {
	"JabRight",
	"JabLeft",
	"StraightRight",
	"BoxHookLeft",
	"BoxUppercut",
	"BoxCharged",
	"BlockHold",
	"BlockRock",
	"GuardBreak",
}

-- The same clip without its leg tracks, so the legs keep walking under it. (The standing clip keys both feet to the
-- floor; played while the body is carried forward, those planted feet would slide.) Nothing is posed here.
local function legless(clip: any): any
	local moving = table.clone(clip)
	moving.frames = {}
	for index, frame in clip.frames do
		local pose = table.clone(frame.pose)
		pose["Right Leg"], pose["Left Leg"] = nil, nil
		moving.frames[index] = { t = frame.t, pose = pose }
	end
	return moving
end

--- Every clip played, by name. `wanted(name)` says whether a hand-keyed or remade clip is used here: in Studio every
--- one is; in a live game only those uploaded, so a kit whose clips aren't uploaded falls back to the Boxer's swings
--- instead of playing nothing.
function ClipBuild.build(sources: Sources, wanted: (string) -> boolean): { [string]: any }
	-- Every baked clip, and each kit's own punches made from them (Shared/AnimVariants).
	local clips: any = AnimVariants.all(sources.clips)
	-- The ultimate's own clips (BarrageUp, HaymakerUp) live in their own module: AnimClips is at Studio's size limit.
	for name, clip in sources.ultimate do
		clips[name] = clip
	end
	-- Hand-keyed clips, and the left jab (the hand-keyed right jab mirrored on the same Guard).
	for _, module in { sources.hand, sources.handMirror } do
		for name, clip in module do
			if wanted(name) then
				clips[name] = clip
			end
		end
	end
	-- The Boxer's remade moves (gold/anim). They replace the hand-keyed clip of the same name. The dash punch, slam,
	-- gut punch and counter (BoxHook) aren't in BOXER_RUN: they keep their legs.
	for _, module in sources.boxer do
		for name, clip in module do
			if wanted(name) then
				clips[name] = clip
			end
		end
	end
	for _, name in BOXER_RUN do
		local standing = clips[name]
		if standing then
			clips[`{name}Run`] = legless(standing)
		end
	end
	-- The elemental kits' fighting styles (stance, block, M1 string and specials of each), and a legless Run twin of
	-- each swing. (`whole` ones need their legs: thrown on the run without them, a kick showed no kick.)
	local remade: any = {} -- (gold/anim) takes the place of the keyed one
	for _, module in sources.kitMoves do
		for name, clip in module do
			remade[name] = clip
		end
	end
	for name, keyed in sources.kitStyles do
		if wanted(name) then
			local clip = remade[name] or KitClipBake.bake(keyed)
			clips[name] = clip
			if not clip.loop and not clip.whole then
				clips[`{name}Run`] = legless(clip)
			end
		end
	end
	-- A remade clip with no keyed stub of its name (a move's ending pieces keyed in Blender, the Wingbeat's landings,
	-- and the `own` clips no kit has: the landing crouch HardLand, WallStuck, WallPushOffR/L): played as it is. Those
	-- are `whole` or `own`, so they get no Run twin.
	for name, clip in remade do
		if clips[name] == nil and wanted(name) then
			clips[name] = clip
		end
	end
	return clips
end

--- The same clips without their keyframes: what a live game reads.
function ClipBuild.slim(clips: { [string]: any }): { [string]: any }
	local out = {}
	for name, clip in clips do
		local copy = table.clone(clip)
		copy.frames = nil
		out[name] = copy
	end
	return out
end

--- Which limb lands for each elemental kit's keyed clip that has one (Fx/M1/M1Fx reads it), uploaded or not.
function ClipBuild.limbs(kitStyles: any): { [string]: string }
	local out = {}
	for name, clip in kitStyles do
		if clip.limb then
			out[name] = clip.limb
		end
	end
	return out
end

return ClipBuild
