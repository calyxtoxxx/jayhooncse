// Phase 2 acceptance checks: required authored assets are present/loaded,
// district compositions exist, and both new arch bridges are traversable by
// real keyboard input (not just a support-function probe).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const outDir = path.join(__dirname, 'reports', 'current');
fs.mkdirSync(outDir, { recursive: true });
const server = await startStaticServer(webRoot);
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 1400 });
  const ev = browser.evaluate;
  const results = [];
  const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${detail}`); };
  const groups = JSON.parse(await ev(`JSON.stringify((()=>{
    const d=__atlasDebug;
    const req={
      grass:{inn:['Phase2_GrassInn'],apothecary:['Phase2_Apothecary'],bridge:['Phase2_GrassBridge'],trees:['Phase2_GrassTreeOak','Phase2_GrassTreeBirch','Phase2_GrassTreePine','Phase2_GrassTreeWillow'],cottages:['Phase2_GrassCottageA','Phase2_GrassCottageB','Phase2_GrassCottageC','Phase2_GrassCottageD']},
      candy:{fountain:['Phase2_CandyFountain'],clocktower:['Phase2_CandyClocktower'],carriage:['Phase2_CandyCarriage'],furniture:['Phase2_CandyLamp','Phase2_CandySignpost','Phase2_CandyBench','Phase2_CandyDisplayCart','Phase2_CandyPlanter','Phase2_CandyBollard'],townhouses:['Phase2_CandyTownhouseA','Phase2_CandyTownhouseB','Phase2_CandyTownhouseC','Phase2_CandyTownhouseD']},
      ice:{palace:['Phase2_IcePalace'],bridge:['Phase2_IceBridge'],crystals:['Phase2_IceCrystalSpireA','Phase2_IceCrystalSpireB','Phase2_IceCrystalArch','Phase2_IceCrystalCluster','Phase2_IceGeode'],monuments:['Phase2_IceStatueSentinel','Phase2_IceStatueOwl','Phase2_IceMonumentObelisk','Phase2_IceLantern'],pavilion:['Phase2_IcePavilion']}
    };
    const loaded={}; for(const k in req) for(const g in req[k]) loaded[k+'.'+g]=req[k][g].every(n=>!!d.MODELS[n]);
    const g=window.__phase2GrassSummary||{},c=window.__phase2CandySummary||{},i=window.__phase2IceSummary||{};
    const bridges=d.env.walkables.filter(w=>w.family==='phase2-bridge');
    const gb=g.bridge, ib=i.bridge;
    const B=(r,kind)=>r?{id:r.id,kind:r.kind,x:r.footprint.x,z:r.footprint.z,rot:r.footprint.rot,half:r.qa.bridge.walkRun/2,yEnd:r.qa.bridge.endY,yCrown:r.qa.bridge.crownY}:null;
    return {loaded,manifest:d.manifest.length,missing:d.missingAssets,assetFailures:window.__assetFailures||[],
      phase2Records:d.env.records.filter(r=>r.phase2).length,
      grass:{inn:!!g.inn,apothecary:!!g.apothecary,bridge:!!g.bridge,trees:g.trees,paths:g.paths,brook:g.brook,variantCottages:d.env.records.filter(r=>r.kind==='cottage'&&r.phase2).length},
      candy:{fountain:!!c.fountain,clocktower:!!c.clocktower,variants:c.variants,carriages:(c.carriages||[]).length,furniture:(c.furniture||[]).length,carriageKind:(c.carriages||[]).length?c.carriages[0].assetKey:null},
      ice:{palace:!!i.palace,bridge:!!i.bridge,pavilion:!!i.pavilion,statues:(i.statues||[]).length,obelisks:(i.obelisks||[]).length,lanterns:(i.lanterns||[]).length,crystals:(i.crystals||[]).length,spireReplacements:d.env.records.filter(r=>r.kind==='ice-spire'&&r.phase2).length,lanternReplacements:d.env.records.filter(r=>r.kind==='ice-lantern'&&r.phase2).length},
      bridges:bridges.length,grassBridge:B(gb,'hill'),iceBridge:B(ib,'ice'),bridgeRamps:bridges.map(w=>({id:w.id,kind:w.kind,y0:+w.yStart.toFixed(2),y1:+w.yEnd.toFixed(2)}))};
  })())`));
  check('all required Phase 2 asset groups are loaded', Object.values(groups.loaded).every(Boolean), JSON.stringify(groups.loaded));
  check('no missing/failed manifest assets', groups.missing.length === 0 && groups.assetFailures.length === 0, `manifest=${groups.manifest} missing=${groups.missing.length} failed=${groups.assetFailures.length}`);
  check('Grass Lands village composition present', groups.grass.inn && groups.grass.apothecary && groups.grass.bridge && groups.grass.trees >= 20 && groups.grass.brook && groups.grass.paths >= 2, JSON.stringify(groups.grass));
  check('all 8 hamlet cottages replaced by authored variants', groups.grass.variantCottages === 8, `variantCottages=${groups.grass.variantCottages}`);
  check('Candy public realm and commercial street present', groups.candy.fountain && groups.candy.clocktower && groups.candy.carriages >= 2 && groups.candy.furniture >= 10 && groups.candy.variants >= 12, JSON.stringify(groups.candy));
  check('Ice palace, bridge, relics and authored replacements present', groups.ice.palace && groups.ice.bridge && groups.ice.pavilion && groups.ice.statues >= 3 && groups.ice.obelisks >= 1 && groups.ice.lanterns >= 4 && groups.ice.crystals >= 10 && groups.ice.spireReplacements >= 10 && groups.ice.lanternReplacements >= 10, JSON.stringify(groups.ice));
  check('Phase 2 bridge ramp strips registered', groups.bridges >= 20, `strips=${groups.bridges}`);

  // Real keyboard bridge traversal.
  const keyDown = (k) => ev(`window.dispatchEvent(new KeyboardEvent('keydown',{key:${JSON.stringify(k)}})); true`);
  const keyUp = (k) => ev(`window.dispatchEvent(new KeyboardEvent('keyup',{key:${JSON.stringify(k)}})); true`);
  const tp = (br, side, back) => {
    const c = Math.cos(br.rot), s = Math.sin(br.rot);
    const x = br.x + c * (side * (br.half + back)), z = br.z - s * (side * (br.half + back));
    return { x, z, tx: br.x, tz: br.z };
  };
  await ev(`__atlasDebug.goTo('hill', true); true`); await sleep(200);
  await keyDown('v'); await sleep(250); await keyUp('v');
  check('walk mode enters for bridge traversal', await ev(`__atlasDebug.walk.on === true`), '');
  for (const [name, br] of [['Grass bridge', groups.grassBridge], ['Ice bridge', groups.iceBridge]]) {
    if (!br) { check(`${name} keyboard crossing`, false, 'bridge missing'); continue; }
    const st = tp(br, -1, 2.2);
    const sx = st.x.toFixed(4), sz = st.z.toFixed(4), bx = br.x.toFixed(4), bz = br.z.toFixed(4);
    const rr = Number(br.rot).toFixed(5);
    const gy = await ev(`(()=>{const d=__atlasDebug,w=d.walk; const gy=d.walkGroundAt((${sx}),(${sz}),d.terrainHeight((${sx}),(${sz}))+4); w.pos.set((${sx}),gy,(${sz})); w.vel.set(0,0,0); w.vy=0; w.onGround=true; w.jumpBuffer=0; w.yaw=Math.atan2(-((${bx})-(${sx})),-((${bz})-(${sz}))); w.pitch=0; return gy;})()`);
    await sleep(150);
    await keyDown('w');
    let peakY = gy, maxLx = -1e9;
    for (let k = 0; k < 32; k++) {
      await sleep(120);
      const p = JSON.parse(await ev(`JSON.stringify((()=>{const w=__atlasDebug.walk,dx=w.pos.x-(${bx}),dz=w.pos.z-(${bz}),c=Math.cos((${rr})),s=Math.sin((${rr})); return {y:w.pos.y,lx:c*dx-s*dz};})())`));
      peakY = Math.max(peakY, p.y); maxLx = Math.max(maxLx, p.lx);
    }
    await keyUp('w'); await sleep(180);
    const end = JSON.parse(await ev(`JSON.stringify((()=>{const d=__atlasDebug,w=d.walk; const dx=w.pos.x-(${bx}),dz=w.pos.z-(${bz}),c=Math.cos((${rr})),s=Math.sin((${rr})); return {x:w.pos.x,y:w.pos.y,z:w.pos.z,lx:c*dx-s*dz,lz:s*dx+c*dz,onGround:w.onGround,ground:d.walkGroundAt(w.pos.x,w.pos.z,w.pos.y+2)};})())`));
    const crossed = maxLx > br.half + 1.5 && Math.abs(end.lz) <= 1.4;
    const climbed = name.startsWith('Ice') ? peakY > br.yEnd + 3.6 : peakY > br.yEnd + 0.8;
    check(`${name} keyboard crossing climbs and clears the far end`, crossed && climbed && end.onGround, `startY=${(+gy).toFixed(2)} peakY=${peakY.toFixed(2)} maxLocalX=${maxLx.toFixed(2)} end=(${end.x.toFixed(1)},${end.y.toFixed(2)},${end.z.toFixed(1)}) localZ=${end.lz.toFixed(2)} onGround=${end.onGround}`);
  }
  await keyDown('v'); await sleep(120); await keyUp('v');
  check('no page exceptions', browser.errors.length === 0, JSON.stringify(browser.errors.slice(0, 2)));
  check('no console errors', browser.consoleErrors.length === 0, JSON.stringify([...new Set(browser.consoleErrors)].slice(0, 4)));
  const passed = results.filter((r) => r.ok).length;
  const report = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', passed, total: results.length, results, groups, pageExceptions: browser.errors, consoleErrors: [...new Set(browser.consoleErrors)] };
  fs.writeFileSync(path.join(outDir, 'phase2-audit.json'), JSON.stringify(report, null, 2));
  const L = ['# Phase 2 asset production acceptance', '', `Generated: ${report.generatedAt}`, `Summary: **${passed}/${results.length} checks passed**`, '', '| Result | Check | Measurement |', '|---|---|---|'];
  for (const r of results) L.push(`| ${r.ok ? 'PASS' : 'FAIL'} | ${r.name} | ${String(r.detail).replace(/\|/g, '\\|')} |`);
  L.push(''); fs.writeFileSync(path.join(outDir, 'phase2-audit.md'), L.join('\n'));
  console.log(`PHASE 2 AUDIT: ${passed}/${results.length} checks passed`);
  if (passed !== results.length) process.exitCode = 2;
} catch (e) {
  console.error('PHASE 2 AUDIT ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
