# Flow → runtime contract, QA tooling & staged integration plan

Scope: analysis + QA tooling only. **No runtime asset, runtime JS, `model/out`, or `flow-production` file was modified.**
The installed runtime models were re-hashed after all work and still equal the manifest baselines
(`jay.glb` 16,731,616 B `53300a4b…`, `sunghoon.glb` 14,325,852 B `33f66408…`). Integration is **not** done.

Artifacts added (all under `character-production/`):

| Artifact | Purpose |
|---|---|
| `tools/validate_flow_runtime.py` | Dependency-free validator + runtime contract parser (`--profile full|preflight`, `--strict`, `--json`, `--refresh-manifest`, `--print-contract`). Read-only. |
| `tools/flow_runtime_manifest.json` | Asset manifest + acceptance contract; `runtimeSnapshot`/hashes are generated from runtime source. |
| `tools/test_validate_flow_runtime.py` | 23 regression tests on temp copies of the baseline GLBs. **23/23 pass.** |
| `tools/stage_flow_runtime.py` | Approval-gated, backed-up, atomic, reversible installer (`stage`, `verify`, `status`, `list`, `rollback`). |
| `tools/test_stage_flow_runtime.py` | 18 isolated stage/rollback tests against a throwaway runtime copy. **18/18 pass.** Real runtime untouched. |
| `reports/runtime/baseline_validation.{json,txt}` | Full-profile validation of the two installed baseline GLBs (both PASS). |
| `reports/runtime/flow_base_sunghoon_preflight.{json,txt}` | Example preflight of the unrigged Flow base (`sunghoon_flow_r384_d80k.glb`): PASS in preflight (contract failures downgraded), FAIL in full. |
| `reports/runtime/baseline_smoke.{out.txt,png}` | Isolated e2e smoke (`runtime/qa/e2e/smoke.mjs`) against a temporary server on `127.0.0.1:8799` (stopped afterwards). |
| `reports/runtime/candidate_jay_flow_full.{json,txt}` | Latest candidate `flow-production/jay/jay_flow.glb` (4969b9ec…): full-profile PASS, 0 errors, 0 warnings. |
| `reports/runtime/installed_runtime_validation.{json,txt}` | What is installed now: jay 4969b9ec… PASS (0/0), sunghoon baseline PASS (2 known warnings). |
| `reports/runtime/baseline_validation.{json,txt}` | Reference procedural baselines (`model/out/*.glb`, hashes equal to the original runtime baselines) under the current runtime contract. |
| `reports/runtime/final_jay_probe.txt`, `final_jay_expr_*.png`, `final_jay_happy_plus_blink.png`, `final_jay_wide_*.png`, `final_jay_gesture_*.png`, `final_jay_gestures_montage.png` | Final-hash browser QA in an isolated runtime copy with the updated JS (full rig for Jay): expressions, blink, native clips, gesture montage. Temp server on 8798 stopped; temp dir removed. |
| `reports/runtime/v2_jay_probe.txt`, `v2_jay_gestures_montage.png`, `v2_jay_*_crop.png`, `v2_jay_expr_*.png` | Shoulder-safe Jay (ee504e88…) isolated re-check: tearing gone, minor cuff bunching only. |
| `reports/runtime/candidate_sunghoon_flow_full.{json,txt}`, `final_sunghoon_*.png/.txt`, `final_sunghoon_proc_montage.png` | Sunghoon 303ecaad… isolated QA under the pre-19:22 JS (overlay active). The explosion/tearing captured there was caused by the legacy overlay; kept as diagnosis evidence. |
| `reports/runtime/policy_probe.txt`, `policy_wide_idle.png`, `policy_sunghoon_expr_montage.png`, `policy_actions_montage.png`, `policy_*.png` | Final-policy preview: both installed candidates with `allowPoseOverlay=false` (JS 19:22). All sampled views acceptable; procedural-only actions now whole-avatar only. |
| `reports/runtime/candidate_jay_flow_*.png/.txt` | Earlier-candidate QA evidence (first hash eefefb31…, ARKit-expanded hash 9339a374… that exposed the morph-overdrive bug). Kept as diagnosis evidence; superseded by the final-hash files above. |
| `reports/runtime/validator_tests.txt`, `stage_tests.txt` | Test logs. |

> `.gitignore` line 1 ignores `tools/`; if the root commits these tools they need `git add -f`.
> On this machine `python` is not on PATH; bundled interpreter used:
> `C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe` (3.12).

## 0. Live status update (latest first — supersedes statements below where they differ)

**Final state at end of my shift (~19:28 local):**

- Live runtime assets: `jay.glb` = `ee504e88172e27bbf3fae1a5a1211831e312a676b708a59ca197c42d264b2928` (21,295,640 B, shoulder-safe build) and `sunghoon.glb` = `303ecaad25eed7ce09835e1fecca5ff934d3265ed9e9520b1dfe3675d2e6e438` (18,317,404 B, baseline-24 build). Both were installed by lead via `stage_flow_runtime.py`; active backup `runtime_backups/models-20261222-112224-stage`; earlier backups + procedural baseline copies remain available for rollback.
- Live runtime JS: `character.js` + `morphs.js` last changed 19:25:34 — `boneOverlaySafe = true`, **`allowPoseOverlay = false`** (legacy character-space bone overlay skipped for both rigs; whole-avatar root motion used instead), and **`morph.expressionGain = 0.32` for Sunghoon / 1.0 for Jay** (visemes/jawOpen/blink stay full strength) because Sunghoon's cheek/mouth regions tear diagonally at full legacy weights. `tools/flow_runtime_manifest.json` was refreshed; `safeMode = {restricted: [], safeNativeClips: ['Idle','Guitar'], poseOverlay: false, expressionGainRule: "this.id === 'sunghoon' ? 0.32 : 1.0"}`.
- Static validation of installed state (`reports/runtime/installed_runtime_validation.{json,txt}`): **jay PASS 0 errors / 0 warnings; sunghoon PASS 0 errors / 1 warning** (optional recommended `Guitar` missing). Validator tests 23/23, staging tests 18/18 against the refreshed manifest.
- Visual preview under the current policy (`policy_probe.txt`, `policy_sunghoon_expr_montage.png`, `policy_actions_montage.png`, `policy_*.png`; temp copy of live runtime on port 8797, since stopped/removed): both characters load with no page errors, all native clips enabled. Sunghoon rest + happy/playful/surprised/sad/angry all hold together (the earlier catastrophic face/torso tearing was caused by the legacy procedural bone overlay, now disabled, not by baseline-24 morphs; lead further softened Sunghoon expressions with the 0.32 gain). Procedural-only actions (CrossArms, Dance, Think, Sunghoon Guitar) no longer explode; they now produce only subtle whole-avatar reactions and no visible arm poses. Sit at 3 s reads as a lowered knees-bent crouch for Sunghoon and kneeling/crouch for Jay. Jay Wave reads as a low-hand wave without plaid/guitar tearing; Jay happy is clean.
- Residual product caveats (not static blockers): procedural-only actions no longer read as Cross arms / rock out / dance poses; Sunghoon native Wave/Point/Shrug/Talk are deliberately subtle (arms locked); portrait camera is tight on Sunghoon's wider costume; e2e `full.mjs` expectations should be reconciled with the final rig policy. Final full e2e / human visual sign-off remains the lead's.

