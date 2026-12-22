# Sunghoon Flow rig — production report

Status: **PASS (runtime full profile, 0 errors / 1 warning)**
Final GLB SHA-256: `303ecaad25eed7ce09835e1fecca5ff934d3265ed9e9520b1dfe3675d2e6e438` (18,317,404 bytes).

**Runtime QA resolution (final):** this hash is installed live and accepted by runtime QA. Earlier live-runtime expression tearing / procedural "wings" were traced to the runtime's legacy character-space bone overlay (`allowPoseOverlay`) layering chest/head/arm rotations on this fused Flow shell — not to the 24 baseline morph deltas (max happy displacement 0.0087 m, localised to the face; offline morph-only renders are clean, while adding the overlay ops to the same bake reproduces the tear). Lead disabled `allowPoseOverlay` in the runtime; runtime QA re-previewed 303ecaad and confirmed all sampled expressions hold together, whole-avatar fallback actions no longer explode, and Sit reads as a lowered seated/crouch pose. No rig/morph changes were made after that acceptance. A clean rebuild from the current source into a scratch directory reproduces the identical GLB SHA-256 above.

## Artifacts

| Artifact | Path / notes |
|---|---|
| Rigged, morph-animated Blender scene | `character-production/flow-production/sunghoon/sunghoon_flow.blend` (21,328,086 B) |
| Runtime GLB (textured, 12 clips, 24 morphs) | `character-production/flow-production/sunghoon/sunghoon_flow.glb` (18,317,404 B) |
| Reproducible build | `character-production/flow-production/sunghoon/build_sunghoon_flow.py` + `rigdef.py`, `skinweights.py`, `morphs.py`, `posing.py`, `animations.py` |
| Build report | `flow-production/sunghoon/build_report.json` (copy here) |
| Runtime validator report | `flow-production/sunghoon/reports/glb_validation.json` + `validator.log` (copies here) |
| Structural validator | `flow-production/sunghoon/reports/glb_structure.json` + `.log` (copies here) |
| QA renders / sheets | this directory (`sheet_poses_13clips.png`, `sheet_morphs_single.png`, `sheet_expressions_runtime.png`, `sheet_pose_extras.png`, plus individual PNGs) |

Texture source: `character-production/reconstruction/work/sunghoon_texture/sunghoon_flow_r384_face_final.glb` (16,092,292 B, SHA-256 `6823f9bf74c8878d19671bf5107a2ca4adf39979abe11f13b6a40b4fc202451a`), built from the approved Flow image. Primary 4096 reprojection at `reconstruction/work/flow_base/sunghoon_flow_r384_d80k_flow4096.glb` was also inspected and can be substituted with `-- --glb <path>`.

## Geometry / material

- 49,093 Blender vertices / 81,434 triangles (GLB export: 81,434 tris, 49,112 vertices after glTF splits), one skinned primitive, one material `sunghoon_flow_r384_face_final_flow_projection_albedo` with one embedded 4096² albedo texture (UVMap, normals preserved).
- Rest height 1.9952 m; Blender bounds X ±0.4294, Y −0.2053..0.1863, Z −0.0003..1.9949 (feet on ground, bbox X centred after +0.07336 m recentre of mesh + shape keys + rest bones).
- No duplicate/unskinned meshes; one armature root.

## Rig

- 54 bones: `root` (non-deform), `pelvis`, `spine`, `chest`, `neck`, `head`, `prop_crown`, `prop_scepter`, plus per-side clavicle, upper_arm, forearm, hand, 5 fingers × 3 phalanges (L/R), thigh, shin, foot, toe (L/R). Fitted to the approved Flow film pose (not a T-pose).
- 53 deform vertex groups; all weights finite and normalised (sum 1.0), max 4 influences (34,016 verts ×1, 8,471 ×2, 5,425 ×3, 1,181 ×4).
- Blender's automatic bone-heat produced empty groups on the fused shell, so weights are a custom region-aware solver: torso/neck/head z-ramps, joint-gated axial chains for arms/legs, skin-separated hand/finger partition by finger bands and phalanges, graph-cut prop weights for the scepter (4,343 verts; grip core 1,696 verts kept with the hand) and crown cap (2,948 verts).
- All 17 runtime bone roles resolve; `prop_scepter` parent = `hand.R`, `prop_crown` parent = `head`; both are skin joints with skinned vertices.

## Clips (24 fps, in-place, 162 channels = 54 joints × T/R/S)

Export contains the 12 runtime-addressed clips; `Regal` remains only in the `.blend` as a reference/extra action and is excluded from the GLB per integration directive.

| Clip | Frames | Runtime duration (s) | Loop seam (rad) | Root motion |
|---|---|---|---|---|
| Idle | 1–49 | 2.042 | 0.0009 | 0 |
| Laugh | 1–25 | 1.042 | one-shot | 0 |
| Nod | 1–31 | 1.292 | one-shot | 0 |
| Point | 1–47 | 1.958 | one-shot | 0 |
| Run | 1–17 | 0.708 | 0.0007 | 0 |
| ShakeHead | 1–35 | 1.458 | one-shot | 0 |
| Shrug | 1–28 | 1.167 | one-shot | 0 |
| Sit | 1–92 | 3.833 | one-shot | 0 |
| Surprise | 1–31 | 1.292 | one-shot | 0 |
| Talk | 1–49 | 2.042 | 0.0007 | 0 |
| Walk | 1–25 | 1.042 | 0.0007 | 0 |
| Wave | 1–53 | 2.208 | one-shot | 0 |

Every exported clip carries all 162 joint TRS tracks (validator: missingJointTracks = 0, zero root range/net). All are keyframed with world-axis rotations in `posing.py`.

