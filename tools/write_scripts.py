"""Write single scripts from this PC into the shared Studio place, through Studio's own MCP server.

    python tools/write_scripts.py . src/a.luau src/b.luau ...

Run tools/sync_guard.py with the same files first: this script does not ask whether the place holds newer work.
Each script's text is checked afterwards by length and checksum against the file.
"""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "tools"))
import sync_guard as g  # noqa: E402

files = sys.argv[2:]
roots = g.mapped_roots(root)

WRITE = """
local SES = game:GetService("ScriptEditorService")
local parts = string.split(PATH, ".")
local inst = game:GetService(parts[1])
for i = 2, #parts do
	inst = inst and inst:FindFirstChild(parts[i])
end
if not inst or not inst:IsA("LuaSourceContainer") then
	return "MISSING " .. PATH
end
local ok, err = pcall(function()
	SES:UpdateSourceAsync(inst, function()
		return TEXT
	end)
end)
if not ok then
	inst.Source = TEXT
end
local s = string.gsub(inst.Source, "\\r\\n", "\\n")
if string.sub(s, -1) == "\\n" then s = string.sub(s, 1, -2) end
local h = 0
for i = 1, #s do h = (h * 31 + string.byte(s, i)) % 2147483647 end
return "WROTE " .. PATH .. " " .. #s .. ":" .. h .. (if ok then "" else " (by Source: " .. tostring(err) .. ")")
"""



def studio_place(x: dict):
    """A Studio window's place id: its placeId field, or (the MCP's list since 2026-12) the "(placeId: N)" in its name."""
    if x.get("placeId") is not None:
        return x["placeId"]
    import re as _re
    m = _re.search(r"placeId: (\d+)", x.get("name") or "")
    return int(m.group(1)) if m else None

def long_string(text: str) -> str:
    level = 1
    while ("]" + "=" * level + "]") in text:
        level += 1
    eq = "=" * level
    return "[" + eq + "[\n" + text + "]" + eq + "]"


s = g.Studio()
try:
    ids = json.loads((root / g.PROJECT_FILE).read_text(encoding="utf8")).get("servePlaceIds") or []
    studios = json.loads(s.tool("list_roblox_studios", {})).get("studios", [])
    right = [x for x in studios if studio_place(x) in ids]
    if len(right) != 1:
        raise SystemExit(f"need exactly one Studio window on place {ids}; found {len(right)}")
    if right[0].get("mode", "Edit") != "Edit":
        raise SystemExit("a play test is running in that Studio: stop it first")
    bad = 0
    for rel in files:
        sp = g.studio_path(rel, roots)
        if not sp:
            raise SystemExit(f"{rel} is not under a mapped src/ folder")
        raw = (root / rel).read_bytes()
        text = g.norm(raw).decode("utf8")
        code = "local PATH = " + json.dumps(sp) + "\nlocal TEXT = " + long_string(text) + "\n" + WRITE
        out = s.tool("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": right[0]["id"]})
        want = g.mark(raw)
        good = ("WROTE " + sp + " " + want) in out
        bad += 0 if good else 1
        print(("ok   " if good else "FAIL ") + rel + "  want " + want + "  got: " + out.strip()[:200])
finally:
    s.close()
sys.exit(1 if bad else 0)
