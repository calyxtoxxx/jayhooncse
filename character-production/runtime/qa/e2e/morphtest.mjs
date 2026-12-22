// Isolate every morph target on each rig (one at a time, weight 1) so we can
// see which exported blendshapes are visually safe in WebGL.
import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const QA = path.resolve(__dirname, '..');
const OUT = path.join(QA, 'morphsweep');
fs.mkdirSync(OUT, { recursive: true });
const EDGE = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL = process.env.RUNTIME_URL || 'http://127.0.0.1:8791/';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ executablePath: EDGE, headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 1 });
const logs = [];
page.on('pageerror', (e) => logs.push(e.message));
await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
await page.waitForFunction(() => window.__studio && window.__studio.ready, null, { timeout: 120000 });
await sleep(1200);
const result = {};
for (const id of ['jay', 'sunghoon']) {
  await page.locator('#cameraBar button[data-preset="' + id + '-portrait"]').click();
  await sleep(1400);
  // Freeze the morph controller so it cannot overwrite manual weights.
  const keys = await page.evaluate((id) => {
    const a = window.__studio.characters[id]; const m = a.morph; m.autoBlink = false; m.blinkValue = 0; m.expressionWeights = {}; m.visemeWeights = {}; m.update = () => 0; m.setEyeSway = () => {};
    for (const entries of m.channels.values()) for (const e of entries) e.mesh.morphTargetInfluences[e.index] = 0;
    return [...m.channels.keys()].sort();
  }, id);
  await sleep(500);
  const zero = await page.locator('#stageViewport').screenshot({ path: path.join(OUT, `${id}-00-zero.png`) });
  result[id] = [];
  for (const key of keys) {
    await page.evaluate(({ id, key }) => {
      const m = window.__studio.characters[id].morph;
      for (const [k, entries] of m.channels) for (const e of entries) e.mesh.morphTargetInfluences[e.index] = k === key ? 1 : 0;
    }, { id, key });
    await sleep(350);
    const buf = await page.locator('#stageViewport').screenshot({ path: path.join(OUT, `${id}-${key}.png`) });
    result[id].push({ key, bytes: buf.length });
  }
}
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(result, null, 2));
console.log('done', Object.fromEntries(Object.entries(result).map(([k, v]) => [k, v.length])), 'logs', logs);
await browser.close();
