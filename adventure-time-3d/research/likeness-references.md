# Likeness reference trail — pass 2 (Flow base images)

**Purpose:** the first pass relied on the two supplied portraits plus generic descriptions. That
was not enough: the generated faces drifted into "generic handsome idol", and the 3D figures drifted
even further. Pass 2 builds a multi-photo identity reference for each person before generation.

No local Qwen image generation was used for pass 2. The base images were generated in Google Flow
with Nano Banana 3, 3:4, from the reference sheets in [`references/sheets/`](../references/sheets/).

## What was used in the reference sheets

### Jay

| Source | What it shows | What it was used for |
|---|---|---|
| `visual-direction/reference/jay.jpg` (supplied) | Official-style portrait, black centre-parted hair, white textured shirt, dark patterned tie; direct gaze; smooth jaw; full lips. | Primary front-face geometry, hairline, brow/eye spacing. |
| `references/people/jay-220624.jpg` (Kprofiles / 2022) | Upper-body event photo, lighter face, open collar; natural daylight. | Confirms full lips, rounded nose tip, cheek volume, ear/neck shape. |
| `references/people/jay-kprofiles.jpg` (2020 concept) | Strong rock styling, fur collar, dark eye makeup, intense gaze. | Confirms the sharper "cat-eye" potential and the Marshall rock attitude, not used for skin/hair colour. |
| `references/people/commons/june-2026.jpg` → `crops/jay-face-2026.jpg`, `crops/jay-full-2026.jpg` | June 2026 airport photo, neutral expression, black parted hair, olive jacket over black tee, black trousers, off-white shoes. | Recent natural face, real body proportions, relaxed stance, hair length, hands. |

### Sunghoon

| Source | What it shows | What it was used for |
|---|---|---|
| `visual-direction/reference/sunghoon.jpg` (supplied) | Official-style portrait, blue plaid overshirt, dark hair parted, calm direct gaze; long V-line, high nose. | Primary front-face geometry, brow/nose/mouth proportions. |
| `references/people/sunghoon-2026.png` (Wikimedia Commons, January 2026) | Tuxedo/black-tie portrait; high cheekbones, sharp jaw, visible moles, hair swept up. | Profile/three-quarter structure, moles, ear shape, "Ice Prince" bearing. |
| `references/people/sunghoon-kprofiles.jpg` (2020) | Cowboy hat / profile, wide-brim styling. | Side-profile nose/jaw check only. |
| `references/people/commons/june-2026.jpg` → `crops/sunghoon-face-2026.jpg`, `crops/sunghoon-full-2026.jpg` | June 2026 airport photo, neutral expression, natural brown wavy parted hair, black knit top, white trousers, white shoes, waving. | Recent natural face and hair, lean full-body proportions, long neck, sloping shoulders. |

## The June 2026 Commons photo

[File:Enhypen, June 2026.jpg](https://commons.wikimedia.org/wiki/File:Enhypen,_June_2026.jpg) —
3304×1858. The Wikipedia caption reads **"L–R: Jake, Jay, Sunghoon, Ni-Ki, Jungwon, and Sunoo"**;
the crop was checked against that order and against the supplied portraits:

- **Jay** = second from left, olive field jacket over black tee, black trousers, off-white shoes.
- **Sunghoon** = third from left, black knit top, white trousers, white shoes, wave.

The photo is valuable because it is neutral, recent, full-body and in daylight, so it is not
influenced by stage makeup or a concept-art colour grade.

Other Commons files reviewed but not used in the final sheets: `Enhypen members.jpg` (black-and-
white group leather shoot), `241014 Enhypen.jpg`, `ENHYPEN at EVERGREEN ENERGY 2023.png`. Some
additional Commons downloads returned HTTP 429 (rate limit); they were not needed.

## Observations that drove the prompts

**Jay**

- Softer, fuller oval face than Sunghoon; jaw tapers to a rounded chin rather than a long V.
- Thick, straight, feathery brows; inner ends sit close above the eyes. The small mole sits above
  the inner brow near the midline (glabella).
- Almond eyes with lifted outer corners; in motion they read sharper than the neutral portrait.
- Straight nose, soft rounded tip, defined alar wings; full lips with a clear Cupid's bow and a
  fuller lower lip.
- Black, dense, slightly wavy hair, near-centre curtain part with long face-framing pieces; in
  June 2026 it is longer and falls around the temples.
- 180 cm, dancer build: broad shoulders, trim waist, long legs. In the June 2026 photo the stance
  is relaxed, weight on one leg, hands low.

**Sunghoon**

- Longer V-line, narrower lower face, sharper jaw angle and chin; higher cheekbones.
- Pale porcelain skin, cool undertone; thicker, straighter, dense dark brows set lower.
- Strong double-lidded almond eyes; calm, level gaze; dark brown irises.
- High, straight, narrower nose with a crisp bridge; thinner upper lip, fuller lower; distinct
  philtrum.
- Three moles: beside the nose bridge near the inner eye, on the right cheek below the eye, and
  below the left corner of the mouth. In the June 2026 crop, the natural brown wavy hair is parted
  off-centre and the face reads much softer than the tuxedo portrait; both were kept in mind so
  the base image did not become a black-tie caricature.
- 181 cm, lean broad-shouldered build, long neck; upright skater posture.

## What the prompts enforced

Both prompts explicitly said the subject is **human**, not the supernatural counterpart, and
listed the real skin, eye colour, human ears, natural hair and no fangs/pointed ears. The Ooo
layer was restricted to wardrobe and props:

- Jay: buttoned red/charcoal plaid flannel, blue cuffed jeans, brownish-red/white low-top canvas
  sneakers, red axe-shaped electric guitar. No blue/grey skin, no fangs, no pointed ears, no bite
  mark.
- Sunghoon: hot-pink tunic with purple yoke/high collar, light-pink puff sleeves with magenta
  slits, gold crests/blue jewels, dark-pink trousers with purple seams, indigo-violet boots, small
  tilted gold crown **on natural dark hair**, red/white ermine cape, gold scepter with glossy pink
  gumball. No pink skin, no pink hair, no candy-body transformation.

The full prompt files are in `flow-shots/prompt-jay-v1.txt` and `flow-shots/prompt-sunghoon-v1.txt`.
The Flow projects are:

- Jay: <https://flow.google.com/project/ed038aa0-f3da-41e5-8851-e11ef9a5eb75>
- Sunghoon: <https://flow.google.com/project/e2afd9b2-a954-4740-9f36-521d1fd45b9f>

## Remaining limits

- These are AI editorial character images, not photographs. Faces are close interpretations of
  the references, not forensic likeness; the Jay result is slightly softer/rounder than his
  sharpest stage look, and the Sunghoon result is the stronger likeness.
- The Flow images are 1752×2336 JPEG full-body renders; they are not transparent cut-outs and not
  yet a 3D asset.
- The previous 3D models and film were made before these base images and do not match them. They
  are archived; they should not be used as evidence of this likeness set.

For the earlier factual/canon research (heights, positions, ENHYPEN vampire era, "Ice Prince",
Marshall Lee/Prince Gumball canon, source citations and uncertainty log), see
[`character-bible.md`](character-bible.md) and [`sources.md`](sources.md).
