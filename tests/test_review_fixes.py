# Tests for the 0.4.6 security review fixes. Run inside a throwaway Library Doctor container (see tests/README.md):
#   docker exec -e LD_CONFIG=/tmp/rcfg -e LD_MEDIA_ROOT=/tmp/media ld python3 /tmp/t.py
import os, sys, json, shutil, urllib.request, urllib.error, socket
for d in ("/tmp/media", "/tmp/rcfg"): shutil.rmtree(d, ignore_errors=True)
os.makedirs("/tmp/media/downloads/good"); os.makedirs("/tmp/media/movies/Film (2020)"); os.makedirs("/tmp/media/.recycle")
os.makedirs("/tmp/media/movies/.rb"); os.makedirs("/tmp/rcfg")
open("/tmp/media/downloads/good/a.mkv", "w").write("x"); open("/tmp/media/movies/Film (2020)/f.mkv", "w").write("x")
os.symlink("/tmp/media/movies", "/tmp/media/downloads/sneaky")
sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
# finding 2: download paths
chk("download inside ok", L._download_path("/tmp/media/downloads/good") == "/tmp/media/downloads/good")
chk("download ../ refused", L._download_path("/tmp/media/downloads/../movies") is None)
chk("download symlink to library refused", L._download_path("/tmp/media/downloads/sneaky") is None)
chk("downloads folder itself refused", L._download_path("/tmp/media/downloads") is None)
chk("_trash_tree refuses ../", "aren't under" in L._trash_tree("/tmp/media/downloads/../movies", "t", "r", "x"))
chk("library untouched", os.path.exists("/tmp/media/movies/Film (2020)/f.mkv"))
# finding 3: the incomplete mover is its own function again
chk("_trash_incomplete exists (3 args)", L._trash_incomplete.__code__.co_argcount == 3 and L._trash_tree.__code__.co_argcount == 4)
# finding 1: recycle bins
L.S.clear(); L.S.update({"arrs": [{"name": "Radarr", "kind": "radarr", "url": "http://x", "key": "k"}]})
def fake_arr(bin_path):
    def f(a, path, *x, **k):
        if path == "/config/mediamanagement": return {"recycleBin": bin_path, "recycleBinCleanupDays": 7}
        if path == "/rootfolder": return [{"path": "/tmp/media/movies"}]
        return {}
    return f
L.plex = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no plex"))
for b, want in (("/tmp/media/movies", False), ("/tmp/media/movies/.rb", False), ("/tmp/media", False), ("/tmp/media/.recycle", True)):
    L.arr = fake_arr(b); L._RB["at"] = 0
    got = [x["root"] for x in L.recycle_bins() if x["arr"].get("kind") != "qbm"]
    chk("recycle bin %s %s" % (b, "used" if want else "refused"), bool(got) == want)
def broken(a, path, *x, **k): raise RuntimeError("down")
L.arr = broken; L._RB["at"] = 0
chk("recycle bin skipped when root folders unknown", not [x for x in L.recycle_bins() if x["arr"].get("kind") != "qbm"])
# finding 2b: Put back only into the media folder
with L.db() as c:
    c.execute("INSERT INTO trash (issue_id, title, src, dst, size, reason, moved_at) VALUES ('x','t','/etc/evil','/tmp/media/.library-doctor-trash/e',1,'r','2026-01-01')")
    tid = c.execute("SELECT max(id) FROM trash").fetchone()[0]
chk("Put back outside media refused", "doesn't point inside" in (L.restore(tid).get("error") or ""))
# finding 4/5
chk("seeders forced to a number", L._int_or_none("<img src=x>") is None and L._int_or_none("12") == 12)
card = L._health_card("Radarr", "health", "warning", "msg", "javascript:alert(1)", "http://radarr", "health")
chk("javascript: wiki link dropped", not any("javascript" in (l.get("url") or "") for l in card.get("links", [])))
card = L._health_card("Radarr", "health", "warning", "msg", "https://wiki.servarr.com/x", "http://radarr", "health")
chk("https wiki link kept", any(l.get("url") == "https://wiki.servarr.com/x" for l in card.get("links", [])))
# finding 6
L.ALLOWED_HOSTS.clear(); L.AUTH_ON = False
chk("auth off: evil.box refused", not L.host_ok("evil.box") and L.host_ok("nas.lan"))
# finding 8
L._FAILS.clear(); import time
for i in range(60): L._fail("10.0.0.%d" % (i % 6))
chk("flood: guessing address locked", L._locked("10.0.0.1"))
chk("flood: owner's clean address not locked", not L._locked("192.168.1.50"))
# finding 9
L.S.clear(); L.S.update({"gotify": {"url": "http://gotify.lan", "token": "SECRET"}, "arrs": [{"name": "Radarr", "kind": "radarr", "url": "http://radarr.lan:7878", "key": "K1"}]})
chk("saved token reused for same address", L._with_secrets("gotify", {"url": "http://gotify.lan/"}).get("token") == "SECRET")
chk("saved token NOT sent to a new address", not L._with_secrets("gotify", {"url": "http://evil.example.com"}).get("token"))
chk("saved arr key NOT sent to a new address", not L._with_secrets("arrs", {"_i": 0, "name": "Radarr", "kind": "radarr", "url": "http://evil:7878"}).get("key"))
# finding 11 (against the running server)
def raw(req):
    s = socket.create_connection(("127.0.0.1", int(os.environ.get("TP", "8790"))), timeout=10); s.sendall(req.encode()); r = s.recv(200).decode(errors="replace"); s.close(); return r
chk("negative Content-Length -> 400", " 400 " in raw("POST /api/login HTTP/1.1\r\nHost: localhost\r\nX-LD: 1\r\nContent-Length: -1\r\n\r\n").split("\r\n")[0] + " ")
chk("JSON list body -> 400", " 400 " in raw('POST /api/login HTTP/1.1\r\nHost: localhost\r\nX-LD: 1\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n[]').split("\r\n")[0] + " ")
print("ALL PASS" if ok else "SOME FAILED")
