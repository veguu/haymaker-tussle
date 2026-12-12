"""The fight HUD's layout, checked in EVERY state before any prose or code (design/hud-plan.md, section 5).

Scenes are not listed by hand. Every combination of
    device x round phase x your role x the Fighter row switch x standing count x an open panel x watching in POV
that can happen is generated, and each piece says by itself in which states it shows. So a piece the plan keeps can't be
left out of a scene. Roblox's own UI (the top bar's buttons, the chat window, the player list) is in the scenes as
pieces too.

Every pair of pieces showing together is checked:
  - 8 px (or units) apart at least;
  - taps 44 px at least on a phone (30 units on a computer);
  - text no smaller than the project's floor (Tokens.textFloor = 15 units, 13.8 px on a phone), and every text box
    as wide as its longest real string at that size (0.55 em a character, the widest estimate);
  - nothing in your character's box (35-65 % across, 35-80 % down) unless the piece is a stated exception;
  - nothing in the thumbstick quarter on a phone (under 45 % across, over 55 % down) unless stated;
  - nothing outside the safe area.
Run from the project folder:  <Blender's python> -I design/hud/layout_check.py  > design/hud/layout_check.txt
Phones are in pixels; computers in the interim HUD's design units (1280 x 720; scale 1.35 at 1920 x 1080, 1422 x 800).
"""

import itertools

FLOOR_UNITS = 15
CHAR_EM = 0.55
GAP = 8


class Device:
    def __init__(self, name, w, h, phone, left=0, right=0, bottom=0):
        self.name, self.w, self.h, self.phone = name, w, h, phone
        self.left, self.right, self.bottom = left, right, bottom
        self.text = FLOOR_UNITS * (0.92 if phone else 1.0)  # the floor in this device's numbers
        self.topbar = 58  # Roblox's top bar (to be measured in the Studio visit)

    def tw(self, s, size=None):
        """The width of `s` at `size` (default: the floor)."""
        return len(s) * CHAR_EM * (size or self.text)

    @property
    def cx(self):
        return (self.left + self.w - self.right) / 2


def R(name, x0, y0, x1, y1, tap=False, exc=False, thumb_ok=False, text=None, roblox=False):
    return {"name": name, "r": (x0, y0, x1, y1), "tap": tap, "exc": exc, "thumb_ok": thumb_ok, "text": text,
            "roblox": roblox}


def C(name, cx, cy, w, h, **k):
    return R(name, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **k)


# ---------------------------------------------------------------- the real strings each piece must hold
SKILLS = ["Gut Punch", "Barrage", "Gale Step", "Cyclone", "Charge", "Quake", "Jet Dash", "Fireball", "Frostbite",
          "Glacier", "Roll", "Mirage", "Claw Drag", "Frenzy", "Wingbeat", "Breath"]
LONGEST_SKILL = max(SKILLS, key=len)
SIGNS_PHONE = ["5 LEFT", "FINAL 2", "TRAINING AREA", "LOBBY AREA", "ARENA CLOSING", "AFK: you'll sit out a round",
               "QUEST DONE: PLAY 3 ROUNDS", "Press SPECTATE to watch", "ULTIMATE READY", "SPECTATING"]
SIGNS_COMPUTER = SIGNS_PHONE + ["Quest done: Win a round  ·  claim it at the board",
                                "+60 Coins from yesterday's quests", "AFK: you'll sit out the next round"]
FEED_LINE_COMPUTER = "W" * 8 + "... KO " + "W" * 8 + "..."  # names cut to 8 characters on a computer
FEED_LINE_PHONE = "W" * 6 + "... KO " + "W" * 6 + "..."  # and to 6 on a phone
PAYOUT_COMPUTER = ["Played 5 · 25 hits 25", "12 ring-outs 120 · Win 30"]  # two lines, then the total
PAYOUT_PHONE = "12 ring-outs +120"  # the lines take turns on a phone; this is the longest one
TUTORIAL = ["1 / 7  WALK TO THE DUMMIES", "2 / 7  PUNCH A DUMMY 3 TIMES", "3 / 7  PUNCH, THEN SPACE",
            "3 / 7  TAP PUNCH, THEN JUMP", "4 / 7  DASH WITH SHIFT", "5 / 7  BLOCK ITS PUNCH",
            "6 / 7  USE YOUR MOVE: Q", "7 / 7  KNOCK THE BOT OUT"]
