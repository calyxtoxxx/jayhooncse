# District + treehouse research and asset plan

Research pass, 17 Dec 2026. This file is the reference lock for the next build:
what the Hill Above and the three districts are supposed to look like, what is
wrong with the current build, the asset list each place needs, and the decisions
that are still open.

## Source hierarchy

1. **The project's own source frames** — the world was sold on these:
   - `visual-direction/frames/world-hill.jpg` (selected "Hill world", source `raw/hill-a-Treehouse_on_grassy_hill_4afe8d93.jpg`) — **primary treehouse lock**.
   - `visual-direction/frames/alt-hill.jpg` (`raw/hill-b-Treehouse_on_grassy_hill_58e895ed.jpg`) — secondary.
   - `visual-direction/notes.md` Hill prompt: *"A crooked two-storey treehouse grown around one huge trunk: patchwork green roof, mismatched windows, cloth pennants, a narrow rope bridge to a smaller lookout treehouse, a firepit with two wooden chairs, wildflowers, rolling hills..."*
2. **Canon references** for the districts, which the source frames never showed (the source only covers the hill). Canon establishes place, silhouette, landmarks and tone — not a shot-for-shot recreation and not ripped assets:
   - [Candy Kingdom](https://adventuretime.fandom.com/wiki/Candy_Kingdom) and [Princess Bubblegum's Castle](https://adventuretime.fandom.com/wiki/Princess_Bubblegum%27s_castle)
   - [Ice Kingdom](https://adventuretime.fandom.com/wiki/Ice_Kingdom)
   - [Tree House](https://adventuretime.fandom.com/wiki/Tree_House)
   - [Grass Lands](https://adventuretime.fandom.com/wiki/Grass_Lands)
3. **Existing world direction** — painterly 3D, handcrafted storybook, golden hour, warm amber + moss green + peach horizon. The districts must sit in this light and material language, not look like a different game.

> The Fandom pages were read through the MediaWiki API (`api.php?action=parse&prop=wikitext`) because the normal pages return a Cloudflare 403. The text is fan-maintained summary, useful for design language; official episode art is still the final judge.

## 1. Treehouse — gap against `world-hill.jpg` (hill-a)

The selected source image is not a cabin on a trunk. It is a whole set piece:

| Element | Source `world-hill.jpg` (hill-a) | Current build | Verdict |
|---|---|---|---|
| **House / tree relation** | Wide two-gable cottage in front of and around the trunk; the main trunk rises **behind the left/centre gable**, and a huge right limb carries the lookout. | A single widened cabin with the trunk passing through its left third; no big right limb; lookout is on a second tree to the left. | Wrong silhouette. |
| **Massing** | Lower left gable, taller right gable, a small green side wing on the right; house is wide and low-slung with deep eaves. | Two-gable roof asset scaled 1.67× on a 7.2 m box; reads as one narrow cottage at ground level. | Too small / not crooked. |
| **Stairs** | Long two-flight staircase with a mid landing and railings, **wrapping around the front/left of the trunk** from ground to the balcony. | A single straight stair on the right front. | Biggest missing feature. |
| **Balcony** | Narrow railed balcony wraps the front and right side of the house; door opens onto it; it is not a 10 × 6.4 m platform. | Large rectangular deck platform + separate south stairs. | Wrong shape and proportion. |
| **Roof** | Patchwork green shingles with moss, uneven/crooked eaves, a stone chimney, small gable edge; roof sits under the canopy and behind it the trunk keeps rising. | Uniform green shingle double roof from the old pass, scaled; no moss/irregularity; trunk pierces the roof plane. | Not close enough. |
| **Bay window** | Projecting bay on the **left** front, below the left gable, with flower box. | Bay sits near the trunk; okay concept, wrong place relative to house. | Rebuild in new footprint. |
| **Tree** | Massive weeping-willow-like trunk and buttress roots; a huge right bough sweeps out at balcony height carrying the lookout hut; canopy frames the roof from above/behind. | Generic gnarled tree with vertical trunk; lookout on a separate tree. | Need a hero tree. |
| **Lookout** | Small timber hut on the same tree's right bough, reached by a sagging rope-and-plank bridge from the balcony. | Pavilion on a separate tree at −25.7, −10.2. | Rebuild/relocate. |
| **Dressing** | Bunting across the façade and bridge, hanging lanterns, vines/moss, flower boxes, red door, mismatched windows, two chairs + firepit + log in the foreground. | Some of this exists (bunting, lanterns, bay, firepit/chairs/log), attached to the old cabin. | Keep props, re-anchor to the new house. |

**Conclusion:** patching the current cabin cannot reach the source. The treehouse
needs a **single Baku-built hero asset** covering the tree, house, stairs,
balcony, bridge and lookout, with the Rust side reduced to colliders, lights,
smoke, loose dressing and the day route.

## 2. District research

### 2.1 Candy Kingdom

**Canon design language** ([Candy Kingdom](https://adventuretime.fandom.com/wiki/Candy_Kingdom), [PB's castle](https://adventuretime.fandom.com/wiki/Princess_Bubblegum%27s_castle)):
- The kingdom is **entirely edible/candy**: cake walls and castle, frosting, peanut-brittle streets, chocolate dirt, taffy trees, cotton-candy forest, Rock Candy Mountains, Lake Butterscotch.
- **Candy Castle** in the centre: cream/vanilla, tall **bent** towers plus one **straight, wider central tower**, dripping icing; a moat; a **toast drawbridge with jam**; a **pretzel portcullis**; lollipops all around; two **Gumball Guardian** statues blowing bubbles at the gate; red carpet paths inside.
- Town: candy-coloured small houses, gumdrop roofs, market stalls, wrapper/wafer/peppermint details; Candy People; Banana Guards (optional background).

**Current build's gaps:** the "castle" is only the far-ridge cylinder backdrop, not part of the walkable district; the near district is a gate + 5 gumdrop cylinders + 4 stalls + 1 fountain + 6 lollipops on plain grass. No cake walls, moat, drawbridge, pretzel gate, cotton-candy forest, Rock Candy Mountains, lollipop avenue, red carpet, guardians, or street surface change. It reads as a generic fairy-tale camp, not the Candy Kingdom.

**Target asset manifest (walkable near district):**
- **Gate sequence:** candy-cane arch and a **pretzel portcullis**; two Gumball Guardian statues (pink/cream round sentinels) flanking; a **toast-and-jam drawbridge** across a shallow syrup moat; lollipop avenue leading in.
- **Candy Castle centrepiece:** cream cake body with 4–6 bent towers + one straight wide central tower, dripping icing at the top edge, lit round/arched windows, red carpet path, gumball/orb finials. Should be visible from the hill and unmistakable at 30–60 m.
- **Cake wall ring:** low cream/candy wall sections with icing trim and gumdrop posts, enough to enclose the green.
- **Town blocks:** 6–10 small candy houses in 3 silhouettes (gumdrop dome, wafer/wafer-roll, peppermint-striped cylinder) with candy-cane porch posts, frosting roofs, lit windows, shop signs (icons, not text).
- **Market:** striped stalls with lollipop jars, cake pops, wrapped sweets; a juice fountain; benches.
- **Landscape:** cotton-candy trees (soft pink/blue blobs on twisted trunks), taffy trees, a Rock Candy Mountain ridge behind, candy-cane street lamps, peanut-brittle plaza texture, chocolate/earth path.
- **Life:** 2–3 simple Candy People silhouettes or a Banana Guard pair; flags/bunting; butterflies.

### 2.2 Ice Kingdom

**Canon design language** ([Ice Kingdom](https://adventuretime.fandom.com/wiki/Ice_Kingdom)):
- Many **pointy, snow-capped mountains** and snowy hills; the kingdom borders water at least on one side.
- **Ice King's castle is a hollow mountain capped with snow and ice**, with a **face-like set of windows near the top** (two eyes and a mouth/entrance), not a cluster of cones. Inside there are rooms, tunnels, a princess cage, and a penguin population.
- Inhabitants: **penguins** (Gunter chief among them), snow golems, snowmen, polar bears, Iceclops, walruses.
- Palette: blue-white ice, deep snow, cold cyan lit windows, one warm orange window/candle for contrast.

**Current build's gaps:** a ring of blue cones, one igloo, a flat snow disc and a frozen pond on green grass. There is no hollow-mountain face castle, no snow-capped mountain ridge, no iceberg lake, no snow golems, no cave/room entrance, no ice sculptures beyond cones. It reads as "blue cones on a lawn", not the Ice Kingdom.

**Target asset manifest:**
- **Ice Mountain Castle** hero asset: a hollow snow-capped mountain with the face-window entrance near the top (two glowing eyes + mouth arch), icicle teeth, a blue-lit gullet entrance, secondary spire ridges, snow caps, frozen waterfall, and a low ice curtain wall.
- **Snowy terrain zone:** snow-covered ground disc that blends into the hill, snow drifts, exposed blue ice patches, frozen **iceberg lake** with floating bergs and a jetty.
- **Penguin colony:** 10–15 penguins in clusters (Gunter larger with a crown-ish marking or at least bigger), 2–3 **snow golems** (blocky snow men with glowing eyes), maybe a polar bear silhouette.
- **Igloo camp:** 2–3 igloos, ice-fishing hole, sled, ice-block crates, bone/frozen carcass props if tasteful.
- **Ice dressing:** ice arch gate (already exists, can be upgraded), frozen fountain, crystal clusters, blue lanterns, icicles on eaves, snow-capped pines.
- **Lighting:** cold blue fill inside the zone, warm lit eyes/windows, white-blue sun rim; snow sparkle motes.

### 2.3 Grass Lands

**Canon design language** ([Grass Lands](https://adventuretime.fandom.com/wiki/Grass_Lands)):
- An area of **green rolling grassy fields**, bordering the Candy Kingdom, Ice Kingdom and Fire Kingdom. The Tree Fort sits in it.
- Canon places within it: villages with distinct identities — **Cube Village, Soft Village, Veggie Village, Old Lady Village, Mushroom Village**; the **Hot Dog Kingdom** (a small doghouse with a fence); **Lake Szelezon**; **Tree Fort**; yurt, pond, well, vegetable garden at the Tree Fort yard.
- It is the calm green connective tissue between the loud kingdoms; it should not be another walled kingdom.

**Current build's gaps:** a single generic cluster of 8 white plaster houses, a well, a windmill and two wheat fields. Nothing identifies Grass Lands: no veggie/mushroom/cube/soft/old-lady clusters, no hot-dog doghouse, no lake, no yurt, no vegetable garden, no Tree Fort yard relationship, no grassy field texture change. It reads as "generic medieval village".

**Target asset manifest:**
- **Three micro-villages** instead of one homogeneous one:
  - **Veggie Village** — carrot/turnip/pea-pod cottages with leafy roofs, garden rows, scarecrow.
  - **Mushroom Village** — toadstool-cap houses in red/orange/cream, spotted caps, mossy bases.
  - **Cube Village / Soft Village** — tiny cube/soft rounded huts in a circle, one shared well.
- **Hot Dog Kingdom** — a plain doghouse with a big bone, a red-roofed gate, fence and a hot-dog cart.
- **Lake Szelezon** — a real walkable shore with reeds, lily pads, a small dock, floating log; use the Poly Haven pier here instead of the tiny pond.
- **Tree Fort yard** — yurt, vegetable garden, well/pond, woodpile, chicken, garden fence (the existing yard/coop props can be expanded).
- **Dressing:** wildflower meadows with clusters not confetti scatter, hedges, hay bales, stiles, signposts with pictograms, butterfly/dragonfly swarms, smoke from chimneys.
- **Lighting:** warm low sun, long field shadows; green saturation distinct from the hill.

## 3. What "detailed" means here

A district is detailed when it has all six layers, not just more boxes:
1. **Silhouette** recognizable from 60–100 m (castle, ice mountain face, treehouse, mushroom caps).
2. **Entry sequence** — gate/marker → path → reveal → centrepiece; the trail and the district share geometry.
3. **Hero landmark** built as one Baku GLB with proper silhouette/detail, not assembled from primitives.
4. **Second layer** — 8–15 secondary structures/props from the manifest, all colliding and lit.
5. **Third layer** — ground treatment (candy plaza, snow, fields), vegetation, fences, lamps, cloth, signs, weather/particles.
6. **Life** — at least one moving system per district (windmill, flags, penguins waddling, candy bunting, smoke, butterflies, NPC silhouettes).

## 4. Build plan

1. **Lock references** — confirm the three decisions below. Save chosen canon references and generated concept boards into `visual-direction/reference/districts/` (drop folder with `README.md`).
2. **Treehouse rebuild** — one Baku hero asset (hero tree + house + wrap-around stair + balcony + bridge + lookout), re-author colliders/route; delete the old cabin/roof/bay/crown/straight stair and the separate lookout tree arrangement. Keep interior only if approved.
3. **Candy Kingdom** — replace near district with gate/drawbridge/castle/wall/town/market/cotton-candy edge.
4. **Ice Kingdom** — replace cones with mountain-face castle, lake, penguin colony, golems, igloo camp, pines.
5. **Grass Lands** — reconfigure into Veggie/Mushroom/Cube micro-villages, Hot Dog Kingdom, Lake Szelezon, Tree Fort yard garden.
6. **Integration** — trails, signs, lighting per zone, SFX hooks, Physika props where useful, one continuous walk test, captures + contact sheets + README.

## 4b. Reference images to lock

All canon images were downloaded for study only into
`visual-direction/reference/districts/canon-study/` (see the README there for
per-file attribution and source pages). Do not ship them.

**Treehouse lock candidates (project art):**
- `visual-direction/frames/world-hill.jpg` — primary; `raw/hill-a-...jpg`.
- `visual-direction/frames/alt-hill.jpg` — secondary; `raw/hill-b-...jpg`.
- Current build for contrast: `atlas/renders/pass5/orbit.png`, `walk.png`.

**District canon study (not the project's style, but the design language):**
- `canon-study/candy-castle-canon.jpg` — castle, guardians, red carpet, rock candy mountains, cotton candy forest.
- `canon-study/candy-gate-canon.png` — wall, gate, orange dirt, lollipop trees, rounded houses.
- `canon-study/candy-houses-canon.png` — close-up of candy-house forms: muffin/dome body, frosting roofs, sprinkles, arched windows.
- `canon-study/ice-kingdom-canon.png` — faceted face-mountain castle with tiny face near the peak, snow-capped spires.
- `canon-study/ice-castle-canon.png` — faceted ice interior, icicles, ice furniture.
- `canon-study/grasslands-canon.png` — rolling green hills, flowers, mushrooms, rainbow/sun sky.
- `canon-study/treehouse-canon.png`, `treehouse-exterior-canon.png` — canon willow-pod treehouse; differs from the project's hill-a source, so it is context, not the lock.

## 5. What I need from you

1. **Which treehouse image is the lock?** I am treating `world-hill.jpg` (hill-a) as the source, with `alt-hill.jpg` (hill-b) secondary. Confirm or point to another image.
2. **Treehouse scope:** full replacement with a new tree+house+stair+bridge+lookout (recommended) — and do you want the **interior still enterable**? A new interior is a separate build. If exterior accuracy matters most, I would drop the interior access and spend the time on the outside.
3. **District style:** canon-faithful Ooo landmarks (cake castle, face mountain, mushroom/veggie villages) rendered in the existing painterly Hill Above materials, or a more literal cartoon look? I recommend the former.
4. **References:** may I pull canon screenshots/episode stills into the repo **for study only** (not shipped as textures), and/or generate concept boards locally with ComfyUI for the three districts? Or will you supply 1–3 favourite images per district?
5. **Scope order / budget:** treehouse first, then one district per pass (Candy → Ice → Grass Lands), or all four in one large pass? Full detail is multiple Baku build/render/QA rounds, not a single commit.
6. **Allowed tools:** I plan to use Baku (Blender), Physika, local ComfyUI/Dust for concept/reference, CC0 assets (Poly Haven) and existing project textures. No paid generation, no show-ripped assets. Tell me if any of those are off-limits.
7. **What I do not need from you:** code access, credentials, or a new engine. The existing Bevy build, Baku, Physika and textures are sufficient.

## Sources

- [Candy Kingdom — Adventure Time Wiki](https://adventuretime.fandom.com/wiki/Candy_Kingdom)
- [Princess Bubblegum's Castle — Adventure Time Wiki](https://adventuretime.fandom.com/wiki/Princess_Bubblegum%27s_castle)
- [Ice Kingdom — Adventure Time Wiki](https://adventuretime.fandom.com/wiki/Ice_Kingdom)
- [Tree House — Adventure Time Wiki](https://adventuretime.fandom.com/wiki/Tree_House)
- [Grass Lands — Adventure Time Wiki](https://adventuretime.fandom.com/wiki/Grass_Lands)
- Local: `visual-direction/notes.md`, `visual-direction/raw/hill-a-Treehouse_on_grassy_hill_4afe8d93.jpg`, `visual-direction/raw/hill-b-Treehouse_on_grassy_hill_58e895ed.jpg`.
