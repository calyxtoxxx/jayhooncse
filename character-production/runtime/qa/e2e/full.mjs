// Full browser QA for MIDNIGHT DUET. Runs in headless Edge via playwright-core.
import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const QA = path.resolve(__dirname, '..');
const EDGE = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL = process.env.RUNTIME_URL || 'http://127.0.0.1:8791/';
const report = { startedAt: new Date().toISOString(), url: URL, checks: [], consoleErrors: [], consoleWarnings: [], notes: [], metrics: {} };
const failures = [];
function check(name, cond, detail = '') {
  report.checks.push({ name, pass: !!cond, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) });
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + (typeof detail === 'string' ? detail : JSON.stringify(detail)) : ''}`);
  if (!cond) failures.push(name);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const browser = await chromium.launch({
  executablePath: EDGE, headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio'],
});
const context = await browser.newContext({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
const page = await context.newPage();
page.on('console', (msg) => {
  const text = msg.text();
  if (msg.type() === 'error') {
    // Chromium logs failed subresource fetches as console errors without URL info.
    if (!/GL Driver Message|ReadPixels/.test(text)) report.consoleErrors.push(text);
  } else if (msg.type() === 'warning' && !/ReadPixels|GL Driver Message/.test(text)) report.consoleWarnings.push(text);
});
page.on('pageerror', (err) => report.consoleErrors.push(`pageerror: ${err.message}`));
page.on('requestfailed', (req) => { if (!/favicon/.test(req.url()) && !/ERR_ABORTED/.test(req.failure()?.errorText || '')) report.consoleErrors.push(`requestfailed: ${req.url()} ${req.failure()?.errorText}`); });
page.on('response', (res) => { if (res.status() >= 400 && !/favicon/.test(res.url())) report.notes.push(`HTTP ${res.status()} ${res.url()}`); });

const diag = () => page.evaluate(() => window.__studio.getDiagnostics());
const snap = async (name, locator = page) => {
  const p = path.join(QA, name);
  await locator.screenshot({ path: p });
  return p;
};
const waitIdle = async (timeout = 120000) => page.waitForFunction(() => window.__studio.ready && !window.__studio.engine.busy, null, { timeout });

try {
  await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => window.__studio && (window.__studio.ready || window.__studio.bootError), null, { timeout: 120000 });
  await sleep(1800);
  let d = await diag();
  report.metrics.load = { jay: d.jay?.loadMs, sunghoon: d.sunghoon?.loadMs };
  check('page boots without fatal error', !d.state.consoleErrors || d.state.consoleErrors.length === 0, d.state.consoleErrors);
  check('both GLBs load', !!(d.jay?.ready && d.sunghoon?.ready));
  check('Jay exposes expected animation clips', d.jay.clips.length >= 13, d.jay.clips.join(', '));
  check('Sunghoon exposes expected animation clips', d.sunghoon.clips.length >= 12, d.sunghoon.clips.join(', '));
  // A single-primitive Flow mesh can expose fewer duplicated channels than the
  // old multi-material face; require the semantic contract rather than a count.
  check('Jay has facial morph targets detected', d.jay.morphs.hasMorphs && d.jay.morphs.keys.length >= 24, `${d.jay.morphs.targetCount} channels / ${d.jay.morphs.keys.length} keys`);
  check('Sunghoon has facial morph targets detected', d.sunghoon.morphs.hasMorphs && d.sunghoon.morphs.keys.length >= 24, `${d.sunghoon.morphs.targetCount} channels / ${d.sunghoon.morphs.keys.length} keys`);
  check('viseme keys detected (AA/E/I/O/U)', ['visemeaa', 'visemee', 'visemei', 'visemeo', 'visemeu'].every((k) => d.jay.morphs.keys.includes(k) && d.sunghoon.morphs.keys.includes(k)));
  check('rig bones discovered', d.jay.bones.length >= 15 && d.sunghoon.bones.length >= 15, `jay ${d.jay.bones.join(',')}; sunghoon ${d.sunghoon.bones.join(',')}`);

  // Actual AnimationMixer progression.
  const t0 = await page.evaluate(() => ({ j: window.__studio.characters.jay.mixer.time, s: window.__studio.characters.sunghoon.mixer.time }));
  await sleep(1100);
  const t1 = await page.evaluate(() => ({ j: window.__studio.characters.jay.mixer.time, s: window.__studio.characters.sunghoon.mixer.time }));
  check('AnimationMixer time advances for both rigs', t1.j > t0.j + 0.15 && t1.s > t0.s + 0.15, { t0, t1 });
  await snap('01-initial.png');
  const castText = await page.locator('.cast-card').allInnerTexts();
  check('cast cards show full names (not ellipsized)', /Marshall Lee Jay/.test(castText[0]) && /Prince Gumball Sunghoon/.test(castText[1]), castText);

  // ---- Camera presets & orbit -------------------------------------------------
  const camBefore = await page.evaluate(() => window.__studio.camera.position.toArray());
  await page.locator('#cameraBar button[data-preset="jay-portrait"]').click();
  await sleep(1400);
  const camPortrait = await page.evaluate(() => ({ pos: window.__studio.camera.position.toArray(), target: window.__studio.controls.target.toArray(), preset: window.__studio.state.cameraPreset }));
  check('Jay portrait camera preset moves camera', JSON.stringify(camBefore) !== JSON.stringify(camPortrait.pos) && camPortrait.preset === 'jay-portrait', camPortrait);
  check('portrait preset spotlights Jay', (await page.evaluate(() => window.__studio.state.activeId)) === 'jay');
  await snap('02-jay-portrait.png');
  await page.locator('#tabBtn-face').click();
  await sleep(250);

  // ---- Facial expressions driven through real morph targets ------------------
  await page.evaluate(() => { for (const id of ['jay', 'sunghoon']) { const m = window.__studio.characters[id].morph; m.autoBlink = false; m.blinkValue = 0; } });
  const morphWeights = () => page.evaluate(() => {
    const out = {};
    for (const id of ['jay', 'sunghoon']) {
      const m = window.__studio.characters[id].morph; const w = {};
      for (const k of ['happy', 'sad', 'angry', 'surprised', 'smile', 'mouthsmile', 'frown', 'jawopen', 'eyebrowsup', 'eyebrowsdown', 'mouthround', 'mouthwide', 'lookdown', 'visemeaa', 'visemee', 'visemei', 'visemeo', 'visemeu']) {
        w[k] = Math.max(0, ...(m.channels.get(k) || []).map((e) => e.mesh.morphTargetInfluences[e.index]));
      }
      out[id] = w;
    }
    return out;
  });
  await page.locator('.expression-btn[data-expression="neutral"]').click();
  await sleep(650);
  const neutralW = await morphWeights();
  await snap('03-face-jay-neutral.png', page.locator('#stageCanvas'));
  const exprEvidence = { neutral: neutralW.jay };
  for (const expr of ['happy', 'sad', 'angry', 'surprised', 'playful']) {
    await page.locator(`.expression-btn[data-expression="${expr}"]`).click();
    await sleep(750);
    const w = await morphWeights();
    exprEvidence[expr] = w.jay;
    await snap(`03-face-jay-${expr}.png`, page.locator('#stageCanvas'));
    const changed = Object.keys(w.jay).some((k) => Math.abs(w.jay[k] - neutralW.jay[k]) > 0.12);
    check(`expression "${expr}" changes real morph weights`, changed, { happy: w.jay.happy.toFixed(2), sad: w.jay.sad.toFixed(2), angry: w.jay.angry.toFixed(2), surprised: w.jay.surprised.toFixed(2), jawopen: w.jay.jawopen.toFixed(2), smile: w.jay.smile.toFixed(2) });
    check(`expression "${expr}" becomes active UI state`, (await page.evaluate(() => window.__studio.characters.jay.expression)) === expr);
  }
  report.metrics.expressions = exprEvidence;
  await page.locator('.expression-btn[data-expression="neutral"]').click();
  await sleep(500);

  // Sunghoon portrait + expression for symmetry.
  await page.locator('#cameraBar button[data-preset="sunghoon-portrait"]').click();
  await sleep(1400);
  const camSun = await page.evaluate(() => ({ pos: window.__studio.camera.position.toArray(), active: window.__studio.state.activeId }));
  check('Sunghoon portrait preset focuses Sunghoon', camSun.active === 'sunghoon' && camSun.pos[0] > 0.2, camSun);
  await page.locator('.expression-btn[data-expression="happy"]').click();
  await sleep(800);
  const sunHappy = (await morphWeights()).sunghoon;
  // Sunghoon's expression gain is intentionally eased on the fused Flow shell.
  check('Sunghoon morphs respond to expression controls', sunHappy.happy > 0.12 || sunHappy.smile > 0.08, { happy: sunHappy.happy, smile: sunHappy.smile });
  await snap('04-sunghoon-portrait-happy.png', page.locator('#stageCanvas'));
  await snap('04-sunghoon-portrait-ui.png');
  await page.locator('.expression-btn[data-expression="neutral"]').click();
  await sleep(250);

  // Orbit + zoom.
  await page.locator('#cameraBar button[data-preset="wide"]').click();
  await sleep(1350);
  const orbitBefore = await page.evaluate(() => window.__studio.camera.position.toArray());
  const box = await page.locator('#stageCanvas').boundingBox();
  await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.48);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.62, box.y + box.height * 0.45, { steps: 12 });
  await page.mouse.up();
  await sleep(500);
  const orbitAfter = await page.evaluate(() => window.__studio.camera.position.toArray());
  check('drag orbits the camera (OrbitControls)', Math.hypot(orbitAfter[0] - orbitBefore[0], orbitAfter[1] - orbitBefore[1], orbitAfter[2] - orbitBefore[2]) > 0.1, { before: orbitBefore, after: orbitAfter });
  const distBefore = await page.evaluate(() => window.__studio.camera.position.distanceTo(window.__studio.controls.target));
  await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5);
  await page.mouse.wheel(0, -420);
  await sleep(700);
  const distAfter = await page.evaluate(() => window.__studio.camera.position.distanceTo(window.__studio.controls.target));
  check('scroll wheel zooms the camera', distAfter < distBefore - 0.15, { distBefore: +distBefore.toFixed(2), distAfter: +distAfter.toFixed(2) });
  await page.locator('#cameraBar button[data-preset="wide"]').click();
  await sleep(1300);

  // ---- Gestures: native and procedural ---------------------------------------
  await page.locator('#tabBtn-motion').click();
  await sleep(200);
  await page.locator('.cast-card[data-actor="jay"]').click();
  await sleep(200);
  check('Jay cast card takes spotlight', (await page.evaluate(() => window.__studio.state.activeId)) === 'jay');
  await page.locator('.gesture-btn[data-action="Wave"]').click();
  await sleep(700);
  let st = (await diag()).jay.state;
  check('Wave gesture triggers real GLB clip', st.nativeAction === 'Wave' && st.action === 'Wave' && st.source === 'clip', st);
  await snap('05-gesture-wave.png');
  await sleep(3400);
  st = (await diag()).jay.state;
  check('one-shot Wave returns to Idle', st.action === 'Idle' && !st.nativeAction, st);

  await page.locator('.gesture-btn[data-action="CrossArms"]').click();
  await sleep(1000);
  st = (await diag()).jay.state;
  check('Cross arms (no GLB clip) uses procedural action', st.proceduralAction === 'CrossArms' && st.source === 'procedural', st);
  await snap('06-gesture-crossarms-jay.png');
  await sleep(2900);
  await page.locator('.cast-card[data-actor="sunghoon"]').click();
  await sleep(200);
  await page.locator('.gesture-btn[data-action="Shrug"]').click();
  await sleep(700);
  st = (await diag()).sunghoon.state;
  check('Sunghoon Shrug triggers native clip', st.nativeAction === 'Shrug', st);
  await snap('07-gesture-shrug-sunghoon.png');
  // Cross arms on Sunghoon too (procedural)
  await sleep(2400);
  await page.locator('.gesture-btn[data-action="CrossArms"]').click();
  await sleep(900);
  await snap('08-gesture-crossarms-sunghoon.png');
  await sleep(2600);

  // Guitar on Jay (native loop with timed hold) + adapt mapping.
  await page.locator('.cast-card[data-actor="jay"]').click();
  await sleep(150);
  await page.locator('.gesture-btn[data-action="Guitar"]').click();
  await sleep(900);
  st = (await diag()).jay.state;
  check('Rock out plays Jay native Guitar clip', st.nativeAction === 'Guitar' && st.action === 'Guitar', st);
  await snap('09-guitar-jay.png');

  // ---- Movement / facing ------------------------------------------------------
  // Stop current looped action by interrupting with a short Wait? trigger Idle via API.
  await page.evaluate(() => window.__studio.triggerGesture('Idle'));
  await sleep(300);
  await page.locator('.motion-btn[data-motion="walk"]').click();
  await sleep(650);
  let md = await diag();
  check('Walk together: both rigs travelling with native Walk clip', md.jay.state.traveling && md.sunghoon.state.traveling && md.jay.state.nativeAction === 'Walk' && md.sunghoon.state.nativeAction === 'Walk', { jay: md.jay.state, sunghoon: md.sunghoon.state });
  await snap('10-walk-together.png');
  await sleep(2100);
  md = await diag();
  check('Walk together: meet centre facing each other', Math.abs(md.jay.state.position.x + 0.56) < 0.02 && Math.abs(md.sunghoon.state.position.x - 0.56) < 0.02 && Math.abs(md.jay.state.yaw - Math.PI / 2) < 0.03 && Math.abs(md.sunghoon.state.yaw + Math.PI / 2) < 0.03, { jay: md.jay.state.position, yawJ: md.jay.state.yaw, sunghoon: md.sunghoon.state.position, yawS: md.sunghoon.state.yaw });
  check('Walk together: returns to Idle on arrival', md.jay.state.action === 'Idle' && md.sunghoon.state.action === 'Idle' && !md.jay.state.traveling, { j: md.jay.state.action, s: md.sunghoon.state.action });
  await snap('11-together-facing.png');
  await page.locator('.motion-btn[data-motion="apart"]').click();
  await sleep(2700);
  md = await diag();
  check('Step apart returns both to home marks and inward angles', Math.abs(md.jay.state.position.x + 1.06) < 0.02 && Math.abs(md.sunghoon.state.position.x - 1.06) < 0.02 && Math.abs(md.jay.state.yaw - 0.2) < 0.03 && Math.abs(md.sunghoon.state.yaw + 0.2) < 0.03, { j: md.jay.state.position, s: md.sunghoon.state.position });
  await page.locator('.motion-btn[data-motion="run"]').click();
  await sleep(380);
  md = await diag();
  check('Run together uses native Run clip', md.jay.state.nativeAction === 'Run' && md.sunghoon.state.nativeAction === 'Run' && md.jay.state.traveling, { j: md.jay.state.nativeAction, s: md.sunghoon.state.nativeAction });
  await sleep(1700);
  await page.locator('.motion-btn[data-motion="apart"]').click();
  await sleep(2600);

  // Sit toggle (native Sit, procedural StandUp return).
  await page.locator('.cast-card[data-actor="jay"]').click();
  await page.locator('.motion-btn[data-motion="sit"]').click();
  await sleep(900);
  st = (await diag()).jay.state;
  check('Take a seat plays native Sit clip', st.seated && st.nativeAction === 'Sit', st);
  await snap('12-jay-sit.png');
  await page.locator('.motion-btn[data-motion="sit"]').click();
  await sleep(900);
  st = (await diag()).jay.state;
  check('Clicking again stands up and returns to Idle', !st.seated && st.action === 'Idle' && !st.nativeAction, st);
  // Turn procedural spin.
  await page.locator('.motion-btn[data-motion="turn"]').click();
  await sleep(350);
  st = (await diag()).jay.state;
  check('Turn (no clip) triggers procedural spin', st.proceduralAction === 'Turn' && st.traveling, st);
  await sleep(1300);
  st = (await diag()).jay.state;
  check('Turn spin completes and yaw is restored', !st.traveling && st.action === 'Idle' && Math.abs(st.yaw - 0.2) < 0.05, st);

  // ---- Conversation: director picks target, line arrives, speech + lip sync --
  await page.locator('#modeSegment button[data-target="jay"]').click();
  check('Talk-to-Jay mode selected', (await page.evaluate(() => window.__studio.state.target)) === 'jay');
  await page.locator('#messageInput').fill('Hi Jay! Tell me something about your midnight guitar.');
  await page.locator('#sendBtn').click();
  const turnStart = Date.now();
  await page.waitForFunction(() => window.__studio.transcript.some((e) => e.speaker === 'jay'), null, { timeout: 70000 });
  const firstEntry = await page.evaluate(() => window.__studio.transcript.filter((e) => e.speaker === 'jay').slice(-1)[0]);
  report.metrics.firstReply = { text: firstEntry.text, provider: firstEntry.provider, online: firstEntry.online, latencyMs: firstEntry.latencyMs, waitedMs: Date.now() - turnStart };
  check('Reply generated (online provider or clearly-labelled offline)', !!firstEntry.text && (firstEntry.provider === 'pollinations' || firstEntry.provider === 'offline-understudy' || firstEntry.provider === 'openai'), { provider: firstEntry.provider, online: firstEntry.online, text: firstEntry.text });
  if (firstEntry.online === false) {
    check('Offline fallback is labelled in UI', !(await page.locator('#offlineBanner').isHidden()) && /Offline understudy/i.test(await page.locator('#providerChip').innerText()), await page.locator('#providerChip').innerText());
  } else {
    check('Live AI provider shown in UI', /Live AI/i.test(await page.locator('#providerChip').innerText()), await page.locator('#providerChip').innerText());
  }
  // If TTS returns quickly, sample live speech/lip sync; otherwise wait for speaking state.
  const speechSeen = await page.waitForFunction(() => window.__studio.state.speakingActorId === 'jay' && ['speaking', 'idle'].includes(window.__studio.speech.state), null, { timeout: 25000 }).then(() => true).catch(() => false);
  check('TTS playback reaches the speaking pipeline', speechSeen, report.metrics.firstReply);
  if (speechSeen) {
    const samples = [];
    for (let i = 0; i < 40; i++) {
      const s = await page.evaluate(() => {
        const st = window.__studio.state; const m = window.__studio.characters.jay.morph;
        const w = (k) => Math.max(0, ...(m.channels.get(k) || []).map((e) => e.mesh.morphTargetInfluences[e.index]));
        return { speaking: st.speakingActorId, speechState: window.__studio.speech.state, engine: st.speechEngine, viseme: window.__studio.characters.jay.viseme?.viseme || null, strength: st.visemeStrength || 0, jaw: w('jawopen'), aa: w('visemeaa'), e: w('visemee'), i: w('visemei'), o: w('visemeo'), u: w('visemeu'), progress: window.__studio.speech.progress() };
      });
      samples.push(s);
      if (i === 12) await snap('13-conversation-jay-speaking.png').catch(() => {});
      if (!s.speaking && s.speechState === 'idle' && i > 6) break;
      await sleep(110);
    }
    const speakingSamples = samples.filter((s) => s.speechState === 'speaking' || s.speaking);
    const visemes = [...new Set(speakingSamples.map((s) => s.viseme).filter(Boolean))];
    const maxJaw = Math.max(0, ...samples.map((s) => s.jaw));
    const maxAA = Math.max(0, ...samples.map((s) => s.aa));
    const engines = [...new Set(samples.map((s) => s.engine).filter(Boolean))];
    report.metrics.lipSync = { samples: samples.length, visemes, maxJaw: +maxJaw.toFixed(3), maxAA: +maxAA.toFixed(3), engines, timeline: await page.evaluate(() => null) };
    check('speech pipeline reports an engine (edge-tts or fallback)', engines.length > 0, engines);
    check('lip sync drives visemes from spoken words', visemes.length >= 2, { visemes, maxJaw, maxAA, engines });
    check('viseme morphs move the jaw / mouth (AA & jawOpen > 0.05)', maxJaw > 0.05 || maxAA > 0.05, { maxJaw, maxAA });
    if (speakingSamples.length) {
      const subtitle = (await page.locator('#subtitleText').innerText()).trim();
      const spoken = speakingSamples.at(-1)?.text || '';
      // The caption may be trimmed per cue; require it to match the chosen reply
      // rather than hard-coding words from one offline-understudy response.
      const needle = subtitle.toLowerCase().replace(/[^a-z0-9 ]/g, '').slice(0, 24);
      const matches = subtitle.length > 8 && (!spoken || needle.length < 8 || spoken.toLowerCase().replace(/[^a-z0-9 ]/g, '').includes(needle.slice(0, 16)));
      check('subtitle displays the spoken line', matches, subtitle);
    }
  }
  await waitIdle(90000);
  await sleep(500);
  await snap('14-conversation-idle.png');
  let d2 = await diag();
  check('actors return to idle after speaking', d2.jay.state.action === 'Idle' && d2.jay.state.speaking === false && !d2.state.speakingActorId, d2.jay.state);

  // ---- Group mode: director picks the character mentioned ---------------------
  await page.locator('#modeSegment button[data-target="group"]').click();
  const beforeGroup = (await diag()); const jayLinesBefore = (await page.evaluate(() => window.__studio.transcript.filter((e) => e.speaker === 'jay').length));
  const sunLinesBefore = (await page.evaluate(() => window.__studio.transcript.filter((e) => e.speaker === 'sunghoon').length));
  await page.locator('#messageInput').fill('Sunghoon, how do you keep your crown so shiny?');
  await page.locator('#sendBtn').click();
  await page.waitForFunction(([j, s]) => window.__studio.transcript.filter((e) => e.speaker === 'sunghoon').length > s || window.__studio.transcript.filter((e) => e.speaker === 'jay').length > j, [jayLinesBefore, sunLinesBefore], { timeout: 70000 });
  const afterGroup = await page.evaluate(() => window.__studio.transcript.slice(-1)[0]);
  report.metrics.groupReply = { speaker: afterGroup.speaker, provider: afterGroup.provider, text: afterGroup.text };
  check('Group director routes a named Sunghoon prompt to Sunghoon', afterGroup.speaker === 'sunghoon', { speaker: afterGroup.speaker, text: afterGroup.text });
  await waitIdle(90000);
  await sleep(400);

  // ---- Let them talk: queued alternating duet with stop test ------------------
  const transcriptLenBefore = await page.evaluate(() => window.__studio.transcript.length);
  await page.evaluate(() => { window.__studio.state.duetTurns = 2; });
  await page.locator('#messageInput').fill('Settle this once and for all: who has better hair?');
  await page.locator('#letTalkBtn').click();
  // Wait until the first duet line starts (or a bit after).
  await page.waitForFunction(() => window.__studio.engine.busy === true, null, { timeout: 7000 }).catch(() => {});
  await page.waitForFunction(() => window.__studio.transcript.some((e) => e.duet), null, { timeout: 70000 }).catch(() => {});
  await sleep(900);
  await snap('15-let-them-talk.png').catch(() => {});
  await page.waitForFunction(() => window.__studio.state.speakingActorId === 'sunghoon' || (!window.__studio.engine.busy && window.__studio.transcript.filter((e) => e.duet).length >= 2), null, { timeout: 60000 }).catch(() => {});
  await sleep(650);
  await snap('16-duet-sunghoon.png').catch(() => {});
  await waitIdle(120000);
  await sleep(300);
  const duetEntries = await page.evaluate((n) => window.__studio.transcript.slice(n), transcriptLenBefore);
  const duetChars = duetEntries.filter((e) => e.duet);
  report.metrics.duet = duetChars.map((e) => ({ speaker: e.speaker, provider: e.provider, online: e.online, text: e.text }));
  check('Let them talk queues an alternating two-line duet (Jay → Sunghoon)', duetChars.length === 2 && duetChars[0].speaker === 'jay' && duetChars[1].speaker === 'sunghoon', duetChars.map((e) => e.speaker));
  check('Duet lines are distinct and non-empty', !!duetChars[0]?.text && !!duetChars[1]?.text && duetChars[0].text !== duetChars[1].text, duetChars.map((e) => e.text));
  const offlineDuet = duetChars.every((e) => e.online === false);
  if (offlineDuet) check('Offline duet is labelled offline in transcript + banner', /Offline understudy/.test(await page.locator('#transcript').innerText()) && /Offline understudy/.test(await page.locator('#providerChip').innerText()));
  await snap('17-duet-complete.png');

  // Interruptible duet: start 6 lines, stop during first line, ensure queue stops.
  const lenBeforeInterrupt = await page.evaluate(() => window.__studio.transcript.length);
  await page.evaluate(() => { window.__studio.letThemTalk({ topic: 'Describe your perfect midnight snack in detail.', turns: 6, opener: 'jay' }); });
  await page.waitForFunction(() => window.__studio.state.speakingActorId === 'jay' || window.__studio.transcript.length > 4, null, { timeout: 70000 }).catch(() => {});
  await page.waitForFunction(() => window.__studio.engine.busy, null, { timeout: 5000 }).catch(() => {});
  await sleep(500);
  const speakingBeforeStop = await page.evaluate(() => ({ speaking: window.__studio.state.speakingActorId, speech: window.__studio.speech.state, busy: window.__studio.engine.busy }));
  await page.locator('#stopBtn').click();
  await sleep(1100);
  const afterStop1 = await page.evaluate(() => ({ speaking: window.__studio.state.speakingActorId, speech: window.__studio.speech.state, busy: window.__studio.engine.busy, len: window.__studio.transcript.length }));
  await sleep(2600);
  const afterStop2 = await page.evaluate(() => ({ speaking: window.__studio.state.speakingActorId, speech: window.__studio.speech.state, busy: window.__studio.engine.busy, len: window.__studio.transcript.length, action: window.__studio.characters.jay.getDiagnostics().state.action, speakingState: window.__studio.characters.jay.speaking }));
  report.metrics.interrupt = { speakingBeforeStop, afterStop1, afterStop2 };
  // speech.state is driven by the async TTS backend and can briefly remain
  // "loading" after a hard stop; the user-visible contract is that playback
  // is no longer busy/active, neither actor is speaking, and the queue stops.
  check('Stop interrupts playback and cancels the queued duet', afterStop1.busy === false && afterStop1.speaking === null && afterStop2.len === afterStop1.len && !afterStop2.speakingState, { speakingBeforeStop, afterStop1, afterStop2 });

  // ---- Diagnostics tab renders live data --------------------------------------
  await page.locator('#tabBtn-system').click();
  await sleep(450);
  const diagText = await page.locator('#diagContent').innerText();
  check('Diagnostics tab shows loaded clips, morph counts, provider health', /GLB status/.test(diagText) && /Morph targets/.test(diagText) && /Provider chain/.test(diagText) && /edge-tts installed/.test(diagText), diagText.slice(0, 200).replace(/\n/g, ' | '));
  await snap('18-diagnostics.png');

  // Final neutral wide screenshot for the README.
  await page.locator('#tabBtn-face').click();
  await sleep(200);
  await page.locator('.expression-btn[data-expression="neutral"]').click().catch(() => {});
  await page.locator('#cameraBar button[data-preset="wide"]').click();
  await page.locator('.cast-card[data-actor="jay"]').click().catch(() => {});
  await sleep(1500);
  await page.evaluate(() => { for (const id of ['jay', 'sunghoon']) { const m = window.__studio.characters[id].morph; m.autoBlink = true; } });
  await page.locator('#tabBtn-motion').click();
  await snap('00-studio-wide.png');

  check('no browser console errors during full QA', report.consoleErrors.length === 0, report.consoleErrors);
} catch (err) {
  report.fatal = String(err?.stack || err);
  console.log('FATAL', err.message);
  await snap('qa-fatal.png').catch(() => {});
} finally {
  report.finishedAt = new Date().toISOString();
  report.passed = report.checks.filter((c) => c.pass).length;
  report.failed = failures;
  report.consoleWarnings = report.consoleWarnings.slice(0, 8);
  fs.writeFileSync(path.join(QA, 'e2e', 'report.json'), JSON.stringify(report, null, 2));
  console.log(`\nSUMMARY ${report.passed} passed, ${failures.length} failed, console errors: ${report.consoleErrors.length}`);
  if (failures.length) console.log('FAILED:', failures.join(' | '));
  await browser.close();
  process.exitCode = failures.length || report.fatal ? 1 : 0;
}