TUTORIAL_HINTS = ["Get closer", "Face the dummy", "Wait for the dummy"]


def text_box(d, name, x0, y0, strings, size=None, pad=16, centre=None):
    size = size or d.text
    w = max(d.tw(s, size) for s in strings) + pad
    h = size * 1.3 + 8
    if centre is not None:
        x0 = centre - w / 2
    return R(name, x0, y0, x0 + w, y0 + h, text=size)


# ---------------------------------------------------------------- the phone's touch buttons
# Punch, Jump, Dash and Block (the same for everyone) carry their icon only; the kit's two skills, the ultimate and
# lock-on carry their names, which must fit the longest skill name at the text floor. Centres: px from the safe area's
# right and bottom edges.
def cluster(d):
    name_w = d.tw(LONGEST_SKILL) + 4
    line = d.text * 1.3
    r2 = 56 + 38 + 8 + line + 4 + 26  # row 2's names clear Punch's top by 8
    r3 = r2 + 26 + 8 + line + 4 + 26  # row 3's names clear row 2's tops by 8
    c1 = 52
    c2 = c1 + name_w + 8  # the names under columns 1 and 2 are 8 apart
    c3 = c2 + name_w / 2 + 8 + 26  # column 3 (no names) clears column 2's names by 8
    spec = [("Punch", c1, 56, 76, False), ("Jump", c2, 48, 52, False), ("Dash", c3, 48, 52, False),
            ("E skill", c1, r2, 52, True), ("Q skill", c2, r2, 52, True), ("Block", c3, r2, 52, False),
            ("Ultimate", c1, r3, 52, True), ("Lock on", c2, r3, 48, True)]
    out = []
    for name, fr, fb, size, named in spec:
        cx = d.w - d.right - fr
        cy = d.h - d.bottom - fb
        out.append(C(name, cx, cy, size, size, tap=True))
        if named:
            out.append(R(name + " name", cx - name_w / 2, cy + size / 2 + 4, cx + name_w / 2,
                         cy + size / 2 + 4 + line, text=d.text))
    return out, spec


