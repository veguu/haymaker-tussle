# VFX texture library

Free textures the owner sent on 2026-11-28 ("please add all of these textures to our vfx library so we can use them whenever creating vfx. remember, no more blender made vfx").

Rules that come with this folder:
- Build VFX from these textures and the effects in `../*.rbxm`. Don't make VFX textures in Blender or by script.
- If nothing here fits, write the owner a detailed request (shape, silhouette, alpha or white-on-black, flipbook grid and what each frame shows, edge hardness, resolution, how it will be used) so they can find one.

All files are transparent PNGs (alpha background) unless the table says otherwise. Read the grid left to right, top to bottom. Set the emitter's flipbook to the grid (see the Roblox settings below). **Frames** is the number of drawn cells; the rest are empty. Use `FlipbookMode = OneShot` so the last cell lands at the end of `Lifetime`. Tint pale or white textures with `Color`. Use the dark-ink ones as the dark layer under a bright layer.

Uploaded to Roblox on 2026-11-28 (the owner: "Yes, upload them", then "Yes, resize and re-upload"). Roblox plays a
flipbook only from a **1024 x 1024** image ("Particle texture must be 1024 by 1024 to use flipbooks"), so every file
was stretched to 1024 x 1024 (`roblox_1024/`, the copies that were uploaded; the four WebP files were converted to
PNG first). The **Asset id** column is the 1024 upload. A non-square sheet comes out right: each cell is drawn on a
square particle, which undoes the stretch. Use `rbxassetid://<Asset id>`.

**Flipbook settings in Roblox:** 2x2, 4x4 and 8x8 grids have their own `FlipbookLayout`; any other grid (5x5, 4x5,
6x3, 3x4, ...) uses `FlipbookLayout = Custom` with `FlipbookSizeX` = columns and `FlipbookSizeY` = rows.

| File | Grid / frames | Tone | What it shows | Good for | Asset id |
|---|---|---|---|---|---|
| `smoke_ink_burst_5x5_22f.png` | 5x5, 22 | black ink + mid grey | Turbulent smoke ball with black ink streaks; it churns, tears into swirling filaments, then thins to a few curls | Heavy hit smoke, explosion body, dark layer under a bright burst || `118323392249646` |
| `smoke_swirl_pale_5x5_21f.png` | 5x5, 21 | pale grey/white | The same kind of smoke, soft and pale: a curling swirl that opens into lacy filaments and fades | Light dust/poof, smoke over a hit, tinted aura puffs || `127346842015788` |
| `crescent_outline_faint_5x5_17f.png` | 5x5, 17 | white, thin lines | Line-only version of the crescent below: an outlined crescent that twists, sharpens and breaks into flecks | Thin rim/edge layer on a slash or swing arc || `127810472135500` |
| `crescent_outlined_grey_5x5_17f.png` | 5x5, 17 | grey body, dark outline | Two-tone crescent: starts as a horned shape, swings into a C-arc with sharp jagged tips, then breaks into fragments | Swing arc, slash body (spin it with RotSpeed) || `123672254841512` |
| `flame_tongue_4x4_11f.png` | 4x4, 11 | grey gradient (lighter at top) | A flame with several tongues that narrows to a single wisp and dies | Fire, embers, burning aura, a tinted energy flicker || `139800898359414` |
| `ring_burst_twotone_4x4_14f.png` | 4x4, 14 | dark grey + light grey rim | Shockwave ring with lumpy edges: pops out from a dot, holds, then splits open into side arcs and flecks | Impact shockwave seen face-on, ground ring (flat) || `87771390887876` |
| `ring_burst_ink_4x4_14f.png` | 4x4, 14 | black ink, white highlights | The same burst inked: a thick, lumpy black ring with white glints that opens into two hooked side arcs | Dark under-layer of a shockwave, manga-style impact ring || `135549114403954` |
| `splash_blobs_twotone_4x4_13f.png` | 4x4, 13 | dark grey + light rim | Splashy blobs stretched upward, breaking into drops and dots | Splash/spray, debris spit, liquid or energy spatter || `121547705664732` |
| `curl_splash_twotone_4x4_13f.png` | 4x4, 13 | dark grey + light rim | A hooked tendril grows into a curling splash, opens a hole, then crumbles | Single wave/splash, a curl coming off a fist or foot || `99861590482118` |
| `static_streaks_ink_6x5_30f.webp` | 6x5, 30 (all used) | black/grey on white | Ragged vertical streaks like static, glitch or burnt grass, looping | Electric crackle, glitch, noisy energy strip. **WebP:** Roblox needs a PNG, so convert it before uploading || `140369960800380` |
| `ground_dust_wide_5x5_24f.png` | 5x5, 24 | dark ink + soft grey | Wide, flat band of dust curls that drifts and breaks up | Ground dust when landing or dashing, a skid trail (use a flat/wide particle) || `112811213614302` |
| `speedlines_radial_centre.png` | single | very faint white | Radial speed lines aimed at the centre | Screen speed lines, a charge-in burst behind a hit || `78982244474397` |
| `speedlines_radial_offset.png` | single | very faint white | Radial speed lines aimed off-centre (upper left) | The same, for an off-centre focus || `75784647617546` |
| `outline_blob_thin_5x4_16f.png` | 5x4, 16 | thin grey outline | A thin outlined blob grows, turns jagged and shrinks to a point | Thin rim on a burst or puff, a stylised pop outline || `115241963817457` |
| `ink_drip_splat.png` | single | black outline, grey/white streaks | A ragged dripping splat, like goo or a torn cloth | Ink or dark-energy splat, ground decal, a held "drip" sprite || `97845911301818` |
| `crescent_arc_gradient_4x3_12f.png` | 4x3, 12 | dark-to-light gradient | A big hooked crescent with jagged teeth that thins and breaks away | Slash/swing crescent, an arc round a spin (RotSpeed) || `102828808511049` |
| `music_staff_notes.png` | single | white/pale, embossed | Wavy music staff with notes | Music or sound-wave flourishes, a taunt or emote effect || `139963426172987` |
| `flame_tiny_white_8x8_64f.png` | 8x8, 64 | white (nearly invisible on white) | Tiny flickering flame or spark sprites, looping | Small flicker on embers, aura licks, sparks (tint them) || `106471272198983` |
| `blur_smear_dark_4x4_15f.png` | 4x4, 15 (first cell blank) | dark, blurred | Small blurred dark smears that grow then fade | Motion smear, soft dark puff behind a fast move || `100830819579702` |

