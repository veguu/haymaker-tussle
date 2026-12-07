"""The fight HUD's layout as rectangles, checked before any prose or code (design/hud-plan.md, section 5).

Every piece that can be on screen together is placed for each SCENE at each WINDOW, and every pair is checked:
  - 8 px apart at least (vault: Responsive UI ... 8 px gaps);
  - taps 44 px at least, text 12 px at least (the pieces carry their own sizes);
  - nothing in the character's box (35-65 % across, 35-80 % down) unless the piece is a stated exception;
  - nothing in the thumbstick quarter on a phone (x under 45 %, y over 55 %);
  - nothing outside the safe area (a notched phone's insets) or under Roblox's top bar unless it is meant to sit there.
Run:  <Blender's python> design/hud/layout_check.py      -> prints every scene's table and every failure.
Phone numbers are pixels. Computer numbers are the interim HUD's design units (1280 x 720, scale 1.0 at 1280 x 720,
1.35 at 1920 x 1080); the computer window is checked in units at 1280 x 720 and at 1422 x 800 units (1920 x 1080 / 1.35).
"""

TOPBAR = 58  # Roblox's top bar on a phone, px (to be measured in the Studio visit)
GAP = 8


class Window:
    def __init__(self, name, w, h, left=0, right=0, bottom=0, phone=True, top=TOPBAR):
        self.name, self.w, self.h = name, w, h
        self.left, self.right, self.bottom, self.top, self.phone = left, right, bottom, top, phone

    def box(self):  # your character's box
        return (0.35 * self.w, 0.35 * self.h, 0.65 * self.w, 0.80 * self.h)

    def thumb(self):  # Roblox's thumbstick quarter
        return (0, 0.55 * self.h, 0.45 * self.w, self.h) if self.phone else None


def R(name, x0, y0, x1, y1, tap=False, exception=False, in_topbar=False):
    return {"name": name, "r": (x0, y0, x1, y1), "tap": tap, "exc": exception, "topbar": in_topbar}


def centred(name, cx, cy, w, h, **k):
    return R(name, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **k)


def button(win, name, from_right, from_bottom, size, named):
    """A round touch button anchored to the safe area's bottom-right corner. A named one has its name 4 px under it in
    12 px lettering, in a box 64 px wide (or the button's width) and 16 px tall: the kits' longest skill names ("Claw
    Drag", "Frostbite", "Gale Step") are about 60 px at 12 px. Returns the button and its name."""
    cx = win.w - win.right - from_right
    cy = win.h - win.bottom - from_bottom
    out = [centred(name, cx, cy, size, size, tap=True)]
    if named:
        w = max(size, 64)
        out.append(R(name + " name", cx - w / 2, cy + size / 2 + 4, cx + w / 2, cy + size / 2 + 20))
    return out


# THE PHONE CLUSTER: three columns, all right of your box; grid positions from the safe area's bottom-right corner.
# Punch, Jump, Dash and Block are the same for everyone and show their icon only; the kit's two skills, the ultimate
# and lock-on carry their names. (Names under all eight do not fit at 667 x 375: section 5 of the plan.)
CLUSTER = [  # name, from right, from bottom, size, named
    ("Punch", 52, 56, 76, False),
    ("Jump", 124, 48, 52, False),
    ("Dash", 190, 48, 52, False),
    ("E skill", 52, 148, 52, True),
    ("Q skill", 124, 148, 52, True),
    ("Block", 190, 148, 52, False),
    ("Ultimate", 52, 228, 52, True),
    ("Lock on", 124, 228, 48, True),
]


def phone_cluster(win):
    out = []
    for name, fr, fb, size, named in CLUSTER:
        out += button(win, name, fr, fb, size, named)
    return out


def phone_feed(win, rows):
    right = win.w - win.right - 8
    return [R(f"Feed ({rows} line{'s' if rows > 1 else ''}, 12 px, 20 apart)", right - 170, 62, right, 62 + rows * 20 - 4)]


