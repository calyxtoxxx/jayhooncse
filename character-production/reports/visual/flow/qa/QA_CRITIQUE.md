# Visual QA critique — Flow-derived Hunyuan r384 candidates

**Scope:** visual review of the two primary r384 flow-projected GLBs against the original procedural previews and the approved Flow references.
**QA date:** 2026-12-22
**Reviewer:** visual-qa
**Overall verdict:** **Not ready for a production turnaround or close-up use.** Both candidates are a clear improvement over the procedural build in the front view, but neither holds up at three-quarter or profile. Sunghoon's front is the strongest single view of the set.

## Deliverables

| Plate | Jay | Sunghoon |
|---|---|---|
| Before / after, full body | [qa_jay_before_after.png](qa_jay_before_after.png) | [qa_sunghoon_before_after.png](qa_sunghoon_before_after.png) |
| Four-view turnaround (textured) | [qa_jay_turnaround_4view.png](qa_jay_turnaround_4view.png) | [qa_sunghoon_turnaround_4view.png](qa_sunghoon_turnaround_4view.png) |
| Defect evidence closeups | [qa_jay_detail_evidence.png](qa_jay_detail_evidence.png) | [qa_sunghoon_detail_evidence.png](qa_sunghoon_detail_evidence.png) |
| Machine-readable critique | `QA_CRITIQUE.json` | `QA_CRITIQUE.json` |
| Plate provenance | `qa_plate_manifest.json` | `qa_plate_manifest.json` |

Raw 1400 px renders, closeups and renderer logs are in [`renders/`](renders/). The plates were built by `character-production/tools/flow_qa/make_qa_plates.py`.

## Evidence and method

- **BEFORE = original files, unmodified:** `character-production/model/out/preview_jay_beauty.png` and `character-production/model/out/preview_sunghoon_final_full.png`. These are posed/staged procedural previews with different lighting, framing and pose from AFTER; the before/after is a progress comparison, not a controlled A/B render test.
- **AFTER = fresh renders of the exact primary target files:**
  - `character-production/reconstruction/work/flow_base/jay_flow_r384_d90k_flow4096.glb`
  - `character-production/reconstruction/work/flow_base/sunghoon_flow_r384_d80k_flow4096.glb`
- All AFTER views were rendered with `character-production/reconstruction/render_glb.py` (moderngl, `--el 5`, `--size 1400`, azimuth 0° / 45° / 90° / 180°; `--clay` for the geometry-only checks). Zoomed inspection renders used `--zoom 2.8–3.2` and `--y-center` around head or hands. The renderer's fixed camera shows the whole normalized figure small in frame; the plates crop to that figure.
- **Disclosure:** AFTER renders received a uniform ×1.28 brightness lift for legibility only, then resizing. No retouching, inpainting, compositing of reference imagery or geometry edits. BEFORE files were not adjusted. Clay mode replaces the texture with neutral grey to separate mesh defects from texture-projection defects.
- **References consulted (not shown in the plates):** `character-production/flow-output/selected/jay_front_approved.jpg`, `jay_threequarter_approved.jpg`, `sunghoon_front_approved.jpg`, `sunghoon_threequarter_approved.jpg`; full manifest in `flow-output/selected/manifest.json`.
- The optional Jay face-enhanced variant (`reconstruction/work/jay_texture/jay_flow_r384_face_final.glb`) was **not** used; every AFTER image here is the primary r384 `flow4096` target so the critique stays tied to the named deliverable.

## Jay — `jay_flow_r384_d90k_flow4096.glb`

**Verdict: not ready for turnaround. Front-facing hero view only, with visible edge artifacts. Side and three-quarter fail.**

### What passes
- **Front silhouette and proportions:** the full-body front render reads immediately as the approved Jay: slim standing figure, hands at sides, guitar carried on the back with neck and headstock over the screen-right shoulder.
- **Front face:** eyes, brows, nose, lips, earrings and centre-parted black hair read clearly; likeness is credible at full-body distance and survives a head closeup better than any other view.
- **Costume read:** red/black plaid shirt, buttons, collar, rolled sleeves, crossbody strap, denim with cuffs and red lace-up boots are all recognisable with plausible material/pattern placement on the front. Back torso plaid, strap crossing and red guitar body with pickups/strings are readable at distance.
- **Base geometry is smooth:** clay front and clay three-quarter show clean shoulder, torso, sleeve and leg forms; the visible rear-head "halo" is not spiky geometry.

