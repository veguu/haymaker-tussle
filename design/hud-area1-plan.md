# HUD area 1: the round's information (plan, 2026-12-11)

This is a plan, not a build. It covers the first of the HUD's areas, taken alone as the owner asked ("One area at a
time", 12-07): the top strip, the fighters' row, the knockout feed, the small signs, the 3-2-1 and TUSSLE!, and what
the screen says when a round ends.

It was written from the sources only: the code as it stands today, the approved mock
(`design/style/hud_page/hud.src.html`, v50), the owner's answers, the 12-07 inventory and research in
`design/hud/area1_sources/`, and two vault notes (section 17). No earlier plan or check script was opened. Every
server and client fact in it was re-read in the code on 2026-12-11; section 14 lists where the 12-07 inventory was
out of date.

Each choice names what it rests on, in brackets: **[owner, date]** with the owner's words, **[mock]** with the
place in `hud.src.html`, **[code]** with file and line, **[research]** for a finding in
`area1_sources/research.md`, and **[mine]** for something I chose because no source decides it. Everything marked
[mine] is a starting value for the owner to overrule.

---

## 1. The layout proof (made first)

The proof is `design/hud/area1_layout_proof.py`; its output is `design/hud/area1_layout_proof.txt`. It was written
before any piece was described, and the sizes in the rest of this plan are the ones it passed with.

**What it does.** It reads the strings it measures from the lines that build them today and stops if one has gone
(bot names from the `Names` patterns at `src/shared/Config/BotLooks.luau:78` through the rule in
`src/shared/Core/BotLooks.luau:17-33`, the strip's words from `src/shared/Core/HudLogic.luau`, the toast and sign
words from the mock, the text floor from `src/shared/Tokens.luau:150`). It measures text with a real font file. It
then generates every situation from the game's own signals, lays out every piece that can be on screen in that
situation (area 1, the interim controls, the developer readouts, Roblox's own top bar, chat, player list and touch
controls), and checks every pair of rectangles, plus three more rules: no area-1 piece inside the character band
(35% to 80% of the height), none off the screen or inside a notch, and no text size under the floor of 15.

**The situations.** Phase (no round folder, Intermission idle, Intermission counting, Starting, Fighting,
RoundOver) x admin hold on or off x fighters standing (75, 51, 26, 25, 18, 17, 11, 10, 6, 5, 4, 3, 2, 1 in a
fight; 25, 5, 2 at the start; 1, 0, 14 and 3 at the end, because a round can end with several standing, section
7.6) x the row setting on or off x interim panel (none, kits, settings) x who is looking (player, staff with the
developer readouts, staff with the admin panel open) x Roblox's player list (turned off, or kept) x chat on a
phone (closed, open) x signs (none, all slots full) x feed (empty, full) x the big lettering (none, a countdown
number, TUSSLE!). That is 61,548 situations a pass over nine screens.

**The screens.** Phone 667 x 375; phone 844 x 390 with a 47 px notch each side and a 21 px bottom bar; touch
tablet 1024 x 768; windows 1024 x 576, 1280 x 720, 1366 x 768 and a short 1597 x 515 (the window shape that broke
the interim controls on 12-06); screens 1920 x 1080 and 2560 x 1440.

**The result.** Three passes, each over all nine screens:

| Pass | What changes | Faults with Roblox's player list off | More if the list is kept |
|---|---|---|---|
| 1 | test values as written | 0 | 4 |
| 2 | every text 15% wider | 0 | 4 |
| 3 | Roblox's top-bar buttons 80 px wider | 0 | 4 |

The four faults that appear only when Roblox's player list is kept are real and are the reason for owner question
2: on both phones the opened list covers the right end of the sign slot, and on the two largest screens an admin
round of 75 fighters reaches under the list. With the list off during a round there are none.

Listed but not counted as faults, and why:

- **Crossings of the big lettering.** The countdown number and TUSSLE! stand in the middle of the screen for about
  a second each, by the owner's word, and take no input. On small screens they cross Roblox's own windows (an open
  phone chat, the touch buttons, a kept player list) and a staff member's open admin panel. They never cross an
  area-1 piece or an interim control.
- **Overlaps that exist today between pieces that are not area 1**: the interim strip against the phone's chat and
  thumbstick zone, the speed bar against the touch buttons on the smallest phone, the staff Bloodlust readout
  against a kept player list. They are in the output so nobody mistakes them for new, and they belong to the
  interim controls and the later HUD areas.

**The smallest screen, everything on at once** (phone 667 x 375, a fight, chat open, signs up, feed full, TUSSLE!
showing; screen pixels):

| Piece | x0 | y0 | x1 | y1 | Size |
|---|---|---|---|---|---|
| Roblox's top-bar buttons | 0 | 0 | 164 | 58 | 164 x 58 |
| Top strip or row (one of the two) | 255 | 13 | 412 | 45 | 158 x 32 |
| Feed (pictures), two lines | 567 | 8 | 659 | 88 | 92 x 80 |
| Sign slot (right of the open chat) | 296 | 62 | 559 | 92 | 263 x 30 |
| Roblox chat when opened | 8 | 62 | 288 | 205 | 280 x 143 |
| Interim strip | 12 | 99 | 56 | 246 | 44 x 147 |
| TUSSLE! (about a second) | 172 | 146 | 495 | 229 | 323 x 83 |
| Roblox thumbstick zone | 0 | 206 | 200 | 375 | |
| Roblox jump and move buttons | 397 | 160 | 667 | 375 | |
| Interim speed bar | 232 | 340 | 435 | 350 | 202 x 9 |

The character band on that phone is y 131 to 300; no area-1 piece but the one-second lettering enters it. The same
table for 1280 x 720 is at the end of the output file.

