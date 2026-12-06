"""Every sound role the game plays, from src/shared/Config/SoundBank.luau and SoundCandidates.luau: its file name, maker, takes, layers, the comment above it,
and how many times the rest of src names the role.   python study/masterclass/tools/game_sounds.py   (from the repo root)  ->  study/masterclass/out/game_roles.json
Reads only. Made 2026-12-06 for the audit of the game's sounds against the owner's marks."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
bank = open(os.path.join(ROOT, "src/shared/Config/SoundBank.luau"), encoding="utf-8").read()
cand = open(os.path.join(ROOT, "src/shared/Config/SoundCandidates.luau"), encoding="utf-8").read()
roles = []


def entry(role, body, where, note=""):
    name = re.search(r'name = "([^"]*)"', body); creator = re.search(r'creator = "([^"]*)"', body); shared = re.search(r"takes = ([A-Z_]+)", body)
    return dict(role=role, where=where, name=name.group(1) if name else "", creator=creator.group(1) if creator else "", ids=re.findall(r"\bid = (\d+)", body), shared=shared.group(1) if shared else "",
                layers=re.findall(r'role = "([^"]+)"', body), looped="looped = true" in body, note=note)


for m in re.finditer(r'((?:\n\t--[^\n]*)*)\n\t\["([^"]+)"\] = \{\n(.*?)\n\t\},', bank, re.S):
    note = " ".join(l.strip().lstrip("-").strip() for l in m.group(1).strip().split("\n")) if m.group(1).strip() else ""
    roles.append(entry(m.group(2), m.group(3), "SoundBank", note))
have = {r["role"] for r in roles}
for m in re.finditer(r'\n\t\["?([a-z0-9_]+)"?\]? = \{\n(.*?)\n\t\},', cand, re.S):
    if m.group(1) in have or "takes" not in m.group(2): continue
    first = re.search(r"\{\n\t\t\t(.*?)\n\t\t\},", m.group(2), re.S); r = entry(m.group(1), first.group(1) if first else m.group(2), "SoundCandidates (option A)")
    r["options"] = len(re.findall(r"label = ", m.group(2))); roles.append(r)
src = {}
for root, _, files in os.walk(os.path.join(ROOT, "src")):
    for f in files:
        if f.endswith(".luau") and f not in ("SoundBank.luau", "SoundCandidates.luau"): src[os.path.relpath(os.path.join(root, f), ROOT).replace("\\", "/")] = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
for r in roles:
    r["used_in"] = sorted({os.path.basename(p)[:-5] for p, t in src.items() if ('"%s"' % r["role"]) in t}); r["uses"] = sum(t.count('"%s"' % r["role"]) for t in src.values())
json.dump(roles, open(os.path.join(ROOT, "study/masterclass/out/game_roles.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if __name__ == "__main__":
    print(len(roles), "roles;", sum(r["uses"] == 0 for r in roles), "never named elsewhere in src")
    for r in roles:
        print("%-24s %-3s %2d uses | %-46s | %-18s | %s%s" % (r["role"][:24], "cand" if r["where"] != "SoundBank" else "", r["uses"], r["name"][:46], r["creator"][:18], r["shared"] or "%d takes" % len(r["ids"]), " | layers " + ",".join(r["layers"]) if r["layers"] else ""))
