"""Area 1 of the fight HUD, the round's information (design/hud-round-info-plan.md): its layout in every state.

STATES come from the game's own signals, not from a list of roles I made up:
  ReplicatedStorage.HT_RoundState: Phase (Intermission, Starting, Fighting, RoundOver), CountdownEnd (set or not),
      Paused (set or not), Alive, Winner;
  the player: HT_InRound (fighting), HT_Eliminated (knocked out, sent to the lobby), HT_AFK (sitting out),
      HT_TrainingFree (in the lobby's free practice), none of these (waiting in the lobby);
  the saved Fighter row switch (`roster`);
  the device and its window.
Every combination that can happen is generated. Area 1's pieces each say when they show.

THE OTHER AREAS' PLACES ARE RESERVED (so this area can never take them): the phone's touch buttons, the strip, the
computer's chips, CONTROLS and the ULT READY badge, the interim speed bar, and Roblox's own top-bar buttons, chat
window and player list. They are drawn as fixed rectangles from the earlier full-HUD check (design/hud/layout_check.py).

TEXT. Every piece here uses a DISPLAY role (TypeRoles: display faces don't follow Roblox's larger-text setting), at
the floor (Tokens.textFloor 15 units = 13.8 px on a phone) or bigger. Names are cut to fit their box AT RUN TIME
(TextService measures them, then "..." replaces what doesn't fit), so a box only has to be wide enough for the short
forms this plan promises in full: every bot's short name ("Rook", "Rook Jr.", "Old Rook", "Rook 2") at 0.62 em a
character (Titillium Web Bold's capitals measured 0.57 to 0.58).

Run from the project folder: <Blender's python> -I design/hud/round_info_check.py > design/hud/round_info_check.txt
"""

import importlib.util
import itertools
import os

_spec = importlib.util.spec_from_file_location("layout_check", os.path.join(os.path.dirname(__file__), "layout_check.py"))
_full = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_full)


def CLUSTER(d):
    dev = _full.Device(d.name, d.w, d.h, True, d.left, d.right, d.bottom)
    return _full.cluster(dev)[0]

GAP = 8
EM = 0.62
BOT_IDS = ["Rook", "Spike", "Dock", "Granite", "Hush", "Cloud", "Ace", "Champ"]
BOT_SHORT = [n for i in BOT_IDS for n in (i, f"{i} Jr.", f"Old {i}", f"{i} 2")]
LONGEST_BOT = max(BOT_SHORT, key=len)  # "Old Granite"


class Device:
    def __init__(self, name, px_w, px_h, phone, left=0, right=0, bottom=0):
        scale = 0.92 if phone else max(0.92, min(px_w / 1280, px_h / 720, 1.35))
        self.unit_px = 1 if phone else scale  # phones are described in pixels
        self.name, self.phone = name, phone
        self.w = px_w if phone else px_w / scale
        self.h = px_h if phone else px_h / scale
        self.left, self.right, self.bottom = left, right, bottom
        self.floor = 15 * (0.92 if phone else 1.0)
        self.topbar = 58 if phone else 58 / scale  # GuiService.TopbarInset at run time; measured in Studio
        self.roblox_left = 150 if phone else 200 / scale

    def tw(self, s, size=None):
        return len(s) * EM * (size or self.floor)

    @property
    def cx(self):
        return (self.left + self.w - self.right) / 2


def R(name, x0, y0, x1, y1, **k):
    d = {"name": name, "r": (x0, y0, x1, y1), "reserved": False, "exc": False, "thumb_ok": False}
    d.update(k)
    return d


def C(name, cx, cy, w, h, **k):
    return R(name, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **k)


