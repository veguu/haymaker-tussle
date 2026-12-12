"""Run this BEFORE any sync into the shared Studio place. It stops an old copy of the code from wiping out newer code.

    python tools/sync_guard.py                          # may I sync everything? (a Rojo sync)
    python tools/sync_guard.py --serve                  # the same, then starts `rojo serve` if the answer is yes
    python tools/sync_guard.py src/shared/MapLife.luau  # may I write only these files?
    python tools/sync_guard.py --allow src/shared/X.luau   # yes, replace that one; only after asking whoever wrote it

Why: the place lost committed and pushed code four times up to 2026-12-03, each time because a branch from before that code
was synced. It asks two things and changes nothing in the files or in Studio (it fetches from GitHub and keeps a small
note in .git/):
  1. Does this copy hold everything in origin/main? If not: pull first.
  0. (Whole syncs only.) Does every curve in the synced model files run from time 0 to 1? (lune/curve_check.luau)
  2. Does the place hold code this copy does not know? Each script that differs is looked up in every commit of every
     branch. An older version of your own file is fine to replace. A version from a branch you do not have, or text that
     no commit has (someone's unfinished work), stops the sync and is listed.

Exit code: 0 = go ahead, 1 = STOP, 2 = the check could not be done (never read that as "go ahead").
It cannot stop someone who does not run it, and it knows nothing about maps, models or other things made in Studio.
Needs Python 3.10+, git, and Studio open on the place with its MCP server on (Assistant > ... > Settings > MCP Servers).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_FILE = "default.project.json"
SUFFIXES = (".server.luau", ".client.luau", ".luau", ".server.lua", ".client.lua", ".lua")


class CannotCheck(Exception):
    pass


# ---------------------------------------------------------------- git and files



def studio_place(x: dict):
    """A Studio window's place id: its placeId field, or (the MCP's list since 2026-12) the "(placeId: N)" in its name."""
    if x.get("placeId") is not None:
        return x["placeId"]
    import re as _re
    m = _re.search(r"placeId: (\d+)", x.get("name") or "")
    return int(m.group(1)) if m else None

def git(root: Path, *args: str, stdin: bytes | None = None, ok=(0,)) -> subprocess.CompletedProcess:
    try:
        p = subprocess.run(["git", *args], cwd=root, input=stdin, capture_output=True, timeout=120,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.TimeoutExpired) as e:
        raise CannotCheck(f"git {args[0]} did not answer: {e}")
    if p.returncode not in ok:
        raise CannotCheck(f"git {args[0]} failed: {p.stderr.decode('utf8', 'replace').strip()[-300:]}")
    return p


def norm(b: bytes) -> bytes:
    """Studio keeps LF and no last newline: compare texts without those two differences."""
    b = b.replace(b"\r\n", b"\n")
    return b[:-1] if b.endswith(b"\n") else b


def mark(b: bytes) -> str:
    """Length and checksum of a script's text. The Luau below computes the same."""
    b = norm(b)
    h = 0
    for ch in b:
        h = (h * 31 + ch) % 2147483647
    return f"{len(b)}:{h}"


def mapped_roots(root: Path) -> dict[str, list[str]]:
    """The folders Rojo maps into Studio: {"src/shared": ["ReplicatedStorage", "Shared"], ...}. Packages are left out."""
    found: dict[str, list[str]] = {}

    def walk(node: dict, path: list[str]) -> None:
        where = node.get("$path")
        if isinstance(where, str) and where.replace("\\", "/").startswith("src/"):
            found[where.replace("\\", "/").rstrip("/")] = path
        for name, child in node.items():
            if not name.startswith("$") and isinstance(child, dict):
                walk(child, path + [name])

    walk(json.loads((root / PROJECT_FILE).read_text(encoding="utf8"))["tree"], [])
    if not found:
        raise CannotCheck(f"{PROJECT_FILE} maps no src/ folder")
    return found


def studio_path(rel: str, roots: dict[str, list[str]]) -> str | None:
    for folder, base in roots.items():
        if rel.startswith(folder + "/"):
            parts = rel[len(folder) + 1:].split("/")
            for s in SUFFIXES:
                if parts[-1].endswith(s):
                    stem = parts[-1][: -len(s)]
                    return ".".join(base + parts[:-1] + ([] if stem == "init" else [stem]))
    return None


