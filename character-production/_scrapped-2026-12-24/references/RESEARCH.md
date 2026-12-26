# Identity research report — Jay × Marshall Lee and Sunghoon × Prince Gumball

**Compiled:** 22 December 2026 · **Scope:** `character-production/references/` only  
**Deliverables:** 10 curated original images per person, two per-person manifests, two evaluative READMEs, two visual narratives, three reference boards, and this report.

## 1. Bottom line

- **Jay = Park Jong-seong (박종성)**, ENHYPEN, born 2002-04-20 → **Marshall Lee**. Use the angular jaw, thick low straight brows, narrow upward-tilted eyes, full lips, dark swept/wet hair and athletic shoulders as the fixed identity anchors.
- **Sunghoon = Park Sung-hoon (박성훈)**, ENHYPEN, born 2002-12-08 → **Prince Gumball**. Use the soft oval/tapered face, fair cool complexion, straight refined nose, full pink lips, calm composed gaze, long neck, lean upright frame and comma-parted/wet-look dark hair.
- The contrast must survive the crossover: **Jay is the more angular, brooding, physical “night” half; Sunghoon is the smoother, poised, image-conscious “candy-royal” half.** Do not let one face drift toward the other.
- The two folders are not interchangeable. Sunghoon has a namesake (actor Park Sung-hoon); only ENHYPEN images checked against a printed cover name, article caption or BELIFT roster are included here.

## 2. What was delivered

| Path | Contents |
|---|---|
| `jay/` | 10 curated originals `jay_01…jay_10`, `official_belift_profile.jpg` (ID check only), `manifest.json`, `README.md`, `Narrative.md` |
| `sunghoon/` | 10 curated originals `sunghoon_01…sunghoon_10`, `official_belift_profile.jpg` (ID check only), `manifest.json`, `README.md`, `Narrative.md` |
| `boards/jay_reference_board.jpg` | 2600 × 1772 labelled crimson-accented board, 5 × 2 tiles |
| `boards/sunghoon_reference_board.jpg` | 2600 × 1772 labelled pink-accented board, 5 × 2 tiles |
| `boards/identity_reference_overview.jpg` | 2600 × 1620 side-by-side guardrail board with the five strongest thumbnails per person and identity summaries |
| `_research/` | Helper scripts, search/download logs and `validation_report.json`. Staged candidates and contact sheets were deleted after curation so no other members' test images remain under `references/`. |

Counts: **20 primary originals + 2 supplemental agency thumbnails = 22 final image files**. Every final file was reopened with Pillow `verify()`; per-file dimensions and SHA-256 are in the manifests and validated again after the final copy.

## 3. Method and access limitations

- `web_search` returned HTTP 401 in this runtime (invalid search credential), so it was not used for the delivered evidence. Instead, **Daum News search** was queried for Korean-language ENHYPEN/Jay/Sunghoon magazine, brand, concept and press coverage, then article pages were fetched and their original inline image URLs extracted.
- All 20 primary images were downloaded directly from the publishers' public Daum CDN originals on `t1.daumcdn.net/news/...` using Python `urllib`. No login, paywall or bot challenge was bypassed. Official roster portraits came from BELIFT LAB's public artist profile (`d1pod9gflbwpzj.cloudfront.net`).
- The Daum article is the verified source page. For each image the manifest records the final CDN URL, source page, outlet/publisher, publication date, magazine/campaign era where stated, pixel dimensions, byte size and SHA-256. Magazine naming relies on visible cover mastheads or article wording; original magazine URLs and photographer names were not independently confirmed.
- Downloads were visually reviewed through Pillow contact sheets and full-size `read_image` opens. Descriptions below are limited to what those images show. This was a timeboxed visual research pass, not an exhaustive red-carpet archive.

### Coverage at a glance

| Subject | 2023 | 2024 | 2025 | 2026 | Resolution range |
|---|---|---|---|---|---|
| Jay | — | — | Elle Korea cover/story, W Korea feature, airport press | Vogue Korea digital cover story + “Spotting Life” B&W editorial | 700 × 875 to 1200 × 1554 |
| Sunghoon | Cosmopolitan Korea cover story (2) | Dazed Korea cover (2 incl. solo), Hince campaign, L'Oréal Paris campaign | Elle Korea cover/story (2), Esquire Korea solo cover, L'Oréal Paris campaign | Newsen press portrait | 530 × 680 to 1295 × 862 / 1200 × 1554 |

