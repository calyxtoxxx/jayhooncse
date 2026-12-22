// Phase 3 geometry evidence: close-up live-world plates of each repaired
// location. Original 21 views are never changed; this script only adds
// additional close-ups stored separately in reports/current/phase3-evidence/.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const outDir = path.join(__dirname, 'reports', 'current', 'phase3-evidence');
fs.mkdirSync(outDir, { recursive: true });
const server = await startStaticServer(webRoot);
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 4200 });
  const ev = browser.evaluate;
  await ev(`(() => { const s=document.createElement('style'); s.id='phase3-evidence-clean'; s.textContent='#hud,#places{display:none!important}'; document.head.appendChild(s); return true; })()`);
  const th = async (x, z) => ev(`__atlasDebug.terrainHeight(${x},${z})`);
  const layout = JSON.parse(await ev(`JSON.stringify((()=>{
    const d=__atlasDebug,R=d.env.records;
    const wp=(r)=>{ if(!r||!r.root)return null; const v=new d.THREE.Vector3(),q=new d.THREE.Quaternion(),f=new d.THREE.Vector3(0,0,-1); r.root.getWorldPosition(v); r.root.getWorldQuaternion(q); f.applyQuaternion(q); return {id:r.id,key:r.assetKey||r.kind,x:+v.x.toFixed(2),y:+v.y.toFixed(2),z:+v.z.toFixed(2),fx:+f.x.toFixed(3),fz:+f.z.toFixed(3),sy:+(r.support?.supportY??v.y).toFixed(2),fy:+(r.footprint?.x??v.x).toFixed(2),fz0:+(r.footprint?.z??v.z).toFixed(2)}; };
    const find=(fn)=>wp(R.find(fn));
    const towers=R.filter(r=>r.kind==='candy-tower').map(wp);
    return {
      world:d.world,
      towers,
      gate:find(r=>r.kind==='candy-gate'),
      houseG:find(r=>r.assetKey==='Phase3_CandyHouseG'),
      houseH:find(r=>r.assetKey==='Phase3_CandyHouseH'),
      hamlet:find(r=>r.kind==='candy-hamlet-house'&&r.assetKey==='Phase3_CandyHamletB'),
      cotton:find(r=>r.kind==='cotton-tree'&&r.assetKey==='Phase3_CandyCottonTreeB'),
      cottonC:find(r=>r.kind==='cotton-tree'&&r.assetKey==='Phase3_CandyCottonTreeC'),
      iglooB:find(r=>r.kind==='igloo'&&r.assetKey==='Phase3_IceIglooB'),
      iglooA:find(r=>r.kind==='igloo'&&r.assetKey==='Phase3_IceIglooA'),
      penguin:find(r=>r.kind==='penguin'&&r.assetKey==='Phase3_IcePenguinA'),
      golem:find(r=>r.kind==='snow-golem'&&r.assetKey==='Phase3_IceGolem'),
      flag:find(r=>r.kind==='flag'),
      banner:find(r=>r.kind==='ice-wall-banner'),
      well:find(r=>r.kind==='village-well'),
      fir:find(r=>r.kind==='fir'&&r.assetKey==='Phase3_GrassFirA'),
      swamp:window.__phase2GrassSummary?.swamp ? {x:window.__phase2GrassSummary.swamp.x,z:window.__phase2GrassSummary.swamp.z,dock:window.__phase2GrassSummary.swamp.dock} : null,
      dock:find(r=>r.kind==='Phase3_SwampDock'),
      banners:window.__phase2GrassSummary?.banners||0,
    };
  })())`));
  const c = { x: 455, z: -325 }, ice = { x: -470, z: 190 };
  const bc = await th(c.x, c.z), bi = await th(ice.x, ice.z);
  const shots = [];
  const add = (name, pos, target, fov = 46) => shots.push({ name, pos: pos.map((v) => +v.toFixed(2)), target: target.map((v) => +v.toFixed(2)), fov });
  const nearGround = async (x, z, up) => (await th(x, z)) + up;
  // --- Candy close-ups ------------------------------------------------------
  add('c01-candy-castle-entrance', [c.x - 49, bc + 22, c.z + 25], [c.x - 3, bc + 37, c.z + 1], 50);
  add('c02-candy-castle-upper', [c.x - 29, bc + 36, c.z + 13], [c.x - 1, bc + 51, c.z], 45);
  const tB = layout.towers.find((t) => t.key === 'Phase3_CandyTowerB') || layout.towers[1];
  const tD = layout.towers.find((t) => t.key === 'Phase3_CandyTowerD') || layout.towers[3];
  const tF = layout.towers.find((t) => t.key === 'Phase3_CandyTowerF') || layout.towers[5];
  for (const [name, t, dist, up] of [['c03-candy-tower-peppermint-lighthouse', tB, 24, 15], ['c04-candy-tower-macaron-pagoda', tD, 23, 16], ['c05-candy-tower-soda-bottle', tF, 22, 14]]) {
    if (!t) continue;
    const dx = t.x - c.x, dz = t.z - c.z, L = Math.hypot(dx, dz) || 1;
    const rx = dx / L, rz = dz / L, tx = -rz, tz = rx;
    add(name, [t.x + rx * dist + tx * 6, bc + up, t.z + rz * dist + tz * 6], [t.x, bc + up + 13, t.z], 52);
  }
  if (layout.gate) { add('c06-candy-gate-front', [layout.gate.fy - 43, bc + 18, layout.gate.fz0 + 12], [layout.gate.fy, bc + 22, layout.gate.fz0], 51); }
  { const a = 2.28, rr = 114; add('c07-candy-wall-bay', [c.x + Math.cos(a) * rr, bc + 8.5, c.z + Math.sin(a) * rr], [c.x + Math.cos(a) * 91, bc + 11.5, c.z + Math.sin(a) * 91], 48); }
  if (layout.houseG) { const h = layout.houseG, d = 13.5; add('c08-candy-marzipan-inn', [h.x + h.fx * d + 4, bc + 6.6, h.z + h.fz * d + 2], [h.x, bc + 5.4, h.z], 49); }
  if (layout.houseH) { const h = layout.houseH, d = 13.0; add('c09-candy-toy-emporium', [h.x + h.fx * d - 4, bc + 6.4, h.z + h.fz * d + 2], [h.x, bc + 5.8, h.z], 49); }
  if (layout.hamlet) { const h = layout.hamlet, d = 11.5; add('c10-candy-peppermint-hamlet', [h.x + h.fx * d + 3, (await th(h.x + h.fx * d + 3, h.z + h.fz * d + 3)) + 2.4, h.z + h.fz * d + 3], [h.x, bc + 4.0, h.z], 47); }
  if (layout.cotton) { const h = layout.cotton, d = 14.5; add('c11-candy-lollipop-bouquet', [h.x + h.fx * d + 4, (await th(h.x + h.fx * d + 4, h.z + h.fz * d + 3)) + 2.6, h.z + h.fz * d + 3], [h.x, bc + 5.4, h.z], 50); }
  if (layout.cottonC) { const h = layout.cottonC, d = 23.5; add('c12-candy-waffle-softserve-tree', [h.x + h.fx * d - 5, (await th(h.x + h.fx * d - 5, h.z + h.fz * d + 5)) + 5.2, h.z + h.fz * d + 5], [h.x, bc + 5.2, h.z], 49); }
  // --- Ice close-ups --------------------------------------------------------
  add('i01-ice-mountain-portal', [ice.x + 78, bi + 34, ice.z - 13], [ice.x + 4, bi + 51, ice.z - 7], 49);
  add('i02-ice-mountain-southhall', [ice.x + 22, bi + 37, ice.z + 70], [ice.x - 8, bi + 48, ice.z + 28], 53);
  { const a = 2.42, rr = 113; add('i03-ice-curtain-wall-bay', [ice.x + Math.cos(a) * rr, 21 + 8.5, ice.z + Math.sin(a) * rr], [ice.x + Math.cos(a) * 104, 21 + 12.5, ice.z + Math.sin(a) * 104], 48); }
  { const a = 3.65, rr = 108; add('i04-ice-curtain-wall-tower', [ice.x + Math.cos(a) * rr, 21 + 17, ice.z + Math.sin(a) * rr], [ice.x + Math.cos(a) * 104, 21 + 21, ice.z + Math.sin(a) * 104], 48); }
  if (layout.iglooB) { const h = layout.iglooB, d = 12; add('i05-ice-community-igloo', [h.x + h.fx * d + 3, 21 + 3.8, h.z + h.fz * d + 3], [h.x, 21 + 2.4, h.z], 48); }
  if (layout.iglooA) { const h = layout.iglooA, d = 9.5; add('i06-ice-classic-igloo', [h.x + h.fx * d - 2.5, 21 + 2.8, h.z + h.fz * d + 3], [h.x, 21 + 2.1, h.z], 47); }
  if (layout.penguin) { const h = layout.penguin, d = 4.6; add('i07-ice-penguin', [h.x + h.fx * d + 1.4, 21 + 1.35, h.z + h.fz * d + 1.4], [h.x, 21 + 1.05, h.z], 38); }
  if (layout.golem) { const h = layout.golem, d = 8.5; add('i08-ice-snow-golem', [h.x + h.fx * d + 2.2, 21 + 2.5, h.z + h.fz * d + 2.2], [h.x, 21 + 2.0, h.z], 44); }
  if (layout.flag) { const h = layout.flag, d = 7; add('i09-ice-district-flag', [h.x + 4.4, 21 + 2.2, h.z + d], [h.x, 21 + 2.6, h.z], 44); }
  if (layout.banner) { const h = layout.banner, dx = h.x - ice.x, dz = h.z - ice.z, L = Math.hypot(dx, dz) || 1, d = 13; add('i10-ice-heraldic-banner', [h.x + dx / L * d + 1.5, 21 + 20.4, h.z + dz / L * d + 1.5], [h.x, 21 + 19.2, h.z], 43); }
  add('i11-ice-jetty-detail', [ice.x + 150, 21 + 3.1, ice.z - 55], [ice.x + 124, 21 + 1.0, ice.z - 62], 49);
  add('i12-ice-pool-floes', [ice.x + 171, 21 + 5.2, ice.z - 96], [ice.x + 145, 21 + 0.6, ice.z - 80], 48);
  // --- Grass close-ups ------------------------------------------------------
  if (layout.well) { const h = layout.well, cx = h.x - 7.8, cz = h.z - 1.2, cy = await nearGround(cx, cz, 2.25); add('g01-grass-well-shaded-side', [cx, cy, cz], [h.x, h.y + 2.7, h.z], 42); }
  if (layout.swamp) {
    const s = layout.swamp;
    add('g02-grass-swamp-pool', [s.x + 13.5, (await th(s.x + 13.5, s.z + 11.5)) + 5.8, s.z + 11.5], [s.x - 1.0, (await th(s.x - 1.0, s.z - 1.0)) + 0.5, s.z - 1.0], 53);
    if (s.dock) add('g03-grass-swamp-dock-punt', [s.dock.x - 9.5, s.dock.y + 3.0, s.dock.z + 5.0], [s.dock.x - 1.5, s.dock.y - 0.1, s.dock.z + 0.5], 46);
    add('g04-grass-swamp-lilies', [s.x + 6.8, (await th(s.x + 6.8, s.z + 5.2)) + 1.45, s.z + 5.2], [s.x + 2.4, (await th(s.x + 2.4, s.z + 1.2)) + 0.25, s.z + 1.2], 43);
  }
  if (layout.fir) { const h = layout.fir; const cx = h.x + 8.5, cz = h.z + 4.5; add('g05-grass-authored-fir', [cx, (await th(cx, cz)) + 2.2, cz], [h.x, h.y + 6.0, h.z], 48); }
  // The first authored fir record may hang below; adjust target using terrain
  // at the tree root instead of relying on a fixed world y.
  if (layout.fir) { const h = layout.fir; const gy = await th(h.fx, h.fz0); const s = shots.find((x) => x.name === 'g05-grass-authored-fir'); s.target[1] = gy + 6.0; }
  add('g06-grass-treehouse-surroundings', [54, 38, 70], [0, 29, 0], 48);
  const manifest = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', viewport: '1600x900', shots: [], layout };
  for (const s of shots) {
    if (process.env.SHOTS && !process.env.SHOTS.split(',').includes(s.name)) continue;
    await ev(`(() => { const d=__atlasDebug; d.camera.fov=${s.fov}; d.camera.updateProjectionMatrix(); d.camera.position.set(${s.pos.join(',')}); d.controls.target.set(${s.target.join(',')}); d.controls.update(); return true; })()`);
    await sleep(800);
    const file = path.join(outDir, s.name + '.jpg');
    await browser.screenshot(file);
    manifest.shots.push({ ...s, file: `phase3-evidence/${s.name}.jpg` });
    console.log('captured', s.name);
  }
  manifest.pageExceptions = browser.errors; manifest.consoleErrors = browser.consoleErrors;
  fs.writeFileSync(path.join(__dirname, 'reports', 'current', 'phase3-evidence.json'), JSON.stringify(manifest, null, 2));
} catch (e) {
  console.error('PHASE 3 EVIDENCE ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
