# Haymaker Tussle

A Roblox momentum-based ring-out brawler for up to 25 players. Combat is server-authoritative:
hits build stagger, which scales knockback; there is no conventional health/damage system.

## Architecture

- Files are the source of truth for Rojo-managed content. Never edit mapped scripts directly in Studio.
- Keep pure rules in `src/shared/Core/`, with Instances at the edges and headless specs in `tests/`.
- Knit provides Services, Controllers, lifecycle, and dependency injection. Gameplay networking uses
  plain remotes in `src/shared/Net.luau`.
- Keep cosmetic failures isolated from gameplay. Keep tunables in `src/shared/Config/`.
- `default.project.json` defines mapped paths and properties; Studio-only content is saved separately.

| Location | Purpose |
| --- | --- |
| `src/server/Services/` | Authoritative server logic |
| `src/client/Controllers/` | Input, camera, presentation, prediction |
| `src/shared/Core/` | Pure Luau rules |
| `src/shared/Config/` | Configuration, including generated modules |
| `tests/`, `lune/test.luau` | Assertion specs and custom Lune runner (not TestEZ) |
| `tools/gen_config.py` | Repository-owned GameConfig generator |

## Setup

Use **either Aftman or Rokit**, not both for this project. From the Git repository root,
run `aftman install` or `rokit install`, then `wally install` to populate ignored `Packages/`.
Both manifests intentionally pin the same shared tools. They are the source of truth:

| Tool | Shared pin |
| --- | --- |
| Rojo | 7.4.1 |
| Wally | 0.3.2 |
| Selene | 0.28.0 |
| StyLua | 0.20.0 |
| Lune | 0.8.9 |

Rokit additionally pins `luau-lsp` 1.70.1 for editor type checking. Keep shared pins aligned
when intentionally upgrading. Use a compatible Studio Rojo plugin (7.4.x for the current pin).
Configuration generation requires Python 3.10+ and the pinned StyLua on PATH; no pip packages,
Claude subscription, personal skills, MCP connector, or vault installation are required.
On Windows, `py -3` can replace `python` if it selects Python 3.10 or newer.

## Generate configuration

Edit `design/game.json`, then run from the repository root:

```sh
python tools/gen_config.py
python tools/gen_config.py --check
```

Never hand-edit `src/shared/Config/GameConfig.luau`. Generation formats with StyLua before
writing; missing or failing StyLua stops generation. `--check` writes nothing and exits nonzero
when output is missing or differs. The default root comes from the script location, so invoking
the script by its absolute path from another directory also works. `--dir` selects another
project; explicit `--game` and `--out` relative paths are relative to the calling directory.
Submit the JSON source and regenerated module together when changing settings.

`LobbyLayout.luau` has a separate existing generator: `python design/lobby/gen_layout.py`
(also supports `--check`), requiring `design/lobby/out/cliffside/collision.json` from the lobby build.
See `tools/PROVENANCE.md` for GameConfig generator attribution and license terms.

## Verify changes

Run from the repository root before syncing changed code:

```sh
rojo build default.project.json -o build-check.rbxl
lune run test
selene src
stylua --check src lune tests
python tools/gen_config.py --check
```

The `.rbxl` build output is ignored by Git. Check each command's result: missing tools,
skipped checks, or zero tests do not count as a pass. Format only intended files with
`stylua <paths>`; preserve existing StyLua/Selene configuration. Run generator regression
tests with `python -B tools/test_gen_config.py` when changing the generator.
Headless tests do not replace targeted Studio multiplayer/input playtests.

## Collaborate and synchronize

1. Inspect `git status`; preserve both developers' uncommitted work and coordinate overlapping edits.
2. Fetch and pull safely before syncing. Resolve conflicts without discarding another person's work.
3. Agree who is syncing: only one developer and one sync mechanism writes to Team Create at a time.
4. In Studio Edit mode, run `rojo serve default.project.json` and connect the matching Rojo plugin.
   It live-syncs mapped content; disconnect while preparing changes that must not sync yet.
5. Share only intended changes. AI assistants commit/push only with explicit developer approval.
   Coordinate Studio-only saves separately; Rojo does not save or publish the place.

See `WORKING TOGETHER.md` for team rules, relevant recent `HANDOFF.md` sections for current work,
`BUILD.md` for build stages, and `Haymaker Tussle - System Overview.md` for orientation.
Use current manifests and code when older documentation disagrees.