# ---------------------------------------------------------------- every piece, and when it shows
def pieces(d, s):
    """The pieces showing on device `d` in state `s` (a dict: phase, role, row, panel, count, pov)."""
    out = []
    ph, role, panel = s["phase"], s["role"], s["panel"]
    fighting = ph in ("Fighting", "Clash")
    in_round = role == "fighter"
    cx = d.cx
    top = d.topbar
    # Roblox's own UI
    if d.phone:
        out.append(R("Roblox top-bar buttons (left)", d.left, 0, d.left + 150, top, roblox=True))
    else:
        out.append(R("Roblox top-bar buttons (left)", 0, 0, 200, top, roblox=True))
        out.append(R("Roblox chat window", 8, top + 8, 408, top + 208, roblox=True))
        if not (in_round and ph in ("Starting", "Go", "Fighting", "Clash", "RoundOver")) and not (
            role == "out" and ph in ("Fighting", "Clash", "RoundOver")
        ):
            out.append(R("Roblox player list", d.w - 208, top + 8, d.w - 8, top + 248, roblox=True))

    # a panel open (KITS, SETTINGS, DAILY): the world dims; it is the only thing on screen besides the strip
    if panel or (s.get("controls") and not d.phone):
        pw, phh = (300, 240) if d.phone else (440, 380)
        if s.get("controls") and not d.phone:  # CONTROLS: 15 rows of key and move at the floor
            pw = d.tw("Shift in a punch") + 24 + d.tw("Your attack: Claw Drag") + 24
            phh = 15 * (d.text * 1.3 + 4) + 16
        out.append(C("Open panel (kits, settings, quests or CONTROLS)", cx, (top + d.h - d.bottom) / 2 + 10,
                     pw, phh))
        out += strip(d, s)
        return out

    # the top strip, or the fighters' row
    if fighting and in_round and s["row"]:
        out += row(d, s)
    elif fighting and role == "out":
        out += row(d, dict(s, count=max(s["count"], 6)))  # spectators keep the heads (row B is the panel's)
    elif ph in ("Intermission", "RoundOver") or (fighting and not s["row"]):
        words = {"Intermission": ["NEXT ROUND 0:15"], "RoundOver": ["ROUND OVER", "WWWWWWWWWWWW WINS"]}.get(
            ph, ["18 / 25 STANDING", "FINAL TWO", "LAST ONE"])
        size = d.text * 1.3
        w = max(d.tw(x, size) for x in words) + 24
        out.append(C("Top strip", cx, top / 2 + 3, w, size * 1.3 + 8, text=size))

    # the feed (on a computer it never shares the screen with Roblox's player list)
    has_list = any(p["name"] == "Roblox player list" for p in out)
    if ph in ("Fighting", "Clash", "RoundOver") and not has_list:
        lines = 1 if d.phone else 4
        w = d.tw(FEED_LINE_PHONE if d.phone else FEED_LINE_COMPUTER) + 8
        lh = d.text * 1.3 + 4
        y0 = top + 8
        out.append(R(f"Feed ({lines} line{'s' if lines > 1 else ''})", d.w - d.right - 8 - w, y0, d.w - d.right - 8,
                     y0 + lines * lh, text=d.text))

    # the strip of tools
    out += strip(d, s)

    # phone rows B and C / the slots under the row on a computer
    # On a phone there is room for ONE row under Roblox's top bar before your character's box: the five cards, the
    # spectate panel, the payout, the tutorial and the small signs share it and take turns (signs wait their turn).
    zone_b, zone_c = band_b(d, out), band_c(d, s, out)
    row_b = []
    if fighting and in_round and s["row"] and s["count"] <= 5 and d.phone:
        row_b.append(cards_phone(d, zone_b))
    if role == "out" and fighting:
        row_b.append(spectate_panel(d, zone_b))
    if ph == "RoundOver" and role in ("fighter", "out"):
        row_b.append(payout(d, zone_b))
    if role == "tutorial":
        row_b.append(tutorial_banner(d, zone_b))
        if not d.phone:
            row_b.append(text_box(d, "Tutorial hint", 0, zone_c[1], TUTORIAL_HINTS, centre=d.cx))
    if d.phone:
        out += row_b[:1]  # one at a time: the first in this order shows, the rest wait
        if not row_b:
            out.append(sign(d, zone_b))
    else:
        out += row_b
        if role != "tutorial":
            first = sign(d, zone_c)
            h = first["r"][3] - first["r"][1]
            for i in range(2 if ph == "RoundOver" else 3):  # up to three stacked (two under the payout)
                out.append(R(f"Small sign slot {i + 1}", first["r"][0], first["r"][1] + i * (h + GAP), first["r"][2],
                             first["r"][3] + i * (h + GAP), text=d.text))

    # the moves
    if d.phone:
        if ph not in ("Starting", "RoundOver") and not s["pov"]:
            c, _ = cluster(d)
            out += c
    else:
        if ph not in ("Starting", "RoundOver") and not s["pov"]:
            out += chips(d)
        if not (role == "out" and fighting):  # out of the round the bar makes room for the spectate panel
            out.append(speed_bar(d))

    # the round's big moments (stated exceptions)
    if ph == "Starting" and in_round:
        out.append(C("Countdown number (you are held)", cx, (top + d.h) / 2 - 10, 90 if d.phone else 170,
                     110 if d.phone else 270, exc=True, thumb_ok=True))
    if ph == "Go" and in_round:
        if d.phone:
            out.append(C("TUSSLE!", cx, 168, 190, 66, exc=True))
        else:
            out.append(C("TUSSLE!", cx, d.h * 0.45, 440, 130, exc=True))
    if ph == "Clash" and in_round:
        w = 244 if d.phone else 373
        out.append(C("Clash bar with MASH PUNCH! / MASH M1!", cx - (28 if d.phone else 0),
                     d.h * 0.47 if d.phone else d.h * 0.70, w, 56 if d.phone else 60, exc=True))
    return out


