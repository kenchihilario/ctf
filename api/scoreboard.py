"""Public scoreboard data.
GET /api/scoreboard               -> ranked list of every player
GET /api/scoreboard?player=NAME   -> just that player's solved challenge ids"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(__file__))
import _db


class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj, cache="no-store"):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        try:
            if "player" in qs:
                name = _db.clean_name(qs["player"][0])
                if not name:
                    return self._send(400, {"error": "bad name"})
                return self._send(200, {"solved": _db.player_solves(name)})

            players = {}
            for r in _db.all_solves():  # oldest first, so the first row keeps the display name
                p = players.setdefault(r["player_key"], {
                    "player": r["player"], "solved": [], "last": r["solved_at"]})
                p["solved"].append({"id": r["challenge_id"], "at": r["solved_at"]})
                p["last"] = r["solved_at"]
            board = sorted(players.values(), key=lambda p: (-len(p["solved"]), p["last"]))
            for i, p in enumerate(board, 1):
                p["rank"] = i
                p["count"] = len(p["solved"])
            return self._send(200, {"players": board},
                              "public, s-maxage=5, stale-while-revalidate=30")
        except Exception as e:
            print("scoreboard error:", e, file=sys.stderr)
            return self._send(500, {"error": "scoreboard unavailable"})
