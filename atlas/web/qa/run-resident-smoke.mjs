// Fresh-browser integrity check for both real 3D residents.
// Usage (from atlas/web): node qa/run-resident-smoke.mjs
import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startStaticServer, launchBrowser, sleep } from './lib/cdp.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const server = await startStaticServer(webRoot);
let browser;

try {
  browser = await launchBrowser({
    url: server.url + '/index.html',
    width: 1600,
    height: 900,
    query: '?chars=1',
    waitMs: 500,
  });

  await browser.waitFor(
    'window.__atlasDebug && window.__atlasDebug.hillResidents.length === 2 && window.__atlasDebug.hillResidents.every((a) => a.model && a.holder && a.mixer && Object.keys(a.actions || {}).length > 0)',
    90000,
  );
  await sleep(900);

  const expression = '(() => { const d = window.__atlasDebug; return d.hillResidents.map((a) => { let meshCount = 0, skinnedMeshCount = 0; const joints = new Set(); a.model.traverse((o) => { if (o.isMesh) meshCount++; if (o.isSkinnedMesh && o.skeleton) { skinnedMeshCount++; for (const bone of o.skeleton.bones) joints.add(bone.name || bone.uuid); } }); const clipNames = Object.keys(a.actions || {}); const currentAction = a.currentClip ? a.actions[a.currentClip] : null; return { id: a.id, hasModel: !!a.model, hasHolder: !!a.holder, hasMixer: !!a.mixer, isCutout: !!a.sprite, visible: !!a.model.visible, meshCount, skinnedMeshCount, jointCount: joints.size, clipNames, currentClip: a.currentClip, currentClipRunning: !!(currentAction && currentAction.isRunning()), modelHeight: new d.THREE.Box3().setFromObject(a.model).getSize(new d.THREE.Vector3()).y }; }); })()';
  const residents = await browser.evaluate(expression);

  const byId = Object.fromEntries(residents.map((r) => [r.id, r]));
  assert.deepEqual(Object.keys(byId).sort(), ['jay', 'sunghoon'], 'Expected exactly Jay and Sunghoon');
  for (const [id, expectedClips] of [['jay', 14], ['sunghoon', 15]]) {
    const r = byId[id];
    assert.ok(r.hasModel && r.hasHolder && r.hasMixer, id + ': rigged GLB model/mixer missing');
    assert.equal(r.isCutout, false, id + ': unexpected 2D cutout fallback');
    assert.equal(r.visible, true, id + ': model is not visible');
    assert.ok(r.meshCount > 0, id + ': model contains no meshes');
    assert.ok(r.skinnedMeshCount > 0, id + ': no skinned mesh found');
    assert.equal(r.jointCount, 22, id + ': expected 22 joints');
    assert.equal(r.clipNames.length, expectedClips, id + ': unexpected animation clip count');
    assert.ok(r.currentClip && r.currentClipRunning, id + ': no animation clip is currently running');
    assert.ok(Number.isFinite(r.modelHeight) && r.modelHeight > 0.5, id + ': invalid model bounds');
  }

  assert.equal(browser.errors.length, 0, 'Browser page exceptions: ' + browser.errors.join(' | '));
  assert.equal(browser.consoleErrors.length, 0, 'Browser console errors: ' + browser.consoleErrors.join(' | '));

  console.log('RESIDENT SMOKE: PASS');
  console.log(JSON.stringify(residents, null, 2));
  console.log('No 2D fallbacks used; both 3D rigs, 22-joint skeletons and animation libraries loaded.');
} catch (error) {
  console.error('RESIDENT SMOKE: FAIL');
  console.error(error?.stack || error);
  process.exitCode = 1;
} finally {
  try { await browser?.close(); } catch {}
  try { await server.close(); } catch {}
}