### Defects observed in inspected renders
| # | Severity | View(s) | Observation | Where it comes from |
|---|---|---|---|---|
| J1 | **Critical** | Side (az 90°), also three-quarter | **Double profile / displaced back projection.** Two noses/chins and two hair outlines appear side by side, a second collar/shirt front overlaps the true profile, and a dark rear-head lobe with ear-like form sits behind. Clay side shows one clean profile, so this is texture projection, not duplicate mesh. | Texture projection / matte alignment; not geometry duplication |
| J2 | **High** | Three-quarter, side | **Rear-head shell and hair halo.** The crown and back of the head break into flat dark patches, jagged torn holes, pale skin-toned blobs and a horizontal smear that runs into the ear/cheek. A dark shell extends onto the collar. Clay three-quarter is smooth, confirming these are texture-projection tears rather than sculpted spikes. | Texture projection (rear/side views) |
| J3 | **High** | Back | **Guitar headstock and upper neck turn into black/confetti.** The red headstock and tuning pegs that read in front are dark, blocky and unreadable from the back; the strap/guitar strings carry red ghost lines. | Back matte / texture assignment on guitar |
| J4 | **High** | Back, three-quarter, side | **Detached sleeve / arm ribbon.** On the screen-right side a red-black plaid band curls away from the forearm and splits into jagged fragments; a second thin dark sliver trails beside the other sleeve and near the hip. Present as a cut-out sheet in the back closeup. | Texture/alpha fringe or matte island from side/back projection |
| J5 | **Medium–High** | Front, three-quarter (hands) | **Fused, mitten-like fingers and hand bleed.** Clay shows the finger mass is largely fused: thumb separates by a loop, remaining fingers are short fused stubs. In textured front the screen-left hand picks up red guitar texture between the fingers and its contour merges with the guitar body; right-hand fingers are likewise under-separated. | Geometry limitation (fused fingers) plus texture bleed |
| J6 | **Medium** | Front closeup, three-quarter | **Face seams and hairline edge noise.** A thin vertical seam runs down nose/philtrum/chin with a wavy skin-tone boundary; several pale slivers appear inside the hair at the hairline, and the outer hair silhouette has a dark fringe/halo against the background. | Texture seams / front-back projection boundary |
| J7 | **Medium** | Three-quarter, back | **Costume edge bleed.** Plaid texture wraps over the sleeve seam as a doubled dark band; blue/beige noise appears at the trouser hems; boots are soft and partially lose the lace/sole detail seen in front. | Texture projection on grazing surfaces |
| J8 | **Low** | Front, back | The hip-level guitar edge on the screen-left reads as a dark, low-detail cutout; the strap and guitar body overlap the hip less cleanly than in the approved front reference. | Occlusion / projected texture softness |

## Sunghoon — `sunghoon_flow_r384_d80k_flow4096.glb`

**Verdict: not ready for turnaround. The front view is the strongest of all four character-facing views reviewed and is usable only as a small hero image; three-quarter and side expose serious texture tearing and the profile loses the staff entirely.**

### What passes
- **Front is the best view of the set.** The face is recognisable and well composed at full-body distance; centre-parted hair, crown silhouette with blue cabochons, high collar, magenta/gold doublet with embroidery, puffed sleeves, sash/tailcoat, trousers and purple cuffs all read clearly and match the approved front's identity, palette and pose.
- **Front silhouette and key props:** crown, doublet flare, boots and the held star staff are present in the correct overall arrangement; the staff hand and waist hand read as hands at full-body scale.
- **Back view reads at distance:** back of the crown, hair, embroidered yoke, coat tails, split trousers, boots and the star staff behind the shoulder are all recognisable.
- **Clay geometry is coherent from the front and back:** a single clean front silhouette, sculpted face and hair mass, readable crown points. There are no spiky hair spikes; most extreme dark halos are textured-only.
- **Colour/pattern placement** on the front costume is strong: gold scrollwork tracks the collar, chest and hems, pink satin sleeves contrast correctly, purple boot cuffs sit at the right height.

