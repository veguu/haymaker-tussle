--!strict
-- KillMark - the rules of your own knockout note (design/kill_mark_plan.md, the owner's answers 2026-12-11).
--
-- When YOU are credited with a knockout, you alone hear a note in your class's instrument, one step higher for
-- every knockout you have this round, capped at a fuller fifth ("sorta like how valorant has a pentakill sound but
-- nothing higher"). Several of your knockouts in one settled batch play once, at the step you ended on. The count
-- restarts every round. A class with no voice of its own (archived, unknown, none) speaks as Brawler.
--
-- Pure: no Roblox instances. RingOutSoundController feeds it the RingOut remote's round, batch and knocker id.

local KillMark = {}

KillMark.MAX_STEP = 5

-- The classes that have their own instrument (the plan's question 1, "sure"). Brawler is the fallback.
KillMark.VOICES = {
	Brawler = true, -- boxing ring bell
	Inferno = true, -- brass stab
	Frost = true, -- glass chime
	Tempest = true, -- breathy flute
	Trickster = true, -- toy glockenspiel
	Beast = true, -- kalimba
	Bruiser = true, -- tuned anvil
	Dragon = true, -- temple bell
}

export type State = {
	round: number?,
	count: number,
	batch: number?,
}

function KillMark.new(): State
	return { round = nil, count = 0, batch = nil }
end

-- A RingOut arrived. Counts it if the knocker is me (players have a user id; 0 means a bot or nobody) and says
-- whether this is the first of my credits in its batch, so the caller plays one note per batch. A new round
-- number restarts the count.
function KillMark.credit(
	state: State,
	round: number?,
	batch: number?,
	knockerId: number?,
	myId: number
): boolean
	if myId == 0 or knockerId ~= myId then
		return false
	end
	if round ~= state.round then
		state.round = round
		state.count = 0
		state.batch = nil
	end
	state.count += 1
	if batch ~= nil and batch == state.batch then
		return false
	end
	state.batch = batch
	return true
end

-- The step the note plays at: 1 for the first knockout of the round, up to MAX_STEP and no higher.
function KillMark.step(state: State): number
	return math.clamp(state.count, 1, KillMark.MAX_STEP)
end

-- Which instrument speaks for a class.
function KillMark.voice(class: string?): string
	if class and KillMark.VOICES[class] then
		return class
	end
	return "Brawler"
end

-- The SoundBank role of a class's note at a step.
function KillMark.role(class: string?, step: number): string
	return `kill_{KillMark.voice(class)}_{math.clamp(step, 1, KillMark.MAX_STEP)}`
end

return KillMark
