# Firefly sounds for the remade elemental kits (2026-12-02)

Generated in Adobe Firefly ("Generate sound effects", 2 s, four variations per prompt) by the owner's rule of
2026-12-02: kit sounds are generated in Firefly. All 52 clips are in the owner's Firefly generation history; the raw
downloads sit in `raw/` (not committed, 20 MB). `measure.luau` measured every clip (`measure.csv`): onset, peak, RMS,
how long it rings, and its tail share (energy more than 0.25 s after the onset), the "wet" test. One complete sound
per event (memory: one complete sound per event; dry impacts, no gore).

Picks: trimmed to the sound (from just before its onset to the end of its ring, a 0.12 s fade), loudness-evened
(EBU R128, -14 LUFS, -1.5 dBTP), 48 kHz stereo Ogg Vorbis in `picks/`. Each starts within 45 ms of its hit.

| Role | Kit event | Firefly prompt | Take | Why it won |
|---|---|---|---|---|
| fire_blast | Fireball burst | "fireball explosion, a short dry fiery blast with a crackle, punchy, no reverb tail" | 158883 WXw | 20 ms onset, driest tail (0.35) |
| fire_launch | Blastoff | "explosive blast under the feet launching someone upward, short punchy boom with a fiery whoosh" | variation 3 | driest of four (0.51) |
| ice_wall | Glacier ice wall | "ice spikes bursting out of the ground one after another, sharp crystalline crunch" | variation 3 | crisp onset, rings the length of the run |
| ice_freeze | Frostbite freeze | "dry ice crackle, something freezing solid in an instant, short crystalline snap" | 259451 LPt | snap at 40 ms, crest 26 dB |
| wind_twister | Cyclone | "small tornado, swirling howling wind gust spinning fast" | 278045 OF9 | loudest steady howl |
| wind_pop | Gale Step arrival | "quick air vacuum suction whoosh ending in a soft pop" | 86923 SxC | short tail (0.35) |
| trick_pops | Flip firecrackers | "three quick firecracker pops in a row, dry and snappy" | 414811 b1q | pops from 10 ms; one sound for all three pops |
| trick_whoosh | Feint evade | "quick magical whoosh with a sparkly shimmer, a trick vanishing" | 131205 QOQ | almost no tail (0.05) |
| beast_rake | Frenzy rakes | "sharp claw swipe slashing through the air, scratchy whoosh, dry" | variation 2 | earliest peak |
| dragon_roar | Breath | "dragon breathing fire, a steady roaring stream of flame" | 206038 JJQ | starts at 0, steady |
| dragon_wing | Wingbeat | "one powerful flap of huge leathery wings, a heavy whoomp of air" | 988648 Jbx | shortest ring |
| bruiser_quake | Quake | "heavy ground pound, a deep thud with rumble and rocks cracking apart" | 17049 5o1 | shortest ring, early peak |
| bruiser_tackle | Charge contact | "body tackle impact, a heavy dull shoulder thud into someone, dry" | 977881 OXA | the only take peaking near its start |

Not yet in the game: Roblox plays audio only from uploaded asset ids, and uploads wait for the owner's word. Once
uploaded, each id goes into `Config/SoundBank` under its role, and `Fx/Kits/KitFx` switches from the stand-in roles to
these. Not judged by ear: the picks were chosen by measurement only; the owner's listen is the real test.
