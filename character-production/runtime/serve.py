#!/usr/bin/env python3
"""MIDNIGHT DUET runtime server — Python standard library only.

Static file server + small JSON API:
  GET  /api/health    provider / TTS / model diagnostics
  GET  /api/config    public character + voice + provider info (never secrets)
  POST /api/chat      one in-character reply (OpenAI-compatible -> Pollinations -> offline understudy)
  POST /api/duet      one-call, alternating multi-line scene for "Let them talk"
  POST /api/tts       edge-tts MP3 (base64) + word-boundary timings
  POST /api/tts/clear optional: not exposed (cache lives in .cache/tts)

Usage:  python serve.py            (defaults to http://127.0.0.1:8791)
        PORT=8792 python serve.py
"""
from __future__ import annotations

import json
import mimetypes
import os
import socket
import sys
import time
import traceback
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from server import ai as ai_engine  # noqa: E402
from server import speech as speech_engine  # noqa: E402

APP_NAME = "midnight-duet-runtime"
APP_VERSION = "1.0.0"
MAX_BODY_BYTES = 300_000

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".map": "application/json; charset=utf-8",
    ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json",
    ".bin": "application/octet-stream",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".ttf": "font/ttf",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".otf": "font/otf",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
}
mimetypes.add_type("font/ttf", ".ttf")
mimetypes.add_type("model/gltf-binary", ".glb")


