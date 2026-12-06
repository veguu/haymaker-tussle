# Rules for Codex in Haymaker Tussle

Haymaker Tussle is a Roblox ring-out brawler written in Luau and synced into Studio with Rojo. Two AI
assistants work on it. Claude does the design, the art (animation, effects, sound, models) and most of the
code, and holds the owner's design rules. You (Codex) do code-only jobs and code reviews. Everything you
write is reviewed by Claude before it joins the game, so say plainly what you did and what you did not check.

Read `README.md` for the architecture and `WORKING TOGETHER.md` for how Rojo and the place fit together.
When older documents disagree with the code, the code is right.

## Where you work

- Your folder is `C:\Users\spicy\Dev\haymaker-tussle-codex`. Never open or edit the copy under
  `OneDrive\Documents\Haymaker Tussle`: that one syncs into Studio and Claude works in it.
- Your branch is `codex/work`. For a second job at the same time, make `codex/<topic>` from it.
  Never check out, commit to or merge into `combat-study`, `main` or any other branch.
- Commit on your branch when a piece works. Do not push: pushing is switched off in this folder on purpose.
  Claude fetches your branch straight from this folder.
- To get Claude's newest work: `git fetch origin` then `git merge origin/combat-study`. No rebase,
  no `reset --hard`, no force of any kind, no edits to Git settings.
- One topic per commit. The message is one plain sentence saying what changed and why.

## What is yours to change

- Luau in `src/`, specs in `tests/`, scripts in `lune/` and `tools/`, when the task names them.
- Nothing else. `animations/`, `assets/`, `design/`, `gold/`, `study/`, `sfx-lab/`, `work/`, `.claude/`
  and `HANDOFF.md` are off limits.

## What you never change, even inside `src/`

- **How anything looks, moves or sounds.** That covers the effect modules under `src/client/Fx/`, and in
  `src/shared/Config/` the animation clips and ids (`AnimClips*`, `AnimAssetIds`, `ClassIdleClips`,
  `CameraTracks`), sounds (`SoundBank`, `SoundCandidates`, `VoiceLines`) and effects (`VfxLibrary`).
  The owner judges these by eye and ear over many rounds. You may fix a real code fault in such a file
  (an error, a leak, a wrong type) only if the look, timing and sound stay exactly the same, and you
  must list it in your report.
- **Combat feel numbers** in `CombatConfig.luau`, `Feel.luau` and `KitMoves/`. They are tuned in play
  tests. Change one only when the task gives you the number.
- **Generated files.** `src/shared/Config/GameConfig.luau` comes from `design/game.json` through
  `tools/gen_config.py`, and `LobbyLayout.luau` from `design/lobby/gen_layout.py`. Never edit them by hand.
- **The design.** The owner plans the moves, kits and rules. Do not invent or rename a move, a kit,
  a mechanic or a control. If a task needs a design decision, stop and put the question in your report
  with your suggestion. A plan you write is a proposal, not something to build.

## What you never do

- Run `rojo serve`, open or drive Roblox Studio, touch the place file, upload anything to Roblox, or publish.
- Install tools or packages, or change `wally.toml`, `aftman.toml`, `rokit.toml`, `selene.toml`,
  `stylua.toml` or `.luaurc`.
- Delete or move files the task did not name.

## Code rules

- Every Luau file starts with `--!strict`, then a short plain-language header saying what the module is
  for and why. Match the comment style of the file you are in.
- Game rules are pure Luau in `src/shared/Core/` with no Roblox instances, and each has a spec in
  `tests/<Name>.spec.luau`. A spec returns a table of named functions that use `assert`. New rules go
  there with a spec; services and controllers only call them.
- The server decides everything. Every remote is declared in `src/shared/Net.luau` and nowhere else.
  Client requests carry as little as possible (most carry no arguments), and the server measures
  and validates. Never trust a value sent by a client.
- Services live in `src/server/Services/`, controllers in `src/client/Controllers/`, both through Knit.
  Tunable numbers live in `src/shared/Config/`, not in the code that uses them.
- An effect or sound that fails must never break gameplay: keep cosmetic code isolated from the rules.
- Formatting is StyLua (tabs, 100 columns, double quotes). Lint is Selene with the Roblox standard.

## The check before every commit

Run these four from the folder root. A change is not done until each gives the result below. A missing
tool, a skipped check or zero tests is a failure, not a pass.

```
rojo build default.project.json -o build-check.rbxl
lune run test
selene src
stylua --check --num-threads 1 src tests
```

What each gave on 2026-12-05, before you changed anything. Your change must not make any of them worse.

- `rojo build`: builds.
- `lune run test`: 767 passed, 0 failed. The count never goes down: a removed or skipped test is a failure.
- `selene src`: 0 errors and 1 warning (`FxController.luau`, a shadowed `folder` near line 1156), so it
  exits 1 today. No new warnings. Leave the old one alone.
- `stylua`: passes. Keep `--num-threads 1`: without it StyLua 0.20 hangs forever on
  `src/shared/Config/KitMoves` on this PC. Four old scripts in `lune/` (`camera_scene`, `save_from_place`,
  `export_hand_rbxm`, `script_hashes`) are not formatted. Leave them unless your task changes them.

Format only the files you changed, with `stylua <paths>`.

**Never run `tools/gen_config.py` without `--check`.** `GameConfig.luau` holds eight values that
`design/game.json` does not have yet, so regenerating it would delete them from the game. Its `--check`
fails today for that reason. That is known and is not yours to fix.

This PC has no system Python or Node: `python` only opens the Microsoft Store. If a task needs a `.py`
file, run it with `"C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"`.

These checks cannot see the game running. Never claim something "works in game" or "feels right":
you cannot play it. Say "passes the checks, not play-tested".

## Your report at the end of every job

1. What you changed, file by file, in one line each.
2. The result of each of the four checks, copied from the output.
3. What you did not check or could not check.
4. Anything you touched outside the task, and why.
5. Open questions and design decisions you left for the owner.

## Review jobs

When asked to review code, change nothing. List each finding with the file and line, what goes wrong
and with what input, and how sure you are. Put real faults first and style last. If you find nothing,
say so and say what you looked at.
