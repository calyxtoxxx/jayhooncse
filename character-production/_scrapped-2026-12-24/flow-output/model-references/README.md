# 3D character model references — Google Flow pass

Status: **generated, downloaded at original 2K size, and visually inspected** (23 Dec 2026).

These are new Google Flow generations made **before** any native Bevy character modelling. Each character has a coloured four-view turnaround as the primary modelling lock and a matching untextured clay turnaround as a secondary geometry study.

## Selected references

| Character | Primary design lock (coloured) | Secondary geometry study (clay) | Approved front |
|---|---|---|---|
| Marshall Lee Jay | [jay_model_turnaround.jpg](selected/jay_model_turnaround.jpg) | [jay_clay_turnaround.jpg](selected/jay_clay_turnaround.jpg) | [jay_marshall_front.jpg](../approved/jay_marshall_front.jpg) |
| Prince Gumball Sunghoon | [sunghoon_model_turnaround.jpg](selected/sunghoon_model_turnaround.jpg) | [sunghoon_clay_turnaround.jpg](selected/sunghoon_clay_turnaround.jpg) | [sunghoon_gumball_front.jpg](../approved/sunghoon_gumball_front.jpg) |

All four selected files are **2720×1530 JPEGs** (16:9, original Flow download size). The exact bytes, hashes, Flow project URLs, job prompts, and record paths are in [`selected/manifest.json`](selected/manifest.json).

## How to use them for modelling

1. **Coloured turnaround = primary lock** for face, hair, body proportions, silhouette, costume construction, colours, materials, and props.
2. **Approved front = final identity authority** if any small detail differs between the coloured sheet and the original approved image.
3. **Clay turnaround = geometry only.** Use it for volume, seams, garment panels, folds, and prop shape. The clay generations simplify the hair and shift the likeness slightly, so they must not drive face, hairstyle, colours, or ornament design.

Both primary sheets show four aligned full-body views at identical scale: front, three-quarter front, right-side profile, and back. The clay sheets mirror the same layout.

## Selection notes

- **Jay:** selected `v1`. It keeps the approved face, layered dark hair, plaid shirt, cuffed jeans, oxblood boots, strap, and axe-bass silhouette most closely across all four views. `v2` is kept as an alternate; it shows more of the axe body in the front and three-quarter views.
- **Sunghoon:** selected `v1`. It matches the approved gold belt buckle, crown tilt, puff-sleeve construction, boot trim, and star scepter. `v2` is kept as an alternate; it adds a blue belt gem that is not present in the approved front.

Raw candidates and Flow worker screenshots stay in this folder and [`clay/`](clay). Nothing in [`../approved`](../approved) or [`../selected`](../selected) was modified.

## Provenance

- **Generator:** Google Flow Create Image (Nano Banana 3 family) inside the signed-in account, driven by the dedicated headless Edge worker on localhost:9333. No desktop browsing or desktop input was used.
- **Reference inputs:** the approved Flow front renders in [`../approved`](../approved), passed directly to each primary job; each clay job used the selected coloured sheet as its reference.
- **Jobs:** [`../../flow-worker/jobs/jay_model_reference.json`](../../flow-worker/jobs/jay_model_reference.json), [`sunghoon_model_reference.json`](../../flow-worker/jobs/sunghoon_model_reference.json), [`jay_clay_model_reference.json`](../../flow-worker/jobs/jay_clay_model_reference.json), and [`sunghoon_clay_model_reference.json`](../../flow-worker/jobs/sunghoon_clay_model_reference.json).
- **Per-job records:** `*_record.json` beside each set of candidates.
- **Download integrity:** downloaded through Flow's own Download → Original size action; SHA-256 recorded in the manifest.

These are image references, not 3D assets. Character mesh work has not started yet.
