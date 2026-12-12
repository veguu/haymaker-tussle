--!strict
-- Abilities - every ability kit in the game. A kit is two skills: a MOBILITY skill on T (gamepad B)
-- and an ATTACK skill on R (gamepad L2). Everyone owns the Base kit; the rest are bought in the menu's
-- shop with Coins. One kit is equipped at a time. The rules are in Shared/Core/AbilityKit (tested),
-- the saving in Server/Services/PlayerDataService, the keys in Client/Controllers/AbilityController.
--
-- A skill with `built = false` is a placeholder: it can be bought and equipped, and the key just says
-- it isn't made yet. To make one real: write its client handler in AbilityController.HANDLERS (and a
-- server check if it touches anyone), then set `built = true`. Skill ids are unique across all kits.
--
-- HUD names have room for about 9 characters (the skill tile is 96 units wide).

export type Slot = "mobility" | "attack"

export type Skill = {
	id: string,
	name: string,
	blurb: string,
	built: boolean,
}

export type Kit = {
	id: string,
	name: string,
	blurb: string,
	price: number, -- Coins; 0 for a kit everyone has
	class: string?, -- its class profile (Config/CombatConfig.Classes); the old kits have none
	mobility: Skill,
	attack: Skill,
}

local Abilities = {}

-- The kit everyone starts with, and falls back to when a saved kit is not active (an archived one).
Abilities.DefaultKit = "Boxer"

-- Coins a brand new player starts with. A test balance until rounds pay out (user, 2026-11-12).
Abilities.StarterCoins = 1000

