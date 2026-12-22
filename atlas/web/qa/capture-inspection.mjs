// Multi-angle visual inspection capture. Writes JPEG plates + manifest proof
// for the world audit (Node 22+; no extra dependencies).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const outDir = path.join(__dirname, 'reports', 'current', 'shots');
fs.mkdirSync(outDir, { recursive: true });
const server = await startStaticServer(webRoot);
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=1', waitMs: 4500 });
  const ev = browser.evaluate;
  await ev(`(() => { const s=document.createElement('style'); s.id='inspection-clean'; s.textContent='#hud,#places{display:none!important}'; document.head.appendChild(s); return true; })()`);
  const th = async (x, z) => ev(`__atlasDebug.terrainHeight(${x},${z})`);
  const layout = JSON.parse(await ev(`JSON.stringify({
    cots: __atlasDebug.env.records.filter(r=>r.kind==='cottage').map(r=>({x:r.root.position.x,z:r.root.position.z,y:r.root.position.y,rot:r.root.rotation.y})),
    stalls: __atlasDebug.env.records.filter(r=>['stallRed','stallGreen','stall'].includes(r.kind)).map(r=>({kind:r.kind,x:r.root.position.x,z:r.root.position.z,y:r.root.position.y,rot:r.root.rotation.y})),
    hams: __atlasDebug.env.records.filter(r=>r.kind==='candy-hamlet-house').map(r=>({x:r.root.position.x,z:r.root.position.z,y:r.root.position.y})),
    firs: __atlasDebug.env.records.filter(r=>r.kind==='fir').slice(0,12).map(r=>({x:r.root.position.x,z:r.root.position.z})),
    well: window.__hamletSummary?.well || null,
  })`));
  const W = { candy: [455, 30, -325], ice: [-470, 21, 190] };
  const shots = [];
  const add = (name, pos, target, fov = 48) => shots.push({ name, pos, target, fov });
  add('01-world-overview', [345, 194, 450], [10, 35, -50], 65);
  add('02-world-alt-angle', [-360, 155, 355], [0, 36, -35], 62);
  add('03-hill-hero', [54, 38, 70], [0, 29, 0], 48);
  add('04-treehouse-portrait', [29, 36, 44], [0, 33, 0], 44);
  const tgx = 17, tgz = 30;
  add('05-treehouse-ground', [tgx, (await th(tgx, tgz)) + 1.75, tgz], [0, 36.2, 1.5], 56);
  add('06-fireside-ground', [-34, (await th(-34, -22)) + 2.0, -22], [-15, 24.4, -26], 47);
  add('07-campfire-close', [-5.2, (await th(-5.2, -41.5)) + 2.1, -41.5], [-13.2, 24.6, -24.5], 43);
  const cot = layout.cots[5] || layout.cots[0];
  const front = [-Math.sin(cot.rot), -Math.cos(cot.rot)];
  const camx = cot.x + front[0] * 9.6, camz = cot.z + front[1] * 9.6;
  add('08-grasslands-cottage', [camx, (await th(camx, camz)) + 1.9, camz], [cot.x, cot.y + 2.6, cot.z], 48);
  add('09-grasslands-hamlet-wide', [86, (await th(86, 34)) + 9.0, 34], [48, 22, 2], 48);
  const gcam = JSON.parse(await ev(`JSON.stringify((()=>{const p=__atlasDebug.polylinePoint(__atlasDebug.trails[0].points,0.884); return {x:p.x,z:p.z,y:__atlasDebug.terrainHeight(p.x,p.z)};})())`));
  add('10-candy-gate-approach', [gcam.x, gcam.y + 5.2, gcam.z], [W.candy[0] - 99, 49, W.candy[2]], 46);
  add('11-candy-main-street', [W.candy[0] - 96, 32.5, W.candy[2] + 0.8], [W.candy[0] - 44, 36, W.candy[2]], 62);
  const st = layout.stalls[1] || layout.stalls[0];
  add('12-candy-market-closeup', [st.x + 0.4, 32.05, st.z - 4.8], [st.x, 31.25, st.z], 42);
  add('13-candy-town-from-wall', [W.candy[0] - 75, 46, W.candy[2] + 42], [W.candy[0], 54, W.candy[2]], 56);
  const hc = layout.hams.slice(0, 6);
  const hx = hc.reduce((s, h) => s + h.x, 0) / hc.length, hz = hc.reduce((s, h) => s + h.z, 0) / hc.length;
  add('14-candy-hamlet', [hx + 32, (await th(hx + 32, hz + 25)) + 6.0, hz + 25], [hx, 32.8, hz], 45);
  add('15-ice-entrance-ground', [W.ice[0] + 156, 23.2, W.ice[2] + 8], [W.ice[0] + 16, 58, W.ice[2] - 5], 55);
  add('16-ice-gate-portrait', [W.ice[0] + 176, 42, W.ice[2] + 12], [W.ice[0] + 28, 54, W.ice[2] - 6], 46);
  add('17-ice-mountain-flank', [W.ice[0] + 92, 50, W.ice[2] + 72], [W.ice[0] - 8, 56, W.ice[2] - 6], 52);
  const jx = W.ice[0] + 132, jz = W.ice[2] - 60;
  add('18-ice-jetty-ground', [jx, 23.3, jz], [W.ice[0] + 165, 23.0, W.ice[2] - 95], 56);
  add('19-ice-lake-east', [W.ice[0] + 226, 40, W.ice[2] - 62], [W.ice[0] + 158, 24, W.ice[2] - 92], 48);
  add('20-forest-fir-close', [layout.firs[0].x + 8.5, (await th(layout.firs[0].x + 8.5, layout.firs[0].z + 4.5)) + 1.8, layout.firs[0].z + 4.5], [layout.firs[0].x, (await th(layout.firs[0].x, layout.firs[0].z)) + 5.0, layout.firs[0].z], 50);
  if (layout.well) {
    const [wx, wz] = layout.well;
    const cx = wx - 9.0, cz = wz + 5.4;
    add('21-grasslands-well', [cx, (await th(cx, cz)) + 2.1, cz], [wx, (await th(wx, wz)) + 2.2, wz], 47);
  }

  const manifest = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=1', viewport: '1600x900', shots: [] };
  for (const s of shots) {
    if (process.env.SHOTS && !process.env.SHOTS.split(',').includes(s.name)) continue;
    await ev(`(() => { const d=__atlasDebug; d.camera.fov=${s.fov}; d.camera.updateProjectionMatrix(); d.camera.position.set(${s.pos.join(',')}); d.controls.target.set(${s.target.join(',')}); d.controls.update(); return true; })()`);
    await sleep(780);
    const file = path.join(outDir, s.name + '.jpg');
    await browser.screenshot(file);
    manifest.shots.push({ name: s.name, file: `shots/${s.name}.jpg`, pos: s.pos.map((v) => +v.toFixed(2)), target: s.target.map((v) => +v.toFixed(2)), fov: s.fov });
    console.log('captured', s.name);
  }
  manifest.pageExceptions = browser.errors;
  manifest.consoleErrors = browser.consoleErrors;
  fs.writeFileSync(path.join(__dirname, 'reports', 'current', 'inspection-shots.json'), JSON.stringify(manifest, null, 2));
  if (browser.errors.length || browser.consoleErrors.length) process.exitCode = 2;
} catch (e) { console.error('INSPECTION CAPTURE ERROR', e.stack || e); process.exitCode = 1; } finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
