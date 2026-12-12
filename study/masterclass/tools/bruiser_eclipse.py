"""Keys one Bruiser move into Eclipse Animator and bakes it (Studio open on "Bruiser moves in Eclipse.rbxl", Eclipse's MCP plugin loaded).
  python study/masterclass/tools/bruiser_eclipse.py <move>      (from the repo root, Blender's python)
Reads study/masterclass/out/bruiser/<move>_keys.luau (tools/bruiser_keys.py), makes a fresh R6 rig and Eclipse project, keys every
part through E.key (tools/eclipse_keys.luau: one continuous curve through the keys), foot-locks both feet on the Bruiser's stance
spots with E.legs (the feet never slide; the back foot pivots with the hips), bakes in Eclipse and writes the bake to
study/masterclass/out/bruiser/<move>_bake.json (r6 clip format) for gold/anim/bruiser_moves.py."""
import json, os, sys, time
sys.path[:0] = ["gold/anim", "gold/tools", "study/masterclass/tools", "tools"]
import sync_guard  # noqa: E402
import unspin  # noqa: E402

PLACE = "Bruiser moves in Eclipse.rbxl"
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
OUT = "study/masterclass/out/bruiser/"
# the stance's feet (gold/anim/stance_bruiser.json, measured by bruiser_keys.py): x, z under the root, and the way the toes point
FEET = dict(R=(1.10, 0.60, -12), L=(-1.00, -0.70, -12))


def run(code):
    got = ""
    for _ in range(15):
        studio = None
        try:
            studio = sync_guard.Studio()
            place = next(s for s in json.loads(studio.tool("list_roblox_studios", {}))["studios"] if s.get("file", "").endswith(PLACE))
            got = studio.tool("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": place["id"]})
            if "not reachable" not in got:
                return got
        except (sync_guard.CannotCheck, StopIteration) as e:
            got = str(e)
        finally:
            if studio:
                studio.close()
        time.sleep(4)
    return got


BODY = """
local H = game:GetService("HttpService") local b = game:GetService("CoreGui").EclipseAnimatorMCP
local function J(c, a) local r = b:Invoke(c, a or {}) if type(r) == "string" then r = H:JSONDecode(r) end if not r.ok then error(c .. ": " .. tostring(r.error)) end return r.result end
local name = "%(move)sRig" .. os.time() -- a new name each build: a rig recreated under the same name keeps stale track ids (Field Notes, Eclipse bridge)
local rig = game:GetService("Players"):CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
rig.Name = name rig.Parent = workspace rig.HumanoidRootPart.Anchored = true rig:PivotTo(CFrame.new(1500, 53, 500))
J("animation.new_project", {name = "%(move)s Eclipse", replaceUnsaved = true}) J("animation.add_rig", {path = {name}})
J("animation.timeline_settings", {fps = 60, endFrame = %(end)d, recording = false})
local KEYS = (function() %(keys)s end)()
local E = shared.E local readable = E.T E.T = function(_, _, v) return v end
for _, part in {"Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"} do
	local ks = {} for _, k in KEYS[part] do table.insert(ks, {k[1], CFrame.new(table.unpack(k[2])), (KEYS.SPEED or {})[k[1]]}) end
	E.key(name, part, ks) task.wait()
end
E.T = readable
local fr = {} for f = 0, %(end)d, 2 do table.insert(fr, f) end
E.legs(name, {{0, %(end)d, %(rx)f, %(rz)f, %(rh)f}}, {{0, %(end)d, %(lx)f, %(lz)f, %(lh)f}}, fr)
J("export.bake_animation", {rig = name}) J("animation.save_local")
local S = rig.AnimSaves:GetChildren() local seq = S[#S] local out = {}
for _, k in seq:GetKeyframes() do local row = {} for _, p in k:GetDescendants() do if p:IsA("Pose") and p.Name ~= "HumanoidRootPart" then
	local c = {p.CFrame:GetComponents()} for i, v in c do c[i] = math.round(v * 1e4) / 1e4 end row[p.Name] = c end end
	out[tostring(math.round(k.Time * 60))] = row end
return "BAKE" .. H:JSONEncode(out)
"""


if __name__ == "__main__":
    move = sys.argv[1]
    keys = open(OUT + move + "_keys.luau", encoding="utf-8").read()
    import re  # noqa: E401
    end = max(int(m) for m in re.findall(r"\{(\d+),\{", keys))
    setup = open("study/masterclass/tools/eclipse_keys.luau", encoding="utf-8").read().rstrip().removesuffix("return E")
    ready = run(setup + '\nreturn "E ready"')
    if "E ready" not in ready:
        sys.exit("Eclipse helpers did not load: " + ready[:1500])
    code = BODY % dict(move=move, end=end, keys=keys, rx=FEET["R"][0], rz=FEET["R"][1], rh=FEET["R"][2], lx=FEET["L"][0], lz=FEET["L"][1], lh=FEET["L"][2])
    got = ""
    for _attempt in range(3):  # a long call is dropped, so the keying runs in the background in Studio and its bake is collected
        if "--collect" not in sys.argv:  # --collect: only fetch the bake already made in Studio
            run('_G.BRZBAKE = nil task.spawn(function() local ok, r = pcall(function() ' + code + ' end) _G.BRZBAKE = if ok then r else "ERR " .. tostring(r) end) return "started"')
        for _ in range(120):
            time.sleep(2)
            got = run('return if _G.BRZBAKE then _G.BRZBAKE:sub(1, 12) else "wait"')
            if got.strip() and "wait" not in got[:12]:  # an empty reply is a busy Studio, not an answer
                break
        if "BAKE" in got:  # a whole bake is too long for one reply: collect it in pieces
            size = int("".join(c for c in run("return #_G.BRZBAKE") if c.isdigit()))
            piece = lambda r: r[r.index("<<") + 2:r.rindex(">>")]  # between markers: stripping quotes cut real ones at the joins
            got = "".join(piece(run('return "<<" .. _G.BRZBAKE:sub(%d, %d) .. ">>"' % (a + 1, a + 15000))) for a in range(0, size, 15000))
        if "BAKE" in got:
            break
    if "BAKE" not in got:
        sys.exit(move + ": " + got[:800])
    got = got[got.index("BAKE") + 4:].strip().strip('"').replace('\\"', '"')
    rows = json.JSONDecoder().raw_decode(got)[0]
    frames = unspin.clean([[v for p in PARTS for v in rows[str(f)][p]] for f in range(end + 1)])
    clip = {"id": move, "name": move, "loop": False,
            "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
    json.dump([clip], open(OUT + move + "_bake.json", "w"))
    print(move, "baked:", len(frames), "frames ->", OUT + move + "_bake.json")
