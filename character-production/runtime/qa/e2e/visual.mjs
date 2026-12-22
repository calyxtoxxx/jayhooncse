// Visual safety sweep for rig-limited Jay and full-rig Sunghoon.
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const QA = path.resolve(__dirname, '..');
const EDGE = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL = process.env.RUNTIME_URL || 'http://127.0.0.1:8791/';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ executablePath: EDGE, headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio'] });
const page = await browser.newPage({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
const logs = [];
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') { const t = m.text(); if (!/ReadPixels|GL Driver/.test(t)) logs.push(`[${m.type()}] ${t}`); } });
page.on('pageerror', (e) => logs.push(`[pageerror] ${e.message}`));
const clip = async (name) => { await page.locator('#stageViewport').screenshot({ path: path.join(QA, 'visual', name) }); };
const st = (id) => page.evaluate((id) => window.__studio.getDiagnostics()[id], id);
try {
  await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => window.__studio && window.__studio.ready, null, { timeout: 120000 });
  await sleep(1500);
  console.log('JAY RIG', JSON.stringify((await st('jay')).rig));
  console.log('SUN RIG', JSON.stringify((await st('sunghoon')).rig));
  console.log('JAY CLIPS', (await st('jay')).rawClips.join(','), 'ENABLED', (await st('jay')).clips.join(','));
  console.log('SUN CLIPS', (await st('sunghoon')).clips.join(','));
  await page.screenshot({ path: path.join(QA, 'visual', 'a-initial.png') });

  // Jay safe gestures
  await page.locator('.cast-card[data-actor="jay"]').click();
  for (const [action, wait, label] of [['Wave', 800, 'jay-wave'], ['CrossArms', 1000, 'jay-crossarms'], ['Nod', 500, 'jay-nod'], ['ShakeHead', 600, 'jay-shake'], ['Shrug', 800, 'jay-shrug'], ['Laugh', 800, 'jay-laugh'], ['Surprise', 300, 'jay-surprise'], ['Point', 800, 'jay-point'], ['Dance', 900, 'jay-dance'], ['Think', 1100, 'jay-think'], ['Guitar', 1000, 'jay-guitar']]) {
    await page.evaluate(() => window.__studio.triggerGesture('Idle'));
    await sleep(250);
    await page.locator(`.gesture-btn[data-action="${action}"]`).click();
    await sleep(wait);
    const d = await st('jay');
    console.log(action, JSON.stringify({ src: d.state.source, native: d.state.nativeAction, proc: d.state.proceduralAction, expr: d.state.expression, action: d.state.action, serr: d.error }));
    await page.locator('#stageViewport').screenshot({ path: path.join(QA, 'visual', label + '.png') });
    await sleep(action === 'Guitar' ? 6000 : 2600);
  }
  await page.evaluate(() => window.__studio.triggerGesture('Idle'));
  await sleep(300);
  // Jay walk together (root only) mid + arrive
  await page.locator('.motion-btn[data-motion="walk"]').click();
  await sleep(850); await clip('jay-walk-mid.png');
  await sleep(1700); await clip('jay-walk-arrived.png');
  await page.locator('.motion-btn[data-motion="apart"]').click();
  await sleep(2100); await clip('jay-apart.png');

  // Sunghoon missing-native procedural gestures + native
  await page.locator('.cast-card[data-actor="sunghoon"]').click();
  for (const [action, wait, label] of [['CrossArms', 1100, 'sun-crossarms'], ['Dance', 900, 'sun-dance'], ['Think', 1100, 'sun-think'], ['Guitar', 1000, 'sun-guitar']]) {
    await page.evaluate(() => window.__studio.triggerGesture('Idle'));
    await sleep(250);
    await page.locator(`.gesture-btn[data-action="${action}"]`).click();
    await sleep(wait);
    await clip(label + '.png');
    await sleep(action === 'Dance' || action === 'Guitar' ? 5200 : 2900);
  }
  // Sunghoon Talk & gerund via speaking test
  await page.evaluate(() => window.__studio.triggerGesture('Idle'));
  await sleep(250);
  await page.locator('.gesture-btn[data-action="Talk"]').click().catch(() => {});
  await sleep(400);
  await page.evaluate(() => { window.__studio.speakTest('Ladies and gentlemen, welcome to the midnight duet.', 'sunghoon'); });
  await sleep(1300); await clip('sun-speaking.png');

  // Conversation with duet (may be offline depending on cooldown)
  await page.evaluate(() => window.__studio.stop());
  await sleep(500);
  await page.locator('.cast-card[data-actor="jay"]').click();
  await page.locator('.motion-btn[data-motion="walk"]').click();
  await sleep(2300);
  await page.locator('#messageInput').fill('Settle this: who has better hair?');
  await page.locator('#letTalkBtn').click();
  await page.waitForFunction(() => window.__studio.transcript.some((e) => e.duet), null, { timeout: 60000 }).catch(() => {});
  await sleep(1700); await page.locator('#stageViewport').screenshot({ path: path.join(QA, 'visual', 'duet-jay.png') });
  await page.waitForFunction(() => window.__studio.state.speakingActorId === 'sunghoon', null, { timeout: 45000 }).catch(() => {});
  await sleep(1100); await page.locator('#stageViewport').screenshot({ path: path.join(QA, 'visual', 'duet-sunghoon.png') });
  await page.waitForFunction(() => !window.__studio.engine.busy, null, { timeout: null }).catch(() => {});
  await sleep(1200); await page.locator('#stageViewport').screenshot({ path: path.join(QA, 'visual', 'duet-finished.png') });
  console.log('TRANSCRIPT', JSON.stringify(await page.evaluate(() => window.__studio.transcript.map((e) => ({ s: e.speaker, p: e.provider, on: e.online, t: e.text })))));
  console.log('LOGS', JSON.stringify(logs));
} catch (err) {
  console.log('VISUAL_ERROR', err.message);
  await page.screenshot({ path: path.join(QA, 'visual', 'error.png') }).catch(() => {});
  console.log('LOGS', JSON.stringify(logs));
  process.exitCode = 1;
} finally { await browser.close(); }
