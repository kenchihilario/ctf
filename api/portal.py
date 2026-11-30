"""Live PortalLogin target. Same logic as web01/app.py in the zip,
but the database is rebuilt in memory on every request (serverless-friendly).
The flag comes from the FLAG_WEB01 environment variable."""
import html
import os
import sqlite3
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PortalLogin</title>
<style>
body{{font-family:system-ui,sans-serif;background:#11141b;color:#e7e9ee;max-width:420px;margin:12vh auto;padding:0 1.25rem}}
input{{background:#171b24;border:1px solid #262c38;color:#e7e9ee;padding:.5rem .6rem;border-radius:4px;width:100%;margin:.25rem 0 .9rem;font:inherit}}
input[type=submit]{{background:#e2a73e;color:#11141b;border:0;cursor:pointer;width:auto;padding:.5rem 1.1rem}}
a{{color:#5fb8ab}} p.msg{{word-break:break-word}}
</style></head><body>
<h2>PortalLogin</h2>
<form method="POST">
Username: <input name="username" autocomplete="off"><br>
Password: <input name="password" type="password" autocomplete="off"><br>
<input type="submit" value="Login">
</form>
{message}
<p><a href="/">&larr; back to the challenges</a></p>
</body></html>"""


def build_db():
    con = sqlite3.connect(":memory:")
    cur = con.cursor()
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, is_admin INTEGER)")
    cur.execute("INSERT INTO users (username, password, is_admin) VALUES ('alice', 'hunter2', 0)")
    cur.execute("INSERT INTO users (username, password, is_admin) VALUES ('admin', ?, 1)", (os.urandom(8).hex(),))
    con.commit()
    return con


def login(username, password):
    message = ""
    con = build_db()
    cur = con.cursor()
    # Intentionally vulnerable: string-built query (classic SQLi target)
    query = "SELECT id, username, is_admin FROM users WHERE username = '%s' AND password = '%s'" % (username, password)
    try:
        cur.execute(query)
        row = cur.fetchone()
    except Exception as e:
        row = None
        message = "DB error: %s" % e
    con.close()
    if row:
        uid, uname, is_admin = row
        if is_admin:
            flag = os.environ.get("FLAG_WEB01", "flag{missing_env_flag}")
            message = "Welcome admin! %s" % flag
        else:
            message = "Welcome %s (not admin)" % uname
    elif not message:
        message = "Invalid credentials"
    return message


class handler(BaseHTTPRequestHandler):
    def _page(self, message=""):
        msg = '<p class="msg">%s</p>' % html.escape(message) if message else ""
        body = PAGE.format(message=msg).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._page()

    def do_POST(self):
        n = min(int(self.headers.get("Content-Length") or 0), 4096)
        form = parse_qs(self.rfile.read(n).decode("utf-8", "replace"), keep_blank_values=True)
        username = form.get("username", [""])[0]
        password = form.get("password", [""])[0]
        self._page(login(username, password))
