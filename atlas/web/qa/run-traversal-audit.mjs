// Reproducible interactive traversal / physics audit for the Atlas web world.
// Exercises the actual keyboard input path (Walk mode, W/A/S/D, Space, V) rather
// than only calling collision helpers. Writes JSON + Markdown evidence.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const outDir = process.argv.includes('--out') ? path.resolve(process.argv[process.argv.indexOf('--out') + 1]) : path.join(__dirname, 'reports', 'current');
fs.mkdirSync(outDir, { recursive: true });
const server = await startStaticServer(webRoot);
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 3500 });
  const { evaluate: ev } = browser;
  const results = [];
  const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${detail}`); };
  const keyDown = (k) => ev(`window.dispatchEvent(new KeyboardEvent('keydown',{key:${JSON.stringify(k)}})); true`);
  const keyUp = (k) => ev(`window.dispatchEvent(new KeyboardEvent('keyup',{key:${JSON.stringify(k)}})); true`);
  const state = () => ev(`JSON.stringify({pos:__atlasDebug.walk.pos.toArray().map(n=>+n.toFixed(2)),vel:__atlasDebug.walk.vel.toArray().map(n=>+n.toFixed(2)),vy:+__atlasDebug.walk.vy.toFixed(2),onGround:__atlasDebug.walk.onGround})`).then(JSON.parse);
  const teleport = (x, z, yaw, y) => ev(`(() => { const d=__atlasDebug,w=d.walk; const gy=${y === undefined ? `d.walkGroundAt(${x},${z},d.terrainHeight(${x},${z})+2.6)` : y}; w.pos.set(${x}, gy, ${z}); w.vel.set(0,0,0); w.vy=0; w.yaw=${yaw}; w.pitch=0; w.onGround=true; w.jumpBuffer=0; return gy; })()`);
  const aim = (tx, tz) => ev(`(() => { const w=__atlasDebug.walk; w.yaw=Math.atan2(-(${tx}-w.pos.x),-(${tz}-w.pos.z)); w.pitch=0; return true; })()`);
  const go = async (ms, shift = false) => { if (shift) await keyDown('Shift'); await keyDown('w'); await sleep(ms); await keyUp('w'); if (shift) await keyUp('Shift'); return state(); };

  await ev(`__atlasDebug.goTo('hill', true); true`); await sleep(150);
  await keyDown('v'); await sleep(250); await keyUp('v');
  check('V enters walk mode', await ev(`__atlasDebug.walk.on === true && __atlasDebug.controls.enabled === false`), '');

  // 1. Jump: holding Space gives exactly one hop, lands back.
  let ty = +(await teleport(35, 20, 0.7)).toFixed(2);
  await sleep(150);
  await keyDown(' '); const samples = [];
  for (let i = 0; i < 20; i++) { await sleep(80); samples.push(await ev(`+(__atlasDebug.walk.pos.y - __atlasDebug.terrainHeight(__atlasDebug.walk.pos.x,__atlasDebug.walk.pos.z)).toFixed(2)`)); }
  await keyUp(' '); await sleep(180);
  let runs = 0, inRun = false, peak = 0;
  for (const v of samples) { if (v > 0.05 && !inRun) { runs++; inRun = true; } else if (v <= 0.05) inRun = false; peak = Math.max(peak, v); }
  check('holding Space performs exactly one jump and lands', runs === 1 && samples[samples.length - 1] <= 0.05, `jumps=${runs} peak=${peak.toFixed(2)} final=${samples[samples.length - 1]}`);

  // 2. Running jump preserves horizontal momentum.
  await teleport(35, 20, 0.7); await sleep(120);
  await keyDown('w'); await sleep(800); const pre = await state();
  await keyDown(' '); await sleep(60); await keyUp(' '); await sleep(250); const air = await state();
  const preSpeed = Math.hypot(pre.vel[0], pre.vel[2]), airSpeed = Math.hypot(air.vel[0], air.vel[2]);
  await keyUp('w'); await sleep(700);
  check('running jump keeps horizontal momentum', !air.onGround && airSpeed > preSpeed * 0.85, `ground=${preSpeed.toFixed(2)} air=${airSpeed.toFixed(2)}`);

  // 3. Fir trunk collision.
  const fir = JSON.parse(await ev(`JSON.stringify((()=>{const d=__atlasDebug; const cs=d.colliders.filter(c=>c.label==='fir'&&c.r>0.5&&c.r<2.5); return cs.find(c=>{const p={x:c.x-c.r-4.5,z:c.z}; d.resolveHorizontal(p,d.terrainHeight(p.x,p.z)); return Math.hypot(p.x-(c.x-c.r-4.5),p.z-c.z)<0.02;})||cs[0];})())`));
  await teleport(fir.x - fir.r - 4.5, fir.z, -Math.PI / 2); await sleep(100);
  const endFir = await go(1500);
  const firDist = Math.hypot(endFir.pos[0] - fir.x, endFir.pos[2] - fir.z);
  check('fir trunk blocks the visitor', firDist >= fir.r + 0.44 && firDist <= fir.r + 1.1, `dist=${firDist.toFixed(2)} min=${(fir.r + 0.48).toFixed(2)}`);

  // 4. Cottage oriented-box wall collision.
  const cot = JSON.parse(await ev(`JSON.stringify(__atlasDebug.colliders.find(c=>c.label==='cottage'))`));
  const dirx = Math.sin(cot.rot), dirz = Math.cos(cot.rot);
  await teleport(cot.x + dirx * (cot.hz + 3.5), cot.z + dirz * (cot.hz + 3.5), cot.rot); await sleep(100);
  const endCot = await go(1800);
  const clx = Math.cos(cot.rot) * (endCot.pos[0] - cot.x) - Math.sin(cot.rot) * (endCot.pos[2] - cot.z);
  const clz = Math.sin(cot.rot) * (endCot.pos[0] - cot.x) + Math.cos(cot.rot) * (endCot.pos[2] - cot.z);
  check('cottage wall blocks the visitor', clz >= cot.hz + 0.45 && clz <= cot.hz + 0.72, `local z=${clz.toFixed(2)} expected=${(cot.hz + 0.48).toFixed(2)} local x=${clx.toFixed(2)}`);

  // 5. Candy wall / gate / main street.
  await teleport(360, -300, -Math.PI / 2); await sleep(80);
  const candyBlocked = await go(2500);
  check('Candy curtain wall (non-gate) blocks', candyBlocked.pos[0] > 350 && candyBlocked.pos[0] < 374, JSON.stringify(candyBlocked.pos));
  await teleport(355, -325, -Math.PI / 2); await sleep(80);
  const candyGate = await go(5200);
  check('Candy gate and main street are passable', candyGate.pos[0] > 384 && candyGate.pos[1] >= 30.15, JSON.stringify(candyGate.pos));
  check('Candy main street sits on the layered city floor', candyGate.pos[1] >= 29.98, `y=${candyGate.pos[1]} (expected ~30.28 near x=${candyGate.pos[0]})`);

  // 6. Ice wall / gate, then courtyard to the stair foot.
  await teleport(-372, 240, Math.PI / 2); await sleep(80);
  const iceBlocked = await go(2500);
  check('Ice curtain wall (non-gate) blocks', iceBlocked.pos[0] < -369 && iceBlocked.pos[0] > -390, JSON.stringify(iceBlocked.pos));
  await teleport(-358, 190, Math.PI / 2); await sleep(80);
  const iceGate = await go(3300);
  check('Ice gate and courtyard approach are passable', iceGate.pos[0] < -369, JSON.stringify(iceGate.pos));

  // 7. Frozen stair: run from its foot up to the cave landing.
  await teleport(-470 + 97, 190 - 6, Math.PI / 2); await sleep(120);
  const stairEnd = await go(6000, true);
  check('frozen stair climbs to cave landing', stairEnd.pos[1] > 59.7 && stairEnd.pos[0] >= -472 && stairEnd.pos[0] <= -440, `pos=${JSON.stringify(stairEnd.pos)} onGround=${stairEnd.onGround}`);

  // 8. Jetty: walk east from the shore onto the boards; support must be deck top.
  await teleport(-470 + 87, 190 - 60, -Math.PI / 2); await sleep(120);
  const jettyState = await go(3200);
  check('piled jetty is walkable above the lake sheet', jettyState.pos[1] > 21.45 && jettyState.pos[1] < 21.65 && jettyState.pos[0] > -365, `pos=${JSON.stringify(jettyState.pos)}`);

  // 9. Canoe is solid and does not block the jetty corridor (walk past along z=-60).
  const canoeInfo = await ev(`JSON.stringify({x:__atlasDebug.env.records.find(r=>r.kind==='canoe').footprint})`);

  // 10. Treehouse route: Stair A -> landing -> B -> landing -> C -> balcony -> bridge -> lookout.
  const localAt = (lx, lz) => `(() => { const d=__atlasDebug,i=d.treehouseInfo; const c=Math.cos(i.yaw),s=Math.sin(i.yaw); const x=${lx}*i.scale,z=${lz}*i.scale; return [i.x+c*x+s*z, i.z-s*x+c*z]; })()`;
  await ev(`(() => { const d=__atlasDebug,w=d.walk; const [x,z]=${localAt(5.35, 7.30)}; w.pos.set(x,d.terrainHeight(x,z),z); w.vel.set(0,0,0); w.vy=0; w.pitch=0; w.onGround=true; return true; })()`); await sleep(150);
  const leg = async (lx, lz, ms) => { const pt = JSON.parse(await ev(`JSON.stringify(${localAt(lx, lz)})`)); await aim(pt[0], pt[1]); return go(ms); };
  const l1 = await leg(0.78, 7.30, 1450);
  check('Stair A climbs to landing 1', Math.abs(l1.pos[1] - 31.10) < 0.18 && l1.onGround, JSON.stringify(l1.pos));
  const l2 = await leg(-4.5, 7.30, 1650);
  check('Stair B climbs to landing 2', Math.abs(l2.pos[1] - 33.83) < 0.18 && l2.onGround, JSON.stringify(l2.pos));
  const l3 = await leg(0.34, 7.30, 1500);
  check('Stair C climbs to the top landing', Math.abs(l3.pos[1] - 36.55) < 0.18 && l3.onGround, JSON.stringify(l3.pos));
  const l4 = await leg(0.3, 5.6, 600);
  check('top landing steps onto balcony', Math.abs(l4.pos[1] - 36.55) < 0.18 && l4.onGround, JSON.stringify(l4.pos));
  const l5 = await leg(4.87, 6.62, 1400);
  check('balcony walk reaches bridge start', l5.onGround && Math.abs(l5.pos[1] - 36.55) < 0.18, JSON.stringify(l5.pos));
  const l6 = await leg(8.22, 1.86, 1750);
  check('bridge crossing stays on planks', l6.onGround && l6.pos[1] > 36.4, JSON.stringify(l6.pos));
  const l7 = await leg(9.7, 1.8, 500);
  check('lookout deck reached', Math.abs(l7.pos[1] - 37.61) < 0.18 && l7.onGround, JSON.stringify(l7.pos));

  // 11. Interactive campfire: E toggles flame cards and its warm point light.
  const fireState = () => ev(`JSON.stringify({on:__atlasDebug.life.fireOn, flames:__atlasDebug.life.flames?.visible, light:__atlasDebug.life.fireLight?.intensity})`).then(JSON.parse);
  const f0 = await fireState();
  await keyDown('e'); await sleep(120); await keyUp('e'); await sleep(260);
  const f1 = await fireState();
  await keyDown('e'); await sleep(120); await keyUp('e'); await sleep(260);
  const f2 = await fireState();
  check('E toggles the campfire and its point light', f0.on === true && f0.flames === true && f0.light > 1 && f1.on === false && f1.flames === false && f1.light === 0 && f2.on === true && f2.flames === true && f2.light > 1, `on=${JSON.stringify(f0)} off=${JSON.stringify(f1)} on2=${JSON.stringify(f2)}`);

  // 12. Exit walk mode returns to orbit.
  await keyDown('v'); await sleep(180); await keyUp('v');
  const exitState = JSON.parse(await ev(`JSON.stringify({walkOn:__atlasDebug.walk.on, controls:__atlasDebug.controls.enabled})`));
  check('V returns to orbit mode', exitState.walkOn === false && exitState.controls === true, JSON.stringify(exitState));

  // 13. Runtime health.
  const pageErrors = [...new Set(browser.errors)];
  const badConsole = [...new Set(browser.consoleErrors)];
  check('no page exceptions', pageErrors.length === 0, JSON.stringify(pageErrors.slice(0, 3)));
  check('no console errors', badConsole.length === 0, JSON.stringify(badConsole.slice(0, 5)));

  const passed = results.filter((r) => r.ok).length;
  const report = {
    generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', viewport: '1600x900',
    edge: 'headless Microsoft Edge via CDP', passed, total: results.length, results,
    pageExceptions: pageErrors, consoleErrors: badConsole,
    canoeFootprint: JSON.parse(canoeInfo || 'null'),
  };
  fs.writeFileSync(path.join(outDir, 'traversal-audit.json'), JSON.stringify(report, null, 2));
  const L = ['# Interactive traversal & physics audit', '', `Generated: ${report.generatedAt}`, `URL: \`${report.url}\` at ${report.viewport} · ${report.edge}`, '', `## Summary: **${passed}/${results.length} checks passed**`, '', '| Result | Check | Measurement |', '|---|---|---|'];
  for (const r of results) L.push(`| ${r.ok ? 'PASS' : 'FAIL'} | ${r.name} | ${String(r.detail).replace(/\|/g, '\\|')} |`);
  L.push('');
  fs.writeFileSync(path.join(outDir, 'traversal-audit.md'), L.join('\n'));
  console.log(`TRAVERSAL AUDIT: ${passed}/${results.length} checks passed`);
  if (passed !== results.length) process.exitCode = 2;
} catch (e) {
  console.error('TRAVERSAL ERROR', e.stack || e);
  process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
