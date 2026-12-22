# Flow-derived character production report

Date: 2026-12-22. Scope: the existing Jay / Marshall Lee and Sunghoon / Prince Gumball character productions.

## Bottom line

The old procedural figures were a blockout, not a likeness. Both characters are now built from the **approved Flow front images** through the existing local **Hunyuan3D-2 mini r384** reconstructions, retextured from the approved Flow front/back/side views, with calibrated face detail from the approved close-ups. They are rigged, have named clips and facial morphs, and are installed and working in the runtime.

**This is a major visible upgrade, but it is not a fully passed professional quality gate.** The front/portrait views are strong enough for the stage; multi-angle turnarounds and close-ups still expose texture-projection and fused-shell geometry defects (details below). Static validation and browser tests passed; they do not erase those visual limitations.

## What existed before

- Approved Flow turnarounds and close-ups for both characters in `flow-output/selected/`.
- Local Hunyuan mini-turbo r384 raw reconstructions and earlier r256 projected drafts in `reconstruction/`.
- Old procedural rigged figures in `model/out/` and `runtime/assets/models/` — 182k/248k triangles with working clips and morphs, but visually a crude toy-like likeness.
- Runtime Three.js studio with chat, speech, camera presets, gestures and a Jay stability restriction that quarantined most native clips.

## What was built

| | Jay / Marshall Lee | Sunghoon / Prince Gumball |
|---|---|---|
| Visual base | Flow front → Hunyuan mini-turbo r384, quadric-decimated | same pipeline |
| Editable source | [`jay_flow.blend`](../flow-production/jay/jay_flow.blend) | [`sunghoon_flow.blend`](../flow-production/sunghoon/sunghoon_flow.blend) |
| Runtime/export GLB | [`jay_flow.glb`](../flow-production/jay/jay_flow.glb) | [`sunghoon_flow.glb`](../flow-production/sunghoon/sunghoon_flow.glb) |
| Authored vertices / triangles | 60,211 / 96,602 | 49,093 / 81,434 |
| Skeleton | 53 joints (`Jay_Flow_Armature`) | 54 joints (`Sunghoon_Flow_Rig`) |
| Native clips | 13: Idle, Walk, Run, Talk, Wave, Point, Shrug, Nod, ShakeHead, Laugh, Surprise, Sit, Guitar | 12: Idle, Walk, Run, Talk, Wave, Point, Shrug, Nod, ShakeHead, Laugh, Surprise, Sit |
| Facial morphs | exactly baseline 24 | exactly baseline 24 |
| Texture | one embedded 4096² PBR base-colour atlas | one embedded 4096² PBR base-colour atlas |
| Final GLB SHA-256 | `ee504e88172e27bbf3fae1a5a1211831e312a676b708a59ca197c42d264b2928` | `303ecaad25eed7ce09835e1fecca5ff934d3265ed9e9520b1dfe3675d2e6e438` |

Both native projects and GLBs are also published in `model/out/`. Original procedural files remain in `archive/pre-elite-baseline/`.

### Jay

- r384 reconstructed silhouette, hair, plaid shirt, jeans, boots, back-carried guitar and strap; decimated 25% for a cleaner 4096 atlas.
- Flow close-up face registered to the approved front (ECC affine) and projected into a feathered skin polygon; new 4096 albedo embedded in the GLB.
- 53-bone rig fitted to the reconstructed stance. 479 connected gear islands (18,783 vertices) are hard-bound to `prop_guitar` under `chest`; arms exclude gear. `prop_guitar` is held rigid to the chest in every clip.
- Shoulder-safe animation pass: Wave, Point, Shrug, Run, Surprise and Guitar cap shoulder rotation and carry the gesture with elbow/wrist/torso motion, eliminating the large plaid fans and guitar warping seen in the first rig pass. Wave remains a low-hand wave; Sit is a stylised crouch because the reconstruction has no chair.
- Morphs are regional surface displacements authored on the fused reconstructed mesh. Blink really closes the painted lids; smile/brows/gaze/jaw/visemes move real vertices. They are not separate eyeball, eyelid, tooth or tongue controls.

