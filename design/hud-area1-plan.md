# HUD area 1: the round's information. Design plan (fourth attempt, written fresh 2026-12-11; fixed in place 2026-12-11 on the owner's word, "Fix it")

Nothing in this plan is built. It is for the owner's review. The layout proof that goes with it is
`design/hud/area1_check.py`, and its output is `design/hud/area1_check.txt` (rerun 2026-12-11 with the OUT card and
the knockout callout of sections 5.9 and 5.10 in it: 2,043,828 situations, 0 faults).

## 1. What this plan is, and what it rests on

Area 1 is everything on screen that tells you about the round: the strip at the top (the clock to the next round, how
many still stand, who won), the fighters' row (head pictures, bot portraits, knockout counts, the crown, the mark on
YOUR picture, the bigger row for the last five), the knockout feed, the small signs (the last-player calls with the
owner's voice lines, the area signs, the AFK note, and two signs that are designed but have no live signal yet), the
3-2-1 countdown and TUSSLE!, the end of a round, and the look they all share. The other HUD areas (moves, ultimate,
clash, name tags, the spectate panel, the payout, settings) are not designed here. This plan only keeps their room
clear.

**Changed 2026-12-11, later: no BOT marks.** The owner's "Yes, drop BOT tags": bots must look like players, so
nothing in area 1 marks a bot. `Config/BotLooks.luau` now builds player-like names ("%s", "its_%s", "%sPlayz"), names
are printed exactly as the game builds them, bots follow the one name rule like everyone (no "never cut" exception:
there is no longer any way to tell a bot by its name), the callout reads "KO <name>", the winner call shows a bot like
a player, and the grey silhouette fallback carries no mark. Older figures in sections 5.3, 5.4 and 5.10 that were
measured on the old, longer "BOT ..." names are replaced by the proof's current output in `design/hud/area1_check.txt`.

**Fixed in place, 2026-12-11.** The owner's answers of that day are written into the plan and recorded in section
12: the mock's colours (so my purple for LAST ONE is gone, section 5.1); Roblox's player list off during a round;
upright lettering, with only 3-2-1 and TUSSLE! as leaned images (section 3); every name printed as the game builds it
(section 5.3; the BOT marks were later dropped, see the note above); when a bot's portrait is made and what stands in for it (section 5.3); who sees what
(section 5.8, new); the countdown's "one thin ink outline" (section 5.6); and the proof rerun (section 8). Added
after that, on his answer to Q11 ("Design them here"): the OUT card (section 5.9) and the knockout callout (section
5.10), with the shared module `Ui/Candy` now read from its real code (section 5.1).

**And a later decision the same day, which wins where the two clash.** The owner said "Yes, all four" to
`design/ui-style-plan.md` (its line 3 and section 9): the fight HUD keeps its poster layout, and takes the menus'
look so the game reads as one family. So every position, size and rule in this plan stays, and the proof stays; the
plates become candy slabs, the lettering is Lilita One with an ink stroke, and the colours follow the game's agreed
jobs (gold = money and prizes only, green = on and go, red = close or no). Where that clashes with the mock's
colours of his earlier answer, the later decision wins. Section 5.1 holds the look and the colour table.

This is a restart. Three earlier attempts failed, and I did not open the failed plan or its proof. I worked from the
code as it is on 2026-12-11, the owner-reviewed mock (`design/style/hud_page/hud.src.html`, version 50 of 2026-11-26),
the two source files in `design/hud/area1_sources/` (`inventory.md`, `research.md`), the owner's answers in
`HANDOFF.md` (lines 6311-6316 and 7372-7380) and in `design/hud-plan.md` (only "11. Questions for you" and "Your
answers"), his answers of 2026-12-11 (section 12), and a new study of three games outside Roblox that the sources did not have.

**Session reviews read:** `56 Field Notes/Session Review - Haymaker interim controls UI (2026-12-06).md`. I follow its
route: list every piece on screen first, lay out at the smallest window and the phone first, one scale rule, keep the
middle band clear, and ask before using the "on" colour for data.

**Vault notes used:** `56 Field Notes/Code-Built UI - Lay Out the Whole Screen at the Smallest Window First.md` (the
failure history and its checklists, which is why the proof exists); `56 Field Notes/Repeat Mistakes Checklist.md`
(line 19: the plan names the reference each part is based on); `56 Field Notes/UIStroke on Text - Glyph Counters and
the Stroke Ratio.md` (a heavy rounded face fills in when the outline is over about 7 % of the letter size, and an
outline's thickness is never animated); `56 Field Notes/Measuring UI From Code - TextBounds, UIScale and ZIndex
Defaults.md` (a text label's height is its line box, about 1.5 times the letters, and ZIndexBehavior is set on
purpose); and, through `research.md`, `05 UI and UX/Safe Areas and Insets.md`, `05 UI and UX/Notification and Toast
Systems.md`, `09 Gameplay Systems/Kill Credit, Assists, Kill Feed and Death Recaps.md`, `47 Game Feel and Juice/
Feedback Timing - Sound Visual and Haptic Sync.md` and `42 Accessibility and Inclusive Design/Readable Text and UI
Scale.md`.

**What each part is based on** is said in each part. In short: the layout, sizes and motion come from the mock, which
the owner reviewed over fifty versions; the look of the plates and lettering and the colour jobs come from the menus'
agreed look (`design/ui-style-plan.md`, agreed 2026-12-11); the rules about what shows when come from the owner's words; timings and
sizes the mock does not settle come from measured games (Arsenal, RIVALS and BedWars inside Roblox, from
`research.md`; Super Smash Bros. Ultimate, Fall Guys and Fortnite outside it, measured for this plan); and whatever is
left is my own invention, listed in section 11 so it can be told apart.

**One rule of the owner's I read differently, said once:** the art rules say images are never computed with a script.
The proof script draws nothing: it only measures boxes. The lettering pictures this plan needs (one upright sheet of
letters, the three numbers and TUSSLE!'s letters, section 3) are rendered in Blender from a real font file, with
Blender's own text object and compositor, not drawn by code.

## 2. The room area 1 takes, and the room it leaves

The owner's words set the frame: "NO overlapping UI", "HUD should not cover the entire screen", and "shouldn't take
up the entire screen ... if people are fighting and this blocks them". So area 1 lives in three places and nowhere
else.

The first is the **top band**: Roblox's own top bar (58 px tall by default) and, only when a piece does not fit beside
Roblox's buttons, one more row directly under it. The strip and the fighters' row stand here, centred, as the owner
picked ("Move chat, row centred", 2026-12-07).

The second is the **centre column under the top band**, down to the top of your own fighter's head. The small signs
stand here in at most two slots, and the three big calls (the countdown number, TUSSLE!, the winner) use the same
column. The column ends where your fighter begins, which the proof takes as 46 % of the screen's height until a real
screenshot replaces that number (section 8).

The third is the **right edge under the top band**, for the knockout feed.

Everything from 62 % of the height downward is kept for the later areas (moves, ultimate, clash, the spectate panel,
the payout). Area 1 never enters it. The left edge belongs to the interim strip of buttons at 36 % of the height and
is left alone. The proof places all of these from their code and fails if area 1 touches any of them.

What else is on screen today, and what area 1 does about each (all read from the code on 2026-12-11):

- **Roblox's own buttons** at the top left. Their width is not readable before the game runs, so the build reads
  `GuiService.TopbarInset` live, and the proof tries 164, 200 and 260 px. A piece that fits beside them sits in the
  bar, centred on the screen. A piece that does not fit drops to the row under the bar.
- **Roblox's chat.** On a computer the owner's pick moves it to the lower left (`TextChatService.
  ChatWindowConfiguration`, vertical alignment Bottom), which frees the top left. On touch screens it stays where
  Roblox puts it, because the lower left is where the thumb steers, and it is closed until the player opens it. An
  opened chat on a touch screen is handled by rule (section 5.1). For staff, the chat is hidden while the admin panel
  is open (the owner's answer, 2026-12-11).
- **Roblox's player list.** It opens by default at the top right on computers and tablets, and whether it is open
  cannot be read by a script. The owner's answer (2026-12-11) settles it: the list is turned OFF from the start of
  Starting to the end of RoundOver and back ON in the lobby, for every viewer, with
  `StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, ...)`. So in a round the right edge under the top band is
  the feed's, and that is the only feed rule in this plan. In the lobby (Intermission) the list is back, and the
  proof draws it there on every screen that is not a phone: the feed is empty by then (it is cleared when
  Intermission starts, behind the map fade), and the centre column ends 8 px short of the list. Two pieces of
  existing code save and put back Roblox's own UI around their work (the ultimate cutscene,
  `UltimateController.luau:78-97`, and the admin panel's hide-HUD switch, `AdminController.luau:1627-1650`), and
  either can put the list back as it was before a phase changed; so area 1 sets the list from the phase again
  whenever its own ScreenGui is switched back on. (A note, no longer a choice: had the list been kept, the feed
  would have had to move to the left edge under Roblox's buttons. That branch is out of the plan and out of the
  proof.)
- **The interim controls** (`HT_InterimHud`, DisplayOrder 6): the button strip at the left edge, the speed bar at the
  bottom centre on every device, and the two panels (KITS, SETTINGS) with their full-screen dim at DisplayOrder 5.
  Area 1 is drawn at DisplayOrder 4, under the dim. A player who opens a panel mid-round sees area 1 dimmed behind it,
  the same as the world; the proof does not draw the panels because the dim covers the whole screen.
- **Developer readouts** (Studio or the `HT_Admin` attribute): the meter and move-state lines above the speed bar,
  the Bloodlust box at the right edge at 42 % of the height (190 by 150 px, not scaled), the admin opener at the
  bottom left (`AdminController.luau:189-197`), the Studio move readout at the top centre (y 8) and the feel-mark toast at the top centre (y 44). The
  last two sit exactly where the row goes, and the admin opener sits where the moved chat goes. Section 7 moves them.
- **The map fade** (`HT_MapFade`, DisplayOrder 1000) covers everything for about the first second of Starting and
  about two seconds at the start of each Intermission. Area 1 does not fight it: nothing important is shown in those
  windows (section 5.6, 5.7).
- **The ultimate cutscene** disables every ScreenGui each frame for the two fighters in it. Area 1 therefore keeps no
  animation queue that would replay when it comes back: on re-enable every piece redraws from the current state, and
  a sign or call whose time has passed is dropped, not shown late.
- **Bot name boards** (`HT_DummyName`, 190 by 40) float over bots in the world. They are name tags, a later area.

## 3. The lettering: Lilita One is not in Roblox, so it comes from pictures made in Blender

The owner's word is "font should be lilita one", and the mock is drawn in it. I checked, and it cannot be used the
ordinary way. Lilita One is not among Roblox's 43 built-in font families, the Creator Store's font search returns
nothing for it (the same search finds Montserrat, so the search works), it is not in the list of 81 fonts Roblox
added in 2023, and Roblox has no way to upload a font. The owner then said "Download Lilita One" (2026-12-11), and
the file is on this PC: `design/hud/fonts/LilitaOne-Regular.ttf` (Google Fonts, SIL Open Font License, the licence
beside it in `OFL.txt`).

**Ordinary lettering is UPRIGHT, from one letter sheet.** The owner's answer (2026-12-11) is upright text on leaned
plates, with only 3-2-1 and TUSSLE! as leaned images. So Blender renders ONE white-on-clear sheet of the printable
keyboard characters (95 of them), upright, with Blender's own text object, at a letter height of 128 px, white, with
the ink stroke already around each letter (the menus' look: Lilita One, white, an ink stroke). There is no leaned sheet any more. A small module, `Ui/SpriteText`, lays letters
out from the sheet using the font's real spacing table, which the same Blender step writes out as a Luau table.
Every game word in area 1 (NEXT ROUND, STANDING, KO, WINS!, the numbers on plates) and every name made of sheet
characters is then real Lilita One with its ink stroke, at any size, on every device. The menus' shared module
`src/client/Ui/Candy.luau` now exists (commit cfc7a1e, read 2026-12-11). Its outlined text is `Candy.words(parent,
name, size)` (lines 101-117): a TextLabel in `Candy.DisplayFamily`, white, with an ink UIStroke of
`CandyLook.stroke(size)`, a ninth of the size and never under 1.5 (`Core/CandyLook.luau:84-86`). It does not draw
Lilita One: its header says so (lines 21-23), and `Candy.DisplayFamily` is Roblox's Fredoka One for now (line 35),
"the one place to change" once the letter sheet exists. So area 1 still needs `Ui/SpriteText`, and when it is built
the menus can switch to it in that one place. A display name can
hold characters the sheet does not have; such a name is drawn in a Roblox font (the fallback below), upright, with a
UIStroke outline. The difference is small at name size (13 to 20 px) and only on those names.

**3-2-1 and TUSSLE! are separate leaned images.** They are the only leaned lettering in area 1. Blender renders the
three numbers 3, 2 and 1 as three images of their own (leaned 13 degrees, the arena's lean; white, with the owner's
one thin ink outline, section 5.6), large enough to stay sharp at their size on a 1.5 times screen, which the
128 px sheet could not; and TUSSLE!'s six different letters (T, U, S, L, E and the exclamation mark, leaned the same,
white with their outline and the block shadow) on one small sheet, so that each of the seven letters can slam in
by itself.

**What is uploaded for lettering:** five images (the upright sheet, three numbers, TUSSLE!'s letters), where the
earlier draft had two sheets. They leave the PC, so they wait for the owner's word at step 9 (his answer of
2026-12-11 already says yes to uploading the finished images).

**The fallback face for names the sheet cannot draw.** The candidates on disk and in the Creator Store are Fredoka
One (built in, heavy and round, the closest in shape), Rubik at its heaviest weight and Kanit. With UIStroke the
stroke must stay under about 7 % of the letter size on a heavy round face (the vault's stroke note), where the
sheet's stroke is about 10 %. The build first renders a comparison picture in Blender (the same six strings in Lilita One and in each
candidate, upright, at 15, 20 and 27 px) so the fallback is picked by eye from a picture and not from words (the
owner's rule on looks).

**The arena lean, and what the slab look does to it.** In the arena the mock leans plates 13 degrees and cards 11
degrees (the owner, 2026-11-24: "lean is good, make sure its centered"). The plates are now candy slabs (section
5.1), which are built from Roblox's own corner, stroke and gradient objects, and a Roblox frame cannot be skewed.
So I had to choose, and this is my decision, not the owner's: the slabs stand straight, and the lean lives on only
in the leaned images, 3-2-1 and TUSSLE!. The other way would be to draw every plate as a slanted picture, which
gives up the one shared module and the look of the menus that the later decision asks for. It was question Q14,
because it set aside a pick of the owner's; the owner agreed 2026-12-11: "Straight plates". Nothing in the layout depends on it: the proof keeps the old side padding.
(A correction to the sources, kept because the fallback face may want it one day: they say Roblox has italic faces
only for Nunito and Montserrat. Twelve built-in families and two Creator Store families have them.)

**What the proof measured with.** The proof measures every string with the real font file, adding nothing. Its
first draft used Roblox's `FredokaOne-Regular.ttf` plus 5 % as a stand-in; measured side by side, Lilita One is 8 to
21 % narrower than that stand-in (TUSSLE! 0.79 of it, "BOT Old Rook Junior" 0.83, twenty W's 0.91, digits 0.92),
with a cap height of 0.704 em against 0.733. The leaned images are measured as the upright glyphs plus the width
the 13-degree lean adds (the cap height times the tangent of 13 degrees). Rerun with whole bot names and the slabs' outlines, the proof ends with 0 faults,
and all 51 names the game builds print whole on a card on every screen, because the cards now widen for them
(section 5.3).

## 4. What the server tells a client today, and what area 1 needs added

Read from `src/server/Services/RoundService.luau`, `src/shared/Core/HudLogic.luau`, `src/shared/Core/BotLooks.luau`
and `src/shared/Config/VoiceLines.luau` on 2026-12-11. No client code draws any of this today.

**What exists.** The folder `ReplicatedStorage.HT_RoundState` carries the attributes Phase (Intermission, Starting,
Fighting, RoundOver), Round, Alive, Total, CountdownEnd, FightEnd, Paused, Winner, ShrinkActive and ShrinkSeq, and a
remote event RingOut(victimName, attackerName or nil, cause) with cause "knocked", "fell" or "left". (RingOut is
declared there and not in `Net.luau`, although `AGENTS.md` says every remote is in `Net.luau`.) Players carry
HT_InRound, HT_Eliminated, HT_AFK, HT_InLobby and HT_TrainingFree; fighter models carry HT_RoundHold and the tag
HT_Fighter.

**The traps in it, each of which shaped a rule below.**

- Alive drops in jumps. Outs are settled in batches every 0.5 s, so Alive can go from 6 to 3 at once, and the
  RingOut events of one batch arrive in no fixed order with nothing marking the batch.
- A fighter who leaves the game, dies or resets produces a RingOut with cause "left". It is a real out and it is in
  the feed.
- Names are display names (a bot's is its model name). They are not unique and carry no user id.
- Bot names are built by `Core/BotLooks.deal` from exactly three player-like patterns, "%s", "its_%s" and
  "%sPlayz" (`Config/BotLooks.luau:79`, no BOT mark since the owner's word of 2026-12-11), over eight looks (Rook,
  Spike, Dock, Granite, Hush, Cloud, Ace, Champ), with "2" added from the 25th bot and "3" from the 49th. The
  longest is "GranitePlayz2", 13 characters. The proof builds all 50 from the same rule. The test bot is named exactly "TestBot1", exists whenever exactly one player is in the server (live servers
  too), and has no stored look, so `Ui/BotPortrait` returns nothing for it.
- Total never shrinks in a round and grows when an admin spawns bots into a round in progress. The start of a round
  caps at 25, but `AdminSpawn` has no such cap: with 25 players and the 50-bot limit, 75 can stand at once, and Total
  has no hard ceiling. The proof runs every count from 75 down to 1 and measures Total at three digits.
- `beginFight` clears HT_RoundHold on every fighter BEFORE it sets Phase to Fighting. So TUSSLE! is on screen while
  fighters can already move and hit. Section 5.6 is designed around that.
- Starting can jump straight to RoundOver (everyone but one leaves), and an admin stop passes RoundOver to
  Intermission in one frame.
- CountdownEnd is nil in Fighting and whenever the clock is held; Paused is the held seconds or 0. In Intermission the
  server can push the clock back by setting CountdownEnd to now + 1 again and again.
- Winner is set only in RoundOver. It is "" when there is no winner: the last fighters went out in the same batch,
  only bots were left, an admin's time limit or stop ended it, or nobody was standing at the fight's start. The
  winner can be a bot's name or "TestBot1".
- `finishRound` removes the HT_Fighter tag from everyone, the winner included, before RoundOver. The row cannot read
  tags at the end.
- No knockout counts are published. No user ids are published. HT_Spectating is never set by anything.
- ShrinkActive is set to false once at startup and never set true by live code. Only `HudPreviewService` touches it,
  and that service acts only in Studio and only when the workspace attribute HT_PreviewRound is set.

**What area 1 needs added to the server (one code step, no Studio, with specs).** The row, the crown, the feed's
pictures and the winner's picture cannot be built honestly from display names alone: two players can share a name, a
late joiner has missed every RingOut, and a client must never read fighter data from workspace models, which
streaming can remove. So the plan asks for one addition, taken from `research.md` and checked against the code:

- A folder `Fighters` under HT_RoundState, filled at the start of a round and when an admin spawns a bot, with one
  small ObjectValue per fighter named by its seat number (1, 2, 3 ...), whose Value is the fighter's body (used only
  to make a bot's portrait, section 5.3; a client sees it empty when the body has not been streamed to it or is
  gone), carrying attributes Name (the same string
  as today), UserId (0 for a bot), Bot (the look's id, or "" for a player, or "test" for TestBot1), KOs (credited
  knockouts so far), KOSeq (a counter that rises with each credit, so a tie for the crown goes to whoever got there
  first, the rule `Core/RosterLogic.leader` already has) and Out (false, then the cause). It is cleared when the
  round ends. A late joiner reads it and has the whole truth.
- RingOut gains three arguments after the three it has: the victim's seat, the attacker's seat or nil, and the batch
  number. Old readers ignore them.
- Winner stays as it is, and a new attribute WinnerSeat (0 for none) is set with it.
- Added with the OUT card (section 5.9), one attribute more than Q2 named: each seat carries Place, 0 while the
  fighter stands and their place once their out is settled (the larger of 2 and the standing count after their
  batch plus one, the same for everyone in the batch), set before Out. `Core/Round` gains the pure rule and its
  spec.
- Found while reading the credit rule for the callout (section 5.10): `NoteHit` should ignore a victim who is no
  longer standing, so a hit on a body already noted out cannot wipe the real hitter's credit. A fix with a spec.
- The attacker's credit is captured when the hit lands (the hit note), so a credited attacker who leaves before the
  batch settles is still named.

Everything else in this plan reads what exists today. If the owner would rather not touch the server yet, the row
can still be built from names alone, with three known weaknesses (two fighters with one display name share a slot,
a late joiner sees no counts, and the phone's picture feed cannot show a picture for a name it cannot resolve); I do
not recommend it.

**The two signs with no signal.** ARENA CLOSING waits for a server feature that shrinks the arena and sets
ShrinkActive true and bumps ShrinkSeq; nothing does today. SPECTATING waits for a spectate controller that sets
HT_Spectating; none exists. Both are designed in section 5.5 so their room is proven, and both are left unbuilt until
their signal exists. Neither is wired to `HudPreviewService`'s fake values.

## 5. The pieces

Each piece below says what is wrong or missing now, what it will be, what must be kept, what it needs, what I am
unsure of, and how to judge it. "Now" is short for every piece, because the answer is the same: all in-game UI was
removed on 2026-12-04 for the rebuild, and no client code draws any round information today. You can tell by playing
a round: nothing says when the next round starts, who is left, who knocked out whom, or who won.

### 5.1 The shared look and the shared rules

**Based on:** `design/ui-style-plan.md` section 3 for the look (candy slabs, the ink outline, Lilita One with an ink
stroke, the colour jobs), agreed by the owner on 2026-12-11 for the fight HUD too; the mock for the layout, the
sizes and the motion curves; the owner's 2026-12-07 picks ("Mock's look, no
kit colours", "Mock: white edge, yellow crown", "Mock's word colours"), his answer of 2026-12-11 (area 1 uses the
mock's colours; the interim controls come over when their area is done), and the mock's own drawing code for which
colour each piece has (`hud.src.html:644` for the palette, 1233, 1303, 1312 and 1319 for the pieces). The scale rule, the floors, the centre-column rule and the opened-chat rule are
mine.

**One screen object.** A ScreenGui named `HT_Round`, DisplayOrder 4 (under the interim dim at 5 and the interim
controls at 6), ResetOnSpawn false, ZIndexBehavior Sibling, ScreenInsets set to the device's safe area so that it can
draw inside Roblox's top bar but never under a notch. The left, right and bottom safe insets are read live.

**One scale rule per family of screen.** A screen is a phone when it is a touch screen and is under 500 px tall or
under 700 px wide (Roblox's own test for a small touch screen). On a phone every size is the mock's phone page
(844 by 390) times `clamp(min(W/844, H/390), 0.9, 1.15)`. On every other screen every size is the mock's stage (1920
by 1080) times `clamp(min(W/1920, H/1080), 0.8, 1.5)`. The floor of 0.8 is what keeps a 1280 by 720 window and the
1190 by 536 window readable: without it they would draw at 0.67 and 0.50. The rule is re-run when the window changes
size. Under it no lettering is ever smaller than 13 px on a wide screen or 12 px on a phone (the mock's own phone rule,
"No lettering under 12 px"), no head picture in the row is smaller than 36 px on a wide screen (the owner called about
32 px in the 1190 by 536 window "TOO small"; the fix he accepted drew 36.5) or 24 px on a phone (the mock's phone row
is 27.7), and a knockout tab is never smaller than 20 px. When a floor and the scale disagree, the floor wins and the
piece takes more room, which is why some rows drop under the bar on small windows.

**The plate is a candy slab.** Every piece that has a background is drawn as the menus' slab, by the shared module
`src/client/Ui/Candy.luau` (commit cfc7a1e; read 2026-12-11, with its rules in `src/shared/Core/CandyLook.luau`).
The call is `Candy.slab(parent, name, size, job, button)` (`Candy.luau:146-241`), which returns the slab's `gui`
(place and size this), its `face` (content goes here), its `outline`, `set(job, locked?)` and `mark(colour?,
thickness?)`. What it builds, read from the code: a lip frame at the plate's full size in the job's darker tone
(lines 159-162); a face on top of it `CandyLook.Lip` = 5 units shorter (line 168; `CandyLook.luau:44`), so 5 units
of lip show under the face (units are at 1280 by 720: 7.5 px on the 1920 stage); the face carries a top-to-bottom
gradient from the job's lit tone to its base tone (lines 171-173, 198) and a 3-unit white shine along its top edge
that fades at both ends (lines 176-191); round the lip runs an ink UIStroke of `CandyLook.Outline` = 3 units (line
163; `CandyLook.luau:47`), drawn outside the box (4.5 px on the stage); the corners are `CandyLook.Corner` = 14
units (`CandyLook.luau:49`; 21 px on the stage, rounder than the poster's 14 px, and area 1 takes the module's
figure so the family matches). It is made of Roblox's own corner, stroke and gradient objects: no picture and no
upload. The lip and the outline are exactly the two figures the proof already measured with, so no plate's size
changes (section 8).

Three things the real module settles or leaves open. **It can make a plate that is not a button:** with `button`
false the slab is a plain Frame with `Active` off and none of the pointer handlers (lines 153-155 and 208-226), so
it neither grows under the pointer nor sinks; every area 1 plate is built that way. **Sizes are in units, not
scaled:** the module sets sizes in plain pixels, so area 1 puts its slabs under one UIScale of its own (the scale
rule above times 1.5 on wide screens, times 1 on a phone), which is what makes the outline 4.5 px on the stage and
3 px on the phone page as the proof has them; each slab also carries its own UIScale for the pointer's grow (line
156), which area 1 leaves alone. I could not check without Studio whether a UIStroke's thickness follows a UIScale
above it; if it does not, area 1 sets it itself with the slab's own `mark(nil, thickness)` (lines 236-239), which
exists for exactly that. **There is no purple and no teal job.** The jobs are go, no, menu, money and
plain (`CandyLook.Jobs`, `CandyLook.luau:26-32`; plain is the slate), and `CandyLook.tones` stops with an error on
any other name (line 56). The purple of the round's facts and the teal of the training sign therefore need two
more entries in `CandyLook.Jobs`, each with its three tones (lit, base, lip), and a line in its spec; that file
belongs to the menus' session, so it is a request to that session and a small edit at build step 6, not something
area 1 paints over by hand. The slab also has no diagonal band (only `Candy.panel` has one, lines 267-281), so the
drifting band below is a child area 1 adds to the slab's `face`.

What the poster layout keeps: every plate stands where it stood and its box is the size it was. The lip is inside
the box and the words are centred on the face above it. The outline is outside the box on all four sides, where the
old glass plate had a hard shadow dropped 5 px under it; the proof now measures every plate with its outline and
checks that the words fit the face (section 8). What goes with the glass: the tinted see-through fill, the diagonal
streaks, the bright edge in the hue, the drifting print and the slanted ends (section 3).

Two things are mine and are said plainly. First, a slab in the menus means "press me" (their rule: "if it has a
lip, you can press it"), and area 1's plates are information, not buttons. They have the lip because the owner's
decision gives them the slab; they tell themselves apart by never answering the pointer (no growing under it, no
sinking when pressed) and by standing in the top band where no button is. Second, the owner's word "every ui should
have animations, whether it be the texture ot the actual frame itself" still holds, and the drifting print that
answered it is gone. So the face of every area 1 slab carries the menus' faint diagonal band (the plate's colour 4 %
lighter in stripes, a gradient and not a picture) and in area 1 that band drifts slowly, one stripe every 7 s in the
arena and every 18 s in the lobby; and the important banners (the strip, the last-player call) keep a shine that
crosses once every 11 to 17.4 s, each on its own clock, because the owner said "i dont like how it all shines at
the same time".

**Lettering.** Lilita One, white, with an ink stroke, as in the menus; upright everywhere except the countdown
numbers and TUSSLE!, which are leaned images (section 3). The stroke is about a tenth of the letter size on
everything drawn from the letter sheet. That is the mock's figure (`hud.src.html:54`) and close to the menus'
starting figure of one ninth; the two are set to the same value by eye when the menus' text is first seen, so the
family matches. There is no second ring and no dropped copy under the letters. The two pieces that are images of
their own have thinner edges: the countdown numbers carry the owner's "one thin ink outline" (3 % of the number's
size, section 5.6), and TUSSLE! the mock's 4 %. Every word that stands on the world and not on a slab (the feed, the
countdown, TUSSLE!, the winner) has its stroke or outline, because the research measured every feed colour at close
to no contrast against some part of the sky or the snow. I checked the stroke against the owner's dated words. The
only one about an outline is "this has TOO much outline" (`HANDOFF.md:6252`), said of one menu title whose ring had
been doubled by five extra drop shadows; it was fixed on that title alone. So a tenth does not go against his word.
What I take from that title, as taste and not as a rule, is that a stroke is never doubled.

**What each colour means, with no colour meaning two things.** The jobs are the game's agreed ones
(`design/ui-style-plan.md`, "Yes, all four", 2026-12-11): gold = money and prizes only, green = on and go, red =
close or no. Where they clash with the mock's colours of the earlier answer, the later decision wins. Hexes for the
job colours are the game's (`Shared/Tokens`); the others are the mock's.

| Colour | Its one meaning in area 1 | Where |
|---|---|---|
| White lettering with an ink stroke | words and numbers | everywhere |
| A WHITE EDGE around a picture | this one is YOU | your head or card in the row, your picture in the phone feed, your picture on the OUT card (5.9) |
| A white tab with an ink number | a count of knockouts | the tab on a head, and nowhere else |
| Red, stop.400 #F0525A | no: this fighter is OUT | the cross on a picture, and nothing else: in the row, on your own picture on the OUT card (5.9), on the picture of the fighter you knocked out in the callout (5.10) |
| Gold, gold.400 #FFD23F | a prize: first place so far | the crown, and nothing else |
| Green, go.400 #2EC27E | go | TUSSLE!'s block shadow, and nothing else |
| Orange #ffb46e | the word FELL | feed lettering |
| Pale cyan #9be8ee | the word LEFT | feed lettering |
| Purple slab #A63CD6 | a fact about the round (the clock, the count, the last ones, which area) | NEXT ROUND, N / T STANDING, FINAL TWO, LAST ONE, 5 LEFT, 4 LEFT, 3 LEFT, FINAL 2, LOBBY AREA |
| Slate slab | quiet, nothing to do | ROUND OVER, notes, PAUSED, ENDS IN, SPECTATING, the OUT card (5.9), the "+N" tab |
| Teal slab #1FCFC0 | the training area | TRAINING AREA |
| Grey (no hue) | a picture that is not live | an out fighter's greyed picture, the silhouette that stands in for a missing picture |
| Ink | no meaning: outline, stroke and lip shadow | every outline and stroke |

Eight things need saying about this table.

First, red. The game's job for red is "close or no", and area 1's red was "out". They are squared like this: the
only red left in area 1 is the cross over a knocked-out fighter's picture, and a cross is the game saying no to that
fighter: closed out of the round. It is the same mark, in the same red, as a refusal anywhere else in the game, so
it now uses the game's red (stop.400) and not the mock's slightly different one. Nothing else in area 1 is red.

Second, LAST ONE, FINAL TWO and FINAL 2. The mock draws the first two on a red plate (`hud.src.html:1303`), and the
owner's answer for the mock's colours put them back to red for a few hours. The later decision takes red away from
them: these plates are neither a close nor a no, they are the count. So they are purple with every other fact about
the round, and one fact has one colour wherever it is printed. This also sits well with his older remark that a red
look for the last five was "overdoing it, its not like they're in danger or anything" (`HANDOFF.md:6272`; said of a
red glow, wash and heartbeat, not of these plates).

Third, purple. The strip's NEXT ROUND and STANDING plates and the LOBBY AREA sign are purple in the mock's own
drawing code (`hud.src.html:1233`, 1303, 1319). Purple is not one of the game's job colours, so nothing in the menus
claims it, and area 1 keeps it for the round's facts. The last-player call was drawn in YOUR colour in the mock
(`hud.src.html:1312`); your colour is gone ("no kit colours"), and the call says the same fact as the STANDING
plate, so it is purple too. I did not use slate for it, because slate is the quiet colour and a call is not quiet,
and I dropped the mock's deeper shade at 3 and 2: a darker purple would be a second shade with no meaning.

Fourth, the crown, which had to be decided. Gold is now for money and prizes only. Is the crown a prize? I decided
yes, and it stays gold. It is the owner's own pick ("Mock: white edge, yellow crown", 2026-12-07); it is the
round's first-place mark; and it follows money, because every credited knockout pays coins
(`RoundService.luau:343-345`), so the crown sits on whoever has earned the most this round. It uses the game's gold
(gold.400), the same as the coin, flat, with an ink outline. The earlier draft's orange band and red jewel are gone:
I could not find them in the mock and they would have been a second orange and a second red. If the owner reads
"prizes" more narrowly than this, the crown needs a colour of its own; that is question Q15.

Fifth, TUSSLE!. Its block shadow was red, the owner's pick of 2026-11-25 ("I like the white on red."). Red now
means no, and TUSSLE! is the game saying go, which is green's job. So the letters stay white and the block shadow
becomes the game's green. This sets aside a pick he made on this very piece, on the strength of a general rule he
agreed later, so it is also in question Q15: if he wants the red kept, it becomes the one stated exception.

Sixth, the words FELL and LEFT keep the orange and pale cyan he picked ("Mock's word colours", 2026-12-07). They
are lettering only, never a slab, and no job colour is near them.

Seventh, the training sign keeps the mock's teal. The menus use a blue for "opens a menu" (the token is named teal
but is #64A3FF); the mock's teal is a green-blue and reads apart from it in the palette. Whether it reads apart on
screen beside a blue menu button is for the Studio visit.

Eighth, two things that are not built yet. ARENA CLOSING is reserved (section 5.5): the mock draws it on a red
plate with a pale yellow "!" (`hud.src.html:1200`), which the colour jobs no longer allow (a warning is neither a
no nor a prize), so its colours are left unsettled and go to the owner when its signal exists. And the interim
controls on the same screen still use yellow for "switched ON" until the menus' restyle is built; after it they
follow the same jobs as this table.

**Motion.** The mock's two curves: a spring that overshoots 14 % for things arriving, and the settle curve
cubic-bezier(.3,.7,.3,1) for things moving into place. The mock's timings: a banner slams in over 0.30 s, a note
slides in over 0.30 s, anything leaves over 0.26 s, a number pops over 0.32 s, and a piece that must go at once
closes in 0.18 s. Sizes are animated with a UIScale and never by tweening an outline's thickness (the vault's stroke
note). With Roblox's Reduced Motion setting on (`HudMotion.reduced()`), nothing slams, slides, bobs or drifts: pieces
fade in over 0.12 s and out over 0.12 s, the band stands still and the shine is off.

**The one name rule.** Every name is printed as the game holds it, a bot's exactly like a player's: nothing marks a
bot (the owner, 2026-12-11, "Yes, drop BOT tags", replacing the tag agreed earlier in `design/bots/plan.md`), on
cards, in the feed, on the winner's line and anywhere else. A name that does not fit its room first shrinks, half a pixel at a
time, down to the floor (13 px on a card and in the feed, where the whole line shrinks together; 16 px on the
winner's line, 14 on a phone). If it still does not fit it is cut to whole characters and ends in three full stops. If fewer than three characters would be left, the piece uses its
picture form in place of the name. A name is never squeezed or wrapped. Only the cards may grow for a name, once,
when they form (section 5.3). A name the game built itself (the 50 bot names and TestBot1) is never cut anywhere:
where a player's name would be cut, a bot's keeps every letter and the piece gives way another way (a wider card, a
feed line in its picture form), and the proof counts a cut bot name as a fault. The proof also runs the 20-character worst case (twenty letter W)
through every place a name is printed.

**The centre-column rule.** Signs and big calls are centred on the screen and may be only as wide as the free column
around the centre. The column starts 8 px to the right of the interim strip of buttons at the left edge (a rule the
rerun added: a winner's line with a twenty-letter name, shrunk before it is cut, reached the strip on the small
phone) and, in the lobby, ends 8 px short of Roblox's player list. For staff, the Bloodlust box at the right edge narrows that column, so staff can see a smaller
TUSSLE! than players do on a phone or a short window; players are never affected by a staff readout.

**The opened-chat rule (touch screens only).** `StarterGui:GetCore("ChatActive")` and the chat window's reported size
tell the HUD when a player has opened Roblox's chat at the top left. While it is open, the row gives way to the
standing count (the strip form, or nothing during Starting), a piece under the bar moves to the middle of what is
left to the right of the chat, the signs follow it, the feed takes its picture form at the right edge, and on a phone
the staff Bloodlust box hides. When the chat closes everything returns. A player who opens chat mid-fight has chosen
to read chat; the round's facts stay on screen, smaller, and nothing overlaps.

**Larger text.** Roblox's larger-text setting (`GuiService.PreferredTextSize`) grows sentences and names (the notes,
names on cards and in the feed) by up to 1.3 times; game words and numbers keep their size. The setting never costs
a name a letter: a name it has enlarged shrinks back, as far as the 13 px floor, before anything is cut. The proof runs every situation at 1.0 and at 1.3.

**Unsure.** How the drifting band and the shine cost on a low-end phone with every plate on screen (the worst case
is five cards plus a strip). Whether the drifting band reads as texture or as noise on a small plate. Whether the
plain job's light slate (`CandyLook.luau:31`, base #B9C4D8) is quiet enough behind white words with an ink stroke,
or whether area 1's quiet plates want a darker slate: a look for the Studio visit. `Candy.words` cuts a string
that does not fit with Roblox's own "..." (`TextTruncate.AtEnd`, `Candy.luau:107`); area 1 fits and cuts names by
its own name rule before the label ever sees them, so that never fires. All are checks for the build and the
Studio visit.

**Acceptance.** In a Studio screenshot at 1920 by 1080 placed beside a menu button from the restyled menus, an area 1
plate reads as the same family: the same lip, lit face, ink outline, corner and lettering; and placed over the
mock's arena page, every plate stands where the mock has it. Moving the pointer over a plate changes nothing. In
play, with five plates on screen, no two shine in the same second over a minute's watch. With Reduced Motion on, nothing on screen moves except numbers changing.

### 5.2 The top strip

**Based on:** the mock's strip and its phone page; `Core/HudLogic.strip`, which already holds the owner's rules and
has specs; the owner's words "there ARE NO rounds ... also i dont like the color blue here", "just make it the same
frame, for both this and the lobby countdown" and "when a round starts, don't have that thing at the top ... just
remove that completely".

**What it is.** One plate (a candy slab, section 5.1), never two, and never a round number. In the lobby, while the server is counting down, it
reads "NEXT ROUND 0:08": the words from `HudLogic`, the time as minutes and seconds from the rounded-up seconds left.
On the stage it is 440 by 60 with 27 px letters, purple; on the phone page 246 by 32 with 15 px letters. When the
server is not counting (too few players, or the clock is held with nothing to show) the strip is not there at all;
the code comment in `HudLogic` records why (it once stood on "NEXT ROUND 0"). When the server pushes the clock back
second after second, the strip simply reads 0:01 until it stops; nothing flashes. If an admin holds the clock, the
strip keeps the held time and a small PAUSED sign stands under it (section 5.5).

During Starting the strip is hidden, by the owner's word.

During Fighting the strip shows only for a player who has turned the fighters' row off in Settings (the `roster`
key in `Core/PlayerSettings`), or where the row gives way to it (a phone with more fighters than fit, an opened
chat). Then it reads "18 / 25 STANDING" (420 by 56 on the stage, 25 px letters; I widened the mock's 380 so a
three-digit total fits), "FINAL TWO" at two and "LAST ONE" at one (300 by 56), all three on purple (section 5.1
says why the last two are no longer red). When the count drops, the number's
digits pulse once to 1.12 times and back over 0.2 s; nothing else moves.

In RoundOver, when there is no winner to call, it reads "ROUND OVER" on slate with no shine (section 5.7).

**Where.** Centred on the screen inside Roblox's top bar when it fits beside Roblox's buttons, which the proof shows
it does on every screen at the 164 and 200 px button widths; when it does not (a phone with 260 px of buttons), it
sits directly under the bar. In the lobby Roblox's player list is back at the top right; the strip is centred and
well clear of it on every screen in the proof. On a 1920 by 1080 screen the lobby plate is 60 px tall in a 58 px bar and reaches to
y 89, as in the mock; nothing else is there.

**Preserve.** One plate. No round number. No blue. Hidden in Starting. Hidden when not counting.

**Needs.** `Core/HudLogic.strip` as it is. The `roster` setting through the interim Settings panel (it has no row for
it today: one line in section 7).

**Unsure.** Nothing in the rules. The exact height of Roblox's bar on each device is read live.

**Acceptance.** Stand in the lobby alone: no strip. A second player joins and readies: "NEXT ROUND 0:15" appears and
counts to 0:00 with no "0:0-1" and no blank frame. The round starts: the strip is gone before the first number shows.
With the row turned off, the count is right within half a second of each knockout and reads FINAL TWO, then LAST
ONE.

### 5.3 The fighters' row

**Based on:** the mock's row, cards, crown and out sequence; the owner's latest word on its size and shape,
2026-11-25: "yes it should be like how it was originally, but obviously theres a max to how big it can be (it was
perfectly originally, all u did was change the style of the ui. then when theres 5 left u can make it like a
rectangle like how it is now)"; "maybe there can be a kill counter instead, so everybody starts off at 0 ... MAKE the
borders of the pfp look BETTER and slightly bigger so it can be customizable in the future"; "the profiles are TOO
small"; and the 2026-12-07 picks (white edge for you, yellow crown, row centred). From outside: Smash Ultimate keeps
each fighter's slot fixed and shrinks pictures before numbers as the count rises (portraits 14 % of the height with
four players, 6 to 8 % with eight); Arsenal draws heads at 7.7 % of the height with the count on the corner and a
crown on the leader. The "+N" tab, the under-the-bar row, the phone rules and the ordering are mine.

**Heads (more than five standing).** One head picture per standing fighter, in a single centred row. Each head is a
rounded square (corner 30 % of its size) in the family's ink outline (3 units, inside the head's own box so the
row's spacing is unchanged), with the picture inset 16 % so the border is a real frame that a later cosmetic can restyle, as the owner asked. The pitch between heads is `min(64, 1150 / n)` stage
pixels and the head is 84 % of the pitch: 53.8 px across up to 17 fighters, 38.6 px at 25, on a 1920 by 1080 screen.
That is the mock's rule and it is the owner's "like it was originally, with a max". On smaller screens the pitch
scales, but a head never goes under 36 px.

A player's picture is their Roblox head shot (`rbxthumb://type=AvatarHeadShot&id=<UserId>&w=150&h=150`), cropped to
the face (offset 14, 6 and size 122 of 150, measured in `research.md`). A bot's picture is its portrait from
`Ui/BotPortrait`, a ViewportFrame of the bot's look, as the owner settled.

**When a bot's portrait is made, and from what.** `BotPortrait.make(parent, model, zIndex)` builds the picture from
the bot's live body: it copies the body's Head and Torso into the frame (`BotPortrait.luau:31-48`), adds what the
look wears (lines 49-53, read from the body's HT_Look and HT_Shirt attributes through `BotDress.worn`) and sets a
fixed camera (lines 55-60). Because the parts are copies, a finished portrait no longer needs the body. But it
cannot be started without one: `make` returns nothing when the body has no HT_Look, or its Head or Torso has not
arrived (lines 11-19). And the body does not last: the server destroys a fallen bot one second after its fall
(`DummyService.luau:1018-1020`, `task.delay(1, ...)` then `model:Destroy()`) and clears every round bot when the
round ends (`DummyService:ClearFill`, line 1297). So the portrait is made early and kept:

- It is made ONCE per bot per round, the moment the bot's seat appears in the Fighters folder (the start of
  Starting, or an admin's spawn), from the body the seat points at. That is while every bot is standing and held on
  its spawn, before anyone can fall.
- The finished portrait is kept in a store that is not on screen, one per seat, until the Fighters folder is
  cleared. Every place that shows the bot (its head in the row, its card, the feed's picture form, the winner's
  line) shows a copy of the stored one (`ViewportFrame:Clone()`), so a bot that has fallen and been destroyed still
  has its picture in the feed and, crossed, in the row.
- If the body is not there when the seat appears (the place streams it in late, or its Head has not arrived), the
  frame shows the fallback and the HUD tries again each time the seat's body or the body's parts arrive, for as long
  as that bot is still standing. Once a portrait is made it replaces the fallback where it is shown.
- If the body is already gone (someone who joins late sees a seat marked out; a body that was never streamed in
  before it fell), no portrait can be made for that bot this round, and the fallback stays.
- The fallback picture is one plain grey silhouette, a small image made in Blender, with no mark.
  TestBot1 always gets it, because it has no stored look.

I could not check whether the place streams bodies at all (it needs the place file or Studio); if it does not, the
late-arrival case never happens and only the late joiner's case is left.

**The knockout tab.** A white rounded tab on the head's lower right corner (centred 72 % of the half-size out, as in
the mock), 80 % of the half-size wide and never under 20 px, with the count in ink. Everybody starts at 0. The count
comes from the Fighters folder (section 4). When it rises, the tab pops once (0.32 s, to 1.25 times).

**The crown.** Flat gold (the game's gold.400, a prize by the decision in section 5.1) with an ink outline and
nothing else on it, centred above the head of the fighter with
the most knockouts, once anyone has one; a tie goes to whoever reached the number first (`Core/RosterLogic.leader`).
It bobs 2 px and 7 degrees every 2.2 s. When the lead changes the crown hops to the new head over 0.3 s.

**You.** Your own head has a 3 px WHITE edge with the ink line outside it, so the white never touches the sky. The
row is in seat order, except that your own head is always first on the left, so you never hunt for it and it can
never be the one hidden by a "+N" tab.

**When someone goes out.** The mock's sequence, kept beat for beat: at once the picture turns grey and darkens to
72 %; a red cross is drawn over it (the game's red, section 5.1), two 4 px bars with a 2 px ink outline, the first in 0.12 s and the second 0.1 s
later; from 0.35 s the head sinks 26 px and fades over 0.35 s; and from 0.72 s (the owner's 2026-11-18 lesson: the
others must not wait) the rest of the row closes the gap over 0.38 s on the settle curve. Several outs in one batch
run together, not one after another. A fighter who left the game gets the same sequence.

**Too many for the bar.** The row sits inside Roblox's bar, centred, when it fits beside Roblox's buttons at 36 px
heads or more. When it does not, it drops to one row under the bar and may use the whole width. When even that is
not enough (the proof's worst case is 75 standing), it shows as many heads as fit and ends in a "+N" tab, lettering
half a head tall; your head and the crowned head are always among those shown. The proof's table gives the exact
result for every screen. Two lines from it: on 1920 by 1080, 25 fighters fit in the bar at 38.6 px; on 1280 by 720,
20 fit in the bar and 25 go under it at 41 px.

**The last five.** When five or fewer stand, the heads stretch into cards, the owner's "rectangle": on the stage 186
by 62 with a 16 px gap, a head of 44.6 px on the left, and two lines on the right, the name (19 px) over "3 KO"
(15.5 px). The mock's card is already two lines. Each head stretches into its card over 0.46 s on
cubic-bezier(.2,1.45,.4,1) while fading from half to full: the stretch that replaced the old pop. A card is a slate
candy slab like every plate and stands straight (section 3); the lettering on it is upright. Your card has the
white edge; the crown sits on the card's
top right corner.

A card prints the fighter's whole name, a bot's exactly as the game builds it ("Rook", "its_Rook", "RookPlayz",
"GranitePlayz2"), with no BOT mark or tab (the owner, 2026-12-11). With the old "BOT ..." names, 16 of the 51 were
cut on a 186-wide card on the three smaller wide screens, so the rule changed, not the number: **the cards' width
follows the names.** When the cards form, all of them take one width: the mock's 186, widened by as much as the longest name on
those cards needs to print whole at the 13 px floor, up to 250. That width is set once and kept for the rest of the
round, so cards do not breathe as fighters go out. The cards stand in Roblox's bar when they fit beside Roblox's
buttons at that width, and under the bar when they do not. The proof's numbers, with Roblox's buttons at 164 px: on 1920 by 1080 five cards
carrying the five longest bot names stay in the bar with every name whole (these figures were measured on the old
"BOT ..." names; the current ones are in the proof's output). On 1280 by 720 and in the 1190 by 536 window, cards with short names are 149 px (the mock's 186 at that
scale) in the bar, and cards carrying the longest bot names are 174 px and stand under the bar, every name whole at
13 px or more. On the tablet five cards are under the bar either way. Two twenty-W display names push the cards to
their widest (200 px on the smaller screens, 250 on 1920, under the bar) and are still cut, to ten letters and to
thirteen. All 51 bot names print whole, at normal and at larger text. A round that starts with five or fewer starts
in cards. The cards never go back to heads within a round.

**On a phone.** The mock's phone row: heads at a 33 px pitch (27.7 px across at 844 by 390), no knockout tab, the
crown and the white edge kept, in the bar. It holds as many as fit beside Roblox's buttons, at most ten. With more
than that standing, the phone shows a count plate until ten are left, then heads: the owner's answer of 2026-12-11.
The count plate is the strip ("18 / 25 STANDING"), and during Starting it is nothing, since the owner wants no
strip there. When five or fewer stand, the phone does not use cards, which would
cover a third of its width; the heads grow to 42 px on the small phone and 47 px on the larger one, with the knockout tab added, in the bar.

**Preserve.** Row centred. Heads, not cards, above five. A maximum size. Knockout count from 0. A better, bigger
border that can be restyled. No danger look for the last five. The row can be turned off in Settings.

**Needs.** The Fighters folder, each seat pointing at its body. `Core/RosterLogic` (fit, slot, leader, spring: it has
specs). `Ui/BotPortrait` as it is, called once per bot. `Ui/Candy` for the cards. The grey silhouette.

**Unsure.** What 25 ViewportFrames cost on a phone; if it is too much, bot portraits are rendered once each to a
still (eight looks, eight images) and that question goes to the owner then. Whether a head shot loads before the
round's first second on a slow connection: until it does, the frame shows the grey silhouette.

**Acceptance.** Start a round with 25: every head is in the row, yours first with a white edge, all showing 0.
Knock one out: its head greys, is crossed, sinks, and the row has closed within 1.2 s; your tab reads 1 and the crown
is on you. With six left knock one out: the five heads stretch into cards in under half a second and no name
overlaps its card's edge, and every bot's card shows its name exactly as built, with no BOT mark. Knock a bot off the map and wait two
seconds: its line in the feed (picture form) and its crossed head still show its own portrait, not the grey
silhouette. At 1190 by 536 no head is smaller than 36 px by measurement of the screenshot.

### 5.4 The knockout feed

**Based on:** the mock's feed (lettering only, at the right, newest on top, four lines, "name VERB name"); the
owner's picks "Mock's word colours" and, for phones, "Pictures with KO"; his answer of 2026-12-11 that Roblox's
player list is off during a round, which is what leaves the right edge to the feed; `Core/HudLogic.feedLine` for
which of the three kinds a line is. Measured lives in other games: 5 s (BedWars), 6 to 7 s (RIVALS, Fortnite), 9 to 10 s
(Arsenal). The room rule, the batch rule and the picture fallback on wide screens are mine.

**What it is.** No plate. Each line is "NAME KO NAME", "NAME FELL" or "NAME LEFT" in 19.8 px lettering on the
stage (never under 13), white with the ink stroke, the verb in its colour: KO white, FELL orange, LEFT pale cyan.
Names are not coloured. Where a name is yours the line prints "YOU", as the mock does. Lines are right-aligned,
28 px in from the right edge, starting 8 px under the top piece (so under the row when the row is under the bar),
newest on top, at most four. A new line slides in from the right over 0.3 s and the others move down on the settle
curve; a line lives 6 s and fades over 0.26 s. No line is pushed out by a newer one before it has been up for its
length divided by 17 characters a second, a child's reading speed from the research.

**One batch, one arrival.** The server settles outs every half second and sends a batch's events in no fixed order.
The feed collects everything that arrives within one frame-group of the same batch number and adds those lines
together, credited knockouts first, so a three-way knockout does not flicker in line by line. If more than four
arrive at once, the newest four show.

**Its room.** The feed may use the width from its right edge to 16 px short of the widest sign, and while a big call
is up, to 16 px short of the call. The earlier draft gave each of a line's two names half of what the verb left;
with the old long bot names that rule cut one beside a three-letter name, so it is replaced. **The line
is fitted as one:** if the whole line does not fit, the whole line shrinks together, half a pixel at a time, to the
13 px floor. If it still does not fit, the names are cut into what is left, the same for players and bots (the
shorter takes what it needs and the longer the rest). If a name would be cut under three letters, that line is drawn
in the picture form. The feed's
edge is settled once and never moves: it also stays 16 px short of the widest the knockout callout may ever be
(30 % of the screen's width, section 5.10), so a callout arriving beside a full feed moves nothing. That took room
from the feed, and the numbers here are the new ones. The proof's numbers on a player's
screen: a line has 413 px on 1280 by 720 (it had 468 before the callout), 381 px in the 1190 by 536 window (423),
323 px on the tablet (340) and 628 px on 1920 by 1080 (745). The longest bot names now ("GranitePlayz2",
"its_Granite2") are shorter than the old "BOT ..." ones, which already printed whole in one line at full size on
every screen; the proof's output has the current widths. Two twenty-W names shrink to 13 px
and are then cut on the three smaller screens; on 1920 by 1080 they print whole at 15.3 px. Where a staff readout or a big call squeezes the room further, a name is cut by the same rule, or the line takes
the picture form.

**The picture form (phones always; elsewhere as the fallback).** Two small head pictures with the verb between them:
attacker, KO, victim; or one picture and FELL or LEFT. No picture carries a BOT mark; yours has the white edge. On a
phone the pictures are 24 px, the word 12 px, at most two lines, in the top right corner, and each
line stays at least 1.0 s.

**When the round is over.** The feed is emptied the moment Intermission starts (whatever is up closes in 0.18 s,
behind the map fade), because that is when Roblox's player list comes back to the same corner. The two are never on
screen together.

**Preserve.** Lettering only. The mock's three verb colours. No kit colours. Pictures on phones.

**Your own knockouts.** While the knockout callout of section 5.10 is naming a fighter you knocked out, that line is
not also added to your feed: the callout is that line, moved to the middle of your screen. Everyone else's feed has
it as usual, and so does yours whenever the callout cannot show or cannot print the name (section 5.10 gives the
cases). A name is on your screen once.

**Needs.** RingOut's added seat and batch arguments, and the Fighters folder for pictures. The connection to RingOut
is made as soon as HT_RoundState appears (watching for it to be added, not waiting ten seconds for it), before
anything else in the controller, so no early line is lost.

**Unsure.** Whether right-aligned lines under a centred row read as one group or two on a very wide screen. Only
play shows it.

**Acceptance.** Knock a bot out: "YOU KO its_Rook" is on screen within half a second, white, ringed and readable
over the snow map's sky. Three go out in one batch: three lines arrive together. Stand still for six seconds: the
feed is empty. On the phone screen the same knockout shows two pictures with KO between them and no names.

### 5.5 The small signs

**Based on:** the mock's announce stack (centred under the top piece), its sign sizes and lives; the owner's words on
the area signs ("make the popup QUICK", and no animation on the words) and on how a passing sign moves ("appears from
the left, slowly goes right, then fades away towards the right"; I could not tell from the sources which sign that
sentence was first said about, and I apply it to the last-player call and the notes); the owner's four recorded lines
in `Config/VoiceLines.luau`. The two-slot rule, the waiting rule, the two state signs PAUSED and ENDS IN, the
two-line note on phones and all the triggers are mine or come from `research.md`.

**Two slots, never a pile.** Under the top piece there is one slot for a STATE sign, which stays as long as the
state does, and under it one slot for a PASSING sign, which comes and goes. Only one passing sign shows at a time;
others wait their turn in this order: a last-player call first, then an area sign, then a note. A waiting sign whose
moment has passed (a "5 LEFT" when three now stand) is dropped. While a big call is up (TUSSLE!, the winner) passing
signs wait. This is what keeps the stack from reaching your fighter on a phone: the proof's earlier runs with three
and four signs stacked failed there. One more rule came from the slab look: each slab's ink outline adds a few
pixels, and on the notched phone, with the top piece under the bar, a state sign and a call under it reached the
fighter by 2 px. So on a phone whose top piece stands under the bar there is ONE slot: a passing sign has it for
its short life, and the state sign (PAUSED, ENDS IN) steps aside and comes back when the passing sign has gone.

Two personal pieces use these same slots and are designed in their own sections. The OUT card (5.9) takes the STATE
slot for three seconds when you are knocked out, ahead of PAUSED and ENDS IN, which return after it; on a
one-slot phone it keeps the slot for its whole life and a passing sign waits. The knockout callout (5.10) is a
PASSING sign and goes first in the order, ahead of a last-player call; it never waits, and when it cannot show at
once its line simply stays in the feed.

**The last-player calls.** A banner with the number in a block at its left end: "5 LEFT", "4 LEFT", "3 LEFT"
(300 by 50 on the stage, 25 px letters, the number 1.25 times that), then "FINAL 2" (320 by 50), all on purple
(section 5.1 says why). It slams in, drifts
24 px to the right over its life of 1.8 s, and fades to the right. It shows only when Alive falls during Fighting,
once for each count in a round. If Alive jumps from 6 to 3, only "3 LEFT" shows. A round that starts with five or
fewer shows no call at its start: nothing fell. There is no call at one: the round is over. With each call the
owner's voice line plays (section 6).

**The area signs.** "TRAINING AREA" on teal (280 by 42, 20 px letters) when your HT_TrainingFree attribute turns on;
"LOBBY AREA" on purple (240 by 42) when it turns off while your HT_InLobby attribute is true, and only then. The
server sets both in the same pass, HT_InLobby first (`LobbyService.luau:1231`, then 1253), and it takes HT_InLobby
away when a round moves you to the arena (`LobbyService:Release`, line 394). So a fighter carried out of the
training area by a round's start gets no "LOBBY AREA" (they are not in the lobby), and a knocked-out player set
back down in the lobby gets none either (nothing about training changed). A fast slam, 1.4 s, gone. The words do
not animate.

**The AFK note.** "AFK on. You'll sit out the next round." and "AFK off. You're in for the next round." (the mock's
sentences; no code sends them today). A slate plate, 16 px letters, sized to its sentence; on a phone the sentence
takes two lines so the plate stays narrow. It slides in from the left and stays 3.0 s for "on" and 2.25 s for "off"
(their lengths at a child's reading speed). It is shown when the HT_AFK attribute on your player actually changes,
not when the button is pressed, because the server silently refuses the toggle in a round and within half a second
of the last one.

**The quest note.** The server already builds "Quest done  ·  claim it at the board" and "N quests done  ·  claim
them at the board" at a round's end, and no client shows them. Quests are a later area, but their note will need this
same slot, so the proof measures it and it queues like any note. Area 1 does not build it.

**State signs.** "PAUSED" (slate, 200 by 42) while the server's Paused value is above 0. "ENDS IN 4:59" (slate, 280
by 42) while an admin's time limit (FightEnd) is running, counting down. If both are true PAUSED shows. These exist
because an admin can hold or limit a round and players would otherwise see a frozen clock or a round that ends for no
reason.

**Reserved, not built.** "ARENA CLOSING" (the mock's banner with its "!", 300 by 42, 2.5 s, a passing sign; its
colours are not settled, section 5.1) waits for a server feature that sets ShrinkActive. "SPECTATING" (slate, 250 by 42, a state sign) waits for a spectate controller
that sets HT_Spectating. Their room is proven; they are built when their signals exist.

**Preserve.** Area signs quick. The owner's sentences. Signs centred under the top piece. Nothing over the fighter.

**Needs.** Nothing new from the server. The voice lines uploaded (section 6).

**Unsure.** Whether drifting 24 px reads as "slowly goes right" or needs more; it is a number to set by eye in
Studio.

**Acceptance.** With six standing, knock one out: "5 LEFT" slams in under the row and the owner's line is heard once;
knock two out in one batch: only "3 LEFT" shows and only that line plays. Walk into training: the teal sign is gone
within a second and a half. Press AFK in the lobby: the note appears; press it during a round: nothing appears,
because nothing changed.

### 5.6 The countdown and TUSSLE!

**Based on:** the mock's countdown and TUSSLE! (sizes, the pop from thin air, the per-letter slam, white on red); the
owner's words: "a white number ... don't add any effects ... it should be frameless", "popout of thin air, and it
shuld take up the screen", then "the countdown shouldnt be THAT big", and "I like the white on red."; `Core/HudLogic.
countBeat` and `countLate`; the mock's record of the number as "a plain WHITE number (170 px, one thin ink outline,
no plate)" (`HANDOFF.md:6264`) and its later sizes (700 px, then 400 px after "shouldnt be THAT big",
`HANDOFF.md:6274-6277`); and the owner's word relayed on 2026-12-11 for who sees it: "Fighters only" (lobby players
keep their lobby screen). From outside: Smash Ultimate counts on a strict one-second beat with each numeral up for
0.8 to 0.9 s, 20 % of the height tall, and its "GO!" is larger than the numerals (34 %), holds 0.7 s and hides
nothing; Fall Guys puts 13.6 % numerals over your own character; RIVALS rests a number for 80 % of its beat. The band
rule for TUSSLE! and the trigger are mine.

**The numbers.** 3, 2, 1, one each second, for the last three seconds of Starting; the first second of Starting is
under the map fade and shows nothing. Each is a plain white number with one thin ink outline and no plate, no
second ring, no drop, no shadow colour and no effect: the owner's "a white number ... don't add any effects ... it
should be frameless", drawn in the mock as "one thin ink outline". Thin is 3 % of the number's size, which is the
mock's own figure (a 12 px outline on the 400 px number, `hud.src.html:1169`): about 12 px on a 1080-high screen. It
is one of the three leaned images of section 3, leaned 13 degrees like the arena's plates. Its cap height is 26 % of the screen's height (a letter size of 36 % of the height;
the mock's was 38.5 %, which reached into the room kept for the later areas, and the owner had already said it should
not be that big). It stands at 46 % of the height in the middle of the screen, which is over your own fighter: you
are held and cannot move, nothing else is there to see, and the owner asked for it in the middle. It appears from
nothing over 0.34 s (from 4 % size, blurred in the mock; in Roblox from 4 % size and clear, growing to 114 %, back to
96 %, then 100 %), stands, and from 0.66 s vanishes over 0.24 s by growing to 150 % and fading. So each number is on
screen 0.9 s of its second and at rest for most of it, like the measured games.

The numbers are for fighters only, the owner's word of 2026-12-11. In the code's terms: they are shown only to a
player whose HT_InRound attribute is true and whose own character has HT_RoundHold (both set in `startRound`,
`RoundService.luau:305` and 310), only while Phase is Starting and CountdownEnd is set, and they are keyed to the
beat changing in `countBeat`, not to CountdownEnd changing, so a pushed-back clock cannot replay a number. A held
start (Paused above 0) shows PAUSED and no number. Players in the lobby, AFK players and someone who joined
mid-count keep their lobby screen: no numbers and no TUSSLE!. What they do see is in section 5.8.

**TUSSLE!** Seven letters, white, leaned images like the numbers (section 3), each with an 8.4 px ink outline on the
stage (4 %, the mock's), a green block shadow (the game's "go" green in place of his earlier red; section 5.1 and
question Q15) down and to
the right (5 % and 6 % of the letter size) with an ink shadow under that, the whole word turned 4 degrees
anticlockwise. Each letter slams in over 0.38 s from 3.2 times its size, 16 degrees off and 46 px high, 0.045 s
after the letter before it. The word stays 1.15 s and vanishes over 0.24 s.

The server frees the fighters BEFORE it changes the phase. So the word is started by whichever comes first: the hold
on your own character clearing, or Phase turning to Fighting. That puts the first letter on the same frame you can
move. And because you can move and be hit while it is up, it must not cover the fight: it stands in the band between
the top pieces and the top of your fighter's head, as large as that band and the centre column allow, up to a letter
size of 20.2 % of the height (the mock's) and 56 % of the width (86 % on a phone). The proof's
numbers with 25 standing: 819 by 246 px at 1920 by 1080, 550 by 164 at 1280 by 720, 387 by 115 in the 1190 by 536 window
where the row is under the bar, 292 by 86 on the small phone. It never touches the
row, a sign, the feed or your fighter. It is wider than the numbers and shorter, which keeps the "go word is the
big one" feeling without covering anyone.

TUSSLE! is for fighters only too: a player whose HT_InRound is true sees it; nobody else does. Someone whose client
learns of the fight more than 0.4 s late (`countLate`) sees no word: a late word is worse than none. If Starting
jumps straight to RoundOver there is no word.

**Preserve.** White, frameless numbers with no effects. Out of thin air. Not too big. White letters on a hard block
shadow for TUSSLE! (the shadow's colour is the one thing changed).

**Needs.** The three number images and TUSSLE!'s letter images from section 3 (seven image labels for the slam, cut
from one small sheet of six letters).

**Unsure.** The blur at the start of the mock's pop has no cheap Roblox equivalent; I leave it out and say so.
Whether 26 % is the right "not THAT big": it is set by one number.

**Acceptance.** Film a round start at real speed from the game's camera. Each number is fully formed within a third
of a second and gone before the next. TUSSLE!'s first letter lands on the frame your fighter can first move (step
the film: the hold releases and the T is on screen in the same or the next frame). During the word, your fighter and
the nearest opponent are fully visible. A player who joins during the count sees no number, and a player standing in
the lobby through the same start sees neither a number nor TUSSLE!. In a still of the 3, the number has one thin
dark outline and nothing else around it.

### 5.7 The end of a round

**Based on:** the mock's ROUND OVER strip and its round change ("Rise and settle", about 0.8 s of cloud, agreed for
both the start and the end); the server's 6 s RoundOver. From outside: Smash's "GAME!" is one word a quarter of the
screen tall for about 1.6 s over a frozen scene; Fall Guys' "ROUND OVER!" is up about 1.9 s; BedWars prints its
winner text at 6.7 % of the height and Arsenal on a band 15 % tall; a deciding knockout is acknowledged within half a
second everywhere. The owner's answer of 2026-12-11: an ending won by a bot names the winning bot with its portrait.
The winner call for a player, its timing and "YOU WIN!" are mine (the mock has only the strip), and are still
question Q4.

**The sequence, in seconds from the phase turning to RoundOver.**

At 0.0 the deciding knockout's line is in the feed like any other, and the row holds still with the one head or card
left standing, crowned if it holds the crown. The row reads the Fighters folder, so it does not care that the server
has already removed the fighter tags.

At 0.8 the row leaves (0.26 s) and the winner call arrives in the band above your fighter: the winner's head
picture and name on one line (letters 7.5 % of the height, the picture 1.3 times that, the name fitted by the name
rule into at most half the screen's width: it shrinks to 16 px, 14 on a phone, before any letter is cut, and the
proof checks every screen and state with the longest real names), and under it "WINS!" at 13 % of the height, white with the ink stroke, slammed in
like a banner. A bot winner shows its portrait (the stored one, section 5.3) and its name exactly like a player's, with no BOT
mark (the owner, 2026-12-11); this part is not waiting on Q4. On the winner's own screen the call is "YOU WIN!"
alone, at 16 % of the height. Passing signs wait while it is up. It stays 3.0 s and leaves over 0.26 s.

At 4.1 the centre is free for the payout, a later area. Area 1 shows the slate "ROUND OVER" strip at the top until
the phase changes.

When Winner is "" (nobody won) there is no call: the row leaves at 0.8 and the "ROUND OVER" strip shows from then.
No reason is printed; the server does not publish one.

One thing about bots has to be said plainly, because the owner's answer rests on it. The server names a bot as the
winner only when exactly one fighter is left and it is a bot. When the last real player goes out and two or more
bots still stand, the server ends the round with no winner at all (`Core/Round.settle`, `Round.luau:143-150`: with
no players left "bots do not fight on among themselves and nobody wins"; `RoundService.luau:117-128` counts the
players). Area 1 cannot name a bot the server did not name, so that ending shows "ROUND OVER". If the owner wants a
bot named there too, the server has to pick one (the crowned bot would be the natural pick); that was question Q13.

**Q13 answered 2026-12-11: "Let the bots fight on".** So the server rule changes: when no player is left and two or
more bots stand, the round goes on until one bot is left, and that bot is the winner, named with its name (no BOT mark) and its
portrait like any one-bot win (answer (g)). The change is one rule: `Round.settle` stops returning "none" for
`players == 0` (its spec in `tests/` changes with it; the two calls at `RoundService.luau:408` and `:504` stay as
they are). Everyone left is watching then, so area 1 shows the watcher's view from the per-viewer table (5.8) with
the row, feed and strip live until the bot winner's call. Checked: fill bots already aim at "the nearest other fighter still in the
round" (`DummyService.luau:578`), bots included, so they do fight each other. Unsure, to check in the build: that the admin time limit (FightEnd) or the
arena closing still ends a stalled bot fight; if bots stall, the build adds a time limit for bots-only fights and says
so.

If an admin stop turns RoundOver into Intermission in one frame, whatever is up closes in 0.18 s. When Intermission
starts, the map fade covers the screen for about two seconds; the "NEXT ROUND" strip appears after it, when the
server starts counting.

**Preserve.** The slate ROUND OVER strip with no shine. The agreed round change. Nothing black between rounds.

**Needs.** WinnerSeat and the Fighters folder for the picture.

**Unsure.** Whether 0.8 s of hold before the call feels like a beat or a lag: set in play. How the payout wants the
centre and when: that area's plan decides, and this sequence gives it the centre from 4.1 s.

**Acceptance.** Win a round: within half a second the last knockout is in the feed, within a second "YOU WIN!" is on
screen, and it is gone before the payout would need the room. Watch someone else win: their picture, name and
"WINS!". End a round with an admin stop: no call, and nothing left on screen a fifth of a second later.

### 5.8 Who sees what

**Based on:** the setters of the real attributes, read on 2026-12-11, and the owner's word of that day for the count
("Fighters only": lobby players keep their lobby screen). The reading of that word for the row is mine and is
question Q12.

Area 1 never asks "is this player a fighter?" in its own way. It reads what the server sets, and these are the
setters. **HT_InRound** on a player is set true when `startRound` places them (`RoundService.luau:305`), cleared when
their out is settled (line 350) and cleared for everyone when the round ends (line 433). **HT_RoundHold** on a
fighter's body is set in `startRound` (line 310) and for a bot an admin spawns mid-round (line 673), and cleared by
`beginFight` (line 405), by a settled out (line 347) and at the round's end (line 423). **HT_Eliminated** on a
player is set when their out is settled (line 351), straight after HT_InRound is cleared, and cleared at the round's
end (line 432). **HT_AFK** is switched by the player's own request and only when they are not in a round (lines
713-718); a player with it is not placed in the next round (line 188). **HT_InLobby** is set when the lobby takes a
player (`LobbyService:Enter`, `LobbyService.luau:415`) and kept true by the lobby's position pass while they are
inside it and not standing in a round (line 1231); it is cleared when a round moves them (`Release`, line 394).
**HT_TrainingFree** is set by the same pass while they are on foot in the training area, which is inside the lobby
(line 1253). The phases are HT_RoundState's Phase: Intermission, Starting, Fighting, RoundOver.

From those, seven kinds of viewer. A **held fighter** has HT_InRound and a held body; that is every fighter through
Starting. A **fighter in the fight** has HT_InRound and no hold. A **knocked-out watcher** has HT_Eliminated and no
HT_InRound, and has been set down in the lobby, so HT_InLobby is true. An **AFK player** has HT_AFK and is in the
lobby. A **lobby player who is not playing** has none of the round's marks and HT_InLobby (the round was full, or
their character was not alive when it started). A **late joiner** arrived after the round began: the same marks as
a lobby player, but their client has missed every RingOut so far. **Staff** (the HT_Admin attribute, or Studio) are
always also one of the other six; they see the same pieces as that kind, with their readouts on screen and a
narrower centre column (section 5.1).

What each sees, phase by phase, in words first. In **Intermission** nobody is a fighter, because the round's end
cleared every mark. Everyone sees the NEXT ROUND strip while the server counts, PAUSED if the clock is held, the
area signs as they walk in and out of training, and the AFK note when their own HT_AFK changes; nobody sees a row or
a feed, and Roblox's player list is on. In **Starting** the player list goes off for everyone and the strip is gone.
Held fighters see the row fill and the numbers 3, 2, 1 (or PAUSED and no number on a held start). Nobody else sees
a number. My reading of "lobby players keep their lobby screen" is that the big calls are not theirs, and that the
row still appears for them, because it is the only thing that tells a watcher who is in the round; if the owner
meant that nothing at all should change on a lobby player's screen until the fight is on, the row waits for
Fighting for them (question Q12). At the **TUSSLE! moment** only a player with HT_InRound sees the word. In
**Fighting** everyone sees the row (or the standing count where the row gives way), the feed, the last-player calls
with their voice lines, and PAUSED or ENDS IN. Fighters get no area sign and no AFK note: they are not in the lobby
and cannot switch AFK. A knocked-out watcher sees their own out as a line with "YOU" in it and their head crossed
and sinking like anyone's; after that they are a lobby player whose seat is marked out. In **RoundOver** everyone
sees the row hold, then the winner call or the ROUND OVER strip; only the winner (still HT_InRound) sees "YOU WIN!".
The player list stays off until Intermission.

The table repeats that, piece by piece.

| Viewer (what marks them) | Intermission | Starting | The TUSSLE! moment | Fighting | RoundOver |
|---|---|---|---|---|---|
| Held fighter (HT_InRound, own body HT_RoundHold) | not a fighter yet | row; 3, 2, 1; PAUSED on a held start; no strip; list off | becomes the next row | - | - |
| Fighter in the fight (HT_InRound, no hold) | - | - | row; TUSSLE!; feed (leavers' lines); a knockout credited to you in this moment stays a feed line, no callout | row with your white edge; feed; last-player calls; PAUSED, ENDS IN; the knockout callout (5.10) for 2 s each time a batch credits you, first in the passing slot, in place of that line in your feed | row hold; "YOU WIN!" if you won (it stands for the deciding knockout: no callout), else the winner call or ROUND OVER; a callout only when the round ended with no winner and the last batch credited you |
| Knocked-out watcher (HT_Eliminated, HT_InLobby) | - | - | no word; the OUT card (5.9) if your out was settled as the fight began (you reset or died in the count) | the OUT card (5.9) in the state slot for 3 s from the batch that took you out, then never again this round; row (your head gone); feed, your own line reads YOU; a knockout credited to you after you are out is a feed line, no callout; calls; state signs; area signs; no AFK note until the round ends | the OUT card if the deciding batch took you out, above the winner call; row hold; winner call or ROUND OVER |
| AFK player (HT_AFK, HT_InLobby) | strip; PAUSED; area signs; AFK note; list on | row; no numbers; area signs; AFK note; list off | no word | row; feed; calls; state signs; area signs; AFK note | row hold; winner call or ROUND OVER |
| Lobby player, not playing (HT_InLobby only) | strip; PAUSED; area signs; AFK note; list on | row; no numbers; area signs; AFK note; list off | no word | row; feed; calls; state signs; area signs; AFK note | row hold; winner call or ROUND OVER |
| Late joiner (as a lobby player, RingOuts missed) | as a lobby player | row from the Fighters folder; no numbers | no word | row and counts from the Fighters folder; the feed starts empty; no call for a count already passed; state signs if the state still holds; never an OUT card or a callout (they hold no seat) | winner call or ROUND OVER if WinnerSeat is set when they arrive and less than 3.8 s of RoundOver have passed; else ROUND OVER |
| Staff (HT_Admin or Studio) | as their kind above, plus readouts | the same | the same; a narrower TUSSLE! on small screens | the same | the same |

The two personal pieces follow the same marks. The OUT card is shown to the one player whose own seat in the
Fighters folder has just been marked out, which is the same moment the server sets their HT_Eliminated
(`RoundService.luau:351`); AFK players, lobby players and late joiners hold no seat and never see one. The callout
is shown only to a player who still has HT_InRound when a batch credits their seat; once they are out themselves,
a credit that arrives late is an ordinary feed line with YOU in it.

Three rules fall out of the table and the rest of the plan now agrees with them. The numbers and TUSSLE! are keyed
to HT_InRound and the hold, never to the phase alone. "LOBBY AREA" needs HT_InLobby to be true at the moment
HT_TrainingFree turns off (section 5.5). And the white edge, "YOU" in the feed and "YOU WIN!" come from your seat in
the Fighters folder (your UserId), so a watcher never gets any of them.

**Unsure.** Whether a new player's client has HT_InLobby set before its first frame of area 1; until it is set the
area signs simply do not show. Whether an AFK note should show to an AFK player during a fight at all (it can:
they may switch it in the lobby mid-round); I kept it because it answers their own button.

**Acceptance.** With two clients in one play test, one fighting and one in the lobby: at the round's start only the
fighter's screen shows 3, 2, 1 and TUSSLE!, both show the row, and both lose Roblox's player list at the same moment
and get it back when the lobby clock returns.

### 5.9 The OUT card

**Based on:** the owner's answer to Q11, 2026-12-11: "Design them here", and his example of the words, "OUT · 7th".
`research.md` for the need: Arsenal ends on "You placed: 1st!" under its podium (line 209), Murder Mystery 2 shows
only the local player's own result (line 222), and the finding at line 211 reads them as "one fact first ... then
the detail, including the local player's own place" and leaves a personal line "for the owner to decide"; the older
`design/hud-plan.md` (line 487) also planned a sign "once, when you are knocked out". The mock draws no such card:
I searched `hud.src.html` for it and found only the out sequence of a head in the row (line 1305), which this card
reuses. The server's rules are read from `RoundService.luau`, `Core/Round.luau` and `RewardService.luau` on
2026-12-11 and cited line by line below. The place rule, the card's contents, its slot, its timing and its colours
are mine.

**What is missing now.** When you are knocked out today the only thing that happens to you is that you are set down
in the lobby (`RoundService.luau:352-354`). With the rest of this plan built, your head in the row is crossed and
sinks and a feed line reads "NAME KO YOU", both of which look exactly like anyone else's out and both of which are
gone within a second or six. Nothing says "that was you, you are out of this round" and nothing says how far you
got. And the server never publishes a place at all: there is no place order anywhere in `RoundService`, only who
is standing (`standing`, line 70) and who is waiting for the batch (`outs`, line 71). You can tell by being knocked
off third from last in a round of 25: nothing tells you that you came third.

**How the place is worked out, with the real tie rules.** The facts first. A fighter is noted out the moment the
server sees them under the line, past the play area, dead, reset or gone (`checkOuts`, lines 373-401), but nothing
is settled then: outs wait in `outs` until half a second after the first of them (`Round.batchDue`, `Round.luau:
136-138`; `EliminationBatchSeconds = 0.5`, `GameConfig.luau:236`), and then `settleOuts` (lines 333-362) takes every
one of them out of `standing` in one pass, in no fixed order (it walks a table keyed by the body), and only after
the whole pass does it ask how many stand (`Round.settle(countStanding(), ...)`, lines 408 and 504). The game
already treats one batch as one moment: its own rule is "if a batch takes everyone who was left, nobody wins"
(`Round.luau:7-8`). So the batch is the tie, and the place rule follows the game's own:

- **Your place is one more than the number of fighters still standing when your batch has been settled.** Seven
  stand, you alone go out: six outlasted you, you are 7th. Bots are fighters and count like anyone, as they do in
  the row and in Alive.
- **Everyone who goes out in the same batch shares the same place, the better one.** Seven stand and three go out
  together: four outlasted all three, so all three are 5th, and nobody is 6th or 7th in that round. This is the
  ordinary way a tie is ranked (two runners who tie for second are both second and nobody is third), and it is the
  only fair one here, because the server does not settle outs in the order they happened. I did not rank inside a
  batch by the stored moment of each out (`out.at`, line 368): two fighters punched off the same edge by the same
  hit would be split by which body the server's loop happened to look at first that frame.
- **Nobody is 1st unless the server names a winner.** When a batch takes everyone who was left, nobody stands and
  the rule above would call them all 1st, but the server says of exactly that case that nobody wins. So a place is
  never better than 2nd on a card: the last fighters out together are all 2nd, and first place stays empty. In one
  line of code: the place is the larger of 2 and the standing count plus one.
- **A fighter who leaves the game, dies or resets takes a place like anyone.** Their out goes through the same
  batch (`noteOut(model, true)`, lines 388-390 and 730-736) and lowers the standing count for everyone who goes
  out after them. A player who quit when 20 stood was 20th, whether or not anyone is there to read it. Someone who
  died or reset is still in the server, is out with the cause "left" and sees their card with their place.
- **Bots fighting on change nothing for you.** By the owner's answer to Q13 the bots fight on after the last
  player is out (section 5.7). Your place was fixed by your own batch: if three bots still stood, you were 4th,
  and you stay 4th while they finish.
- **A fighter still standing when an admin's time limit or stop ends the round has no place and no card.** They
  were never out (`AdminStop` and the time limit settle whoever is already waiting and then call `finishRound(nil)`,
  lines 498-501 and 587-590). Those who were waiting in that last batch get their places in the ordinary way.
- **One staff-only oddity, said plainly.** An admin can add bots to a round in progress (`AdminSpawn`, lines
  653-680), which raises the standing count. So in such a round a later out can carry a worse number than an
  earlier one (out at 5th, then three bots are added, then the next one out is 7th). Each card is true when it is
  shown and it is gone three seconds later, so nothing on screen contradicts itself; and it is why the card prints
  the place alone and not "7th of 25": Total moves (it has no ceiling, section 4) and the shared places leave gaps.

The place is worked out by the server, once, and published; the client never counts. A client that counted Alive
itself could read it between two of the batch's changes arriving (the order in which attributes and the RingOut
events reach a client is one of the things I could not check, section 13), and a wrong place shown for a second is
worse than none.

**What the card is, part by part.** One slate candy slab (`Candy.slab` with the plain job and `button` false,
section 5.1), standing in the STATE slot of section 5.5: centred, directly under the top piece. On the 1920 by
1080 stage it is 300 by 56, the height of the strip's plates, which is 5.2 % of the screen's height, or 6.0 % with
its ink outline; it widens if a place ever needs more room and the proof measures it with the widest three-digit
place there is, "402nd". With their outlines the proof's cards are 309 by 65 px on 1920 by 1080, 247 by 52 on
1280 by 720, on the tablet and in the 1190 by 536 window, 198 by 40 on the small phone and 220 by 45 on the notched
one.

On it, from the left: **your own head picture**, the same head shot the row uses, with the WHITE EDGE that means
YOU, turned grey and darkened to 72 % and crossed with the game's red cross: it is your head from the row, in the
same state the row has just shown it in, so the card needs no word for "you". It is 62 % of the card's height
(34.7 px on the stage) and never under 24 px, the feed picture's size. Then the word **OUT**, white with the ink
stroke, in 26 px letters on the stage (never under 13 px, 12 on a phone). Then **a small round dot**, white with
an ink ring, a drawn dot and not a character: the owner's example has "·" between the two, and that character is
not among the 95 on the letter sheet (section 3). Then **the place**, "7th", in letters 1.25 times the word's, the
same step by which a last-player call's number is bigger than its word: a number with its English ending in small
letters (1st does not occur; 2nd, 3rd, 4th; 11th, 12th and 13th; 21st, 22nd, 23rd; 101st; 111th). Exactly as
built, the card reads: picture, "OUT", dot, "7th". A bot never sees a card and no name is printed on it, so the
name rule has nothing to do here. The larger-text setting does not change it: these are game words and a number.

**Colour by job.** Slate, because slate is the quiet colour and from this moment you have nothing to do but watch;
the white edge because the picture is you; the red cross because red's one meaning in area 1 is "this fighter is
OUT", and the cross on a picture stays the only red there is. The card itself is not red: a whole red plate would
be a second red thing, and the owner has already called a red look for the last five "overdoing it". No gold, on
any place: gold is money and prizes only, and a place pays nothing. I checked: a round pays for playing, for hits,
for ring-outs and for the win, and nothing for where you came (`Core/Payout.luau:40-63`; `Config/Abilities.luau:
67-74`). So 2nd and 3rd get no medal colour, and the place is plain white lettering like every number. The choice
of slate over red is question Q16.

**Motion, beat by beat, from the frame your seat is marked out.** At 0.0 the card slams in on the spring that
overshoots 14 %, over 0.30 s, like a banner (section 5.1); your picture arrives already grey. In the same frame,
above it, your head in the row starts its own out sequence (section 5.3), so the head that greys in the row and
the grey head on the card are seen as the same thing. At 0.30, as the card lands, the cross is drawn over the
picture, the first bar in 0.12 s and the second 0.10 s later, the row's own timing. At 0.45 the place pops once,
to 1.25 times and back over 0.32 s, the knockout tab's pop. Then it stands still. At 3.0 s it leaves over 0.26 s,
sinking a little and fading, and it does not come back in that round. Three seconds is inside the two to four the
vault gives a banner (`05 UI and UX/Notification and Toast Systems.md`, line 32) and close to the 3.3 s RIVALS
gives its personal line (`research.md:182`); the card has two things to read and one of them matters to you, so I
did not make it shorter. With Reduced Motion on it fades in over 0.12 s with its cross already drawn, and fades
out.

**Sound and haptic.** The card has no sound of its own, and that is a decision, not a gap. The ring-out call is
already agreed and already built: one flat sound, heard by everyone, "the one who was rung out" included, once for
the batch (`design/sound_ringout_plan.md`, lines 35-38, agreed 2026-12-11; `Core/RingOutCall.luau`;
`RingOutSoundController.luau`). It plays on the very batch that puts the card up, so the card lands on the round's
biggest sound, and a second sound for "you are out" on the same beat would be two sounds for one event, which the
owner's sound rules forbid. When you are out because you died, reset or left, the call does not play (it plays
nothing for "left", `RingOutCall.luau:13-17`) and the card arrives in silence, which fits: nobody knocked you out.
The vibration is a question, Q19: his answer to Q8 covers TUSSLE! and your own knockouts, not being knocked out,
so I have not added one; my recommendation is one pulse, under the same Vibration switch.

**How it fits the rest.** *The sign slots:* it is the state slot's first occupant. PAUSED or ENDS IN step aside
for its three seconds and return, and a passing sign under it (the last-player call your own out caused, an area
sign as you walk the lobby, the AFK note) shows in the passing slot as usual. On a phone whose top piece stands
under the bar there is one slot (section 5.5); there the card keeps it for its whole life and a passing sign
waits, and a call that is out of date by then is dropped as always. *The row:* your head leaves the row as the
card arrives, and after that you are a watcher whose seat is marked out. *The feed:* your own out is still a line
there ("NAME KO YOU", "YOU FELL", "YOU LEFT"); it says who did it, which the card does not, so the two do not
repeat each other. *A big call:* the band a big call stands in starts under the state slot, so when the deciding
batch is the one that took you out, the card stands above the winner call through the hold and the call; the
proof builds that on every screen. There the card says your place and the call says who was first. *The row and
strip at the end* are untouched. *Coins:* nothing on the card is money. What the round paid you arrives at the
round's end as it does today (`RewardService:RoundEnded`, lines 68-92) and belongs to the payout area. *The
spectate area later:* SPECTATING is reserved as a state sign in this same slot (section 5.5), so the hand-over is
already shaped: the card for three seconds, then, when a spectate controller exists, SPECTATING in the place the
card has just left; and the older plan's "Press SPECTATE to watch" (`design/hud-plan.md:487`) can follow the card
in the passing slot. Neither is built here. *A place at the round's end* (a line such as "You placed 7th" beside
the payout) is that area's to design; the server's published place is there for it to read.

**What it needs from the server.** The Fighters folder approved in Q2, and one thing more than Q2 named: **a Place
attribute on each seat**, 0 while the fighter stands, set to their place when their out is settled. It costs one
pure rule and a second pass: `Core/Round` gains `place(standingAfter)`, the larger of 2 and `standingAfter + 1`,
with a spec for each tie above; and `settleOuts` first takes the whole batch out of `standing`, as it does now,
and then stamps every seat of the batch with the same place before it marks them out. The seat's Out attribute is
the card's trigger, not the RingOut event, so a client whose HUD was switched off for a cutscene at that instant
still learns it. Place is set before Out; if the place has still not arrived a third of a second after Out, the
card shows "OUT" alone and the place joins it when it comes. Nothing else is needed, and nothing is asked of a
client.

**Preserve.** One meaning for red. No gold on a place. Nothing over your fighter. The slots' rule that signs
never pile.

**Unsure.** Whether Place and Out, set in the same server step on the same object, can reach a client in two
separate frames (hence the third-of-a-second rule). Whether three seconds feels right for someone who has just
been set down in the lobby and is looking around: set in play. Whether your screen is covered for a moment when
the server moves you to the lobby: I found no fade on a lone player's move (the only screen fade in the client is
the map change's, `EnvironmentController.luau:69`), but I did not see it in play. Whether the plain job's light
slate reads as quiet enough for a card this size.

**Acceptance.** In a round of 25 with bots, get knocked off with six still standing: within half a second of
vanishing, with the ring-out call, a slate card slams in under the row showing your own greyed, crossed head with
its white edge, "OUT", a dot and "7th", and it is gone three seconds later and does not return. Stand next to a
bot at the edge and get the two of you knocked off by one hit with five others standing: your card reads "6th"
and the bot's seat carries the same place. Be one of the last two and go off together with the other: your card
reads "2nd" and the strip reads ROUND OVER with no winner. Reset your character with ten others standing: the
card reads "11th" and there is no ring-out call. Be the runner-up: your card reads "2nd" and stands above "NAME
WINS!" without touching it. Nothing on the card is gold. On the small phone the card and a "5 LEFT" call are
never on screen together.

### 5.10 The knockout callout

**Based on:** the owner's answer to Q11, "Design them here". `research.md:182`: in RIVALS, "separate from the
global feed, the player who made the kill sees 'Eliminated <victim>'", with no plate, white with a heavy dark
outline, for about 3.3 s with a fade of about a quarter of a second; that finding ends "raise it as a question for
the owner; do not add it yourself", which Q11 did. The vault's `09 Gameplay Systems/Kill Credit, Assists, Kill
Feed and Death Recaps.md` for how credit is usually decided, and `05 UI and UX/Notification and Toast Systems.md`
for merging same-kind notices that arrive together. The mock has the line "YOU KO Bot 7" in its feed
(`hud.src.html:1186`) and no personal callout. The credit rule is the server's, read from `Core/Round.luau:120-125`
and `RoundService.luau` and cited below. The callout's form, its slot, the rule that it replaces your feed line,
the count form and every timing are mine.

**What is missing now.** When you knock someone out, the only thing that is yours is a feed line at the right edge
among everyone else's, in the same size as theirs, and a tab on your head that ticks up. The knockout is the
thing the whole game is about (a ring-out brawler), it earns you coins, and it is the one moment a player most
wants to be told "that was you". You can tell by punching a bot off the edge in a crowd of 25 while two other
knockouts land in the same second: three lines slide into the feed together and yours is one of them.

**The credit window, as the server has it.** The callout shows a credit; it never decides one. This is what the
server does, and what follows from it for the callout.

- Every hit that knocks someone (a punch, a kick, a bump, a clash, a skill, an ultimate: twelve call sites in
  five services) calls `RoundService:NoteHit(victim, by)`, which stores only the LATEST hitter and when
  (`lastHits[victim] = { by = nameOf(by), at = os.clock() }`, lines 548-553). There are no assists and no "most
  damage": the last hit takes it.
- When the victim is noted out, that moment is stored (`out.at`, line 368): it is when the server first sees them
  under the line, 30 studs below the arena (`EliminationDepth`, `GameConfig.luau:241`), or past the play area's
  edge, not when the batch settles.
- `Round.credit` gives the knockout to the last hitter if the hit was at most `CreditSeconds` = 4 before that
  moment (`GameConfig.luau:252`; the owner's own rule, `design/game.json:141`: "within 4 s"), and to nobody
  otherwise. A fighter who left, died or reset is credited to nobody whatever hit them (line 339). The cause is
  "knocked" exactly when someone is credited (`Round.cause`, `Round.luau:128-133`).
- The credit is settled with the batch, so it reaches you up to half a second after the victim crossed the line,
  and so up to about four and a half seconds after your hit when the victim hung on for the whole window.

What the callout takes from that. **It is fired by the batch and by nothing earlier.** Your client knows you
landed a hit long before the server knows it was a knockout, and it would feel quicker to call it at the hit; I
did not, because a victim who recovers, or whom someone else hits in the next four seconds, would have been
called wrongly, and a callout that takes itself back is worse than one that is on time with the ring-out call.
The batch is also when everyone hears that call, so your callout lands on the sound of your own knockout.
**It is keyed to your seat, never your name.** Two players can share a display name (section 4); the attacker's
seat is one of the RingOut arguments approved in Q2. **It needs no window of its own.** The four seconds are the
server's; the client adds one rule of time only, the half-second lateness rule below. **Being out yourself does
not lose you the credit, only the callout.** The server credits the stored hitter whether or not they still stand
(nothing in `settleOuts` asks), and the knockout is added to their tally (`RewardService:RingOut`, lines 59-64).
But a player who is out is showing the OUT card or is already a watcher, so their late credit is an ordinary feed
line with YOU in it and a tick on their count. A trade, where you and your victim go off in the same batch, gives
you the OUT card and that feed line.

One thing in the window I could not close, and it is a server matter. `NoteHit` writes the latest hitter without
asking whether the victim still stands, and `Round.credit` refuses a hit that is later than the out (`outAt >=
last.at`, `Round.luau:121`). So a hit that landed on a body already noted out, in the half second before its batch,
would replace the real hitter's entry and then be refused: the knockout would be settled as "fell" and the real
hitter would get no credit, no coins and no callout. `RoundService:AllowsFight` (lines 531-545) answers no for a
standing fighter against one who is noted out, which should stop such a hit before it lands; I did not trace all
twelve call sites to see that each asks first. Build step 4 checks it and, either way, makes `NoteHit` ignore a
victim who is no longer standing, with a spec. That is a fault fix on the server, not a change to the rule.

**What the callout is, part by part.** No plate: lettering and a picture on the world, like the feed and like the
RIVALS line it is based on, with the ink stroke that every word on the world carries (section 5.1). It stands in
the PASSING slot of section 5.5, centred under the top piece (under a state sign when one is up), above your
fighter's head. From the left: **the picture of the fighter you knocked out** (a player's head shot or a bot's
stored portrait, section 5.3), grey and darkened and crossed in red exactly as that fighter's head is being
crossed in the row at the same moment; 44 px on the stage, never under 24. Then the word **KO**, the feed's own
verb, white. Then **the name**, white, exactly as the game holds it, a bot's like a player's. As built it reads:
picture, "KO its_Rook". The lettering is 30 px on the stage (2.8 % of the height) and 17 px on the phone page,
against the feed's 19.8 and 12, never under 13 px (12 on a phone); with its picture the callout is 50 px tall on
1920 by 1080 (4.6 % of the height), 41 px on the three smaller wide screens and 30 to 32 px on the phones.

Its width is capped, and the cap is what lets the feed's edge stay still (section 5.4): at most 30 % of the
screen's width on a wide screen and half the safe width on a phone, and never wider than the centre column. Inside
that room the line is fitted as one, by the feed's rule: the whole line shrinks together, half a pixel at a time,
to the floor; then the name is cut to whole characters with three full stops, a bot's like a player's. If it would
be cut under three letters, the callout is the picture and KO alone and the name stays where it can print, in the
feed. A name follows the larger-text
setting and shrinks back before anything is cut, as everywhere. The proof's numbers (measured on the old "BOT Granite Junior 2", longer than any name built now; current ones in
the proof's output): it
longest name the game builds, prints whole at full size on every screen (371 px wide at 30 px on 1920 by 1080;
297 px at 24 px on the three smaller wide screens; 192 px at 15.3 px on the small phone), and still whole at
larger text. Twenty letter W print whole at 25 px on 1920, at 16 on 1280 by 720, at 15 in the short window and at
14.3 and 15.5 on the two phones; on the tablet they are cut to eighteen letters and, for staff on the small phone,
whose readouts narrow the column, to sixteen. In the situations the proof's report prints, no bot's name needs
the picture form.

**Several at once: the count form.** A batch can credit you with two or more (one hit can send two bodies off).
The callout is one per batch, never one per body: then it shows the victims' crossed pictures side by side, up to
four, and "KO x2" (the number is how many, to "KO x74" in the proof), and it prints no names; the names are in the
feed, where those lines are added as usual, because the callout is not saying them. If a second credited batch
arrives while a callout is still up, the callout does not stack and does not queue: it changes in place to the
count form for all of them so far, its life starts again, and the name it was printing goes to the feed as the
line it always was. So a streak reads "KO its_Rook", then "KO x2", then "KO x3", each change a small pop, and the
count goes back to nothing once a callout has left.

**No double-showing.** Three things on screen answer one knockout, and each says something different. The
*callout* says who, to you alone. The *feed* says who knocked out whom, to everyone; on your own screen the line
for a fighter the callout is naming is held back, so the same sentence is never on your screen twice (section
5.4). Exactly one of the two always carries it: the feed line is added at once whenever the callout is not
naming that fighter, which is when a big call is up, when you are out, when the callout is in its count form or
its picture form, and when the callout was late; and if a callout is cut short (the round ends under it, the HUD
is switched off for a cutscene) the line it was naming is put in the feed with what is left of its six seconds.
The *knockout tab* on your head ticks up and pops and the crown may hop to you (section 5.3); those are your
total and the lead, not this knockout. **And the callout shows no coins.** A credited knockout is worth 10 coins
(`PerRingOut`, `Config/Abilities.luau:71`), but nothing is paid when it happens: the server only adds one to your
tally (`RewardService:RingOut`, lines 59-64) and pays once, at the round's end, in one sum with its lines, "2
ring-outs" among them (`RoundEnded`, lines 68-92; `Core/Payout.luau:57-58`), which the client shows then
(`AbilityController.luau:355-362`) and which the payout area will show properly. A "+10" on the callout would
show the same coins twice, and it would sometimes be false: a round pays nothing at all to a fighter with no
counted hit or in a round too small to count (`Payout.luau:44-46`), and a player who leaves is never paid
(`RewardService.luau:73-75`). So no coin, no number of coins and nothing gold is on the callout: gold is money and
prizes only, and the callout is neither. White lettering, a grey picture, a red cross.

**When it does not show.** While TUSSLE! or the winner call is up, or due: the callout never waits, because a
callout that arrives late is no longer about the thing you just did. The deciding knockout has none at all: on
your screen "YOU WIN!" is its callout, and its line is in the feed as section 5.7 already says. When you are out
yourself. When your client learns of the batch more than half a second late, or the HUD is off for a cutscene at
that moment. To anyone but the credited player. In every one of these the feed has the line.

**Motion, beat by beat, from the frame the batch arrives.** At 0.0 the callout slams in over 0.30 s on the spring,
the picture already grey. At 0.30 the cross is drawn over the picture, 0.12 s and then 0.10 s later, the row's
own cross. It stands still. At 2.0 s it leaves over 0.26 s, drifting 24 px to the right as it fades, the way the
last-player call leaves. Two seconds is the longest name's reading time at the research's seventeen characters a
second (23 characters, 1.35 s) plus the slam; it is shorter than RIVALS's 3.3 s because a brawl has the next
knockout coming and because a last-player call may be waiting behind it. A change to the count form is one pop of
the number (0.32 s, to 1.25 times) and no new slam. With Reduced Motion on it fades in over 0.12 s with the cross
drawn, and fades out.

**Sound and haptic.** No sound of its own, for the same reason as the OUT card: the batch that fires the callout
is the batch the ring-out call plays on, for everyone, once (`design/sound_ringout_plan.md:35-38`), and that plan
says in so many words that the HUD's "knockout" sound role "becomes this same `ring_out`, so the two can never
both play" (lines 52-53). The earlier beat sheet in section 6 had a soft tap for a feed line and "one brighter,
rounder knock" for your own knockout; both were written before the ring-out call was agreed and built, and both
would now land on its beat. They are withdrawn in section 6, and the question of a personal sound is put to the
owner as Q18 with my recommendation, none. What makes the moment yours is the callout and the vibration: the
90 ms medium pulse the owner agreed in Q8, played once per credited batch, never once per body (his rule that a
multi-hit is not one sound per pop holds for the hand as well as the ear), started with the slam so its peak is
within about 30 ms of the picture (the vault's feedback-timing note, line 40). It plays whether or not the callout
can show, since it answers the credit and not the sign, and not at all with Vibration switched off.

**How it fits the rest.** *The sign slots:* it is a passing sign and the first in the order, ahead of a
last-player call, because it is the only passing sign that cannot wait. The call your own knockout caused ("5
LEFT", when you took the sixth off) therefore shows after it, two seconds late for you alone, if it is still true
then; the row has shown the count all along. A state sign above it (PAUSED, ENDS IN) is untouched. On a one-slot
phone it has the slot for its two seconds like any passing sign. *The feed:* above. *The row:* above. *The winner
call:* it never shares the screen with one. *The OUT card:* the two are never up together, since the callout is
for a fighter still standing. *Coins and the payout:* above; the callout leaves the round's money entirely to the
round's end. *The spectate area later:* a watcher has no callout, so there is nothing to fit.

**What it needs from the server.** Only what Q2 approved: the attacker's seat and the batch number on RingOut, and
the Fighters folder for the victim's picture. Nothing more. The `NoteHit` guard above is a fix this piece made
visible, not something it needs in order to work.

**Preserve.** Lettering only on the world, with its stroke. Every name as the game builds it, no BOT mark. One callout per
batch. Nothing gold that is not money. Nothing over your fighter, and nothing below its head.

**Unsure.** Whether all of one batch's RingOut events reach a client in the same frame; the rule that a later
credit turns the callout into its count form makes the answer not matter, but a callout that names one fighter
for a frame and then becomes "KO x2" would show it. Whether "KO NAME" reads as "you did this" without the word
YOU; the feed's own sentence "YOU KO NAME" is the alternative and is four characters longer (question Q20).
Whether two seconds is long enough to enjoy and short enough not to delay a call: set in play. Whether 30 % of
the width is the right cap; the proof fixes only that it fits.

**Acceptance.** Punch a bot off the edge with ten standing: when it vanishes, with the ring-out call, its crossed
portrait and "KO its_Rook" slam in under the row, white with a dark stroke, readable over the snow map's sky; a
phone or gamepad pulses once; your tab reads one more; the feed on your screen does not also say "YOU KO
its_Rook", and on a second client's screen it does. Two seconds later the callout is gone. Send two bots off with one
hit: one callout, two crossed portraits and "KO x2", one pulse, and both names in your feed. Knock out the sixth
fighter: your callout shows first and "5 LEFT" after it. Knock out the last opponent: no callout, "YOU WIN!", and
the line in the feed. Hit a bot that then climbs back and walks off the far edge by itself five seconds later: no
callout, and the feed says it fell. Nowhere in any of these is there a coin or anything gold; at the round's end
the pay notice lists the ring-outs once.

## 6. Sound, beat by beat, and haptics

**Based on:** the owner's sound rules in memory (one whole, dry, soft sound per event, never stacked layers; few and
different, with silence between; fit the moment first and agree a beat-by-beat plan before any sound is made; which
sources work: built from the Sonniss library first, downloads second, Roblox's library and ElevenLabs last; picks
made on seven-step ladders, not adjectives); `design/sound_moments.md` (round sounds play nowhere today; the owner
on the countdown: "its your call but generally yes for all", so it gets a voice AND sounds); `design/ui-sounds-
plan.md` (still waiting on the owner; his words there: "too retro sounding" and "a similar feel to like brawlhalla or
other fighting games with like a simple style"); `Config/VoiceLines.luau`; and the mix rules in `research.md`. No
sound is made by this plan. This section is the beat sheet the sound round will start from, and the sound round has
its own ladders and review.

The 3-2-1 ticks and TUSSLE!'s hit are heard only by those who see them: fighters (section 5.8). For now the count
is sound only, with no recorded voice. That is a session's reading of 2026-12-11 and not a pick of the owner's;
question 1 of `design/ui-sounds-plan.md` (a voice, sounds only, or a sound with a voice on "go") stays open, and so
do Q5 and Q9 below.

The rule over all of it: **at most one area-1 sound starts on any beat, a voice line replaces the cue it would
share a beat with, and two voice lines never overlap.** The roles that were tried and rejected before (cd_3, cd_2,
cd_1, round_go, ring_out, last_5 to last_2 in the sound bank) are not played; each sound below is a new role.

| Moment | When exactly | Sound | Notes |
|---|---|---|---|
| NEXT ROUND clock | every second | none | The lobby stays quiet. |
| 3, 2, 1 | the frame each number starts to appear | one short, soft, dry tick, the same for all three, low (mostly under 2 kHz), about 0.15 s | A beat marker, not a beep: "too retro" rules out a tone. Reference feel: Smash's count is a spoken number over near-silence. |
| TUSSLE! | the frame the first letter lands | one whole hit about 0.5 s long: a padded bell or ring-bell strike with a short body, the single biggest area-1 sound | It lands with the release of the hold, so it doubles as "you can move". |
| A knockout (a batch is settled) | once per batch, when its lines arrive | the ring-out call, and nothing from area 1 | Already agreed and built outside the HUD: one flat sound for everyone, once per batch, nothing for "left" (`design/sound_ringout_plan.md`, agreed 2026-12-11; `RingOutSoundController.luau`). That plan makes it the HUD's knockout sound, "so the two can never both play" (its lines 52-53). The soft feed tap this row used to hold is withdrawn: it would land on the call's beat. |
| YOUR knockout (the callout, 5.10) | with that batch | no second sound; the ring-out call is its sound | The "brighter, rounder knock" this row used to hold is withdrawn for the same reason (question Q18). One 90 ms vibration per credited batch, never per body. |
| YOU are knocked out (the OUT card, 5.9) | with that batch | no second sound; the ring-out call is its sound | You hear the call like everyone (it is played to "the one who was rung out" too). Silent when you died, reset or left: the call plays nothing for "left". A vibration only if the owner says so (Q19). |
| 5, 4, 3 LEFT, FINAL 2 | the frame the sign lands | the owner's voice line and nothing else | "five-fighters-left" 1.52 s, "four-left" 1.20 s, "three-left" 1.16 s, "final-two" 1.51 s, each inside the sign's 1.8 s. The ring-out call of the same batch comes first; when voice is brought back (Q5) the line starts as the call dies away, and for the fighter whose own callout is up it starts with the sign, two seconds later (5.10). |
| Winner call | 0.8 s into RoundOver, with the call | one rising two-note sting, about 0.8 s, soft attack | On your own "YOU WIN!" the same sting a little brighter; not a second sound. |
| ROUND OVER with no winner | 0.8 s into RoundOver | one soft low settle, about 0.5 s | |
| Area signs, AFK note, PAUSED, ENDS IN | | none | The AFK button already has its own press. |

While any voice line plays, the area-1 sounds group is lowered by 6 dB under it (a SoundGroup with a compressor
side-chained to the voice group) so a line is never fought by a tap. If a new line is due while one is playing (6 to
3 in two quick batches), the playing line finishes and only the newest waiting line plays after it; older ones are
dropped with their signs.

**The voice lines.** The four last-player lines are recorded (their lengths are in `Config/VoiceLines.luau`) but
their asset ids are all empty, and the file's header says the recordings are in a vault folder, "UI Research/voice/
edited/", that does not exist in the vault on this PC. I searched the vault, Downloads, Documents, OneDrive, Dev,
Desktop and Music by folder name and by the four file names and found nothing. Until the files are found and
uploaded, the signs run silent; question Q5. `design/sound_moments.md` also says a counted "three, two, one" and a
last word in the owner's voice need four more recordings. If the owner records them, each number's voice replaces
nothing and the tick stays under it at -6 dB: that is two sounds on one beat, the one place I break my own rule
above, because the owner asked for "a voice AND sounds" there. If he would rather have the voice alone, the tick goes
(question Q9). The last word should match the screen: "TUSSLE", not "fight".

**Haptics (Q8, answered 2026-12-11: "Yes, with a switch").** On phones and gamepads: a 60 ms light pulse when
TUSSLE! lands, a 90 ms medium pulse when you are credited with a knockout, and nothing else from area 1 unless Q19
adds one. The knockout pulse is one per credited batch, started with the callout's slam (section 5.10), and it
plays even when the callout itself cannot show. It needs a Vibration switch in Settings, off by one tap (one new
id in `Core/PlayerSettings`'s KNOWN table, lines 11-16, with its spec), and it uses Roblox's HapticEffect. The
patterns are my invention from the vault's feedback-timing note. Being knocked out has no pulse yet: `research.md`
(line 49) proposed "two quick pulses" for it, the owner's answer named only TUSSLE! and his own knockouts, and so
it is question Q19.

## 7. What changes in other pieces on screen

Area 1 cannot be placed honestly without moving five things that are in its way or that it leaves homeless. All are
small code edits with no Studio needed, and none changes how those pieces look.

1. **The Studio move readout and the feel-mark toast** sit at the top centre (y 8 and y 44), exactly where the row
   goes. They move to one shared slot directly above the developer readouts over the speed bar; the toast shows in
   the readout's place for its short life.
2. **The admin opener** sits at the bottom left, where the chat goes on a computer. By the owner's answer
   (2026-12-11) it moves beside the interim strip: its left edge 8 px to the right of the strip and its bottom level
   with the strip's bottom, on every device. The proof places it there and finds it clear of area 1 on every
   screen; that it also clears the moved chat on the three computer screens I worked out by hand (the proof does
   not compare two things that are both outside area 1).
3. **The Bloodlust readout** hides on a phone while Roblox's chat is open (staff only).
4. **Roblox's chat** is set to the lower left on screens without touch (the owner's pick), and left alone on touch.
   While the admin panel is open the chat is hidden, and it comes back when the panel closes (the owner's answer,
   2026-12-11; staff only).
5. **Roblox's player list** is turned off from the start of Starting to the end of RoundOver and back on in
   Intermission (the owner's answer, 2026-12-11), and set again from the phase whenever the ultimate cutscene or the
   admin panel's hide-HUD switch hands Roblox's UI back (section 2).
6. **The interim Settings panel** gets a "Fighter row" switch for the `roster` key if it does not have one.
7. **`HudPreviewService`** (Studio only) has a hazard: its "clear" command destroys the real HT_RoundState and its
   RingOut remote in a play test. It is fixed to restore what it replaced, and taught to fill a fake Fighters folder,
   so the Studio visit can show every state without 25 real players.

## 8. The layout proof: what it covers, what it found, what it cannot see

`design/hud/area1_check.py` is run with Blender's Python and writes `design/hud/area1_check.txt`. It was written
fresh for this plan.

**What it builds.** For each of six screens (phone 667 by 375; phone 844 by 390 with 59 px notch insets left and
right and 21 px at the bottom; a touch tablet 1024 by 768; computers 1280 by 720 and 1920 by 1080; and the short
window 1190 by 536 in which the owner judged the old row too small), it runs every combination of: Roblox's buttons
at 164, 200 and 260 px; a player and a staff member (all developer readouts on, the ADMIN opener beside the interim
strip); normal and 1.3 times text; on touch screens, chat closed and opened. Roblox's player list is no longer a
choice: it is drawn in every Intermission situation on every screen that is not a phone, and in no other phase.
Inside each it builds the situations the server can publish: Intermission with nothing counting and with every
second from 0:15 to 0:00; Starting for a held fighter at no number, 3, 2 and 1, a held start, and for lobby, AFK,
training and late-joining watchers (who get the row and no number); the TUSSLE! moment, for fighters only, with
and without leavers' lines in the feed, with the row on and off; Fighting at every count from 75 down to 1, for a
fighter, a knocked-out player, a lobby player, an AFK player, a training player and a late joiner, with the row on
and off, with every sign that can be up and every mix that can queue, with no feed, one line, four worst-case lines
and four bot lines; RoundOver in its hold with one and with nobody standing, with a worst-case winner, a bot winner,
TestBot1, a short name, you, and no winner. Because the cards' width now follows the names, every situation with
cards is built three times: with two twenty-W names among them, with the five longest bot names, and with short
names. And the two personal pieces are built wherever they can appear. The OUT card: on a knocked-out player's
screen in Fighting at every count that can be left standing, alone, with the last-player call their own out
caused, with an area sign or the AFK note, under PAUSED and ENDS IN, and in RoundOver through the hold, above
every kind of winner call and with no winner; always with its widest place, "402nd" (the widest of all the places
from 2nd to 999th in the real font). The knockout callout: on a standing fighter's screen in Fighting at every
count from 75 down to 2, in four forms (a twenty-W display name, the widest real bot name, a short name, and the
count form at "KO x74"), alone, with a last-player call queued behind it, under PAUSED and ENDS IN, and in a
RoundOver that has no winner. That is 2,043,828 situations: 411,840 on each touch screen and 269,436 on each
computer screen. (It was 1,596,420 before the two pieces were added, and 1,907,208 before the "list kept" half of
the computer runs went.)

**What it checks.** Every string is built the way the code builds it (bot names from the same dealing rule, with no
BOT mark, on cards, in the feed and on the winner's line; strip words from `HudLogic`; the AFK
and quest sentences as written) and measured with the real font file. Every piece of area 1 is placed by the rules
in section 5 and every other thing on screen by its code. Every plate is measured as a candy slab: its box, plus the
ink outline outside it on all four sides (4.5 px on the stage, 3 px on the phone page), with its words required to
fit the face above the lip. The three numbers and TUSSLE! are measured as leaned images. A fault is: two things
overlapping, a piece off the screen or in a notch, lettering or a picture under its floor, words not fitting their
plate or its face, a name that cannot be fitted or cut, and a big call squeezed under its minimum. (Until the BOT marks were
dropped it also faulted any bot name losing a letter; bots now follow the one name rule like players, so that check
is gone, and the report still prints how the longest real bot names come out.) For the two personal pieces: the OUT card's picture under 24 px,
its place not fitting the slab's face or its contents not fitting the slab, and a callout whose count form or
whose picture form does not fit its room. The report prints which form each worst string took.

**What it found on the way.** An early run of the first draft had 143 kinds of fault. Each one changed a rule in
this plan rather than a number in the script: the feed starts under the top piece, not beside it; signs are limited
to two slots with a queue; TUSSLE! and the winner stand in a band and size themselves to it; the phone's last-five
heads stay in the bar or stay small; cards are never shorter than 51 px so their picture stays over 36; the feed's
edge is settled before a call so a call cannot squeeze it; a note takes two lines when one does not fit; the
opened-chat rule; the staff readout moves.

The rerun of 2026-12-11 found five more, and each again changed a rule. One: with the whole name on a card, 16 of
the 51 bot names were cut on the three smaller wide screens; the cards' width now follows the longest name on them
(section 5.3). Two: with "a bot's name never loses a letter" made a fault, the feed's old rule of half the room to
each name failed in 64 kinds of situation; the line is now fitted as one, shrinks as one, and goes to pictures
before a bot's name is cut (section 5.4). Three: a bot's name on the winner's line was cut on the small phone; the
name now shrinks to its floor before any cut (section 5.7). Four: the slabs' outlines made a state sign with a call
under it reach the fighter by 2 px on the notched phone with the top piece under the bar; such a phone has one sign
slot (section 5.5). Five: a twenty-letter winner's name, shrunk and then cut, reached the interim strip on the
small phone; the centre column now starts to the right of that strip (section 5.1).

The run with the OUT card and the callout in it had no fault on its first pass. No number was bent to get there:
the three places where the new pieces could have collided were settled as rules before the script was touched,
from what the earlier runs had taught. One: a callout as wide as a twenty-letter name would have reached into the
feed, so the callout has a cap (30 % of the width) and the feed's settled edge now stays short of that cap; the
price is real and is stated in section 5.4 (the feed's room on 1280 by 720 fell from 468 to 413 px, on the tablet
from 340 to 323), and the proof shows every line between bots still printing whole. Two: the OUT card is a state
sign, so a big call sizes itself to the band under it exactly as it already did under PAUSED. Three: on a
one-slot phone the card keeps the slot and a passing sign waits, the mirror of the rule the fourth fault above
produced. The slab's lip and outline in the script were checked against the real `Core/CandyLook.luau` (5 and 3
units) and needed no change. The run saved with this plan ends with 0 faults. Its last two lines are "TOTAL:
2043828 situations, 0 with faults" and "RESULT: 0 faults".

**What it cannot see, plainly.**

- **Lilita One as Roblox draws it.** The proof measures the real font file, but the game will draw it from a
  Blender-rendered letter sheet and four leaned images; the sheet's spacing table must copy the file's advances,
  which the build checks, and the leaned images' real widths replace the proof's "upright plus the lean" estimate
  once they are rendered.
- **The slab as `Ui/Candy` draws it.** The outline and lip in the script (3 and 5 units at 1280 by 720) were
  checked on 2026-12-11 against the real module and are the same (`Core/CandyLook.luau:44` and `:47`), so no plate
  size changed. What is still unseen is Roblox's own drawing of them: whether a 3-unit UIStroke in Border mode sits
  wholly outside the frame at every scale, which the Studio visit measures.
- **Six assumed numbers**, each marked ASSUMED in the script: Roblox's bar at 58 px; the width of Roblox's buttons;
  the box of the moved chat on a computer and of the opened chat on touch; the size of Roblox's player list (and
  that it is open on tablets as well as computers, never on a phone); the top
  of your own fighter at 46 % of the height; and the top of the later areas' room at 62 %. Step 10 measures the
  first five from screenshots and the script is rerun.
- **How anything looks.** Contrast against each map's sky, whether a 36 px head is recognisable, whether an area 1
  slab reads as one family with the menus and yet not as a button, whether a cut name looks acceptable: none of
  that is in a box.
- **Motion and time.** It checks resting places. It cannot see a slide crossing another piece mid-move, a queue
  running late, or the map fade's exact window. For the new pieces that means: it places a callout and an OUT card
  at rest, and cannot see the rules of time (the half-second lateness rule, the change to the count form, the line
  handed back to the feed, the card's third-of-a-second wait for its place); those go into the pure modules of
  step 5 with specs.
- **Whether a place is right.** It measures the widest place; the place rule itself is a server rule with its own
  spec (step 4).
- **Things between sizes.** It runs six screens, not every size. A window between two of them can still surprise;
  the pure layout module (step 5) gets a spec that sweeps widths and heights in steps.
- **The interim panels.** They open over a full-screen dim, above area 1, so they are not drawn.
- **Consoles and gamepads.** No console screen is in the list; the known console bug with top-bar safe insets in
  `research.md` is untested.
- **Characters outside the keyboard set** in names: their widths in the fallback face are not measured.

## 9. Build steps

Each step is marked. All the no-Studio steps come first; Studio is one short visit at the end.

1. **No Studio. DONE 2026-12-11.** Lilita One downloaded on the owner's word into `design/hud/fonts/`; the proof
   points at it and still ends with 0 faults.
2. **No Studio. Blender (text objects, one render).** The comparison picture: six strings in Lilita One, Fredoka One,
   Rubik Black and Kanit Black, all upright, at three sizes. Pick the fallback face from the picture.
3. **No Studio. Blender (text objects for the lettering; mesh and material work for the rest; renders with a clear
   background).** Eight pictures. Five of lettering: the ONE upright letter sheet with its ink stroke, and its
   spacing table; the three leaned numbers 3, 2 and 1, each its own image with its thin outline; and one small sheet
   of TUSSLE!'s six leaned letters. Three others: the crown, the grey bot silhouette and the red cross. The plates
   need no picture any more (they are candy slabs made of Roblox's own objects), so the 9-slice body, the slanted
   end caps, the slanted card mask and the print tile of the earlier draft are dropped. Each picture is checked at
   its smallest drawn size before it is kept.
4. **No Studio.** The server addition (section 4): the Fighters folder, RingOut's three added arguments, WinnerSeat,
   credit captured at the hit; each seat's Place from the new pure rule `Round.place` (section 5.9), stamped in a
   second pass of `settleOuts`; and the `NoteHit` guard (section 5.10), after checking the twelve call sites. Pure parts in `src/shared/Core` with specs; the four project checks pass and the test
   count does not go down.
5. **No Studio.** The pure rules of area 1 as Core modules with specs: the layout rules exactly as the proof has
   them (with a spec that sweeps screen sizes), the sign queue, the feed's batching and room, the name rule, the
   countdown's beats and the late rule, the end-of-round timeline; and for the two personal pieces, the ordinal
   ending of a place, when the OUT card shows and for how long, and the callout's rules (who sees it, one per
   batch, the count form, the half-second lateness rule, and which of the callout and the feed carries a line). `HudLogic` and `RosterLogic` are reused and
   extended, not replaced.
6. **No Studio.** The client: one controller and its Ui modules (`SpriteText`, row, feed, signs, calls), with every
   plate drawn by the shared `Ui/Candy` module (`Candy.slab` with `button` false, `Candy.words` until `SpriteText`
   replaces its font; section 5.1). Before it starts, `CandyLook.Jobs` gets the two jobs area 1 needs and the menus
   do not have, purple for the round's facts and teal for the training sign, with a line in its spec; that file is
   the menus' session's, so it is agreed with that session first. No second plate module is written. All cosmetic
   code is isolated so a failure cannot break the round.
7. **No Studio.** The seven changes of section 7.
8. **No Studio.** The sound round, from section 6's beat sheet, with its own ladders for the owner.
9. **Needs the owner's word. BLOCKED on this PC as of 2026-12-11:** there is no Roblox API key here and Studio's
   own upload returned 401, so nothing can be uploaded until the owner restores one of the two. Every step before
   this one can still be done; the pieces that need an uploaded image (the letter sheet, the leaned numbers and
   TUSSLE!, the crown, the silhouette, the cross) show a stand-in in a play test until then (`Candy.words` in
   Fredoka One for the lettering). When uploads work: upload the eight images (they leave the PC; his answer of
   2026-12-11 said yes to uploading the finished lettering images, and the other three are asked with them). Sounds
   and voice lines are uploaded without asking, as agreed for this project, once the recordings are found; they
   wait on the same block.
10. **Studio, one visit, through the window helper.** First, plain screenshots of the game with no area 1 at each of
    the six screens in the device emulator, a ruler over each: Roblox's bar and buttons, the chat box, the player
    list, your fighter's head. The numbers go into the proof and it is rerun before anything else. Then every state
    through `HudPreviewService`, a screenshot of each beside the mock. Then a real round with bots: a film at real
    speed from the game's camera of the round start and of a round's end, with a per-frame log of the hold release
    and the first letter (the capture tool records about 11 frames a second, too slow to trust for that). Then
    Reduced Motion, larger text, the phone with chat opened, and the frame cost with 25 bots. Save and close.
11. **No Studio.** Fix what the visit found, rerun the proof and the checks, run the quick checks on each piece (no piece reviewer: dropped by the owner 2026-12-11),
    and show the owner one complete example first, the round start (row, numbers, TUSSLE!, with sound), since this
    is a new kind of thing; then the rest without stopping.

## 10. Judging the whole

Beyond each piece's own check: play one full round on a computer and one in the phone emulator and take a screenshot
every second. In no screenshot do two pieces of UI touch. In no screenshot during Fighting is anything from area 1
below your fighter's head or over the middle of the screen. In every screenshot you can answer, from area 1 alone:
how many are left, which one is me, who is ahead, and what just happened. And the saved proof still ends in 0 faults
with the measured numbers in place of the assumed ones.

## 11. What is research and what is my invention

**From the mock and the owner's words (not mine):** the layout, sizes and motion; one strip with no round number,
hidden in Starting; heads above five and cards at five; the knockout count from 0; the white edge for you; the
yellow crown; the out sequence; the stretch into cards; the feed's form and verb colours; pictures on phones; the
sign sizes, sentences and lives; white frameless numbers with one thin ink outline; the ROUND OVER strip; chat moved
and the row centred. From his answers of 2026-12-11: candy slabs and Lilita One with an ink stroke for the look, and
the colour jobs (gold, green, red); upright lettering with only 3-2-1 and TUSSLE! as leaned images; Roblox's player
list off during a round; the count plate on a phone until ten are left; the winning bot named with its portrait;
the admin opener beside the interim strip and chat hidden under the admin panel; the count for fighters only. From
`design/bots/plan.md`: every bot name printed as built (no BOT mark since the owner's word of 2026-12-11).

**From measurement of other games (research):** the one-second beat with each number at rest most of it; a go word
bigger than the numbers that hides nothing; feed lives of 5 to 7 s and a short cap; fixed, findable slots for
fighters; an end call of one or two words for a few seconds; a deciding knockout acknowledged within half a second;
reading speed for how long a sentence stays.

**My inventions, one line each:**

1. Real Lilita One as ONE upright Blender-rendered letter sheet drawn by a small module, with a Roblox face only for
   names with characters the sheet lacks; the three numbers and TUSSLE!'s letters as images of their own.
2. Slabs that stand straight, the lean kept only in the leaned images (Q14, agreed 2026-12-11: "Straight plates").
3. The two scale rules with floors (0.8 on wide screens, 0.9 on phones) and the 36 px head floor.
4. A row that drops under the bar when it does not fit beside Roblox's buttons, and a "+N" tab past what fits.
5. Your own head always first in the row.
6. On a phone: bigger heads with tabs instead of cards for the last five.
7. Cards whose width follows the longest name on them, set once when they form.
8. A bot's portrait made once when its seat appears, stored, and copied wherever it is shown; a grey silhouette for
   TestBot1, for a head shot that has not loaded and for a bot whose body is not there.
9. The feed starting under the top piece, its room rule, the line fitted as one, one arrival per batch, the picture
   form as the fallback on wide screens, and the feed emptied when Intermission starts.
10. Two sign slots with a queue; passing signs waiting during a big call; dropping a call that is out of date.
11. The PAUSED and ENDS IN signs.
12. A note on two lines where one does not fit.
13. The number at 26 % of the height standing over your own fighter.
14. TUSSLE! started by the hold release or the phase, whichever is first, and sized into the band above your
    fighter.
15. The winner call for a player ("NAME WINS!" with a picture, "YOU WIN!" for the winner) and its timeline.
16. The opened-chat rule on touch screens.
17. The colour readings where the sources leave a gap: purple for every fact about the round, the last-player call
    and LAST ONE included; the crown counted as a prize; green for TUSSLE!'s shadow; ARENA CLOSING left unsettled.
18. The Fighters folder's exact shape (the need is from `research.md`; the attribute list and the body pointer are
    mine).
19. The sound beat sheet and the haptics proposal.
20. Moving the staff readouts out of area 1's way.
21. The drifting band on the slabs, and slabs that do not answer the pointer.
22. Larger text never costing a name a letter, and bots' names following the same rule as players' (no BOT mark).
23. Setting the player list again from the phase after a cutscene or the admin hide-HUD switch.
24. The reading that watchers still see the row during Starting (Q12).
25. The place rule: one more than the fighters left standing after your batch, shared by everyone in the batch,
    never better than 2nd on a card, leavers counted, worked out by the server and published as Place.
26. The OUT card's contents and look: a slate slab with your own greyed, crossed, white-edged head, "OUT", a drawn
    dot and the place 1.25 times the word; no gold on any place; the place alone, never "of N".
27. The OUT card in the state slot for three seconds, ahead of PAUSED and ENDS IN, above a winner call, and
    keeping the one slot on a small phone.
28. The knockout callout's form: no plate, the victim's crossed picture, "KO" and the name, 30 px letters on the
    stage, capped at 30 % of the width, fitted by the feed's line rule.
29. The callout first in the passing slot, never waiting, never with a big call, and only for a fighter still
    standing; "YOU WIN!" standing in for the deciding knockout.
30. One callout per batch, the count form ("KO x2") for several and for a streak, with the names left to the feed.
31. A name on your screen once: your own knockout's line held back from your feed while the callout names it, and
    handed to the feed whenever the callout cannot.
32. No coins on the callout, and no sound of its own for either piece: the agreed ring-out call is their sound,
    and the feed tap and the "brighter knock" of the earlier beat sheet are withdrawn.
33. The feed's settled edge kept short of the callout's cap.
34. Two more jobs asked of `CandyLook.Jobs` (purple, teal), and area 1's slabs under one UIScale of their own.

## 12. Questions for the owner

Settled things are not asked again (bot portraits, the white edge, the feed's colours, the chat move, pictures in
the phone feed).

- **Q1. Lettering. ANSWERED 2026-12-11: "Download Lilita One"**, and, the same day ("go with all your
  recommendations"): yes to downloading it, measuring it, making the countdown images in Blender and uploading the
  finished images; **upright text on leaned plates; only 3-2-1 and TUSSLE! are leaned images made in Blender.** Done:
  the font is at `design/hud/fonts/LilitaOne-Regular.ttf`. In the plan: one upright letter sheet, three numbers and
  TUSSLE!'s letters (section 3).
- **Q2. Server addition. ANSWERED 2026-12-11: "Yes, add it".** The server publishes the Fighters folder (seat, name, user id, bot look, knockouts,
  out, and a pointer to the body) and the extra RingOut arguments, as section 4 describes. (Without it the row could not count knockouts for a
  late joiner or tell two same-named players apart.)
- **Q3. Player list. ANSWERED 2026-12-11 ("go with all your recommendations"): Roblox's player list is turned OFF
  from Starting to RoundOver and back on in the lobby.** The feed stays on the right; the "kept" branch is now only
  a note in section 2.
- **Q4. Winner call. ANSWERED 2026-12-11: a bots-only ending names the winning bot with its portrait, and "Add
  winner call" for players.** "NAME WINS!" with the winner's picture for 3 s, and "YOU WIN!" on the winner's own
  screen, as section 5.7 describes.
- **Q5. Voice lines. ANSWERED 2026-12-11: "Skip voice for now".** Area 1 is built with no voice: the last-player
  calls and the count are sound only, and the voice slots stay empty until the owner brings voice back. (Original
  question:) Where are the four recorded lines? They are not in the vault or anywhere I searched on this
  PC. And do you want to record "three", "two", "one" and "tussle" for the count? (Still open. For now the count is
  sound only; that was a session's reading on 2026-12-11, not your pick, and question 1 of
  `design/ui-sounds-plan.md` stays open with it.)
- **Q6. Red. SETTLED 2026-12-11, twice.** First by "the mock's colours for area 1" (so my purple for LAST ONE was
  withdrawn), then by the later "Yes, all four" in `design/ui-style-plan.md`: red = close or no. So the only red in
  area 1 is the out cross, and LAST ONE, FINAL TWO and FINAL 2 are purple with the other round facts (section 5.1).
- **Q7. Phones with more than ten fighters. ANSWERED 2026-12-11 ("go with all your recommendations"): a count plate
  until ten are left, then heads.**
- **Q8. Haptics. ANSWERED 2026-12-11: "Yes, with a switch".** A short vibration on TUSSLE! and on your own
  knockouts, with a Vibration switch in Settings (section 6).
- **Q9. Count sound.** Once the numbers are recorded: voice with a soft tick under it, or the voice alone? (Set
  aside with Q5 on 2026-12-11, "Skip voice for now".)
- **Q10. Numbers for watchers. ANSWERED 2026-12-11 (the owner's word, relayed by another session): during 3-2-1 and
  TUSSLE!, "Fighters only"; lobby players keep their lobby screen.** In the plan: sections 5.6 and 5.8.
- **Q11. The OUT card and the knockout callout. ANSWERED 2026-12-11: "Design them here".** Both are designed in
  this plan: the card you get when you are knocked out, with your place (section 5.9), and the personal callout
  when you knock someone out (section 5.10). Both are in the proof. Their open points are Q16 to Q20 below.

Also answered on 2026-12-11 ("go with all your recommendations") and written into the plan: **area 1 uses the
mock's colours, and the interim controls come over when their area is done** (since narrowed by the later colour
jobs, section 5.1); **the ADMIN opener moves beside the interim strip and chat hides while the admin panel is
open** (section 7). And from `design/ui-style-plan.md`, **"Yes, all four"**: the fight HUD keeps its poster layout
and takes the menus' slabs, outlines and Lilita strokes; gold = money and prizes, green = on and go.

New questions from this fix:

- **Q12. Watchers during Starting. ANSWERED 2026-12-11: "Row fills for them".** Watchers see the fighters' row fill
  during Starting, with no numbers and no TUSSLE! (sections 5.6 and 5.8).
- **Q13. Two or more bots left and no player. ANSWERED 2026-12-11: "Let the bots fight on".** The round goes on
  until one bot is left, which wins with its name and portrait (section 5.7).
- **Q14. The lean. ANSWERED 2026-12-11: "Straight plates".** Plates and cards are the shared candy slabs, standing
  straight; only 3-2-1 and TUSSLE! lean, as images.
- **Q15. Two colours the new jobs touch. ANSWERED 2026-12-11: "Green shadow" and "Keep crown gold".** TUSSLE! is
  white with a green block shadow (green = go); the leader's crown stays gold, counted as a prize.

New questions from the OUT card and the callout (Q11):

- **Q16. The OUT card's colour. ANSWERED 2026-12-11: "Agree with all" (my recommendation taken).** A quiet slate card whose only red is the cross over your own picture, or a whole
  red card? My recommendation: slate. Red keeps one meaning and one place (the cross), and you have called a red
  look "overdoing it" once before.
- **Q17. Ties for a place. ANSWERED 2026-12-11: "Agree with all" (my recommendation taken).** Fighters who go out in the same half-second batch share the better place (three off
  together with four left standing are all 5th), and when the last ones go out together they are all 2nd and
  nobody is 1st, as the game already says nobody wins. The other way is to split a batch by the exact instant
  each crossed the line. My recommendation: share. The server does not settle a batch in the order it happened,
  so a split would sometimes be decided by chance.
- **Q18. A sound of your own for a knockout, or for being knocked out. ANSWERED 2026-12-11: "Agree with all" (my recommendation taken).** The agreed ring-out call already plays on
  both moments, for everyone. Add nothing (so the feed tap and the "brighter knock" of my earlier beat sheet go),
  or add a second, personal sound on top of the call? My recommendation: nothing. One event, one sound; your own
  knockout is marked by the callout and the vibration.
- **Q19. A vibration when YOU are knocked out. ANSWERED 2026-12-11: "Agree with all" (my recommendation taken).** Your answer to Q8 covered TUSSLE! and your own knockouts. Add one
  for being knocked out, under the same Vibration switch? My recommendation: yes, one longer, softer pulse (about
  150 ms), different in the hand from the sharp one for a knockout of your own.
- **Q20. The callout's words, and your feed. ANSWERED 2026-12-11: "Agree with all" (my recommendation taken).** "KO its_Rook" beside the crossed picture, or the feed's whole
  sentence "YOU KO its_Rook"? (Examples updated 2026-12-11: bots now carry no BOT mark.) And while the callout names a fighter, that line is left out of your own feed so
  it is not on your screen twice; everyone else still gets it. My recommendation: the short "KO <name>", and
  yes, leave the line out of your feed.

## 13. What I could not check, and what I found wrong in the sources

**Could not check:** how
anything looks, moves or sounds in play (no Studio was opened for this plan); the place's own settings (streaming,
which chat system is on, the server's player limit, StarterGui); the real sizes of Roblox's bar, buttons, chat and
player list, and whether the list is open by default on a tablet (the proof assumes it is on everything but a
phone); whether the place streams bodies (it decides how often a bot's portrait has to wait, section 5.3); how
`Ui/Candy`'s slab looks and measures in Studio (its API was read on 2026-12-11, section 5.1; it has not been seen
drawn); whether Roblox still caps text size
near 100 px and how sharp large text is (the letter sheet avoids the question);
what the larger-text setting really adds; whether UIStroke draws behind or over the fill; the cost of 25
ViewportFrames on a phone; the order in which attributes and the RingOut event reach a client; whether
`GetCore("ChatActive")` and the chat window's reported size behave as documented on touch; consoles; and, from the
study of other games, Smash's two-player row, every reference's sounds, and how their counters animate. For the
OUT card and the callout: whether a seat's Place and Out reach a client in the same frame, and whether one batch's
RingOut events do; whether each of the twelve places that call `NoteHit` asks `AllowsFight` first (section
5.10); whether a UIStroke's thickness follows a UIScale above it; whether the screen is covered for a moment when
a knocked-out player is moved to the lobby; what HapticEffect really feels like on a phone (Studio cannot feel
it); and whether anything can be uploaded at all (no Roblox API key on this PC and Studio's upload returned 401
on 2026-12-11, section 9 step 9).

**Wrong or stale in the sources:**

- The older area 1 plan (commit 0181088) says of a bots-only ending that naming the bot "is what the server
  reports". That is true only when one bot is left; with two or more the server reports no winner (section 5.7).
- `design/ui-style-plan.md` asks for Lilita One with a UIStroke. Lilita One is not a Roblox font (section 3), so the
  menus need the letter sheet too, or their own answer; worth telling the session building `Ui/Candy`.
- "Roblox has italic faces only for Nunito and Montserrat" (`HANDOFF.md` around line 6314, repeated in the
  inventory): twelve built-in families and two Creator Store families have them.
- The mock's captions disagree with the mock's own code in places: cards "at 8", a head that "pops in once" (it
  stretches), a "round head shot" (they are rounded squares), signs "under a fifth of a second", and three notes that
  describe pieces that no longer exist ("fists in the arena", "Fighter row ... works", "its colour is your pick").
- The Settings Guide's MaxPlayers of 30 and "TestBot1 is never in a live server" are stale: the cap is 25 and
  TestBot1 exists live whenever one player is alone.
- `Config/VoiceLines.luau`'s header points to a vault folder that is not in this vault.
- `AGENTS.md` says every remote is declared in `Net.luau`; RingOut is not. It also still gives the Blender 5.2
  Python path in one place; 5.3 is the one that runs.
- The inventory's "worst case 51 or 75" is right for those standing at once, but Total has no ceiling, so counts
  need three digits.
- Several findings in `research.md` describe the contents of the failed plan; I used its measurements and its
  readings of the code and docs, not its judgements of that plan.
- This plan's own section 5.1 said that "every credited knockout pays coins" at `RoundService.luau:343-345`. Those
  lines only add one to a tally; the coins are paid once, at the round's end (`RewardService.luau:59-64` and
  68-92). The crown's reasoning stands (the tally is what is paid), but nothing is paid at the knockout, which is
  why the callout shows no coins (section 5.10).
- This plan's own section 6 planned a feed tap and a "brighter knock" for a knockout. The ring-out call, agreed and
  built the same day, makes both a second sound on one beat; they are withdrawn there.
- `research.md` does not contain the words "OUT, 7th" that the old Q11 quoted; its nearest findings are a personal
  "you placed 3rd" line (211), Arsenal's "You placed: 1st!" (209) and RIVALS's "Eliminated <victim>" (182).

**External study files** (frames and measurements from the Smash, Fall Guys and Fortnite videos) are in
`C:\Users\spicy\AppData\Local\Temp\claude\s\783456169054\scratchpad\hud`; that folder is temporary.

No Studio window was opened for this plan.
