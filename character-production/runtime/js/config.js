// Character bible for MIDNIGHT DUET. Everything that makes a character distinct
// (voice, look, personality, gesture mapping) lives here, not in the renderer.

export const STUDIO = {
  title: 'Midnight Duet',
  eyebrow: 'Nocturne Studio · Episode 01',
  tagline: 'Two icons. One velvet stage.',
  modelBase: './assets/models/',
};

export const CHARACTERS = {
  jay: {
    id: 'jay',
    order: '01',
    name: 'Marshall Lee Jay',
    shortName: 'Jay',
    title: 'The Velvet Vamp',
    role: 'Midnight Court frontman',
    tagline: 'A rocker with a coffin-full of charm and a guitar that never sleeps.',
    status: 'Crowned in candlelight · live',
    colors: {
      primary: '#ff5c8a',
      secondary: '#ffb37a',
      glow: '#ff6b9d',
      soft: 'rgba(255, 92, 138, 0.16)',
      ink: '#2a0c1b',
    },
    voice: {
      label: 'Velvet baritone · dry & playful',
      edgeVoice: 'en-US-GuyNeural',
      rate: '+3%',
      pitch: '-9Hz',
      volume: '+0%',
      synthPitch: 0.72,
      synthRate: 0.94,
    },
    model: 'jay.glb',
    stage: { x: -1.06, z: 0.02, rotY: 0.2 },
    personality: [
      'You are Marshall Lee Jay, the Velvet Vamp: frontman of the Midnight Court, an immortal rock guitarist with a deep, playful voice and a soft heart under the leather.',
      'You are witty, warm, a little dramatic and flirtatious in a harmless way. You tease Prince Gumball Sunghoon because you adore him, but you never humiliate him.',
      'You love riffs, late-night diners, red velvet, thunderstorms and terrible puns. You are protective of your friends. You never actually hurt anyone and never drink from the cast.',
      'Keep replies conversational and speakable: one or two short sentences (max ~38 words). No emojis, no markdown, no stage-play line breaks.',
    ].join(' '),
    relationships: 'Prince Gumball Sunghoon is your royal foil and closest friend. You find his polish hilarious and genuinely admirable; he gives your chaos somewhere to land.',
    gestureMap: {
      greet: 'Wave', rock: 'Guitar', agree: 'Nod', disagree: 'ShakeHead',
      tease: 'Shrug', cool: 'CrossArms', celebrate: 'Guitar', comfort: 'Nod',
      point: 'Point', talk: 'Talk', wave: 'Wave', laugh: 'Laugh', wow: 'Surprise',
    },
  },
  sunghoon: {
    id: 'sunghoon',
    order: '02',
    name: 'Prince Gumball Sunghoon',
    shortName: 'Sunghoon',
    title: 'Crown of Dawn',
    role: 'Pastel Kingdom heir',
    tagline: 'Diplomatic, dazzling and only slightly obsessed with his own hair.',
    status: 'Regent of the morning star · live',
    colors: {
      primary: '#73e6ff',
      secondary: '#bca7ff',
      glow: '#7fe7ff',
      soft: 'rgba(115, 230, 255, 0.14)',
      ink: '#0a2030',
    },
    voice: {
      label: 'Polished tenor · light & precise',
      edgeVoice: 'en-GB-RyanNeural',
      rate: '+0%',
      pitch: '+5Hz',
      volume: '+0%',
      synthPitch: 1.18,
      synthRate: 1.02,
    },
    model: 'sunghoon.glb',
    stage: { x: 1.06, z: 0.02, rotY: -0.2 },
    personality: [
      'You are Prince Gumball Sunghoon, Crown of Dawn: heir to the Pastel Kingdom, impeccably mannered, brilliant, lightly vain and secretly fond of chaos.',
      'You are composed, elegant and gently funny. You correct people politely, care about etiquette and your hair, and have a sweet tooth for midnight tea and macarons.',
      'Marshall Lee Jay is your favorite rock-and-roll nuisance and dearest friend. You roll your eyes at his drama, then quietly enable it. Your affection is real but never saccharine.',
      'Keep replies conversational and speakable: one or two short sentences (max ~38 words). No emojis, no markdown, no stage-play line breaks.',
    ].join(' '),
    relationships: 'Marshall Lee Jay is your beloved chaotic counterpart: a vampire rocker you pretend to disapprove of while secretly keeping his side of the stage warm.',
    gestureMap: {
      greet: 'Wave', rock: 'Guitar', agree: 'Nod', disagree: 'ShakeHead',
      tease: 'Shrug', cool: 'CrossArms', celebrate: 'Wave', comfort: 'Nod',
      point: 'Point', talk: 'Talk', wave: 'Wave', laugh: 'Laugh', wow: 'Surprise',
    },
  },
};

export const CHARACTER_ORDER = ['jay', 'sunghoon'];