def load_dotenv(path: Path) -> None:
    """Tiny .env loader (KEY=VALUE, # comments). Existing env wins."""
    if not path.exists():
        return
    try:
        for line in path.read_text("utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
    except Exception as exc:
        print(f"[env] could not read .env: {exc}", file=sys.stderr)


def public_config() -> dict[str, Any]:
    characters = {}
    for cid, c in ai_engine.CHARACTERS.items():
        characters[cid] = {
            "id": cid, "name": c["name"], "shortName": c["short"], "title": c["title"],
            "voice": {"engine": "edge-tts", "voice": c["voice"], "rate": c["rate"], "pitch": c["pitch"]},
        }
    return {
        "app": APP_NAME, "version": APP_VERSION,
        "tts": {"engine": "edge-tts", "fallback": "speechSynthesis", "cache": speech_engine.cache_stats()},
        "characters": characters,
    }


def health_payload() -> dict[str, Any]:
    chain = ai_engine.health_snapshot()
    models = {}
    for name in ("jay.glb", "sunghoon.glb"):
        p = BASE_DIR / "assets" / "models" / name
        models[name] = {"exists": p.exists(), "bytes": p.stat().st_size if p.exists() else 0, "mtime": p.stat().st_mtime if p.exists() else 0}
    edge_ok = (BASE_DIR / "server_lib" / "edge_tts").exists()
    return {
        "ok": True, "app": APP_NAME, "version": APP_VERSION, "time": time.time(),
        "providers": chain["providers"], "providerHealth": chain["health"],
        "cooldownRemaining": chain["cooldownRemaining"],
        "tts": {"engine": "edge-tts", "installed": edge_ok, "fallback": "speechSynthesis", "cache": speech_engine.cache_stats()},
        "models": models,
    }


class StudioHandler(BaseHTTPRequestHandler):
    server_version = "MidnightDuet/1.0"
    protocol_version = "HTTP/1.1"

    # ---- helpers ---------------------------------------------------------
    def _headers(self, status: int, content_type: str, length: int, extra: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        try:
            self._headers(status, "application/json; charset=utf-8", len(body))
            if self.command != "HEAD":
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _send_error_json(self, status: int, message: str, **extra: Any) -> None:
        self._send_json(status, {"ok": False, "error": message, **extra})

    def _read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ValueError("Invalid Content-Length")
        if length <= 0:
            raise ValueError("Request body is required")
        if length > MAX_BODY_BYTES:
            raise ValueError("Request body too large")
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            raise ValueError("Request body must be valid JSON")
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object")
        return data

    # ---- routing ---------------------------------------------------------
    def do_OPTIONS(self) -> None:  # noqa: N802
        self._headers(HTTPStatus.NO_CONTENT, "text/plain", 0, {"Allow": "GET, HEAD, POST, OPTIONS"})

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        if path == "/api/health":
            self._send_json(200, health_payload())
            return
        if path == "/api/config":
            self._send_json(200, public_config())
            return
        if path.startswith("/api/"):
            self._send_error_json(404, "Unknown API endpoint")
            return
        self._serve_static(path)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        if path not in ("/api/chat", "/api/duet", "/api/tts"):
            self._send_error_json(404, "Unknown API endpoint")
            return
        try:
            payload = self._read_json()
            if path == "/api/chat":
                result = ai_engine.do_chat(payload)
            elif path == "/api/duet":
                result = ai_engine.do_duet(payload)
            else:
                result = speech_engine.synthesize(str(payload.get("characterId") or ""), str(payload.get("text") or ""))
                # TTS failure is a soft failure: the browser falls back to speechSynthesis.
                if not result.get("ok"):
                    self._send_json(503, result)
                    return
            self._send_json(200, result)
        except ValueError as exc:
            self._send_error_json(400, str(exc))
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception as exc:  # keep the stage alive, log details server-side
            traceback.print_exc()
            self._send_error_json(500, f"Server error: {type(exc).__name__}: {str(exc)[:160]}")

    def _serve_static(self, raw_path: str) -> None:
        try:
            decoded = urllib.parse.unquote(raw_path)
            if "\x00" in decoded:
                raise ValueError("bad path")
            rel = decoded.lstrip("/")
            if not rel:
                rel = "index.html"
            target = (BASE_DIR / rel).resolve()
            # Path traversal guard: never serve outside runtime/ or dotfiles
            # (server_lib, .cache, .env, server sources stay private).
            try:
                rel_to_base = target.relative_to(BASE_DIR)
            except ValueError:
                self._send_error_json(403, "Forbidden")
                return
            parts = rel_to_base.parts
            if not parts or any(p.startswith(".") for p in parts) or parts[0] in ("server", "server_lib", "tests", "qa"):
                self._send_error_json(403, "Forbidden")
                return
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                self._send_error_json(404, "Not found")
                return
            size = target.stat().st_size
            ctype = MIME_TYPES.get(target.suffix.lower()) or mimetypes.guess_type(str(target))[0] or "application/octet-stream"
            self._headers(200, ctype, size)
            if self.command == "HEAD":
                return
            with target.open("rb") as fh:
                while True:
                    chunk = fh.read(64 * 1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except OSError:
            self._send_error_json(404, "Not found")

    def log_message(self, fmt: str, *args: Any) -> None:  # concise one-line access log
        sys.stderr.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def find_free_port_safe(host: str, port: int) -> None:
    """Refuse to trample an existing server on the requested port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        if sock.connect_ex((host, port)) == 0:
            raise SystemExit(
                f"Port {port} on {host} is already in use. Pick another PORT (e.g. PORT=8792) — "
                "not stopping the existing service."
            )


def main() -> None:
    load_dotenv(BASE_DIR / ".env")
    host = os.environ.get("HOST", "127.0.0.1").strip() or "127.0.0.1"
    try:
        port = int(os.environ.get("PORT", "8791"))
    except ValueError:
        port = 8791
    find_free_port_safe(host, port)
    server = StudioServer((host, port), StudioHandler)
    shown_host = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    print(f"MIDNIGHT DUET runtime v{APP_VERSION}")
    print(f"  Local URL : http://{shown_host}:{port}/")
    print(f"  Static    : {BASE_DIR}")
    chain = " -> ".join(p.id for p in ai_engine.provider_chain())
    print(f"  AI chain  : {chain}")
    print(f"  TTS       : edge-tts ({'installed' if (BASE_DIR / 'server_lib' / 'edge_tts').exists() else 'missing; browser speechSynthesis fallback'})")
    print("  Stop with Ctrl+C (or terminate the managed job).")
    try:
        server.serve_forever(poll_interval=0.35)
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