# ---------------------------------------------------------------- the other areas' places (reserved)
def reserved(d, s):
    out = []
    fighting = s["phase"] in ("Starting", "Fighting", "RoundOver")
    me = s["me"]
    if d.phone:
        out.append(R("Roblox top-bar buttons", d.left, 0, d.left + d.roblox_left, d.topbar, reserved=True))
        if me == "fighting" and fighting:
            out.append(R("Strip, folded (area: controls)", d.left + 8, d.topbar + 8, d.left + 52, d.topbar + 52,
                         reserved=True))
        else:
            out.append(R("Strip, whole (area: controls)", d.left + 8, d.topbar + 8, d.left + 156, d.topbar + 104,
                         reserved=True))
        # the touch buttons, each one and its name exactly as the full-HUD check places them (layout_check.cluster);
        # hidden during Starting and at a round's end
        if s["phase"] not in ("Starting", "RoundOver"):
            for p in CLUSTER(d):
                out.append(R(p["name"] + " (area: moves)", *p["r"], reserved=True))
    else:
        out.append(R("Roblox top-bar buttons", 0, 0, d.roblox_left, d.topbar, reserved=True))
        out.append(R("Roblox chat window", 8, d.topbar + 8, 408, d.topbar + 208, reserved=True))
        if not s["list_hidden"]:
            out.append(R("Roblox player list", d.w - 208, d.topbar + 8, d.w - 8, d.topbar + 248, reserved=True))
        out.append(R("Strip (area: controls)", 13, 290, 61, 562, reserved=True))
        out.append(R("Chips, CONTROLS, ULT READY (area: moves)", d.w - 13 - 472, d.h - 200, d.w - 13, d.h - 6,
                     reserved=True))
        out.append(R("Interim speed bar (kept)", d.cx - 110, d.h * 0.92 - 15, d.cx + 110, d.h * 0.92 + 5,
                     reserved=True))
    return out


# ---------------------------------------------------------------- area 1's pieces
def strip_words(s):
    ph = s["phase"]
    if ph == "Intermission" and s["countdown"] and not s["paused"]:
        return ["NEXT ROUND 0:15"]
    if ph == "Fighting" and not s["row"]:
        return ["18 / 25 STANDING", "FINAL TWO", "LAST ONE"]
    if ph == "RoundOver":
        return ["ROUND OVER", f"{LONGEST_BOT.upper()} WINS", "NO WINNER", "WWWWWWWWWWWW WINS"]
    return None