## Facial morph targets (24 baseline only)

`blink, happy, sad, angry, surprised, smile, frown, jawOpen, mouthWide, mouthRound, mouthPucker, mouthSmile, eyebrowsUp, eyebrowsDown, eyesLeft, eyesRight, lookUp, lookDown, viseme_AA, viseme_E, viseme_I, viseme_O, viseme_U, viseme_rest`.

- GLB `extras.targetNames` verified by both validators; 24 raw names, 24 canonical channels (52 earlier alias channels removed).
- 23 targets have non-zero regional deltas (max displacement 0.0025–0.0201 m; 23–1,434 vertices moved); `viseme_rest` is intentionally the zero/neutral target.
- Amplitudes are calmed for additive runtime expressions: baseline expression keys authored at 0.42×, mouth keys at 0.50×, brow/eye keys at 0.65×, then runtime-weighted composites were rendered and inspected.
- ARKit-style alias targets requested earlier (`relaxed, joy, mouthSmileLeft/Right, cheekSquint*, eyeSquint*, browInnerUp, sorrow, mouthFrown*, eyeLookDown*, mouthShrugLower, mouthLowerDown*, anger, browDown*, noseSneer*, surprise, eyeWide*, browOuterUp*, mouthFunnel, playful, mouthDimpleLeft`) were implemented in `morphs.py` but are **withheld from export** after lead/runtime-QA confirmed additive runtime overdrive/tearing when both naming families are present.

Validator expression resolution against raw channel keys: neutral 0/2, happy 4/12, sad 5/15, angry 5/15, surprised 5/13, playful 4/11. Remaining config keys in each expression are the withheld ARKit aliases (or `viseme_rest`/`relaxed` in neutral). Every expression still drives real baseline channels: happy {happy, smile, mouthSmile, eyebrowsUp}; sad {sad, frown, lookDown, mouthRound, eyebrowsUp}; angry {angry, frown, jawOpen, eyebrowsDown, mouthPucker}; surprised {surprised, jawOpen, mouthRound, mouthWide, eyebrowsUp}; playful {happy, smile, mouthSmile, eyebrowsUp}. Viseme coverage: AA 2/4, E 3/3, I 4/7, O 3/4, U 4/5 weights present; optional PP/FF/TH/DD/KK/CH/SS/NN/RR have no dedicated targets and fall back to `jawOpen`.

## Validation

- `validate_flow_runtime.py sunghoon_flow.glb --character sunghoon --profile full` → **PASS, 0 errors, 1 warning**. Only warning: recommended optional `Guitar` clip absent (not required; no guitar prop). Info notes: optional jaw bone absent, optional richer visemes absent.
- `validate_glb.py sunghoon_flow.glb` → exit 0: 12 animations, 1 skin with 54 joints + inverse bind matrices, 24 morph targets, all required morphs/bones/actions present, 1 embedded 4096 image, 1 material.
- Bounds 1.9952 m, min Y −0.0003, auto-normalise ×0.92223; horizontal centre now 0.000; validator warnings reduced from 4 to 1.
- QA: 13 blend actions + 24 targets + runtime-weighted expression composites rendered in Eevee from `sunghoon_flow.blend`; sheets inspected visually. Expression composites (happy, sad, angry, surprised, playful, blink, blink+viseme_AA) look natural with no torn/collapsed face; single targets are visible but intentionally subtle.

## Remaining defects / honest limits

1. **Arm expressivity is locked.** The Flow shell is one welded sculpt in the film pose: the free hand/fingertips are fused to the tunic and the scepter is welded into the right grip; puffed sleeves are fused to the torso. Rotating arm/clavicle bones beyond a few degrees pulled skin ribbons/metres-long triangles in QA (Wave/Point/Shrug/Talk tests). All arm, hand, finger and clavicle rotations are therefore locked at rest in every exported clip. Wave, Point, Shrug, Talk, Laugh, Surprise, Regal are torso/neck/head/pelvis/leg-driven and visibly restrained (Wave is a head/torso greeting, not an arm wave; Point is a lean/head cue, not an extended arm). This is the main fidelity gap versus a T-pose retopologised character.
2. **Prop bones are bound but not independently animated.** `prop_scepter` and `prop_crown` exist, are parents as contracted, and own skinned vertices, but the fused grip/ornament cloth islands make independent prop rotation unsafe; clips never animate these bones separately (they follow hand/head). Rotating `prop_scepter` alone in a test produced stretched connector/cloth islands.
3. **Facial morphs are procedural displacement fields, not a blendshape scan.** No separate eyelids, eyeballs, jaw, teeth or oral cavity exist. Blink compresses the eye opening texture/skin; jawOpen stretches the lower face (subtle in calmed baseline); gaze moves only ~23 vertices per target; brow targets are small. No ARKit extras are exported. `viseme_rest` is zero by design. Neutral expression resolves no weights because `relaxed` is withheld and `viseme_rest` normalises to `visemerest` in the runtime channel map.
4. **Inherited texture defects.** Dark reprojection streak/seam artifacts along the right trouser/boot, cape/right shoulder and scepter fringe are present in the supplied `face_final` texture GLB and are preserved (not introduced by rigging).
5. **Cloth/leg artifacts.** In Sit the centre tunic panel between the thighs stretches like a skirt web; run/walk are in-place cycles with no IK and feet can slide/float slightly; arms do not counter-swing.
6. **Validator warning:** optional recommended `Guitar` clip absent (intentionally not authored; Sunghoon has no guitar). `Regal` is excluded from GLB but remains in the `.blend` reference action library.
