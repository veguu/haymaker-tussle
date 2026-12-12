-- Flashover re-stage: keys a body file from tools/flashover_keys.py into Eclipse (Edit mode, an Eclipse project open, after
-- tools/eclipse_keys.luau has filled shared.E). Paste the keys file's table in place of KEYS and set RIG.
--   KEYS = { ["Torso"] = { {frame, {x,y,z, r00..r22}}, ... }, ... }   each value is already the joint's own transform (RestDelta)
-- The speeds through the keys are E.key's own (one continuous curve, speed dying only where the motion turns back): this only
-- hands it ready transforms instead of readable joint turns. Returns how many keys went onto each part.
local RIG = "Attacker"
local KEYS = nil :: any -- paste here

local E = shared.E
local readable = E.T
E.T = function(_, _, value)
	return value
end
local done = {}
local ok, problem = pcall(function()
	for _, part in { "Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" } do
		local keys = {}
		for _, key in KEYS[part] do
			table.insert(keys, { key[1], CFrame.new(table.unpack(key[2])) })
		end
		E.key(RIG, part, keys)
		table.insert(done, part .. " " .. #keys)
		task.wait()
	end
end)
E.T = readable
return ok and table.concat(done, ", ") or ("FAILED after " .. table.concat(done, ", ") .. ": " .. tostring(problem))
