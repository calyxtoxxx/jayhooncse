// Conversation logic: per-character memory, three-party routing, queued duet
// playback and interruptible generation. Fetch + playback are injected so this
// module can be tested headlessly with Node.
import { CHARACTERS, CHARACTER_ORDER } from './config.js';

const CHAR_IDS = ['jay', 'sunghoon'];

export function createSessionId() {
  const rand = Math.random().toString(36).slice(2, 8);
  return `duet-${Date.now().toString(36)}-${rand}`;
}

/** Deterministic, transparent routing for the three-party show. */
export function planResponders({ text = '', target = 'group', activeCharacter = 'jay', lastSpeaker = null } = {}) {
  const clean = String(text).toLowerCase();
  if (target === 'jay' || target === 'sunghoon') return [target];
  const talksToJay = /\b(jay|marshall|vamp(?:ire)?|rocker|guitar(?:ist)?|frontman)\b/.test(clean);
  const talksToSunghoon = /\b(sunghoon|gumball|prince|your (?:highness|majesty|royal)|crown(?:ed)?|pastel)\b/.test(clean);
  if (talksToJay && !talksToSunghoon) return ['jay'];
  if (talksToSunghoon && !talksToJay) return ['sunghoon'];
  // Both or neither: hand the mic to whoever did not speak last, else to the
  // "spotlight" character chosen in the UI.
  if (lastSpeaker === 'jay') return ['sunghoon'];
  if (lastSpeaker === 'sunghoon') return ['jay'];
  return [activeCharacter === 'sunghoon' ? 'sunghoon' : 'jay'];
}

/** Build the per-character message history sent to the language model. */
export function buildCharacterMessages(transcript, characterId, { limit = 18 } = {}) {
  const self = CHARACTERS[characterId];
  if (!self) throw new Error(`Unknown character ${characterId}`);
  const other = characterId === 'jay' ? CHARACTERS.sunghoon : CHARACTERS.jay;
  const out = [];
  for (const entry of transcript) {
    if (entry.speaker === 'system') continue;
    if (entry.speaker === characterId) {
      out.push({ role: 'assistant', content: entry.text });
    } else if (entry.speaker === 'user') {
      out.push({ role: 'user', content: entry.text });
    } else if (entry.speaker === other.id) {
      out.push({ role: 'user', content: `${other.shortName} says: "${entry.text}"` });
    }
  }
  // Trim oldest, but start on a user line and avoid orphaned assistant turns.
  let trimmed = out.slice(-limit);
  while (trimmed.length && trimmed[0].role === 'assistant') trimmed = trimmed.slice(1);
  // Merge consecutive same-role messages (some providers dislike alternation gaps).
  const merged = [];
  for (const m of trimmed) {
    const last = merged[merged.length - 1];
    if (last && last.role === m.role) last.content += `\n${m.content}`;
    else merged.push({ ...m });
  }
  return merged;
}

/** Most recent line from the other character, for scene context. */
export function partnerContextFor(transcript, characterId) {
  for (let i = transcript.length - 1; i >= 0; i--) {
    const e = transcript[i];
    if (e.speaker === 'user') return `The host just said: "${e.text}"`;
    if (CHAR_IDS.includes(e.speaker) && e.speaker !== characterId) {
      return `${CHARACTERS[e.speaker].name} just said: "${e.text}"`;
    }
    if (e.speaker === characterId) return '';
  }
  return '';
}

