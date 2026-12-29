#!/usr/bin/env python3
"""Read-only pure-stdlib HTTP preview server for colabfold-chronicle docs/."""

from __future__ import annotations

import argparse
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from chron_common import CHRON_ROOT

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".xml": "application/atom+xml; charset=utf-8",
    ".rss": "application/rss+xml; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".svg": "image/svg+xml",
}


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class ChronicleDocsHandler(SimpleHTTPRequestHandler):
    """Read-only GET/HEAD handler with UTF-8 MIME types and no-cache headers."""

    def guess_type(self, path: str) -> str:
        low = path.lower()
        if low.endswith("/sitemap.xml") or low == "sitemap.xml":
            return "application/xml; charset=utf-8"
        suffix = Path(low).suffix
        if suffix in MIME_TYPES:
            return MIME_TYPES[suffix]
        return super().guess_type(path)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def do_POST(self) -> None:
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED, "Read-only server")

    def do_PUT(self) -> None:
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED, "Read-only server")

    def do_DELETE(self) -> None:
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED, "Read-only server")

    def do_PATCH(self) -> None:
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED, "Read-only server")


def main() -> int:
    ap = argparse.ArgumentParser(description="Serve colabfold-chronicle docs/ (read-only)")
    ap.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    ap.add_argument("--port", type=int, default=8787, help="Bind port (default: 8787)")
    ap.add_argument("--dir", type=Path, default=CHRON_ROOT / "docs", help="Directory to serve")
    args = ap.parse_args()

    serve_dir = args.dir.resolve()
    if not serve_dir.is_dir():
        ap.error(f"directory does not exist: {serve_dir}")

    handler = partial(ChronicleDocsHandler, directory=str(serve_dir))
    server = ReusableThreadingHTTPServer((args.host, args.port), handler)
    print(f"Serving {serve_dir} on {args.host}:{args.port} (read-only GET/HEAD)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
