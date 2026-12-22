// Independent Playwright/Edge runtime QA run by lead.
import { chromium } from 'file:///F:/jayhooncse/character-production/runtime/qa/e2e/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
import path from 'node:path';
const OUT = 'F:/jayhooncse/character-production/reports/runtime';
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--hide-scrollbars'],
});
const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
const consoleLogs = [];
page.on('console', m => { if (['error', 'warning'].includes(m.type())) consoleLogs.push(`[${m.type()}] ${m.text()}`); });
page.on('pageerror', e => consoleLogs.push(`[pageerror] ${e.message}`));
page.on('requestfailed', r => consoleLogs.push(`[requestfailed] ${r.url()} ${r.failure()?.errorText}`));
const report = { when: new Date().toISOString(), checks: {}, shots: [] };
const shot = async (name) => { const f = path.join(OUT, name + '.png'); await page.screenshot({ path: f }); report.shots.push(f); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
try {
  await page.goto('http://127.0.0.1:8791/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => window.__studio && (window.__studio.ready || window.__studio.bootError), null, { timeout: 120000 });
  await sleep(1800);
  let diag = await page.evaluate(() => window.__studio.getDiagnostics());
  report.checks.boot = { ready: diag.state.ready, bootError: diag.state.bootError || null, consoleErrors: diag.state.consoleErrors, jay: { clips: diag.jay.clips, morphs: diag.jay.morphs.targetCount, morphKeys: diag.jay.morphs.keys, bones: diag.jay.bones.length, loadMs: diag.jay.loadMs, error: diag.jay.error }, sunghoon: { clips: diag.sunghoon.clips, rawClips: diag.sunghoon.rawClips, morphs: diag.sunghoon.morphs.targetCount, morphKeys: diag.sunghoon.morphs.keys, bones: diag.sunghoon.bones.length, loadMs: diag.sunghoon.loadMs, error: diag.sunghoon.error } };
  await shot('01-wide-initial');

  // Idle animation actually advances.
  const idleA = await page.evaluate(() => { const s = window.__studio; const a = s.characters.jay; return { t: a.mixer.time, action: a.currentActionName, source: a.currentSource }; });
  await sleep(1100);
  const idleB = await page.evaluate(() => { const s = window.__studio; const a = s.characters.jay; return { t: a.mixer.time, action: a.currentActionName, source: a.currentSource }; });
  report.checks.idleAdvancing = { before: idleA, after: idleB, advancing: idleB.t > idleA.t };

  // Camera preset closeups.
  await page.click('#cameraBar button[data-preset="jay-portrait"]').catch(async () => { await page.evaluate(() => window.__studio.setCameraPreset('jay-portrait')); });
  await sleep(1500); await shot('02-jay-portrait');
  await page.click('#cameraBar button[data-preset="sunghoon-portrait"]').catch(async () => { await page.evaluate(() => window.__studio.setCameraPreset('sunghoon-portrait')); });
  await sleep(1500); await shot('03-sunghoon-portrait');
  await page.click('#cameraBar button[data-preset="wide"]').catch(async () => { await page.evaluate(() => window.__studio.setCameraPreset('wide')); });
  await sleep(1300);

  // Real gesture through runtime API.
  const wave = await page.evaluate(() => window.__studio.triggerGesture('Wave', 'jay'));
  await sleep(450);
  const waveState = await page.evaluate(() => { const d = window.__studio.getDiagnostics(); return { state: d.jay.state, motion: d.jay.motion, expression: d.jay.state.expression }; });
  report.checks.gestureWaveJay = { result: wave, during: waveState };
  await shot('04-jay-wave');
  await sleep(2400);

  // Expression morphs.
  const exprResult = await page.evaluate(() => {
    const s = window.__studio; s.setActive('jay'); const ok = s.setExpression('happy', 'jay'); const a = s.characters.jay;
    return { ok, expression: a.expression, active: a.morph?.active ? [...a.morph.active.entries()].slice(0,8) : Object.keys(a.morph || {}), morphState: a.morph?.debugState?.() || null };
  });
  await sleep(500);
  report.checks.expressionHappyJay = exprResult;
  await shot('05-jay-happy');
  await page.evaluate(() => window.__studio.setExpression('neutral', 'jay'));

  // Locomotion: walk together.
  const pos0 = await page.evaluate(() => ({ jay: { x: window.__studio.characters.jay.group.position.x, z: window.__studio.characters.jay.group.position.z }, sun: { x: window.__studio.characters.sunghoon.group.position.x, z: window.__studio.characters.sunghoon.group.position.z } }));
  const motion = await page.evaluate(() => window.__studio.triggerMotion('walk'));
  await sleep(900);
  const posMid = await page.evaluate(() => { const s = window.__studio; return { jay: { x: s.characters.jay.group.position.x, z: s.characters.jay.group.position.z, action: s.characters.jay.currentActionName, travel: !!s.characters.jay.travel }, sun: { x: s.characters.sunghoon.group.position.x, z: s.characters.sunghoon.group.position.z, action: s.characters.sunghoon.currentActionName, travel: !!s.characters.sunghoon.travel } }; });
  await shot('06-walk-together-mid');
  await sleep(2800);
  const pos1 = await page.evaluate(() => { const s = window.__studio; return { jay: { x: s.characters.jay.group.position.x, z: s.characters.jay.group.position.z, yaw: s.characters.jay.group.rotation.y }, sun: { x: s.characters.sunghoon.group.position.x, z: s.characters.sunghoon.group.position.z, yaw: s.characters.sunghoon.group.rotation.y } }; });
  await shot('07-walk-together-arrived');
  report.checks.walkTogether = { result: motion, start: pos0, mid: posMid, end: pos1 };

  // Reset positions using apart.
  await page.evaluate(() => window.__studio.triggerMotion('apart'));
  await sleep(3400);
  await shot('08-apart-reset');

  // Browser TTS + lip-sync actual playback for each character.
  for (const id of ['jay', 'sunghoon']) {
    const samples = [];
    await page.evaluate((id) => { window.__leadDone = false; window.__studio.speakTest('Good evening. My name is ' + (id === 'jay' ? 'Marshall Lee Jay, and this velvet stage is mine tonight.' : 'Prince Gumball Sunghoon. It is a pleasure to make your acquaintance.'), id).then(() => { window.__leadDone = true; }); }, id);
    for (let i = 0; i < 80; i++) {
      await sleep(180);
      const sample = await page.evaluate(() => { const s = window.__studio; const d = s.getDiagnostics(); const a = s.characters[d.state.activeId] || s.characters.jay; return { done: window.__leadDone, speech: d.state.speechState, speaking: a.speaking, viseme: a.viseme, jaw: a.morph?.getWeight ? a.morph.getWeight('jawopen') : null, keys: a.morph?.active ? [...a.morph.active.keys()].slice(0,5) : [] }; });
      samples.push(sample);
      if (sample.done) break;
    }
    report.checks['tts_' + id] = { samples: samples.length, states: [...new Set(samples.map(s => s.speech))], speakingFrames: samples.filter(s => s.speaking).length, visemeFrames: samples.filter(s => s.viseme).map(s => s.viseme).slice(0, 30), distinctVisemes: [...new Set(samples.filter(s => s.viseme).map(s => s.viseme))], done: samples.at(-1)?.done };
    await sleep(300);
  }

  // Text conversation. Make sure chosen target works; wait for real backend response.
  await page.evaluate(() => window.__studio.setTarget('jay'));
  await page.fill('#messageInput', 'Jay, in one original sentence: what would you play on your axe-bass to impress Prince Gumball tonight?');
  const send = await page.evaluate(async () => { window.__studio.state.target = 'jay'; return await window.__studio.sendMessage(); });
  // sendMessage reads target from engine; ensure engine target is jay via left UI if our direct state did not.
  let transcript = await page.evaluate(() => window.__studio.transcript.map(e => ({ speaker: e.speaker, text: e.text, provider: e.provider, online: e.online, mood: e.mood, gesture: e.gesture })));
  if (!transcript.some(e => e.speaker === 'jay')) {
    await page.click('#modeSegment button[data-target="jay"]');
    await page.fill('#messageInput', 'Jay, in one original sentence: what would you play on your axe-bass to impress Prince Gumball tonight?');
    await page.click('#sendBtn');
    for (let i = 0; i < 160; i++) { await sleep(300); transcript = await page.evaluate(() => window.__studio.transcript.map(e => ({ speaker: e.speaker, text: e.text, provider: e.provider, online: e.online, mood: e.mood, gesture: e.gesture }))); if (transcript.some(e => e.speaker === 'jay')) break; }
  }
  await sleep(1200); await shot('09-conversation-jay');
  report.checks.chatJay = { send, transcript };
  // Wait until speech completes before next.
  for (let i = 0; i < 120; i++) { await sleep(300); const busy = await page.evaluate(() => window.__studio.engine.busy || window.__studio.state.speakingActorId); if (!busy) break; }

  // Duet generation backend route via runtime.
  await page.click('#modeSegment button[data-target="group"]').catch(()=>{});
  await page.fill('#messageInput', 'Improvise a short friendly argument about who has better hair.');
  const beforeLen = await page.evaluate(() => window.__studio.transcript.length);
  await page.click('#letTalkBtn').catch(async () => { await page.evaluate(() => window.__studio.letThemTalk({ topic: 'Improvise a short friendly argument about who has better hair.', turns: 2 })); });
  let t2 = [];
  for (let i = 0; i < 180; i++) { await sleep(350); t2 = await page.evaluate(() => window.__studio.transcript.map(e => ({ speaker: e.speaker, text: e.text, provider: e.provider, online: e.online, mood: e.mood, gesture: e.gesture }))); if (t2.length >= beforeLen + 2 && !(await page.evaluate(() => window.__studio.engine.busy))) break; }
  await shot('10-duet');
  report.checks.duet = { beforeLen, transcript: t2 };
  report.consoleLogs = consoleLogs;
  report.finalDiagState = await page.evaluate(() => { const d = window.__studio.getDiagnostics(); return d.state; });
} catch (err) {
  report.error = String(err?.stack || err);
  await shot('99-error').catch(() => {});
  report.consoleLogs = consoleLogs;
} finally {
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'lead-e2e.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify({ error: report.error, checks: Object.keys(report.checks), shots: report.shots.length, console: report.consoleLogs }, null, 2));
}
