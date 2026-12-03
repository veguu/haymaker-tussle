-- For walk.py: body travel per frame in, both soles per frame out, and how far a planted foot slid (it must be 0).
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local FootSteps = require("./foot_steps") :: any
local job = serde.decode("json", fs.readFile(process.args[1]))
local out = {}
local w = FootSteps.new(0, 0, 0)
local slide, worst = 0, 0
for i, f in job.forward do
	local prev = job.forward[i - 1] or f
	local v = (f - prev) * 60
	for _, p in job.punches do
		if p[1] == i - 1 then
			FootSteps.punch(w, 0, -job.forward[math.min(i + 17, #job.forward)])
		end
	end
	local was = { w.right.x, w.right.z, w.left.x, w.left.z }
	local pr, pl = w.right.swing == nil, w.left.swing == nil
	FootSteps.update(w, 1 / 60, 0, -f, 0, -v, 0)
	for k, ft in { w.right, w.left } do
		local planted = (k == 1 and pr or k == 2 and pl) and ft.swing == nil
		if planted then
			local d = math.abs(ft.x - was[k * 2 - 1]) + math.abs(ft.z - was[k * 2])
			slide += d
			worst = math.max(worst, d)
		end
	end
	local function step(ft)
		return if ft.swing then math.sin(math.pi * ft.swing) else 0
	end
	local r, l = w.right, w.left
	table.insert(out, { r.x, r.up, r.z + f, step(r), l.x, l.up, l.z + f, step(l) })
end
fs.writeFile(process.args[2], serde.encode("json", out))
print(string.format("planted feet slid %.3f studs in all, worst frame %.3f", slide, worst))