**What the names proof shows** (same file, "NAMES"). On a card at 1280 x 720 and larger, all 25 bot names of a
normal round print whole and all 50 at the admin's cap; a 20-character player name is cut ("Xx_DarkSlayer..."). At
1024 x 576 eight of 25 bot names are cut on cards. In the feed with the list off every real bot name prints whole
on every screen. With the list kept, at 1024 wide no bot name fits and at 1280 wide 15 of 25 do. That is the second
reason for question 2.

## 2. What the proof does not cover

- **The font.** The owner's face is Lilita One [owner, 11-25: "font should be lilita one"]. It is not one of the 43
  families in Roblox's content folder on this PC, it is not installed in Windows, it is not in the project, and I
  could not confirm a Creator Store id for it. The proof measures with Fredoka One (built in, a similar rounded
  display face) and repeats every pass 15% wider. Lilita One's real widths are unmeasured.
- **Roblox's own sizes.** The top bar's 58 px, the buttons' 164 and 200 px, the chat window, the player list and
  the touch controls are test boxes. The build reads the live values (`GuiService.TopbarInset`,
  `TextChatService.ChatWindowConfiguration.AbsolutePosition` and `AbsoluteSize`); the player list has no such
  reading [research].
- **Anything inside a piece**: whether a head reads at 29 px, whether the cross covers a face well, whether the
  lean looks right with upright letters. Those are judged in Studio (build step 9).
- **Motion.** Rectangles are checked at rest. A sign sliding in from the left passes over nothing but empty band;
  that was checked by eye on the tables, not by the script.
- **Other HUD areas** (your own meters, moves, prompts) do not exist yet and are not in the proof. The interim
  controls stand in for them.
- **Consoles and the larger-text setting** (`PreferredTextSize`). The 15% pass gives some margin for larger text; a
  true 2x setting was not run.

## 3. What area 1 is

The sources disagree on the edge of the area, so this is my reading. `HANDOFF.md` lists five pieces; the brief adds
the round's end. I take area 1 as six pieces:

1. **The top strip**: one small plate in the top band that says what the round is doing when there is no row.
2. **The fighters' row**: one head per fighter in the top band, becoming cards at five.
3. **The feed**: who knocked out whom, at the top right.
4. **The small signs**: three slots under the band for short announcements.
5. **The countdown**: 3, 2, 1 and TUSSLE! in the middle of the screen.
6. **The round's end**: what the row, the strip and the signs do when the round is over.

Left out on purpose: the cloud round change agreed on 11-26 (it replaces `HT_MapFade` in `EnvironmentController`
and is its own piece), the results screen (parked by the owner), ARENA CLOSING (`ShrinkActive` is never set true in
the code today) and SPECTATING (`HT_Spectating` is read in six places and set nowhere). Their sign slots are kept
free so they can be added without moving anything.

## 4. Every state of every piece

Written before any colour, as the vault checklist asks. Two states of one piece always differ in shape, words or
presence, never in motion or colour alone.

| Piece | State | When (the signal) | How it differs from its other states |
|---|---|---|---|
| Top strip | absent | no `HT_RoundState`; Intermission with no `CountdownEnd`; Starting; a fight with the row on | not there |
| Top strip | next round | `Phase == "Intermission"` and `CountdownEnd` set | words "NEXT ROUND" and a running clock |
| Top strip | paused | `Paused == true` outside a fight | the one word "PAUSED", no clock, no shine |
| Top strip | standing | Fighting, row setting off, 3 or more standing | "N / T STANDING" |
| Top strip | final two | same, `Alive == 2` | "FINAL TWO", the red plate |
| Top strip | last one | same, `Alive <= 1` | "LAST ONE", the red plate |
| Row | absent | not Starting, Fighting or RoundOver; the row setting off | not there |
| Row | heads | 6 or more standing | rounded-square heads, knockout tab under each |
| Row | cards | 5 or fewer standing | wide cards: head, name, "N KO" |
| Row | plus plate | more heads than fit at 26 units (admin rounds) | heads, then a "+N" plate |
| A head or card | standing | the fighter's `Out` is false | full colour picture |
| A head or card | yours | the seat is the local player's | white edge, name "YOU" |
| A head or card | leader | most knockouts among those standing, at least 1 | crown above |
| A head or card | going out | `Out` turns true | grey picture, red cross drawn, then sinks and the row closes |
| A head or card | winner | RoundOver and the seat is `WinnerSeat` | stays, crown, scaled up |
| Feed | empty | no lines alive | not there |
| Feed line | knocked | RingOut with cause "knocked" | "A KO B" (phone: picture, KO, picture) |
| Feed line | fell | cause "fell" | "B FELL" (phone: picture, FELL) |
| Feed line | left | cause "left" | "B LEFT" (phone: picture, LEFT) |
| Sign | few left | `Alive` drops to 5, 4 or 3 in a fight | number block and "LEFT" |
| Sign | final two | `Alive` drops to 2 | "FINAL" and the number block after it, red |
| Sign | area | `HT_TrainingFree` changes on the local player | "TRAINING AREA" or "LOBBY AREA", small |
| Sign | toast | `HT_AFK` changes on the local player | a sentence on a plain slate strip, no number block |
| Sign | result | RoundOver | "NAME WINS", "YOU WIN" or "ROUND OVER" (section 7.6) |
| Countdown | number | Starting, beat 3, 2 or 1 | one white digit |
| Countdown | TUSSLE! | Starting seen turning into Fighting | the word, white on red |

## 5. Every colour that can reach the screen, and its one meaning

