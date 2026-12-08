# Run inside the Library Doctor image: docker exec -i -e LD_CONFIG=/tmp/c49 ld sh -c "mkdir -p /tmp/c49; python3 -" < tests/test_049.py
# v0.4.9 wording/behaviour fixes found in app testing: Seerr report grammar (G1) and subtitle reports (G4), failed searches
# in the nightly message (H1), artwork gaps not counted as "keep coming back" (H2), indexer card title (H3), lists (F3),
# incomplete-folder paragraph after a per-item trash (F2), SABnzbd help link (F6). No network.
import sys, os, json
sys.path.insert(0, "/app"); import ldoctor as L
from datetime import datetime, timedelta
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
def has(fn): return hasattr(L, fn)

# ---- G1 + G4: Seerr report cards
os.makedirs("/tmp/m", exist_ok=True); f = "/tmp/m/film.mkv"; open(f, "wb").write(b"x" * 1000)
REPORTS = [{"id": n, "issueType": typ, "media": {"mediaType": "movie", "tmdbId": 1}, "comments": [{"message": "hi"}],
            "createdBy": {"displayName": "Ann"}, "createdAt": "2026-12-08T00:00:00Z"} for n, typ in ((1, 2), (2, 4), (3, 3), (4, 1))]
L.S["seerr"] = {"url": "http://192.0.2.5:5055", "key": "k"}
L.seerr_requests = lambda: {}
L._seerr_paged = lambda path: REPORTS
L._seerr_public = lambda: "https://seerr.example"
L._seerr_name = lambda u: (u or {}).get("displayName", "?")
L._seerr_file = lambda movies, series, m, s, e: (f, {"arr": "Radarr", "kind": "movie", "id": 7}, None)
L._section_for = lambda secs, p: None
L._link_info = lambda p: {"links": 1}
cards = {c["detail"]["report"]["id"]: c for c in L.seerr_scan([], [], {"1": [(None, {"title": "Film", "year": 2020})]}, {})}
chk("G1 audio -> 'an audio problem': %s" % cards[1]["detail"]["text"][:40], "reported an audio problem" in cards[1]["detail"]["text"])
chk("G1 other -> 'a problem': %s" % cards[2]["detail"]["text"][:40], "reported a problem in Seerr" in cards[2]["detail"]["text"])
chk("G1 video -> 'a video problem'", "reported a video problem" in cards[4]["detail"]["text"])
chk("G4 subtitle report: no Replace, only Mark resolved: %s" % cards[3]["detail"]["fixes"], cards[3]["detail"]["fixes"] == ["seerrok"])
chk("G4 subtitle note points at Bazarr", "Bazarr" in cards[3]["detail"]["note"] and "Replace" in cards[3]["detail"]["note"])
chk("G4 video report still offers Replace", cards[4]["detail"]["fixes"] == ["replace", "seerrok"])

# ---- H1: a failed search shows up in the nightly message
sent = []
L.notify = lambda title, msg, prio=5, page="": (sent.append((title, msg, prio)), {"ok": True})[1]
L.S["digest"] = "news"
L.recycle_items = lambda: []
L.space_forecast = lambda: {}
L.score_line = lambda days=1: ""
L.kv_set("gotify_last_summary", (datetime.now() - timedelta(hours=2)).isoformat(timespec="seconds"))
with L.db() as c:
    c.execute("INSERT INTO done (issue_id, title, library, kept, moved, trash_ids, links, at, status, note, checked_at, chk) VALUES ('x1','Top Gear S11E05','TV','','[]','[]','[]',?, 'warn', ?, ?, 'health')",
              (L.now_iso(), "Moved to the trash, but couldn't ask Sonarr to search: 'id'", L.now_iso()))
L.nightly_summary()
msg = sent[-1][1] if sent else ""
chk("H1 message sent with 'Couldn't ask for a new copy': %r" % msg[:80], "Couldn't ask for a new copy:** Top Gear S11E05" in msg)
chk("H1 not listed as 'Still no good copy' / priority >= 5", "Still no good copy" not in msg and sent and sent[-1][2] >= 5)

# ---- H2: artwork gaps that come and go aren't "keep coming back"
with L.db() as c:
    for k in range(3):
        at = (datetime.now() - timedelta(days=k + 1)).isoformat(timespec="seconds")
        c.execute("INSERT INTO appearances (issue_id, chk, kind, title, library, at) VALUES ('np1','meta','noposter','Some Film','Films',?)", (at,))
        c.execute("INSERT INTO appearances (issue_id, chk, kind, title, library, at) VALUES ('rd1','health','broken','Real Film','Films',?)", (at,))
titles = [r["title"] for r in L.recurring(limit=50)] if isinstance(L.recurring(limit=50), list) else [r["title"] for r in L.recurring(limit=50).get("items", [])]
chk("H2 poster gap not recurring, real problem still is: %s" % titles, "Some Film" not in titles and "Real Film" in titles)

# ---- H3: indexer card title
a = {"name": "Radarr", "kind": "radarr", "url": "http://192.0.2.1:7878", "key": "k"}
hours = [(datetime.now() - timedelta(hours=h)).strftime("%Y-%m-%dT%H") for h in range(1, 10)]
L.kv_set("idx_fail", {"Radarr|EZTV": hours})
L.arr = lambda a, path, *x, **k: [{"id": 1, "name": "EZTV", "enableRss": True}] if path == "/indexer" else []
L.prowlarr_plan = lambda a, i: {"mode": "arr"}
now_ok = L.indexer_cards(a, [])
chk("H3 working now: title doesn't say 'keeps failing': %s" % (now_ok[0]["title"] if now_ok else None), now_ok and "keeps failing" not in now_ok[0]["title"])
cur = L.indexer_cards(a, [{"source": "IndexerStatusCheck", "type": "warning", "message": "Indexers unavailable due to failures: EZTV"}])
chk("H3 failing now: still 'keeps failing'", cur and "keeps failing" in cur[0]["title"])

# ---- F3, F6, F2 helpers
chk("F3 and_list", has("and_list") and L.and_list(["A", "B", "C"]) == "A, B and C" and L.and_list(["A", "B"]) == "A and B" and L.and_list(["A"]) == "A")
chk("F6 SAB link dropped", has("_sab_msg") and L._sab_msg("Aborted, cannot be completed - https://sabnzbd.org/not-complete") == "Aborted, cannot be completed")
if has("_inc_text"):
    chk("F2/F3 text: 'A, B and C', counts", "/a, /b and /c" in L._inc_text(2, ["/a", "/b", "/c"], 2048) and L._inc_text(1, ["/a"], 1).startswith("1 item in /a"))
else: chk("F2 _inc_text exists", False)
print("ALL PASS" if ok else "SOME FAILED")
