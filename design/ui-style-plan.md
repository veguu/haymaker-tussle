# Game UI restyle: the chunky simulator look (plan, agreed 2026-12-11)

AGREED 2026-12-11, the owner: "Yes, all four" to the recommendations in section 9. So: (1) the menus go full
simulator, and the fight HUD keeps its poster layout but takes the same outlines, slabs and Lilita strokes; (2) gold =
money and prizes, green = on and go; (3) the kit cards get a Blender-rendered portrait of each kit's fighter in its
stance (this replaces "cards show name and state only"); (4) the glossy gold coin comes back.

Written 2026-12-11 from the owner's words: "pls make the guis more stylish and good looking, you can just find
references from popular roblox games particularly like simulators or like those pet things". Nothing here is
built. Questions for the owner are in section 9.

## 1. What is on screen today, and why it reads as plain

The only menus a player meets today are the interim controls (`src/client/Ui/InterimHud.luau` and
`src/client/Controllers/InterimHudController.luau`): a strip of square buttons along the top, a kit panel of name
cards, a settings panel with three switches, a coin count, and the speed bar at 92 % of the screen height. The
admin panel (`AdminController.luau`) is for staff only and is left out of this plan. The fight HUD for the round
(HUD area 1: top strip, fighters' row, feed, countdown) is being planned in another session in the fight-poster
look of the mock (`design/style/hud_page/hud.src.html`).

The interim controls were built to stand in ("u dont need to put too much effort", 2026-12-06), and they look it.
Every panel and button is one flat dark face (ink.900 / ink.800) with a thin 2-unit grey-blue line round it. Nothing
has depth: no lighter top, no darker lip under a button, no shadow, so nothing says "press me" except its outline.
The text is thin ivory on dark with no outline, and the only colours are ivory, a yellow "on" and a red "no". There are no pictures:
the coin is an ivory ring and the kits button is a mark of four ivory cards, because the gold coin and the kit
colours were dropped on the owner's word. Nothing moves except a lighter face under the pointer. The result reads
like a developer tool. You can tell by putting a screenshot of it beside any top simulator: theirs are loud, round,
thick-edged and glossy, ours is a dark settings screen.

## 2. References, and what each is for

All of these are top Roblox simulators and pet games. I am naming them from what I know of them. Before building I will pull
real frames of their menus from gameplay footage with the YouTube helper and put them in `design/ui_style/refs/`,
so the build works from pictures, not from these words. None is copied. Each is a homework example of one idea (the
owner's rule, 2026-12-06). Blox Fruits is never used.

- **Pet Simulator 99 / Pets Go (BIG Games).** The left-edge column of square menu buttons, each a glossy picture
  on a coloured rounded slab with a small label under it. Currency pills along the top with a picture and a big
  outlined number. Popups that spring in from small. Red notification dots with a number.
- **Bubble Gum Simulator Infinity.** Candy gradients on every pressable thing: a light face fading down to a
  darker lip, so a button looks like a sweet you could press in. Patterned panel backgrounds (faint diagonal
  stripes), and rotating rays behind a prize.
- **Adopt Me!** Fully rounded shapes everywhere, very thick dark outlines on white display text, and a
  friendly rounded heavy font. It shows how loud colour stays readable: every word sits on its own outline.
- **Grow a Garden.** Proof that the style works with few menus: a handful of big clear buttons, one bright
  action colour per job (green buy, red close).
- **The vault's own kit**, `21 LihFolk UI Design System/LihFolk UI Design System.md` ("Ink and Candy") and
  `LihFolk UI Spec.md`. This is the same family written down as rules: candy slabs on a darker lip that sink when pressed,
  ink outlines on panels and display text, one deep calm panel body, a header slab per menu, faint diagonal bands,
  slow rays behind featured items. `05 UI and UX/UI Style Directions` calls this direction "Chunky simulator". The
  owner's own icon reference, `21 LihFolk UI Design System/Glossy Icon Style - Owner Reference.md`, gives the recipe
  for the pictures: one bold tilted shape, thick navy outline (never thin, never black), a crisp two-tone split
  (no smooth gradient), a white shine streak that fades halfway, a glint at the tip, light from the top left.

What these share, and what this plan takes from them: (1) everything pressable has depth, a lit face on a darker
lip; (2) everything has a thick dark outline, the words included; (3) every corner is round; (4) colour means a
job (green go, red close or no, blue menu, gold money); (5) pictures, not words, on the menu buttons; (6) things
move: they pop in, grow under the pointer and sink when pressed.

## 3. The look, part by part

**Changed while building (2026-12-11, my call from the reference frames in `design/ui_style/refs/ps99_sheet.jpg`):**
Pet Simulator 99's panels are a LIGHT tray (near white) with a coloured header band, dark reading text and white
outlined words on the slabs, not a dark body. The build follows the picture: the body is #F6F8FC with faint bands,
reading text #2A3150. The rest of this paragraph describes the dark tray first proposed.

**Panels.** A panel body stays one deep calm colour, so text on it reads the same everywhere. I propose the game's
own ink.900 (#1E2233) rather than the kit's violet, so it stays part of Haymaker's palette. What changes is the
edge and the top. The edge becomes a thick ink outline (line.500 #151826, 4 units at 1280 x 720) with 18-unit
corners. Inside the outline a 2-unit lighter rim (ink.500 at 60 %) catches the light along the top edge only, so the
panel looks like a raised tray. Across the body runs one faint diagonal band pattern (a UIGradient on a child frame,
the panel's colour 4 % lighter in stripes about 40 units wide at 30 degrees). It is texture you notice only when you
look for it. Each panel gets a header slab: a candy slab in the panel's job colour, inset 8 units inside the top of the panel. The
title sits on it in Lilita One, white with a thick ink outline. The kit panel's header is blue (teal.700 to teal.400), settings is
slate (ink.500 to stone.500). Neither is a kit colour.

**Candy slabs (every button).** A slab is two frames: a lip (the darker shade of its colour, the full height) and
a face on top of it, 5 units shorter, so 5 units of lip show under it. The face carries a vertical UIGradient from
the lit colour at the top to the base colour at the bottom. A thin white shine runs along the top of the face (a
2-unit frame at 35 % that fades out at both ends). Round it all goes a 3-unit ink outline. Under the pointer the slab
grows to 1.06 and its face lightens one step. Pressed, the face sinks 4 units into the lip for 0.08 s and comes back on the
pop curve. Disabled or locked: the face goes stone and flat (no gradient, no shine), the lip stays, the text
turns stone. The rule a player learns once: if it has a lip, you can press it.

**Job colours** (all already in `Shared/Tokens`): green go.400 #2EC27E = the one action that does the thing (BUY,
WEAR); red stop.400 #F0525A = close, cancel, the server said no; blue teal.400 / teal.700 = opening a menu, and the
strip buttons; gold gold.400 #FFD23F = money and prizes only (the coin, a price); slate = everything else. One green
button per screen at most. This changes the interim rule that yellow alone means "on": a switch that is on
becomes a green slab with ON, and gold only means money. That is my proposal, not yet the owner's (question 2).

**Words.** Display words (titles, buttons, numbers) in Lilita One, already agreed for the HUD and downloaded
(`design/hud/fonts/`), white with an ink UIStroke. The stroke is the hard part: too thick and Lilita's counters (the
holes in a, e, o) fill in. The field note `56 Field Notes/UIStroke on Text - Glyph Counters and the Stroke Ratio.md`
gives the ratio. I start at a stroke of 1/9 of the text size (about 3 units on 26-unit titles, 2 on 17-unit names) and check
the counters in a capture at the phone size. Body text (hints, descriptions) stays Builder Sans Bold, ivory, no
stroke, on the dark body.

**Pictures.** The strip buttons, the coin, and the small marks (lock, tick, gear, kits) become glossy icons in the
owner's reference style: navy outline, two-tone split, fading shine, top-left light. They are made in **Blender**
(the Blender MCP tools): each icon is a bevelled low mesh with a toon two-tone material, a shine strip and an ink
outline from a Solidify inverted-hull, rendered orthographic with Eevee at 256 x 256 on transparent, then uploaded. No
icon is drawn by a script. The slabs, outlines, gradients and patterns are not pictures: they are native UI objects
(UICorner, UIStroke, UIGradient), which scale cleanly and need no upload, as the vault kit does it.

**Rays.** Behind the one featured thing on a panel (the kit you are about to buy, a prize) sit slow rotating rays: one
Blender-rendered ray image (12 soft white rays on transparent), turning once every 12 s at 25 %.

**Motion** (on the existing `HudMotion` and the Tokens easing). A panel opens from 0.85 scale to 1 on the pop
curve in 0.25 s while the dim fades in, and closes to 0.9 with a fade in 0.15 s. Slabs grow under the pointer in
0.12 s and sink on press as above. A coin number that changes ticks up over 0.4 s and the coin pill bumps to 1.1.
Everything here is switched off under Reduced Motion: things just appear.

**Sound.** One whole, soft sound per event (the standing sound rule): a hover tick, a press click, a panel open,
a panel close, a buy. The candidates are already in the folder (`design/style/hud_page/sfx/kenney/`, uiaudio_click,
rollover, interface_confirmation). Picking them is its own small round after the look is agreed.

## 4. Each piece of the interim controls in the new look

**Top strip.** It stays where it is. Each button becomes a 56-unit square blue candy slab with its glossy icon
filling about 70 %, and its name under it in small outlined Lilita (KITS, SETTINGS, AFK). An open panel's button
gets a white 3-unit outline. AFK on turns its slab gold with a pulsing ring (the one place gold means "on", since
AFK has no money meaning. Question 2 decides).

**Coins.** A currency pill at the top: a dark rounded pill with a thick outline, the glossy gold coin overlapping
its left end, and the number in big outlined Lilita. When the number changes it ticks up and the pill bumps.

**Kit panel.** A grid of kit cards, four across as now. Each card is a tall slab: a framed portrait area on top, the name in
outlined Lilita, and under it one state slab. A price shows as a gold coin and a number on a green slab (BUY). Owned
shows WEAR on blue. Worn shows WORN on a gold-edged plate with a tick. Locked during a round shows a stone face with a
lock. A picked card lifts 6 units and gains the white outline. The described kit has rays behind its portrait. The
portraits are the open question (question 3): today's cards carry no picture by the owner's earlier word ("cards show
name and state only", said of the interim panel).

**Settings panel.** One row per switch, the whole row pressable, the label on the left and a pill toggle on the
right (green with ON and the knob right, slate with OFF and the knob left; the knob slides 0.15 s).

**Speed bar.** Kept as it is in place and size (it was placed clear of the character). It gets the same thick
outline and a rounded track so it belongs to the family. Its colours keep their meanings.

**Hints and the "no" note.** Hints sit on a small dark pill with an outline. The server's refusal is a red pill
that shakes once (3 units, 0.25 s).

## 5. What must not change

What the controls do, and the server's word on every buy and wear. No kit colours anywhere (the owner, 2026-12-06,
widened 2026-12-07). The layout rules that cost four rebuilds: every piece placed together at the smallest window
first, one scale for all, an open panel the only open thing, the middle band of the screen clear. The speed bar
stays at 92 %. Nothing new is added to the interim controls (no shop, no codes, no daily rewards). This changes how
they look, not what is in them.

## 6. What it needs from the project

Lilita One uploaded as a font asset (it is downloaded, not yet in Roblox; the HUD session may already be doing this).
About eight icons and one ray image made in Blender and uploaded. A shared module `src/client/Ui/Candy.luau` that
builds a panel, a slab, a pill, a toggle and outlined text from these rules, so every screen calls the same builders
and nothing is hand-styled (the vault kit's main warning). The interim files then call it. If the HUD session
agrees, its plates use the same module.

## 7. Build steps (Studio / no Studio)

1. No Studio. Pull reference frames of the five games' menus into `design/ui_style/refs/` and put one contact sheet
   beside a capture of today's controls.
2. No Studio. Blender: the icons and the ray image. One complete icon first (the coin), shown to the owner beside
   the owner's icon reference, then the rest.
3. No Studio. `Candy.luau` with a spec in `tests/` for the pure parts (sizes per scale, the stroke ratio, the colour
   per job and state). Restyle `InterimHud.luau` on it. Gates: rojo build, `lune run test`, selene, stylua.
4. Studio, one visit. Upload the icons, ray and font. Capture the strip, the kit panel and the settings panel at
   1920 x 1080, 1280 x 720 and a phone (844 x 390), with the game view behind. Close the window.
5. Show the owner the captures. That is the one complete example. The rest follows it without stopping.

## 8. How to judge it

Put a capture of each panel beside the reference sheet at the same size. It passes when (a) every pressable thing
shows a lip and nothing unpressable does, (b) every display word has a visible outline and Lilita's counters are
still open at the phone size, (c) the job colours hold (one green per screen, red only for close or no, gold only
for money), (d) nothing overlaps or leaves the screen at the phone size, and (e) at thumbnail size the screenshot
reads as the same family as the references and not as the dark settings screen of today.

## 9. Questions for the owner

1. **Which GUIs.** Only the menus and controls (my recommendation), or the fight HUD for the round as well? The fight
   HUD was agreed in the mock's fight-poster look and is being planned in another session. My suggestion: the menus
   go full simulator, and the fight HUD keeps its poster layout but takes the same outlines, slabs and Lilita
   strokes, so the game reads as one family.
2. **Gold and "on".** The interim rule was "yellow is the one on colour". The simulator look needs gold for money
   and green for go. I propose: gold = money and prizes, green = on and go. Agree?
3. **Kit portraits.** Simulators show a picture on every card. Add a portrait of each kit's fighter in its stance
   to the kit cards (rendered in Blender from the rig), or keep name and state only as you said for the interim panel?
4. **The coin.** The gold coin picture was dropped because gold meant "on". With question 2 agreed, it comes back
   as a glossy gold coin. Agree?

**Still to do (2026-12-11):** captures of the strip, kit panel and settings at 1920 x 1080, 1280 x 720 and 844 x 390. The art is uploaded (commit 26df46e). Twice a ui-candy Studio window opened but the Studio MCP only listed the owner's game window, so no capture was taken. Owner: 'Retry captures later'.

