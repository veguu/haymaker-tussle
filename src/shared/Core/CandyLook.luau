--!strict
-- CandyLook - the rules of the game UI's "chunky simulator" look (design/ui-style-plan.md, agreed by the owner
-- 2026-12-11: "Yes, all four"), as pure Luau so they are tested and every screen gets the same answer.
--
-- What it decides, and nothing else:
--   * the colours of a candy slab (lit face top, face bottom, lip) for each JOB and STATE;
--   * how thick the ink outline round a word is, for its size (thick enough to read on any colour, thin enough
--     that the holes in a, e and o stay open: vault 56 Field Notes/UIStroke on Text - Glyph Counters);
--   * how far a pressed slab sinks and how much a pointed one grows.
--
-- Colours are hex strings ("#RRGGBB") so this file needs no Roblox types; Ui/Candy turns them into Color3.
-- The jobs (one meaning each, the owner's 2026-12-11 answers):
--   go     green  the ONE action that does the thing (wear, buy), and "on"
--   no     red    close, cancel, the server said no
--   menu   blue   opening a menu: the strip buttons, a panel's header
--   money  gold   money and prizes only (a price, the coin)
--   plain  slate  everything else
--   fact   purple a fact about the round (HUD area 1: the clock, the count, the last ones, the lobby sign)
--   train  teal   the training area (HUD area 1's TRAINING AREA sign)
--   (fact and train were added for HUD area 1, design/hud-area1-plan.md section 5.1; the menus never use them)
-- Kit colours: the owner, 2026-12-11, "Use kit colours" (replacing the 12-06/07 "Drop kit colours" picks). A kit
-- card is a slab TINTED from its kit's colour (Tokens class.*) with `tinted`; a job colour still means its job.
-- Panels: each panel has its own strong colour (PANELS), as each Pet Simulator 99 panel does (Inventory purple,
-- Rank Rewards sky blue, Golden Pets yellow): its block of colour and its title use it.

local CandyLook = {}

export type Job = "go" | "no" | "menu" | "money" | "plain" | "fact" | "train"
export type State = "rest" | "pointed" | "pressed" | "locked"

-- Each job's three tones: the face's lit top, the face's base (its bottom), and the lip under it.
CandyLook.Jobs = {
	go = { lit = "#6BEA9E", base = "#2EC27E", lip = "#1E8A57" },
	no = { lit = "#FF8A8F", base = "#F0525A", lip = "#B5333B" },
	menu = { lit = "#7DB5FF", base = "#3D7FE6", lip = "#2456A8" },
	money = { lit = "#FFE27A", base = "#FFC21F", lip = "#C9860E" },
	plain = { lit = "#E3E9F4", base = "#B9C4D8", lip = "#7E8AA3" },
	fact = { lit = "#C77BEA", base = "#A63CD6", lip = "#74239A" },
	train = { lit = "#6FE8DD", base = "#1FCFC0", lip = "#14968B" },
} :: { [string]: { lit: string, base: string, lip: string } }

-- A locked slab: flat stone, no gradient, its lip still showing (it is a button, just not now).
CandyLook.Locked = { lit = "#C3C8D3", base = "#C3C8D3", lip = "#8E95A6" }

CandyLook.Ink = "#151826" -- every outline, round panels, slabs and words (Tokens line.500)
CandyLook.Body = "#F6F8FC" -- a panel's body: the light tray of the references (Pet Simulator 99)
CandyLook.BodyBand = "#E6ECF6" -- the faint diagonal bands across it
CandyLook.BodyText = "#2A3150" -- reading text on the light body
CandyLook.QuietText = "#6B7590" -- hints and quiet words on the light body
CandyLook.Word = "#FFFFFF" -- display words on a slab or a header, always with the ink outline

CandyLook.Lip = 5 -- units of lip showing under a resting face
CandyLook.Sink = 4 -- units a pressed face sinks into its lip
CandyLook.Grow = 1.06 -- a pointed slab's scale
CandyLook.Outline = 3 -- units of ink round a slab
CandyLook.PanelOutline = 4 -- units of ink round a panel
CandyLook.Corner = 14 -- a slab's corner radius in units
CandyLook.PanelCorner = 18

--- The three tones of a slab doing `job` in `state`. A pointed face is one step lighter (its base moves toward
--- its lit top); a pressed one is drawn as resting (the sink is the press); a locked one is flat stone.
function CandyLook.tones(job: string, state: string): { lit: string, base: string, lip: string }
	local tones = CandyLook.Jobs[job]
	assert(tones, `CandyLook: no job "{job}"`)
	if state == "locked" then
		return CandyLook.Locked
	elseif state == "pointed" then
		return {
			lit = tones.lit,
			base = CandyLook.mix(tones.base, tones.lit, 0.45),
			lip = tones.lip,
		}
	end
	return tones
end

-- Each panel's own colour (three tones like a job). Kits grape, settings sky.
CandyLook.Panels = {
	kits = { lit = "#C48CFF", base = "#9B4DFF", lip = "#6A2BC2" },
	settings = { lit = "#7FD4FF", base = "#2FA8F0", lip = "#1A72B0" },
	quests = { lit = "#7BE8A8", base = "#34C77B", lip = "#1F8A52" },
	codes = { lit = "#FF9FD0", base = "#F2559F", lip = "#B0306E" },
	shop = { lit = "#FF8E7A", base = "#F0523A", lip = "#B03322" },
} :: { [string]: { lit: string, base: string, lip: string } }

--- The three tones of a slab tinted from one colour `base` ("#RRGGBB", e.g. a kit's), in `state`: the lit top is
--- the colour 40% toward white, the lip 40% toward the ink; pointed lightens the base like a job slab; locked is
--- the same flat stone as any locked slab.
function CandyLook.tinted(base: string, state: string): { lit: string, base: string, lip: string }
	if state == "locked" then
		return CandyLook.Locked
	end
	local lit = CandyLook.mix(base, "#FFFFFF", 0.4)
	local lip = CandyLook.mix(base, CandyLook.Ink, 0.4)
	if state == "pointed" then
		return { lit = lit, base = CandyLook.mix(base, lit, 0.45), lip = lip }
	end
	return { lit = lit, base = base, lip = lip }
end

--- `a` moved `t` (0..1) of the way toward `b`, both "#RRGGBB".
function CandyLook.mix(a: string, b: string, t: number): string
	local function channel(hex: string, i: number): number
		return tonumber(string.sub(hex, i, i + 1), 16) :: number
	end
	local out = "#"
	for _, i in { 2, 4, 6 } do
		local v = math.floor(channel(a, i) + (channel(b, i) - channel(a, i)) * t + 0.5)
		out ..= string.format("%02X", math.clamp(v, 0, 255))
	end
	return out
end

--- The ink outline round a word of `size` units: a ninth of the size, at least 1.5, in half-unit steps. A ninth
--- keeps the counters of a heavy rounded face open at 13 to 40 units; thicker fills them in on phones.
function CandyLook.stroke(size: number): number
	return math.max(1.5, math.floor(size / 9 * 2 + 0.5) / 2)
end

--- How far down a slab's face sits from the slab's top, in units: none at rest, `Sink` when pressed.
function CandyLook.faceDrop(state: string): number
	return if state == "pressed" then CandyLook.Sink else 0
end

return CandyLook
