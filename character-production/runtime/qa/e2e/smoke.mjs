// Quick smoke: load the studio in headless Edge, wait for both GLBs, capture screenshot.
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const QA = path.resolve(__dirname, '..');
const EDGE = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL = process.env.RUNTIME_URL || 'http://127.0.0.1:8791/';
const shot = process.argv[2] || 'baseline-initial.png';

const browser = await chromium.launch({
  executablePath: EDGE, headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--hide-scrollbars'],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
const logs = [];
page.on('console', (msg) => logs.push(`[${msg.type()}] ${msg.text()}`));
page.on('pageerror', (err) => logs.push(`[pageerror] ${err.message}`));
page.on('requestfailed', (req) => logs.push(`[requestfailed] ${req.url()} ${req.failure()?.errorText}`));
try {
  await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => window.__studio && (window.__studio.ready || window.__studio.bootError), null, { timeout: 120000 });
  await page.waitForTimeout(2200);
  const info = await page.evaluate(() => ({
    ready: window.__studio.ready, bootError: window.__studio.bootError,
    diag: window.__studio.getDiagnostics(),
    webgl: window.__studio.renderer?.capabilities?.isWebGL2,
  }));
  console.log(JSON.stringify({ ready: info.ready, bootError: info.bootError, webgl: info.webgl, jay: info.diag.jay && { raw: info.diag.jay.rawClips, clips: info.diag.jay.clips, morphs: info.diag.jay.morphs.targetCount, morphKeys: info.diag.jay.morphs.keys, bones: info.diag.jay.bones.length, state: info.diag.jay.state, loadMs: info.diag.jay.loadMs, error: info.diag.jay.error }, sunghoon: info.diag.sunghoon && { raw: info.diag.sunghoon.rawClips, clips: info.diag.sunghoon.clips, morphs: info.diag.sunghoon.morphs.targetCount, morphKeys: info.diag.sunghoon.morphs.keys, bones: info.diag.sunghoon.bones.length, state: info.diag.sunghoon.state, loadMs: info.diag.sunghoon.loadMs, error: info.diag.sunghoon.error } }, null, 2));
  await page.screenshot({ path: path.join(QA, shot) });
  console.log('SCREENSHOT', path.join(QA, shot));
  console.log('CONSOLE_LOGS', logs.length); for (const l of logs) console.log(l);
} catch (err) {
  console.log('SMOKE_ERROR', err.message);
  console.log('LOGS', logs.join('\n'));
  await page.screenshot({ path: path.join(QA, 'smoke-error.png') }).catch(() => {});
  process.exitCode = 1;
} finally {
  await browser.close();
}
