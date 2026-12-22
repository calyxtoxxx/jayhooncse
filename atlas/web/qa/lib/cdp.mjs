// Tiny dependency-free QA harness: static HTTP server + headless Edge over CDP.
// No Playwright / Puppeteer install is required. Node 22+ (global fetch/WebSocket).
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';

const EDGE = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream', '.txt': 'text/plain; charset=utf-8',
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function startStaticServer(rootDir, port = 0) {
  const root = path.resolve(rootDir);
  const server = http.createServer((req, res) => {
    try {
      const u = new URL(req.url, 'http://127.0.0.1');
      let rel = decodeURIComponent(u.pathname);
      if (rel === '/' || rel === '') rel = '/index.html';
      const file = path.resolve(root, '.' + rel);
      if (!file.startsWith(root + path.sep) && file !== root) { res.writeHead(403); res.end('forbidden'); return; }
      if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(file).pipe(res);
    } catch (e) { res.writeHead(500); res.end(String(e)); }
  });
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, '127.0.0.1', () => {
      const p = server.address().port;
      resolve({ root, port: p, url: `http://127.0.0.1:${p}`, close: () => new Promise((r) => server.close(r)) });
    });
  });
}

export async function launchBrowser({ url, width = 1600, height = 900, query = '?chars=1', waitMs = 5000 } = {}) {
  const port = 9500 + Math.floor(Math.random() * 350);
  const profile = path.join(os.tmpdir(), `atlas-qa-edge-${Date.now()}-${port}`);
  const child = spawn(EDGE, [
    '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
    '--no-first-run', '--disable-extensions', '--disable-background-networking',
    `--window-size=${width},${height}`, '--hide-scrollbars', '--force-device-scale-factor=1',
    '--use-angle=d3d11', '--enable-webgl', '--ignore-gpu-blocklist', 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'ignore'] });
  let ws, nextId = 1;
  const pending = new Map();
  const errors = [], consoleErrors = [], consoleLogs = [];
  let pageTarget = null;
  for (let i = 0; i < 120 && !pageTarget; i++) {
    try { pageTarget = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page'); } catch {}
    if (!pageTarget) await sleep(250);
  }
  if (!pageTarget) { try { child.kill(); } catch {} throw new Error('Edge did not expose a page target'); }
  ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = () => reject(new Error('CDP websocket failed')); });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const { resolve, reject } = pending.get(m.id); pending.delete(m.id);
      m.error ? reject(new Error(JSON.stringify(m.error))) : resolve(m.result);
      return;
    }
    if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      errors.push((d.exception?.description || d.text) + ' @ ' + (d.stackTrace?.callFrames || []).slice(0, 4).map((f) => `${f.functionName || '<anon>'}:${f.lineNumber + 1}`).join(' <- '));
    } else if (m.method === 'Runtime.consoleAPICalled') {
      const text = m.params.args.map((a) => a.value ?? a.description ?? a.type).join(' ');
      if (m.params.type === 'error') consoleErrors.push(text); else consoleLogs.push(`${m.params.type}: ${text}`);
    } else if (m.method === 'Log.entryAdded') {
      const e = m.params.entry;
      if (e.level === 'error') consoleErrors.push(`${e.text} ${e.url || ''}`);
    }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = nextId++; pending.set(id, { resolve, reject }); ws.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result?.value;
  };
  const waitFor = async (expression, timeoutMs = 60000) => {
    const start = Date.now();
    while (Date.now() - start < timeoutMs) {
      try { if (await evaluate(expression)) return true; } catch {}
      await sleep(250);
    }
    throw new Error(`Timed out waiting for: ${expression}`);
  };
  const screenshot = async (file, options = {}) => {
    const jpeg = path.extname(file).toLowerCase() === '.jpg' || path.extname(file).toLowerCase() === '.jpeg';
    const s = await send('Page.captureScreenshot', { format: jpeg ? 'jpeg' : 'png', ...(jpeg ? { quality: 88 } : {}), fromSurface: true, ...options });
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, Buffer.from(s.data, 'base64'));
  };
  await send('Runtime.enable'); await send('Page.enable'); await send('Log.enable');
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: url + query });
  await waitFor('!!window.__atlasDebug && document.getElementById("loading")?.classList.contains("gone")', 60000);
  await sleep(waitMs);
  const close = async () => {
    try { ws?.close(); } catch {}
    try { child.kill(); } catch {}
    await sleep(400);
    try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
  };
  return { send, evaluate, waitFor, screenshot, close, errors, consoleErrors, consoleLogs };
}

export { sleep };
