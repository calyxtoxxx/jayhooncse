# 2D base-image generation — actual status

## Google Flow: could not be used

`flow.google.com` was reachable only as a signed-out marketing page. No Google account/session or Flow credit was available in this environment. No access control was bypassed. **No Google Flow base image exists in this delivery.**

## Substitute probe: Pollinations anonymous / Sana

Four concept probes were generated with the only working no-key image route. They are retained as evidence and as loose mood/colour references, **not approved production bases**:

| Image | Useful for | Why rejected as a 3D base |
|---|---|---|
| [Jay full body](pollinations/jay_marshall_fullbody_v1.jpg) | Plaid overshirt + dark jeans silhouette, relaxed stance | No guitar, plaid is muddy/irregular, face has artefacts, black hair is short rather than curtain-parted, grey studio treatment, watermark, shoes partly cropped |
| [Jay close-up](pollinations/jay_marshall_closeup_v1.jpg) | Attractive stylized dark-haired portrait, hair volume, soft oval face | Not recognizably verified as Jay; shirt is solid burgundy rather than plaid; no vampire cue; watermark |
| [Sunghoon full body](pollinations/sunghoon_gumball_fullbody_v1.jpg) | Pink regal tailoring and swept-up dark hair | Generic pink prince rather than Prince Gumball's pink/purple puff-sleeve silhouette; no crown or scepter; feet cropped; circular/feather-like facial artefacts; watermark |
| [Sunghoon close-up](pollinations/sunghoon_gumball_closeup_v1.jpg) | Elegant stylized portrait, strong brow/nose | White suit and necktie, wrong costume entirely; black center-parted hair rather than structured off-centre quiff; watermark |

The service returned Sana output despite `model=flux`, at a 1-image/45-second anonymous limit. Prompts, request URLs, hashes and sizes are in [`pollinations/generation-manifest.json`](pollinations/generation-manifest.json). The generator is [`../tools/gen_concepts.py`](../tools/gen_concepts.py).

**Outcome:** base-image approval and AI image-to-3D from approved bases were not achieved. The 3D characters were therefore authored directly in Blender as original stylized interpretations, not reconstructed from these probes. See [`../reports/FINAL-STATUS.md`](../reports/FINAL-STATUS.md) for the honest overall production status.
