"""Sample HTTP server used by examples and tests."""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


class SampleHandler(BaseHTTPRequestHandler):
    server_version = "ApiContractLabSample/0.1"

    def do_GET(self) -> None:
        if self.path == "/health":
            self._json(200, {"ok": True, "service": "sample-api"})
        elif self.path == "/users/1":
            self._json(200, {"id": 1, "name": "Ada Lovelace", "roles": ["admin", "maintainer"]})
        else:
            self._json(404, {"error": "not_found", "path": self.path})

    def do_POST(self) -> None:
        if self.path != "/echo":
            self._json(404, {"error": "not_found", "path": self.path})
            return
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            payload: Any = json.loads(raw)
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid_json"})
            return
        self._json(201, {"received": payload, "message": "echo created"})

    def log_message(self, format: str, *args: object) -> None:
        return

    def _json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(host: str = "127.0.0.1", port: int = 18080) -> None:
    server = ThreadingHTTPServer((host, port), SampleHandler)
    actual_host, actual_port = server.server_address
    print(f"Sample API server listening on http://{actual_host}:{actual_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run API Contract Lab sample HTTP server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18080)
    args = parser.parse_args(argv)
    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
