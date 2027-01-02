# Atlas

The primary application is the Three.js world in `web/`.

```powershell
cd atlas\web
npm ci
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
```

Destinations: World, Hill, Candy Kingdom, Ice Kingdom. Fireside, Candy Market and Frozen Lake are internal camera presets.

- `assets/` — authoritative runtime asset source.
- `benchmark/` — authored GLB exports, `.blend` sources, scripts and validation.
- `web/` — runtime (`index.html`, `app.js` entry, ES modules) and staging.
- `research/` — research material and HDR sources.
- `qa-cleanup/` — before/after cleanup screenshots.
- `FIRESIDE-DUO.md` — Jay and Sunghoon runtime notes.

The Bevy prototype is archived at `../archive/bevy-prototype/`.
