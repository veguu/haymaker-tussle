# HUD area 1 (the round's information): the layout proof for design/hud-area1-plan.md.
#
# Written fresh on 2026-12-11 from the plan's sources (the code, the owner-reviewed mock, the inventory and research in
# design/hud/area1_sources). Fixed in place the same day on the owner's word ("Fix it") and his answers: Roblox's player
# list is OFF from Starting to RoundOver and back on in the lobby; every bot name is printed whole, "BOT " included;
# 3-2-1 and TUSSLE! are leaned images and are shown to fighters only; the ADMIN opener stands beside the interim strip.
# The plates are candy slabs since the owner's "Yes, all four" (design/ui-style-plan.md, 2026-12-11): every plate's box
# is unchanged, its lip is inside the box, and a 3-unit ink outline is drawn OUTSIDE it on all four sides. The old glass
# plate's hard shadow dropped 5 px under the box is gone. Every plate is measured with its outline.
# Added 2026-12-11 on the owner's answer to Q11 ("Design them here"), plan sections 5.9 and 5.10: the OUT card (a slate
# slab in the state slot: your crossed picture, OUT, a dot and your place to three digits) and the knockout callout
# (plateless, first in the passing slot: the victim's picture, KO and the name, or KO xN for several in one batch).
# The slab's lip and outline were checked against the real module: Core/CandyLook.luau:44 (Lip = 5 units) and :47
# (Outline = 3 units), Ui/Candy.luau:159-163 (the outline is a UIStroke on the lip frame, outside the box).
# Run:
#   "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -I design/hud/area1_check.py > design/hud/area1_check.txt
#
# WHAT IT DOES. It builds every situation the server can publish (phase and its moments, clock, who you are, how many
# stand, the fighters' row switch, signs, feed, staff readouts, the width of Roblox's own buttons, the larger-text
# setting, an opened chat on touch screens, Roblox's player list back on in the lobby), places every piece of area 1 by
# the plan's rules and every other thing on screen from its code, and reports a fault for: two things that overlap, a
# piece off the screen or outside the device's safe area, lettering under its floor, a picture under its floor, words
# that do not fit their plate.
#
# WHAT EVERY NUMBER RESTS ON (read 2026-12-11, cited in the plan):
#   strings      src/shared/Core/HudLogic.luau (strip words), Config/BotLooks.luau + Core/BotLooks.luau (bot names),
#                DummyService.luau:1376 ("TestBot1"), hud.src.html:1273 (the AFK sentences, no code sends them),
#                QuestService.luau:165-166 (the round-end quest notes)
#   round size   GameConfig Round.MaxPlayers 25, BotFill 25; Config/Admin MaxBots 50; RoundService.AdminSpawn has no
#                MaxPlayers check: at most 75 can stand (25 players + 50 bots)
#   other UI     InterimHud.Spec + InterimHudController (strip, speed bar, readouts, Bloodlust), AdminController opener
#   mock sizes   design/style/hud_page/hud.src.html (1920 x 1080 stage; phone page 844 x 390)
#
# WHAT IS ASSUMED, NOT MEASURED (each is a Studio step in the plan; change the constant and rerun):
#   FONT         measured from the real Lilita One (design/hud/fonts/LilitaOne-Regular.ttf, Google Fonts, OFL),
#                downloaded on the owner's word 2026-12-11. Until then a stand-in (Roblox's FredokaOne + 5 %) was used;
#                it was 8-21 % wider than Lilita One, so every fit it passed still fits.
#   TOPBAR 58    Roblox's reserved top space; BUTTONS 164 / 200 / 260 px for Roblox's own buttons at the left
#   CHAT         the moved chat window's box on a computer; the opened chat's box on touch
#   LIST         the size of Roblox's player list, and that it is open on every screen that is not a phone
#   FIGHTER      where your own fighter stands in the plain game view (its head at 46 % of the height)
#   LATER AREAS  the bottom 38 % of the screen is kept for the moves, ultimate and the other later areas

import glob, math, os, re, struct, sys

# ------------------------------------------------------------------ the font (real Lilita One, see above)
def find_font():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "LilitaOne-Regular.ttf")
    if not os.path.isfile(path):
        sys.exit("FAULT: no font file at %s" % path)
    return path

def read_font(path):
    d = open(path, "rb").read()
    n = struct.unpack(">H", d[4:6])[0]
    tab = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack(">4sLLL", d[12 + 16 * i:28 + 16 * i])
        tab[tag.decode()] = (off, ln)
    upm = struct.unpack(">H", d[tab["head"][0] + 18:tab["head"][0] + 20])[0]
    hh = tab["hhea"][0]
    asc, desc = struct.unpack(">hh", d[hh + 4:hh + 8])
    nhm = struct.unpack(">H", d[hh + 34:hh + 36])[0]
    o2 = tab["OS/2"][0]
    ver = struct.unpack(">H", d[o2:o2 + 2])[0]
    cap = struct.unpack(">h", d[o2 + 88:o2 + 90])[0] if ver >= 2 else int(0.7 * upm)
    hm = tab["hmtx"][0]
    adv = [struct.unpack(">H", d[hm + 4 * i:hm + 4 * i + 2])[0] for i in range(nhm)]
    cm = tab["cmap"][0]
    nt = struct.unpack(">H", d[cm + 2:cm + 4])[0]
    sub = None
    for i in range(nt):
        pid, eid, off = struct.unpack(">HHL", d[cm + 4 + 8 * i:cm + 12 + 8 * i])
        if struct.unpack(">H", d[cm + off:cm + off + 2])[0] == 4 and (pid, eid) in ((3, 1), (0, 3), (0, 4)):
            sub = cm + off
    if sub is None:
        sys.exit("FAULT: the font has no format-4 character map")
    segx2 = struct.unpack(">H", d[sub + 6:sub + 8])[0]
    seg = segx2 // 2
    ends = struct.unpack(">%dH" % seg, d[sub + 14:sub + 14 + segx2])
    p = sub + 16 + segx2
    starts = struct.unpack(">%dH" % seg, d[p:p + segx2]); p += segx2
    deltas = struct.unpack(">%dh" % seg, d[p:p + segx2]); p += segx2
    ropos = p
    ros = struct.unpack(">%dH" % seg, d[p:p + segx2])
    def gid(ch):
        c = ord(ch)
        for i in range(seg):
            if starts[i] <= c <= ends[i]:
                if ros[i] == 0:
                    return (c + deltas[i]) & 0xFFFF
                q = ropos + 2 * i + ros[i] + 2 * (c - starts[i])
                g = struct.unpack(">H", d[q:q + 2])[0]
                return (g + deltas[i]) & 0xFFFF if g else 0
        return 0
    def advance(ch):
        g = gid(ch)
        return adv[g if g < nhm else nhm - 1] / upm
    return {"adv": advance, "cap": cap / upm, "line": (asc - desc) / upm, "upm": upm}

FONT_PATH = find_font()
FONT = read_font(FONT_PATH)
MARGIN = 1.0           # the real font is measured, so nothing is added
SPACING = 0.01         # the mock's letter-spacing on the glass skin (hud.src.html:431-432), in em
CAP = FONT["cap"]

_ADV, _BASE, _FIT = {}, {}, {}
def adv(c):
    if c not in _ADV:
        _ADV[c] = FONT["adv"](c)
    return _ADV[c]

def tw(s, em):
    """Drawn width of `s` at an em of `em` px (the mock's sizes are CSS font sizes = em)."""
    if s not in _BASE:
        _BASE[s] = sum(adv(c) + SPACING for c in s) * MARGIN
    return _BASE[s] * em

WIDEST = max("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_", key=adv)
DOTS = "..."           # the cut mark: three full stops, which every face and the letter sheet have

# ------------------------------------------------------------------ strings, copied from the code that builds them
BOT_PATTERNS = ["BOT %s", "BOT %s Junior", "BOT Old %s"]                          # Config/BotLooks.luau:78
BOT_LOOKS = ["Rook", "Spike", "Dock", "Granite", "Hush", "Cloud", "Ace", "Champ"]  # Config/BotLooks.luau:16-40

def bot_name(n):  # Core/BotLooks.deal, lines 17-33
    index = max(int(n), 1) - 1
    place, lap = index % len(BOT_LOOKS), index // len(BOT_LOOKS)
    pattern = BOT_PATTERNS[lap % len(BOT_PATTERNS)]
    rnd = lap // len(BOT_PATTERNS)
    return pattern % BOT_LOOKS[place] + ((" %d" % (rnd + 1)) if rnd > 0 else "")

