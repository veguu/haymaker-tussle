--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The Trickster's bombs (design/kits/plans_v2/trickster_bombs_plan_v1.md): when they go off, where they fall, and that
-- the fuse is the timer. Read with the game's own numbers, so a change to them is checked here too.
local BombDrop = require("../src/shared/Core/BombDrop")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local trap: any = (CombatConfig.Specials :: any).FlipTrap
local G = 196.2

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) <= (eps or 1e-6)
end

return {
	["the bombs go off at the owner's spacing, the first where the firecrackers did"] = function()
		assert(near(BombDrop.bangAt(trap, 1), 0.5))
		assert(near(BombDrop.bangAt(trap, 2), 0.65))
		assert(near(BombDrop.bangAt(trap, 3), 0.8))
	end,
	["a bomb falls, bounces once and then sits on the floor"] = function()
		local drop, bounce = 1.2, 0.3
		assert(near(BombDrop.height(drop, bounce, G, 0), drop))
		local landed = math.sqrt(2 * drop / G)
		assert(near(BombDrop.height(drop, bounce, G, landed), 0, 1e-4))
		local up = math.sqrt(2 * G * bounce)
		local top = BombDrop.height(drop, bounce, G, landed + up / G)
		assert(near(top, bounce, 1e-4), `bounce top {top}`)
		assert(BombDrop.height(drop, bounce, G, landed + 2 * up / G + 0.01) == 0)
		assert(BombDrop.height(drop, bounce, G, 5) == 0)
		for step = 0, 100 do
			assert(BombDrop.height(drop, bounce, G, step / 100) >= 0)
		end
	end,
	["standing, the bombs are still on the floor long before the first one goes off"] = function()
		local fromY, floorY = 3, 0
		local sitting = 0
		for step = 0, 200 do
			local t = step / 200
			if BombDrop.bottomY(trap, fromY, floorY, G, t) > 1e-6 then
				sitting = t
			end
		end
		assert(sitting < 0.35, `still moving at {sitting}`)
		assert(sitting < BombDrop.bangAt(trap, 1))
	end,
	["standing, every blast's middle is a root's height over the floor"] = function()
		for index = 1, trap.Pops do
			assert(near(BombDrop.blastY(trap, index, 13, 10, G), 10 + trap.Bombs.CentreUp))
		end
	end,
	["in the air the bombs fall to the floor below and go off there"] = function()
		local fromY, floorY = 9, 0 -- the root 9 studs over the floor: the hand about 7 up
		assert(near(BombDrop.blastY(trap, 1, fromY, floorY, G), trap.Bombs.CentreUp))
	end,
	["over the void they keep falling"] = function()
		local fromY = 50
		local first = BombDrop.blastY(trap, 1, fromY, nil, G)
		local last = BombDrop.blastY(trap, trap.Pops, fromY, nil, G)
		assert(first < fromY - 10, `first {first}`)
		assert(last < first)
	end,
	["each fuse burns down exactly at its bang, the shortest first"] = function()
		local laid = {}
		for index = 1, trap.Pops do
			laid[index] = BombDrop.fuseLeft(trap, index, trap.Bombs.Release)
			assert(near(BombDrop.fuseLeft(trap, index, BombDrop.bangAt(trap, index)), 0))
			assert(BombDrop.fuseLeft(trap, index, 2) == 0)
			if index > 1 then
				assert(laid[index] > laid[index - 1])
			end
		end
		-- long enough to see, short enough to look like a fuse: about 0.4 to 0.6 stud
		assert(laid[1] > 0.3 and laid[trap.Pops] < 1.1, `fuses {laid[1]} to {laid[trap.Pops]}`)
		-- before the bomb leaves the hand its fuse is at its laid length
		assert(near(BombDrop.fuseLeft(trap, 1, 0), laid[1]))
	end,
	["the bombs sit in a row across the roll and never touch"] = function()
		local sum = 0
		for index = 1, trap.Pops do
			sum += BombDrop.across(trap, index)
			if index > 1 then
				local gap = BombDrop.across(trap, index) - BombDrop.across(trap, index - 1)
				assert(gap > trap.Bombs.Size, `gap {gap}`)
			end
		end
		assert(near(sum, 0))
	end,
	["the bombs leave the hand in the startup, before the roll sets off"] = function()
		assert(trap.Bombs.Release > 0 and trap.Bombs.Release < trap.Startup)
	end,
}