def area1(d, s):
    out = []
    ph, me = s["phase"], s["me"]
    top = d.topbar
    free_x0 = d.left + d.roblox_left + GAP  # the top bar's free part (GuiService.TopbarInset at run time)
    free_x1 = d.w - d.right - 8
    free_cx = (free_x0 + free_x1) / 2
    # 1. the fighters' row (everyone sees it while a round is fought and the switch is on)
    if ph == "Fighting" and s["row"]:
        n = s["count"]
        if d.phone:
            # inside the top bar; the crown overlaps a head's top edge by 6 px, so a piece is its head + 6
            if n > 5:
                pitch, head = 30, 24
                shown = min(n, 10)  # nine heads and a "+N" tab past nine
                w = shown * pitch
                out.append(C(f"Fighters' row: {shown} pieces of {head} px (crown inside)", free_cx, top / 2,
                             w, head + 6))
            else:
                # the last five: the heads grow to 32 px, each with its knockouts in a tab under it
                tab = d.floor * 1.3
                w = n * 44 + (n - 1) * GAP
                out.append(C(f"Fighters' row, last {n}: 32 px heads with knockout tabs", free_cx, top / 2, w,
                             32 + 6 + tab))
        else:
            # inside the top bar: a 26-unit head with its knockouts on a small plate over its lower right corner (as
            # the old row had them), the crown 8 above, the lift 10 above that: 4 to 54
            # inside the top bar at every scale: a 26-unit head with its knockouts on a plate over its lower right
            # corner and the crown overlapping its top by 6: 32 units, and the bar is 58 px = 43 units at scale 1.35
            if n > 5:
                w = min(767, free_x1 - free_x0 - 1)
                out.append(C("Fighters' row: up to 25 heads, knockouts on a corner plate (crown inside)", free_cx,
                             top / 2, w, 32))
            else:
                cardw = min(8 + 26 + 6 + d.tw(LONGEST_BOT, d.floor) + 6 + d.tw("12", d.floor) + 8,
                            (free_x1 - free_x0 - 4 * 10 - 1) / 5)
                w = n * cardw + (n - 1) * 10
                out.append(C(f"Fighters' row, last {n}: cards of {cardw:.0f} (head, short name, knockouts)", free_cx,
                             top / 2, w, 36))
    # 2. the top strip
    words = strip_words(s)
    if words:
        size = d.floor * 1.3
        w = max(d.tw(x, size) for x in words) + 24
        out.append(C("Top strip", free_cx if d.phone else d.cx, top / 2 + 3, w, size * 1.3 + 8, text=size))
    # 3. the feed: while a round is fought and at its end, for everyone (computer: Roblox's player list hidden)
    if ph in ("Fighting", "RoundOver"):
        lines = 1 if d.phone else 4
        if d.phone:  # two 20 px heads (a bot's with a small BOT mark) and KO between them: names don't fit
            w = 20 + 6 + d.tw(" KO ") + 6 + 20 + 8
        else:
            w = 2 * 30 + 2 * d.tw(LONGEST_BOT) + d.tw(" KO ") + 12
        lh = (24 if d.phone else d.floor * 1.3 + 4)
        out.append(R(f"Feed ({lines} line{'s' if lines > 1 else ''}, newest on top)", d.w - d.right - 8 - w,
                     top + 8, d.w - d.right - 8, top + 8 + lines * lh))
    # 4. the small signs: on a phone ONE shared row under the top bar; on a computer three slots under the row
    sign_words = ["5 LEFT", "4 LEFT", "3 LEFT", "FINAL 2", "ARENA CLOSING"]
    size = d.floor * 1.2
    sw = max(d.tw(x, size) for x in sign_words) + 32
    if ph == "Fighting":
        if d.phone:
            strip_right = d.left + (52 if (me == "fighting") else 156) + GAP
            out.append(R("Small sign (the shared row)", strip_right, top + 8, strip_right + sw, top + 8 + size * 1.3 + 10))
        else:
            for i in range(3):
                y0 = top + 8 + i * (size * 1.3 + 10 + GAP + 0.5)
                out.append(C(f"Small sign slot {i + 1}", d.cx, y0 + (size * 1.3 + 10) / 2, sw, size * 1.3 + 10))
    if d.phone and ph == "Fighting" and me != "fighting":
        x0 = d.left + 164
        out.append(R("Room kept in the shared row for the spectate panel (a later area)", x0, top + 8, x0 + 300,
                     top + 52, reserved=False, room=True))
    # 5. the countdown and TUSSLE! (only for the fighters, who are held: stated exceptions)
    if ph == "Starting" and me == "fighting":
        hgt = 0.37 * d.h  # "a bit over a third of its height"
        out.append(C("Countdown number", d.cx, (top + d.h) / 2, hgt * 0.62, hgt, exc=True, thumb_ok=True))
    if ph == "Go" and me == "fighting":
        if d.phone:
            out.append(C("TUSSLE!", d.cx, 168, 194, 66, exc=True))
        else:
            out.append(C("TUSSLE!", d.cx, d.h * 0.45, 440, 130, exc=True))
    return out


# ---------------------------------------------------------------- the states, from the signals
def states(d):
    phases = ["Intermission", "Starting", "Go", "Fighting", "RoundOver"]
    mes = ["fighting", "eliminated", "afk", "waiting", "practice"]
    for ph, me, countdown, paused, rowsw, count, list_hidden in itertools.product(
        phases, mes, (True, False), (False, True), (True, False), (25, 10, 9, 6, 5, 3, 2), (True, False)
    ):
        if me == "fighting" and ph == "Intermission":
            continue  # between rounds everyone is in the lobby
        if me == "eliminated" and ph not in ("Fighting", "RoundOver"):
            continue  # HT_Eliminated is cleared when the round ends
        if ph != "Intermission" and (not countdown or paused):
            continue  # CountdownEnd and Paused only matter between rounds
        if ph != "Fighting" and count != 25:
            continue
        if d.phone and not list_hidden:
            continue  # a phone shows no player list unless the player opens it
        if not d.phone and list_hidden != (ph in ("Starting", "Go", "Fighting", "RoundOver")):
            continue  # the plan's rule: the player list hides while a round runs (Question 3)
        yield {"phase": ph, "me": me, "countdown": countdown, "paused": paused, "row": rowsw, "count": count,
               "list_hidden": list_hidden}