## 4. Separate identity dossiers

### 4.1 Jay — Park Jong-seong (박종성) → Marshall Lee

**Observed across the ten curated images**

- **Face shape:** long, lean, strongly angular; squared jaw and compact cheek plane, not a soft oval. Most diagnostic in the Elle April 2025 cover and Vogue grass profile.
- **Brows/eyes:** thick, dark, straight brows sitting low over narrow, sharp, slightly upturned eyes. Under hard light or direct gaze he reads intense and slightly hooded; in softer light the eye line becomes cool and unreadable.
- **Nose/mouth:** straight, prominent nose with a clean profile; full lips with a defined cupid's bow and a naturally level/slightly pouty resting mouth.
- **Hair:** dark brown-black in every reference. Four usable states: (a) brushed-up/swept-back with exposed forehead and hairline (Elle 2025, Vogue beige), (b) slicked-back wet look with loose forehead strands (Vogue car), (c) loose sweat-tousled fringe (Vogue grass, airport), (d) warm longer fringe with gold jewellery (W Korea).
- **Build/posture:** athletic, broad shoulders, visibly strong bare arms in the Vogue car and Elle sleeveless images; tall long-coat line under the umbrella. He leans, folds forward, slouches and looks up from under the brows — relaxed, “too cool to try” physicality.
- **Expression:** default deadpan/appraising; dry humour and approachability surface in the green-polo airport smile.

**Strongest reference set:** [jay_07_elle_2025_cover.jpg](jay/jay_07_elle_2025_cover.jpg) (master face) + [jay_06_vogue_2026_multiview.jpg](jay/jay_06_vogue_2026_multiview.jpg) (four angles) + [jay_09_wkorea_2025_white_shirt.jpg](jay/jay_09_wkorea_2025_white_shirt.jpg) (soft fringe/jewellery) + [jay_02_vogue_2026_car_cover.jpg](jay/jay_02_vogue_2026_car_cover.jpg) / [jay_04_vogue_2026_bw_umbrella.jpg](jay/jay_04_vogue_2026_bw_umbrella.jpg) (build).

**Marshall Lee translation**

- Keep the face geometry and dark hairline; let the fringe become messier and more “night-time” for vampire Marshall, or keep the clean sweep for a more styled rock-star Marshall.
- Keep the shoulders and arms; cut the plaid shirt sleeveless or roll the sleeves so the athletic upper body remains readable. Avoid burying the frame under shapeless layers.
- Retain the dry side-eye, lowered gaze and hand-to-face/bored stage gestures; add a teasing half-smile and rock confidence rather than a permanent scowl.
- Do **not** add pointed ears, fangs or a guitar and call it identity: the likeness lives in Jay's brow–eye–jaw–lip relationship, not in the costume.

### 4.2 Sunghoon — Park Sung-hoon (박성훈) → Prince Gumball

**Observed across the ten curated images**

