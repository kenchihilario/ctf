"""Tiny Supabase (PostgREST) helper using only the standard library.
Env vars (set in Vercel):
  SUPABASE_URL         e.g. https://xxxx.supabase.co
  SUPABASE_SECRET_KEY  the *secret* key (server only, never put it in public/)
"""
import json
import os
import re
import urllib.error
import urllib.request

DEFAULT_URL = "https://ifoznyhipzgncbgbxjxq.supabase.co"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _\-.]{1,23}$")


def clean_name(raw):
    """Return a trimmed player name, or None if it is not allowed."""
    name = re.sub(r"\s+", " ", str(raw or "")).strip()
    return name if NAME_RE.match(name) else None


def _base():
    return os.environ.get("SUPABASE_URL", DEFAULT_URL).rstrip("/")


def _headers(extra=None):
    key = os.environ.get("SUPABASE_SECRET_KEY", "").strip()
    if not key:
        raise RuntimeError("SUPABASE_SECRET_KEY is not set")
    h = {"apikey": key, "Content-Type": "application/json"}
    if key.startswith("eyJ"):  # legacy JWT-style service_role key
        h["Authorization"] = "Bearer " + key
    if extra:
        h.update(extra)
    return h


def _call(method, path, body=None, extra=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(_base() + "/rest/v1/" + path, data=data,
                                 method=method, headers=_headers(extra))
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            raw = r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise RuntimeError("supabase %s: %s" % (e.code, e.read()[:200]))


def record_solve(player, challenge_id):
    """Save a solve. Solving the same challenge again is ignored."""
    _call("POST", "solves?on_conflict=player_key,challenge_id",
          {"player": player, "player_key": player.lower(), "challenge_id": challenge_id},
          {"Prefer": "resolution=ignore-duplicates,return=minimal"})


def record_solves(player, challenge_ids):
    """Save several solves at once (used by the one-time import)."""
    rows = [{"player": player, "player_key": player.lower(), "challenge_id": c} for c in challenge_ids]
    if rows:
        _call("POST", "solves?on_conflict=player_key,challenge_id", rows,
              {"Prefer": "resolution=ignore-duplicates,return=minimal"})


def all_solves():
    """Every solve, oldest first. Pages through PostgREST's 1000-row limit."""
    rows, start = [], 0
    while start < 20000:
        page = _call("GET", "solves?select=player,player_key,challenge_id,solved_at&order=solved_at.asc",
                     extra={"Range-Unit": "items", "Range": "%d-%d" % (start, start + 999)})
        rows.extend(page or [])
        if not page or len(page) < 1000:
            break
        start += 1000
    return rows


def player_solves(player):
    q = "solves?select=challenge_id&player_key=eq." + urllib.request.quote(player.lower(), safe="")
    return [r["challenge_id"] for r in (_call("GET", q) or [])]
