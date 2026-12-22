"""Midnight Duet chat engine: pluggable providers + clearly-labelled offline understudy.

Provider chain (CHAT_PROVIDER=auto):
  1. OpenAI-compatible endpoint (OPENAI_API_KEY / OPENAI_BASE_URL / OPENAI_MODEL)
  2. Pollinations anonymous text endpoint (no key; currently ~1 request / 45 s)
  3. LLM7.io no-key/public fallback (optional, enabled with LLM7_ENABLE=1 or a key)
  4. Local "offline understudy" — template + topic-extraction responder, always
     labelled online=false / fallback=true. It exists so the stage never goes
     silent, and it is never presented as generative AI.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

APP_NAME = "midnight-duet-runtime"
USER_AGENT = "Mozilla/5.0 (compatible; MidnightDuet/1.0; +http://127.0.0.1)"
DEFAULT_TIMEOUT = 45

MOODS = ("neutral", "happy", "sad", "angry", "surprised", "playful")
GESTURES = ("none", "wave", "point", "crossarms", "shrug", "nod", "shake", "talk", "laugh", "surprise", "guitar")
GESTURE_SYNONYMS = {
    "crossarms": "crossarms", "cross": "crossarms", "fold": "crossarms", "folded": "crossarms", "armscrossed": "crossarms",
    "shakehead": "shake", "no": "shake", "disagree": "shake", "shake": "shake",
    "airguitar": "guitar", "rock": "guitar", "guitar": "guitar", "strum": "guitar", "shred": "guitar",
    "hello": "wave", "greet": "wave", "wave": "wave", "point": "point", "shrug": "shrug",
    "nod": "nod", "yes": "nod", "agree": "nod", "talk": "talk", "laugh": "laugh", "chuckle": "laugh",
    "surprise": "surprise", "surprised": "surprise", "wow": "surprise", "none": "none",
}

CHARACTERS: dict[str, dict[str, Any]] = {
    "jay": {
        "name": "Marshall Lee Jay", "short": "Jay", "title": "The Velvet Vamp",
        "voice": "en-US-GuyNeural", "rate": "+3%", "pitch": "-9Hz", "volume": "+0%",
        "personality": (
            "You are Marshall Lee Jay, the Velvet Vamp: frontman of the Midnight Court, an immortal rock guitarist with a deep, playful voice and a soft heart under the leather. "
            "You are witty, warm, a little dramatic and flirtatious in a harmless way. You tease Prince Gumball Sunghoon because you adore him, but you never humiliate him. "
            "You love riffs, late-night diners, red velvet, thunderstorms and terrible puns. You are protective of your friends. You never actually hurt anyone and never drink from the cast. "
            "Keep replies conversational and speakable: one or two short sentences (max ~38 words). No emojis, no markdown, no stage-play line breaks."
        ),
        "relationships": "Prince Gumball Sunghoon is your royal foil and closest friend. You find his polish hilarious and genuinely admirable; he gives your chaos somewhere to land.",
    },
    "sunghoon": {
        "name": "Prince Gumball Sunghoon", "short": "Sunghoon", "title": "Crown of Dawn",
        "voice": "en-GB-RyanNeural", "rate": "+0%", "pitch": "+5Hz", "volume": "+0%",
        "personality": (
            "You are Prince Gumball Sunghoon, Crown of Dawn: heir to the Pastel Kingdom, impeccably mannered, brilliant, lightly vain and secretly fond of chaos. "
            "You are composed, elegant and gently funny. You correct people politely, care about etiquette and your hair, and have a sweet tooth for midnight tea and macarons. "
            "Marshall Lee Jay is your favorite rock-and-roll nuisance and dearest friend. You roll your eyes at his drama, then quietly enable it. Your affection is real but never saccharine. "
            "Keep replies conversational and speakable: one or two short sentences (max ~38 words). No emojis, no markdown, no stage-play line breaks."
        ),
        "relationships": "Marshall Lee Jay is your beloved chaotic counterpart: a vampire rocker you pretend to disapprove of while secretly keeping his side of the stage warm.",
    },
}
ORDER = ("jay", "sunghoon")


def env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def env_float(name: str, default: float) -> float:
    try:
        return float(env(name)) if env(name) else default
    except ValueError:
        return default


def env_int(name: str, default: int) -> int:
    try:
        return int(env(name)) if env(name) else default
    except ValueError:
        return default


# ---------------------------------------------------------------------------
# Cue parsing + heuristics (mirrors js/visemes.js; the client re-resolves as a
# safety net if a provider ignores the cue-tag instruction).
# ---------------------------------------------------------------------------

def extract_cue_tag(text: str) -> tuple[str, str | None, str | None]:
    content = str(text or "")
    mood = None
    gesture = None

    def apply_tag(tag: str) -> None:
        nonlocal mood, gesture
        m = re.search(r"mood\s*[:=]\s*[\"']?([a-z]+)", tag, re.I) or re.search(r"emotion\s*[:=]\s*[\"']?([a-z]+)", tag, re.I)
        g = re.search(r"gesture\s*[:=]\s*[\"']?([a-z_-]+)", tag, re.I) or re.search(r"action\s*[:=]\s*[\"']?([a-z_-]+)", tag, re.I)
        if m and m.group(1).lower() in MOODS:
            mood = m.group(1).lower()
        if g:
            raw = re.sub(r"[_-]", "", g.group(1).lower())
            if raw in GESTURE_SYNONYMS:
                gesture = GESTURE_SYNONYMS[raw]

    content = re.sub(r"<cue\b([\s\S]*?)(?:/>|>[\s\S]*?</cue>)", lambda m: (apply_tag(m.group(1) or ""), "")[1], content, flags=re.I)
    content = re.sub(r"</?cue\b[^>]*>", "", content, flags=re.I)
    content = re.sub(r"\[\[?\s*(?:mood|emotion|gesture|action)\s*[:=][^\]]*\]\]?", lambda m: (apply_tag(m.group(0)), "")[1], content, flags=re.I)
    content = re.sub(r"[ \t]{2,}", " ", content).strip()
    return content, mood, gesture


def heuristic_cues(text: str) -> dict[str, Any]:
    raw = str(text or "")
    low = raw.lower()
    scores = {"neutral": 0.0, "happy": 0.15, "sad": 0.0, "angry": 0.0, "surprised": 0.0, "playful": 0.0}

    def bump(mood: str, amount: float, pattern: str) -> None:
        if re.search(pattern, low):
            scores[mood] += amount

    bump("happy", 1.3, r"\b(haha+|hehe+|love|adore|wonderful|delightful?|fantastic|brilliant|marvelous|sweet|gorgeous|amazing|glad|happy|joy|yay|darling)\b")
    bump("playful", 1.1, r"\b(tease|smirk|wicked|mischief|drama queen|rock\s*star|riff|darling|bite|coffin|hair|spoilsport|scandalous)\b")
    bump("sad", 1.6, r"\b(sad|sorrow|sorry|unfortunately|miss(?:ed|ing)?|lonely|alone|heartbroken|gloomy|regret|tragic|tears?|cry)\b")
    bump("angry", 1.5, r"\b(furious|outraged|ridiculous|terrible|awful|hate|fool|enough|how dare|unacceptable|stop it|nonsense|offended)\b")
    bump("surprised", 1.7, r"\b(wow|whoa|really|unbelievable|impossible|surpris\w*|shock\w*|no way|goodness|gracious|gasp)\b")
    if re.search(r"!\s*$", raw):
        scores["happy"] += 0.35
        scores["surprised"] += 0.2
    if re.search(r"\b(ha){2,}\b|hehe|lol", raw, re.I):
        scores["happy"] += 1.5
    if scores["sad"] > 1.3 or scores["angry"] > 1.3:
        scores["happy"] = min(scores["happy"], 0.1)
    mood = "neutral"
    best = 0.42
    for m in ("happy", "sad", "angry", "surprised", "playful"):
        if scores[m] > best:
            mood, best = m, scores[m]

    gesture = "none"
    g_best = 0.0

    def g(gid: str, score: float) -> None:
        nonlocal gesture, g_best
        if score > g_best:
            gesture, g_best = gid, score

    if re.match(r"^\s*(hi|hello|hey|greetings|good\s+(morning|evening|night)|welcome|farewell|goodbye|bye|salutations)\b", raw, re.I):
        g("wave", 3)
    if re.search(r"\b(wave|waving|hello there|greetings|welcome to|here's to|cheers to)\b", raw, re.I):
        g("wave", 2)
    if re.search(r"\b(look at|listen to|over there|right there|that one|this one|point|spotlight|behold|may i present|allow me to present)\b", raw, re.I):
        g("point", 2)
    if re.search(r"\b(arms crossed|i refuse|over my dead body|not a chance|hmph|well, well|impressive, but)\b", raw, re.I):
        g("crossarms", 2.2)
    if re.search(r"\b(i don'?t know|who knows|beats me|how should i know|search me|no idea|shrug|either way|whatever)\b", raw, re.I) or re.match(r"^(what|how|why|who|where|when|which)\b[^?]*\?\s*$", raw.strip(), re.I):
        g("shrug", 1.6)
    if re.search(r"\b(no|nope|never|not a chance|absolutely not|i disagree|i wouldn'?t|nothing doing|hardly|negative)\b", raw, re.I):
        g("shake", 2.0)
    if re.search(r"\b(yes|yeah|yep|indeed|exactly|absolutely|of course|agreed|i agree|certainly|precisely|without a doubt|you bet)\b", raw, re.I):
        g("nod", 2.0)
    if re.search(r"\b(ha(?:ha)+|hehe+|lol|laugh|hilarious|comedy|giggle|chuckle|funny)\b", raw, re.I):
        g("laugh", 2.4)
    if re.search(r"\b(wow|whoa|unbelievable|no way|what a|goodness|gracious|impossible|surprise|shocked|my stars|dear me)\b", raw, re.I):
        g("surprise", 2.1)
    if re.search(r"\b(guitar|riff|strum|shred|rock and roll|rock 'n' roll|encore|let'?s rock|play us|play me|melody|chord|anthem)\b", raw, re.I):
        g("guitar", 2.0)
    if gesture == "none" and len(re.findall(r"[A-Za-z']+", raw)) > 5:
        gesture = "talk"
    return {"mood": mood, "gesture": gesture, "intensity": round(min(1.0, 0.55 + best * 0.22), 3)}


def resolve_cues(text: str, mood: str | None = None, gesture: str | None = None) -> dict[str, Any]:
    h = heuristic_cues(text)
    return {
        "mood": mood if mood in MOODS else h["mood"],
        "gesture": gesture if gesture in GESTURES else h["gesture"],
        "intensity": h["intensity"],
    }


def clean_reply(text: str, character_id: str) -> tuple[str, dict[str, Any]]:
    raw = str(text or "").strip()
    # Strip code fences / wrapping quotes a model may add.
    raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw).strip()
    cleaned, mood, gesture = extract_cue_tag(raw)
    # Remove a leading "Name:" label (but not ordinary dialogue colons).
    names = [CHARACTERS[character_id]["name"], CHARACTERS[character_id]["short"], "Marshall Lee", "Marshall", "Prince Gumball", "Prince"]
    for n in names:
        cleaned = re.sub(rf"^\s*{re.escape(n)}\s*:\s*", "", cleaned, flags=re.I)
    if len(cleaned) >= 2 and cleaned[0] in "\"'" and cleaned[-1] == cleaned[0]:
        cleaned = cleaned[1:-1].strip()
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = cleaned[:900]
    return cleaned, resolve_cues(cleaned, mood, gesture)


# ---------------------------------------------------------------------------
# Providers
# ---------------------------------------------------------------------------

class ProviderError(Exception):
    def __init__(self, message: str, *, status: int | None = None, retry_after: float | None = None, provider: str = ""):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after
        self.provider = provider


HEALTH: dict[str, dict[str, Any]] = {}


def note_health(provider: str, ok: bool, detail: str = "", retry_after: float | None = None) -> None:
    entry = HEALTH.setdefault(provider, {})
    entry["lastAttempt"] = time.time()
    entry["ok"] = ok
    entry["detail"] = detail[:400]
    if ok:
        entry["lastOk"] = time.time()
        entry["cooldownUntil"] = 0
    elif retry_after:
        entry["cooldownUntil"] = time.time() + max(0.0, float(retry_after))


def _retry_after_from(body: str, headers: Any = None) -> float | None:
    if headers is not None:
        try:
            ra = headers.get("Retry-After")
            if ra:
                return float(ra)
        except Exception:
            pass
    try:
        data = json.loads(body)
        err = data.get("error", data) if isinstance(data, dict) else {}
        for key in ("retry_after", "retryAfter"):
            if key in err:
                return float(err[key])
        m = re.search(r"retry in (\d+)\s*(seconds?|s)\b", str(err.get("message", "")), re.I)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return None


def _http_json(url: str, payload: dict[str, Any] | None, headers: dict[str, str] | None = None,
               timeout: float = DEFAULT_TIMEOUT, provider: str = "", method: str | None = None) -> Any:
    hdrs = {"Accept": "application/json", "User-Agent": USER_AGENT}
    hdrs.update(headers or {})
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")
        except Exception:
            pass
        ra = _retry_after_from(body, exc.headers)
        # Keep provider error text short and readable.
        msg = body.strip().replace("\n", " ")[:280]
        raise ProviderError(f"HTTP {exc.code}: {msg}", status=exc.code, retry_after=ra, provider=provider) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ProviderError(f"network error: {str(exc)[:200]}", provider=provider) from None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


class Provider:
    id = "base"
    model = ""

    def complete(self, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
        raise NotImplementedError


class OpenAICompatibleProvider(Provider):
    def __init__(self, *, id: str = "openai", base_url: str, api_key: str, model: str, env_prefix: str = "OPENAI"):
        self.id = id
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.env_prefix = env_prefix

    def complete(self, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, *messages],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = _http_json(url, payload, headers, timeout=env_float(self.env_prefix + "_TIMEOUT", DEFAULT_TIMEOUT), provider=self.id)
        try:
            content = data["choices"][0]["message"]["content"]
        except Exception:
            raise ProviderError(f"unexpected response shape: {str(data)[:180]}", provider=self.id) from None
        if isinstance(content, list):  # some gateways return content parts
            content = "".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
        if not str(content or "").strip():
            raise ProviderError("empty completion", provider=self.id)
        return str(content).strip()


class PollinationsProvider(Provider):
    """Anonymous Pollinations text endpoint. No key. Free tier is rate limited
    (currently ~1 reply / 45 s per network), GET is the reliable method."""
    id = "pollinations"

    def __init__(self):
        self.base = env("POLLINATIONS_URL", "https://text.pollinations.ai").rstrip("/")
        # Scout verified GET with model=openai (the /models catalog calls the
        # anonymous entry "openai-fast"; we try the verified alias first and
        # fall back to the catalog name on an invalid-model error).
        self.model = env("POLLINATIONS_MODEL", "openai")
        self.referrer = env("POLLINATIONS_REFERRER", "midnight-duet.local")
        self.timeout = env_float("POLLINATIONS_TIMEOUT", DEFAULT_TIMEOUT)
        self.prefer_get = env("POLLINATIONS_METHOD", "GET").upper() != "POST"
        self.max_wait = env_float("POLLINATIONS_MAX_WAIT", 4.0)

    def _headers(self) -> dict[str, str]:
        return {"Referer": f"https://{self.referrer}/", "Origin": f"https://{self.referrer}"}

    def _handle_cooldown(self, exc: ProviderError) -> None:
        if exc.status in (402, 429) and exc.retry_after:
            health = HEALTH.setdefault(self.id, {})
            health["cooldownUntil"] = time.time() + exc.retry_after

    def _wait_if_short(self) -> None:
        health = HEALTH.get(self.id, {})
        cooldown = float(health.get("cooldownUntil") or 0) - time.time()
        if cooldown > 0 and cooldown <= self.max_wait:
            time.sleep(cooldown + 0.4)

    def _get(self, system: str, messages: list[dict[str, str]], max_tokens: int, temperature: float) -> str:
        lines: list[str] = []
        for m in messages:
            prefix = "Host" if m["role"] == "user" else "You"
            lines.append(f"{prefix}: {m['content']}")
        prompt = "\n\n".join(lines).strip() or "Say hello to the studio."
        if len(prompt) > 1500:
            prompt = "..." + prompt[-1500:]
        # GET has no dependable `system` parameter, so fold the system prompt
        # into the prompt text. Keep the whole URL comfortably below ~7 KB.
        system_trim = system[:3300]
        combined = f"SYSTEM INSTRUCTIONS (follow these):\n{system_trim}\n\nCONVERSATION:\n{prompt}\n\nReply now as the character, following the system instructions and cue-tag format."
        params = {"model": self.model, "referrer": self.referrer, "temperature": str(temperature)}
        last: ProviderError | None = None
        models = [self.model]
        if self.model == "openai":
            models.append("openai-fast")
        for model in models:
            q = dict(params, model=model)
            url = f"{self.base}/{urllib.parse.quote(combined, safe='')}?" + urllib.parse.urlencode(q)
            req = urllib.request.Request(url, headers={**self._headers(), "Accept": "text/plain", "User-Agent": USER_AGENT}, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", "replace")
                last = None
                break
            except urllib.error.HTTPError as exc:
                body = ""
                try:
                    body = exc.read().decode("utf-8", "replace")
                except Exception:
                    pass
                err = ProviderError(f"HTTP {exc.code}: {body.strip()[:240]}", status=exc.code, retry_after=_retry_after_from(body, exc.headers), provider=self.id)
                self._handle_cooldown(err)
                last = err
                if exc.code in (402, 429) or "model" not in body.lower():
                    raise err from None
                continue
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                raise ProviderError(f"network error: {str(exc)[:180]}", provider=self.id) from None
        if last is not None:
            raise last
        raw = raw if "raw" in locals() else ""
        text = raw.strip()
        if text.startswith("{") or text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict) and parsed.get("error"):
                    raise ProviderError(str(parsed["error"])[:240], provider=self.id, retry_after=_retry_after_from(text))
                if isinstance(parsed, dict) and isinstance(parsed.get("choices"), list):
                    return str(parsed["choices"][0]["message"]["content"]).strip()
            except json.JSONDecodeError:
                pass
        if not text:
            raise ProviderError("empty response", provider=self.id)
        return text

    def _post(self, system: str, messages: list[dict[str, str]], max_tokens: int, temperature: float) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, *messages],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "referrer": self.referrer,
            "stream": False,
        }
        data = _http_json(self.base + "/openai", payload, self._headers(), timeout=self.timeout, provider=self.id)
        try:
            content = data["choices"][0]["message"]["content"]
        except Exception:
            raise ProviderError(f"unexpected response shape: {str(data)[:180]}", provider=self.id) from None
        if not str(content or "").strip():
            raise ProviderError("empty completion", provider=self.id)
        return str(content).strip()

    def complete(self, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
        self._wait_if_short()
        order = [self._get, self._post] if self.prefer_get else [self._post, self._get]
        last: ProviderError | None = None
        for fn in order:
            try:
                try:
                    return fn(system, messages, max_tokens, temperature)
                except ProviderError as exc:
                    # A 402/429 cooldown applies to every method; retrying the other wastes the window.
                    if exc.status in (402, 429):
                        raise
                    raise
            except ProviderError as exc:
                last = exc
                continue
        assert last is not None
        raise last


class LLM7Provider(OpenAICompatibleProvider):
    def __init__(self):
        super().__init__(
            id="llm7",
            base_url=env("LLM7_BASE_URL", "https://api.llm7.io/v1"),
            api_key=env("LLM7_API_KEY"),
            model=env("LLM7_MODEL", "gpt-oss:20b"),
            env_prefix="LLM7",
        )
        self._key_optional = not bool(self.api_key)

    def complete(self, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = {"model": self.model, "messages": [{"role": "system", "content": system}, *messages], "max_tokens": max_tokens, "temperature": temperature, "stream": False}
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        try:
            data = _http_json(url, payload, headers, timeout=env_float("LLM7_TIMEOUT", 25), provider=self.id)
        except ProviderError as exc:
            if exc.status == 429:
                note_health(self.id, False, str(exc), exc.retry_after or 60)
            raise
        try:
            content = data["choices"][0]["message"]["content"]
        except Exception:
            raise ProviderError(f"unexpected response shape: {str(data)[:180]}", provider=self.id) from None
        if not str(content or "").strip():
            raise ProviderError("empty completion", provider=self.id)
        return str(content).strip()


def provider_chain(preferred: str | None = None) -> list[Provider]:
    choice = (preferred or env("CHAT_PROVIDER", "auto")).lower()
    openai_key = env("OPENAI_API_KEY")
    openai = None
    if openai_key or choice in ("openai", "openai-compatible", "custom"):
        openai = OpenAICompatibleProvider(
            base_url=env("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            api_key=openai_key,
            model=env("OPENAI_MODEL", "gpt-4o-mini"),
            env_prefix="OPENAI",
        )
    poll = PollinationsProvider()
    llm7 = LLM7Provider() if (env("LLM7_ENABLE") == "1" or env("LLM7_API_KEY")) else None
    offline = OfflineProvider()

    if choice in ("offline", "local"):
        return [offline]
    if choice in ("pollinations",):
        return [poll, offline]
    if choice in ("llm7",):
        return ([llm7] if llm7 else []) + [offline]
    if choice in ("openai", "openai-compatible", "custom"):
        return ([openai] if openai else []) + [offline]
    # auto
    chain: list[Provider] = []
    if openai and openai.api_key:
        chain.append(openai)
    chain.append(poll)
    if llm7:
        chain.append(llm7)
    chain.append(offline)
    return chain


# ---------------------------------------------------------------------------
# Offline understudy: clearly labelled, rule-based, context-aware. Not an LLM.
# ---------------------------------------------------------------------------

STOPWORDS = set("""a an the and or but if then than that this these those is are am was were be been being do does did have has had will would could should can may might must i you he she it we they me him her us them my your his its our their mine yours what which who whom whose when where why how of to in on at by for with about from as into like through over after before between under again further once here there all any both each few more most other some such no nor not only own same so too very just don't cant can't won't im i'm you're youre it's thats what's lets let's please tell say said really quite well oh hey hi hello yeah yes okay ok""".split())


def keywords(text: str, limit: int = 3) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", str(text or ""))
    picked: list[str] = []
    for w in words:
        low = w.lower().strip("'")
        if low in STOPWORDS or low.endswith("ing") and len(low) < 5:
            continue
        if low not in [p.lower() for p in picked]:
            picked.append(w if w.lower() != "i" else w)
        if len(picked) >= limit:
            break
    return picked


def _topic_phrase(text: str) -> str:
    kws = keywords(text, 3)
    if not kws:
        return "that"
    if len(kws) == 1:
        return kws[0]
    return f"{kws[0]} and {kws[-1]}"


def _quoted_fragment(text: str, limit: int = 56) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip().strip('"')
    if len(s) <= limit:
        return s
    cut = s[:limit]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut + "…"


def offline_reply(character_id: str, messages: list[dict[str, str]], *, mode: str = "solo", partner_context: str = "", seed: str = "") -> str:
    """Rule-based local understudy. Always surfaced with provider=offline-understudy."""
    last_user = ""
    last_other = ""
    for m in reversed(messages):
        if m.get("role") == "user" and not last_user:
            last_user = m.get("content", "")
        if m.get("role") == "assistant" and last_other:
            pass
    # Messages from the other character are encoded as user lines: 'Sunghoon says: "..."'
    other_lines = [m["content"] for m in messages if m.get("role") == "user" and re.match(r"^(Jay|Sunghoon) says:", m.get("content", ""))]
    plain_user = [m["content"] for m in messages if m.get("role") == "user" and not re.match(r"^(Jay|Sunghoon) says:", m.get("content", ""))]
    if other_lines:
        last_other = re.sub(r"^(Jay|Sunghoon) says:\s*\"?|\"?$", "", other_lines[-1]).strip()
    if plain_user:
        last_user = plain_user[-1]
    elif partner_context and "host just said" in partner_context:
        last_user = partner_context.split("said:", 1)[-1].strip().strip('"')
    elif mode == "group" and not last_user:
        last_user = partner_context

    rng = random.Random(hashlib.sha256((seed + character_id + last_user + last_other).encode()).hexdigest()[:16])
    text = last_user.strip()
    low = text.lower()
    kws = keywords(text, 3)
    topic = _topic_phrase(text)
    is_question = "?" in text or bool(re.match(r"^(what|why|how|who|where|when|which|do|does|did|can|could|would|will|are|is|should|have)\b", low))
    greeting = bool(re.search(r"\b(hi|hello|hey|good (morning|evening|afternoon)|howdy|greetings)\b", low))
    compliment = bool(re.search(r"\b(love|adore|best|amazing|awesome|handsome|cool|gorgeous|fantastic|brilliant|favorite|favourite)\b", low))
    invitation = bool(re.search(r"\b(let'?s|shall we|would you|will you|come on|dance|sing|play|date|walk|run away|duet|plan)\b", low))
    dispute = bool(re.search(r"\b(settle|debate|better|worse|vs\.?|versus|who has|who is|argue)\b", low))
    other_short = "Sunghoon" if character_id == "jay" else "Jay"
    other_cap = "Prince Gumball" if character_id == "jay" else "Marshall Lee"
    reaction = ""
    if last_other:
        frag = _quoted_fragment(last_other, 44)
        reaction = rng.choice([
            f"{other_short} says “{frag}” — bold words from someone wearing that much velvet.",
            f"“{frag},” {other_short}? Careful, you almost sounded sincere.",
            f"I heard {other_short} declare “{frag}.” Cute theory. Allow me to improve it.",
            f"{other_short}, “{frag}” is a lovely opening argument. Here's the encore.",
            f"“{frag}” — oh, {other_short}, you make my case for me.",
        ]) if character_id == "jay" else rng.choice([
            f"{other_short} just called it “{frag}.” Charming, as always, if a little under-rehearsed.",
            f"“{frag},” {other_short}? I shall pretend that was a compliment and raise you one better idea.",
            f"I heard “{frag}” from {other_short}. A dramatic entrance, as usual. Let me tidy the logic.",
            f"{other_short}, “{frag}” is delightfully chaotic. Fortunately, I brought a plan.",
            f"“{frag}” — you see, {other_short}? Even your chaos has excellent taste.",
        ])

    if character_id == "jay":
        if greeting:
            line = rng.choice([
                f"Hey, night owl. Pull up a coffin — {other_short} and I were just about to make the studio a little louder.",
                "Well, look who wandered into the velvet hour. I saved you the good seat, right by the amplifiers.",
                f"Hey there. You're just in time — {other_short} was about to pretend he isn't impressed by me.",
            ])
        elif compliment:
            line = rng.choice([
                f"Careful, you'll make my fangs blush. I like {topic} almost as much as I like a captive audience.",
                f"Flattery? For me? Keep it coming — it pairs beautifully with {topic}.",
                f"You clearly have impeccable taste. {kws[0].capitalize() if kws else 'That'} is practically my love language.",
            ])
        elif dispute:
            line = rng.choice([
                f"No contest: better hair is clearly a vampire's birthright. Though {kws[-1] if kws else 'style'} is a matter of taste, and mine is flawless.",
                f"I'll settle it with one riff. If the chandelier shakes, I win. If it doesn't, {other_short} can have this round.",
            ])
        elif invitation:
            line = rng.choice([
                f"You had me at “{_quoted_fragment(text, 40)}.” I'll bring the guitar; you bring the questionable decisions.",
                f"Finally, somebody with a sense of occasion. Let's make {topic} the opening number and worry about consequences after the encore.",
            ])
        elif is_question:
            line = rng.choice([
                f"Ah, {topic}. The short answer is yes, with style. The long answer involves a guitar solo and at least one bad pun.",
                f"Here's my honest take on {topic}: it's half trouble, half magic, and I'm told those are my best qualities.",
                f"You're asking the right vampire. My verdict on {topic}: worth the risk, especially with {other_short} around to look scandalized.",
            ])
        elif reaction:
            line = reaction
        else:
            line = rng.choice([
                f"Mm, {topic}. You've got my attention — and coming from an immortal with a short attention span, that's saying something.",
                f"Now that's a thought worth a riff. {kws[0].capitalize() if kws else 'That'} might have to become a song title.",
                f"I'll raise you one better: {topic}, but louder and with more eyeliner. And that's my final answer.",
            ])
        if last_other and not reaction.startswith("") and is_question and not dispute:
            pass
    else:
        if greeting:
            line = rng.choice([
                "Good evening. Do mind the crown — it's heavier than it looks, and rather more charming than I am.",
                f"Hello, darling. {other_short} is already being dramatic, so you'll find the bar for decorum is pleasantly low tonight.",
                "Welcome to the velvet hour. I've arranged the lighting, the tea, and a safe distance from whatever Jay is planning.",
            ])
        elif compliment:
            line = rng.choice([
                f"Oh, do go on. {kws[0].capitalize() if kws else 'That'} happens to be one of my very favorite subjects.",
                f"How perceptive of you. I knew there was a reason I liked you — and it wasn't only my excellent taste in {topic}.",
                f"You're too kind. I'd curtsey, but I'd hate to outshine the crown.",
            ])
        elif dispute:
            line = rng.choice([
                f"Let's be civilized: I have the better hair, and {other_short} has the better sound system. A fair division of assets, no?",
                f"I refuse to debate {topic} in a room with this many soft shadows. Though if pressed: poise wins, and I'm nothing if not composed.",
            ])
        elif invitation:
            line = rng.choice([
                f"What a thoroughly charming proposal. I accept, with two conditions: proper tea, and {other_short} is not allowed to touch the playlist.",
                f"“{_quoted_fragment(text, 40)}” — I'll admit, that deserves a plan. I'll handle the arrangements; you bring the nerve.",
            ])
        elif is_question:
            line = rng.choice([
                f"Regarding {topic}: I've given it considerable thought, which is rather more than most people do. My conclusion is 'yes, with proper ceremony.'",
                f"A fine question. I'd say {topic} depends entirely on presentation — and presentation, thankfully, is my specialty.",
                f"Let's examine {topic} calmly, as one does. On balance it's quite sensible, provided nobody lets {other_short} near the volume knob.",
            ])
        elif reaction:
            line = reaction
        else:
            line = rng.choice([
                f"My thoughts on {topic}? Elegant, slightly wicked, and best served before midnight. Rather like me.",
                f"{topic.capitalize()} — now there's a subject fit for a proper discussion. I do hope you have several hours.",
                f"I'll confess, {topic} is more interesting than my afternoon correspondence. A dangerously high compliment.",
            ])
    return line, {"mood": "playful" if character_id == "jay" else "happy", "gesture": "talk"}


class OfflineProvider(Provider):
    id = "offline-understudy"
    model = "local-understudy-rules"

    def complete(self, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
        raise NotImplementedError("OfflineProvider is invoked through offline_reply()")


def offline_duet(turns: int, topic: str, opener: str | None, partner_context: str, seed: str) -> list[dict[str, Any]]:
    first = opener if opener in ORDER else "jay"
    other = "sunghoon" if first == "jay" else "jay"
    lines: list[dict[str, Any]] = []
    topic_text = topic.strip() or "what makes a midnight unforgettable"
    history: list[dict[str, str]] = []
    for i in range(turns):
        cid = first if i % 2 == 0 else other
        msgs: list[dict[str, str]] = []
        if i == 0:
            msgs.append({"role": "user", "content": topic_text})
        else:
            prev = history[-1]
            msgs.append({"role": "user", "content": f"{topic_text}"})
            msgs.append({"role": "user", "content": f"{CHARACTERS[prev['speaker']]['short']} says: \"{prev['text']}\""})
        reply, cues = offline_reply(cid, msgs, mode="duet", seed=seed + str(i))
        # Force sharper reactions in offline duets: prefix the partner's name occasionally.
        if i > 0 and not any(n in reply for n in ("Jay", "Sunghoon")):
            nxt = CHARACTERS[history[-1]["speaker"]]["short"]
            reply = f"{nxt}, " + reply[0].lower() + reply[1:]
        entry = {"characterId": cid, "reply": reply, "cues": cues}
        lines.append(entry)
        history.append({"speaker": cid, "text": reply})
    return lines


# ---------------------------------------------------------------------------
# High-level calls
# ---------------------------------------------------------------------------

def _call_provider(provider: Provider, system: str, messages: list[dict[str, str]], *, max_tokens: int, temperature: float) -> str:
    if isinstance(provider, OfflineProvider):
        raise ProviderError("offline provider does not generate", provider=provider.id)
    return provider.complete(system, messages, max_tokens=max_tokens, temperature=temperature)


def _failure_notice(errors: list[tuple[str, str]], cooldown: float | None) -> str:
    if cooldown and cooldown > 0:
        return f"Free AI endpoint cooling down ({int(round(cooldown))}s). This line came from the local Offline Understudy."
    if errors:
        short = "; ".join(f"{p}: {d[:90]}" for p, d in errors)
        return f"Generative providers unavailable ({short}). This line came from the local Offline Understudy."
    return "This line came from the local Offline Understudy."


def _cooldown_remaining() -> float:
    best = 0.0
    for info in HEALTH.values():
        best = max(best, float(info.get("cooldownUntil") or 0) - time.time())
    return max(0.0, best)


def do_chat(payload: dict[str, Any]) -> dict[str, Any]:
    cid = str(payload.get("characterId") or "").lower()
    if cid not in CHARACTERS:
        raise ValueError("Unknown characterId (expected 'jay' or 'sunghoon')")
    raw_messages = payload.get("messages")
    if not isinstance(raw_messages, list):
        raise ValueError("messages must be a list")
    messages: list[dict[str, str]] = []
    for m in raw_messages[-24:]:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant"):
            continue
        content = str(m.get("content") or "").strip()
        if content:
            messages.append({"role": m["role"], "content": content[:1600]})
    if not messages:
        raise ValueError("messages must contain at least one user or assistant message")
    mode = "group" if str(payload.get("mode")) == "group" else "solo"
    partner_context = str(payload.get("partnerContext") or "")[:400]
    system = build_system_prompt(cid, mode=mode, partner_context=partner_context)
    max_tokens = env_int("CHAT_MAX_TOKENS", 170)
    temperature = env_float("CHAT_TEMPERATURE", 0.88)
    started = time.time()
    errors: list[tuple[str, str]] = []
    cooldown = 0.0
    for provider in provider_chain():
        if isinstance(provider, OfflineProvider):
            break
        # Skip pollinations entirely while it is known to be cooling down for
        # longer than our tolerance; report the remaining seconds to the UI.
        if provider.id == "pollinations":
            info = HEALTH.get("pollinations", {})
            remaining = float(info.get("cooldownUntil") or 0) - time.time()
            if remaining > env_float("POLLINATIONS_MAX_WAIT", 4.0):
                cooldown = max(cooldown, remaining)
                errors.append((provider.id, f"rate limited; retry in {int(remaining)}s"))
                continue
        try:
            raw = provider.complete(system, messages, max_tokens=max_tokens, temperature=temperature)
            reply, cues = clean_reply(raw, cid)
            if not reply:
                raise ProviderError("empty reply after cleanup", provider=provider.id)
            note_health(provider.id, True, "ok")
            return {
                "ok": True, "reply": reply, "cues": cues,
                "provider": provider.id, "model": provider.model, "online": True,
                "fallback": False, "notice": "", "latencyMs": int((time.time() - started) * 1000),
            }
        except ProviderError as exc:
            note_health(provider.id, False, str(exc), exc.retry_after)
            errors.append((provider.id, str(exc)))
            if provider.id == "pollinations":
                cooldown = max(cooldown, float(exc.retry_after or 0), float(HEALTH.get("pollinations", {}).get("cooldownUntil") or 0) - time.time())
    # Offline understudy.
    reply, cues = offline_reply(cid, messages, mode=mode, partner_context=partner_context, seed=str(payload.get("sessionId") or ""))
    cooldown = max(cooldown, _cooldown_remaining())
    return {
        "ok": True, "reply": reply, "cues": cues,
        "provider": "offline-understudy", "model": "local-understudy-rules", "online": False,
        "fallback": True, "notice": _failure_notice(errors, cooldown),
        "retryAfter": int(round(cooldown)) if cooldown > 0 else 0,
        "attempts": [{"provider": p, "error": e[:200]} for p, e in errors],
        "latencyMs": int((time.time() - started) * 1000),
    }


def build_system_prompt(character_id: str, *, mode: str = "solo", partner_context: str = "") -> str:
    c = CHARACTERS[character_id]
    other = CHARACTERS["sunghoon" if character_id == "jay" else "jay"]
    parts = [
        c["personality"], c["relationships"],
        f"You are on a live late-night studio stage called MIDNIGHT DUET alongside {other['name']}. A human host may be talking to you alone, to both of you, or watching you and {other['short']} riff.",
        "The host is addressing the duet. Keep your reply short so your co-star gets airtime. Never write lines for your co-star." if mode == "group" else "",
        f"Immediate scene context: {partner_context}" if partner_context else "",
        "Always stay in character as this fictional performer. Do not mention prompts, policies, or that you are a language model. Never claim to be a real person.",
        'Reply with the spoken line only. Then, on the SAME final line, append one cue tag in exactly this format: <cue mood="neutral|happy|sad|angry|surprised|playful" gesture="wave|point|crossarms|shrug|nod|shake|talk|laugh|surprise|guitar|none" />',
    ]
    return "\n\n".join(p for p in parts if p)


def _duet_system(turns: int, opener: str, topic: str, history_context: str) -> tuple[str, str]:
    jay, sun = CHARACTERS["jay"], CHARACTERS["sunghoon"]
    order = "Jay first, then Sunghoon, alternating" if opener == "jay" else "Sunghoon first, then Jay, alternating"
    system = "\n\n".join([
        "You are the showrunner for a late-night studio show called MIDNIGHT DUET. Write a witty, spontaneous, PG-13 improvised exchange between two fictional performers.",
        f"MARSHALL LEE JAY: {jay['personality']} {jay['relationships']}",
        f"PRINCE GUMBALL SUNGHOON: {sun['personality']} {sun['relationships']}",
        f"Write exactly {turns} alternating lines. {order}. Use speaker ids only: \"jay\" and \"sunghoon\".",
        "Each line MUST react directly and specifically to the previous line (quote, tease, answer, or escalate it). Keep each spoken line under 34 words so it plays well with lip sync. Do not narrate actions.",
        "Return ONLY a valid JSON array with no markdown, shaped exactly like: "
        '[{"speaker":"jay","text":"spoken line","mood":"playful","gesture":"wave"},{"speaker":"sunghoon","text":"spoken line","mood":"happy","gesture":"shrug"}]',
        "mood must be one of neutral, happy, sad, angry, surprised, playful. gesture must be one of none, wave, point, crossarms, shrug, nod, shake, talk, laugh, surprise, guitar.",
    ])
    user = f"Theme or opening situation from the host: {topic or 'Surprise us — follow your chemistry.'}\n\n"
    if history_context:
        user += f"Recent studio transcript to respect: {history_context}\n\n"
    user += f"Start with {CHARACTERS[opener]['name']}. Write {turns} lines of sharp, charming back-and-forth now."
    return system, user


def _parse_duet(raw: str, turns: int, opener: str) -> list[dict[str, Any]]:
    text = str(raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.I)
    text = re.sub(r"\s*```$", "", text)
    items: list[Any] | None = None
    # Try direct JSON, then first array substring.
    candidates = [text]
    start, end = text.find("["), text.rfind("]")
    if start >= 0 and end > start:
        candidates.append(text[start:end + 1])
    for cand in candidates:
        try:
            parsed = json.loads(cand, strict=False)
            if isinstance(parsed, dict):
                parsed = parsed.get("lines") or parsed.get("script") or parsed.get("dialogue")
            if isinstance(parsed, list):
                items = parsed
                break
        except Exception:
            continue
    lines: list[dict[str, Any]] = []
    if items:
        for it in items:
            if not isinstance(it, dict):
                continue
            sp = str(it.get("speaker") or it.get("character") or it.get("characterId") or "").lower()
            if "sunghoon" in sp or "gumball" in sp or sp == "prince":
                cid = "sunghoon"
            elif "jay" in sp or "marshall" in sp or sp == "vamp":
                cid = "jay"
            else:
                continue
            spoken = str(it.get("text") or it.get("line") or it.get("reply") or "").strip()
            spoken, tag_mood, tag_gesture = extract_cue_tag(spoken)
            if not spoken:
                continue
            mood = str(it.get("mood") or tag_mood or "").lower()
            gesture = GESTURE_SYNONYMS.get(re.sub(r"[_-]", "", str(it.get("gesture") or tag_gesture or "").lower()))
            cues = resolve_cues(spoken, mood, gesture)
            lines.append({"characterId": cid, "raw": spoken, "cues": cues})
    if len(lines) < 2:
        # Fallback: parse "Jay: ..." / "Sunghoon: ..." script lines.
        alt: list[dict[str, Any]] = []
        for m in re.finditer(r"(?im)^\s*(?:\*\*)?(jay|marshall(?: lee)?(?: jay)?|sunghoon|prince gumball(?: sunghoon)?)(?:\*\*)?\s*[:\-]\s*(.+?)\s*$", text):
            cid = "jay" if m.group(1).lower().startswith(("jay", "marshall")) else "sunghoon"
            spoken, tag_mood, tag_gesture = extract_cue_tag(m.group(2).strip().strip('"'))
            if spoken:
                alt.append({"characterId": cid, "raw": spoken, "cues": resolve_cues(spoken, tag_mood, tag_gesture)})
        if len(alt) >= len(lines):
            lines = alt
    if len(lines) < 2:
        raise ProviderError("could not parse a duet script from provider output")
    # Enforce alternating speakers, starting with requested opener, and turn count.
    other = "sunghoon" if opener == "jay" else "jay"
    result: list[dict[str, Any]] = []
    for i in range(min(turns, max(2, len(lines)))):
        line = lines[i] if i < len(lines) else lines[-1]
        expected = opener if i % 2 == 0 else other
        cid = line["characterId"]
        # If the model drifted, repair the role so playback stays a duet.
        if cid != expected and i < len(lines):
            cid = expected
        spoken = line["raw"]
        spoken, tag_mood, tag_gesture = extract_cue_tag(spoken)
        spoken = re.sub(r"^\s*(Jay|Sunghoon|Marshall(?: Lee(?: Jay)?)?|Prince(?: Gumball(?: Sunghoon)?)?)\s*:\s*", "", spoken, flags=re.I).strip().strip('"')
        spoken = re.sub(r"\s+", " ", spoken)[:800]
        if not spoken:
            continue
        result.append({"characterId": cid, "reply": spoken, "cues": line["cues"]})
    if len(result) < 2:
        raise ProviderError("duet script had fewer than two usable lines")
    return result[:turns]


def do_duet(payload: dict[str, Any]) -> dict[str, Any]:
    turns = max(2, min(6, int(payload.get("turns") or 4)))
    topic = str(payload.get("topic") or "").strip()[:600]
    opener = str(payload.get("opener") or "jay").lower()
    if opener not in ORDER:
        opener = "jay"
    partner_context = str(payload.get("partnerContext") or "")[:300]
    history = payload.get("history") or []
    history_context = ""
    if isinstance(history, list):
        bits = []
        for h in history[-6:]:
            if isinstance(h, dict) and h.get("text"):
                bits.append(f"{h.get('speaker', 'host')}: {str(h['text'])[:180]}")
        history_context = " | ".join(bits)[:900]
    if not topic and partner_context:
        topic = f"Pick up from this moment: {partner_context}"
    system, user = _duet_system(turns, opener, topic, history_context)
    messages = [{"role": "user", "content": user}]
    max_tokens = min(1100, env_int("DUET_MAX_TOKENS", 240 + 130 * turns))
    temperature = env_float("CHAT_TEMPERATURE", 0.9)
    started = time.time()
    errors: list[tuple[str, str]] = []
    cooldown = 0.0
    for provider in provider_chain():
        if isinstance(provider, OfflineProvider):
            break
        if provider.id == "pollinations":
            info = HEALTH.get("pollinations", {})
            remaining = float(info.get("cooldownUntil") or 0) - time.time()
            if remaining > env_float("POLLINATIONS_MAX_WAIT", 4.0):
                cooldown = max(cooldown, remaining)
                errors.append((provider.id, f"rate limited; retry in {int(remaining)}s"))
                continue
        try:
            raw = provider.complete(system, messages, max_tokens=max_tokens, temperature=temperature)
            lines = _parse_duet(raw, turns, opener)
            note_health(provider.id, True, "ok")
            return {
                "ok": True, "lines": lines, "opener": opener, "turns": len(lines),
                "provider": provider.id, "model": provider.model, "online": True,
                "fallback": False, "notice": "", "latencyMs": int((time.time() - started) * 1000),
            }
        except ProviderError as exc:
            note_health(provider.id, False, str(exc), exc.retry_after)
            errors.append((provider.id, str(exc)))
            if provider.id == "pollinations":
                cooldown = max(cooldown, float(exc.retry_after or 0), float(HEALTH.get("pollinations", {}).get("cooldownUntil") or 0) - time.time())
    seed = str(payload.get("sessionId") or "")
    lines = offline_duet(turns, topic, opener, partner_context, seed)
    cooldown = max(cooldown, _cooldown_remaining())
    return {
        "ok": True, "lines": lines, "opener": opener, "turns": len(lines),
        "provider": "offline-understudy", "model": "local-understudy-rules", "online": False,
        "fallback": True, "notice": _failure_notice(errors, cooldown),
        "retryAfter": int(round(cooldown)) if cooldown > 0 else 0,
        "attempts": [{"provider": p, "error": e[:200]} for p, e in errors],
        "latencyMs": int((time.time() - started) * 1000),
    }


def health_snapshot() -> dict[str, Any]:
    chain = []
    for p in provider_chain():
        chain.append({"id": p.id, "model": getattr(p, "model", ""), "online": not isinstance(p, OfflineProvider)})
    return {"providers": chain, "health": HEALTH, "cooldownRemaining": int(round(_cooldown_remaining()))}