-- A TEST BALANCE for the people building the game (user, 2026-11-15: "me and my friend have like 20000
-- coins"). Each time one of these accounts joins, their Coins are raised to `Amount` if they have
-- fewer (never lowered), so every kit can be bought and tried. Roblox user ids: spicycaik, and the
-- other account working in the Team Create place. Empty the list to switch it off.
-- A ONE-TIME CLASS RESET FOR EVERYONE (the owner, 2026-11-18: so every player, the builders too, sees the
-- Classes page's silhouettes and the Shop with something in it). The first time a player joins after this
-- version went out, they keep the starter class and whichever of `Keep` they own, lose every other class, and
-- get back the Coins each lost class costs (Core/AbilityKit.classReset, PlayerDataService). It happens ONCE
-- for each player and each Version: raise Version to do it again; 0 switches it off for players not yet
-- reset. It cannot be undone for a player it has already run for.
Abilities.ClassReset = {
	Version = 1,
	Keep = { "Bruiser", "Inferno" },
}

Abilities.TestCoins = {
	Amount = 20000,
	UserIds = { 210649679, 190554622 },
}

-- WHAT A ROUND PAYS (Core/Payout, RewardService), when it ends, to every player who started it and
-- landed at least one hit (so standing still earns nothing):
--   Played      for taking part
--   PerHit      for each hit landed on someone still in the round (punch, kick, bump, clash), up to HitCap hits
--   PerRingOut  for each ring-out credited to you
--   Win         for being the last one standing
-- A round with fewer than MinFighters at the start pays nothing. Hits on bots count like any other.
Abilities.RoundPay = {
	Played = 5,
	PerHit = 1,
	HitCap = 25,
	PerRingOut = 10,
	Win = 30,
	MinFighters = 2,
}

-- THE ACTIVE KITS. The combat rework (2026-11-29) had four, one per class; on 2026-12-02 the owner dropped the
-- weapon classes (Samurai, Archer, Greataxe: archived below) and asked for the old elemental kits back, remade
-- ("frost, fire, trickster, dragon, beast etc. i still want them all to have unqiue animation kits"). The seven
-- remade kits keep their old kit ids (so whoever owned one owns it again) but every skill is NEW, with a new id
-- (design/kits/elemental_kits_blueprint_v1.md): the old ids are still answered by the archived code paths.
-- Each kit has its own class profile of the same name (Config/CombatConfig.Classes). T is the kit's MOBILITY
-- attack and R its SPECIAL attack: both single presses (their numbers are Config/CombatConfig.Specials, their
-- rules Server/Services/SpecialService). The shop and the Classes page list kits in this order.
Abilities.Order =
	{ "Boxer", "Tempest", "Bruiser", "Inferno", "Frost", "Trickster", "Beast", "Dragon" }

Abilities.Kits = {
	Boxer = {
		id = "Boxer",
		name = "Boxer",
		blurb = "Brawler. Fists up close: a barrage down a lane, and a running gut punch.",
		price = 0,
		class = "Brawler",
		mobility = {
			id = "GutPunch",
			name = "Gut Punch",
			blurb = "Run the way you're moving, on the floor or through the air. A punch to the first fighter in your way.",
			built = true,
		},
		attack = {
			id = "Barrage",
			name = "Barrage",
			blurb = "Plant your feet and throw a lane of rapid punches that drives them back. The last one throws them. R again stops it.",
			built = true,
		},
	},
	Tempest = {
		id = "Tempest",
		name = "Tempest",
		blurb = "Wind. The fastest fists, a whirlwind that carries them off, and a step that pulls them in.",
		price = 300,
		class = "Tempest",
		mobility = {
			id = "GaleStep",
			name = "Gale Step",
			blurb = "Vanish and reappear the way you're moving, even in the air. Everyone near where you land is pulled in to you.",
			built = true,
		},
		attack = {
			id = "Twister",
			name = "Cyclone",
			blurb = "Loose a whirlwind that crawls forward, holds whoever it catches, then flings them away from you.",
			built = true,
		},
	},
	Bruiser = {
		id = "Bruiser",
		name = "Bruiser",
		blurb = "Heavy and hard to stop. A charge that carries them, and a pound that shakes the floor.",
		price = 500,
		class = "Bruiser",
		mobility = {
			id = "Tackle",
			name = "Charge",
			blurb = "A shoulder charge the way you're moving that shrugs off one hit and carries the first fighter it meets.",
			built = true,
		},
		attack = {
			id = "Quake",
			name = "Quake",
			blurb = "Pound the floor: a shockwave spreads out and throws everyone it passes outward.",
			built = true,
		},
	},
	Inferno = {
		id = "Inferno",
		name = "Inferno",
		blurb = "Fire. Burning fists, a fireball that explodes, and a jet of fire that drives you along.",
		price = 600,
		class = "Inferno",
		mobility = {
			id = "Combust",
			name = "Jet Dash",
			blurb = "Fire from your hands drives you fast the way you're moving, on the floor or through the air. Anyone in the way is shoved aside.",
			built = true,
		},
		attack = {
			id = "Fireball",
			name = "Fireball",
			blurb = "Throw a ball of fire. It explodes on the first thing it meets and throws them away from you.",
			built = true,
		},
	},
	Frost = {
		id = "Frost",
		name = "Frost",
		blurb = "Ice. Freeze them where they stand, then break them out of it.",
		price = 600,
		class = "Frost",
		mobility = {
			id = "FrostDash",
			name = "Frostbite",
			blurb = "A fast skate the way you're moving, even in the air. Everyone you pass is frozen solid; the next hit shatters them.",
			built = true,
		},
		attack = {
			id = "IceWall",
			name = "Glacier",
			blurb = "A stomp. A wall of ice spikes runs forward and throws everyone it reaches on ahead.",
			built = true,
		},
	},
	Trickster = {
		id = "Trickster",
		name = "Trickster",
		blurb = "Slippery. Roll out of trouble, then strike from where they don't expect.",
		price = 750,
		class = "Trickster",
		mobility = {
			id = "FlipTrap",
			name = "Roll",
			blurb = "A low roll the way you're moving (back if you aren't). Three bombs drop where you set off and go off one after another.",
			built = true,
		},
		attack = {
			id = "Feint",
			name = "Mirage",
			blurb = "Leave an afterimage taunting where you stood, appear behind the nearest fighter ahead and backfist them back through it.",
			built = true,
		},
	},
	Beast = {
		id = "Beast",
		name = "Beast",
		blurb = "Claws. Drag yourself in on them, then tear into them.",
		price = 800,
		class = "Beast",
		mobility = {
			id = "BeastLeap",
			name = "Claw Drag",
			blurb = "A low lunge the way you're moving, the claws driving you on. The first fighter you meet is dragged along and thrown.",
			built = true,
		},
		attack = {
			id = "Maul",
			name = "Frenzy",
			blurb = "A lunge of four claw rakes that drag them along. The last one throws them.",
			built = true,
		},
	},
	Dragon = {
		id = "Dragon",
		name = "Dragon",
		blurb = "Wings and breath. Beat across the fight and pour fire on it.",
		price = 1000,
		class = "Dragon",
		mobility = {
			id = "Wingbeat",
			name = "Wingbeat",
			blurb = "One wingbeat drives you low and fast the way you're moving, even in the air. Its gust shoves away anyone behind you.",
			built = true,
		},
		attack = {
			id = "DragonBreath",
			name = "Breath",
			blurb = "Rooted, pour a long cone of fire ahead. It pushes everyone in it back, and the last gout throws them.",
			built = true,
		},
	},
} :: { [string]: Kit }

-- THE ARCHIVE. Every kit from before the rework, kept whole: its entry here, its skills' numbers further
-- down this file (Blink, Cyclone, KitMoves, KitSwings), its handlers in AbilityController, AbilityService,
-- CombatService and SkillCastService, and its effects and models under Client/Fx. None of it is ACTIVE:
-- no kit in Abilities.Kits gives these skills, so no key reaches them and the server refuses them.
-- A player who owned or wore one keeps that on their saved profile (`archived`, Core/AbilityKit.sanitize)
-- and plays the default kit meanwhile.
-- TO RESTORE ONE: move its entry from ARCHIVED_KITS into Abilities.Kits and add its id to Abilities.Order.
-- Its ownership comes back for everyone who had it.
-- REMADE (2026-12-02): Tempest, Inferno, Frost, Beast, Dragon, Bruiser and Trickster are active again under the
-- same kit ids, with NEW skills (Abilities.Kits above). Their old entries stay here as the record of the old
-- designs (and of the old skill ids, which no active kit gives); Base and the weapon classes stay archived.
local ARCHIVED_ORDER = {
	"Base",
	"Tempest",
	"Inferno",
	"Frost",
	"Beast",
	"Dragon",
	"Bruiser",
	"Trickster",
	-- the weapon classes of the combat rework, archived 2026-12-02 (the owner: "we should probably drop the
	-- seperate class ideas like sword arrow axe"): their clips, weapons and M1 effects were taken out the same
	-- day (project history, before "The weapon kits are gone"); what players owned is still kept
	"Samurai",
	"Archer",
	"Greataxe",
}

local ARCHIVED_KITS = {
	Samurai = {
		id = "Samurai",
		name = "Samurai",
		blurb = "Slayer. Quick cuts: a slash that travels, and a blink into a rising cut.",
		price = 0,
		class = "Slayer",
		mobility = {
			id = "BlinkCut",
			name = "Blink Cut",
			blurb = "A short blink, then an upward slash that lifts whoever it catches.",
			built = true,
		},
		attack = {
			id = "Slash",
			name = "Slash",
			blurb = "One slash that travels down your aim and cuts everyone in its lane.",
			built = true,
		},
	},
	Archer = {
		id = "Archer",
		name = "Archer",
		blurb = "Sniper. Short-range shots, one strong arrow, and a vault that rains arrows.",
		price = 0,
		class = "Sniper",
		mobility = {
			id = "ArrowRain",
			name = "Rain",
			blurb = "Vault up and loose a few arrows straight down under you.",
			built = true,
		},
		attack = {
			id = "PowerArrow",
			name = "Pwr Arrow",
			blurb = "Draw fully and fire one strong arrow. It stops at the first thing it meets.",
			built = true,
		},
	},
	Greataxe = {
		id = "Greataxe",
		name = "Greataxe",
		blurb = "Berserker. Slow and heavy: a chop that breaks a guard, and a travelling spin.",
		price = 0,
		class = "Berserker",
		mobility = {
			id = "Spin",
			name = "Spin",
			blurb = "Spin forward with the axe out. Everyone it meets is thrown outward, once.",
			built = true,
		},
		attack = {
			id = "Chop",
			name = "Chop",
			blurb = "A committed overhead chop. A direct hit breaks a block and staggers hard.",
			built = true,
		},
	},
	Base = {
		id = "Base",
		name = "Base",
		blurb = "The starting kit. A quick burst and a heavy launcher.",
		price = 0,
		mobility = {
			id = "Dash",
			name = "Dash",
			blurb = "A short burst the way you're going. Hard to steer.",
			built = true,
		},
		attack = {
			id = "Uppercut",
			name = "Uppercut",
			blurb = "Throws them up and away. Further the faster you ran in.",
			built = true,
		},
	},
	Tempest = {
		id = "Tempest",
		name = "Tempest",
		blurb = "Wind and speed. Get in, spin, get out.",
		price = 300,
		mobility = {
			id = "Blink",
			name = "Blink",
			blurb = "Vanish and reappear a few studs ahead.",
			built = true,
		},
		attack = {
			id = "Cyclone",
			name = "Cyclone",
			blurb = "A spinning hook that hits everyone around you.",
			built = true,
		},
	},
	Inferno = {
		id = "Inferno",
		name = "Inferno",
		blurb = "Fire. Blow yourself into the air, then drop a meteor on them.",
		price = 600,
		mobility = {
			id = "Blastoff",
			name = "Blastoff",
			blurb = "An explosion under you: it throws you up and away, and knocks back everyone close.",
			built = true,
		},
		attack = {
			id = "Meteor",
			name = "Meteor",
			blurb = "A burning rock falls on the spot ahead of you and blows everyone there away.",
			built = true,
		},
	},
	Frost = {
		id = "Frost",
		name = "Frost",
		blurb = "Ice. Freeze them where they stand, then break them out of it.",
		price = 600,
		mobility = {
			id = "Frostbite",
			name = "Frostbite",
			blurb = "A dash that freezes everyone you pass in a block of ice.",
			built = true,
		},
		attack = {
			id = "Glacier",
			name = "Glacier",
			blurb = "A stomp. Solid ice bursts from the floor ahead and throws everyone into the sky.",
			built = true,
		},
	},
	Beast = {
		id = "Beast",
		name = "Beast",
		blurb = "Claws. Leap on the nearest fighter, then tear into them.",
		price = 800,
		mobility = {
			id = "Pounce",
			name = "Pounce",
			blurb = "A leap onto the nearest fighter. Where you land, everyone close is thrown.",
			built = true,
		},
		attack = {
			id = "Frenzy",
			name = "Frenzy",
			blurb = "A rush of four claw hits that drags them along. The last one throws them.",
			built = true,
		},
	},
	Dragon = {
		id = "Dragon",
		name = "Dragon",
		blurb = "Wings and breath. Rise above the fight and blast it from range.",
		price = 1000,
		mobility = {
			id = "Ascend",
			name = "Ascend",
			blurb = "A wingbeat straight up, even in the air.",
			built = true,
		},
		attack = {
			id = "Breath",
			name = "Breath",
			blurb = "A long beam of dragon fire. Pushes back everyone in its line.",
			built = true,
		},
	},
	Bruiser = {
		id = "Bruiser",
		name = "Bruiser",
		blurb = "Heavy and hard to stop.",
		price = 500,
		mobility = {
			id = "Charge",
			name = "Charge",
			blurb = "A shoulder charge that shrugs off one punch.",
			built = true,
		},
		attack = {
			id = "Slam",
			name = "Slam",
			blurb = "Pound the ground and throw everyone close into the air.",
			built = true,
		},
	},
	Trickster = {
		id = "Trickster",
		name = "Trickster",
		blurb = "Slippery. Make them miss, then punish it.",
		price = 750,
		mobility = {
			id = "Flip",
			name = "Flip",
			blurb = "A leap away from whoever is closest.",
			built = true,
		},
		attack = {
			id = "Backfist",
			name = "Backfist",
			blurb = "A fast spinning backfist that hits all round you.",
			built = true,
		},
	},
} :: { [string]: Kit }

-- The archive as a kit book of its own (the old starter, order and kits): what the kit rules' tests run
-- on, and the reference for restoring a kit.
Abilities.Archive = {
	DefaultKit = "Base",
	StarterCoins = Abilities.StarterCoins,
	Order = ARCHIVED_ORDER,
	Kits = ARCHIVED_KITS,
}

-- THE ARCHIVED SKILLS' NUMBERS. The Base kit's are in GameConfig (Movement.Propel*, Uppercut); every other
-- built skill's are here, by skill id.

-- Blink (Tempest, Q): you vanish and reappear `Distance` studs along the way you're moving (the way you
-- face when you're slower than `MoveMinSpeed`), keeping your speed. It stops `WallGap` short of anything
-- solid and goes through other fighters. Rules: Core/Blink.
Abilities.Blink = {
	Distance = 20,
	Cooldown = 4,
	WallGap = 2.5,
	MoveMinSpeed = 4,
}

-- Cyclone (Tempest, R): a spinning hook through the heavy-swing machinery (CombatService, side
-- "Cyclone"). It reaches all the way round (`Degrees` 180 either side) out to `Range`, hits everyone it
-- reaches once, and throws each outward in a low arc: outward speed ArcBase (times the charge), with
-- `Lift` upward. How fast you were going adds nothing. It doesn't root you. `SpinSeconds` is how long
-- the body takes to turn once round (only what's shown).
Abilities.Cyclone = {
	Windup = 0.24,
	Roots = false,
	RootAfter = 0,
	Cooldown = 6,
	Range = 10.5,
	Degrees = 180,
	Lift = 45,
	ArcBase = 125,
	SpinSeconds = 0.42,
}

-- KIT MOVES: the mobility skills (Q) of every kit but Base and Tempest, by skill id. Each runs on the
-- player's own client, as the dash and the blink do; the server checks the kit and the cooldown before
-- showing it to everyone else (AbilityService, KitMoveRequest). Rules: Core/SkillMove.
--   Kind "burst": a run of speed along the floor or through the air. `Speed` studs a second for
--     `Seconds`; `Turn` is the share of normal steering it keeps (0: dead straight, 1: all of it).
--   Kind "leap": thrown up at `Up` studs a second and forward at `Speed`.
--   Aim "keys": the way the keys point (any way, even backward); with no key down, the way you face.
--   Aim "travel": the way you're already going; from a standstill, as "keys".
--   Aim "away": straight away from the nearest fighter within `Range` studs; with nobody in range,
--     backward (the opposite of the way you face).
--   Aim "foe": at the nearest fighter within `Range` studs, landing `Short` studs before them, never
--     faster than `MaxSpeed`; with nobody in range, as "keys". `Hang` is the leap's time in the air as
--     a multiple of its time going up.
Abilities.KitMoves = {
	-- Inferno (reworked 2026-11-15; the first version, a short burst, was "too similar to the base
	-- dash"): an explosion under you. It throws you up and the way the keys point, and at that moment
	-- the server throws everyone within `Blast.Radius` studs (and `Tall` up or down) away from you at
	-- `Push`, with `Lift` upward.
	Blastoff = {
		Kind = "leap",
		Aim = "keys",
		Up = 78,
		Speed = 54,
		Cooldown = 6,
		Blast = { Radius = 10, Tall = 7, Push = 90, Lift = 48 },
	},
	-- Frost (reworked 2026-11-15; the first version was a slide the user found too like the Dash):
	-- a fast dash any way the keys point. Every fighter the server sees within `Radius` studs of you
	-- (and `Tall` studs up or down) while it runs is frozen in a block of ice for `FreezeSeconds`:
	-- they can't move or act, and the next punch or attack skill to land on them shatters it and
	-- throws them `ShatterBonus` times as hard (CombatService, StatusService).
	Frostbite = {
		Kind = "burst",
		Aim = "keys",
		Speed = 112,
		Seconds = 0.42,
		Turn = 0.15,
		Cooldown = 6,
		Freeze = { Radius = 6.5, Tall = 6, FreezeSeconds = 1.1, ShatterBonus = 1.6 },
	},
	-- Beast (reworked 2026-11-15; the first version only moved you, and was "useless"): a leap that
	-- comes down ON the nearest fighter. The server watches for the landing, and when you come down it
	-- throws everyone within `Slam.Radius` studs away at `Push`, with `Lift` upward.
	Pounce = {
		Kind = "leap",
		Aim = "foe",
		Up = 46,
		Speed = 62,
		Range = 52,
		Short = 0,
		MaxSpeed = 125,
		Hang = 1.9,
		Cooldown = 5,
		Slam = { Radius = 8.5, Tall = 6, Push = 80, Lift = 58 },
	},
	-- Dragon: nearly straight up, from the floor or the air. The best way back to the platform.
	Ascend = { Kind = "leap", Aim = "keys", Up = 95, Speed = 26, Cooldown = 7 },
	-- Bruiser: a dash that steers a little, and takes the sting out of one punch while it runs: for
	-- `ArmorSeconds` from its start, the first punch or attack skill that lands on you throws you only
	-- `ArmorShare` as hard (AbilityService, CombatService).
	Charge = {
		Kind = "burst",
		Aim = "travel",
		Speed = 80,
		Seconds = 0.6,
		Turn = 0.35,
		Cooldown = 5,
		ArmorSeconds = 0.75,
		ArmorShare = 0.2,
	},
	-- Trickster: a leap away from the nearest fighter (Aim "away"; with nobody in `Range`, backward).
	Flip = { Kind = "leap", Aim = "away", Up = 56, Speed = 62, Range = 40, Cooldown = 4.5 },
}

-- KIT SWINGS: the attack skills (R) of those kits, by skill id. Each is a heavy swing through the same
-- machinery as the Uppercut and the Cyclone (CombatService, side = the skill id, KitSwingRequest), so
-- the numbers mean what the Cyclone's do: it reaches `Degrees` either side out to `Range` and throws
-- everyone it reaches outward at ArcBase (times the charge and the target's stagger), never more for speed,
-- with `Lift` upward. `Lunge` is a burst forward the thrower gets as the windup starts (Core/SkillMove).
-- `Clip` and `Arm` are the swing animation it borrows and the limb its trail follows.
Abilities.KitSwings = {
	-- A swing with a `Cast` is not a swing at all once it is thrown: the press, the cooldown, the
	-- windup and the animation are the same, but what happens is the cast's (Services/SkillCastService):
	--   Kind "meteor": something falls on the spot `Distance` studs ahead of where you faced at the
	--     press. It lands `Fall` seconds after the windup and throws everyone within `Radius` (and
	--     `Tall` up or down) outward from that spot at ArcBase, with `Lift`.
	--   Kind "frenzy": `Hits` hits, `Every` seconds apart, the first as the windup ends. Each reaches
	--     `Degrees` either side out to `Range` of wherever you are and face by then. All but the last
	--     drag whoever they reach along with you (`DragPush` the way you face, with `DragLift`); the
	--     last reaches all the way round you, out to `LastReach`, and throws them outward at ArcBase
	--     with `Lift`. `Lead` is how long the whole cast takes after the windup, for the recovery that
	--     follows it. DragPush stays BELOW the lunge's speed: at 72 against a 64 lunge (measured in
	--     Play, 2026-11-15) each drag shoved the target further ahead and the throw found it 12 studs
	--     away, out of reach.
	-- Inferno: slow and rooted, and it lands well away from you. The biggest blast in the game.
	Meteor = {
		Windup = 0.45,
		Roots = true,
		RootAfter = 0.35,
		Cooldown = 8,
		Range = 29,
		Degrees = 40,
		Lift = 80,
		ArcBase = 150,
		Clip = "Uppercut",
		Arm = "Right Arm",
		Cast = { Kind = "meteor", Distance = 16, Fall = 0.35, Radius = 13, Tall = 9, Lead = 0.35 },
	},
	-- Frost: a stomp, rooted. Solid ice bursts from the floor across a wide fan ahead and throws
	-- everyone it reaches into the sky; they come down near where they stood.
	Glacier = {
		Windup = 0.42,
		Roots = true,
		RootAfter = 0.25,
		Cooldown = 7,
		Range = 15,
		Degrees = 110,
		Lift = 145,
		ArcBase = 52,
		Clip = "Uppercut",
		Arm = "Right Arm",
	},
	-- Beast: a rush. You run forward clawing four times; whoever you catch is dragged with you and
	-- thrown by the last hit.
	Frenzy = {
		Windup = 0.12,
		Roots = false,
		RootAfter = 0,
		Cooldown = 6,
		Range = 8.5,
		Degrees = 75,
		Lift = 44,
		ArcBase = 115,
		Lunge = { Speed = 64, Seconds = 0.58 },
		Clip = "HookLeft",
		Arm = "Left Arm",
		Cast = {
			Kind = "frenzy",
			Hits = 4,
			Every = 0.14,
			Tall = 6,
			DragPush = 56,
			DragLift = 10,
			LastReach = 12,
			Lead = 0.42,
		},
	},
	-- Dragon: rooted, slow, and it reaches further than anything else in the game, in a narrow line.
	Breath = {
		Windup = 0.45,
		Roots = true,
		RootAfter = 0.3,
		Cooldown = 8,
		Range = 22,
		Degrees = 20,
		Lift = 30,
		ArcBase = 125,
		Clip = "HookRight",
		Arm = "Right Arm",
	},
	-- Bruiser: rooted, all the way round, and it throws high and far. The heaviest thing in the game.
	Slam = {
		Windup = 0.38,
		Roots = true,
		RootAfter = 0.25,
		Cooldown = 7,
		Range = 12,
		Degrees = 180,
		Lift = 80,
		ArcBase = 120,
		Clip = "Uppercut",
		Arm = "Right Arm",
	},
	-- Trickster: all the way round too, but fast and flat, on a short cooldown. `Spin` is how long the
	-- body takes to turn once round (only what's shown).
	Backfist = {
		Windup = 0.18,
		Roots = false,
		RootAfter = 0,
		Cooldown = 4.5,
		Range = 8.5,
		Degrees = 180,
		Lift = 24,
		ArcBase = 140,
		Spin = 0.34,
		Clip = "HookLeft",
		Arm = "Left Arm",
	},
}

-- The recovery those skills owe (Core/Endlag), on top of GameConfig.Endlag: a swing's Hit and Miss
-- seconds, a move's one number.
Abilities.Endlag = {
	MeteorHit = 0.3,
	MeteorMiss = 0.5,
	GlacierHit = 0.35,
	GlacierMiss = 0.7,
	FrenzyHit = 0.25,
	FrenzyMiss = 0.45,
	BreathHit = 0.3,
	BreathMiss = 0.6,
	Blastoff = 0.2,
	Frostbite = 0.1,
	Pounce = 0.15,
	Ascend = 0.2,
	SlamHit = 0.35,
	SlamMiss = 0.75,
	BackfistHit = 0.25,
	BackfistMiss = 0.55,
	Charge = 0.2,
	Flip = 0.15,
}

return Abilities
