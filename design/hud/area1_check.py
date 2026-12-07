"""Layout proof for HUD area 1, the round's information (design/hud-area1-plan.md).

What it proves, for every situation the game can put a player in, on six screens: that the area's pieces, drawn at
their biggest, keep 8 apart from each other and from Roblox's own UI, stay out of the player's character box and the
phone's thumbstick quarter, stay on the safe area, keep clear of the interim strip where its code puts it, and leave
the moves area free.

SITUATIONS (taken from what RoundService publishes and what a player can be):
  phase            Intermission, Starting, Fighting (its first moment "Go", with TUSSLE!, and the rest), RoundOver
                   (its first 1.2 s "Ending", while the row still shows, and the rest)
  clock            counting (CountdownEnd set), held by an admin (Paused set), none
  you              fighting (HT_InRound), knocked out (HT_Eliminated), AFK (HT_AFK), waiting, practising
                   (HT_TrainingFree)
  standing         51 (an admin's MaxBots 50 and one player), 25, 18, 17, 10, 9, 6, 5, 3, 2, 1
  Fighter row      on, off (the saved `roster` switch)
  player list      shown or not (a computer player can open Roblox's player list at any time)

TEXT: every string a piece prints, in the case its role draws (label and poster.label are upper case), measured with
the advance widths in Roblox's own Oswald Bold file (the face of every role used here), at the role's size, or at 1.5x
for the roles that follow Roblox's larger-text setting (every role but numeral, display, poster).

ROBLOX'S UI on a computer: the top bar (58 px), the chat window moved to the lower left (the owner's answer, 12-07;
TextChatService's chat window settings), the player list at the top right. On touch screens the top bar; the chat
window only opens when the player asks for it.

Run from the project folder:  <Blender's python> -I design/hud/area1_check.py > design/hud/area1_check.txt
"""

import glob
import itertools
import os
import struct


# ------------------------------------------------------------------------------------------------ measuring text
def advance_reader(path):
    data = open(path, "rb").read()
    tables = {}
    for i in range(struct.unpack(">H", data[4:6])[0]):
        tag, _, offset, _ = struct.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
        tables[tag.decode()] = offset
    units_per_em = struct.unpack(">H", data[tables["head"] + 18:tables["head"] + 20])[0]
    metrics = struct.unpack(">H", data[tables["hhea"] + 34:tables["hhea"] + 36])[0]
    advances = [struct.unpack(">H", data[tables["hmtx"] + 4 * g:tables["hmtx"] + 4 * g + 2])[0] for g in range(metrics)]
    glyph_of = {}
    cmap = tables["cmap"]
    for i in range(struct.unpack(">H", data[cmap + 2:cmap + 4])[0]):
        platform, _, sub = struct.unpack(">HHI", data[cmap + 4 + 8 * i:cmap + 12 + 8 * i])
        at = cmap + sub
        if platform != 3 or struct.unpack(">H", data[at:at + 2])[0] != 4:
            continue
        count = struct.unpack(">H", data[at + 6:at + 8])[0] // 2
        end = struct.unpack(f">{count}H", data[at + 14:at + 14 + 2 * count])
        start = struct.unpack(f">{count}H", data[at + 16 + 2 * count:at + 16 + 4 * count])
        delta = struct.unpack(f">{count}h", data[at + 16 + 4 * count:at + 16 + 6 * count])
        range_at = at + 16 + 6 * count
        ranges = struct.unpack(f">{count}H", data[range_at:range_at + 2 * count])
        for k in range(count):
            for code in range(start[k], end[k] + 1):
                if code == 0xFFFF:
                    continue
                if ranges[k] == 0:
                    glyph = (code + delta[k]) & 0xFFFF
                else:
                    spot = range_at + 2 * k + ranges[k] + 2 * (code - start[k])
                    glyph = struct.unpack(">H", data[spot:spot + 2])[0]
                    glyph = (glyph + delta[k]) & 0xFFFF if glyph else 0
                glyph_of[code] = glyph

    def em_width(text):
        return sum(advances[min(glyph_of.get(ord(ch), 0), metrics - 1)] for ch in text) / units_per_em

    return em_width


