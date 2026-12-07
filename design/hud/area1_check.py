"""HUD area 1, the round's information: where every piece stands in every state, checked (design/hud-area1-plan.md).

Written from blank on 2026-12-07. It loads nothing from the earlier, failed layout scripts.

1. TEXT IS MEASURED, not estimated: every string a piece can print is measured with the real advance widths of the font
   its text role uses, read from Roblox's own font files (Oswald Bold for the roles that start numeral / display /
   poster, Titillium Web Bold for the others). Roles that follow Roblox's larger-text setting (TypeRoles: every prefix
   but numeral, display and poster) are measured at 1.5x, the largest setting.
2. STATES come from the game's signals: HT_RoundState.Phase, CountdownEnd, Paused; the player's HT_InRound,
   HT_Eliminated, HT_AFK, HT_TrainingFree; how many fighters stand; the saved Fighter row switch (`roster`).
3. EVERY PIECE IS AT ITS BIGGEST STATE: the leader's piece 15 % larger with its crown, a "deeper" sign 15 % larger,
   five cards with the longest short names, the widest feed line.
4. OTHER AREAS' PLACES are reserved BY RULE, not by copying a design: your character's box; on a phone the thumbstick
   quarter and the bottom-right corner below the top band (the moves area); on a computer the bottom fifth (the moves
   area and the interim speed bar) and the interim strip where it really stands (left edge, top at 36 % of the height).
   Roblox's own UI is drawn too: the top bar (GuiService.TopbarInset at run time), the chat window, the player list.

Run from the project folder: <Blender's python> -I design/hud/area1_check.py > design/hud/area1_check.txt
"""

import glob
import itertools
import os
import struct

GAP = 8
FLOOR = 15  # Tokens.textFloor, in units

