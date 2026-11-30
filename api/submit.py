"""Flag checker. Real flags live only in Vercel environment variables
(FLAG_WEB01, FLAG_CRYPTO01, ...). Nothing secret is stored in this repo."""
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler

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
        except Exception:
            return self._send(400, {"ok": False, "error": "bad request"})
        if cid not in IDS:
            return self._send(400, {"ok": False, "error": "unknown challenge"})
        expected = os.environ.get("FLAG_" + cid.upper(), "").strip()
        if not expected:
            return self._send(503, {"ok": False, "error": "this challenge is not set up yet"})
        ok = hmac.compare_digest(flag.encode(), expected.encode())
        return self._send(200, {"ok": ok})

    def do_GET(self):
        self._send(405, {"ok": False, "error": "use POST"})