def strip(d, s):
    """The interim strip: folded to the cog in a fight on a phone; whole in the lobby; on a computer always whole."""
    names = ["KITS", "SETTINGS", "AFK", "DAILY", "SPECTATE"]
    out = []
    if d.phone:
        if s["role"] == "fighter" and s["phase"] in ("Starting", "Go", "Fighting", "Clash", "RoundOver"):
            out.append(R("Strip folded to its SETTINGS cog", d.left + 8, d.topbar + 8, d.left + 52, d.topbar + 52,
                         tap=True))
        else:
            for i, n in enumerate(names):
                c, r = i % 3, i // 3
                out.append(R(f"Strip {n}", d.left + 8 + c * 52, d.topbar + 8 + r * 52, d.left + 52 + c * 52,
                             d.topbar + 52 + r * 52, tap=True))
    else:
        for i, n in enumerate(names):
            out.append(R(f"Strip {n}", 13, 290 + i * 56, 61, 338 + i * 56, tap=True))
    return out


def band_b(d, out):
    """Row B on a phone: right of the strip, left of the feed, under the top bar. On a computer: under the row."""
    if not d.phone:
        return (d.cx - 220, d.topbar + 8, d.cx + 220)
    left = max([p["r"][2] for p in out if p["name"].startswith("Strip")] + [d.left]) + GAP
    feed = [p["r"][0] for p in out if p["name"].startswith("Feed")]
    right = (min(feed) - GAP) if feed else d.w - d.right - 8
    return (left, d.topbar + 8, right)


def band_c(d, s, out):
    x0, y0, x1 = band_b(d, out)
    if not d.phone:
        return (d.cx - 230, d.topbar + 8 + (60 if s["phase"] == "RoundOver" or s["role"] == "tutorial" else 0),
                d.cx + 230)
    return (x0, y0 + 44 + GAP, x1)


def row(d, s):
    n = s["count"]
    out = []
    if d.phone:
        # heads 24 px with a 2 px outline, 30 apart: ten pieces in 300 px (nine heads and a "+N" tab past nine); the
        # crown 9 px above a head and a lifted head 10 px higher are inside the piece's reach (y 2 to 54)
        if n > 5 or s["role"] == "out":
            shown = min(n, 10)
            w = shown * 30
            out.append(R(f"Fighters' row, heads ({shown} shown, crown and lift included)", d.cx - w / 2, 2,
                         d.cx + w / 2, d.topbar - 4))
    else:
        if n > 5:
            w = 767
            out.append(R("Fighters' row, 25 heads (crown and lift included)", d.cx - w / 2, 4, d.cx + w / 2, 54))
        else:
            w = 5 * 132 + 4 * 10
            out.append(R("Fighters' row, 5 cards (crown and lift included)", d.cx - w / 2, 4, d.cx + w / 2, 58))
    return out


def cards_phone(d, zone):
    x0, y0, x1 = zone
    card = (x1 - x0 - 4 * GAP) / 5
    return R(f"Fighters' row, 5 cards of {card:.0f} x 40 (crown inside)", x0, y0, x1, y0 + 40, text=d.text)


def spectate_panel(d, zone):
    if d.phone:
        x0, y0, x1 = zone
        inner = 104 + 44 + d.tw("WWWWWWW..") + 16 + 44 + 3 * GAP
        return R("Spectate panel: mode 104, prev 44, name, next 44", x0, y0, x0 + inner, y0 + 44, tap=True,
                 text=d.text)
    inner = d.tw("SPECTATING") + 16 + 140 + 44 + d.tw("WWWWWWWWWWWW") + 16 + 44 + 4 * GAP
    return R("Spectate panel (bottom left)", 75, d.h - 80, 75 + inner, d.h - 16, tap=True, text=d.text)


