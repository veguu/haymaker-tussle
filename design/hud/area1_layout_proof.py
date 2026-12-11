# HUD area 1 (the round's information): the layout proof for design/hud-area1-plan.md.
#
# Written 2026-12-11 from the sources only (the code as it is today, the mock, the owner's answers). It does not
# import or read any earlier check script. Run from the project root:
#   "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" design\hud\area1_layout_proof.py
# It writes design/hud/area1_layout_proof.txt beside itself.
#
# WHAT IT DOES
#   1. Reads every string it measures from the file that builds it today (bot names from Config/BotLooks.luau and the
#      rule in Core/BotLooks.luau, strip words from Core/HudLogic.luau, sign and toast words from the mock) and stops
#      if a string is no longer there.
#   2. Measures text with a real font file: Fredoka One from Roblox's own content folder. Lilita One (the owner's
#      pick) is not on this PC and is not one of Roblox's 43 built-in families, so Fredoka One (built in, the
#      fallback face) stands in; every pass is repeated with all widths +15% to show the margin.
#   3. Builds every situation from the game's own signals (phase x held x role x fighters standing x row setting x
#      open panel x who is looking x Roblox's player list x chat x signs x feed x countdown), lays out every piece
#      that can show (area 1, the interim controls, the developer readouts, Roblox's own UI) and checks every pair.
#
# TEST VALUES (not facts; the build reads the real ones live): Roblox's top bar 58 px, its left buttons 164 px on
# touch and 200 px on a computer, the chat window and the player list sizes, the stock touch buttons' corner.

import glob
import itertools
import os
import re
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "area1_layout_proof.txt")
lines_out = []


def say(s=""):
    lines_out.append(s)