def local_scripts(root: Path, roots: dict[str, list[str]]) -> dict[str, str]:
    """{path in Studio: file}, for the files as they are on this PC now (committed or not)."""
    out: dict[str, str] = {}
    for folder in roots:
        for f in sorted((root / folder).rglob("*")):
            if f.is_file():
                rel = f.relative_to(root).as_posix()
                sp = studio_path(rel, roots)
                if sp:
                    out[sp] = rel
    if not out:
        raise CannotCheck("no scripts found in src/")
    return out


def behind_main(root: Path, main: str) -> list[str]:
    """The commits of main this copy does not have."""
    if git(root, "merge-base", "--is-ancestor", main, "HEAD", ok=(0, 1)).returncode == 0:
        return []
    return git(root, "log", "--format=%h %an %cs %s", f"HEAD..{main}").stdout.decode("utf8", "replace").splitlines()


def versions(root: Path, rel: str) -> list[tuple[str, str]]:
    """Every committed version of a file on every branch: (commit, mark of its text), newest first."""
    commits = git(root, "log", "--all", "--full-history", "-m", "--format=%H", "--", rel).stdout.decode().split()
    commits = list(dict.fromkeys(commits))
    if not commits:
        return []
    data = git(root, "cat-file", "--batch", stdin="".join(f"{c}:{rel}\n" for c in commits).encode()).stdout
    out, i, seen = [], 0, {}
    for c in commits:
        end = data.index(b"\n", i)
        head = data[i:end].decode("utf8", "replace")
        i = end + 1
        if head.endswith(" missing"):  # the commit that deleted it
            continue
        blob, _, size = head.split(" ")[:3]
        body = data[i: i + int(size)]
        i += int(size) + 1
        if blob not in seen:
            seen[blob] = mark(body)
        out.append((c, seen[blob]))
    return out


def judge(root: Path, place: dict[str, str], mine: dict[str, str], roots: dict[str, list[str]], ours: set[str],
          only: set[str] | None, allow: set[str]) -> tuple[list[str], dict[str, int]]:
    """Compare the place with this copy. `ours` = marks of texts this PC synced before. Returns (reasons to stop, counts)."""
    stop: list[str] = []
    n = {"same": 0, "new to the place": 0, "safe to replace": 0, "allowed by hand": 0}
    known: dict[str, set[str]] = {}

    def have(commit: str) -> bool:  # is this commit part of the copy on this PC?
        if "have" not in known:
            known["have"] = set(git(root, "rev-list", "HEAD").stdout.decode().split())
        return commit in known["have"]

    def who(commit: str) -> str:
        return git(root, "log", "-1", "--format=%h by %an, %cs", commit).stdout.decode("utf8", "replace").strip()

    def look(rel: str, text: str, name: str, lost: str) -> None:
        if rel in allow:
            n["allowed by hand"] += 1
            return
        hits = [c for c, m in versions(root, rel) if m == text]
        if any(have(c) for c in hits) or f"{rel} {text}" in ours:
            n["safe to replace"] += 1
        elif hits:
            stop.append(f"{rel}: the place holds {who(hits[0])}, which this copy does not have. {lost}")
        else:
            stop.append(f"{rel}: the place holds text that is in no commit: someone's unfinished work. {lost}")

    for name, rel in mine.items():
        if only is not None and rel not in only:
            continue
        text = place.get(name)
        if text is None:
            n["new to the place"] += 1
        elif text == mark((root / rel).read_bytes()):
            n["same"] += 1
        else:
            look(rel, text, name, "A sync would overwrite it.")
    if only is None:  # a full Rojo sync also DELETES mapped scripts that have no file here
        past = git(root, "log", "--all", "--format=", "--name-only", "--", *roots).stdout.decode("utf8", "replace").split("\n")
        gone = {}
        for rel in dict.fromkeys(past):
            sp = studio_path(rel, roots) if rel else None
            if sp and sp not in mine:
                gone.setdefault(sp, []).append(rel)
        for name, text in place.items():
            if name in mine:
                continue
            files = gone.get(name)
            if not files:
                if name in allow:
                    n["allowed by hand"] += 1
                else:
                    stop.append(f"{name}: a script that is only in the place, in no commit and no file here. A sync would delete it.")
                continue
            rel = next((f for f in files if any(m == text for _, m in versions(root, f))), files[0])
            look(rel, text, name, "A sync would delete it.")
    return stop, n