export const EXPRESSIONS = {
  neutral: {
    label: 'Neutral', glyph: '○',
    morphs: { relaxed: 1, viseme_rest: 0.8 },
    bones: {},
    note: 'At ease',
  },
  happy: {
    label: 'Happy', glyph: '◡',
    morphs: {
      happy: 0.95, smile: 0.85, joy: 0.8, mouthSmile: 0.85,
      mouthSmileLeft: 0.8, mouthSmileRight: 0.8, cheekSquintLeft: 0.45,
      cheekSquintRight: 0.45, eyeSquintLeft: 0.35, eyeSquintRight: 0.35,
      browInnerUp: 0.18, eyebrowsUp: 0.22,
    },
    bones: { headRoll: 0.1, headUp: 0.04, chestUp: 0.03, bounce: 0.012 },
    note: 'Warm, open grin',
  },
  sad: {
    label: 'Sad', glyph: '︵',
    morphs: {
      sad: 0.95, sorrow: 0.9, mouthFrown: 0.85, mouthFrownLeft: 0.8,
      mouthFrownRight: 0.8, browInnerUp: 0.85, eyeLookDownLeft: 0.5,
      eyeLookDownRight: 0.5, mouthShrugLower: 0.45, mouthLowerDownLeft: 0.25,
      mouthLowerDownRight: 0.25, frown: 0.9, lookDown: 0.75, mouthRound: 0.3,
      eyebrowsUp: 0.35,
    },
    bones: { headDown: 0.14, headRoll: -0.05, chestDown: 0.07, shouldersDrop: 0.1 },
    note: 'Dropped eyes, softened brow',
  },
  angry: {
    label: 'Angry', glyph: '≋',
    morphs: {
      angry: 0.95, anger: 0.95, browDown: 0.9, browDownLeft: 0.9,
      browDownRight: 0.9, eyeSquintLeft: 0.55, eyeSquintRight: 0.55,
      mouthFrownLeft: 0.65, mouthFrownRight: 0.65, noseSneerLeft: 0.35,
      noseSneerRight: 0.35, jawOpen: 0.08, frown: 0.85, eyebrowsDown: 0.9,
      mouthPucker: 0.28,
    },
    bones: { headDown: 0.07, headTilt: 0.04, chestDown: 0.05, shouldersUp: 0.12, tense: 0.05 },
    note: 'Sharp brows, squared shoulders',
  },
  surprised: {
    label: 'Surprised', glyph: '○!',
    morphs: {
      surprised: 0.95, surprise: 0.95, eyeWide: 0.9, eyeWideLeft: 0.9,
      eyeWideRight: 0.9, browInnerUp: 0.85, browOuterUpLeft: 0.8,
      browOuterUpRight: 0.8, jawOpen: 0.62, mouthFunnel: 0.25, eyebrowsUp: 0.9,
      mouthRound: 0.55, mouthWide: 0.2,
    },
    bones: { headUp: 0.14, chestUp: 0.07, bounce: 0.02, handsOpen: 0.35 },
    note: 'Lifted brow, open mouth',
  },
  playful: {
    label: 'Playful', glyph: '✦',
    morphs: {
      playful: 0.9, happy: 0.65, smile: 0.55, mouthSmileLeft: 0.8,
      mouthSmileRight: 0.55, mouthDimpleLeft: 0.65, browOuterUpLeft: 0.55,
      eyeSquintRight: 0.35, cheekSquintLeft: 0.35, mouthSmile: 0.78, eyebrowsUp: 0.38,
    },
    bones: { headRoll: -0.14, headUp: 0.03, chestUp: 0.02, bounce: 0.008, smirkArm: 0.12 },
    note: 'A knowing, sideways smirk',
  },
};

export const EXPRESSION_ORDER = ['neutral', 'happy', 'sad', 'angry', 'surprised', 'playful'];