FONTS = sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%/Roblox/Versions/*/content/fonts/Oswald-Bold.ttf")))
OSWALD_BOLD = advance_reader(FONTS[-1])

TEXT_FLOOR = 15
# role: (size in units, follows the larger-text setting)
ROLE = {"poster.label": (23, False), "numeral.m": (28, False), "label": (15, True), "display.xl": (120, False)}


def text_size(role):
    size, grows = ROLE[role]
    size = max(size, TEXT_FLOOR)
    return size * 1.5 if grows else size


def text_width(role, words):
    return OSWALD_BOLD(words.upper()) * text_size(role)


def widest(role, choices):
    return max(text_width(role, w) for w in choices)


# ------------------------------------------------------------------------------------------------ the real words
LOOKS = ["Rook", "Spike", "Dock", "Granite", "Hush", "Cloud", "Ace", "Champ"]
# every short bot name Core/BotNames.short makes from Config/BotLooks.Names, numbered as Core/BotLooks.deal numbers
# them past 24 bots (up to 50 bots: "2" and "3")
BOT_SHORT = [form + suffix for look in LOOKS for form in (look, f"{look} Jr.", f"Old {look}")
             for suffix in ("", " 2", " 3")]
STRIP_WORDS = ["NEXT ROUND 0:15", "NEXT ROUND", "PAUSED", "18 / 25 STANDING", "51 / 51 STANDING", "FINAL TWO",
               "LAST ONE", "ROUND OVER", "NO WINNER"] + [f"{n} WINS" for n in BOT_SHORT]
# the signs, as the mock's small-signs line draws them (hud.src.html line 1320): the four counts the owner recorded
# voice lines for (Config/VoiceLines), ARENA CLOSING (HT_RoundState.ShrinkActive), SPECTATING, and the owner's two area
# signs (11-19); and the toast in the text size, measured in upper case (wider than the sentence case it is drawn in):
# the mock's AFK sentence, and my short one for switching it off (a longer sentence of mine did not fit a 667 phone)
SIGN_WORDS = ["5 LEFT", "4 LEFT", "3 LEFT", "FINAL 2", "ARENA CLOSING", "SPECTATING", "TRAINING AREA", "LOBBY AREA"]
TOAST_WORDS = ["AFK on. You'll sit out the next round.", "AFK off. You'll fight next round."]


# ------------------------------------------------------------------------------------------------ screens
class Screen:
    """One screen. Touch screens are measured in px (their HUD scale is the floor, 0.92); computers in design units."""

    def __init__(self, label, width_px, height_px, touch, inset_left=0, inset_right=0, inset_bottom=0):
        self.label, self.touch = label, touch
        self.scale = 0.92 if touch else max(0.92, min(width_px / 1280, height_px / 720, 1.35))
        per_unit = 1 if touch else self.scale
        self.W, self.H = width_px / per_unit, height_px / per_unit
        self.inset_left, self.inset_right, self.inset_bottom = inset_left, inset_right, inset_bottom
        self.k = 0.92 if touch else 1.0  # design units -> this screen's numbers
        self.bar = 58 / per_unit  # Roblox's top bar
        self.bar_buttons = 150 / per_unit if touch else 200 / per_unit

    def left(self):
        return self.inset_left

    def right(self):
        return self.W - self.inset_right

    def bottom(self):
        return self.H - self.inset_bottom

    def middle(self):
        return (self.left() + self.right()) / 2


def box(name, x0, y0, x1, y1, *, kind="piece", exception=False, held_only=False):
    return {"name": name, "at": (x0, y0, x1, y1), "kind": kind, "exception": exception, "held_only": held_only}


def centred(name, cx, cy, w, h, **flags):
    return box(name, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **flags)


# ------------------------------------------------------------------------------------------------ what is fixed
def fixed_places(s, sit):
    """Roblox's UI, the interim strip as its code places it, and the moves area kept free."""
    out = [box("Roblox top bar buttons", s.left(), 0, s.left() + s.bar_buttons, s.bar, kind="fixed")]
    # the interim strip (InterimHudController): 48 x 160 units, its centre at 36 % of the screen under the top bar,
    # 12 units from the left edge
    unit = s.k
    centre_y = s.bar + 0.36 * (s.H - s.bar)
    out.append(box("Interim strip", s.left() + 12 * unit, centre_y - 80 * unit, s.left() + 60 * unit,
                   centre_y + 80 * unit, kind="fixed"))
    controls_up = True  # the moves area stays reserved in every phase: the interim HUD never hides it
    if s.touch:
        if controls_up:  # the moves area: right of the character box, below the top band
            out.append(box("Moves area (a later area)", s.left() + 0.65 * (s.right() - s.left()), 0.35 * s.H, s.right(),
                           s.bottom(), kind="fixed"))
    else:
        out.append(box("Roblox chat window (moved to the lower left)", 8, s.H - 8 - 200 / s.scale,
                       8 + 400 / s.scale, s.H - 8, kind="fixed"))
        if sit["list"]:
            out.append(box("Roblox player list", s.W - 8 - 200 / s.scale, s.bar + 8, s.W - 8, s.bar + 248 / s.scale,
                           kind="fixed"))
        if controls_up:
            out.append(box("Moves area (a later area)", 0.5 * s.W, 0.80 * s.H, s.W, s.H, kind="fixed"))
        out.append(box("Interim speed bar", s.W / 2 - 110, 0.92 * s.H - 15, s.W / 2 + 110, 0.92 * s.H + 5,
                       kind="fixed"))
    return out


# ------------------------------------------------------------------------------------------------ area 1's pieces
CARD_SIDE = 8 + 36 + 8 + 8  # a card's padding, head and gap around the name


def card_cap(s, list_open):
    """The widest a last-five card may be on a computer: five of them (the leader 15 % bigger) 16 apart, inside
    1000 units, inside the screen, and clear of Roblox's player list when it is open."""
    span = min(1000, s.W - 2 * (8 + 8))
    if list_open:
        list_left = s.W - 8 - 200 / s.scale
        span = min(span, 2 * (list_left - 8 - s.middle()))
    return (span - 4 * 16) / (5 + 0.15)


def name_fit_report():
    """How many of the 72 short bot names fit a last-five card whole, at normal text and at the largest setting."""
    lines = []
    for s in [x for x in SCREENS if not x.touch]:
        for list_open in (False, True):
            room = card_cap(s, list_open) - CARD_SIDE
            fits = [sum(1 for b in BOT_SHORT if OSWALD_BOLD(b.upper()) * size <= room) for size in (15, 22.5)]
            lines.append(f"  {s.label}, player list {'open' if list_open else 'closed'}: name room {room:.0f}; "
                         f"whole at normal text {fits[0]} of {len(BOT_SHORT)}, at the largest {fits[1]}")
    return lines


def pieces(s, sit, around):
    out = []
    phase, you, n = sit["phase"], sit["you"], sit["standing"]
    fought = phase in ("Go", "Fighting")
    unit = s.k
    strip_room = [p["at"] for p in around if p["name"] == "Interim strip"][0]
    list_box = [p["at"] for p in around if p["name"] == "Roblox player list"]

    # THE TOP STRIP: between rounds (counting or held), at the end, held in Starting, and in a fight with the row off.
    # In the first 1.2 s of RoundOver ("Ending") the row stays so the last knockout is seen; the strip follows it.
    shows = (phase == "Intermission" and sit["clock"] != "none") or phase == "RoundOver" or \
        (phase == "Starting" and sit["clock"] == "held") or ((fought or phase == "Ending") and not sit["row"])
    if shows:
        w = (widest("poster.label", STRIP_WORDS) + 2 * 16 + text_width("label", "BOT") + 12) * unit  # with a BOT tab
        h = (text_size("poster.label") * 1.25 + 12) * unit
        if s.touch:
            free0, free1 = s.left() + s.bar_buttons + 8, s.right() - 8
            out.append(centred("Top strip (in the top bar)", (free0 + free1) / 2, s.bar / 2, w, h))
        else:
            out.append(centred("Top strip (under the top bar)", s.middle(), s.bar + 8 + h / 2, w, h))

    # THE FIGHTERS' ROW: for everyone while a round is fought, with the switch on; also during the first 1.2 s of
    # RoundOver (the last knockout is seen) - drawn at its biggest: the leader 15 % larger with its crown
    row = None
    if (fought or phase == "Ending") and sit["row"]:
        if s.touch:
            free0, free1 = s.left() + s.bar_buttons + 8, s.right() - 8
            if n > 5:
                shown = min(n, 10)  # up to nine heads and a "+N" piece
                head, step = 28, 34
                w = shown * step + 0.15 * head
                h = head * 1.15 + 8  # the crown overlaps the head's top by 8
                row = centred(f"Row: {shown} pieces, heads 28 px, crown on the leader", (free0 + free1) / 2, s.bar / 2,
                              w, h)
            else:
                # the last five: heads 36 px, the count on a badge over the ring's lower right corner (inside the
                # head's height), the white edge on yours, the leader +15 % with its crown
                head = 36
                badge = text_size("numeral.m") * 0.75
                w = n * (head + 12) + 0.15 * head + badge / 2
                h = head * 1.15 + 8
                row = centred(f"Row, last {n}: heads 36 px, count badges", (free0 + free1) / 2, s.bar / 2, w, h)
        else:
            span = min(767, s.W - 2 * (8 + 8))
            if n > 5:
                step = min(43, span / min(n, 31))  # at most 31 shown; past that a "+N" piece (heads stay >= 20)
                head = 0.84 * step
                h = head * 1.15 + 14 + 10  # the leader +15 %, its crown 14 above, the count's tab 10 below
                row = box(f"Row: {min(n, 31)} heads of {head:.0f}" + (" and +N" if n > 31 else ""),
                          s.middle() - span / 2, s.bar + 8, s.middle() + span / 2, s.bar + 8 + h)
            else:
                # the last five: two-line cards (head on the left; the name on the top line, the knockouts under it),
                # 16 apart as the mock's last-five cards; wider than the heads' span, but clear of the player list
                card = CARD_SIDE + widest("label", BOT_SHORT)
                card = min(card, card_cap(s, sit["list"]))
                w = n * card + (n - 1) * 16 + 0.15 * card
                h = 36 * 1.15 + 14 + 12
                row = centred(f"Row, last {n}: cards of {card:.0f} (leader +15 %)", s.middle(), s.bar + 8 + h / 2, w, h)
        out.append(row)
    under_top = max([p["at"][3] for p in out] + [s.bar])

    # THE FEED: while a round is fought and at its end. It is cleared when a round starts and holds any line until
    # TUSSLE! has gone, so nothing of it shows in the first moment (Go)
    if phase in ("Fighting", "Ending", "RoundOver"):
        if s.touch:
            pic = 24
            bot_mark = text_width("label", "BOT") + 6
            w = pic + bot_mark / 2 + 6 + text_width("label", " KO ") + 6 + pic + bot_mark / 2
            h = max(pic, text_size("label") * 1.2) + 4
            out.append(box("Feed (one line: pictures and KO)", s.right() - 8 - w, s.bar + 8, s.right() - 8,
                           s.bar + 8 + h))
        else:
            name = max(BOT_SHORT, key=lambda b: text_width("label", b))
            line = text_width("label", name) * 2 + text_width("label", " KO ") + 2 * (text_width("label", "BOT") + 10)
            w = line + 16
            lh = text_size("label") * 1.25 + 4
            computer_feed = (w, 4 * lh)  # placed after the signs (below)

    # THE SMALL SIGNS: the count signs in a fight, the area signs in the lobby. None shows during TUSSLE! (a sign
    # that comes due waits for it to go)
    computer_feed = locals().get("computer_feed")
    if phase == "Go":
        return out + go_pieces(s, sit)
    sign_w = (max(widest("poster.label", SIGN_WORDS), widest("label", TOAST_WORDS)) * 1.15 + 40) * unit
    sign_h = (text_size("poster.label") * 1.25 + 12) * 1.15 * unit
    feed = [p for p in out if p["name"].startswith("Feed")]
    if s.touch:
        x0 = max(strip_room[2] + 8, s.left() + 8) if strip_room[1] < s.bar + 8 + sign_h + 8 else s.left() + 8
        x1 = (feed[0]["at"][0] - 8) if feed else s.right() - 8
        w = min(sign_w, x1 - x0)
        out.append(box(f"Small sign (one at a time, {w:.0f} wide)", x0, s.bar + 8, x0 + w,
                       s.bar + 8 + sign_h * (1 if w >= sign_w else 2)))
    else:
        top = max([p["at"][3] for p in out if not p["name"].startswith("Feed")] + [s.bar]) + 8
        room = 0.35 * s.H - top
        slots = max(1, min(3, int((room + 8) // (sign_h + 8))))
        for i in range(slots):
            out.append(centred(f"Small sign slot {i + 1} of {slots}", s.middle(), top + i * (sign_h + 8) + sign_h / 2,
                               sign_w, sign_h))
        if computer_feed:
            # the feed: top right, under the player list when it is open, otherwise under the row; where the signs'
            # column would reach it (a narrow window at the largest text setting) it starts under the last sign slot
            w, h = computer_feed
            left = s.W - 8 - w
            feed_top = (list_box[0][3] if list_box else under_top) + 8
            if s.middle() + sign_w / 2 + 8 > left:
                feed_top = max(feed_top, top + slots * (sign_h + 8))
            out.append(box("Feed (four lines)", left, feed_top, s.W - 8, feed_top + h))

    return out + go_pieces(s, sit)


def go_pieces(s, sit):
    """The countdown and TUSSLE!, for the fighters, who are held: stated exceptions to the character box."""
    out = []
    phase, you = sit["phase"], sit["you"]
    if phase == "Starting" and you == "fighting" and sit["clock"] == "counting":
        height = 0.37 * s.H
        width = OSWALD_BOLD("3") * height * 1.25
        out.append(centred("Countdown number", s.middle(), (s.bar + s.H) / 2, width + 12, height, exception=True,
                           held_only=True))
    if phase == "Go" and you == "fighting":
        letters = 0.5 * 0.37 * s.H  # half the number's height, as the mock drew them
        if s.touch:  # no wider than the room left of the moves area
            room = 2 * (s.left() + 0.65 * (s.right() - s.left()) - 8 - s.middle())
            letters = min(letters, room / (OSWALD_BOLD("TUSSLE!") * 1.25 * 1.08))
        w = OSWALD_BOLD("TUSSLE!") * letters * 1.25 * 1.08  # 1.25: a cap height of 0.8 em; 1.08: the overshoot
        out.append(centred(f"TUSSLE! (letters {letters:.0f} tall)", s.middle(), 0.42 * s.H, w, letters * 1.15,
                           exception=True))
    return out


# ------------------------------------------------------------------------------------------------ situations
def situations(s):
    for phase, clock, you, n, row, shown_list in itertools.product(
        ["Intermission", "Starting", "Go", "Fighting", "Ending", "RoundOver"],
        ["counting", "held", "none"],
        ["fighting", "knocked out", "afk", "waiting", "practising"],
        [51, 25, 18, 17, 10, 9, 6, 5, 3, 2, 1],
        [True, False],
        [True, False],
    ):
        if you == "fighting" and phase == "Intermission":
            continue
        if you == "knocked out" and phase not in ("Go", "Fighting", "Ending", "RoundOver"):
            continue
        if phase in ("Go", "Fighting") and clock != "none":
            continue  # a fight has no countdown; an admin's hold of a fight shows nothing here
        if phase == "Ending" and clock != "counting":
            continue  # RoundOver always counts down to the next round
        if phase not in ("Go", "Fighting", "Ending", "RoundOver") and n != 25:
            continue
        if s.touch and shown_list:
            continue
        yield {"phase": phase, "clock": clock, "you": you, "standing": n, "row": row, "list": shown_list}


def apart(a, b, gap):
    gap -= 1e-6  # pieces stacked exactly 8 apart are apart
    return a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1]


def prove(s):
    char_box = (0.35 * s.W, 0.35 * s.H, 0.65 * s.W, 0.80 * s.H)
    thumb = (0, 0.55 * s.H, 0.45 * s.W, s.H) if s.touch else None
    faults, count = [], 0
    for sit in situations(s):
        count += 1
        around = fixed_places(s, sit)
        mine = pieces(s, sit, around)
        label = f"{sit['phase']} / {sit['you']} / {sit['standing']} standing / clock {sit['clock']} / row " + \
                ("on" if sit["row"] else "off") + (" / list open" if sit["list"] else "")
        for p in mine:
            x0, y0, x1, y1 = p["at"]
            if not p["exception"] and not apart(p["at"], char_box, 0):
                faults.append(f"[{label}] {p['name']}: in the character box")
            if thumb and not p["held_only"] and not apart(p["at"], thumb, 0):
                faults.append(f"[{label}] {p['name']}: in the thumbstick quarter")
            if x0 < s.left() - 0.01 or x1 > s.right() + 0.01 or y0 < 0 or y1 > s.bottom() + 0.01:
                faults.append(f"[{label}] {p['name']}: off the safe area")
            if s.touch and p["name"].startswith(("Row", "Top strip")) and y1 > s.bar:
                faults.append(f"[{label}] {p['name']}: deeper than Roblox's top bar ({y1:.0f} > {s.bar:.0f})")
            for q in around:
                if not apart(p["at"], q["at"], 8):
                    faults.append(f"[{label}] {p['name']} and {q['name']}: closer than 8")
        for a, b in itertools.combinations(mine, 2):
            if not apart(a["at"], b["at"], 8):
                faults.append(f"[{label}] {a['name']} and {b['name']}: closer than 8")
    return faults, count


SCREENS = [
    Screen("Phone 667 x 375", 667, 375, True),
    Screen("Phone 844 x 390 (notch: 47 px each side, 21 under)", 844, 390, True, 47, 47, 21),
    Screen("Tablet 1024 x 768 (touch)", 1024, 768, True),
    Screen("Computer 1280 x 720", 1280, 720, False),
    Screen("Computer 1920 x 1080", 1920, 1080, False),
    Screen("Computer, short window 1280 x 600", 1280, 600, False),
]

if __name__ == "__main__":
    total = 0
    print(f"Oswald Bold read from {FONTS[-1]}")
    for words in TOAST_WORDS:
        print(f"The mock's AFK toast, in the text size at the largest text setting: {text_width('label', words):.0f} units wide")
    for s in SCREENS:
        faults, count = prove(s)
        print(f"== {s.label} ({s.W:.0f} x {s.H:.0f} {'px' if s.touch else 'units'}): {count} situations, "
              f"{len(faults)} faults")
        for f in sorted(set(faults))[:40]:
            print("   FAULT " + f)
        total += len(faults)
    print("\n== WHERE THE PIECES STAND (one situation of each kind)")
    for s in SCREENS:
        seen = set()
        for sit in situations(s):
            key = (sit["phase"], sit["you"] == "fighting", min(sit["standing"], 6), sit["row"], sit["clock"],
                   sit["list"])
            if key in seen:
                continue
            seen.add(key)
            mine = pieces(s, sit, fixed_places(s, sit))
            if not mine:
                continue
            print(f"\n  {s.label}: {sit['phase']}, {sit['you']}, {sit['standing']} standing, clock {sit['clock']}, "
                  f"row {'on' if sit['row'] else 'off'}" + (", player list open" if sit["list"] else ""))
            for p in mine:
                x0, y0, x1, y1 = p["at"]
                print(f"     {p['name']:<74} x {x0:6.0f} to {x1:6.0f}   y {y0:5.0f} to {y1:5.0f}")
    print("\n== BOT NAMES IN THE LAST-FIVE CARDS (a name that does not fit shrinks to the text floor, then ends in ...)")
    print("\n".join(name_fit_report()))
    print(f"\n{total} faults")