BOT_NAMES = [bot_name(n) for n in range(1, 51)]            # Config/Admin MaxBots = 50
TEST_BOT = "TestBot1"                                      # DummyService.luau:1376
WORST_PLAYER = WIDEST * 20                                 # a display name at its 20-character worst
TYPICAL_PLAYERS = ["Kairo", "xX_Shadow_Xx", "builderman", "CoolKid2015", "ImNotARobot_99"]
def is_bot(name):                                          # a name the game built itself: it must never lose a letter
    return name.startswith("BOT ") or name == TEST_BOT

STRIP_NEXT = "NEXT ROUND"        # HudLogic.luau:67
STRIP_STANDING = "STANDING"      # HudLogic.luau:81
STRIP_FINAL = "FINAL TWO"        # HudLogic.luau:81
STRIP_LAST = "LAST ONE"          # HudLogic.luau:81
STRIP_OVER = "ROUND OVER"        # HudLogic.luau:76
AFK_ON = "AFK on. You'll sit out the next round."      # hud.src.html:1273 (the mock; no code sends a toast)
AFK_OFF = "AFK off. You're in for the next round."     # hud.src.html:1273
QUEST_ONE = "Quest done  \u00b7  claim it at the board"            # QuestService.luau:165
QUEST_MANY = "10 quests done  \u00b7  claim them at the board"     # QuestService.luau:166, at two digits
AREA_TRAINING, AREA_LOBBY = "TRAINING AREA", "LOBBY AREA"   # hud.src.html:1274, 1319
ARENA_CLOSING, SPECTATING = "ARENA CLOSING", "SPECTATING"   # hud.src.html:1200, 1319 (both reserved: no live signal)

