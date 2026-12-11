# Run inside a throwaway Library Doctor container (dev app mounted over /app/ldoctor.py):
#   docker exec -i -e LD_CONFIG=/tmp/g8 ld sh -c "mkdir -p /tmp/g8; python3 -" < tests/test_g8.py
# G8: the deep check drops to fewer ffmpeg threads when memory is short instead of skipping; skips only below the 1-thread need.
import sys; sys.path.insert(0, "/app"); import ldoctor as L, tempfile, os
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
MB = 1048576
f = tempfile.NamedTemporaryFile(suffix=".mkv", delete=False); f.write(b"x" * 1000); f.close()
class Ran(Exception): pass
seen = {}
def fake_popen(cmd, **k): seen["threads"] = int(cmd[cmd.index("-threads") + 1]); raise Ran()
L.subprocess.Popen = fake_popen; L.time.sleep = lambda s: None; L.DEEP_THREADS = 4
def run(free_mb, height):
    seen.clear(); L._mem_free = lambda: None if free_mb is None else free_mb * MB; L._deep_probe = lambda p: (60.0, height)
    try: r = L.deep_check_file(f.name, "manual")
    except Ran: return ("ran", seen["threads"])
    return (r or {}).get("status"), None
chk("needs: 4K 1/2/4 threads = 250/280/340 MB", [L._quick_need(2160, t) // MB for t in (1, 2, 4)] == [250, 280, 340])
chk("4K, 1000 MB free -> 4 threads", run(1000, 2160) == ("ran", 4))
chk("4K, 300 MB free -> 2 threads", run(300, 2160) == ("ran", 2))
chk("4K, 260 MB free -> 1 thread", run(260, 2160) == ("ran", 1))
r = run(200, 2160); chk("4K, 200 MB free -> skipped %r" % (r,), r == ("skip", None))
with L.db() as c: row = c.execute("SELECT status, msg FROM deep WHERE path=?", (f.name,)).fetchone()
chk("skip saved with 250 MB in the message", row and row[0] == "skip" and "about 250 MB" in row[1])
chk("1080p, 200 MB free -> 4 threads", run(200, 1080) == ("ran", 4))
chk("no memory limit -> 4 threads", run(None, 2160) == ("ran", 4))
L.DEEP_THREADS = 1; chk("1-CPU server, 4K 260 MB -> 1 thread", run(260, 2160) == ("ran", 1))
os.unlink(f.name); print("ALL PASS" if ok else "SOME FAILED")
