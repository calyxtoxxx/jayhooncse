// Speech I/O: edge-tts audio playback with AudioContext-scheduled word-boundary
// lip sync, speechSynthesis + estimated-timing fallback, and Web Speech API STT.
import { buildSpeechTimeline, visemeAt, tokenizeWords } from './visemes.js';
import { CHARACTERS } from './config.js';

function abortError() {
  const err = new Error('Speech interrupted');
  err.name = 'AbortError';
  return err;
}

function base64ToArrayBuffer(dataUrl) {
  const comma = dataUrl.indexOf(',');
  const b64 = comma >= 0 ? dataUrl.slice(comma + 1) : dataUrl;
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return bytes.buffer;
}

function linkAbort(outerSignal) {
  const controller = new AbortController();
  if (!outerSignal) return { signal: controller.signal, cleanup: () => {}, abort: () => controller.abort() };
  if (outerSignal.aborted) controller.abort();
  const onAbort = () => controller.abort();
  outerSignal.addEventListener('abort', onAbort, { once: true });
  return {
    signal: controller.signal,
    cleanup: () => outerSignal.removeEventListener('abort', onAbort),
    abort: () => controller.abort(),
  };
}

export class SpeechOutput {
  constructor({ onViseme = () => {}, onState = () => {}, onTimeline = () => {} } = {}) {
    this.onViseme = onViseme;
    this.onState = onState;
    this.onTimeline = onTimeline;
    this.ctx = null;
    this.gain = null;
    this.current = null;
    this.token = 0;
    this.state = 'idle';
    this.lastEngine = null;
    this.lastError = '';
    this.lastTimings = null;
    this.synthVoices = [];
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      const load = () => { try { this.synthVoices = window.speechSynthesis.getVoices() || []; } catch { /* noop */ } };
      load();
      try { window.speechSynthesis.addEventListener?.('voiceschanged', load); } catch { /* noop */ }
    }
  }

  /** Call from a user gesture to unlock WebAudio. Safe to call repeatedly. */
  async prime() {
    try {
      if (!this.ctx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return false;
        this.ctx = new AC({ latencyHint: 'interactive' });
        this.gain = this.ctx.createGain();
        this.gain.gain.value = 1.0;
        this.gain.connect(this.ctx.destination);
      }
      if (this.ctx.state === 'suspended') await this.ctx.resume();
      return this.ctx.state === 'running';
    } catch (err) {
      this.lastError = String(err?.message || err);
      return false;
    }
  }

  get supported() {
    return typeof window !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext);
  }

  _setState(state, detail = {}) {
    this.state = state;
    this.onState(state, detail);
  }

  _clearCurrent() {
    const cur = this.current;
    this.current = null;
    this.onViseme(null);
    if (!cur) return;
    try { cur.abort?.(); } catch { /* noop */ }
    if (cur.kind === 'audio') {
      try { cur.source.onended = null; cur.source.stop(); } catch { /* already ended */ }
      try { cur.source.disconnect(); } catch { /* noop */ }
    } else if (cur.kind === 'synth') {
      try { window.speechSynthesis?.cancel(); } catch { /* noop */ }
    }
    if (cur.timeout) clearTimeout(cur.timeout);
    if (cur.raf) cancelAnimationFrame(cur.raf);
    if (cur.resolve) { const resolve = cur.resolve; cur.resolve = null; resolve(); }
  }

  stop() {
    this.token++;
    const was = this.state;
    this._clearCurrent();
    if (was !== 'idle') this._setState('idle', { stopped: true });
    return true;
  }

  /**
   * Speak an entry ({speaker, text}). Resolves on natural end or stop().
   * Never rejects on synthesis failures; throws AbortError if the signal fires.
   */
  async speak(entry, signal) {
    this.stop();
    const token = ++this.token;
    if (signal?.aborted) throw abortError();
    const char = CHARACTERS[entry.speaker];
    const text = String(entry.text || '').trim();
    if (!char || !text) {
      this._setState('idle');
      return;
    }
    this._setState('loading', { characterId: entry.speaker, text });
    const linked = linkAbort(signal);
    let server = null;
    let fetchProblem = '';
    try {
      // Ask the backend for neural TTS + real word boundaries.
      const res = await fetch('/api/tts', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, characterId: entry.speaker }), signal: linked.signal,
      });
      const data = await res.json().catch(() => null);
      if (res.ok && data?.ok && data.audio) server = data;
      else fetchProblem = data?.error || `TTS HTTP ${res.status}`;
    } catch (err) {
      if (err?.name === 'AbortError' || token !== this.token) { linked.cleanup(); throw abortError(); }
      fetchProblem = String(err?.message || err);
    } finally {
      linked.cleanup();
    }
    if (token !== this.token) throw abortError();

    if (server) {
      const ok = await this._playServerAudio(server, text, char, entry, token, signal);
      if (ok) return;
      if (token !== this.token) throw abortError();
      fetchProblem = this.lastError || 'audio decode/playback failed';
    }
    this.lastError = fetchProblem;
    await this._playFallback(text, char, entry, token, signal, fetchProblem);
  }

  async _playServerAudio(server, text, char, entry, token, signal) {
    try {
      const ready = await this.prime();
      if (!ready || !this.ctx) { this.lastError = 'WebAudio unavailable'; return false; }
      const buffer = await this.ctx.decodeAudioData(base64ToArrayBuffer(server.audio));
      if (token !== this.token) return false;
      const actualMs = buffer.duration * 1000;
      const timeline = buildSpeechTimeline(text, server.boundaries, actualMs);
      const source = this.ctx.createBufferSource();
      source.buffer = buffer;
      source.connect(this.gain);
      const startAt = this.ctx.currentTime + 0.05;
      const cur = {
        kind: 'audio', token, source, timeline, startAt, durationMs: actualMs,
        lastIndex: -1, engine: 'edge-tts', resolve: null, timeout: null,
      };
      const done = new Promise((resolve) => { cur.resolve = resolve; });
      this.current = cur;
      source.onended = () => { if (this.current === cur) this._finish(cur, token); };
      try { source.start(startAt); } catch (err) {
        this.lastError = `Audio start failed: ${err?.message || err}`;
        this.current = null;
        try { source.disconnect(); } catch { /* noop */ }
        cur.resolve = null;
        return false;
      }
      this.lastEngine = 'edge-tts';
      this.lastTimings = { engine: 'edge-tts', voice: server.voice, durationMs: Math.round(actualMs), boundaries: server.boundaries?.length || 0, cached: !!server.cached };
      this.onTimeline(timeline, { engine: 'edge-tts', characterId: entry.speaker });
      this._setState('speaking', { engine: 'edge-tts', characterId: entry.speaker, durationMs: actualMs, fallback: false });
      // Hard safety stop in case onended never fires (tab throttling etc.).
      const timeout = setTimeout(() => { if (this.current === cur) this._finish(cur, token); }, (actualMs - (startAt - this.ctx.currentTime) * 1000) + 1600);
      cur.timeout = timeout;
      await done;
      if (signal?.aborted) throw abortError();
      return true;
    } catch (err) {
      if (token !== this.token) return false;
      this.lastError = `Audio playback failed: ${err?.name || ''} ${err?.message || err}`.trim();
      this._clearCurrent();
      return false;
    }
  }

  async _playFallback(text, char, entry, token, signal, reason) {
    if (token !== this.token) throw abortError();
    const hasSynth = typeof window !== 'undefined' && 'speechSynthesis' in window && typeof window.SpeechSynthesisUtterance !== 'undefined';
    const timeline = buildSpeechTimeline(text, null, null);
    const cur = {
      kind: hasSynth ? 'synth' : 'timer', token, timeline, engine: hasSynth ? 'speechSynthesis' : 'timer',
      perfStart: performance.now(), timelineAnchorMs: 0, anchorPerf: performance.now(),
      lastIndex: -1, resolve: null, timeout: null, durationMs: timeline.durationMs,
    };
    const done = new Promise((resolve) => { cur.resolve = resolve; });
    this.current = cur;
    this.lastEngine = cur.engine;
    this.lastTimings = { engine: cur.engine, voice: hasSynth ? 'browser-synth' : 'timer', durationMs: Math.round(timeline.durationMs), estimated: true };
    this.onTimeline(timeline, { engine: cur.engine, characterId: entry.speaker, estimated: true });
    this._setState('speaking', { engine: cur.engine, characterId: entry.speaker, durationMs: timeline.durationMs, fallback: true, reason });
    if (hasSynth) {
      try {
        window.speechSynthesis.cancel();
        const utt = new SpeechSynthesisUtterance(text);
        utt.lang = /^en-GB/i.test(char.voice.edgeVoice) ? 'en-GB' : 'en-US';
        utt.pitch = char.voice.synthPitch;
        utt.rate = char.voice.synthRate;
        const voices = this.synthVoices.length ? this.synthVoices : (window.speechSynthesis.getVoices?.() || []);
        const matches = voices.filter((v) => /^en/i.test(v.lang));
        const chosen = matches.find((v) => v.lang.replace('_', '-') === utt.lang) || matches[0];
        if (chosen) utt.voice = chosen;
        utt.onboundary = (ev) => {
          if (this.current !== cur || token !== this.token) return;
          if (!/^word$/i.test(ev.name || 'word')) return;
          const before = text.slice(0, ev.charIndex || 0);
          const wordIndex = tokenizeWords(before).length;
          const w = timeline.words[wordIndex];
          if (w) { cur.timelineAnchorMs = w.startMs; cur.anchorPerf = performance.now(); }
        };
        utt.onend = () => { if (this.current === cur) this._finish(cur, token); };
        utt.onerror = () => { if (this.current === cur) this._finish(cur, token); };
        window.speechSynthesis.speak(utt);
      } catch (err) {
        // SpeechSynthesis present but unusable: let the timer-driven visemes run.
        cur.kind = 'timer';
        cur.engine = 'timer';
        this.lastEngine = 'timer';
      }
    }
    const timeout = setTimeout(() => { if (this.current === cur) this._finish(cur, token); }, timeline.durationMs + 2400);
    cur.timeout = timeout;
    await done;
    if (signal?.aborted) throw abortError();
  }

  _finish(cur, token) {
    if (token !== this.token || this.current !== cur) return;
    this.token++;
    this._clearCurrent();
    this._setState('idle', { engine: cur.engine });
  }

  /** Drive lip sync from the animation loop (~60 Hz). */
  tick() {
    const cur = this.current;
    if (!cur) return;
    let elapsed;
    if (cur.kind === 'audio') {
      elapsed = (this.ctx.currentTime - cur.startAt) * 1000;
    } else {
      elapsed = cur.timelineAnchorMs + (performance.now() - cur.anchorPerf);
    }
    if (elapsed < 0) return;
    const active = visemeAt(cur.timeline, elapsed);
    if (active) {
      this.onViseme({ viseme: active.viseme, strength: active.strength, wordIndex: active.wordIndex, word: active.word, elapsedMs: elapsed });
    } else {
      this.onViseme(null, { elapsedMs: elapsed });
      const next = cur.timeline.segments.find((s) => s.startMs > elapsed);
      if (next) {
        // announce the upcoming word just before its mouth shape begins
        if (cur.lastAnnounced !== next.wordIndex && elapsed > next.startMs - 55) {
          cur.lastAnnounced = next.wordIndex;
          this.onViseme({ viseme: null, strength: 0, wordIndex: next.wordIndex, word: next.word, elapsedMs: elapsed });
        }
      }
    }
  }

  /** Elapsed speech time for the subtitle progress bar. */
  progress() {
    const cur = this.current;
    if (!cur) return null;
    let elapsed;
    if (cur.kind === 'audio') elapsed = (this.ctx.currentTime - cur.startAt) * 1000;
    else elapsed = cur.timelineAnchorMs + (performance.now() - cur.anchorPerf);
    const duration = cur.kind === 'audio' ? cur.durationMs : cur.timeline.durationMs;
    return { elapsedMs: elapsed, durationMs: duration, ratio: Math.max(0, Math.min(1, elapsed / Math.max(1, duration))), engine: cur.engine };
  }
}

