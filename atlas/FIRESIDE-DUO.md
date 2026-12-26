# Jay & Sunghoon: living at the fireside

Marshall Lee (Jay) and Prince Gumball (Sunghoon) are now **ambient residents of the Hill world**. They are humanoid cutout characters with Jay's and Sunghoon's faces, built from the project's reference-derived character art. They are not a feature panel: there is no Meet Duo button, nameplate, ring, prompt, dialogue box or special mode for them.

They spend their time on the actual fireside terrace: making music, warming up, resting, practising with the staff, looking out from the brow, walking their favourite stretches and heading back to the fire. Everything happens in the world and continues while you orbit, walk, tour or take photos.

## Open it

The local server is running at:

- <http://127.0.0.1:8123/index.html?v=20261226-livingworld>

From a fresh terminal:

```powershell
cd atlas\web
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
# open http://127.0.0.1:8123/index.html?v=20261226-livingworld
```

Choose **Fireside** in the usual destination rail, or press `5`. `?residents=0` hides them for clean environment captures.

## What they do on their own

- **Jay / Marshall Lee** stays mostly on the left of the fire. He plays his axe bass for about eleven seconds, strolls between nearby spots, rests, warms himself by the fire, plays again, then sometimes walks out along the south rim to the brow, takes in the view for eight seconds and wanders back.
- **Sunghoon / Prince Gumball** stays on the right of the fire. He practises slow flourishes with his staff, walks a short right-hand loop, rests, looks out across the hill, practises again, then sometimes takes an eastern walk up to the brow, watches the view and returns.
- **They react to one another naturally.** When Jay makes music within sight of Sunghoon, Sunghoon gently keeps time; when Sunghoon practises his staff flourishes nearby, Jay taps along. No text or social meter is involved.
- **They greet a visitor without UI.** If you walk up within about 4.6 m, the nearest resident pauses for a small riff or a courtly twirl, with a personal cooldown so it does not repeat endlessly.
- **Clicking one is wordless.** In Orbit view, a short click (not a drag) makes Jay play a quick riff or Sunghoon perform a flourish. Notes or star glints appear in the scene and the character resumes what it was doing. The camera does not cut away, no panel opens, and no mode changes. A pointer cursor over a figure is the only browser affordance.
- **They are ordinary world motion.** Each stands on the terrain height, has a soft ground shadow, faces its screen-space direction of travel, bobs while walking, and keeps moving during photo mode and the guided tour.

## Safe routes

The characters only use the ground-level terrace and nearby brow paths. At startup every walking segment is sampled every 0.3 m and checked for:

- clearance of **0.78 m** from every solid collider that overlaps the figure's height range;
- local terrain grade below **22%**;
- terrain height sampled directly at each point, never the elevated walk surfaces.

If an excursion fails a check it is omitted from that resident's day. Home loops are checked too, with a stationary fallback if a route were ever blocked. The earlier Sunghoon loop near the large logs was replaced with a clear right-hand loop.

## Likeness and assets

Only two in-world sprites are needed:

- `atlas/assets/characters/jay.webp` — Marshall Lee / Jay: fangs, soft black hair, red tartan, axe bass, dark jeans and cherry boots.
- `atlas/assets/characters/sunghoon.webp` — Prince Gumball / Sunghoon: crown, jewel-and-gold rose coat, raspberry trousers, purple boots and blue-star staff.

They were background-matted, trimmed and exported as small RGBA WebPs from `character-production/flow-output/approved/jay_marshall_front.jpg` and `sunghoon_gumball_front.jpg`. `atlas/web/stage-assets.mjs` copies the `characters` folder to `atlas/web/assets/characters/` with the rest of the world assets. No heavy GLBs are required.

## Code map

| Area | Location |
|---|---|
| Residents, plans, route checks, motion and particles | `atlas/web/app.js`, section `Marshall Lee (Jay) & Prince Gumball (Sunghoon): living at the fireside` |
| Per-frame update | `updateResidents(dt, t)` called from `animate()` |
| Wordless click and hover raycast | immediately after `await buildResidents()` in `app.js` |
| Fireside camera and mobile pull-back | `VIEWS.fireside` and the portrait override in `goTo()` |
| Asset staging | `atlas/web/stage-assets.mjs` |
| Live test scripts and evidence | `reports/atlas-duo-test/` |

The old dialogue showcase UI and its state/actions were removed from both `index.html` and `app.js`. `E` is once again only the campfire light switch. There is no startup character toast or extra toolbar button. The Fireside tour caption and HUD now describe the campfire itself, and the help sheet does not mention any character-specific controls.

## Verification

Checked in headless Edge against the live local server:

- Booted the world with two residents. The DOM contains **no** dialogue, prompt or Meet Duo button; the toolbar has only Walk, Tour, Photo and Help; none of the removed copy (Meet Duo, Play a riff, Royal wave, Click Jay or Sunghoon) appears in the page; the help sheet contains no character copy.
- Ran **180 seconds** of stepped resident time with no page exceptions:
  - Jay performed `music`, `rest`, `warm` and `view`, walked **36.23 m**, stayed **4.06–9.35 m** from the fire centre and completed a full plan cycle (18 beats, including the south-rim excursion).
  - Sunghoon performed `staff`, `rest`, `look` and `view`, walked **39.13 m**, stayed **7.35–16.06 m** from the fire centre and completed a full plan cycle (19 beats, including the east-brow excursion).
  - All positions remained finite; excursion paths passed the created-in-world collider and grade validator.
- A real browser click on Jay started a wordless `riff` reaction with two note sprites, no dialogue element and no body mode class.
- Walking up to Jay triggered the small `riff` greeting with the 24-second cooldown.
- `E` toggled the fire normally in both Orbit and Walk mode, and pressing `E` near the characters no longer opens anything.
- The fresh screenshot at 1280 × 800 shows Jay playing music on the left, Sunghoon practising on the right, the fire between them, and only the world's ordinary HUD. No labels, rings, cards or prompts.
- `node --check atlas/web/app.js` passes.

Evidence: `reports/atlas-duo-test/final-living-fireside.png`.

## Honest limits

- They are **2D camera-facing cutout humanoids**, not skinned 3D rigs. They do not have a back view, individually articulated limbs, lip sync or voice.
- Their lives happen around the **Hill / fireside and its nearby brow paths**, not in every kingdom.
- They are not player-blocking or interactable through a dialogue tree. The only direct interaction is a wordless in-world reaction to a click or a walk-up greeting.
- Faces and outfits come from the project's existing fan-made, reference-derived character art, so likeness is limited by those source plates.
