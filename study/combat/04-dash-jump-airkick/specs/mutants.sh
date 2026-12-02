#!/usr/bin/env bash
# Piece 4 mutants: each breaks one rule in a COPY of src/ and runs the specs; a mutant that leaves every spec passing
# is a "survivor". Run from the repo root:  bash study/combat/04-dash-jump-airkick/specs/mutants.sh <scratch dir>
# Writes study/combat/04-dash-jump-airkick/data/mutants.txt.
set -u
HERE="study/combat/04-dash-jump-airkick"
WORK="${1:?scratch dir}"
LUNE="/c/Users/spicy/.rokit/bin/lune.exe"
OUT="$HERE/data/mutants.txt"
: > "$OUT"

mutant() {
	local name="$1" file="$2" expr="$3"
	rm -rf "$WORK/m" && mkdir -p "$WORK/m" && cp -r "$HERE/src" "$HERE/specs" "$WORK/m/"
	perl -0pi -e "$expr" "$WORK/m/src/shared/$file"
	if cmp -s "$HERE/src/shared/$file" "$WORK/m/src/shared/$file"; then
		echo "### $name" >> "$OUT"; echo "MUTATION DID NOT APPLY" >> "$OUT"; return
	fi
	local res
	res=$("$LUNE" run "$WORK/m/specs/run.luau" 2>&1 | grep -E "^FAIL|passed,")
	{ echo "### $name"; echo "$res"; } >> "$OUT"
	if ! echo "$res" | grep -q "^FAIL"; then echo "SURVIVOR" >> "$OUT"; fi
}

mutant "dash ignores speed" Dash.luau 's/cfg\.Base \+ cfg\.SpeedScale \* math\.max\(speed, 0\)/cfg.Base/'
mutant "dash has no cooldown" Dash.luau 's/if now < s\.readyAt then/if false then/'
mutant "server trusts any dash" Dash.luau 's/if arrival < s\.readyAt - cfg\.ServerSlack then\n\t\treturn false/if false then\n\t\treturn false/'
mutant "dash burst snaps off after the hold" Dash.luau 's/return 1 - f \* f \* \(3 - 2 \* f\)/return 0/'
mutant "dash burst never fades" Dash.luau 's/if f >= 1 then\n\t\treturn 0\n\tend/if f >= 1 then\n\t\treturn 1\n\tend/'
mutant "jump ignores speed" Air.luau 's/cfg\.UpBase \+ cfg\.UpScale \* v/cfg.UpBase/; s/cfg\.ForwardBase \+ cfg\.ForwardScale \* v/cfg.ForwardBase/'
mutant "no extra fall" Air.luau 's/return if vy < 0 then -cfg\.FallExtra else 0/return 0/'
mutant "jump in the air (no airborne check)" Air.luau 's/if s\.airborne or not onGround then\n\t\treturn "air"/if false then\n\t\treturn "air"/'
mutant "server trusts any jump" Air.luau 's/if arrival < s\.readyAt - cfg\.ServerSlack then\n\t\treturn false\n\tend\n\ts\.airborne = true/if false then\n\t\treturn false\n\tend\n\ts.airborne = true/'
mutant "landing hands back at a dead stop" Momentum.luau 's/\ts\.speed = speed\n\t-- Skip the hold/\ts.speed = 0\n\t-- Skip the hold/'
mutant "air kick on the ground" Air.luau 's/function Air\.canKick\(s: State\): boolean\n\treturn s\.airborne/function Air.canKick(s: State): boolean\n\treturn true/'
mutant "landing bonus ignores the window" Air.luau 's/if not airborne or toGround > cfg\.BonusWindow then/if not airborne then/'
mutant "landing bonus uncapped" Air.luau 's/math\.clamp\(downSpeed \* cfg\.BonusScale, 0, cfg\.BonusCap\)/math.max(downSpeed * cfg.BonusScale, 0)/'
mutant "kick turns toward the target it tests (auto aim)" Air.luau 's/\t\t\tif frame and tcf then\n/\t\t\tif frame and tcf then\n\t\t\t\tlocal d = tcf.Position - frame.Position\n\t\t\t\tlocal yaw = math.atan2(-d.X, -d.Z)\n\t\t\t\tlocal pitch = math.atan2(d.Y, math.sqrt(d.X * d.X + d.Z * d.Z))\n\t\t\t\tframe = CF.new(frame.Position.X, frame.Position.Y, frame.Position.Z) * CF.Angles(0, yaw, 0) * CF.Angles(pitch, 0, 0)\n/'
mutant "kick checked once per frame (no sweep)" Air.luau 's/local times = H\.sweepTimes\(from, to, step\)/local times = { from, to }/'
mutant "kick box level (no pitch)" Air.luau 's/CF\.Angles\(-math\.rad\(cfg\.Pitch\), 0, 0\)/CF.Angles(0, 0, 0)/'
mutant "led height ignores the floor" Air.luau 's/if ny <= floorY then\n\t\treturn floorY, 0\n\tend/if false then\n\t\treturn floorY, 0\n\tend/'
mutant "prediction ignores the lunge" Air.luau 's/\t\t\tvy \+= lungeVy\n/\t\t\tvy += 0\n/'
mutant "prediction ignores the extra fall" Air.luau 's/local a = -\(g \+ \(if vy < 0 then fallExtra else 0\)\)/local a = -g/'
mutant "dash turning not limited" Dash.luau 's/return if Dash\.share\(cfg, s, now\) > 0 then cfg\.TurnFactor or 1 else 1/return 1/'
mutant "dash locks turning" Dash.luau 's/return if Dash\.share\(cfg, s, now\) > 0 then cfg\.TurnFactor or 1 else 1/return if Dash.share(cfg, s, now) > 0 then 0 else 1/'
mutant "dash turning costs nothing" Dash.luau 's/s\.strength \*= math\.max\(0, 1 - \(cfg\.TurnBleed or 0\) \* math\.abs\(angle\)\)/s.strength *= 1/'
mutant "momentum ignores the turn scale" Momentum.luau 's/\n\t+\* \(turnScale or 1\)//'
mutant "no air control (steer ignores the keys)" Air.luau 's/if m < 0\.05 or rate <= 0 or dt <= 0 then/if true then/'
mutant "air steering unlimited (snaps to the keys)" Air.luau 's/local a = math\.clamp\(remaining, -maxStep, maxStep\)/local a = remaining/'
echo "done: $OUT"