def payout(d, zone):
    if d.phone:
        x0, y0, x1 = zone
        return text_box(d, "Payout card (the lines take turns)", x0, y0, [PAYOUT_PHONE], size=d.text * 1.3)
    card = text_box(d, "Payout card (two lines and the total beside them)", 0, zone[1], PAYOUT_COMPUTER,
                    pad=16 + d.tw("+180", d.text * 1.6) + 16, centre=d.cx)
    card["r"] = (card["r"][0], card["r"][1], card["r"][2], card["r"][1] + 2 * d.text * 1.3 + 12)
    return card


def tutorial_banner(d, zone):
    x0, y0, x1 = zone
    w = max(d.tw(t) for t in TUTORIAL) + 16 + 44 + GAP
    if d.phone:  # two lines: the step, and under it the hint; SKIP 44 x 44 at the right end
        return R("Tutorial banner (step and hint) with SKIP 44 x 44", x0, y0, x0 + w, y0 + 44, tap=True, text=d.text)
    return C("Tutorial banner with SKIP", d.cx, y0 + 22, w, 44, tap=True, text=d.text)


def sign(d, zone):
    x0, y0, x1 = zone
    if d.phone:
        return text_box(d, "Small sign (one at a time)", x0, y0, SIGNS_PHONE)
    return text_box(d, "Small sign (the widest of the stacked slots)", 0, y0, SIGNS_COMPUTER, centre=d.cx)


def chips(d):
    """Computer: one row at the bottom right (Q and E join it: the dial they flanked is gone)."""
    y = d.h - 69
    sizes = [("Punch chip", 62), ("Jump chip", 50), ("Block chip", 50), ("Dash chip", 50), ("E chip", 62),
             ("Q chip", 62)]
    x = d.w - 13
    placed = []
    for name, size in sizes:
        placed.append(C(name, x - size / 2, y, size, size, tap=True))
        x -= size + 22
    out = list(placed)
    q, e = placed[5], placed[4]
    names = text_box(d, "Skill names under Q and E", 0, y + 39, [LONGEST_SKILL])
    out.append(R(names["name"], min(q["r"][0], (q["r"][0] + q["r"][2] - (names["r"][2] - names["r"][0])) / 2),
                 y + 39, max(e["r"][2], (e["r"][0] + e["r"][2] + (names["r"][2] - names["r"][0])) / 2),
                 y + 39 + d.text * 1.3 + 4, text=d.text))
    ct = text_box(d, "CONTROLS chip", 0, 0, ["H  CONTROLS"], centre=d.w - 120)
    ch = ct["r"][3] - ct["r"][1]
    ct["r"] = (ct["r"][0], y - 31 - GAP - ch, ct["r"][2], y - 31 - GAP)
    out.append(ct)
    ult = text_box(d, "ULT READY badge (two lines)", 0, 0, ["ULT READY  G", "2 FIGHTERS"], centre=d.w - 120)
    h = 2 * d.text * 1.3 + 10
    out.append(R(ult["name"], ult["r"][0], ct["r"][1] - GAP - h, ult["r"][2], ct["r"][1] - GAP, text=d.text))
    return out


def speed_bar(d):
    """The interim speed bar, kept as it is: 220 x 10 units centred, its bottom at 92 % (its tick reaches 20)."""
    y1 = d.h * 0.92
    return R("Interim speed bar (tick included)", d.cx - 110, y1 - 15, d.cx + 110, y1 + 5)


# ---------------------------------------------------------------- the states
PHASES = ["Intermission", "Starting", "Go", "Fighting", "Clash", "RoundOver"]
ROLES = ["fighter", "out", "lobby", "tutorial"]


def states():
    for ph, role, rowsw, panel, count, pov, controls in itertools.product(
        PHASES, ROLES, (True, False), (False, True), (25, 8, 5, 2), (False, True), (False, True)
    ):
        if controls and (panel or pov or ph in ("Starting", "RoundOver")):
            continue
        if role == "fighter" and ph == "Intermission":
            continue  # between rounds everyone is in the lobby
        if role == "out" and ph not in ("Fighting", "Clash", "RoundOver"):
            continue
        if pov and not (role == "out" and ph in ("Fighting", "Clash")):
            continue
        if panel and (ph in ("Starting", "Go", "Clash") or pov):
            continue
        if ph in ("Intermission", "Starting", "Go", "RoundOver") and count != 25:
            continue
        yield {"phase": ph, "role": role, "row": rowsw, "panel": panel, "count": count, "pov": pov,
               "controls": controls}