The owner's answers settle the direction: "Mock's look, no kit colours" (12-07), "Drop kit colours" (12-06, widened
12-07), "Mock: white edge, yellow crown", "Mock's word colours". So the fighter-identity colours of the mock are
gone and what remains must each mean one thing. This table is my reading of which mock colours survive [mine,
from the mock's palette]; the hexes are the mock's.

| Colour | Hex | The one thing it means | Where |
|---|---|---|---|
| Purple | #A63CD6 | the round's status | NEXT ROUND, N / T STANDING, 5 / 4 / 3 LEFT, LOBBY AREA |
| Red | #FF3B4E | the end is near, or out | FINAL TWO, LAST ONE, FINAL 2, the out cross, TUSSLE!'s block shadow |
| Slate | #8F8BD9 | neutral, nothing to act on | PAUSED, ROUND OVER, the AFK toast, every head and card ring, the +N plate |
| Gold | #FFCF00 | first place | the crown, the winner's banner |
| Teal | #1FCFC0 | the training area | TRAINING AREA only |
| White | #FFFFFF | yours; and plain lettering | your head's edge, countdown digits, TUSSLE!, feed names, "KO" |
| Cream | #FFF6E2 | secondary lettering | "N KO" on cards, the toast's sentence |
| Orange | #FFB46E | fell | the word FELL in the feed |
| Pale cyan | #9BE8EE | left | the word LEFT in the feed |
| Ink | #1D1040 | outline and shadow, no meaning | every ring, drop and letter outline |
| Dark plate | #12062E mixed with the hue | the body of a plate | plate fills and print, as the mock mixes them |

Colours that arrive as data, not chosen here, and are shown as they are: players' head pictures and the bots'
portraits. An out fighter's picture is greyed (brightness .72 [mock]) so the red cross is the only red on it.

Two things to know. First, 3 LEFT uses the same purple as 5 and 4; the mock deepens the plate for it, and I dropped
that because a darker purple would be a second meaning the owner never asked for and his word on the last five is
that it "is overdoing it, its not like they're in danger or anything" [owner]. Second, the interim controls on the
same screen use a different table (`Tone`: yellow #FFD23F for ON, red #F0525A for refused). Gold-for-first and
yellow-for-ON are close on screen, and so are the two reds. That clash cannot be settled inside area 1: it is owner
question 1.

## 6. Lettering, scale and the lean

**Scale.** The mock is drawn on a 1920 x 1080 stage. A design unit here is two thirds of a mock pixel, so the
layout is written at 1280 x 720 and multiplied by `s = clamp(min(W / 1280, H / 720), 0.92, 1.5)` [mine]. The top of
1.5 makes a 1080p screen match the mock pixel for pixel; the bottom of 0.92 is the interim controls' own floor
[code, `InterimHud.luau:317-323`], so the two never drift apart on small windows. Below 500 px of height the phone
layout is used instead, with its own fixed sizes and no scaling down [mine]; the switch is by viewport height and
`UserInputService.PreferredInput`, re-read when either changes.

**From CSS pixels to TextSize.** A CSS `font-size` is the em; Roblox's `TextSize` is the line height. This project
measured 1.463 for Oswald on 11-16 [research]; Fredoka One's own table says 1.210. So a mock size of 25 px is an em
of 16.7 units, and the TextSize that gives that em is 16.7 times the face's ratio, about 20 for a face near 1.2.
The sizes in this plan are TextSizes in units and were chosen to match the mock's em with Fredoka One's ratio; when
Lilita One is in hand they are re-derived from its ratio in build step 1. None is under 15 at scale 1, and at the
0.92 floor the smallest (15) is 13.8 px on screen, which is the same allowance the interim controls already take.

**Lilita One in Roblox.** Unconfirmed, so it is an open question and the first build step, not an assumption.
Nothing in `src` uses `Font.fromId` and the word "Lilita" appears nowhere in it [code, searched today]. If the
Creator Store has it, text uses `Font.fromId`. If not, the fallback is Fredoka One and the owner is told before
anything is built on it.

**The lean.** The owner's word is "lean is good, make sure its centered" (11-24). The mock leans plates 13 degrees
and cards 11, with italic lettering. Roblox cannot skew a frame or slant a font, so: the plates are images (a
leaned plate drawn once in Blender as a nine-slice with tintable layers: fill, print, ink ring, hard drop), and the
lettering on them is real text, upright [mine]. Upright letters on a leaned plate is a visible step away from the
mock and is owner question 4. The countdown digits and TUSSLE! are larger than text can be drawn well and are
images in any case (section 7.5), so they keep the mock's exact lean and tilt.

**Outlines.** Every letter that sits on the world and not on a plate (the feed, the countdown, TUSSLE!) carries an
ink outline (`UIStroke`) and a hard drop one step down and right, as the mock draws them [mock; research: plate-less
lettering needs an outline].

## 7. The pieces

### 7.1 The top strip

**Now.** Nothing in the game draws it. `Core/HudLogic.luau` already decides its words (`strip`: "NEXT ROUND" with
the count as a bare number of seconds, "ROUND OVER", "FINAL TWO" at 2, "LAST ONE" at 1 or fewer, "STANDING"
otherwise; hidden for no phase, for Starting, and for an Intermission with no countdown) and it has no caller in
the client [code, re-read today]. The mock draws the specimens at 56 px tall with 25 px letters: "NEXT ROUND 0:08",
"18 / 25 STANDING", "FINAL TWO", "LAST ONE", "ROUND OVER" [mock, lines 1149-1158].

**Intended result.** One leaned plate centred in the top band at y 30 units, 40 units tall, as wide as its words
plus 25 units each side, letters at TextSize 22. It is a single plate for number and words together [owner: one
plate]. It carries no round number and no blue [owner, 11-18]. Its print drifts slowly across (7 s a pass in the
arena [mock]) and a shine crosses it now and then, each plate on its own timer between 11 and 17.4 s so two never
shine together [owner: "i dont like how it all shines at the same time"; mock]. On a phone it is 32 px tall with
17 px letters at y 29 [mock's phone banner, 246 x 32 with 15 px letters; raised to 17 so the TextSize clears the
floor].

It shows in four situations and no others. In an Intermission with a countdown it reads "NEXT ROUND 0:15" in
purple, the clock in minutes and seconds [owner, 11-22: the clock form] counting down once a second from
`CountdownEnd - workspace:GetServerTimeNow()`; `HudLogic.strip` returns bare seconds today, so the build adds the
clock form to that pure function with a spec, and the controller prints what it returns. When an admin holds the
round (`Paused`) and no fight is on, it reads "PAUSED" on slate with no clock and no shine [mine; the hold exists
in code and nothing tells a player why the clock stopped]. During Starting it is hidden [owner: "when a round
starts, don't have that thing at the top ... just remove that completely"]. In a fight it shows only for a player
who has turned the row off in settings (`roster` in `PlayerSettings`), reading "18 / 25 STANDING" in purple, then
"FINAL TWO" and "LAST ONE" in red. On a phone it also stands in for the row when more than ten are standing
(section 7.2). The strip and the row are never on screen together: they share the band. At RoundOver `HudLogic.strip` returns
"ROUND OVER"; with the row on, the band belongs to the held row and the result is a sign (section 7.6), so the
strip prints that word only for a player who has the row off [mine].

**Motion.** It arrives with the mock's slam (0.3 s: from above and larger, landing with a small overshoot) and
leaves with the mock's leave (0.26 s, sliding right and fading). When its words change (STANDING to FINAL TWO) the
old plate leaves and the new one slams; when only the number changes, the digits swap with no motion, so a ticking
clock is calm.

**Preserved.** `HudLogic.strip`'s words and hide rules. The interim strip, speed bar and panels are not touched.

**Needs.** `HT_RoundState` attributes `Phase`, `CountdownEnd`, `Paused`, `Alive`, `Total`
[code, `RoundService.luau:130-151`]. `Total` is published as the fighters at the round's start; the build prints
`max(Alive, Total)` so a mid-round admin spawn cannot show "26 / 25".

**Unsure.** Whether PAUSED should be seen by players at all or only staff. The clock when the server time is
behind: it clamps at 0:00 and stays until the phase changes.

**Acceptance.** In Studio with a round counting: the plate is centred on the screen's middle within a pixel at
every test size, the clock ticks once a second and reaches 0:00 as Starting begins, the plate is gone during
Starting, and with the row setting off the three fight wordings appear at the right counts. No blue, no round
number, no other piece under it.

### 7.2 The fighters' row

**Now.** Not drawn. `Core/RosterLogic.luau` (`fit`, `slot`, `leader`, `approach`, `spring`), `RosterFrames` and
`BotPortrait.make(parent, model, zIndex)` exist with no caller [code]. The server publishes no roster: no seat, no
knockout count, no out flag. The only per-fighter facts a client can see are the `HT_Fighter` tag and attributes
on models, which streaming can withhold and which are removed at the round's end [code, `finishRound` 320-330;
research].

**Intended result.** A row of heads across the top band, centred on the screen's middle [owner: "Move chat, row
centred"], one per fighter standing, in seat order so nobody's place jumps when someone else scores.

*Six or more standing.* Each head is a rounded square (corner 30% of its size [mock]) holding the fighter's head
picture inside a slate ring with an ink line. The pitch from one head to the next is the smaller of 42.67 units and
the free band divided by the number of heads, and a head is 84% of the pitch [mock: r = .42 pitch]. The free band is
measured live: from Roblox's buttons (`GuiService.TopbarInset`) to the right edge, taking the smaller half so the
row stays centred. At 1280 x 720 with 25 fighters that gives a pitch of 34.6 px and heads of 29 px; at 1080p, 60 px
and 50 px. This is wider than the mock's fixed 1150 px span (which gives 39 px heads at 1080p) because the owner
said of the first build "the profiles are TOO small ... make the profile more visible" and that the row should be
"how it was originally, but obviously theres a max to how big it can be" [owner, 11-25]; the 42.67-unit cap is the
mock's maximum [mock: min(64, ...)]. If the heads cannot be centred on the screen at 26 units each (a narrow window
with a wide top bar), the row is centred in the free span instead, and that is the only case where it leaves the
middle [mine].

Each head carries its knockout count from the first second, starting at 0 [owner: "everybody starts off at 0"]. The
mock puts the count on a small tab at the head's lower right with a digit about 8 units tall. That is under the
text floor and at 25 heads it would sit on the face, so here the tab is a white pill with an ink digit at TextSize
15 centred under the head, overlapping its bottom edge by 6 units [mine; a flagged step from the mock]. Your own
head has a white edge inside the ink line [owner: "Mock: white edge"]. The leader among those standing (most
knockouts, at least one, ties going to whoever reached the count first, by `RosterLogic.leader`) wears the mock's
gold crown centred above the head, bobbing 2 px and 7 degrees every 2.2 s [mock].

*Five or fewer.* The heads stretch into cards [owner: "when theres 5 left u can make it like a rectangle"]. A card
is a leaned plate 41 units tall whose width is the free band shared by five (between 108 and 172 units), with the
head at the left, the name at TextSize 16 and "N KO" in cream at TextSize 15 under it [mock: 186 x 62, name 18.6,
count 14.9]. Your card reads "YOU" [mock]. A bot's card prints its name without the leading "BOT " and wears a
small BOT tab on the picture, so "Granite Junior" fits where "BOT Granite Junior" would not [mine, from "Pictures
with KO ... bot's marked BOT"]. Names too long for the card are cut with an ellipsis; the proof lists which. The
change from heads to cards takes 0.46 s with the mock's springy curve, and there is no danger look to it: no red,
no pulse [owner].

*More than fit* (an admin round of 51 or 75). As many heads as fit at 26 units, then a slate "+N" plate two heads
wide [mine]. A normal round of 25 never reaches this on any test screen.

*On a phone.* The band between Roblox's buttons and the feed is about 331 px. Ten or fewer standing: heads at a
33 px pitch with no tabs, as the mock's phone page draws them. Five or fewer: small cards of head plus count, no
name. More than ten: the row gives way to the count plate "18 / 25 STANDING" (section 7.1) [mine]. That last rule
is the part of this piece I am least sure the owner wants, and it is question 6.

**Going out, beat by beat** [mock]. At the moment a fighter's `Out` turns true the picture drops to grey. Two red
bars, 4 units thick with a 2-unit ink line, are drawn corner to corner over the picture only [owner: red cross
over the PICTURE only], each in 0.12 s, the second 0.1 s after the first. After 0.35 s the head sinks 26 units and
fades over 0.35 s. At 0.76 s the row closes the gap, the others sliding to their new places over 0.38 s. A leaver
gets the same cross [mine; the server sends "left" through the same event]. Several outs in one batch run
together, not one after another.

**Preserved.** `RosterLogic` and `BotPortrait` are used as they are. The `roster` setting hides the row.

**Needs.** The server roster of section 8, since nothing a client has today can drive this. Head pictures by
`rbxthumb://type=AvatarHeadShot&id=<UserId>&w=150&h=150`; bot portraits by `BotPortrait.make`, which needs the
bot's model and its `HT_Look` (TestBot1 has none and gets a plain slate head).

**Unsure.** Whether 29 px heads at 25 fighters on a 720p window are big enough for the owner; the references run
from 3.7% to 7.7% of the height and this is 4.0% [research]. Whether sinking out is right when RIVALS and BedWars
keep outs visible [research]; I kept the mock. Whether the count under the head reads better than the mock's corner
tab.

**Acceptance.** A 25-bot round in Studio at 1280 x 720 and 1920 x 1080: the row is centred within a pixel, every
head has a count that starts at 0 and rises on the right head when its fighter scores, the crown sits on the right
head and moves when the lead changes, an out head greys, is crossed, sinks and the row closes without any head
jumping to a new order, and at five the cards arrive with names that match the players. Then the same at
667 x 375 in the device emulator.

### 7.3 The feed

**Now.** Not drawn. The server fires `ringOut:FireAllClients(out.name, credited, cause)` with cause "knocked",
"fell" or "left" [code, `RoundService.luau:341`]; `HudLogic.feedLine` words them as "{attacker} knocked out
{victim}", "{victim} fell", "{victim} left" [code]. The mock draws lettering only, no plates, at the top right:
names uncoloured, the verbs KO in white, FELL in orange, LEFT in pale cyan, newest on top, four lines at most
[mock, lines 1167-1187; owner: "Mock's word colours"].

**Intended result.** A column of up to four lines under the top band at the right, right-aligned to the screen's
margin, each line TextSize 18 with the ink outline and drop: "Spike KO Granite Junior", "Dock FELL", "Hush LEFT".
Your own name prints as "YOU" [mock]. The verbs follow the mock, so `HudLogic.feedLine` gains the three short
forms (with its spec) and the long sentences are retired. A new line slides in from the right over 0.3 s and pushes
the others down; a line fades after 6 s [mine: the references hold 5 to 10 s and the first build's 2 s was too
short to read; research]. A fifth line removes the oldest at once. Each name is cut with an ellipsis at half the
line's room.

On a phone the owner's answer is "Pictures with KO": each line is two 30 px head pictures with KO between them, a
bot's picture marked BOT, FELL or LEFT beside a single picture. Two lines at most, in the band's right end.

The column's left edge is 12 units right of the sign slots and it never comes lower than the third slot, so the
signs and the feed cannot meet. Where the column's right edge sits depends on Roblox's player list (question 2).

**Preserved.** The three causes and their order of arguments.

**Needs.** The event must carry seats so a line can find its pictures and so two bots with the same name cannot be
confused, and a batch number so events from an earlier round are dropped (section 8). The client connects to the
event before it reads the roster, so an out during loading is not lost [research].

**Unsure.** Six seconds. Whether "LEFT" should show at all during a fight or only matter in the row.

**Acceptance.** Knock three bots out within a second: three lines appear in the order the server sent them, the
right names, the right verbs in the right colours, none overlapping a sign or the row, and all gone six seconds
later. On the phone emulator, pictures in place of names.

### 7.4 The small signs

**Now.** Not drawn. The mock stacks announcements in slots under the strip, 56 px apart from y 112, centred
[mock]: "5 LEFT" style banners with a number block, "FINAL 2" in red, area signs, and a plain strip for sentences.

**Intended result.** Three slots centred under the band, each 33 units tall and up to 320 units wide, 37 units
apart, the first starting 4 units under the row. A sign takes the highest free slot, slides in from the left and
leaves to the right [owner: glide in from the left, out to the right; mock: slidein 0.3 s, leave 0.26 s]. Signs are
small, with their label printed into the plate and not pasted on it [owner]. If all three slots are full the
oldest leaves early. Nothing here covers the whole screen [owner].

The signs and what raises them:

- **5 LEFT, 4 LEFT, 3 LEFT.** Purple plate, the number on a block at the left (digits TextSize 25), "LEFT" at 20
  [mock, line 1200]. Raised when `Alive` is seen to drop to that count during Fighting, once a round each; if a
  batch takes the count from 6 to 3, only "3 LEFT" shows. It holds 1.8 s [mock], or as long as its voice line if
  that is longer.
- **FINAL 2.** Red plate, "FINAL" then the number block [mock]. Same rule at 2.
- **TRAINING AREA / LOBBY AREA.** Teal and purple, smaller letters (TextSize 16), raised when the local player's
  `HT_TrainingFree` changes. Quick: 0.14 s in, 1.3 s on screen [owner: "make the popup QUICK"].
- **The AFK toast.** A plain slate strip with one sentence in cream at TextSize 15, the mock's words exactly:
  "AFK on. You'll sit out the next round." and "AFK off. You're in for the next round." Raised when the local
  player's `HT_AFK` attribute changes (the server is the one that sets it, `RoundService.luau:703-720`), held 3 s
  [mine: eight words at reading pace; the mock holds 2.6 s].
- **The round's result** (section 7.6).

While an interim panel is open the signs, the feed and the countdown are hidden and a sign that would have been
raised is dropped, not queued [mine]: a panel is the one thing being looked at, and a five-second-old "5 LEFT" is
wrong by the time it could show. On a phone there is one slot, and when the chat is open it moves to the right of
the chat window; a toast too long for that room wraps to two lines.

Quest messages (`QuestService` sends "Quest done: ... claim it at the board") belong in these slots too, on the
same plain strip, when quests get their HUD; no slot is designed for them here beyond leaving the third free.

**Preserved.** The mock's two AFK sentences. The area signs' speed.

**Needs.** `Alive`, the two player attributes, and the voice line lengths in `VoiceLines` (1.52, 1.2, 1.16, 1.51 s;
every id is still empty).

**Unsure.** Whether "3 LEFT" earns a sign at all when the cards have just arrived at 5.

**Acceptance.** In a bot round: each count sign appears once at its count, in its colour, in the top slot, and is
gone on time; walking into and out of the training area raises the two area signs and they never overlap the feed
or the row; pressing AFK raises the right sentence.

### 7.5 The countdown: 3, 2, 1, TUSSLE!

**Now.** Not drawn. `StartingSeconds` is 4 [code, `GameConfig.luau:246-259`]. During Starting the server sets
`CountdownEnd`; at `beginFight` (403-419) it clears the hold and sets Fighting, where `CountdownEnd` is nil. The
first second of Starting is under the full-screen `HT_MapFade`. `HudLogic.countBeat` gives the beat.

**Intended result.** The owner's words: "a white number ... frameless ... don't add any effects", and for the word,
"I like the white on red". No flashes [owner].

Each digit is white with a thick ink ring and a hard drop, about 37% of the screen's height tall (the mock's 400 px
on 1080), standing in the middle of the screen. It arrives out of nothing in 0.34 s (from a speck, to 114%, to 96%,
to rest), stands, and at 0.66 s leaves in 0.24 s by growing to 150% and fading [mock]. The digits come one second
apart, driven by the beat value changing and never by `CountdownEnd` changing, so an admin moving the clock cannot
replay a digit [research]. The beat is `HudLogic.countBeat(now, finish, goSeconds)` (3, 2, 1 in the last three
seconds, 0 for the word, nil otherwise), and `HudLogic.countLate` already skips a digit first seen late in its
second [code, `HudLogic.luau:92-111`]. Digits show only while `Phase == "Starting"`.

TUSSLE! is seven white letters with the ink ring and a red block shadow, the whole word tilted 4 degrees, about 22%
of the height tall and 86% of the height wide. The letters slam in one after another 45 ms apart, 0.38 s each; the
word stands 1.15 s and leaves the way the digits do [mock, lines 1303-1320]. It is raised when this client sees
Starting turn into Fighting, and only then: a player who joins mid-fight sees none, and a held round (`Paused`)
shows no digits because the server has no end time to count to.

Both are images, not text. Digits this large are past what `TextSize` draws cleanly (the limit of 100 is from
memory and unverified, which is one more reason not to lean on it), and images keep the mock's lean and tilt
exactly. They are made in Blender from the font itself: Text objects in Lilita One converted to curves, an emission
material, a transparent film, one render per glyph (3, 2, 1, and T, U, S, L, E, !) with the ring and shadow as
separate tintable layers. That needs the font file on this PC, which needs the owner's leave to download
(question 3).

The middle of the screen is the character's band, and this is the one piece allowed in it, for about a second at a
time, by the owner's word. It crosses Roblox's windows on a phone (proof, section 1).

**Preserved.** `HudLogic.countBeat`. `HT_MapFade` is left alone; the digit "3" may be partly under it, as today's
timing has it.

**Needs.** `Phase`, `CountdownEnd`, nine glyph images.

**Unsure.** Whether "3" is visible at all under the map fade, which can only be seen in Studio. Sound and voice
(section 9).

**Acceptance.** Film a round start from the game camera at real speed: three digits a second apart, each gone
before the next, TUSSLE! on the frame the fighters are released, nothing else moving in the middle of the screen,
no flash. Then join a running fight with a second client and confirm nothing shows.

### 7.6 The round's end

**Now.** Not drawn, and the mock has no winner piece [inventory: mock gaps]. The server sets `Winner` to the
winner's name or "" [code, `RoundService.luau:314, 326, 448`], removes the `HT_Fighter` tags, and holds RoundOver
for `RoundOverSeconds` (6). `Alive` at RoundOver is not always 1 or 0: a round can end with several standing when
only bots remain (`EndWhenOnlyBots`), when an admin's fight limit runs out, or on AdminStop, which also passes
through RoundOver within a frame.

**Intended result.** At RoundOver the row stays as it was at the last moment of the fight; because the tags are
gone, it is the client's kept copy of the roster that holds it. If there is a winner, the winner's head or card
scales up by a fifth with the crown on it and the others grey without crosses [mine]. A result sign takes the top
slot: a gold plate reading "GRANITE JUNIOR WINS" with the winner's head picture in the plate's end block, or
"YOU WIN" on the winner's own screen; a slate "ROUND OVER" when `Winner` is "" [mine; naming the winner follows
Arsenal, BedWars and RIVALS, research]. A name too long for the plate is cut with an ellipsis (a 20-character name
of wide letters does not fit; the proof lists it). The sign holds for the whole of RoundOver and leaves when the
phase changes. The feed's lines run out their own six seconds. Then the row leaves upward together over 0.26 s and
the Intermission's strip arrives when its countdown does.