### Sunghoon

- r384 reconstruction carries crown, high-collar magenta/gold brocade doublet, puff sleeves, trousers, boots and star scepter; decimated 26% for the 4096 atlas.
- SIFT/RANSAC registration of the approved close-up's main face ROI, then feathered projection of face/upper-neck skin into the primary Flow-projected texture.
- 54-bone rig fitted to the posed rest stance, custom region-aware smooth weights, all vertices normalised with at most four influences. `prop_scepter` is under `hand.R`; `prop_crown` is under `head`.
- The shell is fused at the sleeves/grips, so arm elevation could not be skinned without tearing. Arm/hand/finger chains are restored in every clip; torso/neck/head/pelvis/leg motion carries 12 native clips. Wave/Point/Shrug/Talk are therefore subtle, and Sit reads as a lowered crouch/semi-seat.
- Exactly the 24 baseline facial morphs are exported; the ARKit-alias experiment was withheld because it over-drove the runtime expressions.

## Tooling actually used

Blender 5.3.1 (background Python, Cycles inspection renders), local Hunyuan3D-2 mini-turbo r384 weights, PyTorch/CUDA in the existing isolated reconstruction venvs, xatlas + custom barycentric Flow projection, OpenCV/SIFT/ECC face registration, Pillow, Three.js runtime in headless Edge via Playwright, and the new Flow runtime validator/stager. No new concept images or unrelated characters were generated.

## Texture iterations

Naive r384 2048 projection produced dark chart-border speckle. The delivered path uses a 4096 atlas on a decimated r384 mesh, then face enhancements registered to the approved close-ups. Several wrap/front-only/inpainting variants were tested and rejected because they produced beige fallback patches, grounded/striped sides or broken staff silhouettes. Remaining side/back projection defects are documented rather than hidden.

## Validation and runtime integration

- **Static contract** (`tools/validate_flow_runtime.py` full profile, installed assets): Jay PASS, 0 errors / 0 warnings; Sunghoon PASS, 0 errors / 1 warning (optional recommended `Guitar` absent). Static reports are under `flow-production/{jay,sunghoon}/` and `reports/runtime/`.
- **Asset validator tests**: 23/23 validator tests and 18/18 staging/rollback tests passed in temp copies.
- **Staged install**: both final GLBs installed atomically with SHA-256 verification via `tools/stage_flow_runtime.py`; backup state is in `runtime_backups/`. The runtime serves with `no-store`, so reload picks up the new assets.
- **Runtime policy changes**: lifted the legacy Jay clip quarantine now that the rebuilt rig passes animation QA; disabled the legacy procedural bone overlay on the fused Flow shells (it sheared faces/torsos); added an expression-only gain of 0.32 for Sunghoon while keeping visemes/blink at full strength; updated generic safe-mode UI copy and stale QA expectations.
- **Final full browser QA on the running project runtime**: **57 passed, 0 failed, 0 console errors**. Covers both GLB loads, 13/12 canonical clips, morph response for every expression, visemes + jaw movement, real TTS speaking pipeline, camera orbit/zoom/presets, Wave/Shrug/Guitar/Walk/Run/Sit/Stand, text chat/duet/stop, diagnostics. Evidence: [`final runtime QA report`](runtime/final_flow/report.json) and [`full QA log`](runtime/final_flow/full_qa.out.txt).

## Visual evidence