- **Face shape:** smooth oval to softly tapered, narrow rounded chin; clean but not squared jaw. Most diagnostic in the Elle cover, Dazed solo cover and bright Newsen/Hince frontals.
- **Brows/eyes:** thick, straight, dark brows over calm almond eyes. Soft and dreamy in beauty light; cool and focused under a lowered gaze in Dazed/L'Oréal 2024. Eye styling stays clean rather than smoky.
- **Nose/mouth/skin:** straight, refined moderate nose; full soft pink lips; very fair, even complexion in studio/campaign light. Small visible beauty marks (cheek/eye area) are subtle identifiers, not dark moles.
- **Hair:** dark in every downloaded file. States: (a) slick wet-look fringe with damp strands over the brow (Elle 2025), (b) lifted comma/curtain parting exposing some forehead (Esquire, Dazed, L'Oréal 2025, Newsen 2026), (c) softer, fuller wispy layer (Hince, Cosmopolitan 2023, Elle keyboard). No blonde file in this collection.
- **Build/posture:** tall, lean, long neck, sloping shoulders, long limbs; Dazed shows lean toned shoulders without Jay's heavier bulk. Upright, poised, often with a slight head tilt or controlled hand-to-face gesture. Even in leather or sleeveless clothing he reads curated and princely.
- **Expression:** serene, slightly aloof and self-possessed, with a hint of vanity; warmer and more ethereal in the champagne L'Oréal 2025 portrait; romantic/delicate in Cosmopolitan's white blouse.

**Strongest reference set:** [sunghoon_01_elle_2025_cover.jpg](sunghoon/sunghoon_01_elle_2025_cover.jpg) (sculpted hero) + [sunghoon_05_hince_2024_blue_closeup.jpg](sunghoon/sunghoon_05_hince_2024_blue_closeup.jpg) / [sunghoon_10_press_2026_closeup.jpg](sunghoon/sunghoon_10_press_2026_closeup.jpg) (clean frontals) + [sunghoon_04_esquire_2025_trench.jpg](sunghoon/sunghoon_04_esquire_2025_trench.jpg) (princely tailoring) + [sunghoon_07_cosmopolitan_2023_white.jpg](sunghoon/sunghoon_07_cosmopolitan_2023_white.jpg) (romantic blouse/jewellery).

**Prince Gumball translation**

- Build the silhouette from the classic cartoon: pink royal tunic with puff sleeves, structured high collar, blue jewel brooch, gold belt crest, crown, slim dark-pink trousers and plum shoes. Use the Esquire trench/shirt/tie image for fit, lapel discipline and upright bearing, and the Cosmopolitan white blouse/layered gold for a softer romantic variant.
- Hair: lift the front into princely volume and tint it bubblegum pink/rose; keep the natural dark hairline and a slightly damp or delineated edge so it still reads as hair, not a smooth helmet. Dark-haired Gumball using the Esquire/Newsen comma part is a valid lower-stylisation option.
- Palette: classic bubblegum pink, magenta, berry and plum dominate; small cyan/sky-blue jewel accents can pick up the Hince blue backdrop and blue compact, giving the costume a clean complementary accent.
- Expression: poised, slightly vain, composed and proper — not a rugged rocker and not a one-note sneering villain. The L'Oréal 2024 red portrait is the permitted “darker/commanding Gumball” edge.

## 5. Do-not-mix checklist

| Dimension | Jay (Marshall Lee) | Sunghoon (Prince Gumball) |
|---|---|---|
| Jaw / lower face | Angular, squared, lean | Smooth oval, softly tapered, rounded chin |
| Brows / eyes | Thick low straight brows; narrow sharp upward-tilted eyes | Straight dark brows; calm almond eyes, cleaner softer line |
| Skin read | Warm/neutral in most references; athletic | Fair/cool porcelain-like in studio and campaign light |
| Hair default | Brushed-up/swept-back or loose sweat-tousled dark fringe | Comma-parted lift or sleek wet-look fringe, more controlled volume |
| Physique | Athletic, broad, visibly strong arms | Tall, lean, long neck, refined sloping shoulders |
| Energy | Deadpan, swaggering, “too cool”, playful when unguarded | Composed, princely, image-conscious, quietly vain, romantic at softest |
| Crossover palette | Black, oxblood/red, charcoal, cool grey-blue, plaid, denim | Bubblegum pink, magenta, berry, plum, gold; cyan-blue jewel accents |
| Never do | Soften into Sunghoon's oval/princely look; lose the brows or shoulders | Harden into Jay's squared jaw/low heavy brow; render as generic vampire rocker |

**Practical guardrail:** keep the two faces in separate reference folders and separate prompt/reference slots. Do not average the two into a shared “ENHYPEN base mesh”. If a model blends identities, use only the person's own frontal master plus their mult-view / alternate-angle files, never the other member's sheet.

## 6. Evaluation of existing local references (not copied into the new folders)

These pre-existing files were inspected only to assess reuse value. They remain untouched outside `character-production/references/`.

| Existing file | What it is | Evaluation / provenance |
|---|---|---|
| `visual-direction/reference/source/jay.jpg` / `jay-portrait.jpg` | Clean studio frontal portrait stamped “2026 ENniversary”, grey backdrop, white shirt/tie, 1869 × 2243 | **High visual value for face layout**, but provenance stops at the visible stamp; no source URL/metadata in this folder. Use as local cross-check; verify agency/official release before external publication. |
| `visual-direction/reference/source/sunghoon.jpg` / `sunghoon-portrait.jpg` | Matching clean studio frontal portrait, 1869 × 2243 | Same caveat. Excellent for symmetric face proportions, but not added to the sourced manifests because no direct official URL was established here. |
| `adventure-time-3d/references/sheets/jay-reference-sheet.jpg` | 1800 × 1800 collage: clean studio portrait, blurry close-up, outdoor candid, full-body runway | Mixed quality/provenance; the blurry close-up is weak, outdoor/full-body frames are useful daily-life references. Not a primary source. |
| `adventure-time-3d/references/sheets/sunghoon-reference-sheet-hires.jpg` | 1800 × 1800 collage: clean studio portrait, two bow-tie formal-event crops, one **blonde** event look | Shows a hair-colour range absent from the downloaded set; event quality is decent but source URLs are unrecorded. The blonde look is optional styling, not the identity default. |
| `adventure-time-3d/references/people/hires/*` and `commons/*` | Predominantly Sunghoon Wikimedia/press images (220624 fan/press set, Jan 2026 PNGs) plus Kprofiles and mixed group files; `commons-urls.json` records Commons URLs for seven Sunghoon files | Useful as supplementary Sunghoon cross-checks, but only Sunghoon-heavy and metadata is incomplete for everything outside `commons-urls.json`. **No comparable Jay hi-res folder exists there.** Cannot substitute for this two-person sourced collection. |
| `adventure-time-3d/base-images/*` | Production/model outputs for Jay and Sunghoon | Not identity references — they are generated/edited baselines and must not be used as evidence of real facial facts. |
| `adventure-time-3d/references/marshall-lee.jpg`, `prince-gumball.jpg`, `marshall-cosplay.jpg`, `gumball-cosplay.jpg`, `canon/*.txt` | Cartoon screenshots, cosplay/shopping collage, Fandom text snapshots | Good **costume/silhouette** study only. Collages mix official-looking screenshots with generic retail product images and have no recorded URLs. Do not use them as real-person identity references. |

**Recommendation:** use the 20 new originals as the sourced identity spine, use the existing clean `visual-direction/reference/source` portraits only as local cross-checks, and keep the existing canon/cosplay material for costume design study.

## 7. Costume canon pointers

The pointers below come from the pre-existing local Adventure Time Wiki text snapshots [Marshall_Lee.txt](../../adventure-time-3d/references/canon/Marshall_Lee.txt) and [Prince_Gumball.txt](../../adventure-time-3d/references/canon/Prince_Gumball.txt), cross-checked against the local cartoon/cosplay collages viewed during this research. They describe the classic animated “Fionna and Cake” universe; adapt for a real-person crossover by keeping identity and costume decisions separate.

### 7.1 Marshall Lee — classic vampire/demon rocker canon

- **Body/fantasy cues:** grey-blue skin, messy black hair, pointed ears, two sharp canine fangs, a permanent bite mark on the neck; lean, rangy build, about a head taller than Fionna. He is a vampire/demon hybrid and musician in this version.
- **Signature outfit:** buttoned, long-sleeve **grey-and-red (rendered dark red/black) plaid shirt**, **blue cuffed jeans**, and **brownish-red and white low-top sneakers**. The local cosplay collage shows the plaid shirt buttoned high, dark cuffed denim and red high-top Converse, plus optional black nail polish/pale make-up.
- **Music/prop language:** electric guitar / axe-bass and rock “sign of the horns” attitude. Marshall is the performer; the guitar is a character prop, not a licence to replace his face with a generic rocker.
- **Darker/formal variant from canon notes:** black evening suit in “The Star”; sleeveless white shirt with black jacket and brown boots in “The Winter King”. Both are optional alternates after the plaid signature.
- **Fionna & Cake human version (alternate, not classic):** dark brown skin, locs, red jacket, white shirt, dark blue cuffed pants, dark-red high-top skate sneakers, black guitar case with punk stickers. Do **not** blend this human version's skin/hair with the classic vampire cues unless the production deliberately chooses the human continuity.

**Jay-specific costume adaptation:** keep the plaid open or sleeves rolled to read the athletic upper body; materials should feel worn, matte and nocturnal against Jay's warm-neutral skin. Grey-blue skin is optional and, if used, should remain translucent/desaturated rather than opaque corpse-grey. Let the characteristic brows and full lips remain readable through any vampire make-up. Hair: messy dark fringe rather than long wig or blonde colour.

### 7.2 Prince Gumball — classic Candy Kingdom prince canon

- **Body/fantasy cues:** bubblegum-pink skin, pink coiffed hair with visible pink eyebrows (eyes shown purple when enlarged), small **golden crown with a blue jewel**.
- **Signature outfit:** **hot-pink shirt/tunic with a purple top section**, **light-pink puffed sleeves** with magenta slits, **magenta under-sleeves with dark-pink cuffs**, a **large matching collar** with a **small blue jewel inside a gold crest**, and a **belt with a golden crest and blue-jewel buckle**.
- **Lower half:** dark-pink trousers with purple seams running down the sides, and indigo-violet dress shoes. Local cosplay collage shows pink high-collared tunic and matching trousers, a dark-purple/magenta under-sleeve, gold crown/brooch/belt with oval blue gems, pink wig, lavender/berry suede boots.
- **Royal/formal variant:** a **red-and-white ermine cape** over the usual dark-pink regal outfit appears in a “Prismo the Wishmaster” flashback.
- **Personality cues from the canon notes:** beloved ruler of the Candy Kingdom, proper, intelligent, fascinated by baking/cooking, a little less commanding than Princess Bubblegum and more image-conscious/self-important; “full of himself” is a useful Gumball note.
- **Fionna & Cake human “Gary Prince” version (alternate):** peach skin, natural red hair dyed pink, pale-yellow turtleneck, teal apron, white dress pants, magenta socks, brown dress shoes; barista/pastry chef and baker. This is a separate continuity, not the royal tunic canon.

**Sunghoon-specific costume adaptation:** use the classic hot-pink/purple/gold/blue-jewel costume as the primary royal silhouette, tailored close to the lean upright torso shown in the Esquire/Elle references. Puff sleeves should have real volume and crisp structure, not dissolve into a featureless pink dress. Keep a visible gold crown and blue brooch/buckle as focal points. The red-and-white ermine cape is a strong “court portrait” upgrade if a more majestic Gumball is wanted. For a softer “romantic prince” pass, translate the Cosmopolitan white blouse and L'Oréal gold silk into champagne/gold-pink fabric with high collar and jewellery, still retaining the blue-jewel accents.

**Pair composition:** put Marshall's oxblood/black plaid, grey-blue skin treatment and dark messy hair against Gumball's bubblegum pink, gold and cyan jewels. Their costume chromas should be complementary opposites; their faces must remain the two distinct real people documented here.

## 8. Caveats, rights and next steps

- **Resolution:** no delivered file is larger than 1554 px on its long edge. Several reposts are 530–700 px wide. They are good screen references, not print-ready or ideal for high-frequency skin-detail projection. No upscaling was applied in the originals.
- **Original licensing:** all primary images remain © their publishers/photographers (Elle Korea, Vogue Korea, W Korea, Dazed Korea, Esquire Korea, Hince, L'Oréal Paris, Newsen, Star Today, Sports Seoul, MoneyWeek, MK Sports, News1, Poctan, Weddings 21 and others as listed per file). They are included for study; obtain permission/licence and proper high-res files before publication or commercial use.
- **Missing coverage:** no agency-published high-resolution concept photos or solo Jay brand campaign were captured in this timebox; no blonde Sunghoon look was downloaded (only the pre-existing local sheet has one). A follow-up pass could seek BELIFT LAB press assets and original magazine buy/tear sheets if 2000 px+ files are required.
- **Verification artifacts:** Staged candidates (including group/duet photos of other ENHYPEN members) were deleted after the final copies were validated. Only the numbered files in `jay/` and `sunghoon/` are curated identity references; the two `official_belift_profile.jpg` files are ID checks only.
- **Reproduce/validate:** `_research/grab_articles.py` + `_research/build_assets.py` document how candidates were fetched and curated (they require re-downloading staging first); `_research/validate_final.py` re-opens every final image and checks manifest hashes/dimensions without needing staging. Its latest output is in `_research/validation_report.json`.
