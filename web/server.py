#!/usr/bin/env python3
"""learnC local IDE server — plumbing only (scaffold).

Serves the page in ./static and forwards POST /build to build.build(), which YOU write.
Standard library only. Run:  python3 web/server.py   then open the URL it prints.

Safety rules this file enforces (do not remove):
  - listens on 127.0.0.1 only (not reachable from other machines)
  - random token per start; /build refuses requests without it
  - /build only accepts requests whose Origin is this server (other websites are refused)
  - request body capped at 64 KB
Running the compiler safely (no shell, temp folder, time/memory limits) is part of build.py: your job.
"""
from __future__ import annotations

import json
import secrets
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import build  # your module: build.build(code: str) -> dict

HOST, PORT = "127.0.0.1", 8765
STATIC = Path(__file__).resolve().parent / "static"
TOKEN = secrets.token_urlsafe(16)
ALLOWED_ORIGINS = {f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"}
MAX_BODY = 64 * 1024


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def log_message(self, fmt, *args):  # quieter console: one line per request
        print(f"{self.command} {self.path.split('?')[0]} -> {args[1] if len(args) > 1 else ''}")

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802 (http.server naming)
        if self.path != "/build":
            return self._json(HTTPStatus.NOT_FOUND, {"error": "unknown endpoint"})
        if self.headers.get("Origin") not in ALLOWED_ORIGINS:
            return self._json(HTTPStatus.FORBIDDEN, {"error": "origin not allowed"})
        if not secrets.compare_digest(self.headers.get("X-LearnC-Token", ""), TOKEN):
            return self._json(HTTPStatus.FORBIDDEN, {"error": "bad or missing token"})
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BODY:
            return self._json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "body must be 1 B to 64 KB"})
        try:
            code = json.loads(self.rfile.read(length))["code"]
            if not isinstance(code, str):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            return self._json(HTTPStatus.BAD_REQUEST, {"error": 'expected JSON {"code": "<C source>"}'})
        try:
            result = build.build(code)
        except NotImplementedError as e:
            return self._json(HTTPStatus.NOT_IMPLEMENTED, {"error": str(e) or "build() not written yet"})
        except Exception as e:  # show the learner what broke instead of a silent 500
            return self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(e).__name__}: {e}"})
        return self._json(HTTPStatus.OK, result)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"learnC IDE: http://{HOST}:{PORT}/#token={TOKEN}")
    print("Open that exact URL (the token is in it). Ctrl-C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
