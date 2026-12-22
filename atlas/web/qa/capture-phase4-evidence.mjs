// Phase 4 follow-up evidence: horizon massifs, authored Rock Candy ridge,
// authored avenue lollipop trees and the rebuilt Ice marsh/pool.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.join(__dirname, 'reports', 'current', 'phase4-evidence');
fs.mkdirSync(outDir, { recursive: true });
const server = await startStaticServer(path.resolve(__dirname, '..'));
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 5200 });
  const ev = browser.evaluate;
  await ev(`(() => { const s=document.createElement('style'); s.id='phase4-evidence-clean'; s.textContent='#hud,#places{display:none!important}'; document.head.appendChild(s); return true; })()`);
  const th = async (x, z) => ev(`__atlasDebug.terrainHeight(${x},${z})`);
  const layout = JSON.parse(await ev(`JSON.stringify((()=>{
    const R=__atlasDebug.env.records;
    const objs=(kind)=>R.filter(r=>r.kind===kind).map(r=>({kind:r.kind,key:r.assetKey||'',x:r.footprint.x,z:r.footprint.z,r:r.footprint.r||0}));
    const hz=__atlasDebug.scene.getObjectByName('phase4_authored_horizon_ranges');
    return { lolli:objs('candy-lollipop'), ridge:objs('rock-candy'), horizon:!!hz,
      lake:R.filter(r=>r.kind==='ice-lake').map(r=>({x:r.footprint.x,z:r.footprint.z,key:r.assetKey,minY:r.bounds.min.y,maxY:r.bounds.max.y})),
      dressing:(()=>{const g=__atlasDebug.scene.getObjectByName('phase4_ice_pool_marsh_dressing'); return g?g.children.length:0;})()
    };
  })())`));
  const C = { x: 455, z: -325 }, I = { x: -470, z: 190 };
  const bc = await th(C.x, C.z), bi = await th(I.x, I.z);
  const shots = [];
  const add = (name, pos, target, fov = 46) => shots.push({ name, pos: pos.map((v) => +v.toFixed(2)), target: target.map((v) => +v.toFixed(2)), fov });

  // Horizon: actual grounded mountain ranges from a low/mid hill view.
  add('h01-horizon-ranges-midview', [250, 116, 380], [230, 48, -300], 58);
  add('h02-horizon-ranges-ice-side', [-125, 48, 262], [-430, 40, -45], 56);

  // Rock Candy ridge (12 authored multi-peak crystal mountains).
  const ridge = layout.ridge.filter((r) => r.key.startsWith('Phase4_'));
  if (ridge.length) {
    const ax = ridge.reduce((s, r) => s + r.x, 0) / ridge.length, az = ridge.reduce((s, r) => s + r.z, 0) / ridge.length;
    let dx = ax - C.x, dz = az - C.z; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    const camx = C.x + dx * L * 0.62, camz = C.z + dz * L * 0.62;
    add('r01-candy-rockcandy-ridge-wide', [camx, (await th(camx, camz)) + 30, camz], [ax, bc + 27, az], 57);
    for (const [suffix, key] of [['r02-rose-quartz-massif', 'Phase4_CandyRockCandyA'], ['r03-mint-geode-crags', 'Phase4_CandyRockCandyB'], ['r04-berry-sherbet-spires', 'Phase4_CandyRockCandyC']]) {
      const r = ridge.find((q) => q.key === key);
      if (!r) continue;
      const idx = ridge.indexOf(r);
      const a = Math.atan2(r.z - C.z, r.x - C.x) + 0.28 + (idx % 3) * 0.12;
      const info = JSON.parse(await ev(`JSON.stringify({h:__atlasDebug.getAssetInfo('${key}').max.y - __atlasDebug.getAssetInfo('${key}').min.y})`));
      const dist = 62 + info.h * 0.28;
      const px = r.x + Math.cos(a) * dist, pz = r.z + Math.sin(a) * dist;
      const ty = (await th(r.x, r.z)) + info.h * 0.43;
      add(suffix, [px, (await th(px, pz)) + info.h * 0.38, pz], [r.x, ty, r.z], 49);
    }
  }
  // Authored avenue lollipop trees (one portrait per design + avenue overview).
  const lolli = layout.lolli.filter((r) => r.key.startsWith('Phase4_'));
  if (lolli.length) {
    for (const [suffix, key] of [['l01-peppermint-pinwheel-tree', 'Phase4_CandyLollipopTreeA'], ['l02-caramel-toffee-triple', 'Phase4_CandyLollipopTreeB'], ['l03-sugar-rose-lollipop-bower', 'Phase4_CandyLollipopTreeC']]) {
      const r = lolli.find((q) => q.key === key);
      if (!r) continue;
      let dx = r.x - C.x, dz = r.z - C.z; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
      const tx = -dz, tz = dx;
      const px = r.x + dx * 16.5 + tx * 4.5, pz = r.z + dz * 16.5 + tz * 4.5;
      const gy = await th(r.x, r.z);
      add(suffix, [px, (await th(px, pz)) + 6.8, pz], [r.x, gy + 7.6, r.z], 46);
    }
    const ax = lolli.reduce((s, r) => s + r.x, 0) / lolli.length, az = lolli.reduce((s, r) => s + r.z, 0) / lolli.length;
    let dx = ax - C.x, dz = az - C.z; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    const px = C.x + dx * (L + 42), pz = C.z + dz * (L + 42);
    add('l04-candy-avenue-lollipop-grove', [px, (await th(px, pz)) + 11.5, pz], [ax, bc + 8, az], 54);
  }
  // Ice marsh/pool.
  add('p01-ice-marsh-overview', [-259, 32.5, 158], [-322, 23, 94], 52);
  add('p02-ice-polynya-brash-detail', [-253, 25.2, 128], [-269, 21.2, 114], 46);
  { const a = 2.72, lx = -315 + Math.cos(a) * 74, lz = 98 + Math.sin(a) * 62; add('p03-ice-shore-boulders', [lx, 23.7, lz], [-315 + Math.cos(a) * 60, 21.3, 98 + Math.sin(a) * 48], 46); }
  { const a = 1.18, tx = -315 + Math.cos(a) * 66, tz = 98 + Math.sin(a) * 53.5; add('p04-ice-dead-tree-snag', [tx + Math.cos(a) * 11 - Math.sin(a) * 5, 23.4, tz + Math.sin(a) * 11 + Math.cos(a) * 5], [tx, 25.2, tz], 47); }
  { const a = 3.62, lx = -315 + Math.cos(a) * 68, lz = 98 + Math.sin(a) * 55.5; add('p05-ice-frozen-reeds', [lx, 22.8, lz], [-315 + Math.cos(a) * 59, 21.5, 98 + Math.sin(a) * 47], 43); }
  add('p06-ice-shelf-strata-detail', [-339, 22.6, 147], [-325, 21.15, 132], 45);

  const manifest = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', viewport: '1600x900', shots: [], layout };
  for (const s of shots) {
    if (process.env.SHOTS && !process.env.SHOTS.split(',').includes(s.name)) continue;
    await ev(`(() => { const d=__atlasDebug; d.camera.fov=${s.fov}; d.camera.updateProjectionMatrix(); d.camera.position.set(${s.pos.join(',')}); d.controls.target.set(${s.target.join(',')}); d.controls.update(); return true; })()`);
    await sleep(850);
    await browser.screenshot(path.join(outDir, s.name + '.jpg'));
    manifest.shots.push({ ...s, file: `phase4-evidence/${s.name}.jpg` });
    console.log('captured', s.name);
  }
  manifest.pageExceptions = browser.errors; manifest.consoleErrors = browser.consoleErrors;
  fs.writeFileSync(path.join(__dirname, 'reports', 'current', 'phase4-evidence.json'), JSON.stringify(manifest, null, 2));
} catch (e) {
  console.error('PHASE 4 EVIDENCE ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