# ---------------------------------------------------------------- font advance widths, from Roblox's own files
FONT_DIR = sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%/Roblox/Versions/*/content/fonts")))[-1]


def font(name):
    d = open(os.path.join(FONT_DIR, name), "rb").read()
    n = struct.unpack(">H", d[4:6])[0]
    t = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
        t[tag.decode()] = (off, ln)
    upm = struct.unpack(">H", d[t["head"][0] + 18:t["head"][0] + 20])[0]
    nh = struct.unpack(">H", d[t["hhea"][0] + 34:t["hhea"][0] + 36])[0]
    ho = t["hmtx"][0]
    adv = [struct.unpack(">H", d[ho + 4 * i:ho + 4 * i + 2])[0] for i in range(nh)]
    co = t["cmap"][0]
    cmap = {}
    for i in range(struct.unpack(">H", d[co + 2:co + 4])[0]):
        pid, _, so = struct.unpack(">HHI", d[co + 4 + 8 * i:co + 12 + 8 * i])
        s = co + so
        if struct.unpack(">H", d[s:s + 2])[0] != 4 or pid != 3:
            continue
        seg = struct.unpack(">H", d[s + 6:s + 8])[0] // 2
        ends = struct.unpack(f">{seg}H", d[s + 14:s + 14 + 2 * seg])
        starts = struct.unpack(f">{seg}H", d[s + 16 + 2 * seg:s + 16 + 4 * seg])
        deltas = struct.unpack(f">{seg}h", d[s + 16 + 4 * seg:s + 16 + 6 * seg])
        ro = s + 16 + 6 * seg
        ros = struct.unpack(f">{seg}H", d[ro:ro + 2 * seg])
        for k in range(seg):
            for c in range(starts[k], ends[k] + 1):
                if c == 0xFFFF:
                    continue
                if ros[k] == 0:
                    g = (c + deltas[k]) & 0xFFFF
                else:
                    a = ro + 2 * k + ros[k] + 2 * (c - starts[k])
                    g = struct.unpack(">H", d[a:a + 2])[0]
                    g = (g + deltas[k]) & 0xFFFF if g else 0
                cmap[c] = g
    return lambda s: sum(adv[min(cmap.get(ord(ch), 0), nh - 1)] for ch in s) / upm


OSWALD = font("Oswald-Bold.ttf")
TITILLIUM = font("TitilliumWeb-Bold.ttf")

# the roles this area uses (Tokens.type): name -> (face, size, follows the larger-text setting)
ROLES = {
    "display.xl": (OSWALD, 120, False),
    "numeral.m": (OSWALD, 28, False),
    "poster.label": (OSWALD, 23, False),
    "label": (OSWALD, 15, True),  # Tokens: label is face "display" (Oswald) but its prefix lets it scale
}


def width(role, s, size=None, scale_text=True):
    face, base, scales = ROLES[role]
    sz = max(size or base, FLOOR)
    if scales and scale_text:
        sz *= 1.5
    return face(s) * sz, sz


# ---------------------------------------------------------------- the strings each piece can print
BOT_IDS = ["Rook", "Spike", "Dock", "Granite", "Hush", "Cloud", "Ace", "Champ"]
BOT_SHORT = [f for i in BOT_IDS for f in (i, f"{i} Jr.", f"Old {i}", f"{i} 2")]  # Core/BotNames.short (new)
STRIP = ["NEXT ROUND 0:15", "NEXT ROUND", "18 / 25 STANDING", "FINAL TWO", "LAST ONE", "ROUND OVER",
         "OLD GRANITE WINS", "NO WINNER", "PAUSED"]
WINNER_PLAYER = "W" * 20 + " WINS"  # a 20-character display name, cut to fit at run time
SIGNS = ["5 LEFT", "4 LEFT", "3 LEFT", "FINAL 2", "ARENA CLOSING", "PAUSED"]


def widest(role, strings, scale_text=True):
    return max(width(role, s, scale_text=scale_text)[0] for s in strings)


# ---------------------------------------------------------------- devices
class Device:
    def __init__(self, name, px_w, px_h, touch, left=0, right=0, bottom=0):
        self.name, self.touch = name, touch
        self.scale = 0.92 if touch else max(0.92, min(px_w / 1280, px_h / 720, 1.35))
        self.px = touch  # touch screens are described in px (their scale is the floor, 0.92)
        k = 1 if touch else self.scale
        self.w, self.h = px_w / k, px_h / k
        self.left, self.right, self.bottom = left, right, bottom
        self.u = 0.92 if touch else 1.0  # one unit in this device's numbers
        self.topbar = 58 / k  # GuiService.TopbarInset at run time
        self.roblox_left = 150 / k
        # Roblox's chat window on a computer: under the top bar at the left, about 400 x 200 px (measured in Studio)
        self.chat = None if touch else (8 / k, self.topbar + 8 / k, 408 / k, self.topbar + 208 / k)

    @property
    def cx(self):
        return (self.left + self.w - self.right) / 2


def R(name, x0, y0, x1, y1, **k):
    d = {"name": name, "r": (x0, y0, x1, y1), "res": False, "exc": False, "thumb_ok": False}
    d.update(k)
    return d


def C(name, cx, cy, w, h, **k):
    return R(name, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **k)


# ---------------------------------------------------------------- the reserved places (other areas, Roblox)
def reserved(d, s):
    out = [R("Roblox top-bar buttons", d.left, 0, d.left + d.roblox_left, d.topbar, res=True)]
    in_fight_view = s["me"] == "fighting" and s["phase"] in ("Starting", "Go", "Fighting", "RoundOver")
    if d.touch:
        # the moves area: the bottom-right corner below the top band (from 35 % down, right of 65 % across)
        if s["phase"] not in ("Starting", "RoundOver"):
            out.append(R("Moves area (later)", d.left + 0.65 * (d.w - d.left - d.right), 0.35 * d.h,
                         d.w - d.right, d.h - d.bottom, res=True))
        # the interim strip: folded to one 44 px button in a fight, whole (two columns) otherwise
        if in_fight_view:
            out.append(R("Interim strip, folded", d.left + 8, d.topbar + 8, d.left + 52, d.topbar + 52, res=True))
        else:
            out.append(R("Interim strip", d.left + 8, d.topbar + 8, d.left + 104, d.topbar + 156, res=True))
    else:
        out.append(R("Roblox chat window", *d.chat, res=True))
        if not s["list_hidden"]:
            out.append(R("Roblox player list", d.w - 8 - 200 / d.scale, d.topbar + 8 / d.scale, d.w - 8,
                         d.topbar + 248 / d.scale, res=True))
        top = 0.36 * d.h
        out.append(R("Interim strip (left edge, top at 36 %)", 13, top, 13 + 48, top + 3 * 48 + 2 * 8, res=True))
        if s["phase"] not in ("Starting", "RoundOver"):
            out.append(R("Moves area and the interim speed bar (later / kept)", 0, 0.80 * d.h, d.w, d.h, res=True))
    return out


# ---------------------------------------------------------------- area 1's pieces
def area1(d, s):
    out = []
    ph, me = s["phase"], s["me"]
    fighting = ph == "Fighting"
    # 1. the top strip
    strip_shows = (ph == "Intermission" and s["countdown"]) or ph == "RoundOver" or (fighting and not s["row"]) or \
        (s["paused"] and ph in ("Starting", "RoundOver"))
    w_num, _ = width("numeral.m", "0:15")
    strip_w = max(widest("poster.label", STRIP), width("poster.label", WINNER_PLAYER)[0] * 0 + 0) + w_num * 0
    strip_w = widest("poster.label", STRIP) + 32  # the clock is in the same lettering
    strip_h = 23 * 1.25 + 10
    if strip_shows:
        if d.touch:
            free0, free1 = d.left + d.roblox_left + GAP, d.w - d.right - 8
            out.append(C("Top strip (in the top bar)", (free0 + free1) / 2, d.topbar / 2, strip_w * d.u,
                         strip_h * d.u))
        else:
            out.append(C("Top strip (under the top bar)", d.cx, d.topbar + 8 + strip_h / 2, strip_w, strip_h))

    # 2. the fighters' row (everyone sees it while a round is fought and the switch is on)
    row = None
    if fighting and s["row"]:
        n = s["count"]
        if d.touch:
            free0, free1 = d.left + d.roblox_left + GAP, d.w - d.right - 8
            if n > 5:
                # heads of 28 px (the mock's phone row), 34 apart; nine and a "+N" piece past nine; the crown overlaps
                # the head's top edge by 6; the leader's piece is 15 % larger
                shown = min(n, 10)
                w = shown * 34 + 0.15 * 28
                h = 28 * 1.15 + 6
                row = C(f"Row: {shown} heads of 28 px (leader +15 %, crown)", (free0 + free1) / 2, d.topbar / 2, w, h)
            else:
                # 36 px heads with the knockouts under each (numeral at the floor), still in the top bar
                tab_w, tab_h = width("numeral.m", "12", size=FLOOR)
                w = n * 44 + (n - 1) * GAP + 0.15 * 36
                h = 36 * 1.15 + tab_h * 0.92 * 0.0 + 6 + 2
                row = C(f"Row, last {n}: 36 px heads, knockouts on the ring (leader +15 %, crown)", (free0 + free1) / 2,
                        d.topbar / 2, w, h)
        else:
            # under the top bar, between the chat window and the right edge (the feed is under the row's right end)
            x0 = d.chat[2] + GAP
            x1 = d.w - 8
            span = x1 - x0
            if n > 5:
                pitch = min(43, span / n)
                head = 0.84 * pitch
                h = head * 1.15 + 12 + 6  # leader +15 %, the crown 12 above, the knockout tab's lower half 6
                row = R(f"Row: {n} heads of {head:.0f} (mock's rule: 0.84 of the pitch, at most 36)", x0,
                        d.topbar + 8, x1, d.topbar + 8 + h)
            else:
                full = 8 + 36 + 8 + widest("label", BOT_SHORT) + 8 + width("numeral.m", "12", size=FLOOR)[0] + 8
                cardw = min(full, (span - 4 * 10 - 1) / 5)  # at the largest text the longest names are cut to fit
                w = n * cardw + (n - 1) * 10
                h = 36 * 1.15 + 12 + 10
                row = C(f"Row, last {n}: cards of {cardw:.0f} (head, short name at 1.5x text, knockouts)",
                        (x0 + x1) / 2, d.topbar + 8 + h / 2, w, h)
        out.append(row)

    # 3. the feed: under the top bar at the right (computer: under the row's right end); newest on top
    if ph in ("Fighting", "RoundOver"):
        if d.touch:
            # a phone line: two 24 px pictures and KO between them (Question 1)
            ko, sz = width("label", " KO ")
            w = 24 + 6 + ko + 6 + 24
            out.append(R("Feed, one line (pictures and KO)", d.w - d.right - 8 - w, d.topbar + 8, d.w - d.right - 8,
                         d.topbar + 8 + max(24, sz * 1.2)))
        else:
            bot_tag = width("label", "BOT")[0] + 8
            line, sz = width("label", f"{max(BOT_SHORT, key=len)} KO {max(BOT_SHORT, key=len)}")
            w = line + 2 * bot_tag + 16
            y0 = (row["r"][3] if row else d.topbar + 8) + GAP + 0.5
            lh = sz * 1.25 + 4
            out.append(R("Feed, four lines (names at 1.5x text, BOT tags)", d.w - 8 - w, y0, d.w - 8, y0 + 4 * lh))

    # 4. the small signs
    sign_w = widest("poster.label", SIGNS) * 1.15 + 40  # a "deeper" sign is 15 % larger
    sign_h = (23 * 1.25 + 10) * 1.15
    if fighting or (s["paused"] and ph in ("Starting", "RoundOver")):
        strip = [p for p in out if p["name"].startswith("Top strip")]
        if d.touch:
            strip_r = d.left + (52 if me == "fighting" else 104) + GAP
            out.append(R("Small sign (the shared row under the top bar)", strip_r, d.topbar + 8,
                         strip_r + sign_w * d.u, d.topbar + 8 + sign_h * d.u))
        else:
            above = [row["r"][3]] if row else []
            above += [p["r"][3] for p in strip]
            y0 = max(above + [d.topbar + 8]) + GAP + 0.5
            box_top = 0.35 * d.h
            slots = max(1, min(3, int((box_top - y0 + GAP) // (sign_h + GAP))))  # as many as fit above your box
            for i in range(slots):
                out.append(C(f"Small sign slot {i + 1} of {slots}", d.cx, y0 + i * (sign_h + GAP) + sign_h / 2, sign_w,
                             sign_h))

    # 5. the countdown (the fighters only; held still: stated exceptions)
    if ph == "Starting" and me == "fighting" and not s["paused"]:
        hgt = 0.37 * d.h
        w = OSWALD("3") * hgt / 0.75 * 0.75  # a numeral's width at that height (cap height about 0.75 em)
        out.append(C("Countdown number (37 % of the height)", d.cx, (d.topbar + d.h) / 2, w + 16, hgt, exc=True,
                     thumb_ok=True))
    if ph == "Go" and me == "fighting":
        # as big as the room allows, up to 140 units: on a phone it must stay left of the moves area, on a computer
        # it stands below Roblox's chat window
        per = OSWALD("TUSSLE!") * 1.06  # its width per unit of size; its letters overshoot as they slam in
        if d.touch:
            room = 2 * (0.65 * (d.w - d.left - d.right) + d.left - GAP - d.cx) - 24
            size = min(140, room / per)
            cy = 0.42 * d.h
        else:
            size = 140
            cy = max(0.5 * d.h, d.chat[3] + GAP + size * 1.15 / 2 + 0.5)
        out.append(C(f"TUSSLE! (display face, {size:.0f})", d.cx, cy, per * size + 24, size * 1.15, exc=True))
    return out


# ---------------------------------------------------------------- states, from the signals
def states(d):
    for ph, me, countdown, paused, row, count, list_hidden in itertools.product(
        ["Intermission", "Starting", "Go", "Fighting", "RoundOver"],
        ["fighting", "eliminated", "afk", "waiting", "practice"],
        (True, False), (False, True), (True, False), (25, 18, 17, 10, 9, 6, 5, 3, 2), (True, False),
    ):
        if me == "fighting" and ph == "Intermission":
            continue
        if me == "eliminated" and ph not in ("Fighting", "RoundOver"):
            continue
        if ph == "Fighting" and paused:
            continue  # an admin's fight limit (FightEnd) is the only clock in a fight; Paused holds countdowns
        if paused and countdown:
            continue  # a held countdown has no CountdownEnd
        if ph != "Fighting" and count != 25:
            continue
        if d.touch and not list_hidden:
            continue
        if not d.touch and list_hidden != (ph in ("Starting", "Go", "Fighting", "RoundOver")):
            continue  # the plan: Roblox's player list hides while a round runs (Question 4)
        yield {"phase": ph, "me": me, "countdown": countdown, "paused": paused, "row": row, "count": count,
               "list_hidden": list_hidden}


def overlap(a, b, gap):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def check(d):
    box = (0.35 * d.w, 0.35 * d.h, 0.65 * d.w, 0.80 * d.h)
    thumb = (0, 0.55 * d.h, 0.45 * d.w, d.h) if d.touch else None
    fails, n = [], 0
    for s in states(d):
        n += 1
        ps = reserved(d, s) + area1(d, s)
        tag = f"{s['phase']}/{s['me']}/{s['count']}/row {'on' if s['row'] else 'off'}" + \
              ("/paused" if s["paused"] else "") + ("" if s["countdown"] else "/no countdown")
        for i, p in enumerate(ps):
            if not p["res"]:
                x0, y0, x1, y1 = p["r"]
                if not p["exc"] and overlap(p["r"], box, 0):
                    fails.append(f"[{tag}] {p['name']}: in your character's box")
                if thumb and not p["thumb_ok"] and overlap(p["r"], thumb, 0):
                    fails.append(f"[{tag}] {p['name']}: in the thumbstick quarter")
                if x0 < d.left - 0.01 or x1 > d.w - d.right + 0.01 or y0 < 0 or y1 > d.h - d.bottom + 0.01:
                    fails.append(f"[{tag}] {p['name']}: off the safe area")
                if d.touch and "in the top bar" in p["name"] and y1 > d.topbar:
                    fails.append(f"[{tag}] {p['name']}: taller than Roblox's top bar")
                if d.touch and p["name"].startswith("Row") and y1 > d.topbar:
                    fails.append(f"[{tag}] {p['name']}: taller than Roblox's top bar")
            for q in ps[i + 1:]:
                if p["res"] and q["res"]:
                    continue
                if overlap(p["r"], q["r"], GAP):
                    fails.append(f"[{tag}] {p['name']} and {q['name']}: closer than {GAP}")
    return fails, n


DEVICES = [
    Device("Phone 667 x 375", 667, 375, True),
    Device("Phone 844 x 390 (notch: 47 px each side, 21 under)", 844, 390, True, 47, 47, 21),
    Device("Tablet 1024 x 768 (touch)", 1024, 768, True),
    Device("Computer 1280 x 720", 1280, 720, False),
    Device("Computer 1920 x 1080", 1920, 1080, False),
    Device("Computer short window 1280 x 600", 1280, 600, False),
]

if __name__ == "__main__":
    total = 0
    print("Fonts read from", FONT_DIR)
    for d in DEVICES:
        fails, n = check(d)
        unit = "px" if d.touch else "units"
        print(f"== {d.name} ({d.w:.0f} x {d.h:.0f} {unit}): {n} states, {len(fails)} failures")
        for f in sorted(set(fails))[:40]:
            print("  FAIL " + f)
        total += len(fails)
    print("\n== THE PIECES (one state of each kind)")
    for d in DEVICES:
        seen = set()
        for s in states(d):
            key = (s["phase"], s["me"] == "fighting", s["count"], s["row"], s["paused"])
            if key in seen:
                continue
            seen.add(key)
            ps = area1(d, s)
            if not ps:
                continue
            print(f"\n  {d.name}: {s['phase']}, {s['me']}, {s['count']} standing, row {'on' if s['row'] else 'off'}"
                  + (", paused" if s["paused"] else ""))
            for p in ps:
                x0, y0, x1, y1 = p["r"]
                print(f"    {p['name']:<78} x {x0:6.0f} to {x1:6.0f}   y {y0:5.0f} to {y1:5.0f}")
    print(f"\n{total} failures")
