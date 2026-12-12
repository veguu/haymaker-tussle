# UI style, round 2: the side buttons, Quests, Shop, Codes, emotes, kit emblems (plan, 2026-12-11)

Written after the owner looked at the round-1 menus in game (captures `design/ui_style/kits_ingame_v3.jpg`,
`settings_ingame_v2.jpg`) beside the reference (`design/ui_style/refs/ps99_panels.jpg`, four Pet Simulator 99
panels). The owner's words: "closer but still looks bad compared to the ref", "the icon buttons (on the side, like
kits settings) are pretty bad too, so small and i think there are too few of them". Picked: buttons for **Quests,
Shop and Codes**; each kit card shows a **kit emblem icon**; and "emotes are a good idea but it should not be an icon,
they should be a part of the shop and can be opened by pressing a key", "T is prob good for emotes if its free".
T is free: the kit skills are on Q and E (AbilityController), nothing binds T (checked in `src/`).

Every piece of art below is made in Blender with the same method as round 1's coin (`design/ui_style/icons/
make_icons.py`: orthographic Eevee, toon two-tone ramp, navy inverted-hull outline, a shine streak and glint),
uploaded as Image assets, and listed in `Ui/Icons`. Nothing is drawn by script.

## 1. What still looks bad next to the reference, and why

Put side by side, our panels lose to Pet Simulator 99 in four places, in order of how much they matter.

**The side buttons.** In the reference the icon *is* the button: a big glossy picture (a gift, a house, a pet paw)
about 64 units on a 720-high screen, with no box behind it, a white word with a thick dark outline under it, and the
buttons sit in a cluster of two columns down the left edge. A red dot with a number sits on a button's corner when
something is waiting (rewards to claim). Ours are 52-unit blue boxes with a 38-unit picture inside, a 16-unit label,
in one thin column of three. They read as small and plain because most of the button is the box, not the picture.

**The panel title.** In the reference the title is the largest thing on the panel (about twice our body text), it
sits across the frame's top edge (half above the rim, half below), and a small picture of the panel's subject sits
just left of it, overlapping the corner (a gift for Rewards, a book for Inventory). Ours sits inside a coloured strip,
so it reads as a header band, not a title.

**The tile art.** Their tiles each show a different, colourful object. Our eight portraits are near-identical white
figures, so only the background colour tells the kits apart. The owner picked emblem icons (section 4).

**The text.** Theirs is bold and large everywhere, including descriptions. Our description and skill names are
16-unit semibold reading text, small on the purple block. Section 3 makes every word on a coloured surface the heavy
outlined display face, and raises the sizes.

## 2. The side button cluster

**The result.** Down the left edge, vertically centred, a cluster of two columns: Kits and Shop on top, Quests and
Codes under them, Settings and AFK at the bottom (AFK only where the round allows it, as now). Each button is a
glossy Blender picture 64 units square with NO box behind it, its word under it (Fredoka One, 15 units, white with
the ink outline, e.g. "KITS"), 12 units between columns and 10 between rows. Under the pointer the picture grows to
1.1 and tilts 6 degrees, springing back on the Back curve (0.15 s); pressed, it dips 3 units. The open panel's
button keeps the grown, tilted look while its panel is open (now: a white outline). Gamepad focus draws a white ring
round the picture.

**The notice dot.** A red circle (CandyLook "no" red, 22 units, ink rim 2) on a button's top-right corner, with a
white count, shows when something is waiting: on Quests, the number of quests finished but not claimed; on Codes,
nothing (there is no "new code" signal). It pops in with the same Back curve.

**The pictures (Blender, new):** a shop stall (a striped awning over a counter with a coin), a quest scroll (rolled
paper with a ribbon and a tick), a codes ticket (a ticket with a star and punched holes). Kits keeps the glove,
Settings the gear, AFK the moon (all three re-rendered 20% bigger in frame, since they will be shown at 64 without a
box). Colours: the stall red and cream, the scroll cream with a green ribbon, the ticket pink. The owner's kit-colour
answer does not touch these.

**On a phone** the cluster stays two columns but each button is 56 and the words are dropped for Settings and AFK
(icons only), so it never covers more than a quarter of the screen height on an 844 x 390 screen.

**Acceptance.** At 1280 x 720 each picture is 64 px; at the reference's size the cluster reads as six chunky
pictures, not six boxes. Nothing overlaps the speed bar, the admin button or the fight HUD's fighter row.

## 3. Panel polish

**Title.** The title moves out of the strip: 40 units at 1280 x 720 (twice the body text), the display face with a
4.5-unit ink outline, its baseline on the frame's top rim so half of it is above the panel, tilted 2 degrees as now. A
44-unit picture of the panel's subject sits at the title's left, overlapping the rim and the corner (the glove for
Kits, the stall for Shop, the scroll for Quests, the ticket for Codes, the gear for Settings). The coloured strip
under the title goes; the panel's colour moves to its side block (Kits: the description block, as now; Shop: the
category tabs; Quests and Codes: their single block), so each panel still shows its colour at a glance.

**Text.** Everything written on a coloured block uses the display face, white with the ink outline: the kit
description at 18 units (was 16 semibold), skill names at 18, settings row names at 20 (was reading text). Only the
foot hint stays as quiet reading text.

**Close.** The red X stays, and grows from 42 to 48 units.

**Acceptance.** Put a capture beside `ps99_panels.jpg`: the title should be the first thing the eye lands on, and no
word on a coloured surface should be thin or small.

## 4. Kit emblems (replaces the portraits on the cards)

Each card shows a glossy emblem, about 96 units, centred in the well of the kit's colour, made in Blender like the
coin. Each emblem is a white-and-pale object with the navy outline, so it reads on its own kit colour; a second
colour may appear where the object needs it (fire is orange-yellow, ice pale blue). What each one is, from the kit's
own blurb in `Config/Abilities`:

- **Boxer** ("Brawler. Fists up close"): a red boxing glove, front three-quarter, lace showing (the strip's glove,
  so the Boxer reads as the basic kit).
- **Tempest** ("Wind. The fastest fists, a whirlwind"): a white whirlwind, three curled gust strokes in a funnel.
- **Bruiser** ("Heavy and hard to stop ... a pound that shakes the floor"): a fist punching down into a cracked
  ground slab, two cracks running out.
- **Inferno** ("Fire. Burning fists, a fireball"): a fireball, a round core with three flame tongues trailing up.
- **Frost** ("Ice. Freeze them where they stand"): an ice crystal, a six-pointed snowflake with faceted arms.
- **Beast** ("Claws"): three curved claw blades side by side, as the Beast kit's claws model.
- **Trickster** ("Slippery. Roll ... three bombs"): a round cartoon bomb with a lit fuse and a spark.
- **Dragon** ("Wings and breath. Beat across the fight and pour fire on it"): a dragon's head in profile, horned,
  with a short burst of fire from its open mouth.

The rays behind the described kit stay. Locked cards show the emblem at 45% fade as the portraits did.

**Acceptance.** With the colours turned grey, each card is still told apart by its emblem alone.

## 5. The Quests panel (the daily quests that already exist)

**What exists.** `QuestService` deals three daily quests (one Easy, one Medium, one Hard, Config/Quests: 25, 50 and
100 Coins), counts them on the server, and is opened today at the lobby's notice board. The remotes are already
there: `QuestClaim` (a quest id to claim, or nil for "send me my board") and `QuestState` (the board, from
`Core/Quests.view`). So the panel needs no server work.

**The result.** A panel in its own colour (green, the colour of claiming), title "QUESTS" with the scroll picture. Three
rows, one per quest, each a block of the panel colour: on the left the tier as a small slab (EASY slate, MEDIUM blue,
HARD purple), then the quest's words ("Land 30 hits") in the display face, under them a progress bar (the speed bar's
style: ink rim, rounded ends, 12/30 written on it), and on the right a button: the Coins it pays with the coin picture
while it is not done (gold, not pressable), CLAIM in green when done (pressable, pops), and a tick when claimed. Under
the rows, quiet text: "New quests in 7 h 12 m" (the board turns over at 00:00 UTC). Claiming plays the round's coin
sound and a short burst of coin pictures flying to the coin count. The notice board in the lobby keeps working.

**Acceptance.** Opening Quests sends one `QuestClaim(nil)`; claiming a finished quest adds its Coins once even on a
double press (QuestService already does this); the red dot on the button counts finished, unclaimed quests.

## 6. The Codes panel (new)

**The result.** A small panel (pink, title "CODES" with the ticket): one wide text box ("Type a code"), a green
REDEEM slab beside it, and one line under it for the answer: "+250 Coins!" in gold, or "That code isn't real",
"You already used that code", "That code has run out" in red. Nothing else.

**The rules (vault `24 Worked Builds/Codes Redemption System End to End`).** The code list lives only on the server
(ServerStorage config, never replicated). Input is uppercased and trimmed, letters and digits only, at most 20
characters, so "welcome " and "WELCOME" are the same code. Each code has a reward (Coins), an optional expiry in UTC,
and is redeemable once per player: the redeemed list is saved in the player's profile next to their Coins, under the
same session lock, and the reward and the "used" mark go in one profile change, so a double press pays once. A player
may try 5 codes a minute. The rules (normalising, expiry, once-only) go in `Core/Codes` with a spec; a `CodesService`
and one remote pair (`CodeRedeem` client to server with the typed string, `CodeResult` back) are declared in `Net`.

**Acceptance.** Every rule above has a spec; a wrong code costs nothing; a used code says so.

## 7. The Shop panel, with emotes on T (new)

**The result.** A wide panel (red and cream like its picture, title "SHOP"), with category tabs down its left side as
the panel colour's side block (as in the reference's Inventory): **Coins** and **Emotes** to start. The right side is a
grid of tiles like the kit cards (the same tile size and badge), each with its own pastel colour as the reference's
Exclusive Shop tiles have (lilac, sky, pink, cream).

**Coins tab.** Coin packs sold for Robux as developer products, each a tile with a coin-pile picture that grows with
the pack (a few coins, a stack, a sack, a chest), its Coins in big gold words, and its Robux price on a green slab.
The purchase follows the vault's receipt rules (`24 Worked Builds/Shop with Game Passes and Developer Products End to
End`): ONE `ProcessReceipt` in the whole game, wrapped in pcall, which grants the Coins and saves the `PurchaseId` in
the profile in the same change, and answers `NotProcessedYet` on any doubt; nothing is granted on
`PromptProductPurchaseFinished`. Nothing random is sold, so the paid-random-items rules (PolicyService, odds) do not
apply.

**Emotes tab.** Emotes bought with Coins (not Robux), each a tile with a small picture of the emote's pose and its
Coin price; owned ones say EQUIP, and up to 8 can be equipped. Pressing **T** (and a button on a gamepad and a phone,
through the Input Action System, which Roblox now recommends over ContextActionService and InputBegan) opens an
emote wheel: 8 slices round the middle of the screen, each with the emote's picture; pointing and releasing (or
clicking, or the stick) plays it. Playing an emote is cancelled by moving, punching or being hit; it never runs in a
round's fight (lobby and training only, unless the owner wants them in fights).

**The emotes themselves** are body animations, so they are made in Blender like every clip, from R6 references
(the owner's rule), short (2 to 4 s), looping or ending in the idle. Which emotes, and how many to start with, is the
owner's to plan (moves are the owner's to plan; an emote is a move of a kind). Section 9 asks.

**Acceptance.** A test purchase in Studio (Studio's purchases are free test purchases) grants the Coins once and the
receipt is saved; T opens the wheel only with at least one emote equipped (otherwise it opens the Shop on Emotes).

## 8. Order of work, and where Studio is needed

No Studio: the art in Blender (6 strip pictures re-rendered or new, 8 emblems, 4 coin-pile pictures, panel title
pictures reuse the strip ones); `Core/Codes` and its spec; `CodesService`, `Net` entries, the Quests, Codes and Shop
panels; the shop's receipt handler with a spec of its decisions; the emote wheel's code. Studio, one visit: upload the
pictures, a play test of every panel at 1920 x 1080, 1280 x 720 and a phone emulation, a free test purchase, a code
redeemed twice. Creating the developer products themselves (their Robux prices) and the emote animation assets is
done through Open Cloud: that leaves the PC, so it waits for the owner's word with the prices.

Build order: section 2 and 3 first (they change every panel), then 4, then 5 (no server work), then 6, then 7.
Coins, Emotes and the wheel last, since they wait on the answers below.

## 9. The owner's answers (2026-12-11)

1. Coin packs: "Yes, 4 packs" (500 / 49 R$, 1,200 / 99, 3,000 / 199, 8,000 / 449).
2. Emotes: "4 starters" (wave, flex, beckon taunt, small victory dance; 150 to 400 Coins).
3. Emotes in fights: "Also in rounds" (moving, punching or being hit still cancels one).
4. Codes: "One release code, 250 Coins" (the word is a placeholder, HAYMAKER, until the owner names it).
5. Game passes: not answered; default kept: none yet.
6. Later the same day: "i want a floss emote like from fortnite and the expesnive emotes like that should have
   audio like music or something fun". So the starters become five: wave, flex, beckon, victory dance, and the
   FLOSS (the well-known dance move: arms swinging straight side to side across the hips while the hips swing the
   other way; the dance itself is public, nothing of Fortnite's is copied: no music, no animation data, no name
   beyond "Floss"). The pricier emotes (the floss and the victory dance, 400 Coins and up) play a short looping
   music track with the dance, heard by players nearby (an AudioPlayer on the dancer, through the Audio API Roblox
   recommends over Sound), stopping when the emote ends. The music must be licensed for Roblox use: tracks from
   Roblox's own licensed music library (Creator Store audio from Roblox's distributor partners), never a song
   ripped from Fortnite or elsewhere. Cheap emotes stay silent.

## 10. The questions as asked

1. **Coin packs.** Sell Coins for Robux at all? If yes, my suggestion is four packs, sized from today's economy
   (kits cost 300 to 750 Coins, a day's quests pay 175): 500 Coins for 49 Robux, 1,200 for 99, 3,000 for 199,
   8,000 for 449. Your numbers win.
2. **Emotes.** How many at launch, and which ones? My suggestion: start with 4 (a wave, a flex, a taunt "come on"
   beckon, a small victory dance), 150 to 400 Coins each, and you plan the rest.
3. **Emotes in fights?** My default is lobby and training only, so nobody emotes mid-round. Or allowed in rounds too?
4. **Codes at launch.** Which codes, and what do they give? My suggestion: one code for the game's release worth
   250 Coins, no expiry until you set one.
5. **Anything else on the Shop?** For example a game pass (double Coins, VIP). My default is no passes yet.