# ---------------------------------------------------------------- Studio (reads only)

READ = """
local out, n = {}, 0
local function one(d)
	local s = string.gsub(d.Source, "\\r\\n", "\\n")
	if string.sub(s, -1) == "\\n" then s = string.sub(s, 1, -2) end
	local h = 0
	for i = 1, #s do h = (h * 31 + string.byte(s, i)) % 2147483647 end
	table.insert(out, d:GetFullName() .. "|" .. #s .. ":" .. h)
	n += 1
	if n % 6 == 0 then task.wait() end
end
for _, path in ROOTS do
	local r = game:GetService(path[1])
	for i = 2, #path do r = r and r:FindFirstChild(path[i]) end
	if r then
		if r:IsA("LuaSourceContainer") then one(r) end
		for _, d in r:GetDescendants() do if d:IsA("LuaSourceContainer") then one(d) end end
	end
end
return "GUARD " .. n .. "\\n" .. table.concat(out, "\\n") .. "\\nGUARD END"
"""


class Studio:
    """Talks to Studio's own MCP server directly, so it works the same on every PC and in every session."""

    def __init__(self) -> None:
        pattern = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Roblox", "Versions", "*", "StudioMCP.exe")
        exe = sorted(glob.glob(pattern), key=os.path.getmtime)
        if not exe:
            raise CannotCheck("Roblox Studio's MCP program was not found on this PC")
        self.p = subprocess.Popen([exe[-1]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  text=True, encoding="utf8", errors="replace")
        self.timer = threading.Timer(150, self.p.kill)  # a silent Studio must not hang the check for ever
        self.timer.daemon = True
        self.timer.start()
        self.n = 0
        self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "sync_guard", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, o: dict) -> None:
        try:
            self.p.stdin.write(json.dumps(o) + "\n")
            self.p.stdin.flush()
        except OSError:
            raise CannotCheck("Studio's MCP program closed")

    def ask(self, method: str, params: dict) -> dict:
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise CannotCheck("Studio did not answer (is it open, with its MCP server on?)")
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if m.get("id") == self.n:
                return m

    def tool(self, name: str, args: dict) -> str:
        m = self.ask("tools/call", {"name": name, "arguments": args})
        res = m.get("result") or {}
        text = "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        if "error" in m or res.get("isError"):
            raise CannotCheck(f"Studio refused {name}: {(text or str(m.get('error')))[:300]}")
        return text

    def close(self) -> None:
        self.timer.cancel()
        self.p.kill()


def read_place(root: Path, roots: dict[str, list[str]]) -> dict[str, str]:
    ids = json.loads((root / PROJECT_FILE).read_text(encoding="utf8")).get("servePlaceIds") or []
    s = Studio()
    try:
        studios = json.loads(s.tool("list_roblox_studios", {})).get("studios", [])
        right = [x for x in studios if studio_place(x) in ids]
        if len(right) != 1:
            raise CannotCheck(f"need exactly one Studio window open on place {ids}; found {len(right)} of {len(studios)} windows")
        if right[0].get("mode", "Edit") != "Edit":
            raise CannotCheck("a play test is running in that Studio. A sync needs Edit mode too: stop the test (ask whose it is), then run this again")
        table = "local ROOTS = {" + ", ".join("{" + ", ".join(json.dumps(x) for x in p) + "}" for p in roots.values()) + "}\n"
        text = s.tool("execute_luau", {"code": table + READ, "datamodel_type": "Edit", "studio_id": right[0]["id"]})
    finally:
        s.close()
    return parse_place(text)