def phone_scenes(win, feed_rows):
    cx = (win.left + win.w - win.right) / 2  # the safe area's centre
    cog = R("Settings cog (folded strip)", win.left + 8, 62, win.left + 52, 106, tap=True)
    heads = centred("Fighters' row, 6-25 heads, 28 px (in the top bar)", cx, 29, 300, 28, in_topbar=True)
    strip_banner = centred("Top strip banner (in the top bar)", cx, 29, 260, 30, in_topbar=True)
    feed_left = win.w - win.right - 8 - 170
    card_w = min(75, (feed_left - 8 - (win.left + 124) - 32) / 5)
    cards = R(f"Fighters' row, 5 or fewer cards (5 x {card_w:.0f} x 34)", win.left + 124, 62,
              win.left + 124 + 5 * card_w + 32, 96)
    sign_c = centred("Small sign (one at a time)", cx, 117, 260, 26)
    feed = phone_feed(win, feed_rows)
    cluster = phone_cluster(win)
    strip_lobby = [
        R(f"Strip {n}", win.left + 8 + c * 52, 62 + r * 52, win.left + 52 + c * 52, 106 + r * 52, tap=True)
        for (n, c, r) in (("KITS", 0, 0), ("SETTINGS", 1, 0), ("AFK", 2, 0), ("DAILY", 0, 1), ("SPECTATE", 1, 1))
    ]
    payout = R("Payout card", cx - 148, 62, min(cx + 148, feed_left - 8), 96)
    spectate = R("Spectate panel: SPECTATING, tab 96, prev 44, name 100, next 44", win.left + 64, 62,
                 win.left + 64 + 308, 106, tap=True)
    tut = R("Tutorial banner with SKIP (SKIP 44 x 44 at its right end)", win.left + 164, 62,
            min(win.left + 164 + 300, feed_left - 8), 106)
    tut_hint = R("Tutorial hint", win.left + 164, 114, min(win.left + 164 + 260, feed_left - 8), 130)
    clash = centred("Clash bar (MASH PUNCH! over it)", cx - 28, 175, 244, 56, exception=True)
    count = centred("Countdown number (you are held: thumbstick idle)", cx, 170, 90, 110, exception=True)
    count["thumb_ok"] = True
    tussle = centred("TUSSLE! (200 wide on a phone)", cx, 168, 200, 66, exception=True)
    return {
        "Fight, 6-25 standing": [heads, cog, sign_c] + feed + cluster,
        "Fight, 5 or fewer standing": [strip_banner, cog, cards, sign_c] + feed + cluster,
        "Fight, a clash": [heads, cog, sign_c, clash] + feed + cluster,
        "Starting (buttons shown, held)": [strip_banner, cog, count] + feed + cluster,
        "TUSSLE! as the fight starts": [strip_banner, cog, tussle] + feed + cluster,
        "Out, spectating (in the lobby)": [heads, spectate] + feed + cluster + [cog],
        "Round over, payout": [strip_banner, payout, sign_c, cog] + feed,
        "Lobby between rounds": [strip_banner, R("Small sign (lobby)", win.left + 164, 104,
                                                   min(win.left + 424, feed_left - 8), 130)] + strip_lobby + feed + cluster,
        "Lobby, tutorial": [tut, tut_hint] + strip_lobby + feed + cluster,
    }