Two of the sent images were the same file, so 20 images became 19 textures.

## Second batch (2026-11-28, "heres more to put in our library")

20 more images, none of them repeats. **Frames** counts drawn cells. **v** means variants, not an animation: random cells for `Flipbook` with a random start, or for picking one shape per particle. Some are pure white on transparent and look blank on a white background, so view them on black.

| File | Grid / frames | Tone | What it shows | Good for | Asset id |
|---|---|---|---|---|---|
| `wisp_torn_grey_4x4_10f.png` | 4x4, 10 | mid grey, light | A torn grey wisp or sheet that frays and breaks into flecks | Light smoke wisp, a tear coming off a swing || `139731261840959` |
| `smoke_ring_chromatic_4x4_14f.png` | 4x4, 14 | dark grey, red/cyan fringe | Swirling smoke ring with an RGB-split edge that breaks into arcs | Glitchy or chromatic shockwave ring, a stylised hit ring || `108213101994195` |
| `star_chunk_shaded_4x4_15f.png` | 4x4, 15 | light grey, dark rim | Jagged four-point chunk: grows from a dot, holds, then holes open and it crumbles | Impact star, a rock or ice chip pop, a hit spark body || `110318649239439` |
| `blob_white_rim_dark_body_4x4_16f.png` | 4x4, 16 | white rim on a dark body | Lumpy blob with a bright edge that wobbles and changes shape | Dark-energy blob, an outlined smoke puff (view on black) || `132286979371320` |
| `crescent_splat_ink_4x4_16f.png` | 4x4, 16 | black ink, pale rim | A V-shaped ink splat that thins and shrinks to bits | Dark under-layer of a downward slash, a ground splat || `138819274257146` |
| `flame_outlined_loop_8x8_64f.png` | 8x8, 64 | white core, grey outline, black flecks | Outlined toon flame licking and spitting flecks, looping | Looping fire or aura (Loop mode), burning fist || `131925319259876` |
| `ribbon_torn_shaded_4x4_16f.png` | 4x4, 16 | shaded grey | A twisted ribbon/sheet that tears apart and fades | Slash-trail tatters, cloth-like energy shreds || `114107051978113` |
| `ring_glow_white.png` | single | white | A clean bright ring with a soft inner glow | Shockwave ring, a charge-up halo, a ground ring (flat). Keep to the [rings rule](#rules-that-already-apply) || `133262637356604` |
| `wisp_mirrored_white.png` | single | white, faint grey | A symmetrical vertical wisp with a thin bright centre line | Vertical slice or cut flash, a beam cross-section || `81970993459537` |
| `wisp_tiny_dark_8x8_55f.png` | 8x8, ~55 | dark grey/black | A small dark wisp that grows, curls and breaks up | Small dark smoke behind sparks, a soot puff || `105652371201474` |
| `flame_solid_white_8x8_58f.png` | 8x8, ~58 | solid white, hard edge | A flat white flame that grows, flickers and burns out | Toon fire, a tinted flame burst, a hard-edged energy flicker || `100315788307211` |
| `capsule_streak_white_4x5_20f.png` | 4x5, 20 | solid white | A rounded vertical capsule that shrinks to a dot | Spark or speed streak (stretched along velocity), a rain-like dash || `133347955337048` |
| `cloud_arc_rim_4x4_16f.png` | 4x4, 16 | grey arc, faint white cloud | The bumpy rim of a cloud ring sweeping round and fading | Swirl round a spin, the rim of a dust ring || `135010433590251` |
| `hair_curls_faint_8x8_64v.png` | 8x8, 64 v | very faint dark lines | Tiny hair-like curls and squiggles | Wispy detail on smoke, wind threads || `87489289070465` |
| `droplets_outline_8x8_64v.png` | 8x8, 64 v | grey outline, soft | Small outlined droplets and chips in many shapes | Debris bits, sweat or water drops, small shards || `92504092571659` |
| `sparkle_thin_4x4_16f.png` | 4x4, 16 | grey/white glint | A thin four-point sparkle that pops in, holds and fades | Small glint, a twinkle on a hit or pickup || `72742883693295` |
| `sparkle_bold_4x4_14f.png` | 4x4, 14 | white core, grey glow | A fat four-point star that grows, holds and shrinks | Bigger glint, a flash star at the impact point || `72032077443586` |
| `lens_glint_white.png` | single | white | A hot point with a long horizontal streak and soft rays | Hit flash, a light catching the fist, a charge glint || `110378744826949` |
| `speedlines_burst_ink_half.webp` | single | black/grey lines | Manga speed lines bursting out round a clear centre (lower half and sides) | Impact-frame speed burst, a screen hit flash. **WebP:** convert to PNG before uploading || `79546730847302` |
| `flame_grassy_white_5x7_33f.png` | 5x7, ~33 | grey with white edges | A spiky grass-like flame that thins and burns down | Fire licks along the ground, a burning-floor patch || `139204147555301` |

## Third batch (2026-11-28, "more")

9 images, none of them repeats. The first ones in COLOUR are here (marked), so don't tint those with `Color`; leave it white.

| File | Grid / frames | Tone | What it shows | Good for | Asset id |
|---|---|---|---|---|---|
| `smoke_puff_ring_white_6x3_18f.png` | 6x3, 18 | white, soft grey underside | Toon cloud puff that grows, then opens into a ring of small puffs that shrink to dots | Hit or landing smoke puff that bursts outward (matches the "drawn puff that bursts" taste) || `91310776341435` |
| `smoke_inked_hatched_6x2_12f.png` | 6x2, 12 | white fill, black ink outline, pencil hatching | Hand-drawn cloud with hatching: holes open, it splits into islands and shrinks to specks | Pencil/manga smoke, impact-frame smoke, a drawn dust burst || `74953073345055` |
| `slash_crescent_cyan_3x4_12f.png` | 3x4, 12 | **colour:** cyan/blue/purple glow | A glowing crescent slash with brushy ends that sweeps round and thins | Coloured swing or slash arc (Color white) || `118040694963763` |
| `slash_crescent_blue_3x4_11f.png` | 3x4, 11 | **colour:** blue to deep blue streaks | A streaky water-like crescent that sweeps round and shrinks | Water or blue energy swing, a spinning arc || `138366854115526` |
| `burst_spiky_chromatic_4x5_20f.webp` | 4x5, 20 | white, rainbow-fringed edges | A ring of hooked spikes with an RGB-split edge, wobbling (loop) | Chromatic hit burst, a spiky shockwave. **WebP:** convert to PNG || `75523255811211` |
| `burst_sparklines_colour_6x6_36f.webp` | 6x6, 36 | **colour:** orange/blue/yellow lines | A radial burst of short coloured spark lines (loop) | Colourful spark spray, festive burst, a charge glitter. **WebP:** convert to PNG || `136591750430425` |
| `splash_petals_white_5x5_24f.png` | 5x5, 24 | white, hard edge | Petal or leaf-like splash shards fanning out from a point and swirling | White splash burst, a shard spray at the impact || `127982287339205` |
| `fan_burst_white_soft_4x4_16f.png` | 4x4, 16 | soft white, semi-transparent | A pleated fan or flower burst that grows from a dot and frays at the rim | Soft white hit flare, the body of a radial burst (view on black) || `90131665059585` |
| `burst_glitch_jagged_4x4_14f.png` | 4x4, 14 | white outline, faint body | A jagged, glitchy splash outline that grows and fades | Glitch/static hit, an electric outline burst (view on black) || `120806740375211` |

## Rules that already apply

On 2026-11-28 the owner retired the old bans on particular shapes (rings only as a skeleton, no solid crescents, no black on swing trails): "the problem wasnt the specific particles but just that the ones we made on blender just werent very good". Any texture here may be used anywhere. Judge it in play.

Also retired the same day: "no need to keep m1s or anything basic, the more stylish the better". Style follows the KIT. A basic kit gets simple effects, and an advanced kit is stylish everywhere, M1s included.

Also retired: "no sun" (rings with lines or tufts, star flares) and the colour limits (plain white only, a pale tint only, never saturated). The owner: "Retire both". No shape or colour bans remain. The coloured textures above can be used at full colour.

Still standing:
- Build effects from many layered particles, 2-4 different textures per role. Some layers glow, others stay dull.
