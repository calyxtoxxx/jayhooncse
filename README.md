# JayhoonCSE

A Three.js world with one overview and three connected environments: the Hill, the Candy Kingdom and the Ice Kingdom. The Fireside, Candy Market and Frozen Lake are internal camera presets, not separate main destinations.

## Run

Requirements: Node.js 22+, npm, and a static file server (the examples use Python 3's `http.server`).

```powershell
cd atlas\web
npm ci
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
```

Open `http://127.0.0.1:8123/`.

The HDR sky is tracked at `atlas/web/assets/textures/hdri/kloppenheim_06_puresky_4k.hdr` and preserved by staging; if it is absent the app uses its painted-sky fallback. `node stage-assets.mjs --check` verifies all required runtime assets.

Destinations: World (`1`), The Hill (`2`), Candy Kingdom (`3`), Ice Kingdom (`4`). Controls: orbit (drag), walk (`V`/`F`), photo (`P`), help (`H`/`?`), campfire (`E`). Full list in the in-app Help sheet.

## Repository structure

- `atlas/web/` — primary Three.js runtime: `index.html`, `app.js` entry, `core/`, `world/`, `characters/`, `controls/`, `interface/`, `stage-assets.mjs`, `scanned-upgrade.js`.
- `atlas/web/qa/` — headless-Edge QA scripts; reports are written to `atlas/web/qa/reports/current/`.
- `atlas/assets/` — authoritative runtime asset sources (Kenney GLBs, authored models, textures, characters). `atlas/web/assets/` is a mixed directory: tracked photoreal models/textures and the tracked HDR sky coexist with files staged from `atlas/assets/`. The `.gitignore` rule only ignores new untracked files; it does not untrack files already committed.
- `atlas/benchmark/` — authored models, editable `.blend` sources, generation scripts and validation reports.
- `atlas/assets/characters/` — current runtime character GLBs and cutout fallbacks.
- `atlas/assets/characters/originals/` — original GLBs preserved before optimization.
- `atlas/assets/characters/source/` — static character source exports.
- `archive/character-production/` — historical Flow and Blender character-production material recovered from `8acb58e`.
- `archive/bevy-prototype/` — previous Bevy/Rust implementation, archived unchanged.
- `visual-direction/`, `adventure-time-3d/`, `comfy-tatami/` — visual references, character/world reference material and production workflow files.
- `atlas/qa-cleanup/` — matching before/after screenshots from the cleanup branch.
- `inventory.md` — generated repository inventory; regenerate with `node scripts/repo-inventory.mjs`.

## Fresh-clone verification

On Windows, run this from the repository root to clone the selected branch into a temporary directory, install dependencies from the lockfile, stage and verify assets, smoke-test both rigged residents, and run the complete browser QA suite:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/fresh-clone-smoke.ps1
```

Requirements: Git, Windows PowerShell 5.1 or later, Node.js 22+, npm, and Microsoft Edge. The script prints the tested commit and versions and writes a JSON result record under `%TEMP%`. Failed clones are retained for diagnosis; use `-KeepClone` to retain a successful clone too.

## Characters

Jay (Marshall Lee) and Sunghoon (Prince Gumball) are rigged, animated GLBs loaded at the Hill fireside. See `atlas/FIRESIDE-DUO.md` for behaviour, loading order and verification notes.

Character generation scripts are not included in this repository. The tracked runtime GLBs, their preserved originals and the static source exports are checked-in deliverables; the historical Flow/Blender production material is in `archive/character-production/`.

## QA

```powershell
cd atlas\web
node qa/run-all.mjs --no-shots   # world, resident, traversal, phase2, phase3, phase4 checks
node qa/run-all.mjs              # same plus 53 inspection captures
```

See `atlas/web/qa/README.md` for what each audit covers, current results and limits.