def ordinal(n):                  # English ordinals: 1st 2nd 3rd 4th, 11th 12th 13th, 21st, 101st, 111th
    if 10 <= n % 100 <= 20:
        return "%dth" % n
    return "%d%s" % (n, {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

OUT_WORD = "OUT"                 # plan 5.9: the card's word; the dot between it and the place is a drawn dot, not a character
KO_WORD = "KO"                   # plan 5.10: the feed's own verb (plan 5.4)
WORST_PLACE = max((ordinal(n) for n in range(2, 1000)), key=lambda t: tw(t, 1.0))   # places to three digits (Total has no ceiling)
WORST_KO_COUNT = "KO x74"        # the count form: at most 74 can go out to one fighter (75 standing)
CALLOUT_CAP_WIDE = 0.30          # plan 5.10: the callout is at most 30 % of the screen's width on a wide screen
CALLOUT_CAP_PHONE = 0.50         # and half the safe width on a phone

MAX_STANDING = 75   # 25 players (Round.MaxPlayers) + 50 bots (Admin.MaxBots): RoundService.AdminSpawn, lines 653-680
MAX_TOTAL = 999     # Total never shrinks in a round and AdminSpawn can be repeated: three digits are measured

# ------------------------------------------------------------------ screens
# (name, W, H, touch, safe left, safe right, safe bottom)
SCREENS = [
    ("phone 667x375", 667, 375, True, 0, 0, 0),
    ("phone 844x390 notch", 844, 390, True, 59, 59, 21),   # Roblox's own GetInsetArea example: 59 / 59 / 21
    ("tablet 1024x768 touch", 1024, 768, True, 0, 0, 0),
    ("computer 1280x720", 1280, 720, False, 0, 0, 0),
    ("computer 1920x1080", 1920, 1080, False, 0, 0, 0),
    ("short window 1190x536", 1190, 536, False, 0, 0, 0),  # the window the owner judged a 32 px row "TOO small" in
]
TOPBAR = 58                      # ASSUMED: read live from GuiService.TopbarInset in the build
BUTTONS = [164, 200, 260]        # ASSUMED widths of Roblox's own buttons (164 is the docs' one example)
FIGHTER_TOP = 0.46               # ASSUMED: your fighter's head, as a share of the height
LATER_TOP = 0.62                 # the later areas' room starts here
def outline(k, phone):           # a candy slab's ink outline, outside the plate's box: 3 units at 1280 x 720
    return 3.0 * k if phone else 4.5 * k           # = 4.5 px on the 1920 stage; 3 px on the phone page
LIP = 7.5                        # a slab's lip, inside the box: 5 units at 1280 x 720 = 7.5 px on the 1920 stage
LEAN = math.tan(math.radians(13))  # the arena's lean (hud.src.html: plates 13 degrees); 3-2-1 and TUSSLE! are leaned images

def is_phone(W, H, touch):       # Roblox's own "small touch screen" test (CoreScripts ViewportUtil.lua:72-75)
    return touch and (H < 500 or W < 700)

# floors
EM_FLOOR_PHONE = 12.0    # the mock's phone rule: "No lettering under 12 px" (hud.src.html:634)
EM_FLOOR_WIDE = 13.0
HEAD_FLOOR_WIDE = 36.0   # the owner called about 32 px "TOO small" (HANDOFF 3525); the accepted fix drew 36.5
HEAD_FLOOR_PHONE = 24.0  # the mock's phone row is 27.7 px at 844 x 390 (hud.src.html:1395)
BIG_HEAD_FLOOR = 36.0    # the last five on a phone
TAB_FLOOR = 20.0         # a knockout tab whose digit is at least 12.4 px

# ------------------------------------------------------------------ rectangles and faults
class Scene:
    def __init__(self, label):
        self.label, self.rects, self.faults = label, [], []
    def add(self, name, x0, y0, x1, y1, group="area1", solid=True):
        self.rects.append((name, x0, y0, x1, y1, group, solid))
    def fault(self, text):
        self.faults.append(text)

def overlap(a, b, slack=0.5):
    return a[1] < b[3] - slack and b[1] < a[3] - slack and a[2] < b[4] - slack and b[2] < a[4] - slack

def check(scene, W, H, sl, sr, sb):
    r = scene.rects
    for i in range(len(r)):
        a = r[i]
        if a[5] == "area1":
            if a[1] < sl - 0.5 or a[3] > W - sr + 0.5 or a[2] < -0.5 or a[4] > H - sb + 0.5:
                scene.fault("%s leaves the safe screen (%.0f,%.0f)-(%.0f,%.0f)" % (a[0], a[1], a[2], a[3], a[4]))
        for j in range(i + 1, len(r)):
            b = r[j]
            if a[5] != "area1" and b[5] != "area1":
                continue                       # two things that are not this area's are not this proof's business
            if not (a[6] and b[6]):
                # the countdown number is allowed over your held fighter and nothing else
                if "your fighter" in (a[0] + b[0]):
                    continue
            if overlap(a, b):
                scene.fault("%s overlaps %s" % (a[0], b[0]))

# ------------------------------------------------------------------ the plan's rules
def scale_wide(W, H):            # plates and lettering on computers and tablets (plan 5.1)
    return max(0.8, min(W / 1920.0, H / 1080.0, 1.5))

def scale_phone(W, H):           # the mock's phone page is 844 x 390 (plan 5.1)
    return max(0.9, min(W / 844.0, H / 390.0, 1.15))

def plate_fit(scene, what, text_w, plate_w, pad):
    if text_w > plate_w - 2 * pad + 0.5:
        scene.fault("%s: its words (%.0f px) do not fit its plate (%.0f px inside)" % (what, text_w, plate_w - 2 * pad))

def face_fit(scene, what, em, plate_h, k, phone, lines=1):
    """A slab's words stand on its face, which is the plate less its lip: the capitals must fit there with 2 px to spare."""
    face = plate_h - (5.0 if phone else LIP) * k
    need = (lines - 1) * em * 1.15 + CAP * em + 4
    if need > face + 0.5:
        scene.fault("%s: its words (%.0f px tall) do not fit the slab's face (%.0f px)" % (what, need, face))

def em_ok(scene, what, em, floor):
    if em < floor - 0.05:
        scene.fault("%s: lettering %.1f px is under the %.0f px floor" % (what, em, floor))

def band_room(W, sl, sr, buttons):
    """Width free in Roblox's top bar for a piece centred on the screen."""
    left = sl + buttons + 12
    return max(0.0, 2 * (W / 2.0 - left))

def fit_name(name, room, em, floor):
    """The one name rule (plan 5.1): shrink to the floor, then cut whole characters and end in three dots."""
    key = (name, round(room, 1), round(em, 2), round(floor, 2))
    if key not in _FIT:
        _FIT[key] = _fit_name(name, room, em, floor)
    return _FIT[key]

def _fit_name(name, room, em, floor):
    e = em
    while e > floor and tw(name, e) > room:
        e = max(floor, e - 0.5)
    if tw(name, e) <= room:
        return name, e
    cut = name
    while len(cut) > 1 and tw(cut + DOTS, e) > room:
        cut = cut[:-1]
    if tw(cut + DOTS, e) > room or len(cut) < 3:
        return None, e
    return cut + DOTS, e

def count_words(n):
    return STRIP_FINAL if n == 2 else STRIP_LAST if n <= 1 else "%d / %d %s" % (n, MAX_TOTAL, STRIP_STANDING)

def strip(scene, words, W, H, k, buttons, sl, sr, phone, cx_under, under):
    """A top-strip banner (plan 5.2): in Roblox's bar when it fits beside the buttons, under the bar when not."""
    if words in (STRIP_FINAL, STRIP_LAST, STRIP_OVER):
        w, h, fs = (190, 32, 15) if phone else (300, 56, 25)
    elif STRIP_STANDING in words:
        w, h, fs = (246, 32, 15) if phone else (420, 56, 25)
    else:
        w, h, fs = (246, 32, 15) if phone else (440, 60, 27)
    pw, ph = w * k, h * k
    em = fs * 1.04 * k
    o = outline(k, phone)
    em_ok(scene, "strip '%s'" % words, em, EM_FLOOR_PHONE if phone else EM_FLOOR_WIDE)
    lean = ph * 0.42 / 2             # kept as side padding: the slab's round corners need less than the old slant did
    plate_fit(scene, "strip '%s'" % words, tw(words, em), pw, lean + 8 * k)
    face_fit(scene, "strip '%s'" % words, em, ph, k, phone)
    if under or pw + 2 * o > band_room(W, sl, sr, buttons):
        cy, cx = TOPBAR + 4 + o + ph / 2, cx_under
    else:
        cy, cx = max((24 if phone else 54) * k, ph / 2 + o + 2), W / 2.0
    scene.add("strip '%s'" % words, cx - pw / 2 - o, cy - ph / 2 - o, cx + pw / 2 + o, cy + ph / 2 + o)
    return cy + ph / 2 + o

def row_wide(scene, n, W, H, k, buttons, sl, sr, names, big_text):
    """The fighters' row on a computer or tablet (plan 5.3). Returns its bottom."""
    room_in = min(max(1150 * k, 0.6 * W), band_room(W, sl, sr, buttons))
    room_under = W - sl - sr - 48
    if n <= 5:
        h = max(62 * k, 51.0)
        gap = 16 * k
        head = 2 * 0.36 * h
        inner = (9 + 6 + 9) * k + head
        # The cards' width is set once, when the cards form: the mock's 186, widened (all cards alike, up to 250) by
        # what the longest name on them needs to print whole at the 13 px floor. In the bar when that fits beside
        # Roblox's buttons, under the bar when it does not.
        need = max([tw(nm, EM_FLOOR_WIDE) for nm in names[:n]] or [0.0]) + 1.0
        w = min(max(186 * k, need + inner), 250 * k)
        total = n * w + (n - 1) * gap
        crown = 13 * k + 3
        if total + 2 * outline(k, False) <= room_in:
            cy = max(48 * k, h / 2 + crown + 2)
            where = ""
        else:
            cy = TOPBAR + 6 + crown + h / 2
            where = ", under the bar"
            if total + 2 * outline(k, False) > room_under:      # the cards narrow to what there is
                total = room_under - 2 * outline(k, False)
                w = (total - (n - 1) * gap) / n
                if w < 150 * k:
                    scene.fault("row: %d cards would be %.0f px wide, under %.0f" % (n, w, 150 * k))
        o = outline(k, False)
        scene.add("row (%d cards, %.0f px each%s)" % (n, w, where),
                  W / 2 - total / 2 - o, cy - h / 2 - crown, W / 2 + total / 2 + o, cy + h / 2 + o)
        if head < HEAD_FLOOR_WIDE - 0.05:
            scene.fault("row: a card's picture is %.1f px, under the %.0f px floor" % (head, HEAD_FLOOR_WIDE))
        col = w - inner
        em_name = max(19.3 * k, EM_FLOOR_WIDE) * big_text
        em_ko = max(15.5 * k, EM_FLOOR_WIDE) * big_text
        if em_name + 3 * k + em_ko > h - LIP * k - 2:      # the two lines stand on the card's face, above its lip
            scene.fault("row: a card's two lines (%.0f px) are taller than the card" % (em_name + 3 * k + em_ko))
        plate_fit(scene, "card knockouts", tw("%d KO" % (MAX_TOTAL - 1), em_ko), col, 0)
        for name in names[:n]:
            # the larger-text setting never costs a name a letter: it shrinks back to the 13 px floor before any cut
            fitted, em = fit_name(name, col, em_name, EM_FLOOR_WIDE)
            if fitted is None:
                scene.fault("row: no part of '%s' fits a card" % name)
            elif is_bot(name) and fitted != name:
                scene.fault("row: the bot name '%s' is cut on a card (%s)" % (name, fitted))
        return cy + h / 2 + o
    pitch_floor = HEAD_FLOOR_WIDE / 0.84
    pitch_max = max(64 * k, pitch_floor)
    shown, more = n, 0
    if n * pitch_floor <= room_in:
        pitch, under = min(pitch_max, room_in / n), False
    elif n * pitch_floor <= room_under:
        pitch, under = min(pitch_max, room_under / n), True
    else:
        pitch, under = pitch_floor, True
        shown = int(room_under // pitch_floor) - 1
        more = n - shown
    rad = 0.42 * pitch
    head = 2 * rad
    slots = shown + (1 if more else 0)
    if head < HEAD_FLOOR_WIDE - 0.05:
        scene.fault("row: heads are %.1f px, under the %.0f px floor" % (head, HEAD_FLOOR_WIDE))
    tab = max(0.8 * rad, TAB_FLOOR)
    em_ok(scene, "knockout tab", 0.62 * tab, 12.0)
    plate_fit(scene, "knockout tab", tw("74", 0.62 * tab), tab, 1.0)
    if 0.72 * rad + tab / 2 - rad > (pitch - head) - 1.0:
        scene.fault("row: a knockout tab reaches the next head (pitch %.1f)" % pitch)
    crown = 0.62 * rad + 3
    cy = (TOPBAR + 6 + crown + rad) if under else max(43 * k, rad + crown + 2)
    half = slots * pitch / 2.0
    bottom = cy + 0.72 * rad + tab / 2
    scene.add("row (%d heads%s%s)" % (shown, ", +%d" % more if more else "", ", under the bar" if under else ""),
              W / 2 - half, cy - rad - crown, W / 2 + half + (0.72 * rad + tab / 2 - rad), bottom)
    if more:
        em_ok(scene, "+N tab", 0.5 * head, EM_FLOOR_WIDE)
        plate_fit(scene, "+N tab", tw("+%d" % more, 0.5 * head), pitch, 0)
    return bottom

def row_phone(scene, n, W, H, kp, buttons, sl, sr, counting):
    """The row on a phone (plan 5.3): heads while they fit beside Roblox's buttons, the standing count until then.
    `counting` is False during Starting, when the owner wants no strip: then a row that cannot fit shows nothing."""
    room = band_room(W, sl, sr, buttons)
    if n <= 5:
        pitch = min(56 * kp, room / n)
        if 0.84 * pitch >= BIG_HEAD_FLOOR:           # the last five, big, in the bar
            rad = 0.42 * pitch
            tab = max(0.8 * rad, TAB_FLOOR)
            crown = 0.62 * rad + 3
            cy = max(26.0, rad + crown + 2)
            half = n * pitch / 2.0
            bottom = cy + 0.72 * rad + tab / 2
            em_ok(scene, "knockout tab", 0.62 * tab, 12.0)
            if 0.72 * rad + tab / 2 - rad > (pitch - 2 * rad) - 0.5:
                scene.fault("phone row: a knockout tab reaches the next head")
            scene.add("row (%d big heads)" % n, W / 2 - half, cy - rad - crown,
                      W / 2 + half + (0.72 * rad + tab / 2 - rad), bottom)
            return bottom
    pitch = 33 * kp
    fits = int(min(330 * kp, room) // pitch)
    if n <= fits:
        rad = 0.42 * pitch
        if 2 * rad < HEAD_FLOOR_PHONE - 0.05:
            scene.fault("phone row: heads are %.1f px, under %.0f" % (2 * rad, HEAD_FLOOR_PHONE))
        crown = 0.62 * rad + 3
        cy = max(26.0, rad + crown + 2)
        half = n * pitch / 2.0
        scene.add("row (%d heads)" % n, W / 2 - half, cy - rad - crown, W / 2 + half, cy + rad + 2)
        return cy + rad + 2
    if not counting:
        return TOPBAR
    return strip(scene, count_words(n), W, H, kp, buttons, sl, sr, True, W / 2.0, False)

# ---- signs
SIGNS = {  # name: (words, plate w, plate h, mock font size, number block, kind)  sizes on the 1920 stage
    "5 LEFT": ("LEFT", 300, 50, 25, "5", "call"),
    "FINAL 2": ("FINAL", 320, 50, 25, "2", "call"),
    "ARENA CLOSING (reserved)": ("! " + ARENA_CLOSING, 300, 42, 20, None, "call"),
    "TRAINING AREA": (AREA_TRAINING, 280, 42, 20, None, "area"),
    "LOBBY AREA": (AREA_LOBBY, 240, 42, 20, None, "area"),
    "AFK on": (AFK_ON, 0, 40, 16, None, "toast"),
    "AFK off": (AFK_OFF, 0, 40, 16, None, "toast"),
    "quest note": (QUEST_MANY, 0, 40, 16, None, "toast"),
    "SPECTATING (reserved)": (SPECTATING, 250, 42, 20, None, "state"),
    "PAUSED": ("PAUSED", 200, 42, 20, None, "state"),
    "ENDS IN": ("ENDS IN 15:00", 280, 42, 20, None, "state"),
    "OUT card": (OUT_WORD, 300, 56, 25, None, "state"),                     # plan 5.9 (its own box: out_card_box)
}
CALLOUTS = {  # plan 5.10: name -> the victim's name, or None for the count form (several in one batch)
    "callout worst name": WIDEST * 20,
    "callout longest bot": "BOT Granite Junior 2",
    "callout short name": "Kairo",
    "callout count": None,
}
ORDER = {"callout": -1, "call": 0, "area": 1, "toast": 2}
def kind_of(name):
    return "callout" if name in CALLOUTS else SIGNS[name][5]
PHONE_SIGN = 0.72   # the mock's phone ARENA CLOSING is 216 x 30 against 300 x 42 (hud.src.html:1396)

def shown_signs(names, calling):
    """The sign rule (plan 5.5): one state slot (PAUSED before ENDS IN before SPECTATING) and one passing sign at a
    time, the rest wait their turn; while a big call is up, passing signs wait too."""
    states = [n for n in names if kind_of(n) == "state"]
    passing = sorted([n for n in names if kind_of(n) != "state"], key=lambda n: ORDER[kind_of(n)])
    out = []
    # the OUT card has the state slot for its three seconds (plan 5.9); PAUSED or ENDS IN returns after it
    for pick in ("OUT card", "PAUSED", "ENDS IN", "SPECTATING (reserved)"):
        if pick in states:
            out.append(pick)
            break
    # a callout never waits (plan 5.10): while a big call is up its line goes to the feed instead
    if passing and not calling:
        out.append(passing[0])
    return out

def two_lines(words):
    mid, best = len(words) / 2.0, None
    for i, c in enumerate(words):
        if c == " " and (best is None or abs(i - mid) < abs(best - mid)):
            best = i
    return [words[:best], words[best + 1:]]

def out_card_box(scene, k, phone):
    """The OUT card (plan 5.9): a slate slab holding your crossed picture, OUT, a drawn dot and your place, the place
    1.25 times the word. Game words and numbers: the larger-text setting does not change it."""
    words, w, h, fs, num, kind = SIGNS["OUT card"]
    s = (PHONE_SIGN * k) if phone else k
    em = fs * 1.04 * s
    floor = EM_FLOOR_PHONE if phone else EM_FLOOR_WIDE
    if em < floor:
        s *= floor / em
        em = floor
    lip = (5.0 if phone else LIP) * s
    pic = max(24.0, 0.62 * h * s)                    # your head picture, never under the feed picture's 24 px
    ph = max(h * s, pic + lip + 6)                   # the picture stands on the face with 3 px above and below
    em_place = 1.25 * em
    lean = h * s * 0.42 / 2
    gap = 8 * s
    content = pic + gap + tw(OUT_WORD, em) + gap + 0.28 * em + gap + tw(WORST_PLACE, em_place)
    pw = max(w * s, content + 2 * lean + 20 * s)
    o = 3.0 * s if phone else 4.5 * s
    if scene is not None:
        em_ok(scene, "OUT card", em, floor)
        if pic < 24.0 - 0.05:
            scene.fault("OUT card: its picture is %.1f px, under 24" % pic)
        if CAP * em_place + 4 > ph - lip + 0.5:
            scene.fault("OUT card: the place (%.0f px tall) does not fit the slab's face (%.0f px)" % (CAP * em_place + 4, ph - lip))
        plate_fit(scene, "OUT card", content, pw, lean + 10 * s)
    return pw + 2 * o, ph + 2 * o

def callout_cap(W, sl, sr, phone):
    return CALLOUT_CAP_PHONE * (W - sl - sr) if phone else CALLOUT_CAP_WIDE * W

def callout_box(scene, name, k, phone, big_text, room):
    """The knockout callout (plan 5.10): no plate. The victim's crossed picture, KO and the name, fitted as one line
    like a feed line: it shrinks together to the floor, then a player's name is cut and a bot's is not; where the
    name cannot be printed the callout is the picture and KO alone and the line stays in the feed. Several victims in
    one batch: up to four pictures and "KO xN" (the names are in the feed). Returns (w, h, form)."""
    floor = EM_FLOOR_PHONE if phone else EM_FLOOR_WIDE
    em_game = max((17 if phone else 30) * k, floor)          # KO is a game word: larger text does not change it
    pic = max(24.0, (26 if phone else 44) * k)
    gap = (5 if phone else 8) * k
    victim = CALLOUTS[name]
    em_ok(scene, "callout", em_game, floor)
    if victim is None:
        words = tw(WORST_KO_COUNT, em_game)
        for pics in (4, 3, 2, 1):
            wdt = pics * pic + (pics - 1) * 4 + gap + words
            if wdt <= room + 0.5:
                return wdt, max(pic + 6, CAP * em_game + 2 * em_game / 9 + 4), "count form, %d pictures" % pics
        scene.fault("callout: the count form (%.0f px) does not fit its room (%.0f px)" % (wdt, room))
        return wdt, pic + 6, "count form"
    e = em_game * big_text                                   # a name follows the larger-text setting, then shrinks back
    while True:
        need = pic + gap + tw(KO_WORD, min(e, em_game)) + gap + tw(victim, e)
        if need <= room:
            return need, max(pic + 6, CAP * e + 2 * e / 9 + 4), "whole name at %.1f px" % e
        if e <= floor:
            break
        e = max(floor, e - 0.5)
    fixed = pic + gap + tw(KO_WORD, floor) + gap
    if not is_bot(victim):
        fitted, _ = fit_name(victim, room - fixed, floor, floor)
        if fitted is not None:
            return fixed + tw(fitted, floor), pic + 6, "cut to '%s'" % fitted
    wdt = pic + gap + tw(KO_WORD, em_game)                   # the picture form: the name stays in the feed
    if wdt > room + 0.5:
        scene.fault("callout: not even its picture form (%.0f px) fits its room (%.0f px)" % (wdt, room))
    return wdt, pic + 6, "picture form"

def sign_box(name, k, phone, big_text, room=1e9):
    if name == "OUT card":
        return out_card_box(None, k, phone)
    words, w, h, fs, num, kind = SIGNS[name]
    s = (PHONE_SIGN * k) if phone else k
    em = fs * 1.04 * s
    floor = EM_FLOOR_PHONE if phone else EM_FLOOR_WIDE
    if em < floor:              # a sign's lettering never goes under the floor: the plate grows with it
        s *= floor / em
        em = floor
    ph = h * s
    lines = [words]
    if kind == "toast":         # sentences follow Roblox's larger-text setting; on a phone they take two lines
        em *= big_text
        ph *= big_text
        if phone or tw(words, em) + 2 * (h * s * 0.42 / 2) + 20 * s > room:
            lines = two_lines(words)
            ph *= 1.7
    lean = h * s * 0.42 / 2
    text_w = max(tw(l, em) for l in lines)
    if num:
        nw = len(num) * em * 1.25 * 0.72 + 26 * s
        pw = max(w * s, text_w + nw + 2 * lean + 20 * s)
    else:
        pw = max(w * s, text_w + 2 * lean + 20 * s)
    o = 3.0 * s if phone else 4.5 * s          # the slab's outline, outside the box on every side
    need = (len(lines) - 1) * em * 1.15 + CAP * em + 4 + (5.0 if phone else LIP) * s
    ph = max(ph, need)                         # a slab is never shorter than its words plus its lip
    return pw + 2 * o, ph + 2 * o

def sign_stack(scene, names, top, k, phone, cx, half_room, big_text, cap=1e9):
    y = top + (3 if phone else 10 * k)
    for i, name in enumerate(names):
        if name in CALLOUTS:
            pw, ph, form = callout_box(scene, name, k, phone, big_text, min(cap, 2 * half_room))
            scene.add("%s (%s, slot %d)" % (name, form, i + 1), cx - pw / 2, y, cx + pw / 2, y + ph)
            y += ph + (3 if phone else 9 * k)
            continue
        if name == "OUT card":
            out_card_box(scene, k, phone)
        pw, ph = sign_box(name, k, phone, big_text, 2 * half_room)
        if pw / 2 > half_room + 0.5:
            scene.fault("sign '%s' (%.0f px) is wider than its room (%.0f px)" % (name, pw, 2 * half_room))
        scene.add("sign '%s' (slot %d)" % (name, i + 1), cx - pw / 2, y, cx + pw / 2, y + ph)
        y += ph + (3 if phone else 9 * k)
    return y

_WS = {}
def widest_sign(k, phone, big_text):
    key = (k, phone, big_text)
    if key not in _WS:
        _WS[key] = max(sign_box(n, k, phone, big_text)[0] for n in SIGNS)
    return _WS[key]

# ---- feed
def picture_line_w(pic, em):
    return pic * 2 + tw("FELL", em) + 12

def fit_line(a, verb, b, room, em, gap):
    """One feed line (plan 5.4). The whole line shrinks together, half a pixel at a time, to the 13 px floor. If it
    still does not fit, the names the game built (bots) keep every letter and a player's name is cut into what is left.
    Returns (width, em) or None when the line must be drawn in the picture form."""
    e = em
    while True:
        vw = tw(verb, e)
        need = tw(a, e) + gap + vw + ((gap + tw(b, e)) if b else 0.0)
        if need <= room:
            return need, e
        if e <= EM_FLOOR_WIDE:
            break
        e = max(EM_FLOOR_WIDE, e - 0.5)
    names = [nm for nm in (a, b) if nm]
    fixed = sum(tw(nm, e) for nm in names if is_bot(nm))
    loose = [nm for nm in names if not is_bot(nm)]
    rest = room - vw - gap * len(names) - fixed
    if not loose or rest <= 0:
        return None                      # a bot's name would lose letters: the picture form
    used, share = 0.0, rest / len(loose)
    if len(loose) == 2:                  # the shorter name takes what it needs, the longer one the remainder
        short = min(tw(loose[0], e), tw(loose[1], e))
        share_long = rest - min(short, rest / 2.0)
        for nm in loose:
            f, _ = fit_name(nm, share_long if tw(nm, e) > short else rest / 2.0, e, e)
            if f is None:
                return None
            used += tw(f, e)
    else:
        f, _ = fit_name(loose[0], share, e, e)
        if f is None:
            return None
        used = tw(f, e)
    return fixed + used + vw + gap * len(names), e

def feed_wide(scene, lines, k, x_edge, top, room, big_text):
    """The knockout feed on a computer or tablet (plan 5.4): lettering only, newest on top, four lines at most.
    A line that cannot be printed by the line rule is drawn in the picture form instead."""
    em = max(19.8 * k, EM_FLOOR_WIDE) * big_text
    pitch = em + 10 * k
    gap = 5 * k
    pic = max(24.0, 30 * k)
    pw = picture_line_w(pic, em)
    widest = 0.0
    if pw > room + 0.5:
        scene.fault("feed: not even the picture form (%.0f px) fits its room (%.0f px)" % (pw, room))
    for a, verb, b in lines:
        got = fit_line(a, verb, b, room, em, gap)
        lw = pw if got is None else got[0]
        if got is None:
            pitch = max(pitch, pic + 6)
        widest = max(widest, lw)
    if not lines:
        return
    hgt = len(lines) * pitch
    scene.add("feed (%d lines)" % len(lines), x_edge - widest, top, x_edge, top + hgt)

def feed_pictures(scene, count, x_right, top, pic, em, floor):
    em_ok(scene, "picture feed word", em, floor)
    if tw("BOT", em) > pic + 8:
        scene.fault("picture feed: BOT (%.0f px) is wider than its picture" % tw("BOT", em))
    if count:
        scene.add("feed (%d picture lines)" % count, x_right - picture_line_w(pic, em), top, x_right, top + count * (pic + 6))

# ---- everything that is not area 1, placed from its code
def list_width(W):               # ASSUMED size of Roblox's player list (its code is packed; plan 8)
    return max(180.0, 0.16 * W) + 8

def others(scene, W, H, touch, phone, sl, sr, staff, in_round, list_on, buttons, chat_open):
    Hg, Wg = H - TOPBAR, W - sl - sr
    s = max(0.92, min(Wg / 1280.0, Hg / 720.0, 1.35))                      # InterimHud.scaleFor
    scene.add("Roblox's buttons", sl, 0, sl + buttons, TOPBAR, "roblox")
    cy = TOPBAR + 0.36 * Hg                                                 # InterimHudController.luau:74-83
    scene.add("interim strip", sl + 12, cy - 80 * s, sl + 12 + 48 * s, cy + 80 * s, "interim")
    by = TOPBAR + 0.92 * Hg                                                 # Spec.Bar
    scene.add("speed bar", W / 2 - 110 * s, by - 10 * s - 5, W / 2 + 110 * s, by + 5, "interim")
    blood = None
    if staff:
        scene.add("developer readouts", W / 2 - 190 * s, by - 58 * s, W / 2 + 190 * s, by - 10 * s, "staff")
        # the plan moves the Studio move readout and the feel-mark toast into this stack (plan 7)
        scene.add("move readout / feel mark (moved, one slot)", W / 2 - 170, by - 58 * s - 34, W / 2 + 170, by - 58 * s - 6, "staff")
        # the ADMIN opener: beside the interim strip, its bottom level with the strip's (plan 7, the owner's answer e)
        ox = sl + 12 + 48 * s + 8
        scene.add("ADMIN opener (beside the interim strip)", ox, cy + 80 * s - 50, ox + 172, cy + 80 * s, "staff")
        if not (phone and chat_open):                                       # plan 7: hidden on a phone under an open chat
            ly = TOPBAR + 0.42 * Hg                                         # InterimHudController.luau:699-702
            blood = (W - sr - 12 - 190, ly - 75, W - sr - 12, ly + 75)
            scene.add("Bloodlust readout", blood[0], blood[1], blood[2], blood[3], "staff")
    if in_round:                                                            # ASSUMED until shot in Studio
        scene.add("your fighter", W / 2 - 0.10 * H, FIGHTER_TOP * H, W / 2 + 0.10 * H, 0.82 * H, "world")
    scene.add("later areas (bottom)", 0, LATER_TOP * H, W, H, "later")
    chat_right = None
    if not touch:
        cw, ch = min(480.0, 0.36 * W), 0.30 * H                             # ASSUMED size of the moved chat window
        scene.add("Roblox chat (moved, lower left)", 8, H - 8 - ch, 8 + cw, H - 8, "roblox")
    elif chat_open:                                                         # touch: Roblox's own place, top left
        chat_right = sl + 8 + 0.40 * Wg
        scene.add("Roblox chat (opened by the player)", sl + 8, TOPBAR + 4, chat_right, TOPBAR + 4 + 0.42 * Hg, "roblox")
    list_left = None
    if list_on:      # the owner's answer b: off from Starting to RoundOver, back on in the lobby (Intermission)
        list_left = W - sr - list_width(W)
        scene.add("Roblox player list (lobby only)", list_left, TOPBAR + 4, W - sr - 8, TOPBAR + 4 + 0.45 * H, "roblox")
    return s, blood, chat_right, list_left

# ------------------------------------------------------------------ one situation
def build(screen, buttons, staff, big_text, sit):
    name, W, H, touch, sl, sr, sb = screen
    phone = is_phone(W, H, touch)
    k = scale_phone(W, H) if phone else scale_wide(W, H)
    list_on = (not phone) and sit["phase"] == "Intermission"     # ASSUMED open on computers and tablets, never on a phone
    sc = Scene("%s | buttons %d | %s | text x%.1f | list %s | %s" % (
        name, buttons, "staff" if staff else "player", big_text, "on" if list_on else "off", sit["label"]))
    chat_open = touch and sit.get("chat", False)
    s_interim, blood, chat_right, list_left = others(sc, W, H, touch, phone, sl, sr, staff, sit["you"] == "fighter",
                                                     list_on, buttons, chat_open)
    calling = bool(sit.get("tussle") or sit.get("winner"))
    pic = 24 * k if phone else max(24.0, 30 * k)
    em_pic = max(12 * k, EM_FLOOR_PHONE) if phone else max(15 * k, EM_FLOOR_WIDE)
    pic_col = picture_line_w(pic, em_pic)

    # --- the centre column: where signs and calls stand, and how wide they may be
    # the column starts 8 px to the right of the interim strip of buttons, so a wide call can never reach it (plan 5.1)
    span_l, span_r = sl + 12.0 + 48 * s_interim + 8, W - sr - 12.0
    if blood:
        span_r = min(span_r, blood[0] - 8)
    if list_left is not None:      # in the lobby the list is back: the centre column ends 8 px short of it
        span_r = min(span_r, list_left - 8)
    if chat_open:
        span_l = chat_right + 8
        span_r = min(span_r, W - sr - 10 - pic_col - 8)
        cx = (span_l + span_r) / 2.0
    else:
        cx = W / 2.0
    half_room = min(cx - span_l, span_r - cx)

    # --- the top piece: the row, or the strip
    top = TOPBAR
    piece = sit["piece"]
    words = sit.get("words")
    if piece == "row" and chat_open:           # an opened chat on a touch screen: the row gives way to the count
        if sit["phase"] == "Starting":
            piece = "none"
        else:
            piece, words = "strip", count_words(sit["n"])
    if piece == "strip":
        top = strip(sc, words, W, H, k, buttons, sl, sr, phone, cx, chat_open and not phone)
    elif piece == "row":
        if phone:
            top = row_phone(sc, sit["n"], W, H, k, buttons, sl, sr, sit["phase"] != "Starting")
        else:
            top = row_wide(sc, sit["n"], W, H, k, buttons, sl, sr, sit["names"], big_text)
    top = max(top, TOPBAR)

    # --- where the feed's lines end (settled before the calls)
    feed_em = max(19.8 * k, EM_FLOOR_WIDE) * big_text
    ftop = top + 8 * k
    feed_x1 = W - sr - 28 * k
    if blood and not phone and not chat_open:
        if ftop + 4 * max(feed_em + 10 * k, pic + 6) > blood[1] - 4:     # four lines would reach the staff readout
            feed_x1 = blood[0] - 8
            half_room = min(half_room, feed_x1 - picture_line_w(pic, feed_em) - 16 * k - cx)

    # --- signs
    signs = shown_signs(sit["signs"], calling)
    if phone and top > TOPBAR + 0.5 and len(signs) > 1:
        # On a phone whose top piece stands under the bar there is one sign slot, not two (plan 5.5): the passing
        # sign has it for its short life and the state sign steps aside, then returns.
        # The OUT card is the exception (plan 5.9): it keeps the one slot for its three seconds and the passing sign waits.
        signs = signs[:1] if signs[0] == "OUT card" else signs[-1:]
    sign_stack(sc, signs, top, k, phone, cx, half_room, big_text, callout_cap(W, sl, sr, phone))
    state_bottom = top
    for r in sc.rects:
        if r[0].startswith(("sign 'PAUSED'", "sign 'ENDS IN'", "sign 'SPECTATING", "sign 'OUT card'")):
            state_bottom = max(state_bottom, r[4])

    # --- the big pieces, in the band between the top pieces and your fighter's head
    band_top = state_bottom + 6
    band_bottom = FIGHTER_TOP * H - 4
    band = band_bottom - band_top
    call_half = 0.0
    wide_cap = (0.86 if phone else 0.56) * (W - sl - sr)
    if sit.get("tussle"):
        t1 = tw("TUSSLE!", 1.0) + 0.06 + CAP * LEAN        # seven leaned letter images: the lean adds to the width
        sin4 = math.sin(math.radians(4))
        per_em = CAP + 0.16 + sin4 * t1
        em = min(0.202 * H, (min(wide_cap, 2 * half_room) - 12) / t1, (band - sin4 * 12) / per_em)
        if em < 0.11 * H:
            sc.fault("TUSSLE!: only %.0f px of letter (%.0f %% of the height) fits its band" % (em, 100 * em / H))
        ww = t1 * em + 12
        hh = per_em * em + sin4 * 12
        cy = band_top + band / 2
        sc.add("TUSSLE!", cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
        call_half = ww / 2
    if sit.get("winner"):
        who = sit["winner"]
        if who == "YOU":
            t1 = tw("YOU WIN!", 1.0)
            em = min(0.16 * H, min(wide_cap, 2 * half_room) / t1, band / (CAP + 0.16))
            if em < 0.09 * H:
                sc.fault("YOU WIN!: only %.0f px of letter fits its band" % em)
            ww, hh = t1 * em, (CAP + 0.16) * em
            cy = band_top + band / 2
            sc.add("YOU WIN!", cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
            call_half = ww / 2
        else:
            em_n, em_w = 0.075 * H, 0.13 * H
            natural = 1.3 * em_n + 0.25 * em_n + (CAP + 0.16) * em_w
            room = min((0.86 if phone else 0.5) * (W - sl - sr), 2 * half_room)
            f = min(1.0, band / natural, room / tw("WINS!", em_w))
            em_n, em_w = em_n * f, em_w * f
            em_ok(sc, "winner's name", em_n, 14.0 if phone else 16.0)
            p = 1.3 * em_n
            # the name shrinks to its floor before any letter is cut; its picture keeps its size
            fitted, em_fit = fit_name(who, room - p - 0.4 * em_n, em_n, 14.0 if phone else 16.0)
            if fitted is None:
                sc.fault("winner: '%s' cannot be cut to fit" % who)
                fitted = who[:3]
            elif is_bot(who) and fitted != who:
                sc.fault("winner: the bot name '%s' is cut (%s)" % (who, fitted))
            ww = max(p + 0.4 * em_n + tw(fitted, em_fit), tw("WINS!", em_w))
            if ww > room + 0.5:
                sc.fault("winner call is wider than its room")
            hh = natural * f
            cy = band_top + band / 2
            sc.add("winner call", cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
            call_half = ww / 2
    if sit.get("count"):
        em = 0.36 * H
        dw, dh = (adv("0") + CAP * LEAN) * em * MARGIN, CAP * em    # a leaned image: the lean adds to its width
        o = 0.03 * em
        cy = 0.46 * H
        sc.add("countdown %s" % sit["count"], W / 2 - dw / 2 - o, cy - dh / 2 - o, W / 2 + dw / 2 + o, cy + dh / 2 + 2 * o,
               "area1", solid=False)

    # --- the feed
    if sit["feed"]:
        if phone:
            feed_pictures(sc, min(2, len(sit["feed"])), W - sr - 10, 8, pic, em_pic, EM_FLOOR_PHONE)
        elif chat_open:
            feed_pictures(sc, min(4, len(sit["feed"])), W - sr - 10, TOPBAR + 8, pic, em_pic, EM_FLOOR_WIDE)
        else:
            # the feed's edge is settled once: short of the widest sign, of the callout's widest and of a big call
            reserve = max(widest_sign(k, False, big_text) / 2, callout_cap(W, sl, sr, False) / 2, call_half) + 16 * k
            feed_wide(sc, sit["feed"], k, feed_x1, ftop, feed_x1 - (W / 2 + reserve), big_text)
    check(sc, W, H, sl, sr, sb)
    return sc

# ------------------------------------------------------------------ the situations, from what the server can publish
FEEDS = {
    "no feed": [],
    "feed 1": [(WORST_PLAYER, "KO", WORST_PLAYER)],
    "feed 4 worst": [(WORST_PLAYER, "KO", WORST_PLAYER), ("BOT Granite Junior 2", "KO", WORST_PLAYER),
                     (WORST_PLAYER, "FELL", None), (WORST_PLAYER, "LEFT", None)],
    "feed 4 bots": [("BOT Granite Junior", "KO", "BOT Old Granite"), ("BOT Champ Junior 2", "KO", "BOT Granite Junior 2"),
                    ("BOT Granite Junior 2", "FELL", None), (TEST_BOT, "LEFT", None)],
}
LONG_BOTS = sorted(BOT_NAMES, key=lambda nm: -tw(nm, 1.0))[:5]
SHORT_NAMES = ["Kairo", "BOT Rook", "BOT Ace", "Zed", TEST_BOT]
EDGES = (1, 2, 5, 6, 10, 11, 17, 18, 25, 26, 51, 75)   # counts at which a rule switches on some screen

def situations(touch):
    out = []
    worst = [WORST_PLAYER, WORST_PLAYER, "BOT Granite Junior 2", TEST_BOT, "BOT Old Granite 2"]
    chats = [False, True] if touch else [False]
    watchers = ("knocked out", "lobby", "afk", "training", "late joiner")
    lobby_signs = [[], ["AFK on"], ["AFK off"], ["TRAINING AREA"], ["LOBBY AREA"], ["quest note"], ["PAUSED"],
                   ["TRAINING AREA", "AFK on"], ["PAUSED", "AFK on", "LOBBY AREA", "quest note"]]
    # A. Intermission. CountdownEnd nil (too few ready, or held): nothing on top. CountdownEnd set: the clock.
    for you in ("lobby", "afk", "training"):
        for signs in lobby_signs:
            for chat in chats:
                tail = ", chat open" if chat else ""
                out.append(dict(label="Intermission, nothing counting, you %s, signs %s%s" % (you, signs, tail),
                                phase="Intermission", you=you, piece="none", signs=signs, feed=[], chat=chat))
                for sec in range(0, 16):
                    out.append(dict(label="Intermission 0:%02d, you %s, signs %s%s" % (sec, you, signs, tail),
                                    phase="Intermission", you=you, piece="strip", words="%s 0:%02d" % (STRIP_NEXT, sec),
                                    signs=signs, feed=[], chat=chat))
    counts = list(range(1, MAX_STANDING + 1))
    # B. Starting: under the map fade, then 3, 2, 1. Fighters are held. Watchers see the row and no number. A held
    #    start (Paused > 0) has no CountdownEnd, so PAUSED and a number never show together.
    for n in counts[1:]:
        for beat in (None, 3, 2, 1):
            out.append(dict(label="Starting, beat %s, %d placed, you fighter" % (beat, n),
                            phase="Starting", you="fighter", piece="row", n=n, names=worst, signs=[], feed=[], count=beat))
        out.append(dict(label="Starting, held, %d placed, you fighter" % n,
                        phase="Starting", you="fighter", piece="row", n=n, names=worst, signs=["PAUSED"], feed=[]))
        for you in ("lobby", "afk", "training", "late joiner"):
            sets = [[], ["AFK on"], ["TRAINING AREA"]] + ([["PAUSED", "LOBBY AREA", "AFK off"]] if n in EDGES else [])
            for signs in sets:
                for chat in (chats if n in EDGES else [False]):
                    out.append(dict(label="Starting, %d placed, you %s, signs %s%s" % (n, you, signs, ", chat open" if chat else ""),
                                    phase="Starting", you=you, piece="row", n=n, names=worst, signs=signs, feed=[], chat=chat))
    # C. Fighting. The first 1.4 s: TUSSLE! while fighters are already free (beginFight clears the hold first).
    for n in counts[1:]:
        for fname in ("no feed", "feed 4 worst"):
            for roster in (True, False):
                for chat in (chats if n in EDGES else [False]):
                    d = dict(label="Fighting, the TUSSLE! moment, %d standing, row %s, %s%s" % (
                        n, "on" if roster else "off", fname, ", chat open" if chat else ""),
                        phase="Fighting", you="fighter", signs=[], feed=FEEDS[fname], tussle=True, chat=chat)
                    d.update(dict(piece="row", n=n, names=worst) if roster else dict(piece="strip", words=count_words(n)))
                    out.append(d)
    for you in ("fighter",) + watchers:
        for n in counts:
            for roster in (True, False):
                last = {5: "5 LEFT", 4: "5 LEFT", 3: "5 LEFT", 2: "FINAL 2"}.get(n)
                sign_sets = [[]]
                if last:
                    sign_sets.append([last])
                if you != "fighter":
                    sign_sets += [["TRAINING AREA"], ["LOBBY AREA"], ["AFK on"], ["AFK off"]]
                    if last:
                        sign_sets.append([last, "AFK on", "LOBBY AREA"])
                if n in EDGES:
                    sign_sets += [["PAUSED"], ["ENDS IN"], ["ENDS IN", "PAUSED"],
                                  ["ARENA CLOSING (reserved)"], ["SPECTATING (reserved)"]]
                    if last:
                        sign_sets.append(["ENDS IN", last, "PAUSED"])
                # The OUT card (plan 5.9): on your own screen for three seconds from the batch that took you out, so
                # at every count that can be left standing, alone, with the call your own out caused, with an area
                # sign or the AFK note (you are in the lobby by then), and under a held or limited round.
                if you == "knocked out":
                    sign_sets += [["OUT card"], ["OUT card", "LOBBY AREA"], ["OUT card", "TRAINING AREA"], ["OUT card", "AFK on"]]
                    if last:
                        sign_sets += [["OUT card", last], ["OUT card", last, "AFK on", "LOBBY AREA"]]
                    if n in EDGES:
                        sign_sets += [["OUT card", "PAUSED"], ["OUT card", "ENDS IN", "PAUSED"]]
                        if last:
                            sign_sets.append(["OUT card", "ENDS IN", last, "PAUSED"])
                # The knockout callout (plan 5.10): only for a fighter still standing (two or more stand, or the round
                # would be over), with each worst string, alone, with the call the same batch caused queued behind
                # it, and under a state sign.
                if you == "fighter" and n >= 2:
                    for c in CALLOUTS:
                        sign_sets.append([c])
                        if last:
                            sign_sets.append([c, last])
                        if n in EDGES:
                            sign_sets += [[c, "PAUSED"], [c, "ENDS IN"]]
                for signs in sign_sets:
                    for fname in (FEEDS.keys() if n in EDGES else ("no feed", "feed 4 worst")):
                        for chat in (chats if n in EDGES else [False]):
                            d = dict(label="Fighting, %d standing, row %s, you %s, signs %s, %s%s" % (
                                n, "on" if roster else "off", you, signs, fname, ", chat open" if chat else ""),
                                phase="Fighting", you=you, signs=signs, feed=FEEDS[fname], chat=chat)
                            d.update(dict(piece="row", n=n, names=worst) if roster else dict(piece="strip", words=count_words(n)))
                            out.append(d)
    # D. RoundOver: the row's hold (1 or 0 standing), then the call. Winner = a name, a bot, "" or you.
    for you in ("fighter",) + watchers:
        for fname in FEEDS:
            sets = [[], ["PAUSED"]] if you == "fighter" else [[], ["AFK on"], ["TRAINING AREA"], ["PAUSED"], ["PAUSED", "quest note"], ["quest note"]]
            if you == "knocked out":     # you went out in the deciding batch: the card is up through the hold and the call
                sets += [["OUT card"], ["OUT card", "PAUSED"], ["OUT card", "quest note"], ["OUT card", "AFK on"], ["OUT card", "TRAINING AREA"]]
            if you == "fighter":         # an admin's limit or stop ended it with you standing and a credit in the last batch;
                sets += [[c] for c in CALLOUTS] + [[c, "PAUSED"] for c in CALLOUTS]   # with a winner call it is not shown (5.10)
            for signs in sets:
                for chat in chats:
                    tail = ", chat open" if chat else ""
                    out.append(dict(label="RoundOver, the hold, 1 standing, you %s, signs %s, %s%s" % (you, signs, fname, tail),
                                    phase="RoundOver", you=you, piece="row", n=1, names=worst, signs=signs, feed=FEEDS[fname], chat=chat))
                    out.append(dict(label="RoundOver, the hold, nobody standing, you %s, signs %s, %s%s" % (you, signs, fname, tail),
                                    phase="RoundOver", you=you, piece="none", signs=signs, feed=FEEDS[fname], chat=chat))
                    winners = [WORST_PLAYER, "BOT Granite Junior 2", TEST_BOT, "Kairo"] + (["YOU"] if you == "fighter" else [])
                    for who in winners:
                        out.append(dict(label="RoundOver, winner '%s', you %s, signs %s, %s%s" % (who, you, signs, fname, tail),
                                        phase="RoundOver", you=you, piece="none", signs=signs, feed=FEEDS[fname], winner=who, chat=chat))
                    out.append(dict(label="RoundOver, no winner, you %s, signs %s, %s%s" % (you, signs, fname, tail),
                                    phase="RoundOver", you=you, piece="strip", words=STRIP_OVER, signs=signs, feed=FEEDS[fname], chat=chat))
    # The cards' width follows the names on them (plan 5.3), so every card situation is built three times: with the
    # worst names (above), with the five longest names the game itself builds, and with short names.
    more = []
    for d in out:
        if d.get("piece") == "row" and d["n"] <= 5:
            for tag, names in (("longest bot names", LONG_BOTS), ("short names", SHORT_NAMES)):
                e = dict(d)
                e["names"] = names
                e["label"] = d["label"] + ", cards with " + tag
                more.append(e)
    return out + more

# ------------------------------------------------------------------ run
def main():
    print("HUD area 1 layout proof, written 2026-12-11")
    print("font measured: %s (the real Lilita One)" % os.path.basename(FONT_PATH))
    print("  cap height %.3f em, line %.3f em, widest name letter '%s' = %.3f em, '0' = %.3f em" % (
        CAP, FONT["line"], WIDEST, adv(WIDEST), adv("0")))
    print("bot names built by Core/BotLooks.deal for n = 1..50: %d names, longest '%s' (%d characters)" % (
        len(BOT_NAMES), max(BOT_NAMES, key=len), len(max(BOT_NAMES, key=len))))
    print("  first eight: %s" % ", ".join(BOT_NAMES[:8]))
    print("  n 9, 17, 25, 33, 41, 49: %s" % ", ".join(BOT_NAMES[i] for i in (8, 16, 24, 32, 40, 48)))
    print("the largest round: %d standing (25 players + 50 bots); Total measured to %d" % (MAX_STANDING, MAX_TOTAL))
    print()
    total = faults = 0
    seen = {}
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        phone = is_phone(W, H, touch)
        sits = situations(touch)
        n_screen = f_screen = 0
        for buttons in BUTTONS:
            for staff in (False, True):
                for big_text in (1.0, 1.3):
                    for sit in sits:
                        sc = build(screen, buttons, staff, big_text, sit)
                        n_screen += 1
                        if sc.faults:
                            f_screen += 1
                            for f in sc.faults:
                                key = (name, re.sub(r"[0-9.]+", "#", f))
                                if key not in seen:
                                    seen[key] = (f, sc.label)
        total += n_screen
        faults += f_screen
        print("%-24s %-7s scale %.3f   %6d situations   %d with faults" % (
            name, "phone" if phone else "wide", scale_phone(W, H) if phone else scale_wide(W, H), n_screen, f_screen))
    print()
    if seen:
        print("FAULTS (each kind once, with the first situation that shows it):")
        for (name, _), (f, label) in sorted(seen.items()):
            print("  [%s] %s\n      first seen: %s" % (name, f, label))
        print()
    # ---------------- reports the plan quotes
    print("THE ROW, by how many stand (Roblox's buttons at 164 px, a player, normal text; the list is off in a round):")
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        phone = is_phone(W, H, touch)
        k = scale_phone(W, H) if phone else scale_wide(W, H)
        print("  %s" % name)
        for n in (75, 51, 26, 25, 20, 18, 17, 12, 11, 10, 9, 6, 5, 2):
            sc = Scene("report")
            if phone:
                row_phone(sc, n, W, H, k, 164, sl, sr, True)
            else:
                row_wide(sc, n, W, H, k, 164, sl, sr, SHORT_NAMES, 1.0)
            r = sc.rects[0]
            print("      %2d: %s, x %.0f-%.0f, y %.0f-%.0f" % (n, r[0], r[1], r[3], r[2], r[4]))
    print()
    print("NAMES ON A CARD (five or fewer standing; every name is printed as the game builds it, 'BOT ' included; the cards")
    print("widen for the longest name on them; Roblox's buttons at 164 px, five cards, normal text and 1.3 times text):")
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        if is_phone(W, H, touch):
            continue
        k = scale_wide(W, H)
        h = max(62 * k, 51.0)
        inner = 24 * k + 0.72 * h
        em = max(19.3 * k, EM_FLOOR_WIDE)
        print("  %s" % name)
        for tag, names in (("short names", SHORT_NAMES), ("the five longest bot names", LONG_BOTS),
                           ("two worst display names", [WORST_PLAYER, WORST_PLAYER, "BOT Granite Junior 2", TEST_BOT, "BOT Old Granite 2"])):
            sc = Scene("report")
            row_wide(sc, 5, W, H, k, 164, sl, sr, names, 1.0)
            r = sc.rects[0]
            w = float(re.search(r"([0-9]+) px each", r[0]).group(1))
            col = (r[3] - r[1] - 4 * 16 * k) / 5 - inner
            fits = ["%s -> %s (%.1f px)" % ((nm,) + fit_name(nm, col, em, EM_FLOOR_WIDE)) for nm in names]
            big = ["%.1f" % fit_name(nm, col, em * 1.3, EM_FLOOR_WIDE)[1] for nm in names]
            print("      %s: %s, name room %.0f px" % (tag, r[0], col))
            print("          %s" % "; ".join(fits))
            print("          at 1.3 times text the same names are drawn at %s px" % ", ".join(big))
        whole = sum(1 for nm in BOT_NAMES + [TEST_BOT]
                    if fit_name(nm, max(186 * k, tw(nm, EM_FLOOR_WIDE) + 1 + inner) - inner, em, EM_FLOOR_WIDE)[0] == nm)
        print("      every game-built bot name alone on a card: whole %d of %d" % (whole, len(BOT_NAMES) + 1))
    print()
    print("NAMES IN THE FEED (the line shrinks as one to the 13 px floor; then bots keep every letter and players are cut; a player's screen):")
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        if is_phone(W, H, touch):
            continue
        k = scale_wide(W, H)
        em = max(19.8 * k, EM_FLOOR_WIDE)
        room = (W - 28 * k) - (W / 2 + max(widest_sign(k, False, 1.0), callout_cap(W, sl, sr, False)) / 2 + 16 * k)
        gap = 5 * k
        def show(a, b, e0):
            got = fit_line(a, "KO", b, room, e0, gap)
            return "pictures" if got is None else "%.0f px wide at %.1f px" % got
        bots = sum(1 for x in BOT_NAMES if fit_line(x, "KO", LONG_BOTS[0], room, em, gap) is not None
                   and fit_line(x, "KO", LONG_BOTS[0], room, em, gap)[1] >= em - 0.01)
        print("  %s: line room %.0f px at %.1f px lettering" % (name, room, em))
        print("      the two longest bot names in one line: %s; at 1.3 times text: %s" % (
            show(LONG_BOTS[0], LONG_BOTS[1], em), show(LONG_BOTS[0], LONG_BOTS[1], em * 1.3)))
        print("      every bot name against the longest, whole at full size: %d of %d" % (bots, len(BOT_NAMES)))
        print("      two worst display names: %s; a worst name and the longest bot name: %s" % (
            show(WORST_PLAYER, WORST_PLAYER, em), show(WORST_PLAYER, LONG_BOTS[0], em)))
        print("      typical names (%s KO %s): %s" % (TYPICAL_PLAYERS[1], TYPICAL_PLAYERS[4], show(TYPICAL_PLAYERS[1], TYPICAL_PLAYERS[4], em)))
    print()
    print("A BOT AS THE WINNER (the longest game-built name, a watcher's screen, Roblox's buttons at 164 px):")
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        for bt in (1.0, 1.3):
            sit = dict(label="report", you="lobby", piece="none", signs=[], feed=[], winner="BOT Granite Junior 2", phase="RoundOver")
            sc = build(screen, 164, False, bt, sit)
            r = [x for x in sc.rects if x[0] == "winner call"][0]
            print("  %s, text x%.1f: winner call %.0f x %.0f px, %s" % (
                name, bt, r[3] - r[1], r[4] - r[2], "the name whole" if not sc.faults else "; ".join(sc.faults)))
    print()
    print("THE OUT CARD AND THE KNOCKOUT CALLOUT (Roblox's buttons at 164 px, 6 standing after the batch; the worst place is '%s'):" % WORST_PLACE)
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        print("  %s" % name)
        for who in (False, True):
            for bt in (1.0, 1.3):
                sit = dict(label="report", you="knocked out", piece="row", n=6, names=[], signs=["OUT card"], feed=[], phase="Fighting")
                sc = build(screen, 164, who, bt, sit)
                r = [x for x in sc.rects if x[0].startswith("sign 'OUT card'")][0]
                line = ["OUT card %.0f x %.0f px (%.1f %% of the height), y %.0f-%.0f" % (
                    r[3] - r[1], r[4] - r[2], 100 * (r[4] - r[2]) / H, r[2], r[4])]
                for c in CALLOUTS:
                    sit = dict(label="report", you="fighter", piece="row", n=6, names=[], signs=[c], feed=[], phase="Fighting")
                    sc = build(screen, 164, who, bt, sit)
                    r = [x for x in sc.rects if x[0].startswith("callout")][0]
                    line.append("%s: %.0f x %.0f px" % (r[0].replace(", slot 1", ""), r[3] - r[1], r[4] - r[2]))
                print("      %s, text x%.1f: %s" % ("staff" if who else "player", bt, "; ".join(line)))
    print()
    print("THE BIG PIECES (a player, Roblox's buttons at 164 px, 25 standing):")
    for screen in SCREENS:
        name, W, H, touch, sl, sr, sb = screen
        out = []
        for label, extra in (("countdown", dict(count=3, phase="Starting")), ("TUSSLE!", dict(tussle=True, phase="Fighting")),
                             ("winner call", dict(winner=WORST_PLAYER, phase="RoundOver", piece="none")),
                             ("YOU WIN!", dict(winner="YOU", phase="RoundOver", piece="none"))):
            sit = dict(label="report", you="fighter", piece="row", n=25, names=[], signs=[], feed=[])
            sit.update(extra)
            sc = build(screen, 164, False, 1.0, sit)
            for r in sc.rects:
                if r[0].startswith(label):
                    out.append("%s %.0f x %.0f px (%.0f %% x %.0f %%), y %.0f-%.0f" % (
                        label, r[3] - r[1], r[4] - r[2], 100 * (r[3] - r[1]) / W, 100 * (r[4] - r[2]) / H, r[2], r[4]))
        print("  %s\n      %s" % (name, "\n      ".join(out)))
    print()
    print("TOTAL: %d situations, %d with faults" % (total, faults))
    print("RESULT: %d faults" % len(seen))

main()
