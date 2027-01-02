# Google Flow base images — approved production references

Status: **complete and inspected** (22 Dec 2026). Generated inside the user's signed-in Google Flow account using the dedicated background worker profile. The earlier Pollinations probes in [`../concepts`](../concepts) are rejected and were not used for these generations.

## Selected approved images

| Character | Front | Three-quarter | Side | Back | Close-up |
|---|---|---|---|---|---|
| Jay / Marshall Lee | [jay_marshall_front.jpg](selected/jay_marshall_front.jpg) | [jay_threequarter_approved.jpg](selected/jay_threequarter_approved.jpg) | [jay_side_approved.jpg](selected/jay_side_approved.jpg) | [jay_back_approved.jpg](selected/jay_back_approved.jpg) | [jay_closeup_approved.jpg](selected/jay_closeup_approved.jpg) |
| Sunghoon / Prince Gumball | [sunghoon_gumball_front.jpg](selected/sunghoon_gumball_front.jpg) | [sunghoon_threequarter_approved.jpg](selected/sunghoon_threequarter_approved.jpg) | [sunghoon_side_approved.jpg](selected/sunghoon_side_approved.jpg) | [sunghoon_back_approved.jpg](selected/sunghoon_back_approved.jpg) | [sunghoon_closeup_approved.jpg](selected/sunghoon_closeup_approved.jpg) |

Curated boards: [Jay turnaround](boards/jay_turnaround_sheet.jpg) · [Sunghoon turnaround](boards/sunghoon_turnaround_sheet.jpg) · [hero diptych](boards/hero_bases_diptych.jpg). The sheets are composed from the selected individual images; they are not additional AI generations.

Machine-readable choices, dimensions and SHA-256: [`selected/manifest.json`](selected/manifest.json).

## How they were produced

- **Environment:** signed-in Google Flow, accessed by a persistent headless Edge worker on localhost only, separate from the desktop. The user signed in once in a dedicated worker window; session cookies were captured over the worker's own debugging connection and injected into the headless worker. No desktop browsing was used for generation.
- **Identity inputs:** curated editorial originals from [`../references`](../references):
  - Jay: `jay_10_airport_2025_green_polo.jpg` (clear frontal face, calm natural expression).
  - Sunghoon: `sunghoon_10_press_2026_closeup.jpg` (clear frontal face, structured dark hair, strong brows).
- **Generation:** Flow's Create Image agent mode (Nano Banana family). Each prompt explicitly told Flow to use the attached photo only for facial identity and ignore its original clothes/background. Aspect ratio 9:16 for full-body views, 3:4 for close-ups. Each job returned two candidates; original 2K files were downloaded through Flow's own Download → Original size (2K) action.
- **Consistency:** after selecting the strongest front concept for each character, subsequent three-quarter, side, back and close-up prompts used that approved front as the reference, requesting the exact same face, hair, costume, colours and proportions.
- **File integrity:** all selected files are 1530×2720 (full body) or 1752×2336 (close-up) JPEGs and were opened and visually inspected. Some raw downloads had a `.png` name but JPEG bytes; selected files use the correct `.jpg` extension.

## Candidate selection and iteration

Each first front job produced two options. Both were inspected; the second was selected for each:

- **Jay:** candidate 2 has the stronger plaid contrast, clearer tailored shirt collar, richer layered hair silhouette, more neutral/recognizable facial proportions, and the best complete axe-bass silhouette (crimson wooden body, steel blade edging visible at the hip, long neck and headstock above the opposite shoulder). Candidate 1 was retained too.
- **Sunghoon:** candidate 2 has the more faithful pink tunic with broad purple brocade yoke, clean gold filigree, balanced star scepter and a more natural face. Candidate 1 has a brighter compass star and darker styling but its tunic reads more rose/magenta.

Then each character was expanded with targeted prompts; for every view two alternatives were generated. Selected alternatives:

- **Jay three-quarter:** v1 — clear head turn and half-smile, strong silhouette.
- **Jay side:** v2 — clean facing-right profile; v1 had the guitar headstock intersecting the face silhouette.
- **Jay back:** v1 — reveals the entire axe-bass and correct strap crossing. v2 was an extra variant, not selected.
- **Jay close-up:** v1 — warm subtle smile with tiny fangs, excellent eye and hair detail. v2 retained as alternate.
- **Sunghoon three-quarter:** v1 — more visibly turned and confident with hand on hip; v2 retained as alternate.
- **Sunghoon side:** v1 — genuine clean side profile holding the sapphire staff. v2 retained as alternate.
- **Sunghoon back:** v1 — clear back of crown, purple yoke embroidery, puff sleeves, bows and the scepter.
- **Sunghoon close-up:** v2 — clear face with crown, purple collar and blue sapphire brooch, with the star scepter in frame. v1 (pure portrait) retained as alternate.

No selected output has visible text, logos, watermarks or borders. Face identity is a strong stylized interpretation of the referenced person, not a biometric guarantee; likeness varies slightly between generated views, as expected from generative models.

## Provenance files

- Per-job prompts: `../flow-worker/jobs/*.json` and `../flow-worker/prompt-*-v1.txt`.
- Per-job timestamps, project URLs, returned image sources and download hashes: `*_record.json` in this folder.
- Raw candidates and alternate variants: `jay/` and `sunghoon/`.
- Headless driver: [`../flow-worker/make.mjs`](../flow-worker/make.mjs).

## Downstream 3D note

These images are the approved visual source for reconstruction. They are not themselves 3D assets. A local TripoSR probe under [`../reconstruction`](../reconstruction) was inspected and is far too muddy/coarse to be the finished model; it is kept only as a negative baseline. Any final 3D asset must preserve the faces, silhouettes, materials and props established here.

## 3D model reference pass (23 Dec 2026)

New Google Flow generations made before native character modelling: a coloured four-view turnaround (primary design lock) and an untextured clay turnaround (secondary geometry study) for each character, all 2720×1530.

| Character | Primary coloured turnaround | Clay geometry study |
|---|---|---|
| Jay / Marshall Lee | [jay_model_turnaround.jpg](model-references/selected/jay_model_turnaround.jpg) | [jay_clay_turnaround.jpg](model-references/selected/jay_clay_turnaround.jpg) |
| Sunghoon / Prince Gumball | [sunghoon_model_turnaround.jpg](model-references/selected/sunghoon_model_turnaround.jpg) | [sunghoon_clay_turnaround.jpg](model-references/selected/sunghoon_clay_turnaround.jpg) |

Selection rationale, provenance, hashes, and modelling rules are in [`model-references/README.md`](model-references/README.md) and [`model-references/selected/manifest.json`](model-references/selected/manifest.json).
