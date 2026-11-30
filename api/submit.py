"""Flag checker. Real flags live only in Vercel environment variables
(FLAG_WEB01, FLAG_CRYPTO01, ...). Nothing secret is stored in this repo."""
import hmac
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
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 2048)
            data = json.loads(self.rfile.read(n) or b"{}")
            cid = str(data.get("id", ""))
            flag = str(data.get("flag", "")).strip()
            player = _db.clean_name(data.get("player"))
        except Exception:
            return self._send(400, {"ok": False, "error": "bad request"})
        if cid not in IDS:
            return self._send(400, {"ok": False, "error": "unknown challenge"})
        if not player:
            return self._send(400, {"ok": False, "error": "Enter a name first (2-24 letters, numbers, spaces)."})
        expected = os.environ.get("FLAG_" + cid.upper(), "").strip()
        if not expected:
            return self._send(503, {"ok": False, "error": "this challenge is not set up yet"})
        ok = hmac.compare_digest(flag.encode(), expected.encode())
        if not ok:
            return self._send(200, {"ok": False})
        saved = True
        try:
            _db.record_solve(player, cid)
        except Exception as e:
            print("scoreboard save failed:", e, file=sys.stderr)
            saved = False
        return self._send(200, {"ok": True, "saved": saved})

    def do_GET(self):
        self._send(405, {"ok": False, "error": "use POST"})
