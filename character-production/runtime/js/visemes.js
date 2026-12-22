// Text -> viseme timeline + response cue heuristics. Pure ES module (no DOM, no
// Three.js) so it can be unit-tested with Node and reused by the browser.
//
// Viseme set follows the common Oculus/Ready Player Me naming convention
// (viseme_AA ... viseme_U, viseme_PP ...), which the morph controller maps onto
// whichever mouth blendshapes the loaded GLB actually exposes.

const VOWEL_WEIGHT = 1.0;
const SONORANT_WEIGHT = 0.78;
const CONSONANT_WEIGHT = 0.52;

const SINGLE_VOWELS = { a: 'AA', e: 'E', i: 'I', o: 'O', u: 'U', y: 'I' };
const VOWEL_DIGRAPHS = {
  ee: ['I'], ea: ['I'], ie: ['I'], ei: ['E'], ey: ['I'], ai: ['E'], ay: ['E'],
  oo: ['U'], ue: ['U'], ew: ['U'], ui: ['U'], ou: ['O'], ow: ['O'], oa: ['O'],
  oe: ['O'], au: ['O'], aw: ['O'], oi: ['O', 'I'], oy: ['O', 'I'],
  eau: ['O'], igh: ['I'],
};
const CONSONANT_DIGRAPHS = {
  sh: 'CH', ch: 'CH', th: 'TH', ph: 'FF', wh: 'U', ck: 'KK', ng: 'NN', gh: '',
  kn: 'NN', wr: 'RR', qu: 'KK',
};
const SINGLE_CONSONANTS = {
  b: 'PP', p: 'PP', m: 'PP', f: 'FF', v: 'FF', d: 'DD', t: 'DD',
  k: 'KK', c: 'KK', g: 'KK', q: 'KK', j: 'CH', s: 'SS', z: 'SS',
  x: 'KK', n: 'NN', r: 'RR', l: 'DD', h: 'AA', w: 'U', y: 'I',
};

const SHORT_WORDS = {
  a: ['AA'], i: ['I'], the: ['TH', 'E'], to: ['DD', 'U'], of: ['AA', 'FF'],
  you: ['I', 'U'], are: ['AA', 'RR'], is: ['I', 'SS'], and: ['AA', 'NN', 'DD'],
  in: ['I', 'NN'], it: ['I', 'DD'], on: ['O', 'NN'], at: ['AA', 'DD'],
  my: ['PP', 'I'], me: ['PP', 'I'], we: ['U', 'I'], he: ['AA', 'I'], she: ['CH', 'I'],
  be: ['PP', 'I'], do: ['DD', 'U'], so: ['SS', 'O'], no: ['NN', 'O'],
  oh: ['O', 'U'], ah: ['AA'], hey: ['AA', 'I'], hi: ['AA', 'I'],
  one: ['PP', 'AA', 'NN'], two: ['DD', 'U'], who: ['U'], what: ['U', 'AA', 'DD'],
  where: ['U', 'AA', 'RR'], when: ['U', 'E', 'NN'], why: ['U', 'I'],
};

function pushViseme(out, viseme, weight) {
  if (!viseme) return;
  const last = out[out.length - 1];
  if (last && last.viseme === viseme) {
    last.weight = Math.max(last.weight, weight) + 0.08;
    return;
  }
  out.push({ viseme, weight });
}

/**
 * Convert one English word into a compact viseme sequence via grapheme-to-
 * phoneme-style rules. This is deliberately deterministic: a word always
 * produces the same mouth shapes, and shapes correspond to its letters.
 * @param {string} word
 * @returns {{viseme: string, weight: number}[]}
 */