Work continued while rig agents iterated. Timeline of what happened to the **real** runtime (by root/lead using the tooling; I only modified `tools/`, `reports/runtime/` and a temp copy under `%TEMP%`):

1. **19:05:00 local**: lead staged jay hash `f0039465…` (22,284,912 B, based on the ARKit-expanded export) via `stage_flow_runtime.py`; backup `runtime_backups/models-20261222-110500-stage`.
2. **19:05:17 local**: lead edited `runtime/js/character.js` (`this.boneOverlaySafe = true;` — Jay's safe-mode restriction lifted, restricted-mode branches kept) and `runtime/js/main.js` (generic safe-mode wording, "Both performers use native GLB clips…"). This made my manifest's `runtimeSnapshot.safeMode` stale; I refreshed `flow_runtime_manifest.json` with `--refresh-manifest` (only manifest hashes/snapshot changed).
3. **19:05–19:07**: I found the ARKit-expanded hash `9339a374…` (and the installed `f0039465…`, which has the same 53 morph channels) catastrophically overdrives faces in the runtime: happy → torn stretched mouth, sad/angry/surprised → collapsed face/black eye-holes. I reported it to lead and rig-jay with screenshots.
4. **19:07:30**: rig-jay replaced `flow-production/jay/jay_flow.glb` with **`4969b9ecb46ce649f64914237f6d3f70a2bbb57d4202c2fd57597728bc786368`** (21,308,212 B), exporting only the baseline-24 morph targets. Static validator: PASS, 0 errors, 0 warnings (new `MORPH_OVERDRIVE_RISK` check added to the validator to warn when legacy coarse and ARKit extras are both driven). Lead restaged this hash; active backup `runtime_backups/models-20261222-110853-stage`.
5. **Current real runtime (checked after QA):** `jay.glb` = `4969b9ec…` (21,308,212 B, mtime 19:08:53), `sunghoon.glb` = baseline `33f66408…` (unchanged). `runtime/js/character.js` has `boneOverlaySafe = true` → Jay now runs `rig.mode='full'`, all 13 native clips enabled, nothing quarantined. Sunghoon candidate not yet present.
6. **Final-hash isolated browser QA (temp copy with the updated JS):** expressions/blink are now healthy and all native clips fire (details in §4.2). **Remaining blocker: severe sleeve/shirt/guitar skinning tearing in raised-arm clips — Wave, Shrug, Point, Run — plus a weak Sit pose and ineffective CrossArms/Dance procedural fallbacks.** This is currently user-visible on the real runtime because the hotfix is lifted; reported to lead and rig-jay. Static contract pass ≠ visual acceptance.

---

## 1. How the runtime loads a character GLB

Evidence: `runtime/js/main.js` `loadModels` (≈L528–571), `runtime/js/character.js` `Character.load` (L433–488), `update` (L864–903).

1. `main.js` constructs `new Character({id, scene, loader})` and calls
   `actor.load(`${STUDIO.modelBase}${CHARACTERS[id].model}${bump}`)`.
   - `STUDIO.modelBase = './assets/models/'` (`config.js` L8).
   - `CHARACTERS.jay.model = 'jay.glb'`, `CHARACTERS.sunghoon.model = 'sunghoon.glb'` (L37, L77).
   - Public URLs: `./assets/models/jay.glb`, `./assets/models/sunghoon.glb`; "Reload models" appends `?v=<Date.now()>`.
   - Both load in parallel; failure of one sets `state.errors[id]` and shows a toast but the other still loads.
2. `Character.load(url)`:
   - `model = gltf.scene`; traversal sets shadows, `frustumCulled = false` on skinned meshes, `envMapIntensity = 0.7`, `needsUpdate`.
   - **Scale/grounding**: `Box3().setFromObject(model)` → `height = size.y`; `scale = 1.84 / height`;
     `model.scale *= scale`; `model.position = (-center.x*scale, -box.min.y*scale, -center.z*scale)`.
     Stage height is always **1.84 m**; x/z are re-centred and feet re-grounded from the rest-pose geometry bounds.
     `Box3.setFromObject` does **not** evaluate skinning — stray/helper/unskinned geometry changes the bounds and therefore the character's scale/grounding.
   - `mixer = new THREE.AnimationMixer(model)`; `_startBase()` starts `pickIdle(clips)` (`Idle` preferred; else `StandUp`/`Talk`/first) looping.
   - `_discoverBones`, `_snapshotRestArmDirections`, `MorphController(model)` run after normalization.
3. Per frame: mapped role bones are reset to their rest **quaternions** (not translation/scale), `mixer.update(dt)`, then either procedural bone overlay (`boneOverlaySafe`) or whole-actor root motion, then `MorphController.update(dt)` overwrites every discovered morph channel.
4. Actor wrappers: `Actor_<id>` at stage marks `jay (-1.06, 0.02, yaw 0.2)`, `sunghoon (1.06, 0.02, yaw -0.2)`; camera is on **+Z**, so the character must face **+Z**.

---

## 2. Asset manifest (installed baseline — reference)

| id | file | public URL | bytes | sha256 | baseline rest height | canonical clips |
|---|---|---|---|---|---|---|
| jay | `jay.glb` | `./assets/models/jay.glb` | 16,731,616 | `53300a4ba9e3d76e68048e49cbc3ed33dffacbaf8ce3ab19b301331bd17e0f87` | 1.855 m (auto ×0.992) | 13: Guitar, Idle, Laugh, Nod, Point, Run, ShakeHead, Shrug, Sit, Surprise, Talk, Walk, Wave |
| sunghoon | `sunghoon.glb` | `./assets/models/sunghoon.glb` | 14,325,852 | `33f6640868151158dabcd19ce12abae4b5247cbd9f94e0df3f6e879930b122fa` | 2.212 m (auto ×0.832) | 12 canonical + unmapped `Regal`: Idle, Laugh, Nod, Point, Run, ShakeHead, Shrug, Sit, Surprise, Talk, Walk, Wave |

Baseline GLBs were generated by `Khronos glTF Blender I/O v5.3.43`; bundle is **Three.js r384** (`THREE.REVISION` parsed to `384`, reported by `main.js` diagnostics).
Validator verdict on installed baseline (full profile): **jay PASS (1 warning: safe-mode); sunghoon PASS (2 warnings: unmapped `Regal`, recommended `Guitar` missing).**

---

## 3. Exact GLB contract

Everything below is what `validate_flow_runtime.py --profile full` checks. Errors block staging; warnings do not block but need visual judgment.

### 3.1 Container, loader compatibility, materials

- Valid binary glTF 2.0, JSON + BIN chunks, header length consistent, no external buffers or external image URIs (the runtime server only serves `runtime/` and staging copies only the GLB).
- Images embedded in the BIN; PNG/JPEG/WebP recognized. **No** `KHR_draco_mesh_compression`, `EXT_meshopt_compression`, `KHR_texture_basisu` (KTX2), DDS, AVIF or other extensions needing a decoder — the runtime wires a bare `GLTFLoader` with no DRACOLoader/KTX2Loader/meshopt decoder. Standard `KHR_materials_*` (clearcoat, sheen, specular, emissive_strength, …), `KHR_texture_transform`, `KHR_mesh_quantization`, `EXT_texture_webp` are fine.
- No cameras/lights in the GLB (`KHR_lights_punctual` lights become children of the character and would light the shared stage).
- Primitives: `POSITION` required; `NORMAL` and `TEXCOORD_0` expected for lit/textured Flow assets; valid material indices; every referenced texture → image resolves.
- Skinning: `JOINTS_0` + `WEIGHTS_0`; weights sum to 1±0.02, finite, non-negative; joint indices inside `skin.joints`; **only 4 influences per vertex** (`JOINTS_1`/`WEIGHTS_1` are ignored by the bundled loader and cause Blender-vs-WebGL deformation differences).
- Optional info only: unused materials/images (bloat).

### 3.2 Skeleton, armature, bone names

- One skin/armature expected; all joints reachable from the default scene root; `inverseBindMatrices` present; armature world transform not mirrored.
- **Skeleton root bone**: baseline convention is exact `root` as the single top joint under the armature node (`Jay_Armature`, `Sunghoon_Rig`). Runtime does not address `root` by name, but QAs, root-motion checks and reuse of material/rig conventions assume it. Validator warns if the root is not `root` or there are several top joints.
- Armature node local transform should be identity (warn if not). Apply transforms before export; a scaled/rotated armature plus separately-authored clips is the classic re-import scale explosion.
- **Role discovery algorithm** (mirrors `character.js` L515–538):
  1. `key = name.toLowerCase().replace(/[^a-z0-9]/g, '')` (so `upper_arm.L` → `upperarml`, `thigh.R` → `thighr`, `hand.L` → `handl`).
  2. If `key` starts with the character's normalized `shortName` (`jay` / `sunghoon`), that prefix is stripped once.
  3. Exact match against `BONE_ALIASES`; if several bones match one role, the **shortest name** wins (stable traversal on ties).
- Required roles (17) and baseline names:

| role | baseline / canonical name | other accepted normalized forms (examples) |
|---|---|---|
| pelvis | `pelvis` | `hips`, `hip` |
| spine | `spine` | `spine1`, `spine01` (`lower spine` alias is dead — see §5) |
| chest | `chest` | `spine2`, `spine02`, `upperchest` |
| neck | `neck` | `neck1` |
| head | `head` | — |
| upperArmL / R | `upper_arm.L` / `upper_arm.R` | `LeftArm`, `arm.L`, `upperarm.L`, `leftupperarm`, … |
| forearmL / R | `forearm.L` / `forearm.R` | `LowerArm.L`, `leftlowerarm`, … |
| handL / R | `hand.L` / `hand.R` | `LeftHand`, `handleft`, … |
| thighL / R | `thigh.L` / `thigh.R` | `upperleg.L`, `leg.L`, `leftthigh`, … |
| shinL / R | `shin.L` / `shin.R` | `calf.L`, `lowerleg.L`, `leftshin`, … |
| footL / R | `foot.L` / `foot.R` | `LeftFoot`, `footleft` |
| jaw (optional) | `jaw` | `chin` |

- **Names that will NOT resolve**: `mixamorig:LeftArm` (`mixamorigleftarm`), `DEF-upper_arm.L` (`defupperarml`), `ORG-upper_arm.L`, `Armature_upper_arm.L`, any `Rigify`/`DEF`/`ORG` prefix, or names where a prefix remains. `LeftArm` works because it normalizes to `leftarm` (accepted for upperArmL). `Jay_LeftArm` also works (character prefix stripped → `leftarm`). Do not create two bones that fold to the same role; keep the rest of the skeleton (fingers/toes/eyes/clavicles) named freely, they are unmapped.
- **Prop bones** (in `skin.joints`, exact names, baseline parents):
  - `prop_guitar` — child of `chest`; baseline `Jay_Guitar` and `Jay_Strap` meshes are skinned to it. Jay's `Guitar` clip is the only native clip actually played for Jay in the current hotfix, so this prop bone matters.
  - `prop_scepter` — child of `hand.R`; `Sunghoon_Scepter_Mesh` skinned to it.
  - `prop_crown` — child of `head`; `Sunghoon_Crown_Mesh` skinned to it.
  - Runtime never addresses prop bones by name, but they must be in `skin.joints` to be `THREE.Bone` and to carry skin weights / be addressed by clips. A prop bone that exists only as a plain node is flagged.
- Unmapped joints in baseline: fingers, toes, clavicles, `root`, prop bones (Jay 53 joints, Sunghoon 54).

### 3.3 Morph targets

- Exporting shape keys must produce `mesh.extras.targetNames`; without it GLTFLoader keys the dictionary `"0"`, `"1"`, … and `MorphController` maps nothing.
- **Every primitive of the face mesh must carry the same target list in the same order.** Baseline `Jay_Face` has 13 primitives × 24 targets, `Sunghoon_Face_Mesh` 11 × 24; `MorphController` drives all primitives so partial target arrays tear lips/eyes.
- Channel key = raw target name lowercased with non-alphanumerics removed (`viseme_AA` → `visemeaa`, `mouthSmileLeft` → `mouthsmileleft`, `browsDown` family stays `browsdown`). `MorphController` folds happiness/joy/... aliases for unprefixed names; ARKit-style names beginning `mouth|brow|eye|cheek|nose|tongue` keep their normalized lowercase name.
- **Required core (error if missing)**: `blink, happy, sad, angry, surprised, jawopen, visemeaa, visemee, visemei, visemeo, visemeu` (AA/E/I/O/U are required by existing lip-sync QA; the other visemes are optional and fall back to `jawopen`).
- **Recommended = baseline 24 (warning if missing)**: `angry, blink, eyebrowsdown, eyebrowsup, eyesleft, eyesright, frown, happy, jawopen, lookdown, lookup, mouthpucker, mouthround, mouthsmile, mouthwide, sad, smile, surprised, visemeaa, visemee, visemei, visemeo, visemerest, visemeu`.
- Optional richer visemes from `morphs.js` `VISEME_SHAPES`: PP, FF, TH, DD, KK, CH, SS, NN, RR.
- `config.js` `EXPRESSIONS` additionally asks for many ARKit names (`mouthSmileLeft/Right`, `cheekSquintLeft/Right`, `browInnerUp`, `eyeSquintLeft/Right`, `mouthFrown`, …). Missing keys are silently skipped. Baseline resolution is only happy 4/12, sad 5/15, angry 5/15, surprised 5/13, playful 4/11, neutral 0/2. Extra ARKit names are optional, not required.
- Existing full e2e (`full.mjs` L86, L98–105, L120) reads `happy, sad, angry, surprised, smile, mouthsmile, frown, jawopen, eyebrowsup, eyebrowsdown, mouthround, mouthwide, lookdown, viseme*`; each of happy/sad/angry/surprised/playful must move at least one of those by >0.12. With the core set above that holds (playful uses `happy`), but keep the baseline 24 for parity.

### 3.4 Scale, orientation, bounds

- Up = **+Y**, front = **+Z** (Blender front −Y exports to glTF +Z), character centred x/z, feet at y≈0, arms-down/A-pose rest recommended.
- Nominal export height **1.2–2.6 m** (warning outside). Runtime always rescales to 1.84 m, so absolute units are tolerated *only if* mesh, armature and all animation translations were exported in the same unit system. Do not manually scale a rig in Blender after baking actions; apply transforms and re-check. Validator reports bounds, rest `minY`, x/z centre, `autoNormaliseScale`, and flags off-ground/off-centre/out-of-nominal-height as warnings (`SCALE_*`).
- Facing heuristic: the mesh named `*face*` should protrude further toward +Z than −Z from the `head` joint (baseline front ≈ +0.125 m, back ≈ −0.10 m). Validator warns `ORIENT_FACING` if it looks backwards. Always confirm visually.
- Armature scale/translation/rotation must be identity; a negative determinant is an error (`RIG_MIRRORED`).

### 3.5 Animation clips

- Clip name resolution mirrors `animMap.js` + `config.js`:
  1. normalize to lowercase alphanumerics;
  2. exact alias lookup (`ANIMATION_ALIASES`);
  3. strip one leading `armature|rig|mixamo|character|root|skeleton|rigify|metarig` and one trailing `action|animation|clip|take|baked|final|loop`, retry;
  4. fuzzy containment with the most specific alias (len ≥ 3).
- **Canonical names**: `Idle, Walk, Run, Turn, Wave, Point, CrossArms, Shrug, Nod, ShakeHead, Talk, Laugh, Surprise, Sit, StandUp, Guitar, Dance, Cheer, Bow, Think`. Prefer exact canonical names in the GLB (case is irrelevant, but avoid accidental fuzzy matches like `StandingAround` → `Idle` via `stand`).
- **Required**: Jay 13 = `Idle, Walk, Run, Talk, Wave, Point, Shrug, Nod, ShakeHead, Laugh, Surprise, Sit, Guitar`; Sunghoon 12 = same minus `Guitar` (Sunghoon `Guitar` is recommended; runtime uses its procedural Guitar overlay). `CrossArms, Turn, Dance, Think, Cheer, Bow, StandUp` have procedural fallbacks and are optional/extras.
- First clip wins when two raw names map to one canonical; others are quarantined (`unmappedClips`). Unmapped raw clips (like baseline `Regal`) load but are never addressable. Avoid both.
- Each required clip: non-empty channels, finite/non-decreasing key times, duration 0.2–30 s (baseline 0.7–4.0 s), normalized quaternions, output counts consistent with input/interpolation, no non-finite values.
- **In-place**: the skeleton root bone must not translate horizontally (runtime drives travel on the actor wrapper). Validator warns if root translation range/net exceeds 0.05 m after auto-scale. Baseline root tracks are constant zero.
- **Full TRS tracks for every joint in every clip** (baseline: Jay 53×3 channels, Sunghoon 54×3). Runtime resets mapped role quaternions to rest each frame but does not reset translations/scales, and unmapped bones (fingers/clavicles/props) keep whatever the previous clip left. Partial clips can leak pose between actions → warning `ANIM_PARTIAL_TRACKS`.
- Loop seams for `Idle, Walk, Run, Talk, Guitar, Dance` are checked (first vs last sample; warn >0.35 rad or >0.10 m). Baseline maxima: Idle 0.005 rad; Walk 0.08; Run 0.19; Talk 0.12; Guitar 0.024; seam translations ≤0.007 m. Aim for small seams on the new loop clips.
- Idle is the base loop and must read as a calm neutral stance. `Talk` only plays when the rig is not in safe mode and no gesture is running; it should loop. `Sit` is a looping seated pose; `Guitar` is looped for 5.6 s by the runtime. One-shots (Wave, Point, Nod, ShakeHead, Shrug, Laugh, Surprise) must start and end near the Idle pose so the runtime cross-fade back to Idle is clean. `Turn` spins the actor wrapper 2π and a native `Turn` clip should not also rotate the root.
- Morph-weight animation tracks (`path: "weights"`) are allowed by glTF but `MorphController` overwrites those channels every frame; flagged as informational only.

---

## 4. Isolated baseline QA evidence (read-only)

- Existing unit tests: `runtime/tests/` is empty; no Python unit tests there. `runtime/qa/e2e` is the only QA harness (Playwright + headless Edge, `playwright-core` already installed).
- Started the runtime with the bundled Python on a temporary port **8799** (`PORT=8799`), ran `smoke.mjs` against `http://127.0.0.1:8799/`, saved output/screenshot to `reports/runtime/baseline_smoke.*`, then stopped the server. The GUI on 54114 and the default server were not touched.
- Smoke result: `ready: true`, `bootError: null`, WebGL2, both GLBs load (`loadMs` ≈ 0.29 s / 0.31 s), Jay morphs 312 (13×24), Sunghoon 264 (11×24), 17 role bones each, no page errors; only SwiftShader `ReadPixels` warnings.
- **Runtime behaviour confirmed by baseline smoke (before the 19:05 hotfix lift; historic)**:
  - Jay `rawClips` = 13, but `clips` (enabled/playable) = **`['Guitar', 'Idle']` only** — the safe-mode hotfix is live.
  - Sunghoon `clips` = 12 canonical native clips (no `Guitar`; `Regal` unmapped).
- `reports/runtime/lead-e2e.json`, `before-hotfix/`, `after-lead-hotfix/` from other agents belong to the same QA area; `runtime/qa/e2e/report.json` is from an earlier pre-hotfix run (it expected Jay native Wave/Walk/Run/Sit and passed then). Those expectations conflict with the current hotfix.

### 4.1 Jay candidate revisions (`flow-production/jay/jay_flow.glb`)

- Three exports were observed in order: (1) `eefefb31…`, 21,284,196 B, baseline-24 morphs; (2) `9339a374…`, 22,313,248 B, added ~29 ARKit-style targets → **morph overdrive** (below); (3) **final `4969b9ec…`, 21,308,212 B**, baseline-24 morphs only. Structure/durations in the bullets below held across all three revisions (final file: 60,351 vertices; one primitive).
- **Full-profile validator: PASS, 0 errors, 1 warning (RUNTIME_SAFE_MODE only).** No root-motion, partial-TRS, loop-seam, weight, quaternion, extension or external-resource warnings.
- Structure: one merged skinned mesh `Jay_FlowMesh` on node `Jay_Flow` (1 primitive, 96,602 triangles, 60,352 vertices, 1 material, 1 embedded image); armature/skin `Jay_Flow_Armature`, identity local transform, det 1.0; 53 joints; single top joint `root`; all 17 mapped role bones resolved (`upper_arm.L`, `forearm.L`, `hand.L`, …); `prop_guitar` present as joint index 44, parent `chest`, and bound (skinnedMeshes `['Jay_FlowMesh']`). No jaw bone (optional).
- Morphs: raw targets are the complete baseline 24 (`angry…viseme_u`, `viseme_rest`), single primitive so no per-primitive mismatch; `extras.targetNames` present.
- Clips: 13 raw = 13 canonical, no duplicates/unmapped: Guitar 4.0s, Idle 3.0s, Laugh 1.625s, Nod 1.2917s, Point 1.9583s, Run 1.0s, ShakeHead 1.2917s, Shrug 1.625s, Sit 4.0s, Surprise 1.4583s, Talk 2.0s, Walk 1.3333s, Wave 1.9583s.
- Bounds: height 1.9961 m (auto-scale ×0.9218), minY −0.0001 m, x/z centre (−0.0047, −0.0043), depth 0.5046 m. No mesh named `*face*`, so facing was assessed from head-dominant vertices: +0.177 m toward +Z vs 0.133 m toward −Z of the head joint → consistent with the expected +Z front.
- Size/perf note: file is ~21% larger than old Jay (20.3 MB vs 16.0 MB) with roughly half the triangles (96.6k vs 182.5k) and one material — scrutinise texture/material closeups and draw-call trade-offs, not a blocker.
- Isolated runtime QA on the first export (old JS with Jay hotfix): `ready:true`, no page errors, `model.scale = 0.9218`, `model.position ≈ (0.0043, 0.0001, 0.0040)`, 24 morph channels, 17 role bones, base clip `Idle`; `rig.mode='root-morph-only'`, enabled clips only `['Guitar','Idle']`; `Guitar` native true; `Wave` soft root-morph fallback; `Sit`/`Walk` refused soft. (Historic; superseded by the lifted hotfix.)
- **Morph-overdrive finding on `9339a374…` (and installed `f0039465…`)**: with the ARKit-expanded target set, runtime `EXPRESSIONS` drove both legacy coarse shapes and ARKit extras together. Screenshots `candidate_jay_flow_iso_real_happy_noblink.png` (torn stretched smile), `candidate_jay_flow_expr_sad.png`, `_angry.png`, `_surprised.png` (face collapse/black eye-holes); controls `candidate_jay_flow_iso_baseline_set.png` (coarse set only: normal smile), `candidate_jay_flow_iso_arkit_extras_set.png` (extras alone: acceptable), `candidate_jay_flow_morph_rest.png` (rest: clean). Rig-jay fixed it by exporting only the baseline 24. The validator now warns `MORPH_OVERDRIVE_RISK` for this pattern.

### 4.2 Final-hash browser QA — `4969b9ec…` with the updated JS (full rig for Jay)

Environment: temp copy of the runtime at that moment (updated `character.js`/`main.js`, all 13 clips enabled), temp server `PORT=8798`, removed afterwards. Evidence in `reports/runtime/final_jay_probe.txt`, `final_jay_gestures.txt`, `final_jay_expr_*.png`, `final_jay_happy_plus_blink.png`, `final_jay_wide_*.png`, `final_jay_gesture_*.png`, `final_jay_gestures_montage.png`.

**Verified good**

- Boot: `ready:true`, `bootError:null`, both characters load, zero page errors and zero failed requests. Jay rig `{mode:'full', boneOverlaySafe:true, enabledNativeClips:[all 13], quarantinedClips:[]}`; 24 morph channels, 17 role bones, base Idle. One-shot `Wave` returns to `Idle` automatically; `Wave`, `Point`, `Shrug`, `Nod`, `ShakeHead`, `Laugh`, `Surprise`, `Guitar`, `Sit` all return `{native:true, source:'clip'}`; `Talk` becomes the native action on `setSpeaking(true)`; `travelTo(... motion:'Walk')` drives the native Walk clip and returns to Idle on arrival; `Run` likewise.
- Expressions (auto-blink off, 1.4 s settle) resolve only the legacy coarse channels and read correctly: neutral `{}`; happy `{happy .95, smile .85, mouthSmile .85, eyebrowsUp .22}`; sad `{sad .95, frown .9, mouthRound .3, eyebrowsUp .35, lookDown .75}`; angry `{angry .95, frown .85, jawOpen .08, mouthPucker .28, eyebrowsDown .9}`; surprised `{surprised .95, jawOpen .62, mouthWide .2, mouthRound .55, eyebrowsUp .9}`; playful `{happy .65, smile .55, mouthSmile .78, eyebrowsUp .38}`. Screenshots show natural faces (happy is a warm smile, sad mild, angry a convincing scowl, surprised mild) — no tearing or black holes. **Happy + forced blink=1** (`final_jay_happy_plus_blink.png`) is also clean, so auto-blink is safe with the baseline-24 set.

**Blocking visual defects (reported to lead + rig-jay; not statically detectable)**

- **Raised-arm skinning tearing** on the single merged mesh: `final_jay_wide_wave.png` / `final_jay_wide_wave_crop.png` show the right sleeve/shirt stretched into a large fan of plaid triangles from the raised arm to the torso, with the guitar body/strap warped. `final_jay_gestures_montage.png` shows the same plaid fan on **Shrug**, armpit/sleeve tearing on **Point**, and shirt/guitar stretching on **Run**. Guitar, Sit, Talk, Nod, ShakeHead, Laugh, Surprise look mostly acceptable at this framing. Likely cause: shoulder/armpit sleeve weights on the merged shirt+guitar geometry, and/or arm weights bleeding into guitar/strap vertices. Fix by repainting shoulder weights and/or splitting guitar/strap into separately skinned prop mesh(es) on `prop_guitar`.
- **Sit** (`final_jay_wide_sit.png`, `sit_crop.png`): native Sit clip plays, but the pose reads as a kneeling/crouch with legs folded underneath rather than a readable seated pose. Confirm product intent / author a clearer seat pose.
- **Procedural fallbacks on the new rig**: `CrossArms` (no native clip) leaves both arms hanging down (`final_jay_gesture_CrossArms.png`); `Dance` is very weak. The character-space procedural overlay assumes rest arm directions and does not produce a convincing crossed-arm pose on this Flow rig. Either add native CrossArms/Dance clips or adjust the overlay; do not rely on the old procedural fallback for the new character.
- **Art-direction parity**: the new Flow Jay is semi-realistic while the still-installed baseline Sunghoon is the old stylized puppet; wide shots (`final_jay_wide_talk.png`) show a stark style mismatch until the Sunghoon Flow candidate lands. Not a defect of the Jay rig itself.
- Load time in the probe was 4.36 s (SwiftShader, first load, both GLBs); old baseline smoke showed ~0.3 s. Re-measure on a normal browser/after warm-up before treating as a regression.

**Verdict:** static contract is PASS and the morph overdrive is fixed, but the candidate is **not visually accepted** until raised-arm tearing (Wave/Shrug/Point/Run), Sit readability and CrossArms/Dance fallback are resolved. The live runtime currently exposes these defects because Jay's full rig is enabled.

---

## 5. Runtime bugs / constraints rig agents and root must honor

1. **Jay safe-mode hard-code — historical; lifted by lead at 19:05:17** (`character.js` L416–421, L593–596, L673–685, L799–808; `main.js` L197–209, diagnostics L972–977). Now `boneOverlaySafe = true` for both and UI copy is generic; the restricted branches remain in the code as a rollback path. Keeping this description because it explains the old baseline behaviour and the earlier e2e drift.
   - `boneOverlaySafe = id !== 'jay'`, `safeNativeClips = new Set(['Idle','Guitar'])`.
   - For Jay `_startNative` refuses every clip except Idle/Guitar; `triggerAction` refuses Sit/StandUp/Walk/Run (`ok:false`), maps Turn to a root spin and every other gesture to `_startSafeRootAction` (whole-actor root motion + expression/hold morphs). Talk clip never plays; lip-sync still drives visemes.
   - `getDiagnostics()` reports `clips` as only the safe subset, `quarantinedClips` for the rest, `rig.mode = 'root-morph-only'`.
   - Therefore a perfect new Jay rig **will not show** Wave/Point/Nod/Laugh/Sit/Walk/Run/Talk natively until root deliberately removes/relaxes the hotfix in `character.js` (and updates `main.js` UI copy/diagnostics and stale e2e expectations) after visual QA. Do not treat the hotfix as a rig defect and do not edit it from the rig side.
2. **`BONE_ALIASES` dead alias**: `'lower spine'` (with space) can never equal a normalized key, so a bone literally named "lower spine" is not recognized as `spine`. Every other listed alias is already normalized lowercase.
3. **Shortest-name ambiguity**: if both `pelvis` and `Hips` exist, `Hips` (shorter) wins the pelvis role; duplicate alias matches silently choose the shortest/first. Avoid duplicates.
4. **MorphController expression keys are passed as `mkey.toLowerCase()` without canonical folding** (`morphs.js` L161–183). Consequences on baseline:
   - `neutral` = `{relaxed:1, viseme_rest:0.8}` resolves **0/2** (`relaxed` channel absent; `'viseme_rest'` ≠ canonical `'visemerest'`). So neutral is just "all weights eased to 0"; the `viseme_rest` channel is never explicitly driven.
   - Missing ARKit keys in `EXPRESSIONS` are skipped silently (partial expression fidelity: baseline 4–5 of 11–15 weights).
   - Auto eye sway (`setEyeSway({left,right,up,down})`) raises keys `left/right/up/down` which never match channels `eyesleft/eyesright/...` → **gaze sway is a no-op** on current GLBs.
   - Blink raises `blink, eyeblinkleft, eyeblinkright, eyesclosedleft, eyesclosedright, eyecloseleft, eyecloseright`; baseline only has `blink`, which works. New rigs should keep a channel canonically named `blink` (or `eyeBlinkLeft/Right` which normalize to `eyeblinkleft/right`) for auto-blink.
5. **Bone reset only touches quaternions** (`character.js` L874–881). Partial TRS tracks or non-unit scale tracks can leak/mutate pose; author every clip with T/R/S for every joint as the baseline does.
6. **`Box3.setFromObject` is rest-geometry bounds, not skinned bounds.** Do not leave Flow base meshes, helper boxes, ground planes or duplicate hidden meshes in the export; they alter auto-scale/grounding. Keep one clean armature hierarchy. (Validator warns about unskinned meshes alongside the rig.)
7. **Procedural pose overlay only helps mapped roles and assumes character-space axes** (`restAlpha/restBeta` from rest shoulder→hand direction; ops apply absolute character-space rotations). If arm names don't resolve, procedural gestures silently do nothing. A/T rest poses are partly accommodated for the arms, but visual QA of each gesture on the new rig is still mandatory.
8. **WebGL vs Blender skin-weight mismatch** beyond 4 influences; keep `JOINTS_0/WEIGHTS_0` only. Check clamping at shoulders/elbows/neck where the old Jay rig tore.
9. **Cache**: `serve.py` sends `Cache-Control: no-store` on every response (L126–135, including static GLBs); `runtime/.cache` contains only TTS JSON. There is no GLB disk cache to clear; a reload/refresh is enough. No server restart is required for model replacement.
10. **E2E drift**: `full.mjs` currently asserts several things that contradict the hotfix (Jay native Wave, Walk, Run, Sit, CrossArms missing → procedural, etc.). Treat `qa/e2e/report.json` as historical; root must decide the final Jay rig policy and update the e2e/UI text together before claiming those features. `smoke.mjs` is policy-neutral and safe to run after staging.

---

## 6. Validator usage

```powershell
$py = 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
# Full acceptance check of candidate replacements (identity inferred from filename, or pass --character)
& $py character-production/tools/validate_flow_runtime.py path/to/jay_candidate.glb --character jay --json character-production/reports/runtime/candidate_jay.json
& $py character-production/tools/validate_flow_runtime.py path/to/sunghoon_candidate.glb --character sunghoon --json character-production/reports/runtime/candidate_sunghoon.json
# Early check of a mesh-only Flow base (rig/clip/morph contract failures downgraded to warnings)
& $py character-production/tools/validate_flow_runtime.py path/to/mesh_only.glb --profile preflight
# Anything non-zero on the full profile blocks staging. --strict also fails on warnings (not recommended for baseline: safe-mode/unmapped warnings exist).
# Regenerate runtime hashes + snapshot after an intentional runtime JS change
& $py character-production/tools/validate_flow_runtime.py --refresh-manifest
```

`full` = errors block. `preflight` downgrades only soft rig/clip/morph/skin contract errors; malformed GLB, external images, compressed extensions, unreadable accessors, bad weights and missing geometry still fail. Manifest drift (runtime JS changed since refresh) exits 2 until refreshed and reviewed.

---

## 7. Staged runtime integration (tooling prepared; later executed by lead via this script)

`tools/stage_flow_runtime.py` is the only thing that should touch `runtime/assets/models` later.

```powershell
$py = 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$stage = 'character-production/tools/stage_flow_runtime.py'
# 1) Dry-run both (validates full profile, prints exact plan; writes nothing)
& $py $stage stage --jay <approved_jay.glb> --sunghoon <approved_sunghoon.glb> --approve jay,sunghoon --dry-run
# 2) Read-only view
& $py $stage status
# 3) Install approved candidate(s) after root sign-off (can stage one character at a time)
& $py $stage stage --jay <approved_jay.glb> --approve jay
# 4) Validate what is installed (static + contract)
& $py $stage verify
# 5) Browser QA (servers/runtime tests are the root's decision; nothing is auto-started)
node character-production/runtime/qa/e2e/smoke.mjs
# 6) Roll back to the pre-stage originals (also makes a safety backup of current models first)
& $py $stage rollback
& $py $stage rollback --backup character-production/runtime_backups/models-<timestamp>-stage
& $py $stage rollback --dry-run
& $py $stage list
```

What `stage` does, in order:
1. Requires `--approve` to cover every staged character. Refuses missing candidates, full-profile validation errors, or a candidate byte-identical to the installed model.
2. Copies **both** installed models (`jay.glb`, `sunghoon.glb`) into a timestamped folder under `character-production/runtime_backups/` (deliberately **outside** the served `runtime/` tree) and records SHA-256 + bytes + candidate validation summary in `backup.json`.
3. Atomically replaces only the targeted `runtime/assets/models/<id>.glb` (same-directory temp file + fsync + `os.replace`), verifies SHA-256 against the validator-report hash, then writes `runtime_backups/active.json` (history, active backup, installed hashes, approval list).
4. On any install error, restores every touched model from the backup automatically and exits 1.
5. `rollback` verifies backup hashes first, snapshots the currently installed models into `models-<timestamp>-pre-rollback/`, restores originals atomically and records `rolledBackAt`. A corrupt/missing backup aborts without changing anything. Rollback is itself reversible via `active.json`.
6. Touches no JS, no `model/out`, no Flow dirs, no server, no cache. Prints QA reminders and explicitly does not claim acceptance.

Test evidence for the installer (in a throwaway runtime copy): 18/18 checks pass, covering approval gate, dry-run no-write, invalid candidate refusal, single and dual staging, backup layout/content, verify, rollback dry-run, rollback, rollback state/safety backup, corrupt-backup abort, and rollback to a specific good backup.

---

## 8. Acceptance checks (root sign-off)

**Static (validator full profile, both candidates):** zero errors. Review every warning. Baseline-equivalent date means required clips present, 17 roles resolved, prop bones present & bound, 24 recommended morph channels, no unmapped/duplicate clips, no root motion, no partial TRS, no loop-seam outliers, embedded images only, no unsupported required extensions, 4 weights max.

**Visual identity (Blender render + runtime screenshots):**
- Front / 3/4 / side / back / face closeup of each Flow-derived character at rest vs face reference; face/hair/outfit identity preserved from the Flow r384 mesh (not the old procedural mesh); UVs/textures correct, no black/pink materials, no missing texture regions.
- In-runtime portrait/closeup for both characters: proportions, feet on dais, correct facing toward camera, no duplicated base mesh, hair/clothes/crown/scepter/guitar attached correctly, no intersections.

**Morph sweep:** isolate every discovered channel on each character (as `morphtest.mjs` does) at weight 1; check each of the 24 baseline targets: no tearing/spikes, lids/blink close cleanly, AA/E/I/O/U and jawOpen open the mouth without gaps, happy/sad/angry/surprised/playful read correctly. At 0, face must be neutral. Also sample combined expressions (happy+viseme, angry+speech) where max-combination applies.

**Deformation / clips (per character, once root settles safe-mode):**
- Idle plays natively and loops seamlessly for ≥30 s; no candy-wrapper/twist artifacts at shoulders, elbows, wrists, neck, jaw, knees during Idle and the heaviest clips.
- Each required clip physically drives the action: Walk/Run in place while the wrapper moves to centre mark and returns; Wave/Point/Nod/ShakeHead/Shrug/Laugh/Surprise play once and return to Idle; Talk loops during TTS and visemes (AA/E/I/O/U + jawOpen) visibly move the mouth; Sit seats cleanly on the dais and stands back to Idle; Guitar plays Jay's native clip with the guitar remaining in both hands and strap coherent (and is expressible after safe-mode decision).
- No root sliding, no foot skating beyond acceptable for in-place clips, no limbs through torso/floor/dais/props, props follow their bones, crown stays on head, scepter stays in right hand.
- Sunghoon native clips play with the new rig (full overlay) without tearing (the old hotfix was only for Jay).

**Interaction / runtime:** `smoke.mjs` ready true, both GLBs load, zero console/page errors; expression buttons change real weights and UI state; each gesture/motion button returns sane state; full e2e (updated to the chosen Jay policy) passes; reload picks up new models; performance acceptable (file size/tri count comparable to baseline ~16.7 MB/182k tris Jay, ~14.3 MB/248k tris Sunghoon; loadMs reported).

**Integration rehearsal:** `stage --dry-run` → `stage` with approvals → `verify` → smoke/visual QA → confirm backups exist and `rollback --dry-run`/rollback restores baseline hashes. Only then claim runtime integration complete.

---

## 9. Rig-agent quick checklist

- One armature, identity transform; skeleton root named `root`; meshes skinned under it; no leftover Flow base mesh.
- Bone names: keep `root, pelvis, spine, chest, neck, head, upper_arm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R`; optional `jaw`; props `prop_guitar` (child of chest), `prop_scepter` (child of hand.R), `prop_crown` (child of head) must be in `skin.joints`. No `mixamorig:`/`DEF-`/`ORG-` prefixes. No duplicate alias matches.
- Face: one face mesh (or multiple meshes each carrying the full target list), every primitive with identical morph targets in identical order, `extras.targetNames` populated; at least the required 11, ideally full baseline 24 (plus optional ARKit extras). No spikes at weight 1; shape key order identical across primitives.
- Clips named exactly canonical (Idle, Walk, Run, Talk, Wave, Point, Shrug, Nod, ShakeHead, Laugh, Surprise, Sit, Guitar for Jay; Sunghoon additionally recommended Guitar). In-place root, full T/R/S tracks for every joint, loop-safe Idle/Guitar/Talk/Walk/Run, one-shots start/end near Idle. Keep durations in baseline range.
- Export Y-up, +Z front, feet y≈0, x/z centred, height 1.2–2.6 m, 1 unit = 1 m; apply transforms before baking/export so animations share mesh units. Embedded textures, no cameras/lights, no compressed extensions, ≤4 skin influences, normals+UVs, weights normalized.
- Run `validate_flow_runtime.py --profile full` on the final GLB before handing it to root; include the JSON report and visual QA renders/screenshots and confirm prop attachment/morph sweep/deformation checks.