The controller acts on the phase it sees now, not on each change it is told about, so AdminStop's one-frame
RoundOver raises nothing.

**Preserved.** The server's timing. No results screen is added.

**Needs.** `WinnerSeat` beside `Winner`, so the picture and the crown go to the right fighter when two share a
name (section 8).

**Unsure.** What a bot-only ending should say; the owner has that question open already (`HANDOFF.md`) and it is
repeated as question 7. Whether the winner's own screen wants more than a sign; that is the parked results screen.

**Acceptance.** End three rounds in Studio: one won by the player ("YOU WIN", crown on your head), one won by a
bot (its name and portrait), one ended by AdminStop (nothing shown). In each, the row holds still for the six
seconds and is gone before the strip returns.

## 8. What the project must supply

**New server data** (the one change outside the HUD; pure rules in `src/shared/Core/` with specs, the service only
calls them):

- A `Fighters` folder under `HT_RoundState`, one child per fighter for the round, with attributes `Seat` (1..n,
  fixed for the round), `Name`, `UserId` (0 for a bot), `Bot`, `Look` (a bot's look id), `KOs`, `KOSeq` (a counter
  stamped when `KOs` last rose, for the crown's tie-break) and `Out`. Published at the start of Starting, cleared
  when the next Intermission begins. The client never reads fighter facts from character models [research:
  streaming].
- `RingOut` gains three arguments after the present three, so nothing that reads it today breaks: the victim's
  seat, the attacker's seat or 0, and the batch number. A batch (`EliminationBatchSeconds` is 0.5) is sent in the
  order the fighters went out.
- `WinnerSeat` on `HT_RoundState`, 0 when there is none.

**New pure functions**: the strip's clock form and the feed's three short lines in `HudLogic`, each with its spec.

**Client.** One controller for the area, its own `ScreenGui` (`ResetOnSpawn` false, `DisplayOrder` 4 so it sits
under the interim dim at 5 and the interim controls at 6, `ScreenInsets` set so its own coordinates start at the
screen's top and the band can use the top bar's height). It waits for the folder with `ChildAdded`, never a timed
wait. It is hidden with every other gui during an ultimate's cutscene by the code that already does that
(`UltimateController`).

**Images, all made in Blender** (the named tool for each): the leaned plate nine-slice with tintable layers and the
card plate (mesh planes with a sheared top view, rendered orthographic with a transparent film); the two print
tiles and the crown, redrawn from the approved shapes in the mock as curves; the nine countdown glyphs (Text
objects, section 7.5); the BOT tab. No image is computed by a script. Uploading them to Roblox waits for the
owner's word.

## 9. Sound, voice and touch

No sound is fitted in this plan. The owner rejected the UI sounds as "too retro sounding" and
`design/ui-sounds-plan.md` is still unanswered, so every moment here has a named sound role and plays nothing until
that plan is settled: strip arrive, sign arrive, count sign, out (one cue for a whole batch, never one per
fighter), cards arrive, countdown beat, TUSSLE!, result. The `SoundBank` entries `cd_3`, `cd_2`, `cd_1`,
`round_go`, `ring_out` and `last_5` to `last_2` are not played [research]. Where a voice line exists for a moment
(the owner's recordings; all ids are empty today) the voice replaces the sound, it is not laid over it. The owner
has said the countdown gets voice and sounds ("its your call but generally yes for all"); who voices it is his
(question 8).

## 10. Reduced Motion

`HudMotion.reduced()` (the override, or `GuiService.ReducedMotionEnabled`) is read by every piece. With it on:
plates and signs appear and vanish with a 0.1 s fade and no slide, slam or overshoot; the print does not drift and
nothing shines; the crown does not bob; an out head greys and is crossed at once, then is removed with a fade and
the row re-lays without sliding; digits and TUSSLE! appear at rest size and fade. Every state still differs from
the others by shape or words, so nothing is lost. Windows with animations turned off may report this as on, which
would make the owner's own PC show the reduced version [research]; the build logs the value once at start so that
is not mistaken for a bug.

## 11. Three things outside area 1 that this plan has to move

- **Roblox's chat** goes to the lower left on devices that are not touch [owner: "Move chat, row centred"], through
  `TextChatService.ChatWindowConfiguration`. Its height is set from the room under the interim strip so the two do
  not meet on short windows (they would at 1597 x 515 at full height), and its width is kept short of the staff
  readouts over the speed bar. On touch devices it stays where Roblox puts it.
- **The staff's ADMIN opener** sits at the lower left today, where the chat now lands, and Roblox's windows draw
  above ours. The proof places the opener right of the interim strip, just above the chat, and hides the chat
  while the admin panel is open. That is a change to a staff tool and is question 5.
- **Two developer labels** (`HT_MoveReadout` under the top bar and `HT_FeelMark` at y 44) sit exactly where the
  first two sign slots go. The proof moves both to the lower right corner: one position line each in
  `MovementController` and `FeelLogController`. Staff-only, no player sees them.

## 12. Build steps

Done in this order, the no-Studio steps first, then one Studio visit.

1. **Studio (short, first because everything hangs on it).** Look for Lilita One in the Creator Store's fonts. If
   found, measure it with `TextService:GetTextBoundsAsync` for every string in the proof and write the numbers
   down; read `GuiService.TopbarInset` and the chat window's size at three window sizes. Close Studio.
2. **No Studio.** Put the measured widths and Roblox sizes into the proof in place of the stand-ins and re-run it.
   Fix the layout if anything fails.
3. **No Studio.** Server: the roster rules and their specs in `Core`, the `Fighters` folder, the widened
   `RingOut`, `WinnerSeat`. The four checks.
4. **No Studio.** `HudLogic`: clock form and short feed lines, with specs.
5. **No Studio (Blender).** The plate, card, print, crown, BOT tab and glyph images.
6. **No Studio.** The controller and its pieces, in the order strip, row, feed, signs, countdown, round's end,
   reading only the signals named above. The chat settings, the opener and the two developer labels.
7. **No Studio.** A script that reads the built gui's `AbsolutePosition` and `AbsoluteSize` for every piece and
   compares them with the proof's rectangles, ready to run in play.
8. **Studio.** Upload the images (with the owner's word).
9. **Studio, one visit.** Run step 7's script at each test size in the device emulator; then each piece's
   acceptance check; film a whole round at real speed from the game camera for the owner; phone checks last
   [owner]. Save and close.

## 13. Where this differs from the mock, in one place

- No fighter colours anywhere; rings are slate [owner].
- Lettering on plates is upright [Roblox cannot slant it; question 4].
- The row uses the free band, not a fixed 1150 px span [owner's words on size].
- The knockout count is under the head at a readable size, not on a corner tab [text floor; mine].
- The feed's lines expire, after 6 s [the mock's never do].
- 3 LEFT is the same purple as 5 and 4 [one meaning per colour].
- The mock stops its row at three and has no winner piece; sections 7.2 and 7.6 fill both [mine].
- A PAUSED strip, a "+N" plate and the phone's count-for-row rule are not in the mock [mine].
- ARENA CLOSING and SPECTATING are drawn in the mock and not built, because nothing in the game raises them.

## 14. Where the 12-07 inventory was wrong today

The server contract it describes is still exact, line for line. These points were not:

1. It says `Alive` at RoundOver is 1 or 0. It can be 2 or more (bots-only ending, the admin's fight limit,
   AdminStop).
2. The map display-name lines it cites have moved in `MapEnvironments` (now 981, 1277 and 1565; 671 and 278-279
   are unchanged).
3. `HudPreview`'s "fell" command also lowers `Alive` (88-90), and its "clear" destroys the real folder only if an
   earlier preview command adopted it (67-70).
4. `HT_Spectating` has more readers than it lists (`SpecialController`, `KnockbackService`, `MoveService`,
   `SpecialService`, `StatusService` as well); still no setter.
5. `CoinsEarned` fires only when something was paid (`RewardService:85`), and its hits label stops at "25 hits".
6. `HT_Ult` and `HT_UltReady` player attributes exist (`UltimateService:103-104`); it does not list them.
7. Its `HANDOFF.md` line numbers (7343-7353) have shifted to about 7370-7380.
8. It refers to measured Roblox font numbers as if a file held them; there is no such file in the project, and
   Lilita One is on neither this PC nor Roblox's built-in list.

Nothing new has been added to the game for this area since 12-07: no knockout counts, no chat code, no new remotes.

## 15. What I could not check

- Whether Lilita One can be used in Roblox, and its real widths.
- Roblox's real top bar, chat, player list and touch control sizes; the `TextSize` limit.
- Anything that needs Studio: how a piece looks, whether "3" shows under the map fade, the Reduced Motion value on
  the owner's PC.
- The mock was read as code, not rendered; its numbers were spot-checked at the cited lines, not all 293 inventory
  items.
- `HudLogic.countBeat` was read, not run.
- This plan has not been through the independent reviewer.

## 16. Questions only the owner can answer

Each has my recommendation; none is answered by a source.

1. **Two colour tables on one screen.** Area 1 uses the mock's colours (gold for first place, red for out); the
   interim controls use yellow for ON and a different red for refused. Keep the mock's for area 1 and bring the
   interim controls over when their area is done (my recommendation), or use the interim table for both?
2. **Roblox's player list during a round.** It cannot be detected and it sits where the feed goes. Turn it off
   from Starting to RoundOver and back on in the lobby (my recommendation: no faults, whole names), or keep it and
   accept cut names in the feed and a covered sign on phones?
3. **The font file.** May I download Lilita One (Google Fonts, open licence) to this PC to measure it and to make
   the countdown glyphs in Blender, and upload the finished images? Recommended: yes.
4. **Upright letters on leaned plates.** Roblox cannot slant text. Upright text on leaned plates, with only 3-2-1
   and TUSSLE! as leaned images (my recommendation: real text stays sharp and can show any name), or every fixed
   word as a leaned image with only names and numbers upright?
5. **The ADMIN opener.** The chat lands on it. Move the opener beside the interim strip and hide chat while the
   admin panel is open (my recommendation), or leave chat at the top left for staff?
6. **A phone with more than ten standing.** A count plate until ten are left, then heads (my recommendation), or
   two rows of very small heads from the start?
7. **A round that ends with only bots.** Name the bot as the winner with its portrait (my recommendation, it is
   what the server reports), or show "ROUND OVER" with no winner?
8. **The countdown's voice.** Your own recordings for 3, 2, 1 and TUSSLE!, or sound only? This is question 1 of
   `design/ui-sounds-plan.md`, still open; nothing plays until it is answered.

### The owner's answers (2026-12-11): "go with all your recommendations"

1. The mock's colours for area 1; the interim controls come over when their area is done.
2. Roblox's player list is turned off from Starting to RoundOver and back on in the lobby.
3. Yes: download Lilita One (Google Fonts, open licence), measure it, make the countdown images in Blender, and
   upload the finished images.
4. Upright text on leaned plates; only 3-2-1 and TUSSLE! are leaned images.
5. The ADMIN opener moves beside the interim strip; chat hides while the admin panel is open.
6. On a phone with more than ten standing: a count plate until ten are left, then heads.
7. A bots-only ending names the winning bot with its portrait.
8. No recommendation was given for the voice, so this one is my reading (Claude's), not a recommendation the
   owner chose: sound only for now, no recorded voice. It keeps `design/ui-sounds-plan.md` question 1 open for
   the owner, and nothing about the countdown's look depends on it.

## 17. Vault notes used

- `56 Field Notes/Code-Built UI - Lay Out the Whole Screen at the Smallest Window First.md`
- `56 Field Notes/Session Review - Haymaker interim controls UI (2026-12-06).md` (its checklist: whole screen at
  the smallest window, states before colours, every colour against one meaning table, strings from the sending
  code, real bot names, signals from their setters, the middle band kept clear, settled answers not re-asked)
