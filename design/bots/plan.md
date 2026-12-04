# Bot looks: the agreed plan

**Agreed and built 2026-12-03.** The final models are in [the line-up](line_up.png); `models.py` makes them. Changed while building, after looking at them in the real game:

- Rook's headguard is red and Ace's headband is blue. Both were white, and white disappeared on the snow map.
- Ace's headband tails blow up over the shoulder, so they read from the front too. They stay still.
- The portraits in the top row are drawn by the game from each bot's own head, not rendered as pictures, so there is nothing to upload for them.
- The pieces are put on by each player's own game, the way the Boxer gloves are, and not as Roblox accessories. Cutscenes that hide accessories hide them too.

Uploaded to the group the same day: ten models (in the place at `ReplicatedStorage.HT_KitModels`, not in Rojo) and seven hood textures (their ids are in `src/shared/Config/BotLooks.luau`; the orange one is on the hood model). Model ids: Trim 121955809076113, Rook 97424733389994, Spike 94487084138585, Dock 74898541992471, Granite 123384728637154, Cloud 91638889188470, Ace 105776578742193, Champ 73453009404675, Belt 103481288491869, Hush 101935682793433.

The text below is the plan as it was agreed.

Pictures: [the cast](cast.png) and [the cast on every map's floor](floors.png). They are quick concept figures made in Blender to choose a direction from, not the final models.

## What is wrong now

A round fills up to 25 fighters with bots, so most of what a player looks at is bots. Until today every one of them was the same solid orange dummy, because the code painted them in the training colour after making them. I fixed that bug, so right now they have eight shirt colours and skin-toned heads. They still all have the same bald head and the same shape, so you can't tell one from another, remember who knocked you out, or feel that the arena is full of people. Two of the eight colours also nearly vanish: the green on the grass map and the sky blue on the snow map.

## The idea: the regulars at the gym

The bots become eight characters who always turn up to fight. Each is recognisable by ONE big shape on the head, and nothing else changes from bot to bot except the shirt colour and the skin. That follows what you decided for the gloves after six builds ("two visible shapes and nothing else"), and it follows Valve's published notes on Team Fortress 2: build the outline first, put the strongest contrast at the chest, and go darker toward the legs. The characters themselves are my invention. They are built from objects and hair, never from a nationality, which is what the Punch-Out!! cast is criticised for.

**Rook** is the beginner in a padded white sparring headguard. It frames the face on three sides, so from far away he is a white block with a face in it. **Spike** has three tall golden spikes of hair fanned like a crown, the tallest outline of the eight, the same shape from the front or the back. **Dock** wears a dark rolled beanie pulled down to the eyebrows: a smooth dome with a thick rim. **Granite** is bald with a big ginger slab of a beard, so his weight sits low and he looks heavy. **Hush** has an oversized hood up, the same colour as the shirt, and inside it only darkness and two white eyes. **Cloud** has an enormous round head of pink candyfloss hair, the widest outline and the funniest one to launch. **Ace** has short hair and a white headband whose two long tails stream out behind. **Champ** has a tall flat-top and the only thing worn off the head: a wide black belt with a huge gold plate, so he is the one people want to beat.

## The body they share

Every bot keeps the normal R6 body, so every animation works unchanged. The shirt is one strong colour, the shorts are the same colour much darker, and a thin white waistband separates them. A white square sits on the chest, where the eye goes in a fight. All of them wear the red Boxer gloves you already approved, because bots fight with the Boxer's moves: the gloves tell you honestly what is coming, and red fists are the thing to watch.

The shirt colours become crimson, cobalt, violet, pink, orange, lemon, charcoal and turquoise. I measured each against all four floors, and all of them stand out; turquoise on the quarry is the closest call. Shapes and colours are dealt out at different rates, so a round of 24 bots has 24 different combinations and no colour ever looks like a team. Skin tones are dealt out separately too, so no look belongs to one skin tone.

## Names and the row at the top

"Bot 12" becomes a ring name with a small BOT tag, such as "BOT Rook", so players never feel tricked into thinking they beat a person. Three bots can share a look, so each look has three names (Rook, Rook Junior, Old Rook). In the row across the top, their grey silhouettes become small portraits of the same characters, rendered from the same models.

## How it would be built

The eight head pieces, the belt and the shared white trim are modelled in Blender as plain grey models, with their colours baked into textures in Blender, as you want for all models. They are attached as ordinary Roblox accessories, so cutscenes that hide accessories keep working. The server builds each look once and copies it, instead of building 24 bodies from scratch each round, so filling a round should get faster. In total that is about ten new meshes shared by every bot.

Each finished model and portrait has to be uploaded to your Roblox group. I will ask before uploading anything.

## What stays the same

How bots fight, move and are placed; the training dummies' orange and blue; players' own avatars; and the maps.

## What I am unsure of

Whether Hush's dark face is too spooky for the bright maps. Whether Ace's headband tails should move or stay still; I would start with still. Whether Granite reads clearly from behind, because a beard faces forward; if he doesn't, he also gets a thick neck scarf.

## How to judge it

In a full round, at the normal game camera: you can name any bot from about 60 studs without reading its name. No two bots near each other look the same. Every bot stands out on all four maps. No head piece passes through an arm in a guard, an uppercut or a launch. And a full round runs no slower than now.