def computer_scenes(win):
    cx = win.w / 2
    feed = [R("Feed (4 lines, 13 units, 18 apart)", win.w - 13 - 200, 15, win.w - 13, 15 + 3 * 18 + 14)]
    heads = centred("Fighters' row, 25 heads (767 wide)", cx, 29, 767, 33)
    cards = centred("Fighters' row, 5 cards (5 x 132 x 41)", cx, 32, 5 * 132 + 4 * 10, 41)
    signs = [centred(f"Small sign slot {i + 1}", cx, 79 + i * 42, 200, 33) for i in range(3)]
    by = win.h - 69
    chips = [
        centred("Q chip", cx - 120, by, 62, 62, tap=True),
        centred("E chip", cx + 120, by, 62, 62, tap=True),
        centred("Dash chip", win.w - 291, by, 50, 50, tap=True),
        centred("Block chip", win.w - 219, by, 50, 50, tap=True),
        centred("Jump chip", win.w - 147, by, 50, 50, tap=True),
        centred("Punch chip", win.w - 75, by, 62, 62, tap=True),
        centred("CONTROLS chip", win.w - 111, by - 58, 117, 20),
        centred("ULT READY badge", win.w - 111, by - 94, 153, 27),
    ]
    clash = centred("Clash bar", cx, win.h - 187, 373, 60, exception=True)
    spectate = centred("Spectate panel (chips hidden while out)", cx, win.h - 72, 297, 64, tap=True)
    payout = centred("Payout card (chips hidden in Round over)", cx, win.h - 72, 373, 60)
    strip = [R(f"Strip {n}", 13, 259 + i * 56, 61, 307 + i * 56, tap=True) for i, n in enumerate(
        ("KITS", "SETTINGS", "AFK", "DAILY", "SPECTATE"))]
    return {
        "Fight, 25 standing": [heads] + signs + feed + chips + strip[:3],
        "Fight, 5 cards": [cards] + signs + feed + chips + strip[:3],
        "Fight, a clash": [heads] + signs + feed + chips + [clash] + strip[:3],
        "Out, spectating": [heads] + signs + feed + chips[2:] + [spectate] + strip,
        "Round over, payout": signs + feed + [payout] + strip,
    }


def overlap(a, b, gap):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def check(win, scenes):
    fails = 0
    box, thumb = win.box(), win.thumb()
    for scene, pieces in scenes.items():
        for i, p in enumerate(pieces):
            x0, y0, x1, y1 = p["r"]
            w, h = x1 - x0, y1 - y0
            if p["tap"] and min(w, h) < (44 if win.phone else 30):
                print(f"  FAIL [{scene}] {p['name']}: tap {w:.0f} x {h:.0f}")
                fails += 1
            if not p["exc"] and overlap(p["r"], box, 0):
                print(f"  FAIL [{scene}] {p['name']}: in your character's box")
                fails += 1
            if thumb and not p.get("thumb_ok") and overlap(p["r"], thumb, 0):
                print(f"  FAIL [{scene}] {p['name']}: in the thumbstick quarter")
                fails += 1
            if x0 < win.left or x1 > win.w - win.right or y1 > win.h - win.bottom or y0 < 0:
                print(f"  FAIL [{scene}] {p['name']}: outside the safe area")
                fails += 1
            if win.phone and not p["topbar"] and y0 < win.top:
                print(f"  FAIL [{scene}] {p['name']}: under Roblox's top bar")
                fails += 1
            for q in pieces[i + 1:]:
                same_button = q["name"].startswith(p["name"]) or p["name"].startswith(q["name"])
                if not same_button and overlap(p["r"], q["r"], GAP):
                    print(f"  FAIL [{scene}] {p['name']} and {q['name']}: closer than {GAP}")
                    fails += 1
    return fails


def table(win, scenes, scene):
    print(f"\n{win.name}, {scene}:")
    for p in scenes[scene]:
        x0, y0, x1, y1 = p["r"]
        print(f"  {p['name']:<58} x {x0:6.0f} to {x1:6.0f}   y {y0:5.0f} to {y1:5.0f}")


if __name__ == "__main__":
    total = 0
    for win, rows in ((Window("Phone 667 x 375", 667, 375), 1),
                      (Window("Phone 844 x 390 (notch: 47 px each side, 21 px under)", 844, 390, 47, 47, 21), 2)):
        scenes = phone_scenes(win, rows)
        print(f"== {win.name}")
        total += check(win, scenes)
        for s in scenes:
            table(win, scenes, s)
    for win in (Window("Computer 1280 x 720 units", 1280, 720, phone=False, top=0),
                Window("Computer 1920 x 1080 (1422 x 800 units)", 1422, 800, phone=False, top=0)):
        scenes = computer_scenes(win)
        print(f"== {win.name}")
        total += check(win, scenes)
        for s in scenes:
            table(win, scenes, s)
    print(f"\n{total} failures")