def parse_place(text: str) -> dict[str, str]:
    a, b = text.find("GUARD "), text.find("\nGUARD END")
    if a < 0 or b < 0:
        raise CannotCheck("Studio's answer was cut off")
    head, *rows = text[a:b].split("\n")
    place = dict(r.rsplit("|", 1) for r in rows if "|" in r)
    if len(place) != int(head.split()[1]):  # also two scripts with the same name in the same place
        raise CannotCheck(f"read {len(place)} of {head.split()[1]} scripts: the answer is incomplete, or two scripts share one name")
    if not place:
        raise CannotCheck("the place has no mapped scripts at all: is this the right place?")
    return place


# ---------------------------------------------------------------- the command


def note_file(root: Path) -> Path:
    return Path(os.path.join(root, git(root, "rev-parse", "--git-path", "sync_guard.json").stdout.decode().strip()))


def curve_check(root: Path) -> list[str]:
    """Every NumberSequence in the model files Rojo syncs must run from time 0 to 1 (lune/curve_check.luau). Studio
    beta settings once brought curves that did not, and Rojo's live sync stopped for everyone (2026-12-02)."""
    try:
        p = subprocess.run(["lune", "run", "lune/curve_check"], cwd=root, capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise CannotCheck(f"lune/curve_check did not run: {e}")
    out = p.stdout.decode("utf8", "replace").strip().splitlines()
    if p.returncode == 1:
        return [line for line in out if line.startswith("BAD CURVE")]
    if p.returncode != 0:
        raise CannotCheck("lune/curve_check could not read a model file: " + " | ".join(out[-3:]))
    print(out[-1] if out else "curve_check: no output")
    return []


def main() -> int:
    sys.stdout.reconfigure(encoding="utf8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="only these files (src/...): for writing single scripts, not for a Rojo sync")
    ap.add_argument("--allow", action="append", default=[], metavar="FILE", help="replace this one on purpose (ask its author first)")
    ap.add_argument("--serve", action="store_true", help="start `rojo serve` when the answer is yes")
    ap.add_argument("--main", default="origin/main", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.serve and a.files:
        ap.error("--serve syncs everything: run it without file names")

    roots = mapped_roots(ROOT)
    mine = local_scripts(ROOT, roots)
    clean = lambda f: f.replace("\\", "/").removeprefix("./")
    only = {clean(f) for f in a.files} or None
    if only and only - set(mine.values()):
        raise CannotCheck(f"not a script Rojo maps: {sorted(only - set(mine.values()))}")

    if not only:
        bad_curves = curve_check(ROOT)
        if bad_curves:
            print("STOP. A model file has a curve Rojo refuses (live sync stops with 'NumberSequence must end at time=1.0'):")
            for line in bad_curves[:20]:
                print("  ", line)
            print("Make a fresh emitter and copy over only the settings you use (Field Notes, 2026-12-02).")
            return 1

    git(ROOT, "fetch", "--quiet", "--all")
    missing = behind_main(ROOT, a.main)
    if missing:
        print(f"STOP. This copy is missing {len(missing)} commit(s) that are in main. Pull (or merge main) first:")
        for line in missing[:12]:
            print("  ", line[:110])
        return 1

    place = read_place(ROOT, roots)
    note = note_file(ROOT)
    ours = set(json.loads(note.read_text(encoding="utf8"))) if note.exists() else set()
    stop, n = judge(ROOT, place, mine, roots, ours, only, {clean(f) for f in a.allow})
    print(f"Place: {len(place)} scripts. " + ", ".join(f"{v} {k}" for k, v in n.items() if v))
    if stop:
        print(f"STOP. A sync would lose {len(stop)} script(s) from the place:")
        for line in stop[:40]:
            print("  ", line)
        print("Ask whoever wrote them, get them into git, pull, and run this again.")
        return 1
    # Remember what goes in now, so your own unfinished text is known as yours the next time.
    ours |= {f"{rel} {mark((ROOT / rel).read_bytes())}" for rel in (only or mine.values())}
    note.write_text(json.dumps(sorted(ours)), encoding="utf8")
    print("OK. Safe to sync" + (" these files." if only else "."))
    if a.serve:
        print("Starting rojo serve. Press Ctrl+C to stop it; run this again before the next sync.")
        return subprocess.call(["rojo", "serve", PROJECT_FILE], cwd=ROOT)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except CannotCheck as e:
        print("THE CHECK COULD NOT BE DONE (this is NOT a go-ahead):", e)
        sys.exit(2)