/** Web Speech API microphone input. Text entry is always available as fallback. */
export class SpeechInput {
  constructor({ onInterim = () => {}, onFinal = () => {}, onError = () => {}, onState = () => {} } = {}) {
    this.onInterim = onInterim;
    this.onFinal = onFinal;
    this.onError = onError;
    this.onState = onState;
    this.Recognition = typeof window !== 'undefined' ? (window.SpeechRecognition || window.webkitSpeechRecognition) : null;
    this.recognition = null;
    this.listening = false;
    this.finalText = '';
    this.interimText = '';
  }

  get supported() { return !!this.Recognition; }

  start() {
    if (this.listening) return;
    if (!this.Recognition) {
      this.onError('This browser has no speech recognition. Type your line instead — the mic is optional.');
      return;
    }
    try {
      const rec = new this.Recognition();
      rec.lang = 'en-US';
      rec.interimResults = true;
      rec.continuous = false;
      rec.maxAlternatives = 1;
      this.recognition = rec;
      this.finalText = '';
      this.interimText = '';
      rec.onstart = () => { this.listening = true; this.onState('listening'); };
      rec.onresult = (event) => {
        let interim = '';
        let final = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i];
          const transcript = result[0]?.transcript || '';
          if (result.isFinal) final += transcript; else interim += transcript;
        }
        if (final.trim()) {
          this.finalText += final.trim();
          this.onInterim(this.finalText);
        } else if (interim.trim()) {
          this.interimText = interim.trim();
          this.onInterim(`${this.finalText} ${this.interimText}`.trim());
        }
      };
      rec.onerror = (event) => {
        const code = event.error || 'unknown';
        const msg = code === 'not-allowed' || code === 'service-not-allowed'
          ? 'Microphone permission was denied. Type your line instead.'
          : code === 'no-speech' ? "I didn't catch that — try again or type it."
          : code === 'audio-capture' ? 'No microphone was found. Text entry still works.'
          : code === 'network' ? 'Speech recognition needs a network connection here. Type instead.'
          : `Speech recognition error: ${code}. Type instead.`;
        this.onError(msg);
      };
      rec.onend = () => {
        this.listening = false;
        const text = this.finalText.trim();
        this.onState('idle');
        if (text) this.onFinal(text);
        this.recognition = null;
      };
      rec.start();
    } catch (err) {
      this.listening = false;
      this.onError(`Could not start the microphone: ${err?.message || err}`);
    }
  }

  stop() {
    if (this.recognition) { try { this.recognition.stop(); } catch { /* noop */ } }
    this.listening = false;
    this.onState('idle');
  }

  toggle() { if (this.listening) this.stop(); else this.start(); }
}
