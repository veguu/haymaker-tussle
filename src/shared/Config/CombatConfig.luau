--!strict
-- CombatConfig - EVERY tuning number of the combat rework lives here, and nowhere else.
-- (design/combat-rework-prompt.md is the brief. GameConfig is generated and still holds the old game's
-- numbers; anything set here wins over GameConfig.Movement for every fighter, bots included.)
--
-- Playtest values unless marked DESIGN: change them freely and press Play.

local CombatConfig = {
	-- The velocity meter. HOLD Shift (L3 on a gamepad) and it fills; let go and it drains, but only the part
	-- that sets more than DrainAboveSpeed: at or below that it stays where you left it.
	-- The meter only sets the speed you can BUILD TOWARD. Real speed still has to be accelerated.
	-- NOT USED IN THE GAME since 2026-12-06 (design/run-and-keys-plan.md, the owner: "remove the gear shift thing, i jusst
	-- want a regular speed gained from holding W"). Running is Movement.RunSpeed now. Kept with Core/VelocityMeter and
	-- their specs in case the meter comes back.
	Meter = {
		Max = 100, -- DESIGN: the meter reads 0 to 100
		MinSpeed = 20, -- top running speed with the meter at 0, studs/s
		MaxSpeed = 100, -- and with it full
		Start = 20, -- what a fresh body starts with (20 sets 36 studs/s)
		FillPerSecond = 55, -- meter gained per second while Shift is held (empty to full in about 1.8 s)
		DrainPerSecond = 22, -- meter lost per second with Shift let go (full down to the floor in about 2.8 s)
		DrainAboveSpeed = 50, -- the drain only works above this set speed, studs/s
	},

	-- Temporary stand-in GUI (client/Controllers/ReworkPlaceholderController). New GUI only: it never
	-- touches the real HUD.
	Placeholders = {
		MeterBar = true, -- the velocity meter bar, bottom centre
		MoveState = true, -- one line above it (charging, blocking, your own airtime, the last block or counter) and your Bloodlust toward each fighter, right edge
		ClassButtons = true, -- the four class profiles, left edge (Studio and admins only)
	},

	-- Play-test aids. None of these show outside Studio.
	Debug = {
		MoveReadout = true, -- a line of text: real speed / the speed the gear allows, and the meter
	},

	-- Momentum: how real speed and direction change. These override the same names in GameConfig.Movement.
	Movement = {
		-- Holding a movement key builds up to this and holds it: one running speed, nothing else to hold (2026-12-06,
		-- design/run-and-keys-plan.md; 50 is what the old meter kept without Shift held). A dash goes past it for a moment
		-- (Dash.BoostExit). On the Feel tab.
		RunSpeed = 50,
		MaxSpeed = 100, -- the scale turning, body lean and a running jump's strength are measured against
		Acceleration = 45, -- studs/s gained per second while holding a direction
		CoastDeceleration = 40, -- studs/s lost per second with every movement key released
		OverspeedDeceleration = 25, -- lost per second above RunSpeed (after a dash's boost): the natural coast
		BrakeDeceleration = 110, -- lost per second while holding against your travel
		ReverseAngle = 120, -- input this many degrees or more off your travel brakes first, then turns
		-- Turning. At or below TurnBlendLowSpeed the travel bends at TurnRateLowSpeed: it feels immediate.
		-- Above it the rate falls in a straight line to TurnRateHighSpeed at MaxSpeed. So 50 studs/s still
		-- turns freely, 75 is noticeably heavier, and only top gear is a wide arc (about 45 studs radius).
		TurnRateLowSpeed = 720, -- degrees/s
		TurnRateHighSpeed = 125, -- degrees/s at MaxSpeed
		TurnBlendLowSpeed = 50, -- studs/s: hard turning only starts above this
		AirControl = 0.25, -- share of all of the above while airborne
		-- Landing faster than RunSpeed (out of a propulsion): traction takes the speed down to this many times RunSpeed at
		-- once, and the rest coasts off as usual.
		LandingCarry = 1.15,
		-- A HARD LANDING (2026-12-07, design/push-dash-plan.md, the Saitama landing): coming down faster than this
		-- (studs/s, falling) the body drops into a crouch for a beat: its running speed is cut to HardLandKeep of
		-- itself, and dust lifts round the feet. On the Feel tab.
		HardLandFallSpeed = 75,
		HardLandKeep = 0.5,
		-- Being knocked back. The launch fades by KnockbackDecay studs/s every second on its own. Holding
		-- movement AGAINST the launch adds KnockbackResist x Acceleration to that: the way to save yourself
		-- near an edge. It only works once the hitstun has let go of you.
		KnockbackDecay = 60,
		KnockbackResist = 1.6,
		-- The most knock a body carries, however many hits add to it (2026-12-06 balance pass 2; GameConfig says 250, which let
		-- two launchers landed together send someone twice as far as either was meant to).
		KnockbackMaxSpeed = 120,
	},

	-- Punches. M1 goes on RELEASE: a short tap is the light punch, a hold is the charged one. The server
	-- times the hold and measures the attacker's real speed itself (Core/HitRules).
	Punch = {
		MomentumSpeed = 45, -- real speed (studs/s) at or above which a tap is ONE momentum punch, not the chain [60 after the 2026-12-06 balance pass; 45 again the same day, the owner: "plain running will have the running punch" (design/run-and-keys-plan.md): running speed is 50, and a landed running punch keeps 55 %, under this line]
		SpeedTrustCap = 100, -- the most attacker speed the server will credit, whatever a client does [was 115: 2026-12-06 balance pass, the meter's top speed; a dash no longer credits a punch with more than running can]
		-- (Read only by the old Sniper air shot now: since the charged punch went, every M1 release is the punch the string is
		-- on, however long it was held. design/no-charge-plan.md.)
		TapSeconds = 0.45,
		-- The step-in: a chain punch thrown with someone in front (within StepRange, in the punch's lane) steps
		-- toward them at StepSpeed and coasts off, so a chain thrown standing still keeps up with its own knock.
		-- 2026-12-03 redo v2: 18 -> 26, so the puncher walks INTO every hit like GPO's strings (research v1 sect. 1).
		StepSpeed = 26, -- studs/s (about 5 studs of travel)
		-- 13 -> 9 (2026-12-03): only toward someone the punch can reach
		StepRange = 9, -- studs
		-- How near a puncher throwing a chain comes to whoever is in front: fist's reach, so a jab or straight
		-- (3.3 to 3.9 studs) lands ON the body, not inside it. Keep it equal to Overrides.Punch.LockMinDistance,
		-- and keep LockMaxDistance + Push inside the punch's reach (Range 7 + TargetRadius 2), or the next punch
		-- of a standing chain misses for range (measured 2026-11-29 with the old 6.5 knock).
		StepStop = 4.2,
		-- The chain's setup punches (hits 1 to 3): no launch.
		-- Seconds of action lock. 2026-12-03 redo v2: 0.2 -> 0.45. At 0.2 it ran out before the next chain hit
		-- (0.31 s apart, plus the 0.12 s queue), so the victim was free between every hit; GPO's stun outlasts the
		-- gap and is topped up by each hit (design/kits/combat_research_v1.md, section 1).
		-- 0.45 -> 0.55 the same day: measured on a real four-hit string, 0.45 ended 0.01 s before the finisher landed
		-- (its startup is 0.08 s longer), so the victim could slip out just before it.
		-- 0.55 -> 0.63 (2026-12-06, design/cooldowns-plan.md piece 4): the string's hits got 0.08 s further apart (hit 1 to 3's
		-- recovery +0.04, hit 4's startup +0.04), so the stun grows by the same 0.08 and the string holds together exactly
		-- as it did (Feel.combo: 0.09 s to spare for the Brawler, as before).
		ChainHitstun = 0.63,
		ChainStagger = 8, -- stagger each adds
		-- The chain's last punch (hit 4).
		FinisherLaunch = 80, -- knockback speed, studs/s [was 70; the owner 2026-12-06: "the punches need more knockback, i noticed that  the running punches dont even push the target beyond your own run"]
		-- THE CEILING (2026-12-06 balance pass): no punch of the M1 family (string, running, charged, dash punch) launches
		-- harder than this, whatever the class, the speed and the charge. The skills, on their cooldowns, may.
		-- tests/Balance.spec.luau holds every class to it.
		LaunchCeiling = 95,
		-- THE SKILLS' CEILING (2026-12-06 balance pass 2): no skill, and no hit on a frozen target, launches harder than this.
		-- Nothing reaches it today (the Beast's last rake is 105): it is there so the next number can't.
		SkillLaunchCeiling = 110,
		FinisherHitstun = 0.3,
		-- THE BEAT BEFORE A LAUNCH: seconds a fighter holds their place after a launching punch lands, before they
		-- fly. 0 is none: they leave on the frame of the hit, as they always have. GPO and Heroes Battlegrounds both
		-- hold for about 0.12 s (study/feel/refs-1/targets.md). The hit's effects show at contact either way, and the
		-- hitstun counts from when they fly. For every launching punch (the string's last hit, the running punch, the
		-- charged one). The owner picks it by play (the Feel tab's "Beat before a launch"); until then it is 0.
		LaunchHoldSeconds = 0,
		FinisherStagger = 25,
		-- The momentum punch: launch = base + per speed x the attacker's real speed.
		MomentumLaunchBase = 45, -- [was 30; the owner 2026-12-06: "the punches need more knockback, i noticed that  the running punches dont even push the target beyond your own run": 67 at the running speed of 50, 79 at a dash's boost of 75, 90 at the trust cap. Measured with a still-running puncher: the target gets 14 studs ahead, it was 6]
		MomentumLaunchPerSpeed = 0.45, -- was 0.75 (2026-12-06 balance pass: one tap no longer out-launches a whole string)
		-- What a LANDED momentum or charged punch leaves of the puncher's own running speed: the rest went
		-- into the hit, so they follow the fighter they launched instead of running through them. 1 = keep all.
		LandedSpeedKeep = 0.4, -- [was 0.55; with the knockback raise above: the puncher gives more of their run to the hit, so the target leaves them behind]
		-- How much faster than drawn an M1's clip may play so its fist lands when the hit does: 1 is never (the fist
		-- of a 0.1 s startup then lands about 0.07 s after the hit). The admin panel's "Fist speed".
		FistSpeedMax = 1,
		-- The camera kick an ordinary M1 gives its puncher and its victim: 0 is none (an uppercut's is 0.4).
		HitShake = 0,
		MomentumHitstun = 0.3,
		MomentumStaggerBase = 15,
		MomentumStaggerPerSpeed = 0.2,
		-- (The charged punch and its Charged*/Wave* numbers were removed 2026-12-06: design/no-charge-plan.md. Its last
		-- values were launch 50 to 75, hitstun 0.25 to 0.35, stagger 15 to 28, reach to 1.15, a 1.3 x 1.15 wave.)
	},

	-- STARTUP, ACTIVE, RECOVERY for the basic attacks, in seconds. Startup: from the commitment to the first
	-- moment it can hit. Active: how long it can hit. Recovery (endlag): how long after that before normal
	-- actions resume. A class's Windup scales the startup and its Cooldown the recovery.
	-- The specials have theirs in Specials; the slam's recovery is Overrides.Endlag.Slam / SlamHeavy; the
	-- counter's are in Block.
	Timing = {
		-- THE INPUT QUEUE: a press inside the last QueueSeconds of a recovery (an M1, a dash, a jump, a kit skill) is
		-- remembered and goes on
		-- the first frame it legally can. Earlier than that it is dropped. It never shortens a recovery.
		QueueSeconds = 0.15, -- (0.12 until 2026-12-06; one buffer for every move now, design/flow-plan.md)
		-- 2026-12-06 (design/cooldowns-plan.md piece 4, the owner: "we need cooldowns, endlag, startup"): moved a third of the
		-- way to the references, not all of it. Hits 1 to 3 were 0.1 / 0.07 / 0.14: the pace between hits goes from about
		-- 0.31 s to 0.37 s (GPO's is 0.32 to 0.33). A swing that hits nobody recovers in RecoveryMiss (piece 2).
		Light = { Startup = 0.12, Active = 0.07, Recovery = 0.18, RecoveryMiss = 0.22 }, -- chain hits 1 to 3
		-- Hit 4 was 0.18 / 0.09 / 0.26: the puncher is now back to ready about 0.45 s after contact, as in GPO (0.45 s)
		-- and Heroes Battlegrounds (0.47 s) (study/feel/refs-1/targets.md). Then the string rest (Overrides.Punch).
		Finisher = { Startup = 0.22, Active = 0.09, Recovery = 0.36 }, -- chain hit 4
		-- The running hit: a miss recovers longer than a hit.
		-- RecoveryMiss was 0.27 (2026-12-06 balance pass): swinging at air while sprinting past can be punished
		-- Startup was 0.1 (balance pass 3, 2026-12-11): with the first hit to land winning, a running punch that came out
		-- faster than a standing jab won every exchange, so running in and tapping beat standing your ground. It now winds
		-- up a quarter longer than the jab: a fighter who jabs as the runner arrives wins, and running in is a read, not a
		-- free hit. (It plays the string's last-place clip, drawn for the finisher's 0.22 s, so the gap between the
		-- hit and the fist is smaller than it was; no clip was changed.)
		Momentum = { Startup = 0.15, Active = 0.09, Recovery = 0.2, RecoveryMiss = 0.45 },
		Uppercut = { Startup = 0.14, Active = 0.09, Recovery = 0.22 },
	},

	-- Stagger is the aftereffect of a hit once control returns: it slows you, and blurs and shakes your
	-- view, by how much of it you carry. It never makes you fly further.
	StaggerFeel = {
		From = 0.25, -- share of full stagger the blur and shake start at: a light hit leaves the fight readable
		BlurMax = 14, -- blur size at full stagger
		ShakeStuds = 0.25, -- camera shake at full stagger, studs (it only ever moves the camera: your aim is yours)
		ShakeHz = 11, -- how fast the shake wobbles
	},

	-- Which keys make a move, and in what order (Core/ComboInput). A key may be held so another can join it; how long
	-- it is held makes no move stronger (design/no-charge-plan.md). The server times every hold itself.
	Input = {
		MoveSpeed = 8, -- real speed (studs/s) at or above which you count as "moving": Space jumps at once, Q bursts
		-- (TwoKeyWindow and MaxHoldSeconds went 2026-12-06: every move goes off on its press now, design/flow-plan.md.)
		-- THE HIT-CONFIRM CANCEL (design/flow-plan.md, agreed 2026-12-06): once a punch LANDS, these may cut its recovery
		-- short (Core/Endlag.hitCancels). A missed punch still waits its recovery out. "Skill" is both kit skills.
		HitCancels = { Dash = true, Jump = true, Skill = true },
		-- A press one of those would let through, made before the server has said whether the punch landed (this screen
		-- shows its own fist's contact first), is held until that answer comes, for at most this long after the punch's
		-- strike (Core/Endlag.holdsForAnswer). A hit lets it go at once; a miss refuses or queues it as before. Studio,
		-- 2026-12-06: Space 0.05 s before the answer was thrown away.
		AnswerWaitSeconds = 0.35,
		-- THE DASH'S END (design/flow-plan.md rule C3, the owner 2026-12-06: "Yes, build it"): from this share of a plain
		-- dash's flight on, a kit skill may cut it, replacing the rest of the flight and its recovery (Core/Endlag.
		-- dashCancelAt). A click during the dash was already the dash punch.
		DashEndCancels = { Skill = 0.5 },
		-- How long after a punch's startup ends it can still be upgraded (Space: the uppercut; Shift: the dash punch),
		-- for the server's late view of it. The client allows only the startup itself.
		UpgradeSlack = 0.05,
		-- 1: a jump and a block wait for a punch to finish, as a dash and the next punch do (the owner, 2026-12-05:
		-- "Yes, make them wait"). Asked for in the last QueueSeconds of the punch, the jump goes the moment it can;
		-- a block comes up then if F is still held. 0: both go at once, in the middle of a punch, as they used to.
		-- On the Feel tab.
		PunchHoldsJumpBlock = 1,
	},

	-- Space. Moving: a jump at once, carrying your speed in an arc. At rest: a jump on release (so Q can join a held
	-- Space for the propulsion), always the same height.
	Jump = {
		-- 2026-12-06, no charge (design/no-charge-plan.md, the owner: "just buff all the movement stuff to accomodate the
		-- lack of boosting"): was 55 at a tap to 125 at a full 0.9 s charge. 110 is nearly the old full charge, at once.
		StandingUp = 110,
		StandingStrength = 0.8, -- the slam strength a standing jump's airtime counts as (was its charge, 0 to 1)
		-- A running jump's lift is GameConfig.Jump (Overrides.Jump below): UpBase + UpPerStud x speed, to UpMax.
		SelfAirSeconds = 6, -- a jump you started stays "yours" (for the slam) at most this long
	},

	-- FREE PRACTICE behind the training wall (LobbyService marks HT_TrainingFree). Since 2026-11-18 it had no cooldowns at
	-- all ("the fight's limits are off"), which taught a rhythm the arena refuses (the owner, 2026-12-06: "u can also spam
	-- dash too"). The owner agreed design/cooldowns-plan.md piece 3: real cooldowns there too, with this switch to turn
	-- them off for practising a combo. 1: no cooldowns in free practice (the old way); 0: the arena's. LobbyService marks
	-- HT_NoCooldowns from it, and every cooldown check reads that mark. The ultimate meter is still full there either way.
	-- On the Feel tab.
	Training = {
		NoCooldowns = 0,
	},

	-- Q. Moving: a burst the way you are travelling, bigger the faster you go. At rest: a dash the way you face on
	-- release, always the same length. (The charged dash and its sonic boom were removed 2026-12-06: the owner, "were
	-- removing that tp dash".)
	Dash = {
		-- was 60 (2026-12-06, no charge: the owner asked for every movement move to be stronger)
		BurstBase = 70, -- running burst speed = BurstBase + BurstPerSpeed x your real speed, up to BurstMax
		BurstPerSpeed = 0.9,
		BurstMax = 190,
		BurstSeconds = 0.22,
		-- The standing dash (2026-12-06, no charge): was 22 studs in 0.3 s at a tap to 85 in 0.09 s at a full charge.
		StandingDistance = 50, -- studs
		StandingSeconds = 0.2,
		StandingFxPower = 0.5, -- how big its gust effect plays, 0 to 1 (it was the charge)
		ExitSpeedShare = 0.3, -- share of the dash's speed kept as running speed afterwards ...
		-- ... and never less than this many times Movement.RunSpeed: THE BOOST (2026-12-06, design/run-and-keys-plan.md, the
		-- owner: "pressing shift will sorta boost your speed temporarily"). It eases back to RunSpeed at
		-- Movement.OverspeedDeceleration: 75 to 50 in about a second. On the Feel tab.
		BoostExit = 1.5,
		Taper = 1.5, -- how front-loaded a dash is: 0 is one even speed; higher puts more of the push at the start
		-- THE PUSH DASH (2026-12-07, design/push-dash-plan.md; Core/Moves.pushSpeed and pushDrag). 1: Q pushes the
		-- body (adds speed along its travel, then the keys steer and brake it while a drag takes it back to a run).
		-- 0: the old burst above (a path along a line, then the boost). On the Feel tab, to compare in play.
		PushOn = 1,
		Push = 80, -- studs/s added to a running body ...
		PushMax = 130, -- ... never past this
		StandingPush = 100, -- from rest, the way you face
		PushOnset = 0.05, -- seconds the push takes to go in: a drive off the foot, not a teleport
		Drag = 40, -- studs/s lost per second while pushed ...
		DragPerSpeed = 2.5, -- ... plus this for every stud/s above the running speed: heavy at the top
		-- The fast part, for the dash punch, the endlag and the effects: until the push has fallen to this many
		-- times the running speed.
		PushFastShare = 1.5,
		-- THE WALL PUSH-OFF (2026-12-07, the owner: "Build all six"; the Igris pillar kick). A pushed body still in its
		-- fast part that meets a wall while you steer away from it is pushed off the wall that way, at the push's top
		-- speed times WallPushKeep, with a ring of wind on the wall (Fx/WallPushFx). WallPushes per dash.
		WallPushOn = 1,
		WallPushKeep = 0.9,
		WallPushMinDot = 0.25, -- how far away from the wall the keys must point (0 along it, 1 straight out)
		WallPushReach = 3.5, -- studs ahead of the body's middle that count as meeting the wall
		WallPushes = 1,
		-- A SHARP TURN in a push: turning this many degrees within TurnBurstSeconds, going at least TurnBurstSpeed,
		-- sets off the turn burst (rays and a ring of dust on the floor, Fx/PushFloorFx; its switch is
		-- MoveFxConfig.TurnBurstOn). Seen by everyone.
		-- The push dash's floor looks (kick-off dust, floor line and wake, turn burst) were rebuilt 2026-12-11 with
		-- their own switches in MoveFxConfig; the old FloorStreak switch here went with the leg ribbons.
		-- The wall push-off's look was rebuilt 2026-12-11 (Fx/WallPushFx) with its own switches in MoveFxConfig, the
		-- wall stick's (Fx/WallStickFx) with its own switch there (MoveFxConfig.WallStick.On), and the hard landing's
		-- (Fx/HardLandFx) with its own (MoveFxConfig.HardLand.On).
		TurnBurstDegrees = 30,
		TurnBurstSeconds = 0.25,
		TurnBurstSpeed = 75,
		-- 0: the dash reads its speed curve at the start of each movement step, as it always has. That is too fast for
		-- the whole step, so it arrives early: 0.18 s for a 0.22 s dash at 60 frames a second, 0.15 s at 13.
		-- 1: it holds the speed that keeps it ON the curve (Moves.dashPace), so it takes its own time at any frame
		-- rate. That is about a sixth longer than the dash has been in play, so the owner picks it by play (the Feel
		-- tab's "Dash on the clock"); until then it stays 0.
		OnTheClock = 0,
		-- seconds between dashes of any kind. Was 1.2 (2026-12-06, design/cooldowns-plan.md piece 3, the owner: "u can also
		-- spam dash too"): half again as long, not more. Its endlag is Overrides.Endlag.Dash. On the Feel tab.
		Cooldown = 1.8,
		WallMargin = 2.5, -- a dash stops this far short of a wall
		BodyRadius = 3, -- how near its path a fighter must be for a dash attack to catch them
		BodyTall = 6, -- and how far above or below
	},

	-- THE AIR PUNCH'S ARC (design/air-punch-plan.md, agreed by the owner 2026-12-06: "Yes, build it"). The air punch
	-- was a glide: the body's velocity written every frame as "straight at the aim" for 0.18 s, with gravity off. It
	-- is now one push, worked out like a throw, added to what the body is already doing, with gravity pulling the
	-- whole way (Core/AirPunch). Where it aims, how far it reaches and when it strikes are unchanged.
	AirPunch = {
		-- 1: the arc. 0: the old glide, kept so the two can be compared in play. On the Feel tab.
		Arc = 1,
		-- studs/s: the most the push may change the body's velocity by. The plan said 80; at 80 a throw from rest
		-- fell 2 studs short of the 16 stud level reach the plan also promised to keep (it needs 93), so it is 95.
		-- The old glide went at up to 89.
		MaxPush = 95,
		-- seconds the push comes in over: the body's effort. At 60 frames a second a 12 stud throw then changes
		-- the velocity by about 12 studs/s a step, where the glide changed it by 63 in one.
		BuildSeconds = 0.08,
		HitKeep = 0.3, -- share of the forward speed left when the punch connects: it hit something
		-- After the strike the push fades: FadeRate of what is left every second, and FadeFloor studs/s every
		-- second on top so it ends. A miss carries on past the aim, about 7 studs after a gentle push and 17 at
		-- the ceiling. (The plan's steady 120 carried 37 at the ceiling, outside its own "8 to 20".)
		FadeRate = 5,
		FadeFloor = 12,
		StopShort = 2.5, -- studs short of the aim the body is thrown to, so the fist meets it (as the glide did)
		-- A slow screen works the push out a frame after the click, with less time left before the strike. It
		-- may then push up to this many times MaxPush, so it reaches as far as a fast screen does (measured
		-- 2026-12-06: without it a 12 frames a second stall reached half way).
		LateShare = 1.5,
	},

	-- THE KNOCK LOCK (the owner, 2026-12-05: "Yes, lock them"). A fighter knocked along the floor by a hit cannot
	-- dash or jump out of the slide while the knock is still strong. Punching and blocking are not locked. A real
	-- launching hit already locks every key for its hitstun (0.3 s for the string's last hit); this carries on from
	-- there. Before it, a fighter hit by the last punch (70 studs/s) could dash away at 0.3 s, still sliding at 52.
	Knock = {
		-- studs/s of knock left under which dash and jump come back. 26 is half way, in time, between "free when the
		-- hitstun ends" and "locked for the whole slide": 0.73 s after the string's last hit by the arithmetic, and
		-- 0.86 s measured in play (the hit's small hop fades slower, and the test screen was slow). 0 locks the whole
		-- slide.
		-- Holding against the knock fades it faster, so it also frees you sooner. On the Feel tab.
		FreeSpeed = 30, -- [was 26; 30 keeps it about half way for the string's last hit at its new launch of 80 (2026-12-06 knockback raise): 0.83 s. Even, for the Feel slider's step]
		-- The lock never lasts longer than this after the hit, however hard it was (a hit at the ceiling would lock for
		-- 1.15 s by its fade alone; before the 2026-12-06 balance pass a 154 launch locked for 2.1 s).
		MaxSeconds = 0.9,
		ServerSlack = 0.1, -- seconds the server lets go early, so a client that was right is never refused for lag
		-- THE WALL STICK (2026-12-07; its look rebuilt 2026-12-11 from ox-UqSuAV4w's crater, Fx/WallStickFx): a knocked
		-- body still going at least this fast (studs/s) that meets a wall head-on (WallStickFacing: 1 straight in, 0 along
		-- it) stays in it for WallStickSeconds, in a crater broken into the wall, then drops.
		WallStickSpeed = 55,
		WallStickFacing = 0.5,
		WallStickSeconds = 0.4,
		WallStickReach = 3,
		WallStickGap = 1.1, -- studs from the wall's face to the held body's middle (an R6 torso is 1 deep)
	},

	-- F. Hold to block: slow, no ordinary knockback, no attacks. M1 while blocking tries a COUNTER: it must
	-- be pressed within CounterWindow BEFORE the hit lands. A counter sends the hit back at whoever threw it.
	Block = {
		MoveShare = 0.35, -- share of running speed while blocking
		-- The counter's own timing: it can catch a hit from CounterStartup after its M1 until CounterWindow
		-- after it (a 0.14 s catch). Pressed later than CounterStartup before the impact, it is too late.
		CounterStartup = 0.05,
		CounterWindow = 0.19,
		CounterCooldown = 0.9, -- seconds after a counter attempt before the next
		-- A counter gives the attacker ONE short shove of its own strength, the same whatever was coming in:
		-- about a body width or two of room on level ground (24 studs/s slides about 5 studs).
		CounterShove = 24, -- studs/s
		CounterHitstun = 0.3, -- and interrupts them this long: their move is cancelled
		MissLock = 0.25, -- a counter that met nothing leaves you open this long: the block is down
		-- A guard-BREAKING hit (the Greataxe's committed chop, a heavy slam's centre) beats a held block.
		-- THE GUARD (balance pass 3, 2026-12-11; Core/Moves.guardTake). Every hit a block absorbs costs it the hit's
		-- stagger; the hit that empties it breaks it like a guard-breaking hit (below). Before this a block took every hit
		-- of six kits for free, so holding F at the edge could not be rung out. 70: one whole string of any kit's class
		-- is held (the Bruiser's, the heaviest, costs 67); the Brawler's second string in a row breaks on its last hit.
		GuardMax = 70,
		GuardRegenDelay = 1, -- seconds after the last blocked hit before the guard starts to come back
		GuardRegenPerSecond = 40, -- then it comes back this fast
		BreakStagger = 20, -- stagger added on top of the hit's own
		BreakHitstun = 0.45, -- the defender is opened up at least this long
		-- The guard-break clip (design/kits/guard_break_blueprint_v1.md) is keyed at this length and played at
		-- (its length / the real stun), held within these speeds, so its scramble back ends as control returns.
		BreakClipSeconds = 0.6,
		BreakClipSpeedMin = 0.6,
		BreakClipSpeedMax = 1.4,
	},

	-- M1 first, then Space, at rest: the uppercut. One power, however long the keys are held.
	Uppercut = {
		Windup = 0.18,
		-- A share of the kit Uppercut's arc (GameConfig.Uppercut). Was 0.55 at a tap to 1.2 at a full charge (balance
		-- pass 2); 2026-12-06 no charge: 1.0, a launch of about 67, still a ring-out move without the old full 80.
		Power = 1,
		-- (2026-12-06 balance pass 2) Seconds between uppercuts. Its old settings said 5 and nothing applied them: it had none.
		Cooldown = 2.5,
		Hitstun = 0.25, -- seconds the one it hits is locked, like the other launchers (it gave none at all)
	},

	-- M1 first, then Q: the dash punch. Dashes at the aim point and punches on arrival or contact.
	DashPunch = {
		ContactRange = 6.5, -- within this of someone ahead, the punch goes at once
		Behind = 3.5, -- and the dash never carries the puncher closer than this
		ContactSpeed = 10, -- the speed kept into the punch: a short glide, to where the fist reaches
		Windup = 0.08, -- was 0.04 (2026-12-11 balance pass: with first hit wins, no jab could beat it)
		LaunchBase = 57, -- [was 50; the knockback raise above, the same share as the string's last hit]
		-- launch = LaunchBase + LaunchPerSpeed x the dash's speed (credited to SpeedCredit) ... [was 55: 2026-12-06 balance pass, 59 to 78 by the dash's speed]
		LaunchPerSpeed = 0.15, -- was 0.35 (2026-12-06 balance pass: it could reach 171)
		SpeedCredit = 190, -- the most dash speed the punch is credited with
		Hitstun = 0.4,
		Stagger = 30, -- (the M1 charge's +12 launch and +20 stagger went 2026-12-06: design/no-charge-plan.md)
	},

	-- M1 pressed during a jump YOU started (or the aimed propulsion): the slam. Dives at the aimed spot and
	-- hits everyone around the landing. Stun and stagger only: no sideways launch.
	Slam = {
		-- REACH, measured from the TAKEOFF. J is one ordinary running jump on level ground; A is this arena's cap.
		-- An ordinary jump-slam may land up to min(J, A) from where the jump began; the strongest takeoff (a
		-- full-speed running jump) up to min(2 x J, A); others in between by takeoff strength.
		JumpDistance = 37, -- J, studs: a running jump at 50 studs/s (the running speed). MEASURE in play and correct this.
		MaxRange = 90, -- A, studs: about a quarter of the fighting floor's width (360)
		LocalDive = 4, -- with the allowance already spent, a slam still moves this far along its aim
		-- THE DIVE. The velocity at the click is kept; extra downward pull blends in, and the path is steered
		-- toward the landing point with limited sideways acceleration.
		DiveGravity = 380, -- extra downward acceleration at full blend, studs/s^2 (on top of gravity)
		DiveBlend = 0.2, -- seconds for that extra pull to come in fully
		-- (rework-13: 240 swung the hips at the cursor and added 30 studs/s out of nowhere; now the arc you
		-- jumped with carries on and the aim only corrects it.)
		SteerAccel = 140, -- the most the flat velocity may change, studs/s^2
		MaxSteerSpeed = 120, -- the most flat speed the steering asks for ...
		MinSteerSpeed = 35, -- ... and never more than the flat speed at the click, or this from a standing hop
		-- THE IMPACT. strength = the lesser of the takeoff's strength and (closing speed / HardLandingSpeed).
		HardLandingSpeed = 160, -- closing speed into the floor (studs/s) that counts as a full-strength landing
		MediumAt = 0.35, -- strength at or above this is a medium slam ...
		HeavyAt = 0.75, -- ... and at or above this a heavy one
		-- Light: a direct, weapon-sized contact only. No area, no floor damage.
		Light = { Radius = 4, Stun = 0.3, Stagger = 12 }, -- was 4.5
		-- Medium: a modest nearby stagger area.
		Medium = { Radius = 6.5, Centre = 3, Stun = 0.5, Stagger = 28, EdgeShare = 0.6 }, -- was 9 and 4
		-- Heavy: a bounded area, strongest near the centre. A clean centre hit opens a finisher.
		Heavy = { Radius = 10, Centre = 4, Stun = 0.9, Stagger = 55, EdgeShare = 0.45 }, -- was 16 and 6
		Tall = 7, -- how far above or below the landing someone can be
		RangeSlack = 12, -- studs the server allows past the allowance for what it sees late
		ArmSeconds = 3, -- the landing must come within this long of starting the dive
	},

	-- Q + Space: the aimed propulsion. A burst along the aim, upward too. It is voluntary airtime: M1 slams.
	Propulsion = {
		-- ONE push along the aim, then gravity has you: aim up for distance. Its reach follows from the arc.
		-- 2026-12-06, no charge: was 85 at a tap to 150 fully charged.
		LaunchSpeed = 135, -- studs/s
		FxPower = 0.75, -- how big its gust effect plays, 0 to 1 (it was the charge)
		-- From the floor the aim is lifted to at least this (0.3 is about 17 degrees), so it is always a real
		-- hop. (Measured 2026-11-29: at 0.12 a level aim never left the floor and slid 110 studs.)
		MinUp = 0.3,
		Strength = 0.85, -- the slam strength this airtime counts as (was 0.45 at a tap to 1 fully charged)
	},

	-- (The delayed strike, Q then M1, was removed 2026-12-06: the owner, "we should jusst remove the delayed strike its
	-- pretty bad". design/flow-plan.md.)

	-- THE EIGHT SPECIALS: each kit's R (special attack) and T (mobility attack), by skill id
	-- (Config/Abilities.Kits; rules in Server/Services/SpecialService). All are single presses.
	-- Every one has: Cooldown, Startup (seconds from the press until it can first hit, or releases its
	-- projectile), its active time (named per move) and Recovery (seconds before normal actions resume).
	-- Launch is knockback speed (studs/s), Hitstun seconds of action lock, Stagger the stagger added, Gain the
	-- Bloodlust one landed hit is worth (kept small per beat on the multi-hit ones, so one cast can't fill it).
	-- ArmoredWindup = true: HYPERARMOUR. A hit on the caster does not cancel it, from the press to its end (Core/Combat.hitCancels;
	-- SpecialService). Only the heavy specials with a long windup have it (the owner, 2026-12-11: "only really heavy ones
	-- with longer windup to make it fair. but the lighter ones with quick windup stay cancellable"); without it a hit that
	-- lands first cancels the special, as it does a punch. A switch per move, on or off by hand: not worked out from Startup.
	Specials = {
		-- BOXER R: a planted lane of rapid punches. Blockable throughout; R again (or F) stops it between
		-- beats; a counter on one beat ends all later ones. Each beat that lands drives them back along the lane
		-- at DragPush (the ring-out rework, 2026-12-06: the barrage walks them toward the edge); only the last
		-- beat launches.
		Barrage = {
			Cooldown = 6,
			Startup = 0.2,
			Beats = 6, -- strike beats, however many fists are drawn
			BeatSeconds = 0.125, -- 6 beats = 0.75 s active
			Recovery = 0.22,
			ExitRecovery = 0.2, -- after stopping it yourself
			Length = 12, -- the lane's reach, studs (past M1's); was 16 (hitbox pass, 2026-11-30)
			HalfWidth = 2.5, -- was 3.5
			Tall = 6,
			Hitstun = 0.18,
			Stagger = 5,
			Gain = 2,
			DragPush = 10, -- studs/s each landed beat tops them up to, back along the lane (about a stud a beat)
			LastReachExtra = 3, -- the last beat reaches this much past Length (the beats have walked them back)
			LastLaunch = 85, -- was 55 (about 25 studs); now about 70 (KitThrow.carry)
			LastUp = 20,
			LastHitstun = 0.3,
			LastStagger = 12,
		},
		-- BOXER T: a short run the way the keys point (the ring-out rework: a mobility move first); the first
		-- fighter reached ahead takes one gut punch, which sets up a string rather than ending it.
		GutPunch = {
			Cooldown = 7,
			Startup = 0.15,
			Speed = 75, -- studs/s
			MaxSeconds = 0.5, -- the run's cap (37 studs)
			Recovery = 0.26,
			Contact = 6.5, -- within this of someone ahead, the punch goes
			Launch = 65, -- was 95 (about 75 studs); now about 35
			Hitstun = 0.35,
			Stagger = 25,
			Gain = 16,
		},
		-- SAMURAI R: one slash that travels down the aimed lane, cutting each fighter once. Solid cover stops it.
		Slash = {
			Cooldown = 7,
			Startup = 0.24,
			Speed = 110,
			Range = 30, -- was 60
			HalfWidth = 3, -- thin: a sidestep clears it
			Tall = 6,
			Recovery = 0.27,
			Launch = 70,
			Hitstun = 0.3,
			Stagger = 20,
			Gain = 16,
		},
		-- SAMURAI T: a short blink (shortened at a wall), then a rising slash in a fan at the arrival.
		BlinkCut = {
			Cooldown = 7,
			Startup = 0.18, -- the tell
			Distance = 20, -- was 28
			Seconds = 0.08,
			SlashSeconds = 0.1,
			Recovery = 0.27,
			Range = 8, -- was 9
			Degrees = 75, -- either side of straight ahead
			Tall = 7,
			Launch = 50,
			Up = 85, -- the lift: a real arc under gravity from there
			Hitstun = 0.35,
			Stagger = 20,
			Gain = 16,
		},
		-- ARCHER R: one strong finite-range arrow with a little drop. It stops at the first wall or fighter.
		PowerArrow = {
			Cooldown = 8,
			Startup = 0.33, -- the draw
			Speed = 260,
			Range = 25, -- about three sword lengths (the owner, 2026-11-30; was 140)
			Drop = 0, -- it flies straight (was 25 studs/s^2 of fall)
			Radius = 3.2, -- how near its path a fighter must be (was 2.4: arrows missed what they touched)
			Recovery = 0.3,
			Launch = 115,
			Hitstun = 0.35,
			Stagger = 25,
			Gain = 24,
		},
		-- SNIPER CLASS, M1 HELD IN THE AIR: the body stops dead in the air while the shot charges, and it goes by
		-- itself at a full charge, so nobody can camp up there. It flies where the cursor points (the one aimed
		-- arrow), to the Power Arrow's reach. One per time in the air. A hit while floating drops it.
		AirShot = {
			Cooldown = 0.8,
			ChargeSeconds = 0.8, -- held this long past a tap, it looses by itself
			Startup = 0.05,
			Speed = 260,
			Range = 25,
			Drop = 0,
			Radius = 3.2, -- how near its path a fighter must be
			Recovery = 0.2,
			Launch = 55,
			Hitstun = 0.3,
			Stagger = 18,
			Gain = 10,
		},
		-- ARCHER T: a bounded vault, with a few arrows loosed straight down under the archer. It grants no slam.
		ArrowRain = {
			Cooldown = 9,
			Startup = 0.16,
			Up = 80, -- the vault's upward speed
			Drift = 14, -- and its flat speed, the way the archer faces
			Beats = 4, -- arrows
			FirstBeat = 0.2, -- seconds after the vault before the first
			BeatSeconds = 0.12,
			Radius = 5, -- the footprint under the archer (was 8)
			Below = 45, -- how far below the archer it reaches
			Recovery = 0.2,
			Hitstun = 0.2,
			Stagger = 9,
			Gain = 3,
			HitsPerTarget = 3,
		},
		-- GREATAXE R: a committed overhead chop. Its owner can't stop it; hyperarmoured from the press (ArmoredWindup), so
		-- ordinary hits don't interrupt it. A direct hit BREAKS an ordinary block. It chiefly staggers.
		Chop = {
			ArmoredWindup = true,
			Cooldown = 8,
			Startup = 0.43,
			Active = 0.12,
			Recovery = 0.4,
			Range = 9.5,
			Degrees = 35,
			Tall = 7,
			Launch = 30,
			Hitstun = 0.6,
			Stagger = 55,
			Gain = 24,
		},
		-- GREATAXE T: a spin that travels forward. Each fighter it meets is thrown outward, once per use.
		Spin = {
			Cooldown = 9,
			Startup = 0.28,
			Seconds = 0.6,
			Speed = 45, -- forward travel, studs/s (27 studs)
			Radius = 6.5, -- was 8.5: about what the axe reaches
			Tall = 6,
			Recovery = 0.35,
			Launch = 80,
			Hitstun = 0.3,
			Stagger = 22,
			Gain = 16,
		},

		-- THE SEVEN REMADE ELEMENTAL KITS (design/kits/elemental_kits_blueprint_v1.md, sections 5-11). Every skill has
		-- its own mechanic; the blueprint has the verbs and the reasons, these are the starting values.

		-- INFERNO R: a fire ball down the facing; it explodes on the first fighter (within Radius of its path) or
		-- solid thing, or at the end of its Range, throwing everyone within Blast outward from that point.
		-- (ring-out rework: its blast throws away from the Inferno, not out from the blast's middle)
		Fireball = {
			Cooldown = 7,
			Startup = 0.22,
			Speed = 85,
			Range = 40,
			Radius = 3,
			Blast = 9,
			Tall = 6,
			Recovery = 0.28,
			Launch = 85,
			Up = 35,
			Hitstun = 0.3,
			Stagger = 22,
			Gain = 18,
		},
		-- INFERNO T, the Jet Dash (replaced the Blastoff leap, 2026-12-06: "the blast off and pounce aarent really
		-- moves i like"): fire from the hands drives the Inferno Distance studs the way the keys point, low, on the
		-- floor or flat in the air (the client's own run). Everyone it passes within Radius is shoved aside, away
		-- from its path, once.
		-- Its own feel (design/kits/ringout_q_feel_plan_v1.md, 2026-12-07; Core/QShape): a jet that BUILDS, the opposite
		-- of the Shift dash's burst. From From to To studs/s over Seconds (about 40 studs), A and D steer it by up to
		-- SteerDegrees a second, and it leaves the body at ExitRun times the running speed. Its shove grows with the speed
		-- it has built (ShoveRef studs/s gives Launch; ShoveLeast to ShoveMost times that).
		Combust = {
			Cooldown = 7,
			Startup = 0.08,
			Shape = "build",
			From = 50,
			To = 140,
			Seconds = 0.42,
			SteerDegrees = 90,
			ExitRun = 1.6,
			FovPerSpeed = 0.06, -- the camera widens with the speed above running: a push-in as it builds
			ShoveRef = 95,
			ShoveLeast = 0.7,
			ShoveMost = 1.3,
			Radius = 4,
			Tall = 5,
			Recovery = 0.2,
			Launch = 45, -- about 25 studs: it clears a way, it does not carry
			Lift = 15,
			Hitstun = 0.25,
			Stagger = 12,
			Gain = 8,
		},
		-- FROST R: a stomp, then a wall of ice spikes runs forward along the floor; each fighter it reaches is thrown
		-- forward along the run and up (each once). Solid cover stops the wall.
		IceWall = {
			Cooldown = 8,
			Startup = 0.3,
			Speed = 70,
			Range = 26,
			HalfWidth = 2.5, -- along the ridge
			-- The fan of crystals it opens with (Fx/FrostFx's cluster, its middle 8 studs ahead) is far wider than the
			-- ridge: its hit is as wide as the ice reaches at body height, from BurstFrom to BurstTo studs ahead.
			BurstHalfWidth = 7,
			BurstFrom = 4,
			BurstTo = 12,
			Tall = 6,
			Recovery = 0.35,
			Launch = 80, -- along the run; was 25 with 110 up (about 16 studs: they landed where they stood)
			Up = 50, -- now about 79 studs (KitThrow.carry)
			Hitstun = 0.4,
			Stagger = 25,
			Gain = 16,
			SpikeSeconds = 1.5, -- how long the spikes stand before they break (only what's shown)
		},
		-- FROST T: a fast skate the way the keys point, on the floor or flat in the air (the client's run); every
		-- fighter within Radius of the body
		-- while it runs is frozen for FreezeSeconds; the next hit on them shatters it, ShatterBonus times as hard.
		FrostDash = {
			Cooldown = 8,
			Startup = 0.06,
			Speed = 110,
			Seconds = 0.36,
			Turn = 0.15,
			Radius = 6,
			Tall = 6,
			Recovery = 0.12,
			FreezeSeconds = 1,
			ShatterBonus = 1.25, -- was 1.5 (2026-12-06 balance pass 2: a full uppercut on a frozen target was 225)
			Gain = 8,
		},
		-- TEMPEST R: a whirlwind crawls forward from Ahead studs in front; every Every seconds it hits everyone within
		-- Radius of its centre and pulls them in (at most MaxHits each); at the end it flings whoever is inside, away
		-- from the Tempest (ring-out rework: never back over the Tempest's head).
		Twister = {
			Cooldown = 9,
			Startup = 0.25,
			Ahead = 4,
			Speed = 22,
			Seconds = 1.2,
			Every = 0.15,
			Radius = 5,
			Tall = 7,
			Pull = 30, -- studs/s toward the centre, per beat
			Recovery = 0.25,
			Hitstun = 0.2,
			Stagger = 4,
			MaxHits = 6,
			Gain = 2,
			LastLaunch = 80,
			LastUp = 55,
			LastHitstun = 0.3,
			LastStagger = 15,
		},
		-- TEMPEST T: a vanish and reappear Distance studs ahead the way the keys point (the client's own blink);
		-- once it has arrived, everyone within Radius is pulled toward the Tempest.
		GaleStep = {
			Cooldown = 6,
			Startup = 0.1,
			Distance = 22,
			Seconds = 0.08,
			Radius = 9,
			Tall = 6,
			Recovery = 0.18,
			Pull = 50,
			Hitstun = 0.25,
			Stagger = 8,
			Gain = 8,
		},
		-- TRICKSTER R, the Afterimage strike (was a counter stance; the owner, 2026-12-06: counters are F's job): an
		-- afterimage stays where the Trickster stood; the Trickster blinks Behind studs past the nearest fighter within
		-- Reach in front (its client moves it) and Punish seconds later backfists them back through the afterimage.
		-- Nobody in front: a whiff where it stands.
		Feint = {
			Cooldown = 8,
			Startup = 0.12,
			Window = 0.3, -- the afterimage's taunt before the blink (and the whiff's length)
			Reach = 18,
			Degrees = 70, -- the fan in front it looks in
			Tall = 6,
			Behind = 3, -- studs past the target the Trickster appears
			Punish = 0.08,
			Recovery = 0.35,
			Launch = 85, -- was 75 (about 57 studs); now about 71
			Up = 20,
			Hitstun = 0.35,
			Stagger = 25,
			Gain = 20,
		},
		-- TRICKSTER T: a low dive roll Distance studs the way the keys point (with none, straight back from the facing,
		-- where the old back-flip went), on the floor or flat in the air (the client's run; it was a high flip away
		-- from the nearest fighter, which could throw the Trickster off the edge). Where it set off, Pops bombs drop
		-- (design/kits/plans_v2/trickster_bombs_plan_v1.md; the owner, 2026-12-11: "round bombs", "three the same",
		-- "0.15 is fine", "doesnt need much stun"): the first goes off Fuse seconds after the startup, the rest
		-- PopSeconds apart, each on everyone within Radius of its blast and not behind cover; the last throws them
		-- away from that spot. Bombs: where they fall and when they go off (Core/BombDrop, the same on the server and
		-- on every client).
		-- Its own feel (design/kits/ringout_q_feel_plan_v1.md, 2026-12-07; Core/QShape): a short front-loaded DIVE, From
		-- falling to To studs/s over Seconds (about 16 studs), ending nearly stopped and ready to act. It dodges every
		-- hit from DodgeFrom seconds after the press for DodgeSeconds (the owner picked the real dodge).
		FlipTrap = {
			Cooldown = 6,
			Startup = 0.05,
			Shape = "dive",
			From = 135,
			To = 10,
			Seconds = 0.22,
			DodgeFrom = 0.085,
			DodgeSeconds = 0.15,
			FovPerSpeed = 0,
			Fuse = 0.45,
			Pops = 3,
			PopSeconds = 0.15, -- the owner, 2026-12-11 (0.08 when they were firecrackers)
			Radius = 8,
			Tall = 5,
			Recovery = 0.15,
			Hitstun = 0.15,
			Stagger = 5,
			Gain = 3,
			LastLaunch = 55,
			LastUp = 25,
			LastHitstun = 0.3,
			LastStagger = 12,
			Bombs = {
				Release = 0.03, -- seconds after the press the bombs leave the hand (in the startup, before the roll)
				HandBelowRoot = 1.8, -- the hand they leave is this far below the root (about 1.2 studs off the floor)
				Bounce = 0.3, -- studs a bomb bounces up after it first lands
				FloorReach = 12, -- a floor within this far below 2 studs over the root catches them (the effects' rule)
				CentreUp = 3, -- a blast's middle is this far over its bomb's bottom (a root's height: the Tall check)
				Size = 0.8, -- studs across: palm sized (the owner, 2026-12-11, of 1.3: "smaller", "should be like palm sized"; an R6 hand is 1)
				Spacing = 1.1, -- studs between bombs in a row across the roll; the look only (each blast's middle is the row's)
				FuseSpeed = 0.8, -- studs a second a fuse burns, so its laid length is its time; the look only
			},
		},
		-- BEAST R: a lunge (the client's burst) with Rakes rakes RakeSeconds apart, the first at the end of the
		-- startup. Each reaches Range in a Degrees fan ahead; all but the last drag whoever they reach along at
		-- DragPush (below the lunge's speed, so they stay in reach); the last reaches all round to LastReach.
		Maul = {
			Cooldown = 7,
			Startup = 0.12,
			LungeSpeed = 60,
			LungeSeconds = 0.55,
			Behind = 3.5, -- studs kept from the one being clawed, so the lunge never runs through them
			Rakes = 4,
			RakeSeconds = 0.13,
			Range = 8,
			Degrees = 75,
			Tall = 6,
			DragPush = 52,
			DragLift = 8,
			Hitstun = 0.2,
			Stagger = 6,
			Gain = 4,
			LastReach = 11,
			LastLaunch = 95, -- was 105 with 40 up (about 119 studs); now about 99, still the strongest R
			LastUp = 35,
			LastHitstun = 0.35,
			LastStagger = 22,
			Recovery = 0.3,
		},
		-- BEAST T, the Claw Drag (replaced the Pounce leap, 2026-12-06): a low lunge Distance studs the way the keys
		-- point, the claws driving it along the floor (flat in the air), the client's own run. The first fighter met
		-- within Contact is raked and carried to the end of it, then thrown on.
		-- Its own feel (design/kits/ringout_q_feel_plan_v1.md, 2026-12-07; Core/QShape): three SURGES, one per claw bite
		-- (each from Peak easing to Low, Every seconds apart, about 9 studs), then a skid from Low to nothing over
		-- SkidSeconds: about 31 studs in all, hugging the floor.
		BeastLeap = {
			Cooldown = 7,
			Startup = 0.1,
			Shape = "surges",
			Count = 3,
			Every = 0.13,
			Peak = 148,
			Low = 30,
			SkidSeconds = 0.27,
			FovPerSpeed = 0.04, -- each bite bumps the camera
			Contact = 5,
			-- The catch is kept CarryGap studs ahead of the Beast at the Beast's own speed, so each bite shoves it on
			-- (measured in play 2026-12-07: carried on the drag's own clock, it shot 37 studs ahead while the Beast
			-- still waited a step behind for the carry to show). CarryCatchUp studs/s for each stud off that gap.
			CarryEvery = 0.03,
			CarryGap = 3.5,
			CarryCatchUp = 8,
			Recovery = 0.22,
			Launch = 50, -- about 35 studs
			Lift = 10,
			Hitstun = 0.35,
			Stagger = 20,
			Gain = 14,
		},
		-- DRAGON R: rooted (it may turn), fire pours out for Seconds in a cone Length long, MouthWidth wide at the
		-- mouth and EndWidth at its end. Every Every seconds everyone in it is pushed back (a steady shove, not a
		-- throw); at most MaxTicks each. Solid cover stops it. The pour ends with a last gout that throws whoever is
		-- still in the cone (ring-out rework, 2026-12-06).
		DragonBreath = {
			Cooldown = 9,
			Startup = 0.35,
			Seconds = 0.8,
			Every = 0.1,
			Length = 24,
			MouthWidth = 2,
			EndWidth = 9,
			Tall = 6,
			Push = 40, -- the speed each tick tops a fighter up to (knockback adds: SpecialService flatVelocity); was 30
			Hitstun = 0.12,
			Stagger = 3,
			MaxTicks = 8,
			Gain = 2,
			LastLaunch = 75, -- the last gout: about 60 studs on its own
			LastReach = 40, -- how far down the lane the last gout reaches whoever the breath was pushing
			LastUp = 20,
			LastHitstun = 0.3,
			LastStagger = 15,
			Recovery = 0.3,
		},
		-- DRAGON T: one wingbeat drives the Dragon Distance studs the way the keys point, low along the floor or flat
		-- in the air (the client's own run; it was a beat straight up, 2026-12-06: "a bigger focus on horizontal
		-- movement"). Its gust shoves everyone within Radius of where it beat, behind or beside it, away from there.
		-- Its own feel (design/kits/ringout_q_feel_plan_v1.md, 2026-12-07; Core/QShape): one beat, then a GLIDE. Forward
		-- From easing to To studs/s over Seconds (about 33 studs) along a shallow arc Rise studs high under
		-- GravityShare of gravity (the owner agreed 4 over the plan's 3); in the air it resets the fall. A and D steer
		-- it gently (SteerDegrees a second).
		Wingbeat = {
			Cooldown = 8,
			Startup = 0.1,
			Shape = "glide",
			From = 90,
			To = 25,
			Seconds = 0.7,
			Rise = 4,
			GravityShare = 0.33,
			SteerDegrees = 45,
			FovPerSpeed = 0.05,
			Radius = 9,
			Tall = 6,
			Recovery = 0.2,
			Launch = 40, -- about 13 studs: a gust, not a throw
			Hitstun = 0.2,
			Stagger = 8,
			Gain = 6,
		},
		-- BRUISER R: a ground pound (hyperarmoured from the press: ArmoredWindup). A ring spreads out to Radius in Spread seconds; each
		-- fighter it passes (on or near the floor, within Tall up) is thrown outward once; inside Centre it breaks
		-- a guard.
		Quake = {
			ArmoredWindup = true,
			Cooldown = 9,
			Startup = 0.4,
			Spread = 0.4,
			Radius = 16,
			Centre = 4,
			Tall = 4,
			Recovery = 0.4,
			Launch = 80, -- was 70 out, 70 up (about 71 studs, half of it height); now about 79 and flatter
			Up = 50,
			Hitstun = 0.35,
			Stagger = 28,
			Gain = 20,
		},
		-- BRUISER T: a shoulder charge the way the keys point (the client's run). Light and quick, so no ArmoredWindup: a hit
		-- cancels it. (With ArmoredWindup it would also be armoured for ArmorSeconds: the first hit that lands throws it
		-- only ArmorShare as hard.) The first fighter met within Contact is carried along
		-- and dumped at the end.
		Tackle = {
			Cooldown = 8,
			Startup = 0.12,
			Speed = 75,
			Seconds = 0.6,
			Turn = 0.35,
			Contact = 5,
			ArmorSeconds = 0.75,
			ArmorShare = 0.2,
			CarryEvery = 0.1,
			Recovery = 0.26,
			Launch = 70, -- was 85 with 30 up (about 77 studs); now about 50: it sets up, R sends
			Up = 20,
			Hitstun = 0.35,
			Stagger = 22,
			Gain = 16,
		},
	},

	-- Bloodlust: one meter per attacker AND target. Only your own hits on that fighter fill your meter toward them.
	Bloodlust = {
		Max = 100,
		DecayDelay = 10, -- DESIGN: seconds without a hit on that fighter before your meter toward them fades
		DecayPerSecond = 14,
		SetupGain = 6, -- a hit that does not launch
		LaunchGain = 16, -- a hit that launches
		HeavyGain = 24, -- an attack skill's swing, a launch of HeavyLaunch or more (a running punch only then: balance pass 3), a strong slam
		HeavyLaunch = 75, -- a launch this strong counts as heavy (it was the charged punch's top launch, 75)
		OpeningLaunch = 60, -- a launch at least this strong (or a slam-down) opens the finisher on that fighter
		OpeningSeconds = 1.8, -- how long G stays open
	},

	-- The four class profiles: every number is a multiple of the Brawler's. Pick one with the placeholder
	-- class buttons (Studio and the place's admins only) until kits carry a class.
	Classes = {
		Default = "Brawler",
		Order = {
			"Brawler",
			"Inferno",
			"Frost",
			"Tempest",
			"Trickster",
			"Beast",
			"Dragon",
			"Bruiser",
			"Sniper",
			"Slayer",
			"Berserker",
		},
		Brawler = {
			Windup = 1,
			Cooldown = 1,
			Launch = 1,
			Stagger = 1,
			Hitstun = 1,
			Reach = 1,
			Width = 1,
		},
		-- Short-range projectile basics: reaches just past fist range, hits softer; a charge or a run gives the reach and force.
		Sniper = {
			Windup = 1.1,
			Cooldown = 1.1,
			Launch = 0.85, -- was 0.7 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 0.8,
			Hitstun = 0.9,
			Reach = 1.29, -- about 9 studs: slightly longer than a sword (the owner, 2026-11-30; was 1.45)
			-- This class never slams. M1 in the air is a shot: a tap is a quick one thrown while falling, a hold
			-- floats and charges Specials.AirShot (Core/ComboInput noSlam, CombatController, SpecialService).
			AirShot = true,
			Width = 1, -- was 0.7, which shrank what an arrow could touch
			Arc = 70, -- degrees, centred on the facing
		},
		-- Knives and swords: faster swings, less per hit.
		-- Its M1 CHAIN is paced on its own (the owner, 2026-11-30, on a string at the 0.7 pace: "it flows wayy too
		-- fast ... the lack of startup/endlag"): a plain cut is 0.2 s of startup and 0.28 s of endlag, the
		-- finisher 0.36 s and 0.52 s. The charged, running and rising cuts keep Windup and Cooldown.
		Slayer = {
			Windup = 0.7,
			Cooldown = 0.7,
			-- 2026-12-06 (design/cooldowns-plan.md): the basic timings grew, so these shrink to keep the owner's 0.2 s and 0.28 s
			-- for a plain cut and 0.36 s of finisher startup exactly. The finisher's endlag comes out 0.56 s (was 0.52).
			ChainWindup = 0.2 / 0.12, -- x Timing.Light.Startup 0.12 = 0.2 s
			StepWindup = { [4] = 0.36 / 0.22 }, -- x Timing.Finisher.Startup 0.22 = 0.36 s
			ChainCooldown = 0.28 / 0.18, -- x Timing.Light.Recovery 0.18 = 0.28 s; x Timing.Finisher.Recovery 0.36 = 0.56 s
			Launch = 0.875, -- was 0.75 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 0.65,
			Hitstun = 0.85,
			Reach = 1.1,
			Width = 1,
			Arc = 110, -- degrees, centred: a cut crosses the whole body (the boxer's arc leans to the punching hand)
		},
		-- Hammers, axes, greatswords: slow and committed, heavy.
		Berserker = {
			Windup = 1.5,
			Cooldown = 1.45,
			Launch = 1.2, -- was 1.4 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 1.5,
			Hitstun = 1.25,
			Reach = 1.2,
			Width = 1.25,
			Arc = 130, -- degrees, centred
		},
		-- THE REMADE ELEMENTAL KITS' OWN PROFILES (design/kits/elemental_kits_blueprint_v1.md): each kit's basics play
		-- differently before any clip of its own exists.
		Inferno = { -- the Boxer's speed, a notch harder
			Windup = 1,
			-- Hit 4 is a round kick landing on frame 17 of its clip (its whole 13-frame whip, 2026-12-05): x Timing.Finisher.Startup
			-- (0.234 s: was 1.3 x 0.18, and stays 0.234 s now that the finisher's startup is 0.22, so the kick still lands on frame 17)
			StepWindup = { [4] = 0.234 / 0.22 },
			Cooldown = 1,
			Launch = 1.075, -- was 1.15 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 1,
			Hitstun = 1,
			Reach = 1,
			Width = 1.1,
		},
		Frost = { -- slower, softer throws, much heavier stagger
			Windup = 1.1,
			Cooldown = 1.1,
			Launch = 0.95, -- was 0.9 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 1.3,
			Hitstun = 1.15,
			Reach = 1,
			Width = 1,
		},
		Tempest = { -- the fastest chain, a little softer
			Windup = 0.8,
			Cooldown = 0.85,
			Launch = 0.95, -- was 0.9 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 0.85,
			Hitstun = 0.9,
			-- was 1.1 (balance pass 3, 2026-12-11): with the first hit to land winning, the fastest chain that also reached
			-- furthest won every M1 exchange against six of the seven other kits. Speed is its edge now; reach is the slow ones'.
			Reach = 1,
			Width = 1,
		},
		Trickster = {
			Windup = 0.85,
			Cooldown = 0.8,
			Launch = 0.925, -- was 0.85 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 0.9,
			Hitstun = 1,
			Reach = 1,
			Width = 0.95,
		},
		Beast = { -- short and wide: swipes, not punches
			Windup = 0.9,
			Cooldown = 0.9,
			Launch = 1,
			Stagger = 1.1,
			Hitstun = 1,
			Reach = 0.9,
			Width = 1.3,
			Arc = 120,
		},
		Dragon = { -- slow, long, solid
			Windup = 1.15,
			Cooldown = 1.1,
			Launch = 1.05, -- was 1.1 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 1,
			Hitstun = 1,
			Reach = 1.15,
			Width = 1,
		},
		Bruiser = { -- the heaviest basics in the game
			Windup = 1.3,
			Cooldown = 1.25,
			Launch = 1.15, -- was 1.3 (2026-12-06 balance pass: class launch differences halved)
			Stagger = 1.35,
			Hitstun = 1.15,
			-- was 1 (balance pass 3, 2026-12-11): the slowest chain of the kits, and with the first hit to land winning it lost
			-- every M1 exchange, the Dragon's (faster and longer) included. The Dragon's reach: it wins by spacing, not speed.
			Reach = 1.15,
			Width = 1.2,
		},
	},

	-- The camera. The field of view widens with real speed and narrows while a dash is charged or flying; the
	-- two are blended into one number, so they never fight.
	Camera = {
		SpeedFovStart = 35, -- real speed at which the view starts to widen
		SpeedFovFull = 100, -- ... and where it is widest
		SpeedFovMax = 16, -- degrees added at SpeedFovFull
		DashFov = 6, -- degrees taken off during a dash
		Ease = 6, -- how fast the view follows, per second
		HitShakeLaunch = 130, -- a hit this strong gives the full shake
		-- THE PULL-BACK (2026-12-07, the Boros wide shot): a hit launching at least this hard widens the view of the
		-- one who threw it and the one it hit by PullBackFov degrees, out fast and back over PullBackSeconds, so you see
		-- the body cross the screen. Off with the shake setting.
		PullBackFromLaunch = 70,
		PullBackFov = 12,
		PullBackSeconds = 0.45,
	},

	-- Numbers of the OLD game that the rework changes. They are written over GameConfig when the game
	-- boots (applyOverrides), so every old script reads them without being edited.
	Overrides = {
		-- THE UPPERCUT'S OUTWARD LAUNCH (2026-12-06 balance pass 2): 67 x the charge's power (0.55 to 1.2) is 37 for a quick one
		-- and 80 fully charged. It was 125: 69 and 150, and 172 for the Bruiser, with nothing to wait for. Its lift
		-- (GameConfig.Uppercut.Lift) is as it was: an uppercut sends someone up more than away.
		Uppercut = {
			ArcBase = 67,
		},
		Punch = {
			ComboHits = 4, -- DESIGN: the grounded chain is four hits
			ComboResetSeconds = 1, -- a chain starts over this long after its last punch, landed or not (a miss counts as a swing since 2026-12-06)
			-- THE STRING REST (design/cooldowns-plan.md, the owner 2026-12-06: "after 4 m1s u can still keep spamming m1 ...
			-- we need cooldowns"): seconds the whole M1 family waits after the string's last punch, counted from the end of that
			-- punch's own lock. Dash, jump, block and the skills don't wait for it. 0.9 is my starting value, not measured (no
			-- reference video shows two strings back to back): with the last punch's 0.36 s recovery a new string can start
			-- about 1.2 s after the last hit, about when the fighter it launched stops sliding (1.17 s). On the Feel tab.
			StringRestSeconds = 0.9,
			-- Each attack's own startup + active + recovery (Timing above) is what paces punches now. This
			-- is only a floor under them, and the queue's length.
			Cooldown = 0.2,
			BufferSeconds = 0.15, -- = Timing.QueueSeconds (0.12 until 2026-12-06, design/flow-plan.md)
			-- The chain's knock and hold (owner, 2026-11-29: retuned so fists land on the target). Each setup
			-- hit knocks its target Push studs on, and the puncher follows to LockMinDistance (= Punch.StepStop).
			-- 3.5 -> 1 (2026-12-03, the owner: "the m1 string steps forwards way to much. after all, the m1 string is only supposed
			-- to be possible when standing still otherwise itll just knock them away"): the three setup hits carry about 3 studs
			Push = 1, -- was 3.5, and 6.5 before that
			LockMinDistance = 4.2, -- was 2.4
			LockDistance = 4, -- was 2.8
			VerticalLimit = 6.5, -- was 4.5: a hop or a low ledge dodged a swing that visibly touched
			LockMaxDistance = 5.2, -- was 4; + Push = 8.7, inside the 9 studs a punch reaches
		},
		-- How long both poses freeze when a hit lands, in seconds: a light one, and the strongest.
		Animation = {
			HitStopMin = 0.05,
			HitStopMax = 0.09,
		},
		Jump = {
			Cooldown = 0.35, -- the jump is a core move now: no long wait between jumps
			UpBase = 50, -- a running jump's upward speed at no speed ...
			UpPerStud = 0.5, -- ... plus this per stud/s of takeoff speed ... (was 0.45; 2026-12-06 no-charge buff)
			UpMax = 105, -- ... up to this (was 95)
			ForwardShare = 1, -- the flat speed is carried into the air as it is, with no boost
			ForwardMax = 200,
		},
		Stagger = {
			Max = 100, -- the cap: stagger never builds past this, however many hits land
			MaxKnockbackMultiplier = 1, -- stagger no longer throws you further (owner: the slowdown alone)
			PerHit = 12, -- what a kit skill's hit adds (punches add their own: Punch above)
			HitRelief = 0, -- landing a hit no longer shakes off your own stagger
			RecoveryDelay = 0.8, -- seconds after the last hit before it starts to fade
			RecoveryPerSecond = 40, -- then it fades this fast: full stagger is gone in 2.5 s
			SpeedPenaltyMax = 0.45, -- share of running speed lost at full stagger
			SpeedPenaltyCurve = 1, -- 1: the slowdown grows evenly with stagger
		},
		Clash = {
			Enabled = false, -- the tap-battle is retired: two punches that meet both land
		},
		Endlag = {
			-- The slammer's own recovery after a light or medium landing, and after a heavy one (2026-12-06 balance pass 2).
			-- These were "Slam" 0.12 and "SlamHeavy" 0.33, but an old Bruiser move's SlamMiss 0.75 in
			-- Config/Abilities.Endlag won under the name "Slam", so the light slam really locked for 0.75 s and the
			-- heavy one for 0.33. Their own names now, and the heavier slam costs the more.
			DiveSlam = 0.4,
			DiveSlamHeavy = 0.5,
			Dash = 0.25, -- was GameConfig's 0.2 (2026-12-06, design/cooldowns-plan.md piece 3)
		},
		-- Real gravity, the same going up as coming down, and no speed cap on a fall inside the arena: a jump
		-- is a true arc (the old game fell at 1.3 x gravity and stopped speeding up at 90 studs/s, which made
		-- the end of every high jump a straight line).
		AirRecovery = {
			FallGravityScale = 1,
			MaxFallSpeed = 600,
		},
	},

	-- Not numbers. EndlagNames: what each basic attack's recovery is kept under in GameConfig.Endlag. Copies: the tables
	-- made from these numbers at boot, so the admin panel's Feel tab can change them too (Core/Feel).
	EndlagNames = {
		Light = "PunchLight",
		Finisher = "PunchFinisher",
		Momentum = "PunchMomentum",
		Uppercut = "Uppercut",
	},
	Copies = {
		Movement = setmetatable({}, { __mode = "k" }) :: any,
		Endlag = setmetatable({}, { __mode = "k" }) :: any,
	},
}

--- Writes Overrides over the generated GameConfig, once, before anything else reads it (the two boot
--- scripts call this first; specs that need the rework's numbers call it themselves).
function CombatConfig.applyOverrides(gameConfig: { [string]: any })
	for section, values in CombatConfig.Overrides :: any do
		local target = gameConfig[section]
		if type(target) == "table" then
			for key, value in values do
				target[key] = value
			end
		end
	end
	-- Each basic attack's Recovery is its endlag, under its own name (Core/Endlag reads a move's recovery
	-- by name: `<name>Hit` and `<name>Miss`).
	if type(gameConfig.Endlag) == "table" then
		for key, name in CombatConfig.EndlagNames do
			local timing = (CombatConfig.Timing :: any)[key]
			gameConfig.Endlag[name .. "Hit"] = timing.Recovery
			gameConfig.Endlag[name .. "Miss"] = timing.RecoveryMiss or timing.Recovery
		end
	end
	if type(gameConfig.Uppercut) == "table" then
		gameConfig.Uppercut.Windup = (CombatConfig.Timing :: any).Uppercut.Startup
	end
	(CombatConfig.Uppercut :: any).Windup = (CombatConfig.Timing :: any).Uppercut.Startup
	-- Each special's Recovery is its endlag (Core/Endlag reads a move's recovery by its name).
	if type(gameConfig.Endlag) == "table" then
		for skillId, special in CombatConfig.Specials :: any do
			gameConfig.Endlag[skillId] = special.Recovery
		end
	end
end

-- Each kit's Q move travels in its own shape (Core/QShape): its length decides how long it keeps the body busy.
local QShape: any
if script then
	QShape = require((script :: any).Parent.Parent.Core.QShape)
else
	local beside = "../Core/QShape"
	QShape = (require :: any)(beside)
end

--- How long a special runs from its press until its recovery starts: its startup plus its active time.
function CombatConfig.specialLead(skillId: string): number
	local special = (CombatConfig.Specials :: any)[skillId]
	if not special then
		return 0
	end
	local active = special.Active
		or special.Seconds
		or special.MaxSeconds
		or (special.Beats and special.Beats * special.BeatSeconds + (special.FirstBeat or 0))
		or (special.Range and special.Speed and special.Range / special.Speed)
		or 0
	if skillId == "BlinkCut" then
		active = special.Seconds + special.SlashSeconds
	elseif
		skillId == "Slash"
		or skillId == "PowerArrow"
		or skillId == "Fireball"
		or skillId == "IceWall"
		or skillId == "Twister"
	then
		-- the projectile, the wall, the whirlwind go on their own: the thrower is free after the release (the hits
		-- are the server's)
		active = 0
	elseif
		skillId == "Combust"
		or skillId == "BeastLeap"
		or skillId == "Wingbeat"
		or skillId == "FlipTrap"
	then
		-- the ring-out rework's runs (2026-12-06): busy for the length of the run itself, its own shape (Core/QShape)
		active = QShape.seconds(special)
	elseif skillId == "Feint" then
		active = special.Window + special.Punish
	elseif skillId == "Maul" then
		active = special.Rakes * special.RakeSeconds
	elseif skillId == "Quake" then
		active = special.Spread
	end
	return special.Startup + active
end

--- GameConfig.Movement with the rework's numbers laid over it: the settings every mover (players and bots)
--- steps with.
function CombatConfig.movementSettings(base: { [string]: any }): any
	local settings = table.clone(base)
	for key, value in CombatConfig.Movement :: any do
		settings[key] = value
	end
	CombatConfig.Copies.Movement[settings] = true
	return settings
end

return CombatConfig