- Runtime screenshots: archived copies in [`reports/runtime/final_flow/`](runtime/final_flow/report.json) — `01-initial.png`, `02-jay-portrait.png`, `04-sunghoon-portrait-happy.png`, `05-gesture-wave.png`, `10-walk-together.png`, `12-jay-sit.png`, `15-let-them-talk.png`.
- Before/after and four-view plates, raw renders and defect critique: [`reports/visual/flow/qa/`](visual/flow/qa/QA_CRITIQUE.md). Note: the QA plates were deliberately tied to the primary texture; the delivered rigs additionally use the face-enhanced texture.
- Jay face-texture comparison: `reports/visual/flow/jay-texture/compare_face_base_vs_facev2.png`; rig pose/morph sheets: `reports/visual/flow/jay/{pose_contact_sheet,facial_morph_keyposes,wide_qa_contact_sheet}.png`.
- Sunghoon rig sheets: `reports/visual/flow/sunghoon-rig/{sheet_poses_13clips,sheet_morphs_single,sheet_expressions_runtime}.png`; face comparison: `reports/visual/flow/sunghoon/face_final_*.png`.
- Blender Cycles inspection renders of the delivered Jay rig: `reports/visual/flow/jay/final_cycles/final_jay_*.png` (front, three-quarter, side, back, face, hair, clothing, hands, accessories, clay, wire).

## Defects found and corrected during iteration

- Removed the toy-like procedural base from the visual result; both runtime models are now Flow-derived.
- Fixed the critical runtime expression overdrive on Jay by exporting only the 24 validated morph targets (withheld 33 ARKit aliases).
- Fixed Sunghoon's applied-but-not-fitted arm weights enough for rest and torso motion, then locked the contaminated arms rather than shipping tears; corrected the earlier 53-channel overdrive risk.
- Corrected catastrophic raised-arm plaid/guitar distortion in Jay with gear hard-binding, rigid prop motion and shoulder-safe gesture clips.
- Prevented runtime procedural overlay from shearing the fused shells and exploding Sunghoon's fallback actions.
- Removed unmapped `Regal`, centred Sunghoon's exported geometry, and fixed stale runtime QA thresholds/subtitle/stop assumptions.

## Remaining limitations (not passed)

1. **Texture projection on non-front views.** Flow turnarounds are not calibrated to the predicted 3D surface. Side/back views can show doubled profiles, dark/marbled fringes, beige fallback patches and a ghost sheet beside Sunghoon's staff. Front and portrait camera views used by the stage are much cleaner.
2. **Fused reconstruction geometry.** Fingers are partly fused; Jay's screen-left hand picks up red guitar bleed; Sunghoon's grip/waist hands lack separated digits. The staff star/cage is a simplified solid shape and is weak or invisible in strict profile.
3. **Deformation is constrained by the fused shell.** Jay has only minor underarm/cuff bunching in low Wave and a kneeling/crouch Sit. Sunghoon's arms are locked, so Wave/Point/Shrug/Talk are subtle; Sit is a crouch. No IK foot locking; Run/Walk are stylised cycles.
4. **Facial controls are approximations.** No separate eyes/teeth/tongue; blink/lip/viseme motion shears surface texture slightly. Sunghoon expression sets are softened; many ARKit-style weights requested by `config.js` are intentionally absent.
5. **Procedural-only fallbacks are visual no-ops on the body.** Cross arms, Dance, Think and Sunghoon Guitar provide only whole-avatar reaction under the new policy; their buttons remain functional state cues, not convincing arm poses.
6. **Materials are a single PBR base-colour texture**, metallic 0 / roughness 0.85, not authored metal/cloth/skin PBR separation. The original approved Flow images embed their lighting.
7. **No cloth, hair or accessory simulation was executed.** No authored hair-card rig, separable garment topology or collision setup exists on these single fused shells, so claiming a simulation would be theatre. Only authored animation and runtime whole-avatar secondary motion are present.
8. **Quality gate verdict:** substantially improved recognizable front-facing character assets; **not** a professional multi-angle turnaround or close-up-ready production asset. Further work requires better multi-view geometry/reconstruction (or real sculpt/retopo), calibrated re-projection/repaint, separated hands and rig-safe garments.

## Rollback

- Runtime models: `python character-production/tools/stage_flow_runtime.py rollback --backup models-20261222-110500-stage` (earlier/pre-Flow backup; use `stage_flow_runtime.py list` for available snapshots).
- Legacy source/models: copied unchanged in `archive/pre-elite-baseline/`.
- Runtime JS pre-Flow snapshots: `runtime_backups/pre-flow-js/` (character.js, main.js, full.mjs); `morphs.js` change is limited to `expressionGain` default and one multiplication.
