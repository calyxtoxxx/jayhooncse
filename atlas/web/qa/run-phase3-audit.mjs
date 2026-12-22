// Phase 3 legacy-repair acceptance audit: verifies that the primitive legacy
// constructions were actually replaced in the live world (not merely loaded),
// that the new swamp/pool dressing is present, and measures real frame cost.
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
  const t0 = Date.now();
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 1400 });
  const bootMs = Date.now() - t0;
  const ev = browser.evaluate;
  const results = [];
  const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${detail}`); };
  const g = JSON.parse(await ev(`JSON.stringify((()=>{
    const d=__atlasDebug, R=d.env.records, M=d.enemies||[];
    const req=[
      'Phase3_CandyCastle','Phase3_CandyTowerA','Phase3_CandyTowerB','Phase3_CandyTowerC','Phase3_CandyTowerD','Phase3_CandyTowerE','Phase3_CandyTowerF',
      'Phase3_CandyWallSegment','Phase3_CandyWallTower','Phase3_CandyGate','Phase3_CandyHouseE','Phase3_CandyHouseF','Phase3_CandyHouseG','Phase3_CandyHouseH',
      'Phase3_CandyHamletA','Phase3_CandyHamletB','Phase3_CandyCottonTreeA','Phase3_CandyCottonTreeB','Phase3_CandyCottonTreeC','Phase3_CandyBanner',
      'Phase3_IceMountain','Phase3_IceWallSegment','Phase3_IceWallTower','Phase3_IceGolem','Phase3_IceGolemB','Phase3_IcePenguinA','Phase3_IcePenguinB','Phase3_IcePenguinC',
      'Phase3_IceIglooA','Phase3_IceIglooB','Phase3_IceIglooC','Phase3_IceFlag','Phase3_IceBanner','Phase3_IceJetty','Phase3_IceFloeA','Phase3_IceFloeB',
      'Phase3_GrassWell','Phase3_GrassFirA','Phase3_GrassFirB','Phase3_GrassRockA','Phase3_GrassRockB','Phase3_GrassBanner','Phase3_SwampDock','Phase3_SwampReeds','Phase3_SwampLilies','Phase3_SwampLog','Phase3_SwampWillow'];
    const loaded=req.filter(k=>!d.MODELS[k]);
    const byKind=(k)=>R.filter(r=>r.kind===k);
    const akey=(r)=>r.assetKey||'';
    const allAuth=(kind,prefixes)=>byKind(kind).every(r=>prefixes.some(p=>akey(r).startsWith(p)));
    const ph3=(kind)=>byKind(kind).filter(r=>akey(r).startsWith('Phase3_')).length;
    const entirely=(kind)=>byKind(kind).length&&byKind(kind).every(r=>akey(r).startsWith('Phase3_'));
    const candyHouses=byKind('candy-house');
    const genericCandy=candyHouses.filter(r=>!r.phase2&&!r.phase3&&!r.benchmark).length;
    const gs=window.__phase2GrassSummary||{}, cs=window.__candySummary||{}, is=window.__iceSummary||{};
    const otherPh3=R.filter(r=>r.phase3&&!['candy-castle','candy-tower','candy-wall','candy-gate','candy-house','candy-hamlet-house','cotton-tree','ice-mountain','ice-wall','ice-jetty','ice-floes','penguin','snow-golem','igloo','flag','ice-wall-banner','fir','snow-fir','village-well','village-banner'].includes(r.kind)).map(r=>({id:r.id,kind:r.kind,asset:r.assetKey}));
    // Count rendered geometry directly from the live scene graph.
    let tri=0,drawCalls=0,meshes=0,instances=0,visibleLights=0;
    d.scene.traverseVisible(o=>{ if(o.isLight) visibleLights++; if(o.isMesh&&o.geometry){ meshes++; const geo=o.geometry; const n=geo.index?geo.index.count/3:(geo.attributes.position?geo.attributes.position.count/3:0); const c=o.isInstancedMesh?o.count:1; if(o.isInstancedMesh)instances++; tri+=n*c; drawCalls+=Math.max(1,Array.isArray(o.material)?o.material.length:1); }});
    return {req:req.length, missingAssets:loaded, manifest:d.manifest.length, missing:d.missingAssets, assetFailures:window.__assetFailures||[], records:R.length, phase3Records:R.filter(r=>r.phase3||r.phase2?.key?.startsWith('Phase3_')).length,
      loadedCount:req.length-loaded.length,
      candy:{castle:akey(byKind('candy-castle')[0]||{}),towers:byKind('candy-tower').map(akey),wall:akey(byKind('candy-wall')[0]||{}),gate:akey(byKind('candy-gate')[0]||{}),wallTowers:byKind('candy-wall-tower').length,
        housesTotal:candyHouses.length,variants:cs.variants||0,phase2Variants:candyHouses.filter(r=>akey(r).startsWith('Phase2_CandyTownhouse')).length,phase3Townhouses:ph3('candy-house'),genericCandy,hero:akey(candyHouses.find(r=>akey(r).includes('heroCandyShop'))||{}),clock:akey(candyHouses.find(r=>r.id.includes('candy-house')&&akey(r).startsWith('Phase2_CandyClocktower'))||{}),
        hamlets:byKind('candy-hamlet-house').length,hamletsAuth:ph3('candy-hamlet-house'),hamletEvery:entirely('candy-hamlet-house'),cotton:byKind('cotton-tree').length,cottonAuth:ph3('cotton-tree'),cottonEvery:entirely('cotton-tree')},
      ice:{mountain:akey(byKind('ice-mountain')[0]||{}),wall:akey(byKind('ice-wall')[0]||{}),jetty:akey(byKind('ice-jetty')[0]||{}),floes:byKind('ice-floes').some(r=>r.phase3)?'Phase3':'legacy',penguins:byKind('penguin').length,penguinsAuth:ph3('penguin'),penguinEvery:entirely('penguin'),golems:byKind('snow-golem').length,golemsAuth:ph3('snow-golem'),golemEvery:entirely('snow-golem'),igloos:byKind('igloo').length,igloosAuth:ph3('igloo'),iglooEvery:entirely('igloo'),flags:byKind('flag').length,flagsAuth:ph3('flag'),flagEvery:entirely('flag'),banners:byKind('ice-wall-banner').length,bannerEvery:entirely('ice-wall-banner'),snowFirs:byKind('snow-fir').length,snowFirsAuth:byKind('snow-fir').filter(r=>akey(r).startsWith('Phase3_')).length},
      grass:{well:akey(byKind('village-well')[0]||{}),firs:byKind('fir').length,firsAuth:byKind('fir').filter(r=>akey(r).startsWith('Phase3_')).length,snowFirs:byKind('snow-fir').length,snowFirsAuth:byKind('snow-fir').filter(r=>akey(r).startsWith('Phase3_')).length,
        banners:byKind('village-banner').length,bannerEvery:entirely('village-banner'),swamp:gs.swamp?{x:gs.swamp.x,z:gs.swamp.z,assets:gs.swamp.assets,dock:!!gs.swamp.dock,willow:!!gs.swamp.willow,poolMesh:!!d.scene.getObjectByName('phase3_swamp_pool'),lobeMesh:!!d.scene.getObjectByName('phase3_swamp_pool_lobe')}:null},
      otherPh3, scene:{triangles:Math.round(tri),drawCalls,meshes,instancedMeshes:instances,visibleLights,geometries:d.renderer.info.memory.geometries,textures:d.renderer.info.memory.textures,records:R.length,manifest:d.manifest.length}};
  })())`));
  const b = g;
  check('all required repair assets are loaded', b.missingAssets.length === 0, `${b.loadedCount}/${b.req} loaded; missing=${b.missingAssets.join(',') || 'none'}`);
  check('manifest has no missing/failed assets', b.missing.length === 0 && b.assetFailures.length === 0, `manifest=${b.manifest}; missing=${b.missing.length}; failed=${b.assetFailures.length}`);
  check('Candy castle, six leaning towers, gate and wall are authored replacements', b.candy.castle === 'Phase3_CandyCastle' && b.candy.towers.length === 6 && b.candy.towers.every((k) => /^Phase3_CandyTower[A-F]$/.test(k)) && b.candy.wall === 'Phase3_CandyWallTower' && b.candy.gate === 'Phase3_CandyGate', JSON.stringify({ castle: b.candy.castle, towers: b.candy.towers, wall: b.candy.wall, gate: b.candy.gate }));
  check('no generic primitive Candy houses remain; all 42 non-hero/clock lots use authored townhouses', b.candy.genericCandy === 0 && b.candy.phase2Variants + b.candy.phase3Townhouses === b.candy.housesTotal - 2 && b.candy.phase3Townhouses >= 18, JSON.stringify({ total: b.candy.housesTotal, variants: b.candy.variants, phase2A_D: b.candy.phase2Variants, phase3E_H: b.candy.phase3Townhouses, generic: b.candy.genericCandy, hero: b.candy.hero, clock: b.candy.clock }));
  check('all 24 Candy hamlet gumdrop houses replaced', b.candy.hamlets === 24 && b.candy.hamletEvery && b.candy.hamletsAuth === 24, `total=${b.candy.hamlets} authored=${b.candy.hamletsAuth}`);
  check('all 28 cotton-candy trees replaced with authored vegetation', b.candy.cotton === 28 && b.candy.cottonEvery && b.candy.cottonAuth === 28, `total=${b.candy.cotton} authored=${b.candy.cottonAuth}`);
  check('Ice mountain-castle, curtain wall, frozen pool jetty and floes are authored', b.ice.mountain === 'Phase3_IceMountain' && b.ice.wall === 'Phase3_IceWallTower' && b.ice.jetty === 'Phase3_IceJetty' && b.ice.floes === 'Phase3', JSON.stringify({ mountain: b.ice.mountain, wall: b.ice.wall, jetty: b.ice.jetty, floes: b.ice.floes }));
  check('all Ice igloos, penguins and snow golems are authored models', b.ice.iglooEvery && b.ice.igloos >= 6 && b.ice.penguinEvery && b.ice.penguins >= 18 && b.ice.golemEvery && b.ice.golems === 8, JSON.stringify({ igloos: `${b.ice.igloosAuth}/${b.ice.igloos}`, penguins: `${b.ice.penguinsAuth}/${b.ice.penguins}`, golems: `${b.ice.golemsAuth}/${b.ice.golems}` }));
  check('Ice flags and wall banners replaced with authored cloth', b.ice.flagEvery && b.ice.flags >= 10 && b.ice.bannerEvery && b.ice.banners >= 4, JSON.stringify({ flags: `${b.ice.flagsAuth}/${b.ice.flags}`, banners: b.ice.banners }));
  check('Grass village well/banners are authored and every conifer uses authored firs (near master / far decimated LOD)', b.grass.well === 'Phase3_GrassWell' && b.grass.banners >= 1 && b.grass.bannerEvery && b.grass.firsAuth === b.grass.firs && b.grass.snowFirsAuth === b.grass.snowFirs, JSON.stringify({ well: b.grass.well, banners: b.grass.banners, hillFirsAuthored: `${b.grass.firsAuth}/${b.grass.firs}`, iceFirsAuthored: `${b.grass.snowFirsAuth}/${b.grass.snowFirs}` }));
  const sw = b.grass.swamp || {};
  const swWant = ['Phase3_SwampDock', 'Phase3_SwampReeds', 'Phase3_SwampLilies', 'Phase3_SwampLog', 'Phase3_GrassRockA', 'Phase3_GrassRockB', 'Phase3_SwampWillow'];
  check('Grass swamp pool, dock/punt, reeds, lilies, log, boulders and willow are in-world', swWant.every((k) => (sw.assets || []).includes(k)) && sw.dock && sw.willow && sw.poolMesh && sw.lobeMesh, JSON.stringify(sw));
  // Real frame pacing of the running world (post-bootstrap, default overview).
  const frames = JSON.parse(await ev(`new Promise(res=>{const ts=[];function step(t){ts.push(t);if(ts.length<121)requestAnimationFrame(step);else{const d=ts.slice(1).map((v,i)=>v-ts[i]).sort((a,b)=>a-b);const avg=d.reduce((a,v)=>a+v,0)/d.length;res(JSON.stringify({avgMs:+avg.toFixed(2),p50Ms:+d[Math.floor(d.length*.5)].toFixed(2),p95Ms:+d[Math.floor(d.length*.95)].toFixed(2),minMs:+d[0].toFixed(2),maxMs:+d[d.length-1].toFixed(2),fps:+(1000/avg).toFixed(1)}));}}requestAnimationFrame(step);})`));
  check('world remains interactive under real frame pacing', frames.avgMs <= 60, `avg=${frames.avgMs}ms (${frames.fps} fps), p50=${frames.p50Ms}, p95=${frames.p95Ms}, boot-to-ready≈${bootMs}ms`);
  check('no page exceptions', browser.errors.length === 0, JSON.stringify(browser.errors.slice(0, 2)));
  check('no console errors', browser.consoleErrors.length === 0, JSON.stringify([...new Set(browser.consoleErrors)].slice(0, 4)));
  const passed = results.filter((r) => r.ok).length;
  const report = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', passed, total: results.length, bootMs, frames, groups: b, results, pageExceptions: browser.errors, consoleErrors: [...new Set(browser.consoleErrors)] };
  fs.writeFileSync(path.join(outDir, 'phase3-audit.json'), JSON.stringify(report, null, 2));
  const L = ['# Phase 3 legacy repair acceptance & performance', '', `Generated: ${report.generatedAt}`, `Summary: **${passed}/${results.length} checks passed**`, '', '| Result | Check | Measurement |', '|---|---|---|'];
  for (const r of results) L.push(`| ${r.ok ? 'PASS' : 'FAIL'} | ${r.name} | ${String(r.detail).replace(/\|/g, '\\|')} |`);
  L.push('', '## Live scene cost (measured after bootstrap, default overview, 1600×900 headless Edge)', '', `- Scene graph: **${b.scene.triangles.toLocaleString()} triangles across ${b.scene.meshes.toLocaleString()} rendered meshes** (${b.scene.instancedMeshes.toLocaleString()} instanced mesh groups → ${b.scene.drawCalls.toLocaleString()} material draw units).`, `- GPU resources: ${b.scene.geometries.toLocaleString()} geometries, ${b.scene.textures.toLocaleString()} textures; environment records ${b.scene.records}; manifest ${b.scene.manifest}.`, `- rAF frame pacing over 120 frames: avg **${frames.avgMs} ms (${frames.fps} fps)**, p50 ${frames.p50Ms} ms, p95 ${frames.p95Ms} ms, worst ${frames.maxMs} ms. Boot-to-ready ≈ ${bootMs} ms (Node launch + asset download + world build).`, '');
  fs.writeFileSync(path.join(outDir, 'phase3-audit.md'), L.join('\n'));
  console.log(`PHASE 3 AUDIT: ${passed}/${results.length} checks passed; frames avg=${frames.avgMs}ms fps=${frames.fps}; scene=${b.scene.triangles} tris, ${b.scene.drawCalls} draw units, ${b.scene.meshes} meshes`);
  if (passed !== results.length) process.exitCode = 2;
} catch (e) {
  console.error('PHASE 3 AUDIT ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
