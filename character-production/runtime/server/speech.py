"""Edge-TTS synthesis with word-boundary timings and an on-disk cache.

Voices are Microsoft neural synthetic voices configured per fictional character
in server/ai.py. No voice cloning or real-person imitation is involved.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from .ai import CHARACTERS, env, env_float

BASE_DIR = Path(__file__).resolve().parent.parent
SERVER_LIB = BASE_DIR / "server_lib"
CACHE_DIR = BASE_DIR / ".cache" / "tts"
CACHE_VERSION = 2


def _load_edge_tts():
    import sys

    if str(SERVER_LIB) not in sys.path:
        sys.path.insert(0, str(SERVER_LIB))
    try:
        import edge_tts  # type: ignore

        return edge_tts
    except Exception as exc:  # pragma: no cover - depends on optional install
        raise RuntimeError(f"edge-tts is not installed in server_lib ({exc})") from exc


async def _synth(text: str, voice: str, rate: str, pitch: str, volume: str, timeout: float) -> tuple[bytes, list[dict[str, Any]]]:
    edge_tts = _load_edge_tts()
    audio = bytearray()
    boundaries: list[dict[str, Any]] = []
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary")

    async def collect() -> None:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                # edge-tts reports 100-nanosecond ticks.
                offset = float(chunk.get("offset") or 0) / 10000.0
                duration = float(chunk.get("duration") or 0) / 10000.0
                boundaries.append({
                    "text": str(chunk.get("text") or ""),
                    "offsetMs": round(offset, 1),
                    "durationMs": round(max(duration, 20.0), 1),
                })

    await asyncio.wait_for(collect(), timeout=timeout)
    if not audio:
        raise RuntimeError("TTS service returned no audio")
    return bytes(audio), boundaries


def synthesize(character_id: str, text: str, *, allow_override: bool = False) -> dict[str, Any]:
    c = CHARACTERS.get(character_id)
    if not c:
        raise ValueError("Unknown characterId (expected 'jay' or 'sunghoon')")
    text = str(text or "").strip()
    if not text:
        raise ValueError("text is required")
    if len(text) > 900:
        text = text[:900]
    voice = c["voice"]
    rate = c["rate"]
    pitch = c["pitch"]
    volume = c["volume"]
    # Voice is always selected server-side from the fictional character bible.
    assert not allow_override

    key_src = json.dumps([CACHE_VERSION, voice, rate, pitch, volume, text], separators=(",", ":"))
    key = hashlib.sha256(key_src.encode("utf-8")).hexdigest()[:32]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{key}.json"
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text("utf-8"))
            if cached.get("ok") and cached.get("audio"):
                cached["cached"] = True
                cached["latencyMs"] = 0
                return cached
        except Exception:
            pass

    started = time.time()
    try:
        audio, boundaries = asyncio.run(
            _synth(text, voice, rate, pitch, volume, env_float("TTS_TIMEOUT", 25.0))
        )
    except Exception as exc:
        return {
            "ok": False, "engine": "edge-tts", "voice": voice,
            "error": f"{type(exc).__name__}: {str(exc)[:240]}",
            "fallback": "speechSynthesis", "latencyMs": int((time.time() - started) * 1000),
        }

    duration_ms = 0.0
    for b in boundaries:
        duration_ms = max(duration_ms, b["offsetMs"] + b["durationMs"])
    if duration_ms <= 0:
        # MP3 at 24 kHz mono, 48 kbps -> 6 kB/s; good enough for fallback timing.
        duration_ms = max(700.0, len(audio) / 6000.0 * 1000.0)
    duration_ms = duration_ms + 180.0
    result = {
        "ok": True,
        "engine": "edge-tts",
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "mime": "audio/mpeg",
        "audio": "data:audio/mpeg;base64," + base64.b64encode(audio).decode("ascii"),
        "audioBytes": len(audio),
        "boundaries": boundaries,
        "durationMs": round(duration_ms, 1),
        "cached": False,
        "latencyMs": int((time.time() - started) * 1000),
    }
    try:
        tmp = cache_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, ensure_ascii=False), "utf-8")
        tmp.replace(cache_file)
    except Exception:
        pass
    return result


def cache_stats() -> dict[str, Any]:
    files = list(CACHE_DIR.glob("*.json")) if CACHE_DIR.exists() else []
    return {"entries": len(files), "bytes": sum(f.stat().st_size for f in files)}