export function wordToVisemes(word) {
  const raw = String(word ?? '').toLowerCase().replace(/[’']/g, '').replace(/[^a-z]/g, '');
  if (!raw) return [];
  if (SHORT_WORDS[raw]) return SHORT_WORDS[raw].map((v) => ({ viseme: v, weight: VOWEL_WEIGHT }));

  let w = raw;
  // Drop a silent terminal "e" in CVCe words (love, time, stage) but keep it
  // as an E for short words like "be"/"me" handled above and vowel-only words.
  if (w.length > 3 && w.endsWith('e') && !/[aeiouy]e$/.test(w.slice(-3)) && /[bcdfghjklmnpqrstvwxz]e$/.test(w)) {
    w = w.slice(0, -1);
  }
  w = w.replace(/^kn/, 'n').replace(/^wr/, 'r').replace(/^ps/, 's').replace(/mb$/, 'm');

  const out = [];
  let i = 0;
  while (i < w.length) {
    const ch = w[i];
    const next = w[i + 1] || '';
    const tri = w.slice(i, i + 3);

    // Vowel trigraphs / special vowel groups.
    if (VOWEL_DIGRAPHS[tri] && /[aeiou]/.test(ch)) {
      for (const v of VOWEL_DIGRAPHS[tri]) pushViseme(out, v, VOWEL_WEIGHT);
      i += 3;
      continue;
    }
    // "igh" already covered; handle vowel digraphs.
    const di = ch + next;
    if (VOWEL_DIGRAPHS[di] && /[aeiou]/.test(ch)) {
      for (const v of VOWEL_DIGRAPHS[di]) pushViseme(out, v, VOWEL_WEIGHT);
      i += 2;
      continue;
    }
    // Consonant digraphs.
    if (CONSONANT_DIGRAPHS[di] !== undefined) {
      const mapped = CONSONANT_DIGRAPHS[di];
      if (di === 'qu') { pushViseme(out, 'KK', CONSONANT_WEIGHT); pushViseme(out, 'U', VOWEL_WEIGHT * 0.8); }
      else if (mapped) pushViseme(out, mapped, sonorantOrFricative(mapped));
      i += 2;
      continue;
    }
    // Soft c/g before e/i/y.
    if ((ch === 'c' || ch === 'g') && /[eiy]/.test(next)) {
      pushViseme(out, 'SS', CONSONANT_WEIGHT);
      i += 1;
      continue;
    }
    // Final "tion"/"sion" -> SH + NN.
    if ((ch === 't' || ch === 's') && w.slice(i, i + 3) === 'tio' && w.slice(i + 3, i + 5) === 'on') {
      pushViseme(out, 'CH', CONSONANT_WEIGHT);
      i += 3;
      continue;
    }
    if (/[aeiou]/.test(ch)) {
      pushViseme(out, SINGLE_VOWELS[ch], VOWEL_WEIGHT);
      // A vowel followed by another vowel we could not pair: treat each.
      i += 1;
      continue;
    }
    if (ch === 'y') {
      pushViseme(out, SINGLE_VOWELS.y, VOWEL_WEIGHT * 0.85);
      i += 1;
      continue;
    }
    const mapped = SINGLE_CONSONANTS[ch];
    if (mapped) {
      pushViseme(out, mapped, sonorantOrFricative(mapped) * (ch === 'h' ? 0.7 : 1));
      if (ch === 'x' || ch === 'c' && false) { /* unreachable guard for x */ }
    }
    i += 1;
  }
  if (!out.length) out.push({ viseme: 'AA', weight: 0.6 });
  return out.slice(0, 10);
}

function sonorantOrFricative(viseme) {
  if (['NN', 'RR', 'DD', 'U', 'I'].includes(viseme)) return SONORANT_WEIGHT;
  return CONSONANT_WEIGHT;
}

function normalWord(value) {
  return String(value ?? '').toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]/g, '');
}

