"""One-time import of solves that players saved in their browser by the old site.
POST /api/migrate {"player": "...", "ids": ["web01", ...]}
These were verified by the old flag checker, but the browser can't prove it, so this is
trust-based. Set LEGACY_IMPORT=off in Vercel once everyone has moved over."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(__file__))
import _db

IDS = {"web01", "crypto01", "forensics01", "pwn01", "misc01",
       "osint01", "osint02", "osint03", "osint04"}


class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if os.environ.get("LEGACY_IMPORT", "on").lower() == "off":
            return self._send(403, {"ok": False, "error": "import is closed"})
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 2048)
            data = json.loads(self.rfile.read(n) or b"{}")
            player = _db.clean_name(data.get("player"))
            ids = sorted({str(i) for i in (data.get("ids") or [])} & IDS)
        except Exception:
            return self._send(400, {"ok": False, "error": "bad request"})
        if not player:
            return self._send(400, {"ok": False, "error": "bad name"})
        try:
            _db.record_solves(player, ids)
        except Exception as e:
            print("import failed:", e, file=sys.stderr)
            return self._send(500, {"ok": False, "error": "could not save"})
        return self._send(200, {"ok": True, "imported": len(ids)})

    def do_GET(self):
        self._send(405, {"ok": False, "error": "use POST"})