/** Tiny fetch wrapper shared by chat and duet endpoints. */
export function createApiClient({ baseUrl = '', fetchImpl = globalThis.fetch?.bind(globalThis) } = {}) {
  if (!fetchImpl) throw new Error('No fetch implementation available');
  const post = async (path, body, signal) => {
    const res = await fetchImpl(`${baseUrl}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal,
    });
    let data = null;
    try { data = await res.json(); } catch { /* non-JSON */ }
    if (!res.ok || !data || data.ok === false) {
      const err = new Error(data?.error || `Request failed (${res.status})`);
      err.status = res.status; err.data = data;
      throw err;
    }
    return data;
  };
  return {
    chat: (payload, signal) => post('/api/chat', payload, signal),
    duet: (payload, signal) => post('/api/duet', payload, signal),
  };
}

/**
 * Drives a whole scene turn-by-turn. `speakFn(entry, signal)` must resolve when
 * the line has finished playing (or when stop() resolves it) and may return
 * quickly if audio is unavailable.
 */
export class DialogueEngine {
  constructor({ api, speakFn, onTranscript = () => {}, onStatus = () => {}, onTurnStart = () => {}, onTurnEnd = () => {}, onStop = () => {}, fetchImpl } = {}) {
    this.api = api || createApiClient({ fetchImpl });
    this.speakFn = speakFn || (async () => {});
    this.onTranscript = onTranscript;
    this.onStatus = onStatus;
    this.onTurnStart = onTurnStart;
    this.onTurnEnd = onTurnEnd;
    this.onStop = onStop;
    this.sessionId = createSessionId();
    this.transcript = [];
    this.lastSpeaker = null;
    this.generating = false;
    this.generation = 0;
    this.abortController = null;
    this.target = 'group';       // 'jay' | 'sunghoon' | 'group'
    this.activeCharacter = 'jay';
  }

  setTarget(target) {
    if (target === 'group' || CHAR_IDS.includes(target)) this.target = target;
  }

  setActiveCharacter(id) {
    if (CHAR_IDS.includes(id)) this.activeCharacter = id;
  }

  get busy() { return this.generating; }

  stop() {
    if (!this.generating && !this.abortController) return false;
    this.generation++;
    try { this.abortController?.abort(); } catch { /* noop */ }
    this.abortController = null;
    this.generating = false;
    this.onStop();
    this.onStatus({ phase: 'idle', detail: 'Stopped' });
    return true;
  }

  _newRun() {
    this.generation++;
    const runId = this.generation;
    try { this.abortController?.abort(); } catch { /* noop */ }
    const controller = new AbortController();
    this.abortController = controller;
    this.generating = true;
    return { runId, signal: controller.signal };
  }

  _stale(runId) { return runId !== this.generation; }

  _record(entry) {
    this.transcript.push(entry);
    if (entry.speaker === 'user') this.lastSpeaker = 'user';
    else if (CHAR_IDS.includes(entry.speaker)) this.lastSpeaker = entry.speaker;
    this.onTranscript(entry, this.transcript);
    return entry;
  }

  _finishRun(runId) {
    if (!this._stale(runId)) {
      this.generating = false;
      this.abortController = null;
      this.onStatus({ phase: 'idle', detail: '' });
    }
  }

  async _playTurn(entry, runId, signal) {
    if (this._stale(runId)) return false;
    this.onTurnStart(entry);
    this.onStatus({ phase: 'speaking', detail: `${CHARACTERS[entry.speaker].shortName} is speaking`, speaker: entry.speaker });
    try {
      await this.speakFn(entry, signal);
    } catch (err) {
      if (err?.name !== 'AbortError' && !this._stale(runId)) {
        // Speech failure must never wedge the queue; continue to idle.
        console.warn('[duet] speech failed', err);
      }
    }
    if (this._stale(runId)) return false;
    this.onTurnEnd(entry);
    return true;
  }

  async sendUserMessage(rawText) {
    const text = String(rawText ?? '').trim().slice(0, 1000);
    if (!text) return { ok: false, reason: 'empty' };
    const { runId, signal } = this._newRun();
    this.onStop(); // cancel any prior audio immediately (interruptible)
    this._record({ id: `u-${Date.now()}`, speaker: 'user', text, ts: Date.now() });
    const responders = planResponders({ text, target: this.target, activeCharacter: this.activeCharacter, lastSpeaker: this.lastSpeaker });
    this.onStatus({ phase: 'thinking', detail: `Directing to ${CHARACTERS[responders[0]].shortName}…` });
    try {
      for (const characterId of responders) {
        if (this._stale(runId)) return { ok: false, aborted: true };
        const messages = buildCharacterMessages(this.transcript, characterId);
        const partnerContext = partnerContextFor(this.transcript, characterId);
        this.onStatus({ phase: 'thinking', detail: `${CHARACTERS[characterId].shortName} is thinking…` });
        const res = await this.api.chat({
          characterId,
          messages,
          sessionId: this.sessionId,
          mode: this.target === 'group' ? 'group' : 'solo',
          partnerContext,
        }, signal);
        if (this._stale(runId)) return { ok: false, aborted: true };
        const entry = this._record({
          id: `a-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
          speaker: characterId,
          text: res.reply,
          mood: res.cues?.mood || 'neutral',
          gesture: res.cues?.gesture || 'none',
          provider: res.provider || 'unknown',
          online: res.online !== false,
          fallback: !!res.fallback,
          notice: res.notice || '',
          latencyMs: res.latencyMs || 0,
          ts: Date.now(),
        });
        const completed = await this._playTurn(entry, runId, signal);
        if (!completed) return { ok: false, aborted: true };
      }
      this._finishRun(runId);
      return { ok: true };
    } catch (err) {
      if (this._stale(runId) || err?.name === 'AbortError') return { ok: false, aborted: true };
      this._finishRun(runId);
      this.onStatus({ phase: 'error', detail: err.message || 'Conversation failed' });
      return { ok: false, error: err.message || 'Conversation failed' };
    }
  }

  /** One provider call returns a queued, alternating mini-scene. */
  async letThemTalk({ topic = '', turns = 4, opener = null } = {}) {
    const count = Math.max(2, Math.min(6, Number(turns) || 4));
    const { runId, signal } = this._newRun();
    this.onStop();
    if (topic) {
      this._record({ id: `u-${Date.now()}`, speaker: 'user', text: topic, ts: Date.now() });
    }
    this.onStatus({ phase: 'thinking', detail: 'The director is setting the scene…' });
    try {
      const partnerContext = partnerContextFor(this.transcript, opener || this.activeCharacter);
      const res = await this.api.duet({
        sessionId: this.sessionId,
        turns: count,
        topic,
        opener: opener || null,
        partnerContext,
        history: this.transcript.slice(-6).map((e) => ({ speaker: e.speaker, text: e.text })),
      }, signal);
      if (this._stale(runId)) return { ok: false, aborted: true };
      const lines = Array.isArray(res.lines) ? res.lines : [];
      for (const line of lines) {
        if (!CHAR_IDS.includes(line.characterId)) continue;
        if (this._stale(runId)) return { ok: false, aborted: true };
        const entry = this._record({
          id: `d-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
          speaker: line.characterId,
          text: line.reply,
          mood: line.cues?.mood || 'neutral',
          gesture: line.cues?.gesture || 'none',
          provider: res.provider || line.provider || 'unknown',
          online: res.online !== false,
          fallback: !!res.fallback,
          notice: res.notice || '',
          latencyMs: res.latencyMs || 0,
          duet: true,
          ts: Date.now(),
        });
        const completed = await this._playTurn(entry, runId, signal);
        if (!completed) return { ok: false, aborted: true };
      }
      this._finishRun(runId);
      return { ok: true };
    } catch (err) {
      if (this._stale(runId) || err?.name === 'AbortError') return { ok: false, aborted: true };
      this._finishRun(runId);
      this.onStatus({ phase: 'error', detail: err.message || 'Duet failed' });
      return { ok: false, error: err.message || 'Duet failed' };
    }
  }
}