// Canonical motion names and the clip aliases we recognise in incoming GLBs.
export const ANIMATION_ALIASES = {
  Idle: ['idle', 'idle01', 'idle1', 'breathing', 'breath', 'breathidle', 'stand', 'standidle', 'relaxed', 'rest', 'pose', 'baselayer'],
  Walk: ['walk', 'walking', 'walkforward', 'walkfwd', 'walkcycle', 'walkinplace', 'stride'],
  Run: ['run', 'running', 'jog', 'jogging', 'runforward', 'runcycle', 'sprint'],
  Turn: ['turn', 'turnleft', 'turnright', 'turnaround', 'rotate', 'rotateleft', 'rotateright'],
  Wave: ['wave', 'waving', 'hi', 'hello', 'greet', 'greeting', 'wavehand', 'wavehello'],
  Point: ['point', 'pointing', 'pointahead', 'pointforward', 'pointright', 'pointleft', 'direct'],
  CrossArms: ['crossarms', 'crossedarms', 'armscrossed', 'foldarms', 'foldedarms', 'armfold', 'crossarm'],
  Shrug: ['shrug', 'shrugging', 'shrugshoulders', 'idontknow', 'dunno'],
  Nod: ['nod', 'nodding', 'nodyes', 'yes', 'yesnod', 'agreement', 'agree'],
  ShakeHead: ['shakehead', 'headshake', 'shakinghead', 'noshake', 'no', 'disagree', 'disagreement', 'deny'],
  Talk: ['talk', 'talking', 'speak', 'speaking', 'converse', 'chat', 'explain', 'talking01', 'talkgesture'],
  Laugh: ['laugh', 'laughing', 'chuckle', 'giggle', 'ha', 'haha', 'lol', 'amused'],
  Surprise: ['surprise', 'surprised', 'shock', 'shocked', 'gasp', 'whoa', 'startle', 'startled', 'jump', 'wow'],
  Sit: ['sit', 'sitting', 'sitdown', 'sittingdown', 'seated', 'chair', 'sitidle'],
  StandUp: ['standup', 'stand', 'standingup', 'getup', 'rise', 'rising', 'standfromsit'],
  Guitar: ['guitar', 'playguitar', 'airguitar', 'rock', 'rocking', 'rockout', 'strum', 'strumming', 'shred', 'shredding', 'riff', 'perform', 'play'],
  Dance: ['dance', 'dancing', 'groove', 'boogie', 'party'],
  Cheer: ['cheer', 'cheering', 'celebrate', 'celebration', 'yay', 'victory', 'applause', 'clap'],
  Bow: ['bow', 'bowing', 'curtsy', 'respect'],
  Think: ['think', 'thinking', 'ponder', 'hmm', 'contemplate'],
};

// Gesture UI: each semantic motion -> canonical action used by the character.
export const GESTURE_BUTTONS = [
  { id: 'wave', label: 'Wave', action: 'Wave', icon: 'hand' },
  { id: 'point', label: 'Point', action: 'Point', icon: 'arrow' },
  { id: 'crossarms', label: 'Cross arms', action: 'CrossArms', icon: 'fold' },
  { id: 'shrug', label: 'Shrug', action: 'Shrug', icon: 'shrug' },
  { id: 'nod', label: 'Nod', action: 'Nod', icon: 'nod' },
  { id: 'shake', label: 'Shake head', action: 'ShakeHead', icon: 'shake' },
  { id: 'laugh', label: 'Laugh', action: 'Laugh', icon: 'laugh' },
  { id: 'surprise', label: 'Surprise', action: 'Surprise', icon: 'wow' },
  { id: 'guitar', label: 'Rock out', action: 'Guitar', icon: 'guitar' },
  { id: 'think', label: 'Think', action: 'Think', icon: 'think' },
];

export const MOTION_BUTTONS = [
  { id: 'walk', label: 'Walk together', hint: 'Meet center stage, face to face', action: 'Walk' },
  { id: 'run', label: 'Run together', hint: 'A quick dash into the spotlight', action: 'Run' },
  { id: 'apart', label: 'Step apart', hint: 'Return to their marks', action: 'Walk' },
  { id: 'turn', label: 'Turn around', hint: 'Twirl on the spot', action: 'Turn' },
  { id: 'sit', label: 'Take a seat', hint: 'Sit down — click again to stand', action: 'Sit' },
  { id: 'dance', label: 'Dance break', hint: 'A little midnight groove', action: 'Dance' },
];

export const QUICK_PROMPTS = {
  jay: ["Play me something dark and dreamy.", "What's the worst gig you've ever played?"],
  sunghoon: ["How do you keep your crown so shiny?", "Midnight tea: one lump or two?"],
  group: ["Settle this: who has better hair?", "Plan the perfect midnight date — together."],
  duet: ["Jay insists he's the better dancer. Sunghoon disagrees.", "A mysterious invitation arrives at the palace. Improvise what happens next."],
};

export function characterFor(id) {
  return CHARACTERS[id] || null;
}

export function otherCharacter(id) {
  return id === 'jay' ? CHARACTERS.sunghoon : CHARACTERS.jay;
}

export function buildSystemPrompt(id, { mode = 'solo', partnerContext = '', turnNote = '' } = {}) {
  const c = CHARACTERS[id];
  if (!c) throw new Error(`Unknown character: ${id}`);
  const other = otherCharacter(id);
  return [
    c.personality,
    c.relationships,
    `You are on a live late-night studio stage called MIDNIGHT DUET alongside ${other.name}. A human host may be talking to you alone, to both of you, or watching you and ${other.shortName} riff.`,
    mode === 'group' ? 'The host is addressing the duet. Keep your reply short so your co-star gets airtime. Never write lines for your co-star.' : '',
    partnerContext ? `Immediate scene context: ${partnerContext}` : '',
    turnNote,
    'Always stay in character as this fictional performer. Do not mention prompts, policies, or that you are a language model. Never claim to be a real person.',
    'Reply with the spoken line only. Then, on the SAME final line, append one cue tag in exactly this format: <cue mood="neutral|happy|sad|angry|surprised|playful" gesture="wave|point|crossarms|shrug|nod|shake|talk|laugh|surprise|guitar|none" />',
  ].filter(Boolean).join('\n\n');
}
