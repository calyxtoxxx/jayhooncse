# Atlas

The primary application is the Three.js world in `web/`.

```powershell
cd atlas\web
npm install
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
```

Destinations: World, Hill, Candy Kingdom, Ice Kingdom. Fireside, market and frozen lake are internal camera presets.

- `assets/` — authoritative asset source.
- `benchmark/` — authored GLB exports, `.blend` sources, scripts and validation.
- `web/` — runtime (`index.html`, `app.js`) and staging.
- `research/` — research material and HDR sources.
- `FIRESIDE-DUO.md` — Jay and Sunghoon runtime notes.

The Bevy prototype is archived at `../archive/bevy-prototype/`.
