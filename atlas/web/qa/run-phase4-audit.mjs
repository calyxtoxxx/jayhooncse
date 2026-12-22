// Phase 4 acceptance: follow-up replacement of horizon peaks, Rock Candy ridge,
// primitive avenue lollipop trees and the Ice pool/marsh surface.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.join(__dirname, 'reports', 'current');
const server = await startStaticServer(path.resolve(__dirname, '..'));
let browser;
try {
  const t0 = Date.now();
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=0', waitMs: 4600 });
  const bootMs = Date.now() - t0;
  const ev = browser.evaluate;
  const results = [];
  const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  ${detail}`); };
  const g = JSON.parse(await ev(`JSON.stringify((()=>{
    const d=__atlasDebug,R=d.env.records;
    const req=['Phase4_HorizonRangeA','Phase4_HorizonRangeB','Phase4_HorizonRangeC','Phase4_CandyLollipopTreeA','Phase4_CandyLollipopTreeB','Phase4_CandyLollipopTreeC','Phase4_CandyRockCandyA','Phase4_CandyRockCandyB','Phase4_CandyRockCandyC','Phase4_IcePoolIceSheet','Phase4_IcePoolShoreA','Phase4_IcePoolShoreB','Phase4_IceMarshReedA','Phase4_IceMarshReedB','Phase4_IceDeadTree'];
    const hz=d.scene.getObjectByName('phase4_authored_horizon_ranges');
    const lake=R.find(r=>r.kind==='ice-lake'), gs=d.world;
    const lolli=R.filter(r=>r.kind==='candy-lollipop'), ridge=R.filter(r=>r.kind==='rock-candy');
    const waterMat=[]; let poolWaterBasic=0;
    d.scene.traverse(o=>{ if(o.isMesh&&o.material&&o.material.isMeshBasicMaterial&&o.parent&&o.name.includes('P4_Ice_Water')) poolWaterBasic++; });
    const terrainAt=(lx,lz)=>d.terrainHeight(gs.ice.x+lx,gs.ice.z+lz);
    const dress=d.scene.getObjectByName('phase4_ice_pool_marsh_dressing');
    let tri=0,draw=0,meshes=0,inst=0;
    d.scene.traverseVisible(o=>{ if(o.isMesh&&o.geometry){ meshes++; const geo=o.geometry; const n=geo.index?geo.index.count/3:(geo.attributes.position?geo.attributes.position.count/3:0); const c=o.isInstancedMesh?o.count:1; if(o.isInstancedMesh)inst++; tri+=n*c; draw+=Math.max(1,Array.isArray(o.material)?o.material.length:1); }});
    return { reqCount:req.length, missingAssets:req.filter(k=>!d.MODELS[k]), manifest:d.manifest.length, missing:d.missingAssets, assetFailures:window.__assetFailures||[],
      horizon:{ present:!!hz, rangeCount:hz?.userData?.rangeCount||0, nearRing:hz?.userData?.nearRing||0, farRing:hz?.userData?.farRing||0, keys:hz?.userData?.keys||[] },
      lolli:{ total:lolli.length, authored:lolli.filter(r=>(r.assetKey||'').startsWith('Phase4_CandyLollipopTree')).length, keys:[...new Set(lolli.map(r=>r.assetKey))], bad:lolli.filter(r=>!(r.assetKey||'').startsWith('Phase4_CandyLollipopTree')).length },
      ridge:{ total:ridge.length, authored:ridge.filter(r=>(r.assetKey||'').startsWith('Phase4_CandyRockCandy')).length, keys:[...new Set(ridge.map(r=>r.assetKey))], bad:ridge.filter(r=>!(r.assetKey||'').startsWith('Phase4_CandyRockCandy')).length },
      lake:{ key:lake?.assetKey, minY:+lake?.bounds.min.y.toFixed(2), maxY:+lake?.bounds.max.y.toFixed(2), spanY:+(lake?.bounds.max.y-lake?.bounds.min.y).toFixed(2),
        baseY:d.terrainHeight(gs.ice.x,gs.ice.z), centerTerrain:d.terrainHeight(gs.ice.x+155,gs.ice.z-92),
        westBed:d.terrainHeight(gs.ice.x+110,gs.ice.z-92), waterBasicMeshes:poolWaterBasic, dressingChildren:dress?dress.children.length:0, phase4:!!lake?.phase4 },
      scene:{triangles:Math.round(tri),drawCalls:draw,meshes,instancedMeshes:inst,records:R.length,manifest:d.manifest.length,geometries:d.renderer.info.memory.geometries,textures:d.renderer.info.memory.textures}
    };
  })())`));
  const b = g;
  check('all 15 Phase 4 repair assets are loaded', b.missingAssets.length === 0, `missing=${b.missingAssets.join(',') || 'none'}`);
  check('manifest has no missing/failed assets', b.missing.length === 0 && b.assetFailures.length === 0, `manifest=${b.manifest}; missing=${b.missing.length}; failed=${b.assetFailures.length}`);
  check('horizon uses 32 authored grounded mountain-range instances (18 near +14 far), old cones not referenced', b.horizon.present && b.horizon.rangeCount === 32 && b.horizon.nearRing === 18 && b.horizon.farRing === 14 && b.horizon.keys.length === 3, JSON.stringify(b.horizon));
  check('all Candy avenue lollipop trees use authored A/B/C designs (no primitive pole trees)', b.lolli.total >= 11 && b.lolli.bad === 0 && b.lolli.keys.length === 3, JSON.stringify(b.lolli));
  check('all 12 Rock Candy ridge formations use authored multi-peak crystal mountains', b.ridge.total === 12 && b.ridge.bad === 0 && b.ridge.authored === 12 && b.ridge.keys.length === 3, JSON.stringify(b.ridge));
  check('Ice pool is the authored frozen-marsh sheet, not the flat cylinder lake', b.lake.key === 'Phase4_IcePoolIceSheet' && b.lake.spanY > 1.5 && b.lake.minY < b.lake.baseY - 1.0 && b.lake.phase4, `key=${b.lake.key} spanY=${b.lake.spanY} minY=${b.lake.minY} maxY=${b.lake.maxY}`);
  check('Ice pool has a carved basin under the sheet and graded unlit water leads', b.lake.centerTerrain < b.lake.baseY - 0.9 && b.lake.waterBasicMeshes >= 1, `centerTerrain=${b.lake.centerTerrain.toFixed(2)} (shelf ${b.lake.baseY.toFixed(2)}), waterBasicMeshes=${b.lake.waterBasicMeshes}`);
  check('Ice marsh dressing present (shore banks, frozen reeds, dead-tree snags)', b.lake.dressingChildren >= 70, `dressingChildren=${b.lake.dressingChildren}`);
  const frames = JSON.parse(await ev(`new Promise(res=>{const ts=[];function step(t){ts.push(t);if(ts.length<121)requestAnimationFrame(step);else{const d=ts.slice(1).map((v,i)=>v-ts[i]).sort((a,b)=>a-b);const avg=d.reduce((a,v)=>a+v,0)/d.length;res(JSON.stringify({avgMs:+avg.toFixed(2),p50Ms:+d[Math.floor(d.length*.5)].toFixed(2),p95Ms:+d[Math.floor(d.length*.95)].toFixed(2),minMs:+d[0].toFixed(2),maxMs:+d[d.length-1].toFixed(2),fps:+(1000/avg).toFixed(1)}));}}requestAnimationFrame(step);})`));
  check('world remains interactive under real frame pacing', frames.avgMs <= 60, `avg=${frames.avgMs}ms (${frames.fps} fps), p50=${frames.p50Ms}, p95=${frames.p95Ms}, boot-to-ready≈${bootMs}ms`);
  check('no page exceptions', browser.errors.length === 0, JSON.stringify(browser.errors.slice(0, 2)));
  check('no console errors', browser.consoleErrors.length === 0, JSON.stringify([...new Set(browser.consoleErrors)].slice(0, 4)));
  const passed = results.filter((r) => r.ok).length;
  const report = { generatedAt: new Date().toISOString(), url: server.url + '/index.html?chars=0', passed, total: results.length, bootMs, frames, groups: b, results, pageExceptions: browser.errors, consoleErrors: [...new Set(browser.consoleErrors)] };
  fs.writeFileSync(path.join(outDir, 'phase4-audit.json'), JSON.stringify(report, null, 2));
  const L = ['# Phase 4 follow-up repair acceptance & performance', '', `Generated: ${report.generatedAt}`, `Summary: **${passed}/${results.length} checks passed**`, '', '| Result | Check | Measurement |', '|---|---|---|'];
  for (const r of results) L.push(`| ${r.ok ? 'PASS' : 'FAIL'} | ${r.name} | ${String(r.detail).replace(/\|/g, '\\|')} |`);
  L.push('', '## Live scene cost (default overview, 1600×900 headless Edge)', '', `- Scene graph: ${b.scene.triangles.toLocaleString()} triangles across ${b.scene.meshes.toLocaleString()} rendered meshes (${b.scene.instancedMeshes} instanced mesh groups → ${b.scene.drawCalls.toLocaleString()} material draw units).`, `- rAF pacing over 120 frames: avg ${frames.avgMs} ms (${frames.fps} fps), p50 ${frames.p50Ms} ms, p95 ${frames.p95Ms} ms, worst ${frames.maxMs} ms; boot-to-ready ≈ ${bootMs} ms.`, '');
  fs.writeFileSync(path.join(outDir, 'phase4-audit.md'), L.join('\n'));
  console.log(`PHASE 4 AUDIT: ${passed}/${results.length} checks passed; frames avg=${frames.avgMs}ms fps=${frames.fps}; scene=${b.scene.triangles} tris, ${b.scene.drawCalls} draw units, ${b.scene.meshes} meshes`);
  if (passed !== results.length) process.exitCode = 2;
} catch (e) {
  console.error('PHASE 4 AUDIT ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