def overlap(a, b, gap):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def check(d):
    box = (0.35 * d.w, 0.35 * d.h, 0.65 * d.w, 0.80 * d.h)
    thumb = (0, 0.55 * d.h, 0.45 * d.w, d.h) if d.phone else None
    fails, n = [], 0
    for s in states(d):
        n += 1
        ps = reserved(d, s) + area1(d, s)
        tag = f"{s['phase']}/{s['me']}/{s['count']}/row {'on' if s['row'] else 'off'}" + \
              ("/no countdown" if not s["countdown"] else "") + ("/paused" if s["paused"] else "")
        for i, p in enumerate(ps):
            if not p["reserved"]:
                x0, y0, x1, y1 = p["r"]
                if not p["exc"] and overlap(p["r"], box, 0):
                    fails.append(f"[{tag}] {p['name']}: in your character's box")
                if thumb and not p["thumb_ok"] and overlap(p["r"], thumb, 0):
                    fails.append(f"[{tag}] {p['name']}: in the thumbstick quarter")
                if x0 < d.left - 0.01 or x1 > d.w - d.right + 0.01 or y0 < 0 or y1 > d.h - d.bottom + 0.01:
                    fails.append(f"[{tag}] {p['name']}: outside the safe area")
            if not p["reserved"] and p["name"].startswith(("Fighters' row", "Top strip")) and p["r"][3] > d.topbar:
                fails.append(f"[{tag}] {p['name']}: taller than Roblox's top bar ({p['r'][3]:.0f} > {d.topbar:.0f})")
            for q in ps[i + 1:]:
                if p["reserved"] and q["reserved"]:
                    continue
                if (p.get("room") and q["name"].startswith("Small sign")) or (
                    q.get("room") and p["name"].startswith("Small sign")
                ):
                    continue  # they take turns in the shared row
                if overlap(p["r"], q["r"], GAP):
                    fails.append(f"[{tag}] {p['name']} and {q['name']}: closer than {GAP}")
    return fails, n


DEVICES = [
    Device("Phone 667 x 375", 667, 375, True),
    Device("Phone 844 x 390 (notch: 47 px each side, 21 under)", 844, 390, True, 47, 47, 21),
    Device("Tablet 1024 x 768", 1024, 768, False),
    Device("Computer 1280 x 720", 1280, 720, False),
    Device("Computer 1920 x 1080", 1920, 1080, False),
    Device("Computer short window 1280 x 600", 1280, 600, False),
]

if __name__ == "__main__":
    total = 0
    for d in DEVICES:
        fails, n = check(d)
        print(f"== {d.name} ({d.w:.0f} x {d.h:.0f} {'px' if d.phone else 'units'}): {n} states, {len(fails)} failures")
        for f in sorted(set(fails))[:60]:
            print("  FAIL " + f)
        total += len(fails)
    print("\n== AREA 1's PIECES, one state of each kind")
    for d in DEVICES:
        seen = set()
        for s in states(d):
            key = (s["phase"], s["me"] == "fighting", s["count"] <= 5, s["count"] > 9, s["row"])
            if key in seen:
                continue
            seen.add(key)
            ps = area1(d, s)
            if not ps:
                continue
            print(f"\n  {d.name}: {s['phase']}, {s['me']}, {s['count']} standing, row {'on' if s['row'] else 'off'}")
            for p in ps:
                x0, y0, x1, y1 = p["r"]
                print(f"    {p['name']:<70} x {x0:6.0f} to {x1:6.0f}   y {y0:5.0f} to {y1:5.0f}")
    print(f"\n{total} failures")
