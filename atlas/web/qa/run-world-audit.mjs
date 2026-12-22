// Reproducible world geometry/placement/collision/navigation audit.
// Usage (from atlas/web):  node qa/run-world-audit.mjs [--out DIR]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const outDir = process.argv.includes('--out') ? path.resolve(process.argv[process.argv.indexOf('--out') + 1]) : path.join(__dirname, 'reports', 'current');
fs.mkdirSync(outDir, { recursive: true });

const server = await startStaticServer(webRoot);
let browser;
try {
  browser = await launchBrowser({ url: server.url + '/index.html', width: 1600, height: 900, query: '?chars=1', waitMs: 5000 });
  const auditCode = fs.readFileSync(path.join(__dirname, 'world-audit.js'), 'utf8');
  const report = await browser.evaluate(auditCode);
  report.runtime = {
    url: server.url + '/index.html?chars=1', viewport: '1600x900',
    pageExceptions: browser.errors, consoleErrors: browser.consoleErrors,
    consoleWarnings: browser.consoleLogs.filter((l) => l.startsWith('warning')),
    edge: 'headless Microsoft Edge via CDP', userAgent: await browser.evaluate('navigator.userAgent'),
  };
  if (browser.errors.length || browser.consoleErrors.length) {
    report.failures.push({ section: 'runtime', message: 'Page exceptions or console errors', detail: { pageExceptions: browser.errors, consoleErrors: browser.consoleErrors } });
  }
  report.summary.failureCount = report.failures.length;
  fs.writeFileSync(path.join(outDir, 'world-audit.json'), JSON.stringify(report, null, 2));

  // ------------------------------------------------------------- markdown --
  const L = [];
  const S = report.sections;
  L.push('# World geometry, placement, collision & navigation audit');
  L.push('');
  L.push(`Generated: ${report.generatedAt}`);
  L.push(`URL: \`${report.runtime.url}\` at ${report.runtime.viewport} · ${report.runtime.edge}`);
  L.push('');
  L.push('## Result');
  L.push('');
  L.push(`- **Environment records inspected:** ${report.summary.environmentObjects}`);
  L.push(`- **Asset manifest:** ${S.models.loadedCount}/${S.models.manifestCount} loaded; missing: ${S.models.missing.length ? S.models.missing.join(', ') : 'none'}`);
  L.push(`- **Runtime:** page exceptions ${report.runtime.pageExceptions.length}, console errors ${report.runtime.consoleErrors.length}`);
  L.push(`- **Colliders:** ${report.summary.colliders} player colliders + ${report.summary.ringColliders} curtain rings`);
  L.push(`- **Scene:** ${report.summary.sceneMeshes} meshes, ${report.summary.sceneTriangles.toLocaleString()} triangles`);
  L.push(`- **Failure groups:** ${report.failures.length ? report.failures.map((f) => f.section).join(', ') : 'none'}`);
  L.push('');
  L.push('Physical classes: ' + Object.entries(S.inventory.classes).map(([k, v]) => `${k} ${v}`).join(' · '));
  L.push('');
  L.push('## 1. Asset bounds, pivots and missing assets');
  L.push('');
  L.push('| Asset | Local min Y | Local max Y | Size X×Y×Z | Pivot-to-center X/Y/Z | Meshes | Tris | Origin |');
  L.push('|---|---:|---:|---|---|---:|---:|---|');
  for (const [k, m] of Object.entries(S.models.models)) {
    const origin = m.originAtBase ? 'at base' : (m.originAboveBase ? 'above base (hanging/pivot)' : 'offset');
    L.push(`| ${k} | ${m.localMin[1]} | ${m.localMax[1]} | ${m.size.join(' × ')} | ${m.pivotToCenter.join(' / ')} | ${m.meshes} | ${m.tris} | ${origin} |`);
  }
  if (S.models.unusedModels.length) L.push(`\nLegacy manifest models not instantiated in this build: ${S.models.unusedModels.join(', ')}.`);
  L.push('');
  L.push('## 2. Grounding and support');
  L.push('');
  L.push(`- Terrain-seated records checked with dense footprint sampling: **${S.grounding.terrainSeatedChecked}** (${S.grounding.terrainSeatedPassed} pass / ${S.grounding.terrainSeatedFailed} fail).`);
  L.push(`- Cottage foundations checked: **${S.grounding.foundationsChecked}** — failures: ${S.grounding.foundationFails.length}.`);
  L.push(`- Asset-surface items (market food / log-top breakfast): **${S.grounding.assetSurfaceItemsChecked}** checked — failures: ${S.grounding.assetSurfaceFails.length}.`);
  L.push(`- Wall-mounted hanging lanterns: failures: ${S.grounding.attachmentFails.length}.`);
  L.push('');
  if (S.grounding.groundFails.length) {
    L.push('### Grounding failures');
    L.push('');
    L.push('| Record | Kind | Method | Samples | Gap / allowed | Penetration / allowed | Issue |');
    L.push('|---|---|---|---:|---|---|---|');
    for (const g of S.grounding.groundFails) L.push(`| ${g.id} | ${g.kind} | ${g.method} | ${g.samples} | ${g.gapMax} / ${g.allowedGap} | ${g.penetrationMax} / ${g.allowedPenetration} | ${g.issue} |`);
    L.push('');
  }
  if (S.grounding.foundationFails.length) {
    L.push('### Foundation failures');
    for (const f of S.grounding.foundationFails) L.push(`- ${f.id}: ${JSON.stringify(f)}`);
    L.push('');
  }
  if (S.grounding.assetSurfaceFails.length) {
    L.push('### Asset-surface failures');
    for (const f of S.grounding.assetSurfaceFails) L.push(`- ${f.id}: ${f.issue || JSON.stringify(f)}`);
    L.push('');
  }
  if (S.grounding.attachmentFails.length) {
    L.push('### Attachment failures');
    for (const f of S.grounding.attachmentFails) L.push(`- ${f.id}: ${JSON.stringify(f)}`);
    L.push('');
  }
  L.push('## 3. Collider integrity');
  L.push('');
  L.push(`- Collider issues: ${S.colliders.invalidIssues}; static solids with a collider: ${S.colliders.staticSolidWithCollider}/${S.colliders.staticSolidRecords}; interactive with a collider: ${S.colliders.interactiveWithCollider}/${S.colliders.interactiveRecords}; missing: ${S.colliders.missingCollider.length}; footprint/height mismatches: ${S.colliders.mismatchCount}.`);
  for (const x of S.colliders.issuesSample.slice(0, 12)) L.push(`  - issue ${x.id}: ${x.issue || JSON.stringify(x)}`);
  for (const x of S.colliders.missingCollider.slice(0, 15)) L.push(`  - missing collider: ${x.id} (${x.kind})`);
  for (const x of S.colliders.horizontalOrVerticalMismatch.slice(0, 12)) L.push(`  - mismatch: ${x.kind} ${x.id} colliders=${JSON.stringify(x.colliders)}`);
  L.push('');
  L.push('## 4. Unintended object intersections');
  L.push('');
  L.push(`- Solid-vs-solid overlaps: **${S.intersections.solidOverlapCount}**; decorative overlaps: ${S.intersections.decorativeOverlapCount}.`);
  for (const p of S.intersections.solidOverlapSample.slice(0, 30)) L.push(`  - ${p.aKind} \`${p.a}\` × ${p.bKind} \`${p.b}\` @ ${p.aCenter}`);
  for (const p of S.intersections.decorativeOverlapSample.slice(0, 10)) L.push(`  - soft: ${p.aKind} × ${p.bKind} @ ${p.aCenter}`);
  L.push('');
  L.push('## 5. Navigation');
  L.push('');
  L.push(`- Trail samples tested: ${S.navigation.trailSamples}; blocked: ${S.navigation.trailBlocked}.`);
  for (const t of S.navigation.trailChecks) L.push(`  - ${t.label}: ${t.samples} points over ${t.routeLength} m, blocked ${t.blocked}${t.blockedSample.length ? ' — e.g. ' + JSON.stringify(t.blockedSample.slice(0, 4)) : ''}`);
  for (const g of S.navigation.gateAndStreetChecks) L.push(`- ${g.name}: ${g.tested} probes, blocked ${g.blocked}${g.blockedSample.length ? ' — ' + JSON.stringify(g.blockedSample.slice(0, 6)) : ''}`);
  L.push(`- Registered walkable surfaces: ${S.navigation.walkableChecks.length}; failed samples: ${S.navigation.walkableFailed}.`);
  for (const w of S.navigation.walkableChecks) L.push(`  - ${w.id} (${w.kind}): ${w.samples} samples, failed ${w.failed}${w.failed ? ' — ' + JSON.stringify(w.sample.slice(0, 3)) : ''}`);
  L.push('');
  L.push('## 6. Hero geometry presence');
  L.push('');
  L.push('| Hero kind | Records | Triangles | Bounds min | Bounds max |');
  L.push('|---|---:|---:|---|---|');
  for (const [k, h] of Object.entries(S.heroGeometry)) L.push(`| ${k} | ${h.count} | ${h.triangles.toLocaleString()} | ${JSON.stringify(h.boundsMin)} | ${JSON.stringify(h.boundsMax)} |`);
  L.push('');
  L.push('## Failure groups');
  L.push('');
  if (!report.failures.length) L.push('No automated failures.');
  for (const f of report.failures) L.push(`- **${f.section}** — ${f.message}${f.detail ? ': ' + JSON.stringify(f.detail).slice(0, 600) : ''}`);
  L.push('');
  fs.writeFileSync(path.join(outDir, 'world-audit.md'), L.join('\n'));
  console.log(`WORLD AUDIT: ${report.summary.environmentObjects} records, ${report.failures.length} failure group(s)`);
  for (const f of report.failures) console.log('  FAIL', f.section, '-', f.message, f.detail ? JSON.stringify(f.detail).slice(0, 300) : '');
  if (report.failures.length) process.exitCode = 2;
} catch (e) {
  console.error('AUDIT ERROR', e.stack || e);
  process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