def src(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def need(text, piece, where):
    if piece not in text:
        sys.exit(f"STOP: {where} no longer contains {piece!r}; re-read the source before trusting this proof")
    return piece


# ---------------------------------------------------------------- strings, from the lines that build them
botcfg = src("src/shared/Config/BotLooks.luau")
botcore = src("src/shared/Core/BotLooks.luau")
LOOKS = re.findall(r'Id = "(\w+)",?\s*\n?\s*Pieces', botcfg)
PATTERNS = re.findall(r'"([^"]+)"', re.search(r"Names = \{([^}]*)\}", botcfg).group(1))
need(botcore, "string.format(pattern, look.Id) .. (if round > 0 then ` {round + 1}` else \"\")", "Core/BotLooks.luau")
need(botcore, "local place, lap = index % #looks, index // #looks", "Core/BotLooks.luau")
assert len(LOOKS) == 8 and len(PATTERNS) == 3, (LOOKS, PATTERNS)


def bot_name(n):  # Core/BotLooks.deal
    index = n - 1
    place, lap = index % len(LOOKS), index // len(LOOKS)
    rnd = lap // len(PATTERNS)
    return PATTERNS[lap % len(PATTERNS)].replace("%s", LOOKS[place]) + (f" {rnd + 1}" if rnd > 0 else "")


BOTS = [bot_name(n) for n in range(1, 51)]  # Config/Admin MaxBots 50
dummy = src("src/server/Services/DummyService.luau")
TESTBOT = need(dummy, "TestBot1", "DummyService.luau")
hudlogic = src("src/shared/Core/HudLogic.luau")
W_NEXT = need(hudlogic, "NEXT ROUND", "HudLogic.luau")
W_OVER = need(hudlogic, "ROUND OVER", "HudLogic.luau")
W_FINAL = need(hudlogic, "FINAL TWO", "HudLogic.luau")
W_LAST = need(hudlogic, "LAST ONE", "HudLogic.luau")
W_STAND = need(hudlogic, "STANDING", "HudLogic.luau")
mock = src("design/style/hud_page/hud.src.html")
AFK_ON = need(mock, "AFK on. You'll sit out the next round.", "hud.src.html")
AFK_OFF = need(mock, "AFK off. You're in for the next round.", "hud.src.html")
TRAINING = need(mock, "TRAINING AREA", "hud.src.html")
LOBBY = need(mock, "LOBBY AREA", "hud.src.html")
tokens = src("src/shared/Tokens.luau")
FLOOR = int(re.search(r"Tokens\.textFloor = (\d+)", tokens).group(1))
gamecfg = src("src/shared/Config/GameConfig.luau")
MAXP = int(re.search(r"MaxPlayers = (\d+)", gamecfg).group(1))
PLAYERS = ["W" * 20, "Xx_DarkSlayer_9000_xX"[:20], "mmmmmmmmmmmmmmmmmmmm", "Aleksandra_Nowak2014", "iiiiiiiiiiiiiiiiiiii"]
YOU = "YOU"


# ---------------------------------------------------------------- the measuring font (a real file)
def load_font():
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions", "*", "content", "fonts")
    files = sorted(glob.glob(os.path.join(base, "FredokaOne-Regular.ttf")), key=os.path.getmtime)
    if not files:
        return None
    d = open(files[-1], "rb").read()
    n = struct.unpack(">H", d[4:6])[0]
    t = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack(">4sIII", d[12 + 16 * i : 28 + 16 * i])
        t[tag.decode()] = (off, ln)
    upm = struct.unpack(">H", d[t["head"][0] + 18 : t["head"][0] + 20])[0]
    asc, desc = struct.unpack(">hh", d[t["hhea"][0] + 4 : t["hhea"][0] + 8])
    nh = struct.unpack(">H", d[t["hhea"][0] + 34 : t["hhea"][0] + 36])[0]
    adv = [struct.unpack(">H", d[t["hmtx"][0] + 4 * i : t["hmtx"][0] + 4 * i + 2])[0] for i in range(nh)]
    co = t["cmap"][0]
    sub = None
    for i in range(struct.unpack(">H", d[co + 2 : co + 4])[0]):
        pid, eid, off = struct.unpack(">HHI", d[co + 4 + 8 * i : co + 12 + 8 * i])
        if struct.unpack(">H", d[co + off : co + off + 2])[0] == 4 and (pid, eid) in ((3, 1), (0, 3), (0, 4)):
            sub = co + off
    seg = struct.unpack(">H", d[sub + 6 : sub + 8])[0] // 2
    ends = struct.unpack(f">{seg}H", d[sub + 14 : sub + 14 + 2 * seg])
    p = sub + 16 + 2 * seg
    starts = struct.unpack(f">{seg}H", d[p : p + 2 * seg])
    deltas = struct.unpack(f">{seg}h", d[p + 2 * seg : p + 4 * seg])
    ro = p + 4 * seg
    ranges = struct.unpack(f">{seg}H", d[ro : ro + 2 * seg])

    def gid(c):
        for i in range(seg):
            if starts[i] <= c <= ends[i]:
                if ranges[i] == 0:
                    return (c + deltas[i]) & 0xFFFF
                q = ro + 2 * i + ranges[i] + 2 * (c - starts[i])
                g = struct.unpack(">H", d[q : q + 2])[0]
                return (g + deltas[i]) & 0xFFFF if g else 0
        return 0

    widths = {}
    for c in range(32, 127):
        g = gid(c)
        widths[chr(c)] = adv[min(g, nh - 1)] / upm
    return {"file": files[-1], "line": (asc - desc) / upm, "adv": widths, "widest": max(widths.values())}


FONT = load_font()
if FONT is None:
    sys.exit("STOP: FredokaOne-Regular.ttf not found in Roblox's content folder; there is no font to measure with")
WIDER = 1.0  # set to 1.15 for the second pass


def tw(text, size):
    """Width of `text` at Roblox TextSize `size`. Roblox's TextSize is the line height (this project measured 1.463 em
    for Oswald on 2026-11-16, the font's own table says 1.482), so the em is size / line."""
    em = size / FONT["line"]
    return sum(FONT["adv"].get(ch, FONT["widest"]) for ch in text) * em * WIDER


def cut(text, size, room):
    """What TextTruncate SplitWord leaves: (shown text, was it cut)."""
    if tw(text, size) <= room:
        return text, False
    for k in range(len(text) - 1, 0, -1):
        if tw(text[:k] + "...", size) <= room:
            return text[:k] + "...", True
    return "...", True


# ---------------------------------------------------------------- screens
# name, W, H, touch, safe left, safe right, safe bottom
SCREENS = [
    ("phone 667x375", 667, 375, True, 0, 0, 0),
    ("phone 844x390 notch", 844, 390, True, 47, 47, 21),
    ("tablet 1024x768 touch", 1024, 768, True, 0, 0, 0),
    ("window 1024x576", 1024, 576, False, 0, 0, 0),
    ("window 1280x720", 1280, 720, False, 0, 0, 0),
    ("window 1366x768", 1366, 768, False, 0, 0, 0),
    ("short window 1597x515", 1597, 515, False, 0, 0, 0),
    ("screen 1920x1080", 1920, 1080, False, 0, 0, 0),
    ("screen 2560x1440", 2560, 1440, False, 0, 0, 0),
]
TOPBAR = 58
EXTRA_BUTTONS = 0  # set to 80 for the wide-top-bar pass


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# text sizes in design units (TextSize at scale 1). Every one is checked against Tokens.textFloor.
FULL_TEXT = dict(strip=22, sign=20, signnum=25, small=16, toast=15, result=20, cardname=16, cardko=15, tab=15,
                 feed=18, bot=15, more=16)
PHONE_TEXT = dict(strip=17, sign=17, signnum=20, small=16, toast=15, result=16, cardko=16, feed=15, bot=15)


class Lay:
    """One situation on one screen: a list of named rectangles."""

    def __init__(self, scr, st):
        self.name, self.W, self.H, self.touch, self.sl, self.sr, self.sb = scr
        self.st = st
        self.r = []  # (name, kind, x0, y0, x1, y1)
        self.notes = []
        self.compact = self.H < 500
        self.s = 1.0 if self.compact else clamp(min(self.W / 1280, self.H / 720), 0.92, 1.5)
        self.si = clamp(min(self.W / 1280, (self.H - TOPBAR) / 720), 0.92, 1.35)  # the interim controls' own scale
        self.buttons = (164 if self.touch else 200) + EXTRA_BUTTONS

    def add(self, name, kind, x0, y0, x1, y1):
        self.r.append((name, kind, round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)))

    # ---- pieces that are not area 1
    def others(self):
        W, H, st, si = self.W, self.H, self.st, self.si
        self.add("Roblox top-bar buttons", "roblox", self.sl, 0, self.sl + self.buttons, TOPBAR)
        gh = H - TOPBAR  # the interim gui sits under the top bar (default insets)
        strip_h = 160 * si
        scy = TOPBAR + 0.36 * gh
        sx0 = self.sl + 12
        self.strip_bottom = scy + strip_h / 2
        self.strip_right = sx0 + 48 * si
        if st["panel"] == "none":
            self.add("interim strip", "interim", sx0, scy - strip_h / 2, self.strip_right, self.strip_bottom)
            by = TOPBAR + 0.92 * gh
            self.add("interim speed bar", "interim", W / 2 - 110 * si, by - 10 * si, W / 2 + 110 * si, by)
            if st["viewer"] != "player":
                self.add("dev: meter and move lines", "dev", W / 2 - 190 * si, by - 48 * si, W / 2 + 190 * si, by - 10 * si)
                bcy = TOPBAR + 0.42 * gh
                self.add("dev: Bloodlust", "dev", W - self.sr - 12 - 190, bcy - 75, W - self.sr - 12, bcy + 75)
        else:
            self.add("interim strip", "interim", sx0, scy - strip_h / 2, self.strip_right, self.strip_bottom)
            pw, ph = (532, 282) if st["panel"] == "kits" else (300, 234)
            ps = max(min(si, (gh - 24) / 282, (W - (12 + 48 * si + 8) * 2) / pw), 0.1)
            top = TOPBAR + gh / 2 - 282 * ps / 2
            self.add(f"interim {st['panel']} panel", "modal", W / 2 - pw * ps / 2, top, W / 2 + pw * ps / 2, top + ph * ps)
        # Roblox's chat
        self.chat = None
        if self.touch:
            if (not self.compact) or st["chat"] == "open":  # a small touch screen starts with chat closed
                cw, ch = (0.42 * W, 0.45 * gh) if self.compact else (min(0.33 * W, 420), 250)
                self.chat = (self.sl + 8, TOPBAR + 4, self.sl + 8 + cw, TOPBAR + 4 + ch)
        else:  # a computer: moved to the lower left, its height set so it clears the interim strip
            hs = clamp((H - 8 - (self.strip_bottom + 8) - 46) / 290, 0.5, 1.0)
            cw, ch = min(0.33 * W, 420, W / 2 - 190 * si - 16), 290 * hs
            self.chat = (8, H - 8 - ch, 8 + cw, H - 8)
        admin_open = st["viewer"] == "admin panel open"
        if self.chat and not admin_open:
            self.add("Roblox chat" if self.touch else "Roblox chat (moved)", "roblox", *self.chat)
        if self.touch:
            self.add("Roblox thumbstick zone", "roblox", self.sl, H * 0.55, self.sl + 0.3 * W, H - self.sb)
            self.add("Roblox jump and move buttons", "roblox", W - self.sr - 270, H - self.sb - 215, W - self.sr, H - self.sb)
        if st["list"] == "kept" and st["panel"] == "none":
            if (not self.compact) or st["chat"] == "open":  # on a small touch screen it opens only when asked
                self.add("Roblox player list", "roblox", W - self.sr - 208, TOPBAR + 4, W - self.sr - 8, TOPBAR + 4 + (200 if self.compact else 300))
        if st["viewer"] != "player" and not self.touch:
            k = min(1.3, (H * 0.75 - 16) / 560, (W * 0.3 - 16) / 380)
            if admin_open:
                self.add("admin panel", "modal", 16, H - 16 - 560 * k, 16 + 380 * k, H - 16)
            else:  # the plan moves the opener: right of the strip, just above the chat window
                top = self.chat[1] - 8 - 38 * k
                self.add("admin opener (moved)", "dev", self.strip_right + 8, top, self.strip_right + 8 + 132 * k, top + 38 * k)
            # the plan moves the two debug labels to the lower right corner
            self.add("dev: move readout (moved)", "dev", W - 16 - 340, H - 16 - 28, W - 16, H - 16)
            self.add("dev: feel mark (moved)", "dev", W - 16 - 220, H - 52 - 30, W - 16, H - 52)

    # ---- area 1
    def area(self):
        W, H, st, s = self.W, self.H, self.st, self.s
        T = PHONE_TEXT if self.compact else FULL_TEXT
        left_edge = self.sl + self.buttons + (4 if self.compact else 8)
        right_edge = W - self.sr - 8
        feed_col = 100 if self.compact else 0
        half = min(W / 2 - left_edge, right_edge - feed_col - W / 2)
        self.half = half
        self.span = (left_edge, right_edge - feed_col)
        phase, n = st["phase"], st["alive"]
        in_round = phase in ("Starting", "Fighting", "RoundOver")
        panel = st["panel"] != "none"
        cx = W / 2
        # the band: the strip or the row, never both
        strip_text = None
        if phase == "IntCount":
            strip_text = "PAUSED" if st["held"] else f"{W_NEXT} 0:15"
        elif phase == "IntIdle" and st["held"]:
            strip_text = "PAUSED"
        elif phase == "Fighting" and not st["row"]:
            strip_text = W_FINAL if n == 2 else W_LAST if n <= 1 else f"{n} / {max(n, st['total'])} {W_STAND}"
        elif phase == "Fighting" and self.compact and n > self.phone_heads():
            strip_text = f"{n} / {max(n, st['total'])} {W_STAND}"
        if strip_text:
            hh, pad = (32, 36) if self.compact else (40 * s, 50 * s)
            w = tw(strip_text, T["strip"] * s) + pad
            cx, room = self.place(w)
            if w > room:
                self.notes.append(("strip wider than the free band", strip_text, round(w), round(room)))
            cy = 29 if self.compact else 30 * s
            self.add("top strip", "hud", cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2)
        elif in_round and st["row"] and n >= 1 and not (self.compact and n > self.phone_heads()):
            self.row(n, T)
        cx = W / 2
        row_bottom = 54 if self.compact else max(TOPBAR, 57 * s)
        if panel:
            return  # with a panel open only the band stays; signs, feed and the countdown are hidden
        # sign slots
        if st["signs"] == "max":
            if self.compact:
                x0, x1 = cx - half, cx + half
                if self.chat:
                    x0 = max(x0, self.chat[2] + 8)
                    x1 = right_edge - feed_col
                widest = max(tw(AFK_ON, T["toast"]), tw(AFK_OFF, T["toast"])) + 30
                two = widest > (x1 - x0)
                if two and widest / 2 + 30 > (x1 - x0):
                    self.notes.append(("toast does not fit even on two lines", round(widest), round(x1 - x0)))
                self.add("sign slot", "hud", x0, 62, x1, 62 + (47 if two else 30))
            else:
                sw = 320 * s
                for i in range(3):
                    top = row_bottom + 4 * s + i * 37.33 * s
                    self.add(f"sign slot {i + 1}", "hud", cx - sw / 2, top, cx + sw / 2, top + 33.33 * s)
        # feed
        if st["feed"] and in_round:
            if self.compact:
                rows = 1 if st["list"] == "kept" else 2
                self.add("feed (pictures)", "hud", right_edge - 92, 8, right_edge, 8 + 38 * rows + 4 * (rows - 1))
            else:
                x1 = right_edge - 4
                if st["list"] == "kept":
                    x1 = W - self.sr - 208 - 8
                x0 = cx + 160 * s + 12 * s
                room = x1 - x0
                self.feed_room = room
                top = row_bottom + 6 * s
                self.add("feed (lettering)", "hud", x0, top, x1, top + 4 * 22 * s + 3 * 6 * s)
        # countdown number, or TUSSLE!
        if st["big"] == "number":
            self.add("countdown number", "centre", cx - 0.125 * H, H / 2 - 0.185 * H, cx + 0.125 * H, H / 2 + 0.185 * H)
        elif st["big"] == "tussle":
            self.add("TUSSLE!", "centre", cx - 0.43 * H, H / 2 - 0.11 * H, cx + 0.43 * H, H / 2 + 0.11 * H)

    def place(self, width):
        """Where a band piece of this width is centred, and the room it has: the screen's middle when it fits there,
        otherwise the middle of the free span between Roblox's buttons and the right edge (or the phone's feed)."""
        if width <= 2 * self.half + 0.5:
            return self.W / 2, 2 * self.half
        return (self.span[0] + self.span[1]) / 2, self.span[1] - self.span[0]

    def phone_heads(self):
        return max(5, int((self.span[1] - self.span[0]) // 33)) if 2 * self.half < 5 * 33 else max(5, int(2 * self.half // 33))

    def row(self, n, T):
        s = self.s
        half, cx = self.half, self.W / 2
        if self.compact:
            if n <= 5:
                cx, room = self.place(5 * 62 + 20)
                half = room / 2
                w = min(62, (2 * half - 20) / 5)
                x = n * w + (n - 1) * 5
                self.add("row: count cards", "hud", cx - x / 2, 9, cx + x / 2, 49)
                if tw("24", T["cardko"]) > w - 30 - 12:
                    self.notes.append(("phone card too narrow for two digits", round(w)))
            else:
                cx, room = self.place(n * 33)
                pitch = min(34, room / n)
                r = 0.42 * pitch
                self.add("row: head shots", "hud", cx - (n - 1) * pitch / 2 - r, 29 - 1.62 * r, cx + (n - 1) * pitch / 2 + r, 29 + r)
            return
        if n <= 5:
            gap = 10.67 * s
            cx, room = self.place(5 * 108 * s + 4 * gap)
            half = room / 2
            w = clamp((2 * half - 4 * gap) / 5, 108 * s, 172 * s)
            x = n * w + (n - 1) * gap
            if 5 * w + 4 * gap > 2 * half + 0.5:
                self.notes.append(("five cards wider than the free band", round(5 * w + 4 * gap), round(2 * half)))
            self.add("row: cards", "hud", cx - x / 2, 32 * s - 20.67 * s - 8.67 * s, cx + x / 2, 32 * s + 20.67 * s)
            self.card_room = w - 12 * s - 29.8 * s - 4 * s - 6 * s
            return
        cx, room = self.place(n * 26 * s)  # off the screen's middle only when 26-unit heads do not fit there
        half = room / 2
        shown, pitch = n, min(42.67 * s, 2 * half / n)
        if pitch < 26 * s:  # too many to read: as many as fit at 26 units, then "+N" on a plate two heads wide
            shown = int(2 * half // (26 * s)) - 2
            pitch = 26 * s
            left = cx - (shown + 2) * pitch / 2  # the heads and the plate are centred together
            self.add("row: +N plate", "hud", left + shown * pitch + 2, 30 * s - 11 * s, left + (shown + 2) * pitch - 2, 30 * s + 11 * s)
            cx -= pitch
            if tw(f"+{n - shown}", T["more"] * s) > 2 * pitch - 8:
                self.notes.append(("+N does not fit its plate", n - shown))
        r = 0.42 * pitch
        if tw("24", T["tab"] * s) + 6 * s > pitch - 2:
            self.notes.append(("knockout tab wider than a head's pitch", round(pitch, 1)))
        self.add("row: head shots", "hud", cx - (shown - 1) * pitch / 2 - r, 30 * s - 1.62 * r, cx + (shown - 1) * pitch / 2 + r, 30 * s + r + 9 * s)
        self.shown = shown


def overlap(a, b):
    return a[2] < b[4] - 0.5 and b[2] < a[4] - 0.5 and a[3] < b[5] - 0.5 and b[3] < a[5] - 0.5


def situations(scr):
    touch, compact = scr[3], scr[2] < 500
    for phase in ("off", "IntIdle", "IntCount", "Starting", "Fighting", "RoundOver"):
        alive_list = {"Starting": [(25, 25), (5, 5), (2, 2)],
                      "Fighting": [(75, 75), (51, 51), (26, 51), (25, 25), (18, 25), (17, 25), (11, 25), (10, 25),
                                   (6, 25), (5, 25), (4, 25), (3, 25), (2, 25), (1, 25)],
                      "RoundOver": [(1, 25), (0, 25), (14, 25), (3, 75)]}.get(phase, [(0, 0)])
        for held in ((False, True) if phase != "off" else (False,)):
            for alive, total in alive_list:
                for rowon in ((True, False) if phase in ("Starting", "Fighting", "RoundOver") else (True,)):
                    for panel in ("none", "kits", "settings"):
                        for viewer in (("player",) if touch else ("player", "staff", "admin panel open")):
                            for lst in ("off", "kept"):
                                for chat in (("closed", "open") if compact else ("open",)):
                                    for signs in ("none", "max"):
                                        for feed in ((False, True) if phase in ("Fighting", "RoundOver") else (False,)):
                                            bigs = {"Starting": ("none", "number"), "Fighting": ("none", "tussle")}.get(phase, ("none",))
                                            for big in bigs:
                                                if held and big != "none":
                                                    continue  # a held countdown shows no number (CountdownEnd is nil)
                                                yield dict(phase=phase, held=held, alive=alive, total=total, row=rowon,
                                                           panel=panel, viewer=viewer, list=lst, chat=chat,
                                                           signs=signs, feed=feed, big=big)


def check(scr):
    W, H = scr[1], scr[2]
    seen, faults, existing, notes, crossings = set(), {"off": {}, "kept": {}}, {}, {}, {}
    count = 0
    band = (0.35 * H, 0.80 * H)
    worst = None
    for st in situations(scr):
        count += 1
        lay = Lay(scr, st)
        lay.others()
        lay.area()
        key = tuple(lay.r)
        for nt in lay.notes:
            notes.setdefault(nt, st)
        if key in seen:
            continue
        seen.add(key)
        if worst is None or len(lay.r) > len(worst.r):
            worst = lay
        for a, b in itertools.combinations(lay.r, 2):
            if not overlap(a, b):
                continue
            kinds = {a[1], b[1]}
            mine = "hud" in kinds or "centre" in kinds or "(moved)" in a[0] or "(moved)" in b[0]
            if "centre" in kinds and not ({"hud", "interim"} & kinds):
                # the countdown number and TUSSLE! are lettering in the middle of the screen for about a second, by
                # the owner's word; they take no input. Crossing Roblox's own windows or a developer piece is listed.
                crossings.setdefault((a[0], b[0]), st)
                continue
            if a[1] == "modal" or b[1] == "modal":
                # a panel is the only thing looked at while it is open; only area-1 pieces left showing must clear it
                other = b if a[1] == "modal" else a
                if other[1] not in ("hud", "centre"):
                    continue
            (faults[st["list"]] if mine else existing).setdefault((a[0], b[0]), (st, a, b))
        for x in lay.r:
            if x[1] == "hud":
                if x[5] > band[0] + 0.5 and x[3] < band[1] - 0.5:
                    faults[st["list"]].setdefault((x[0], "the character band"), (st, x, ("band", "", 0, band[0], W, band[1])))
                if x[2] < scr[4] - 0.5 or x[4] > W - scr[5] + 0.5 or x[3] < -0.5 or x[5] > H - scr[6] + 0.5:
                    faults[st["list"]].setdefault((x[0], "off the screen or in a notch"), (st, x, x))
            if x[1] == "centre" and (x[2] < 8 or x[4] > W - 8):
                faults[st["list"]].setdefault((x[0], "wider than the screen"), (st, x, x))
    return count, len(seen), faults, existing, notes, crossings


def names_report(scr):
    lay = Lay(scr, dict(phase="Fighting", held=False, alive=5, total=25, row=True, panel="none", viewer="player",
                        list="off", chat="open", signs="none", feed=True, big="none"))
    lay.others()
    lay.area()
    if lay.compact:
        return "phone: cards carry a picture and a count, the feed is pictures: no name is printed, so none is cut"
    s = lay.s
    out = []
    room = lay.card_room
    stripped = [b[4:] if b.startswith("BOT ") else b for b in BOTS[:24]] + [TESTBOT]
    cuts = [n for n in stripped if cut(n, FULL_TEXT["cardname"] * s, room)[1]]
    cuts50 = [n for n in [b[4:] for b in BOTS] if cut(n, FULL_TEXT["cardname"] * s, room)[1]]
    out.append(f"card name room {room:.0f} px at TextSize {FULL_TEXT['cardname'] * s:.1f}: bot names cut {len(cuts)} of 25 in a normal round"
               f" ({', '.join(cuts) or 'none'}); {len(cuts50)} of 50 at the admin's cap")
    for p in PLAYERS:
        shown, was = cut(p, FULL_TEXT["cardname"] * s, room)
        out.append(f"    card: {p!r} -> {shown!r}" + ("" if was else " (whole)"))
    for lst in ("off", "kept"):
        lay.st["list"] = lst
        lay.r = []
        lay.others()
        lay.area()
        fr = lay.feed_room
        ko = tw(" KO ", FULL_TEXT["feed"] * s)
        each = (fr - ko) / 2
        whole = [b for b in BOTS[:24] + [TESTBOT] if not cut(b, FULL_TEXT["feed"] * s, each)[1]]
        out.append(f"feed, player list {lst}: line room {fr:.0f} px, {each:.0f} px a name: {len(whole)} of 25 real bot names whole")
        for p in PLAYERS[:2] + [BOTS[11]]:
            shown, was = cut(p, FULL_TEXT["feed"] * s, each)
            out.append(f"    feed: {p!r} -> {shown!r}" + ("" if was else " (whole)"))
    return "\n".join(out)


def text_floor():
    bad = [(k, v) for k, v in list(FULL_TEXT.items()) + list(PHONE_TEXT.items()) if v < FLOOR]
    return bad


def run(label):
    say("=" * 110)
    say(label)
    say("=" * 110)
    total_f = total_k = 0
    for scr in SCREENS:
        count, distinct, faults, existing, notes, crossings = check(scr)
        only_kept = {k: v for k, v in faults["kept"].items() if k not in faults["off"]}
        total_f += len(faults["off"]) + len(notes)
        total_k += len(only_kept)
        say(f"{scr[0]:<24} situations {count:>6}  distinct layouts {distinct:>5}  FAULTS {len(faults['off']):>3}  fit notes {len(notes):>2}"
            f"  more faults if Roblox's player list is kept {len(only_kept):>2}  existing overlaps {len(existing):>2}  accepted crossings {len(crossings):>2}")
        for (a, b), (st, ra, rb) in sorted(faults["off"].items()):
            say(f"    FAULT {a}  x  {b}")
            say(f"          {ra[2:]} against {rb[2:]}   first seen in {st}")
        for (a, b), (st, ra, rb) in sorted(only_kept.items()):
            say(f"    LIST KEPT {a}  x  {b}   {ra[2:]} against {rb[2:]}")
        for (a, b), st in sorted(crossings.items()):
            say(f"    crossing {a}  x  {b}   (lettering in the middle for about a second; listed, not a fault)")
        for nt, st in notes.items():
            say(f"    FIT   {nt}   first seen in phase {st['phase']}, {st['alive']} standing")
        for (a, b), (st, ra, rb) in sorted(existing.items()):
            say(f"    today {a}  x  {b}   (neither is an area-1 piece; listed, not counted)")
    say(f"TOTAL in this pass: {total_f} faults and fit notes with Roblox's player list off (the plan's recommendation);"
        f" {total_k} more if it is kept")
    say()
    return total_f, total_k


say("HUD area 1: layout proof. Made by design/hud/area1_layout_proof.py; do not edit by hand.")
say(f"Measuring font: {FONT['file']}")
say(f"  line height {FONT['line']:.3f} em (hhea ascender minus descender), so a TextSize of 15 is an em of {15 / FONT['line']:.1f}")
say(f"Strings read from the code today: {len(BOTS)} bot names, patterns {PATTERNS}, looks {LOOKS}")
say(f"  a normal round's longest: {max(BOTS[:24], key=len)!r} ({len(max(BOTS[:24], key=len))} characters);"
    f" within the admin's 50: {max(BOTS, key=len)!r} ({len(max(BOTS, key=len))})")
say(f"  strip words: {W_NEXT!r}, {W_STAND!r}, {W_FINAL!r}, {W_LAST!r}, {W_OVER!r} (Core/HudLogic.luau); MaxPlayers {MAXP}")
say(f"  toasts and signs (the mock, hud.src.html): {AFK_ON!r}, {AFK_OFF!r}, {TRAINING!r}, {LOBBY!r}")
say(f"Tokens.textFloor = {FLOOR}. Text sizes under it: {text_floor() or 'none'}")
say(f"  full layout {FULL_TEXT}")
say(f"  phone layout {PHONE_TEXT}")
say()
t1 = run("PASS 1: test values as written (top-bar buttons 164 px touch / 200 px computer), widths as measured")
WIDER = 1.15
t2 = run("PASS 2: every text 15% wider (in case Lilita One is wider than the stand-in)")
WIDER = 1.0
EXTRA_BUTTONS = 80
t3 = run("PASS 3: Roblox's top-bar buttons 80 px wider (244 px touch / 280 px computer)")
EXTRA_BUTTONS = 0

say("=" * 110)
say("NAMES: what is printed whole and what is cut (pass 1 widths)")
say("=" * 110)
for scr in SCREENS:
    say(scr[0])
    say("  " + names_report(scr).replace("\n", "\n  "))
say()
say("=" * 110)
say("SIGN WORDS: width at the size they are printed, against the slot")
say("=" * 110)
for scr in (SCREENS[0], SCREENS[3], SCREENS[4], SCREENS[7]):
    lay = Lay(scr, dict(phase="off", held=False, alive=0, total=0, row=True, panel="none", viewer="player", list="off",
                        chat="closed", signs="none", feed=False, big="none"))
    lay.others()
    lay.area()
    T, s = (PHONE_TEXT, 1.0) if lay.compact else (FULL_TEXT, lay.s)
    slot = 2 * lay.half if lay.compact else 320 * s
    say(f"{scr[0]}: slot {slot:.0f} px")
    words = [(AFK_ON, "toast", 30), (AFK_OFF, "toast", 30), (TRAINING, "small", 50), (LOBBY, "small", 50),
             ("5 LEFT", "sign", 70), ("FINAL 2", "sign", 70), (W_OVER, "result", 50), ("W" * 20 + " WINS", "result", 90),
             (BOTS[11] + " WINS", "result", 90), ("YOU WIN", "result", 90), ("PAUSED", "strip", 50),
             (f"{W_NEXT} 0:15", "strip", 50), (f"75 / 75 {W_STAND}", "strip", 50)]
    for text, role, pad in words:
        w = tw(text, T[role] * s) + pad * (1 if lay.compact else s)
        say(f"    {text!r:<48} {role:<7} {w:6.0f} px  {'fits' if w <= slot else 'CUT or wrapped: see the plan'}")
say()
say("=" * 110)
say("THE SMALLEST SCREEN, the fullest situation: every rectangle (x0, y0, x1, y1 in screen px)")
say("=" * 110)
for scr in (SCREENS[0], SCREENS[4]):
    best = None
    for st in situations(scr):
        lay = Lay(scr, st)
        lay.others()
        lay.area()
        if best is None or len(lay.r) > len(best.r):
            best = lay
    say(f"{scr[0]}: {best.st}")
    for name, kind, x0, y0, x1, y1 in best.r:
        say(f"    {name:<34} {kind:<8} {x0:>7} {y0:>7} {x1:>7} {y1:>7}   {x1 - x0:>6.0f} x {y1 - y0:<6.0f}")
    say(f"    the character band (kept clear): y {0.35 * scr[2]:.0f} to {0.80 * scr[2]:.0f}")
say()
say("WHAT THIS PROOF DOES NOT COVER: see section 3 of design/hud-area1-plan.md.")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines_out) + "\n")
print(f"wrote {OUT}: (list off, extra if kept) pass 1 = {t1}, pass 2 = {t2}, pass 3 = {t3}")