### Defects observed in inspected renders
| # | Severity | View(s) | Observation | Where it comes from |
|---|---|---|---|---|
| S1 | **Critical** | Side (az 90°), staff absent | **Staff disappears in profile.** Neither the gold shaft nor the star head is visible in the textured or clay side renders. It is either too thin in depth or fully occluded by the body, so the silhouette lacks the character's signature prop. | Geometry/thickness or pose placement (clay confirms it is not only a texture issue) |
| S2 | **Critical** | Side (az 90°), three-quarter | **Torn rear skull / neck / shoulder puff.** Side closeup shows jagged black holes and pink/white streak shards through the back of the crown, rear hair/nape and the near shoulder puff; the sleeve reads as smeared stripes. In three-quarter a second ear, cheek and hair layer appears behind the true head, and the puff sleeve shows a flattened second lobe. Clay side/three-quarter is a single smooth silhouette, so this is projection texture, not extra mesh. | Texture projection / back-view misalignment |
| S3 | **High** | Front, three-quarter | **Staff topper fringe / missing filigree.** In textured front the star is surrounded by jagged black petals and magenta/cream shards; the open gold cage shown in the approved reference collapses to dark chunks. Clay reveals the cause in part: the modelled topper is a solid thick star plate with two loops, not an open filigree cage. | Geometry simplification plus texture fringe |
| S4 | **High** | Front, three-quarter | **Ghost sheet between staff and shoulder.** A striped pink/gold/magenta triangular sheet hangs from the screen-left collar across the armpit and down beside the staff hand; in the three-quarter closeup the inner arm is partly filled by this flap, and a pink strip runs down beside the shaft to the staff foot. This is the clearest single artifact in the otherwise good front view. | Matte/alpha ghost from projection views (cloth or staff edge mis-assigned) |
| S5 | **Medium–High** | Front, back | **Fused finger masses.** Clay front shows the staff hand as a wrapped cylinder with shallow finger grooves rather than four separated fingers; the waist hand is a fused lump with a thumb ridge and one long crease, not clearly readable knuckles. At full-body distance the pose still reads as gripping and resting. | Geometry resolution (clay-confirmed) |
| S6 | **Medium** | Front closeup, three-quarter | **Face/crown edge artifacts.** Faint dark seam down one cheek, thin dark hair fringe against background, crown points partly eaten by dark texture on their edges; gold trim on the right shoulder breaks into small triangles in three-quarter. | Texture projection / edge bleed |
| S7 | **Medium** | Back | **Pink ghost ribbon beside staff shaft at lower right**, small dark/bright stair-stepped artifacts on boot cuffs and trouser hems. Otherwise the back is the second-best view. | Texture projection / matte edge |
| S8 | **Low–Medium** | Three-quarter, side | Boot toes and soles are blocky and merge into the dark ground shadow; the heel loses the defined gold trim visible in the approved reference. | Render/texture and mesh simplification |

## Comparison with the approved Flow references

- **Jay:** the candidate captures the approved front's identity, plaid shirt, crossbody strap, guitar on back, jeans and boots. It is not pixel-faithful: the approved reference has a cleaner hair silhouette, crisp fingers, detailed guitar headstock hardware and a fully readable guitar body edge; the candidate loses these at closer range and breaks down completely away from the front. The approved three-quarter reference has a slightly different stance and no garment tears; the candidate's three-quarter rear-head tears are absent from the concept and are projection artifacts, not design features.
- **Sunghoon:** the front is close in pose, palette, costume layout and face to the approved front/three-quarter targets. Differences visible in the inspected images: the approved star is crisp open filigree with a bright blue core, whereas the candidate's star is smaller, dark and fringed; the approved doublet has cleaner gold scrollwork, separated fingers and a smooth shoulder silhouette. The candidate's side and rear do not match the approved-quality bar.
- Neither candidate reproduces reference-level material response: the QA renderer is a simple texture × directional-light shader without PBR, shadows or authored lighting, so some darkness and flatness is attributable to the preview tool, not necessarily the GLB in a proper engine. The geometric and projection artifacts listed above are visible in clay or in textures independent of lighting and are therefore not excused by the renderer.

## Recommended next actions (in priority order)

1. **Do not ship the r384 flow4096 candidates as final turnarounds.** Use only front-facing views for interim material and label them as iterative.
2. **Re-project or repaint side/back texture regions** for Jay's head, guitar headstock and sleeves, and Sunghoon's rear head, puff sleeve, staff topper and armpit ghost sheet. The clay silhouettes are largely fine, so projection cleanup yields the largest gain.
3. **Rebuild the staff** for Sunghoon with real depth/thickness (and open, separated star/cage elements) so it survives profile and three-quarter views; alternatively re-pose it clear of the body if occlusion is the cause.
4. **Hand geometry/retexture:** separate Jay's and Sunghoon's fingers or reduce close-up expectations; specifically remove the red guitar bleed from Jay's screen-left hand.
5. **Re-render turnaround in an engine with proper PBR/HDRI lighting** before making final quality claims; these QA renders are a defect-finding tool, not beauty comps.

## Limitations of this QA

- Only static rest-pose renders were evaluated. No rig, animation, collision, topology/manifold or UV-utilization checks were performed here; the target GLBs are single static textured meshes per the provided metadata.
- Judgments are based on the images listed above and rendered at 1400 px square; very fine sub-pixel texture seams may be under-represented.
- BEFORE and AFTER are not lighting-, pose- or camera-matched. Before/after plates demonstrate progress in character concept and readability, not an isolated delta of mesh quality.
