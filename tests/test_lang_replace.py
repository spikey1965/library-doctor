# Run inside the Library Doctor image: docker exec -i -e LD_CONFIG=/tmp/lcfg ld sh -c "mkdir -p /tmp/lcfg; python3 -" < tests/test_lang_replace.py
# v0.4.7: wrong-language Replace on TV episodes. The card's ref is {"kind": "episodes", "ids": [...]}; blocking the old
# release read ref["id"] and raised KeyError, so files were trashed but nothing was blocked and no search ran.
import sys, json
sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

calls = []
HIST = [  # Sonarr /history/series records (newest last)
    {"id": 1, "eventType": "grabbed", "episodeId": 6576, "downloadId": "DL-OLD"},
    {"id": 2, "eventType": "downloadFolderImported", "episodeId": 6576, "downloadId": "DL-OLD", "date": "2026-12-01", "data": {"importedPath": "/dl/old.mkv"}},
    {"id": 3, "eventType": "grabbed", "episodeId": 6576, "downloadId": "DL-GERMAN"},
    {"id": 4, "eventType": "downloadFolderImported", "episodeId": 6576, "downloadId": "DL-GERMAN", "date": "2026-12-07",
     "data": {"importedPath": "/dl/Top Gear (2002) - S11E05 - Episode 5 [HDTV-1080p][AC3 5.1][x264]-ATAX.mkv"}},
    {"id": 5, "eventType": "grabbed", "episodeId": 9999, "downloadId": "DL-OTHER-EP"},
    {"id": 6, "eventType": "downloadFolderImported", "episodeId": 9999, "downloadId": "DL-OTHER-EP", "date": "2026-12-08", "data": {"importedPath": "/dl/x.mkv"}},
    {"id": 7, "eventType": "grabbed", "episodeId": 6577, "downloadId": "DL-E06"},
    {"id": 8, "eventType": "downloadFolderImported", "episodeId": 6577, "downloadId": "DL-E06", "date": "2026-12-05", "data": {"importedPath": "/dl/renamed-since.mkv"}},
]
def fake_arr(a, path, data=None, method=None):
    calls.append((method or "GET", path, data))
    if path.startswith("/history/series"): return {"records": HIST}
    return {}
L.arr = fake_arr
L.time.sleep = lambda s: None
a = {"name": "Sonarr", "kind": "sonarr", "url": "http://192.0.2.1:8989", "key": "k"}
L.arr_by_name = lambda n: a
moved = ["/media/tv/Top Gear (2002) {tvdb-74608}/Season 11/Top Gear (2002) - S11E05 - Episode 5 [HDTV-1080p][AC3 5.1][x264]-ATAX.mkv"]

# 1. the exact ref shape of the Top Gear card
ref = {"arr": "Sonarr", "kind": "episodes", "series": 103, "ids": [6576]}
try: n = L._block_release(a, ref, moved); err = None
except Exception as e: n, err = None, e
chk("episodes ref: no KeyError (%r)" % err, err is None)
failed = [p for m, p, d in calls if p.startswith("/history/failed/")]
chk("blocks the German grab only (id 3): %s" % failed, failed == ["/history/failed/3"] and n == 1)

# 2. two episodes, one renamed since import -> per-episode fallback blocks both latest imports, never another episode
calls.clear()
ref2 = {"arr": "Sonarr", "kind": "episodes", "series": 103, "ids": [6576, 6577]}
n = L._block_release(a, ref2, ["/media/tv/nothing-matches.mkv"])
failed = sorted(p for m, p, d in calls if p.startswith("/history/failed/"))
chk("fallback: last import of each episode (3 and 7): %s" % failed, failed == ["/history/failed/3", "/history/failed/7"])

# 3. single-episode ref (File Health path) still works
calls.clear()
n = L._block_release(a, {"arr": "Sonarr", "kind": "episode", "id": 6576, "series": 103}, moved)
chk("single episode ref still blocks id 3", [p for m, p, d in calls if p.startswith("/history/failed/")] == ["/history/failed/3"])

# 4. the whole _lang_search: search runs and the Done row says so
with L.db() as c:
    did = c.execute("INSERT INTO done (issue_id, title, library, kept, moved, trash_ids, links, at, status, note, chk, ref) VALUES ('t','Top Gear S11E05','TV','','[]','[]','[]','x','checking','','health','{}')").lastrowid
calls.clear()
L._lang_search(did, ref, moved)
srch = [d for m, p, d in calls if p == "/command" and (d or {}).get("name") == "EpisodeSearch"]
chk("EpisodeSearch sent for [6576]: %s" % srch, srch == [{"name": "EpisodeSearch", "episodeIds": [6576]}])
with L.db() as c: st, note = c.execute("SELECT status, note FROM done WHERE id=?", (did,)).fetchone()
chk("done row waiting, mentions blocked: %s | %s" % (st, note[:60]), st == "waiting" and "blocked" in note)

# 5. a broken blocklist step must not stop the search
def boom(*x): raise KeyError("id")
L._lang_block = boom; calls.clear()
L._lang_search(did, ref, moved)
with L.db() as c: st, note = c.execute("SELECT status, note FROM done WHERE id=?", (did,)).fetchone()
chk("block failure: search still sent", any((d or {}).get("name") == "EpisodeSearch" for m, p, d in calls) and st == "waiting")

# 6. single-episode ref through _lang_search searches that episode (not an empty list)
L._lang_block = lambda *x: 0; calls.clear()
L._lang_search(did, {"arr": "Sonarr", "kind": "episode", "id": 6576, "series": 103}, moved)
srch = [d for m, p, d in calls if p == "/command" and (d or {}).get("name") == "EpisodeSearch"]
chk("single episode search ids [6576]: %s" % srch, srch == [{"name": "EpisodeSearch", "episodeIds": [6576]}])
print("ALL PASS" if ok else "SOME FAILED")