export function tokenizeWords(text) {
  return String(text ?? '').match(/[A-Za-z0-9]+(?:['’][A-Za-z]+)?/g) || [];
}

function syllableWeight(word) {
  const clean = normalWord(word);
  if (!clean) return 1;
  const groups = clean.match(/[aeiouy]+/g)?.length || 0;
  return Math.max(0.8, groups + Math.max(0, clean.length - groups) * 0.24);
}

/**
 * Build a viseme timeline.
 * @param {string} text the spoken line (tags already stripped)
 * @param {{text:string, offsetMs:number, durationMs:number}[]|null} boundaries
 *        word boundaries supplied by TTS (offsets relative to audio start)
 * @param {number|null} totalDurationMs known audio duration (ms)
 */
export function buildSpeechTimeline(text, boundaries = null, totalDurationMs = null) {
  const words = tokenizeWords(text);
  const spans = new Array(words.length).fill(null);
  const normWords = words.map(normalWord);
  let matched = 0;

  if (Array.isArray(boundaries) && boundaries.length) {
    let cursorWord = 0;
    for (const b of boundaries) {
      const parts = tokenizeWords(b?.text ?? '');
      if (!parts.length) continue;
      const norm = normalWord(b.text);
      // Find this boundary's word at or shortly after the cursor.
      let found = -1;
      for (let j = cursorWord; j < Math.min(words.length, cursorWord + 7); j++) {
        if (normWords[j] === norm || normWords[j].replace(/'/g, '') === norm) { found = j; break; }
      }
      if (found < 0) {
        // Boundary may contain several words or not match exactly: distribute.
        const offset = Number(b.offsetMs) || 0;
        const duration = Number(b.durationMs) || 150;
        parts.forEach((p, k) => {
          const j = cursorWord + k;
          if (j < words.length && !spans[j]) {
            spans[j] = {
              startMs: offset + (duration * k) / parts.length,
              endMs: offset + (duration * (k + 1)) / parts.length,
            };
            matched++;
          }
        });
        cursorWord = Math.min(words.length, cursorWord + parts.length);
        continue;
      }
      const offset = Math.max(0, Number(b.offsetMs) || 0);
      const duration = Math.max(35, Number(b.durationMs) || 140);
      spans[found] = { startMs: offset, endMs: offset + duration };
      matched++;
      cursorWord = found + 1;
    }
  }

  // Estimate total duration when boundaries were absent or partial.
  const charCount = Math.max(8, String(text ?? '').length);
  const fallbackTotal = Math.max(950, Math.round(180 + charCount * 57 + words.length * 22));
  let totalMs = Number(totalDurationMs) > 0 ? Number(totalDurationMs) : fallbackTotal;
  // If word boundaries point past the stated duration, trust the boundaries.
  for (const s of spans) if (s && s.endMs > totalMs) totalMs = s.endMs + 80;

  // Estimate spans for any missing words by distributing remaining time.
  const known = spans.filter(Boolean).length;
  if (known < words.length) {
    const leading = [];
    for (let i = 0; i < words.length && !spans[i]; i++) leading.push(i);
    const trailing = [];
    for (let i = words.length - 1; i >= 0 && !spans[i]; i--) trailing.push(i);
    const leadingStart = 70;
    const leadingEnd = spans.find(Boolean)?.startMs ?? Math.min(totalMs * 0.5, 400);
    const trailingStart = spans.reduce((m, s) => (s ? Math.max(m, s.endMs) : m), 0) || totalMs * 0.5;
    const trailingEnd = Math.max(trailingStart + 160, totalMs - 90);
    distribute(leading, spans, leadingStart, Math.max(leadingStart + 120, leadingEnd), words);
    distribute(trailing, spans, trailingStart + 30, trailingEnd, words);
    // Internal gaps.
    let i = 0;
    while (i < words.length) {
      if (spans[i]) { i++; continue; }
      let j = i;
      while (j < words.length && !spans[j]) j++;
      const prevEnd = spans[i - 1]?.endMs ?? 60;
      const nextStart = spans[j]?.startMs ?? totalMs - 80;
      distribute(range(i, j), spans, prevEnd + 25, Math.max(prevEnd + 90, nextStart - 25), words);
      i = j;
    }
  }

  const segments = [];
  for (let i = 0; i < words.length; i++) {
    const span = spans[i];
    if (!span) continue;
    const start = Math.max(0, Math.min(span.startMs, totalMs));
    const end = Math.max(start + 25, Math.min(span.endMs, totalMs));
    const seq = wordToVisemes(words[i]);
    const sum = seq.reduce((a, s) => a + s.weight, 0) || 1;
    let cursor = start;
    for (const part of seq) {
      const dur = (end - start) * (part.weight / sum);
      segments.push({
        viseme: part.viseme,
        strength: Math.min(1, 0.72 + part.weight * 0.28),
        startMs: Math.round(cursor),
        endMs: Math.round(cursor + dur),
        wordIndex: i,
        word: words[i],
      });
      cursor += dur;
    }
  }
  segments.sort((a, b) => a.startMs - b.startMs);
  return { durationMs: Math.round(totalMs), words: words.map((word, i) => ({ word, startMs: spans[i]?.startMs ?? 0, endMs: spans[i]?.endMs ?? 0 })), segments };
}

function range(a, b) { const r = []; for (let i = a; i < b; i++) r.push(i); return r; }

function distribute(indices, spans, start, end, words) {
  if (!indices.length) return;
  const weights = indices.map((i) => syllableWeight(words[i]));
  const sum = weights.reduce((a, b) => a + b, 0) || 1;
  let cursor = start;
  const available = Math.max(120, end - start);
  indices.forEach((idx, k) => {
    const dur = available * (weights[k] / sum);
    if (!spans[idx]) spans[idx] = { startMs: cursor, endMs: cursor + dur };
    cursor += dur;
  });
}

/**
 * Look up the active viseme at time t (ms since audio start).
 * @returns {{viseme:string, strength:number, wordIndex:number}|null}
 */
export function visemeAt(timeline, tMs) {
  if (!timeline || !timeline.segments) return null;
  const segs = timeline.segments;
  // Binary search for the last segment starting at or before tMs.
  let lo = 0, hi = segs.length - 1, idx = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (segs[mid].startMs <= tMs) { idx = mid; lo = mid + 1; } else hi = mid - 1;
  }
  if (idx < 0) return null;
  const s = segs[idx];
  if (tMs > s.endMs) return null;
  // Soften the first and last 22% of each shape for a natural closure.
  const span = Math.max(1, s.endMs - s.startMs);
  const p = (tMs - s.startMs) / span;
  const edge = Math.min(1, p / 0.22, (1 - p) / 0.22);
  const envelope = p < 0.22 || p > 0.78 ? 0.55 + 0.45 * Math.max(0, edge) : 1;
  return { viseme: s.viseme, strength: s.strength * envelope, wordIndex: s.wordIndex, word: s.word };
}

const MOODS = ['neutral', 'happy', 'sad', 'angry', 'surprised', 'playful'];
const CUE_GESTURES = ['none', 'wave', 'point', 'crossarms', 'shrug', 'nod', 'shake', 'talk', 'laugh', 'surprise', 'guitar'];
const GESTURE_SYNONYMS = {
  'crossarms': 'crossarms', cross: 'crossarms', fold: 'crossarms', folded: 'crossarms',
  shakehead: 'shake', no: 'shake', disagree: 'shake', shake: 'shake',
  airguitar: 'guitar', rock: 'guitar', guitar: 'guitar', strum: 'guitar',
  hello: 'wave', greet: 'wave', wave: 'wave', point: 'point', shrug: 'shrug',
  nod: 'nod', yes: 'nod', agree: 'nod', talk: 'talk', laugh: 'laugh', chuckle: 'laugh',
  surprise: 'surprise', surprised: 'surprise', wow: 'surprise', none: 'none',
};

/**
 * Pull an optional <cue mood="..." gesture="..." /> tag (or bracketed variant)
 * out of a model reply. Returns cleaned speakable text plus parsed cues.
 */
export function extractCueTag(text) {
  let content = String(text ?? '');
  let mood = null;
  let gesture = null;
  const applyTag = (tagText) => {
    const m = tagText.match(/mood\s*[:=]\s*["']?([a-z]+)/i) || tagText.match(/emotion\s*[:=]\s*["']?([a-z]+)/i);
    const g = tagText.match(/gesture\s*[:=]\s*["']?([a-z_-]+)/i) || tagText.match(/action\s*[:=]\s*["']?([a-z_-]+)/i);
    if (m && MOODS.includes(m[1].toLowerCase())) mood = m[1].toLowerCase();
    if (g) {
      const raw = g[1].toLowerCase().replace(/[_-]/g, '');
      if (GESTURE_SYNONYMS[raw]) gesture = GESTURE_SYNONYMS[raw];
    }
  };
  // XML-ish tag, possibly with attributes on separate lines.
  content = content.replace(/<cue\b([\s\S]*?)(?:\/>|>[\s\S]*?<\/cue>)/gi, (match, attrs) => { applyTag(attrs || ''); return ''; });
  // Bare self-closing / any leftover cue tags.
  content = content.replace(/<\/?cue\b[^>]*>/gi, '');
  // [[mood=happy gesture=wave]] / [mood: happy, gesture: wave]
  content = content.replace(/\[\[?\s*(?:mood|emotion|gesture|action)\s*[:=][^\]]*\]\]?/gi, (match) => { applyTag(match); return ''; });
  content = content.replace(/^[A-Za-z ]{2,24}:\s*/, (m) => (/^(?:mood|gesture|emotion|action|note|scene|cue)\s*:/i.test(m) ? '' : m));
  return { text: content.replace(/[ \t]{2,}/g, ' ').replace(/\n{2,}/g, '\n').trim(), mood, gesture };
}

/** Heuristic emotion / gesture inference for when the model does not supply cues. */
export function deriveCues(text) {
  const raw = String(text ?? '');
  const lower = raw.toLowerCase();
  const words = lower.match(/[a-z']+/g) || [];
  const scores = { neutral: 0, happy: 0.15, sad: 0, angry: 0, surprised: 0, playful: 0 };
  const bump = (mood, amount, patterns) => {
    for (const p of patterns) if (p.test(lower)) scores[mood] += amount;
  };
  bump('happy', 1.3, [/\b(haha+|hehe+|hah|love|adore|wonderful|delightful?|fantastic|brilliant|marvelous|sweet|gorgeous|amazing|glad|happy|joy|yay|darling|darlingest)\b/]);
  bump('playful', 1.1, [/\b(tease|smirk|wicked|mischief|naughty|drama\s+queen|rock\s*star|riff|darling|bite|coffin|hair|spoilsport|scandalous)\b/]);
  bump('sad', 1.6, [/\b(sad|sorrow|sorry|unfortunately|miss(?:ed|ing)?|lonely|alone|heartbroken|gloomy|regret|tragic|tears?|cry)\b/]);
  bump('angry', 1.5, [/\b(furious|outraged|ridiculous|terrible|awful|hate|fool|enough|how dare|unacceptable|stop it|nonsense|offended)\b/]);
  bump('surprised', 1.7, [/\b(wow|whoa|really|unbelievable|impossible|surpris\w*|shock\w*|no way|goodness|gracious|what\?|gasp)\b/]);
  if (/\?\s*!?$/.test(raw) && !/\bwhy\b.*\?$/.test(raw)) scores.surprised += 0.2;
  if (/!{1,}/.test(raw)) { scores.happy += 0.35; scores.surprised += 0.2; }
  if (/\b(ha){2,}\b|hehe|lol/i.test(raw)) scores.happy += 1.5;
  if (scores.sad > 1.3 || scores.angry > 1.3) scores.happy = Math.min(scores.happy, 0.1);
  let mood = 'neutral';
  let moodScore = 0.42;
  for (const m of ['happy', 'sad', 'angry', 'surprised', 'playful']) {
    if (scores[m] > moodScore) { mood = m; moodScore = scores[m]; }
  }
  if (mood === 'neutral' && words.length <= 2 && /\?$/.test(raw)) mood = 'playful';

  // Gesture inference: explicit verbs / punctuation patterns.
  let gesture = 'none';
  let best = 0;
  const g = (id, score) => { if (score > best) { gesture = id; best = score; } };
  if (/^\s*(hi|hello|hey|greetings|good\s+(morning|evening|night)|welcome|farewell|goodbye|bye|salutations)\b/i.test(raw)) g('wave', 3);
  if (/\b(wave|waving|hello there|greetings|welcome to|here's to|cheers to)\b/i.test(raw)) g('wave', 2);
  if (/\b(look at|listen to|over there|right there|that one|this one|point|spotlight|behold|may i present|allow me to present)\b/i.test(raw)) g('point', 2);
  if (/\b(arms crossed|i refuse|over my dead body|not a chance|hmpf|hmph|well, well|impressive, but)\b/i.test(raw)) g('crossarms', 2.2);
  if (/\b(i don'?t know|who knows|beats me|how should i know|search me|no idea|shrug|either way|whatever)\b/i.test(raw) || /^(what|how|why|who|where|when|which)\b[^?]*\?$/i.test(raw.trim())) g('shrug', 1.6);
  if (/\b(no|nope|never|not a chance|absolutely not|i disagree|i wouldn'?t|nothing doing|hardly|negative|never ever)\b/i.test(raw)) g('shake', 2.0);
  if (/\b(yes|yeah|yep|indeed|exactly|absolutely|of course|agreed|i agree|certainly|precisely|without a doubt|you bet)\b/i.test(raw)) g('nod', 2.0);
  if (/\b(ha(?:ha)+|hehe+|lol|laugh|hilarious|comedy|giggle|chuckle|funny)\b/i.test(raw)) g('laugh', 2.4);
  if (/\b(wow|whoa|unbelievable|no way|what a|goodness|gracious|impossible|surprise|shocked|my stars|dear me)\b/i.test(raw)) g('surprise', 2.1);
  if (/\b(guitar|riff|strum|shred|rock and roll|rock 'n' roll|encore|let'?s rock|play us|play me|melody|chord|anthem)\b/i.test(raw)) g('guitar', 2.0);
  if (gesture === 'none' && words.length > 5) gesture = 'talk';
  return { mood, gesture, intensity: Math.min(1, 0.55 + moodScore * 0.22) };
}

/** Merge model-provided clue fields with heuristics; explicit cues win. */
export function resolveCues(text, provided = null) {
  const heuristic = deriveCues(text);
  if (!provided || typeof provided !== 'object') return heuristic;
  const mood = MOODS.includes(String(provided.mood || '').toLowerCase()) ? String(provided.mood).toLowerCase() : heuristic.mood;
  const rawG = String(provided.gesture || '').toLowerCase().replace(/[_-]/g, '');
  const gesture = GESTURE_SYNONYMS[rawG] || heuristic.gesture;
  return { mood, gesture, intensity: Number.isFinite(provided.intensity) ? Math.min(1, Math.max(0.2, provided.intensity)) : heuristic.intensity };
}

export { MOODS, CUE_GESTURES };