def overlap(a, b, gap):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def check(d):
    box = (0.35 * d.w, 0.35 * d.h, 0.65 * d.w, 0.80 * d.h)
    thumb = (0, 0.55 * d.h, 0.45 * d.w, d.h) if d.phone else None
    fails, seen = [], 0
    for s in states():
        ps = pieces(d, s)
        seen += 1
        tag = f"{s['phase']}/{s['role']}/row {'on' if s['row'] else 'off'}/{s['count']}" + \
              ("/panel" if s["panel"] else "") + ("/POV" if s["pov"] else "") + ("/CONTROLS" if s["controls"] else "")
        for i, p in enumerate(ps):
            x0, y0, x1, y1 = p["r"]
            if not p["roblox"]:
                if p["tap"] and min(x1 - x0, y1 - y0) < (44 if d.phone else 30) - 0.01:
                    fails.append(f"[{tag}] {p['name']}: tap {x1 - x0:.0f} x {y1 - y0:.0f}")
                if p["text"] is not None and p["text"] < d.text - 0.01:
                    fails.append(f"[{tag}] {p['name']}: text {p['text']:.1f} under the floor")
                if not p["exc"] and overlap(p["r"], box, 0) and not p["name"].startswith("Open panel"):
                    fails.append(f"[{tag}] {p['name']}: in your character's box")
                if thumb and not p["thumb_ok"] and overlap(p["r"], thumb, 0) and not p["name"].startswith("Open"):
                    fails.append(f"[{tag}] {p['name']}: in the thumbstick quarter")
                if x0 < d.left - 0.01 or x1 > d.w - d.right + 0.01 or y1 > d.h - d.bottom + 0.01 or y0 < -0.01:
                    fails.append(f"[{tag}] {p['name']}: outside the safe area")
            for q in ps[i + 1:]:
                if p["roblox"] and q["roblox"]:
                    continue
                same = q["name"].startswith(p["name"]) or p["name"].startswith(q["name"])
                if not same and overlap(p["r"], q["r"], GAP):
                    fails.append(f"[{tag}] {p['name']} and {q['name']}: closer than {GAP}")
    return fails, seen


def table(d, s):
    print(f"\n  {d.name}: {s['phase']}, {s['role']}, row {'on' if s['row'] else 'off'}, {s['count']} standing" +
          (", a panel open" if s["panel"] else "") + (", watching in FIGHTER POV" if s["pov"] else ""))
    for p in pieces(d, s):
        x0, y0, x1, y1 = p["r"]
        t = f"  text {p['text']:.1f}" if p["text"] else ""
        print(f"    {p['name']:<64} x {x0:6.0f} to {x1:6.0f}   y {y0:5.0f} to {y1:5.0f}{t}")


DEVICES = [
    Device("Phone 667 x 375", 667, 375, True),
    Device("Phone 844 x 390 (notch: 47 px each side, 21 px under)", 844, 390, True, 47, 47, 21),
    Device("Computer 1280 x 720 units", 1280, 720, False),
    Device("Computer 1920 x 1080 (1422 x 800 units)", 1422, 800, False),
    Device("Computer short window 1280 x 600 units", 1280, 600, False),
]

if __name__ == "__main__":
    total = 0
    for d in DEVICES:
        fails, seen = check(d)
        print(f"== {d.name}: {seen} states, {len(fails)} failures")
        for f in sorted(set(fails))[:80]:
            print("  FAIL " + f)
        total += len(fails)
    print("\n== THE TABLES (one state of each kind)")
    for d in DEVICES:
        shown = set()
        for s in states():
            key = (s["phase"], s["role"], s["panel"], s["count"] <= 5, s["pov"], s["row"], s["controls"])
            if key in shown:
                continue
            shown.add(key)
            table(d, s)
    print(f"\n{total} failures")
