--!strict
-- QClip - which part of a Q move's own clip shows when its run ends, pure Luau
-- (design/kits/ringout_mobility_anims_v1.md, section 6; agreed by the owner 2026-12-07).
--
-- WHY: each Q clip is keyed to its run's shape (Core/QShape), so when the run goes its whole way the clip simply
-- plays at real speed. A run can also end early: a wall, a landing, a stun. Then the body has stopped while the clip
-- would still show it flying. The clip jumps to its `free` frame instead, where the arrival starts, so the arrival
-- and recovery begin when the body really stops. A clip whose frames after `free` run on into the Sprint (the Jet
-- Dash, `early = "stop"`) has no arrival to jump to: cut short, it fades out instead (no one-frame jump of the
-- limbs). A stun or a knock takes the body away from the clip altogether.

local QClip = {}

export type Clip = {
	strike: number?,
	free: number?,
	seconds: number,
	early: string?,
	-- A flight clip ended by its markers (the Wingbeat, design/kits/plans_v2/wingbeat_plan.md section 6.2), seconds:
	land: number?, -- from here a coming touchdown swaps in a landing piece
	loopStart: number?, -- the fall loop, wrapped while in the air
	loopEnd: number?,
	stop: string?, -- the clip a wall swaps in (before `stopBefore`)
	stopBefore: number?,
	-- A landing piece (an ending of a flight):
	landing: boolean?,
	contact: number?, -- the frame its feet meet the floor
	branch: number?, -- where it splits by the speed into play on, `coast` or a release
	coast: string?,
	ownUntil: number?, -- it keeps its own legs until here (AnimController's OWN_LEGS)
	-- The Claw Drag's clips (design/kits/plans_v2/claw_drag_plan.md section 12), seconds:
	arriveAt: number?, -- where the run's own stop is keyed; a run that ends before it swaps in `stop`
	limb: string?, -- the arm whose bite lands the hit (AnimController's CLIP_ARMS)
	drag: string?, -- the carry clip a fighter met ahead swaps in (`dragAt`: from that frame)
	close: string?, -- the clip played instead when the press is made with a fighter already close ahead
	dragAt: number?,
	heave: string?, -- the throw that ends a carry
	waitStart: number?, -- the carry's strain, wrapped while the Beast waits on still ground
	waitEnd: number?,
	resume: string?, -- a throw goes back into this clip, at `resumeAt`, from its own `backAt`
	resumeAt: number?,
	backAt: number?,
	-- The Trickster Roll's clips (roll_plan.md section 9.1):
	back: string?, -- the backward clip, played when the roll is aimed backward (QClip.rollBack)
	branchTo: string?, -- the companion swapped in at `branch` ...
	branchWhen: string?, -- ... when the speed along the travel is "slow" or "fast" (QClip.branch)
	lateFrom: number?, -- from here a key pressed hands the body back (QClip.lateKey)
}

-- How long a clip with `early = "stop"` takes to fade out when its run is cut short (seconds).
QClip.EarlyStopFade = 0.15

--- What the clip does when its run ends for `reason` (MovementController's flight: "arrived", "landed", "contact",
--- "blocked", "stunned", "knocked"; SpecialController.runT: "short", a run clipped by a wall) while it is at `at` seconds. Returns "keep" (play on), "jump" with the time to
--- jump to, or "stop" with the fade time (nil: the controller's own quick fade).
function QClip.onRunEnd(clip: Clip, reason: string, at: number): (string, number?)
	if reason == "stunned" or reason == "knocked" then
		return "stop", nil
	end
	-- A clip that plays its own arrival whatever stopped the run (the Trickster Roll: its stop and run-out are keyed)
	if clip.early == "keep" then
		return "keep", nil
	end
	-- A run with its own stop keyed at `arriveAt` (the Claw Drag): ended before it, the stop clip `stop` is swapped in
	-- from its start, never a jump inside this one. Returns "swap" with the fade.
	if clip.arriveAt and clip.stop then
		if reason == "arrived" then
			return if at < clip.arriveAt - QClip.Claw.ArriveSlack / 60 then "swap" else "keep",
				QClip.Claw.EarlyFade
		end
		if at < (clip.free or clip.arriveAt) then
			return "swap", QClip.Claw.WallFade
		end
		return "keep", nil
	end
	if reason == "arrived" or clip.free == nil then
		return "keep", nil
	end
	local free = clip.free :: number
	if at < free then
		if clip.early == "stop" then
			return "stop", QClip.EarlyStopFade
		end
		return "jump", free
	end
	return "keep", nil
end

-- How long a Q run outlasts its shape (SpecialController.runT): a little time at the end speed.
QClip.FlightExtra = 0.05

--- The frame (60 a second) a build-shaped run ends on, from the clip's strike and the shape's length: where the
--- clip's travel must end and its arrival begin. `extra` is how long the flight outlasts its shape.
function QClip.travelEnd(strike: number, shapeSeconds: number, extra: number?): number
	return (strike + shapeSeconds + (extra or QClip.FlightExtra)) * 60
end

-- THE WINGBEAT'S FLIGHT CLIP AND ITS ENDINGS (design/kits/plans_v2/wingbeat_plan.md, sections 5.1 and 6.2). A glide
-- has no single arrival: it may land on the floor, be stopped by a wall, or fall for as long as the void lasts. Every
-- screen reads the same replicated body, so what the fighter's body is seen doing ends the clip, remembered here per
-- fighter from the press (the "latch"). Frames below are at 60 a second.

QClip.Wing = {
	FlownSpeed = 60, -- a flat speed over this, at or after frame 6, means the flight has really started
	FlownFrom = 6,
	SlowSpeed = 30, -- the wall test: this slow, inside frames 8 to 30, on 2 updates in a row
	SlowFrom = 8,
	SlowTo = 30,
	SlowUpdates = 2,
	NeverFlewFrame = 24, -- on the floor at this frame with no flight seen: a flight that never started
	CutFrom = 8, -- the end of a glide's flight cuts a downward speed over this ...
	CutDrop = 3, -- ... by more than this in one update
	OverFrame = 66, -- a backstop: the flight lasts at most to frame 51
	StartWithin = 4.5, -- a landing piece starts when its contact is this many frames away or less
	LandFade = 4 / 60,
	LateFade = 1 / 60, -- the floor came first, with no piece started
	WallFade = 3 / 60,
	LeaveFade = 3 / 60, -- a landing piece whose body jumps or falls off an edge
	BlockFade = 0.08,
	FreeFade = 0.2,
	CoastFade = 1 / 60,
	RunOnSpeed = 18, -- a landing with this much flat speed runs on; under it, both feet (the Stop piece)
	FlareFrom = 44, -- the flight clip's flare, out of which the Land piece (not LandFall) touches down
	FlareTo = 49,
	BranchOn = 25, -- at the landing's split: play on at this or more ...
	BranchCoast = 14, -- ... coast at this or more, release under it
	OvertakeSpeed = 6, -- a settle taken over by a key: over this ...
	OvertakeUpdates = 3, -- ... and rising on this many updates in a row ...
	OvertakeRise = 2, -- ... by this much in all
	JumpSpeed = 12, -- a landing piece whose body rises faster than this has jumped
	LeaveUpdates = 2, -- or that is off the floor this many updates in a row has left it
	FloorReach = 0.78, -- the root's height above standing on the frame the Humanoid finds the floor
	FlightPull = 64.75, -- the glide's own downward pull while it flies (studs/s/s)
	Gravity = 196.2,
	FlightCut = 0.2, -- every end of a glide's flight cuts its downward speed to this share
	SpeedLow = 0.7, -- the landing's playback speed, so its contact falls on the floor's
	SpeedHigh = 1.4,
}

export type WingState = {
	flown: boolean,
	slowFor: number,
	airSeen: boolean,
	touched: boolean,
	cut: boolean,
	lastDown: number?,
	ended: string?, -- this screen's own flight's end reason (QRunEnded), local only
	stood: boolean, -- a landing piece: the floor seen since it started
	airFor: number,
	risingFor: number,
	riseTotal: number,
	lastFlat: number?,
	branched: boolean,
}

--- A fresh memory for a flight, made when its clip is pressed.
function QClip.newWing(): WingState
	return {
		flown = false,
		slowFor = 0,
		airSeen = false,
		touched = false,
		cut = false,
		lastDown = nil,
		ended = nil,
		stood = false,
		airFor = 0,
		risingFor = 0,
		riseTotal = 0,
		lastFlat = nil,
		branched = false,
	}
end

--- A landing piece starts: its own counts begin again; what the flight left is kept.
function QClip.newPiece(s: WingState)
	s.stood, s.airFor, s.risingFor, s.riseTotal, s.lastFlat, s.branched = false, 0, 0, 0, nil, false
end

--- Remembers what this update shows: `frame` is the clip's frame, `flat` the flat speed, `down` the downward speed
--- (studs/s, negative going up), `grounded` the Humanoid on the floor. `piece` is true while a landing piece plays.
function QClip.latch(
	s: WingState,
	frame: number,
	flat: number,
	down: number,
	grounded: boolean,
	piece: boolean?
)
	local W = QClip.Wing
	if not s.flown and frame >= W.FlownFrom and flat > W.FlownSpeed then
		s.flown = true
	end
	if s.flown and frame >= W.SlowFrom and frame <= W.SlowTo and flat <= W.SlowSpeed then
		s.slowFor += 1
	else
		s.slowFor = 0
	end
	if s.flown and not grounded then
		s.airSeen = true
	end
	if s.airSeen and grounded then
		s.touched = true
	end
	if s.flown and s.lastDown and s.lastDown > W.CutFrom and s.lastDown - down > W.CutDrop then
		s.cut = true
	end
	s.lastDown = down
	if piece then
		if grounded then
			s.stood = true
			s.airFor = 0
		else
			s.airFor += 1
		end
		if s.lastFlat and flat > s.lastFlat then
			s.risingFor += 1
			s.riseTotal += flat - s.lastFlat
		else
			s.risingFor, s.riseTotal = 0, 0
		end
		s.lastFlat = flat
	end
end

--- Has the flight been seen to end, on this screen?
function QClip.over(s: WingState, frame: number): boolean
	return s.ended ~= nil or s.touched or s.cut or frame >= QClip.Wing.OverFrame
end

--- Is the flight still running (for the touchdown time)?
function QClip.running(s: WingState, frame: number): boolean
	return s.flown and not QClip.over(s, frame)
end

-- The time to fall `x` studs from `v` studs/s downward under `a` (studs/s/s), seconds. Zero for no distance.
local function fallTime(x: number, v: number, a: number): number
	if x <= 0 then
		return 0
	end
	return (-v + math.sqrt(math.max(v * v + 2 * a * x, 0))) / a
end

--- Frames until the feet meet the floor, from `d` (the root's height above its standing height, from a ray; nil
--- over the void), the downward speed `down`, whether the flight is still `running` and whether the Humanoid is
--- already `grounded` (section 5.1). Nil: no floor below.
function QClip.touchdown(d: number?, down: number, running: boolean, grounded: boolean): number?
	if d == nil then
		return nil
	end
	local W = QClip.Wing
	if grounded then
		return fallTime(d, math.max(down, 0), W.Gravity) * 60
	end
	local s = math.min(W.FloorReach, math.max(d, 0))
	local a = if running then W.FlightPull else W.Gravity
	local k = if running then W.FlightCut else 1
	local t1 = fallTime(d - s, down, a)
	local atFlip = down + a * t1
	local t2 = fallTime(s, math.max(atFlip * k, 0), W.Gravity)
	return (t1 + t2) * 60
end

--- The landing's playback speed so its contact frame falls on the floor's, `t` frames away.
function QClip.landSpeed(t: number, contact: number?): number
	local W = QClip.Wing
	return math.clamp((contact or 4) / math.max(t, 0.01), W.SpeedLow, W.SpeedHigh)
end

export type WingInput = {
	knocked: boolean,
	grounded: boolean,
	blocking: boolean,
	flat: number, -- studs/s
	rise: number, -- upward speed, studs/s
	t: number?, -- frames to the contact (QClip.touchdown); nil: no floor below
}

--- What a flight clip or one of its landing pieces does this update (section 6.2, in its order). `clip` is the
--- playing clip, `frame` its frame, `s` the memory (already latched this update). Returns the action and its value:
--- "stop" (fade), "leave" (fade), "block" (fade), "land" (which piece: "Land", "LandFall" or "Stop"), "wall",
--- "coast", "release" (fade), "wrap" (the frame to go back to), or "play".
function QClip.wing(clip: Clip, frame: number, s: WingState, input: WingInput): (string, any)
	local W = QClip.Wing
	local f = function(seconds: number?): number?
		return if seconds then seconds * 60 else nil
	end
	-- 1. A stun or a knock takes the body away.
	if input.knocked then
		return "stop", nil
	end
	if clip.landing then
		-- 1b. A landing piece whose body leaves the floor, or whose fighter blocks (once it has stood).
		if s.stood then
			if input.rise > W.JumpSpeed or s.airFor >= W.LeaveUpdates then
				return "leave", W.LeaveFade
			end
			if input.blocking then
				return "block", W.BlockFade
			end
		end
		-- 3b. The landing's split, once, as it passes `branch`.
		local branch = f(clip.branch)
		if branch and not s.branched and frame >= branch then
			s.branched = true
			if input.flat >= W.BranchOn then
				return "play", nil
			elseif input.flat >= W.BranchCoast and clip.coast then
				return "coast", clip.coast
			end
			return "release", W.FreeFade
		end
		-- 3c. A settle overtaken by a key.
		local free = f(clip.free)
		if
			branch == nil
			and free
			and frame >= free
			and input.flat > W.OvertakeSpeed
			and s.risingFor >= W.OvertakeUpdates
			and s.riseTotal >= W.OvertakeRise
		then
			return "release", W.FreeFade
		end
		return "play", nil
	end
	-- 2. A touchdown is coming, and the clip is past `land` or the flight is over.
	local land = f(clip.land)
	if land then
		local coming = input.grounded or (input.t ~= nil and input.t <= W.StartWithin)
		if coming and (frame >= land or QClip.over(s, frame)) then
			if input.flat < W.RunOnSpeed then
				return "land", "Stop"
			end
			local flight = clip.stopBefore ~= nil
			if flight and frame >= W.FlareFrom and frame < W.FlareTo then
				return "land", "Land"
			end
			return "land", "LandFall"
		end
	end
	-- 3. A wall stopped the flight before `stopBefore`.
	local stopBefore = f(clip.stopBefore)
	if clip.stop and stopBefore and frame < stopBefore then
		local wall = s.ended == "short"
			or s.ended == "blocked"
			or s.slowFor >= W.SlowUpdates
			or (frame >= W.NeverFlewFrame and not s.flown and input.grounded)
		if wall then
			return "wall", clip.stop
		end
	end
	-- 4. In the air past the loop's end: back into the loop, keeping the overshoot.
	local loopStart, loopEnd = f(clip.loopStart), f(clip.loopEnd)
	if loopStart and loopEnd and not input.grounded and frame >= loopEnd then
		return "wrap", loopStart + (frame - loopEnd)
	end
	return "play", nil
end

-- THE CLAW DRAG'S CLIPS (design/kits/plans_v2/claw_drag_plan.md, sections 8 and 12). The run (BstT) swaps to the carry
-- (BstTDrag) when the Beast meets a fighter ahead, the carry plays by the distance the Beast is carried and loops,
-- and it ends in the throw (BstTHeave, back into the run's skid) or, with no carry, in the stop (BstTStop). Every
-- screen reads the same replicated bodies, so the rule needs only what any screen sees: how far ahead the nearest
-- fighter in the Beast's lane is, and how fast the Beast moves. Frames below are at 60 a second.

QClip.Claw = {
	CatchReach = 4.5, -- a fighter this close ahead, in the lane, is met (the plan's 4.5: the close press, 4.8)
	LoseReach = 7, -- a carried fighter further than this ahead has been thrown off
	SlowSpeed = 5, -- slower than this the Beast is standing (the server's own test of a still Beast)
	WaitMax = 0.7, -- the longest the carry waits on still ground (SpecialController's CARRY_WAIT)
	StopAfterSlow = 0.25, -- standing this long in the drive: the carry is over with nothing thrown
	FramesPerStud = 2, -- the drive's keys: 2 frames for each stud carried
	RateMax = 2.5, -- the drive never plays faster than this (frames per frame), so a wrap is never skipped
	WrapAhead = 3, -- the loop wraps this many frames before its end (its 8-frame rake cycle repeats there)
	RemoteFrom = 12, -- on another screen, a run seen standing from here (before `free`) has hit a wall
	RemoteStopSpeed = 6,
	ArriveSlack = 4, -- a run that arrives this many frames before `arriveAt` arrived early
	CatchFade = 2 / 60,
	CloseFade = 2 / 60,
	HeaveFade = 3 / 60,
	StopFade = 5 / 60,
	WallFade = 1 / 60,
	EarlyFade = 4 / 60,
	ResumeFade = 4 / 60,
}

export type ClawState = {
	slowFor: number, -- seconds the Beast has been standing, in a row
	waited: number, -- seconds the carry's strain has been wrapped
}

function QClip.newClaw(): ClawState
	return { slowFor = 0, waited = 0 }
end

export type ClawInput = {
	ahead: number?, -- studs to the nearest fighter ahead in the Beast's lane, nil for none
	flat: number, -- the Beast's flat speed
	dt: number,
	remote: boolean?, -- another screen's Beast: no run end is heard, its body is read instead
}

--- One update of a Claw Drag clip `clip` at `frame`. Returns what to do:
--- "swap", clip name, its start frame, fade (seconds) | "wrap", the frame to go to | "rate", frames per frame | "play".
function QClip.claw(
	clip: Clip,
	frame: number,
	s: ClawState,
	input: ClawInput
): (string, any, number?, number?)
	local C = QClip.Claw
	local function f(seconds: number?): number?
		return if seconds then seconds * 60 else nil
	end
	s.slowFor = if input.flat < C.SlowSpeed then s.slowFor + input.dt else 0
	local met = input.ahead ~= nil and input.ahead <= C.CatchReach
	-- The run: a fighter met before its arrival is carried; seen standing on another screen, it hit a wall.
	local free = f(clip.free)
	if clip.drag and free and not clip.dragAt then
		if frame < free and met then
			return "swap", clip.drag, 0, C.CatchFade
		end
		if
			input.remote
			and clip.stop
			and frame >= C.RemoteFrom
			and frame < free
			and input.flat < C.RemoteStopSpeed
		then
			return "swap", clip.stop, 0, C.WallFade
		end
		return "play", nil
	end
	-- The close press: at its end it is the carry's slam.
	if clip.drag and clip.dragAt then
		if frame >= clip.seconds * 60 - 1 then
			return "swap", clip.drag, f(clip.dragAt), C.CloseFade
		end
		return "play", nil
	end
	-- The carry.
	local waitStart, waitEnd = f(clip.waitStart), f(clip.waitEnd)
	if clip.heave and waitStart and waitEnd then
		local held = input.ahead ~= nil and input.ahead <= C.LoseReach
		if frame < waitEnd then
			-- the ram and the strain: nobody there, no carry
			if not held then
				return "swap", clip.stop, 0, C.StopFade
			end
			if frame >= waitEnd - 1 and input.flat < C.SlowSpeed then
				if s.waited >= C.WaitMax then
					return "swap", clip.stop, 0, C.StopFade
				end
				s.waited += (waitEnd - waitStart) / 60
				return "wrap", waitStart
			end
			return "play", nil
		end
		if not held then
			return "swap", clip.heave, 0, C.HeaveFade
		end
		if s.slowFor >= C.StopAfterSlow then
			return "swap", clip.stop, 0, C.StopFade
		end
		local loopStart, loopEnd = f(clip.loopStart), f(clip.loopEnd)
		if loopStart and loopEnd and frame >= loopEnd - C.WrapAhead then
			return "wrap", frame - (loopEnd - loopStart)
		end
		return "rate", math.clamp(input.flat * C.FramesPerStud / 60, 0, C.RateMax)
	end
	-- The throw: back into the run.
	local backAt = f(clip.backAt)
	if clip.resume and backAt and frame >= backAt then
		return "swap", clip.resume, f(clip.resumeAt) or 0, C.ResumeFade
	end
	return "play", nil
end

-- THE TRICKSTER ROLL'S FOUR CLIPS (design/kits/plans_v2/roll_plan.md section 9.1; animations/hand/q/trk/INTEGRATION.md).
-- The roll goes forward (TrkT) or backward (TrkTBack), read once at the press. At frame 16 it splits by the speed along
-- its travel: a forward roll that has slowed swaps to its stop (TrkTStop), a backward roll still moving swaps to its
-- run-out (TrkTBackRun); each pair is the same on frames 0 to 16, so the swap is unseen. Frames below are at 60 a second.

QClip.Roll = {
	BackAngle = 120, -- a roll aimed more than this many degrees from the facing is the backward one
	BranchSpeed = 10, -- at the split: this speed along the travel or more is still moving
	LateSpeed = 10, -- after the split, a key pressed: this speed or more ...
	LateUpdates = 2, -- ... rising on this many updates in a row hands the body back to the game
	LateFade = 0.1,
	PivotFrames = 3, -- the forward roll turns the facing over the startup ...
	PivotReach = 1.3, -- ... about the planted left sole, moving the root at most this far
	BackFaceSeconds = 50 / 60, -- the backward roll keeps its facing this long from the press (TrkTBack's length)
	-- TrkT's run-out keys the game's Sprint: (clip frame, Sprint frame of its 32-frame loop)
	Sprint = { { 25, 4 }, { 31, 12 }, { 38, 20 } },
}

--- Is a roll aimed (aimX, aimZ) with the body facing (faceX, faceZ) the backward one? No aim or no facing: forward.
function QClip.rollBack(aimX: number, aimZ: number, faceX: number, faceZ: number): boolean
	local a = math.sqrt(aimX * aimX + aimZ * aimZ)
	local f = math.sqrt(faceX * faceX + faceZ * faceZ)
	if a < 1e-3 or f < 1e-3 then
		return false
	end
	return (aimX * faceX + aimZ * faceZ) / (a * f) < math.cos(math.rad(QClip.Roll.BackAngle))
end

--- The signed flat turn (radians) from the facing (fx, fz) to the aim (ax, az), in the turn `rotated` uses.
function QClip.turnTo(fx: number, fz: number, ax: number, az: number): number
	return math.atan2(fx * az - fz * ax, fx * ax + fz * az)
end

--- The forward roll's pivot at `frame` of the startup: the facing's turn so far (radians, of `turn` in all) and the
--- root's flat move from where it stood at the press, so the left sole at (soleX, soleZ) from the root stays put. A
--- move longer than PivotReach is clamped to it.
function QClip.pivot(
	turn: number,
	frame: number,
	soleX: number,
	soleZ: number
): (number, number, number)
	local R = QClip.Roll
	local done = turn * math.clamp(frame / R.PivotFrames, 0, 1)
	local c, s = math.cos(done), math.sin(done)
	-- root' = sole + rotated(root - sole), with the root at the origin
	local dx = soleX + (-soleX * c + soleZ * s)
	local dz = soleZ + (-soleX * s - soleZ * c)
	local length = math.sqrt(dx * dx + dz * dz)
	if length > R.PivotReach then
		dx, dz = dx * R.PivotReach / length, dz * R.PivotReach / length
	end
	return done, dx, dz
end

--- The split at `branch`: the clip to swap to (its companion, started at the same time), or nil to play on.
--- `speedAlong` is the body's speed along the roll's travel.
function QClip.branch(clip: Clip, at: number, speedAlong: number): string?
	if clip.branch == nil or clip.branchTo == nil or at < clip.branch then
		return nil
	end
	local fast = speedAlong >= QClip.Roll.BranchSpeed
	if (clip.branchWhen == "fast") == fast then
		return clip.branchTo
	end
	return nil
end

--- The Sprint's time (seconds into its loop) that TrkT's run-out is keyed to at `frame`, so the Sprint takes over in step.
function QClip.sprintHandoff(frame: number): number
	local t = QClip.Roll.Sprint
	if frame <= t[1][1] then
		return t[1][2] / 60
	end
	for i = 2, #t do
		local a, b = t[i - 1], t[i]
		if frame <= b[1] then
			return (a[2] + (b[2] - a[2]) * (frame - a[1]) / (b[1] - a[1])) / 60
		end
	end
	return t[#t][2] / 60
end

export type RollState = {
	backward: boolean, -- the backward roll: its travel is against the facing
	branched: boolean,
	risingFor: number,
	last: number?,
}

function QClip.newRoll(backward: boolean?): RollState
	return { backward = backward == true, branched = false, risingFor = 0, last = nil }
end

--- A stop or a backward roll from its `lateFrom` on: has a key pressed taken the body back? `speed` is the flat speed
--- this update. True: fade the clip out (Roll.LateFade) into the game's own movement.
function QClip.lateKey(clip: Clip, frame: number, s: RollState, speed: number): boolean
	local from = clip.lateFrom
	if from == nil or frame < from * 60 then
		s.risingFor, s.last = 0, nil
		return false
	end
	if s.last and speed > s.last and speed >= QClip.Roll.LateSpeed then
		s.risingFor += 1
	else
		s.risingFor = 0
	end
	s.last = speed
	return s.risingFor >= QClip.Roll.LateUpdates
end

return QClip
