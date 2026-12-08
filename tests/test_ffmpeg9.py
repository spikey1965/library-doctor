# Run inside the Library Doctor image: docker cp tests/test_ffmpeg9.py <container>:/tmp/t.py; docker exec -e LD_CONFIG=/tmp/cfg9 <container> sh -c "mkdir -p /tmp/cfg9; python3 /tmp/t.py"
# v0.4.7: ffmpeg 9 prints "Discarding stream metadata ..." for most MKVs; it must not count as damage, real errors still must,
# and results that notice spoiled in 0.4.6 are forgotten once and queued again.
import sys, json
sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

notices = [   # captured from ffmpeg 9.1 on real MKVs (quick-test command)
    "[out#0/null @ 0x7f0c] Discarding stream metadata 'BPS' because the stream is being re-encoded. Use '-keep_metadata BPS' to keep it.",
    "Discarding stream metadata 'DURATION' because the stream is being re-encoded. Use '-keep_metadata DURATION' to keep it.",
    "Discarding stream metadata '_STATISTICS_WRITING_APP' because the stream is being re-encoded. Use '-keep_metadata _STATISTICS_WRITING_APP' to keep it.",
]
for n in notices: chk("harmless: " + n[-60:], L.DEEP_HARMLESS.search(n))
real = ["[hevc @ 0x55] Invalid NAL unit size (1234 > 567).", "[h264 @ 0x55] error while decoding MB 12 34, bytestream -5",
        "[matroska,webm @ 0x55] Packet corrupt (stream = 0, dts = 1200).", "[aac @ 0x55] channel element 1.0 is not allocated",
        "[eac3 @ 0x55] error decoding the audio block"]
for r in real: chk("still an error: " + r[:50], not L.DEEP_HARMLESS.search(r))

# one-time recheck of results the notice spoiled
first_bad = json.dumps(["Discarding stream metadata 'BPS' because the stream is being re-encoded. Use '-keep_metadata BPS' to keep it."])
with L.db() as c:
    c.execute("DELETE FROM kv WHERE k='fix047_ffmpeg9'")
    for t in ("quick", "deep"):
        c.execute("DELETE FROM %s" % t); c.execute("DELETE FROM %s_queue" % t)
        rows = [("/media/a-spoiled-bad.mkv", "bad", first_bad), ("/media/b-spoiled-minor.mkv", "minor", first_bad),
                ("/media/c-real-bad.mkv", "bad", json.dumps(["Invalid NAL unit size (1234 > 567)."])),
                ("/media/d-ok-with-notice.mkv", "ok", first_bad)]
        for p, st, f in rows:
            c.execute("INSERT INTO %s (path, size, mtime, at, status, errors, got, dur, msg, how, first, secs) VALUES (?,1,1,'2026-12-08',?,70,30,3000,'x','import',?,4)" % t, (p, st, f))
L.init_db()
with L.db() as c:
    for t in ("quick", "deep"):
        left = {r[0] for r in c.execute("SELECT path FROM %s" % t)}
        queued = {r[0]: r[1] for r in c.execute("SELECT path, why FROM %s_queue" % t)}
        chk(t + ": spoiled bad + minor forgotten", "/media/a-spoiled-bad.mkv" not in left and "/media/b-spoiled-minor.mkv" not in left)
        chk(t + ": real damage + ok results kept", {"/media/c-real-bad.mkv", "/media/d-ok-with-notice.mkv"} <= left)
        chk(t + ": spoiled files queued as recheck", queued == {"/media/a-spoiled-bad.mkv": "recheck", "/media/b-spoiled-minor.mkv": "recheck"})
    flag = c.execute("SELECT v FROM kv WHERE k='fix047_ffmpeg9'").fetchone()
    chk("flag stored with count 4", flag and json.loads(flag[0]).get("rechecks") == 4)
    c.execute("INSERT INTO quick (path, size, mtime, at, status, errors, got, dur, msg, how, first, secs) VALUES ('/media/e-later.mkv',1,1,'x','bad',70,30,3000,'x','import',?,4)", (first_bad,))
L.init_db()
with L.db() as c:
    chk("runs only once (later row untouched)", c.execute("SELECT 1 FROM quick WHERE path='/media/e-later.mkv'").fetchone())
print("ALL PASS" if ok else "SOME FAILED")
