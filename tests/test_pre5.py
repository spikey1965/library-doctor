# Tests for 0.4.6-pre5 (busy databases, Jellyfin/Emby names in logs and notifications, locked items).
# Run inside a throwaway Library Doctor container (see tests/README.md):
#   docker cp tests/test_pre5.py ld:/tmp/t.py && docker exec -e LD_CONFIG=/tmp/p5cfg ld python3 /tmp/t.py
import os, sys, json, shutil, sqlite3, threading, time, io, contextlib, http.server
shutil.rmtree("/tmp/p5cfg", ignore_errors=True); os.makedirs("/tmp/p5cfg/servers/sX")
sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)

# ---- busy database: ro_rows waits and retries ---------------------------------------------------------------
other = "/tmp/p5cfg/servers/sX/ldoctor.db"
oc = sqlite3.connect(other); oc.executescript("""CREATE TABLE issues (id TEXT PRIMARY KEY, chk TEXT, detail TEXT);
CREATE TABLE ignored (id TEXT PRIMARY KEY, until TEXT);
INSERT INTO issues VALUES ('a','meta','{"kind":"unmatched","rk":"5"}'); INSERT INTO ignored VALUES ('a', NULL);"""); oc.commit(); oc.close()
def hold(sec):
    w = sqlite3.connect(other, timeout=1, isolation_level=None); w.execute("BEGIN EXCLUSIVE"); time.sleep(sec); w.execute("COMMIT"); w.close()
t = threading.Thread(target=hold, args=(3,)); t.start(); time.sleep(0.3)
t0 = time.time(); rows = L.ro_rows(other, "SELECT id FROM issues", timeout=1); waited = time.time() - t0; t.join()
chk("ro_rows waits for a locked database and then reads it (%.1fs)" % waited, rows == [("a",)] and waited >= 2)
try: L.ro_rows("/tmp/p5cfg/nope/none.db", "SELECT 1"); chk("missing database raises (not retried forever)", False)
except sqlite3.OperationalError: chk("missing database raises (not retried forever)", True)

# ---- _shared_keys keeps the last good list while a database stays busy ----------------------------------------
L._other_dbs = lambda: [other]
L.card_keys = lambda chk_, det: {"%s|%s" % (chk_, det.get("rk"))}
L._SHARED.update(at=0, keys=set(), last={})
first = L._shared_keys(); chk("Ignores of the other server read", first == {"meta|5"})
real = L.ro_rows
L.ro_rows = lambda *a, **k: (_ for _ in ()).throw(sqlite3.OperationalError("database is locked"))
L._SHARED["at"] = 0
buf = io.StringIO()
with contextlib.redirect_stdout(buf): again = L._shared_keys()
chk("still busy: last good Ignores kept", again == {"meta|5"})
chk("still busy: log says so", "last good read" in buf.getvalue())
L.ro_rows = real

# ---- names: log lines and notifications from a Jellyfin/Emby server --------------------------------------------
L.S.clear(); L.S.update({"plex": {"kind": "jellyfin", "url": "http://127.0.0.1:18096", "token": "t"}})
chk("ms_words: Plex checked -> Jellyfin checked", L.ms_words("Plex checked: all 2 season posters show now.") == "Jellyfin checked: all 2 season posters show now.")
buf = io.StringIO()
with contextlib.redirect_stdout(buf): L.event("fix", "Plex checked: the year is 2001 now.")
chk("event log line says Jellyfin", "Jellyfin checked" in buf.getvalue() and "Plex checked" not in buf.getvalue())
sent = []
L.notify_channels = lambda: [("gotify", {})]
L.notify_one = lambda k, e, title, message, *a, **kw: (sent.append(message), {"ok": True})[1]
L.notify("Library Doctor", "Plex still lists it twice.")
chk("notification text says Jellyfin", sent == ["Jellyfin still lists it twice."])
L.S["plex"]["kind"] = "plex"; sent.clear(); L.notify("Library Doctor", "Plex still lists it twice.")
chk("Plex server: notification unchanged", sent == ["Plex still lists it twice."])

# ---- locked items: fake Jellyfin -------------------------------------------------------------------------------
LOCK = {"locked1": True, "open1": False}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/Users/admin/Items/"):
            sid = self.path.rsplit("/", 1)[1].split("?")[0]
            if sid not in LOCK: self.send_response(404); self.end_headers(); return
            b = json.dumps({"Id": sid, "LockData": LOCK[sid]}).encode()
        elif self.path.startswith("/Users"):
            b = json.dumps([{"Id": "viewer", "Policy": {"IsAdministrator": False}}, {"Id": "admin", "Policy": {"IsAdministrator": True}}]).encode()
        else: self.send_response(404); self.end_headers(); return
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
srv = http.server.HTTPServer(("127.0.0.1", 18096), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
L.S["plex"] = {"kind": "jellyfin", "url": "http://127.0.0.1:18096", "token": "t"}; L._JF_ADMIN.clear()
rk_l, rk_o, rk_x = L.ms_rk("locked1"), L.ms_rk("open1"), L.ms_rk("gone1")
chk("locked item -> ms_locked True (admin user found)", L.ms_locked(rk_l) is True and L._JF_ADMIN.get("http://127.0.0.1:18096") == "admin")
chk("unlocked item -> False", L.ms_locked(rk_o) is False)
chk("lookup error -> False (card still shows)", L.ms_locked(rk_x) is False)
show = {"ratingKey": rk_l, "title": "FIFA World Cup", "guid": "local://locked1"}
chk("show_meta: locked unmatched show -> no card", L.show_meta(show, [], "Sports", "9", True, {}, [], {}, {}) == [])
show2 = {"ratingKey": rk_o, "title": "Some Show", "guid": "local://open1"}
cards = L.show_meta(show2, [], "TV", "9", True, {}, [], {}, {})
chk("show_meta: unlocked unmatched show -> unmatched card", len(cards) == 1 and cards[0]["detail"]["kind"] == "unmatched")
film = {"ratingKey": rk_l, "title": "X", "year": 2000, "guid": "local://locked1"}
chk("movie_meta: locked unmatched film -> no card", L.movie_meta(film, "Movies", "1", True, {}, [], {}) == [])
srv.shutdown()
L.S["plex"] = {"kind": "plex", "url": "http://127.0.0.1:1", "token": "t"}
chk("Plex: ms_locked never asks (False)", L.ms_locked(rk_l) is False)

print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
