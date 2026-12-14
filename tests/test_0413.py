# Run inside a throwaway Library Doctor container (no network):
#   docker exec -i -e LD_CONFIG=/tmp/c413 -e LD_MEDIA_ROOT=/tmp/m413 ld sh -c "mkdir -p /tmp/c413 /tmp/m413; python3 -" < tests/test_0413.py
# 0.4.13: a library whose folders Library Doctor can't see (e.g. streamed VOD mounted only in the media server) makes ONE card,
# not one per file, and is left out of the other checks; "Don't check this library" hides it until "Check again".
import sys, os, json, time; sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
M = L.MEDIA_ROOT
for d in ("tv/Show/Season 1", "movies/Film (2000)"): os.makedirs(os.path.join(M, d), exist_ok=True)
old = time.time() - 7200
for f in ("tv/Show/Season 1/Show S01E01.mkv", "movies/Film (2000)/Film (2000).mkv"):
    p = os.path.join(M, f); open(p, "wb").write(b"\0" * 1024); os.utime(p, (old, old))
TV = {"title": "TV", "type": "show", "key": "2", "Location": [{"path": M + "/tv"}]}
MV = {"title": "Movies", "type": "movie", "key": "1", "Location": [{"path": M + "/movies"}]}
VOD = {"title": "VOD TV ", "type": "show", "key": "8", "Location": [{"path": "/data/tunerkit-vod/Series"}]}
VODF = {"title": "VOD Films", "type": "movie", "key": "7", "Location": [{"path": "/data/tunerkit-vod/Films"}]}
HALF = {"title": "Split", "type": "movie", "key": "9", "Location": [{"path": M + "/movies"}, {"path": "/nowhere/else"}]}
ALL = [TV, MV, VOD, VODF, HALF]

keep, cards = L.split_sections(ALL)
chk("libraries it can see are kept (TV, Movies, and Split with one visible folder)", [d["key"] for d in keep] == ["2", "1", "9"])
chk("one card per library it can't see (2 cards, not one per file)", len(cards) == 2)
c8 = [c for c in cards if c["detail"]["ref"]["section"] == "8"][0]
chk("card: missing / att / kind libmount / fix skiplib", c8["chk"] == "missing" and c8["sev"] == "att" and c8["detail"]["kind"] == "libmount" and c8["detail"]["fixes"] == ["skiplib"])
chk("title trimmed: 'VOD TV: files not found' -> %r" % c8["title"], c8["title"] == "VOD TV: files not found")
chk("text names the folder", "/data/tunerkit-vod/Series" in c8["detail"]["text"] and "didn't check this library" in c8["detail"]["text"])
chk("note mentions the mount / folder mapping and the button", "Folder check" in c8["detail"]["note"] and "Don't check this library" in c8["detail"]["note"])
chk("card id is stable per library", c8["id"] == L.iid("missing", "libmount", "8"))
chk("score: counts as a setup (sync) card, not damaged files", L.area_of("missing", "libmount") == "sync")

# press "Don't check this library"
with L.db() as c:
    c.execute("INSERT INTO issues (id, scan_id, chk, sev, title, library, detail, links, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?)",
              (c8["id"], 1, "missing", "att", c8["title"], c8["library"], json.dumps(c8["detail"]), "[]", L.now_iso(), L.now_iso()))
r = L.gaps_fix(c8["id"])
chk("button answers ok: %r" % r.get("text"), r.get("ok") and "won't check" in r.get("text", ""))
chk("saved in the skip list with its folder", [(x["key"], x["title"], x["paths"]) for x in L.skipped_libs()] == [("8", "VOD TV", ["/data/tunerkit-vod/Series"])])
with L.db() as c: left = c.execute("SELECT COUNT(*) FROM issues WHERE id=?", (c8["id"],)).fetchone()[0]
chk("its card is removed straight away", left == 0)
keep2, cards2 = L.split_sections(ALL)
chk("next scan: VOD TV left out with no card; VOD Films still gets its card", [d["key"] for d in keep2] == ["2", "1", "9"] and [c["detail"]["ref"]["section"] for c in cards2] == ["7"])

# a skipped library under /media: the overnight playback tests leave its files alone
L.kv_set("skip_libs", L.skipped_libs() + [{"key": "2", "title": "TV", "paths": [M + "/tv"]}])
q = L.quick_crawl_list()
chk("quick tests skip a skipped library's files: %r" % q, q == [M + "/movies/Film (2000)/Film (2000).mkv"])
dl = L.deep_crawl_list({"recheck": 0})
chk("deep checks skip them too", dl == [M + "/movies/Film (2000)/Film (2000).mkv"])
keep3, _ = L.split_sections(ALL)
chk("skipped TV is left out of the scan's libraries", "2" not in [d["key"] for d in keep3])

# Check again
r = L.lib_unskip("8")
chk("Check again answers ok: %r" % r.get("text"), r.get("ok") and "checked again" in r.get("text", ""))
chk("second Check again is refused politely", not L.lib_unskip("8").get("ok"))
L.lib_unskip("2")
keep4, cards4 = L.split_sections(ALL)
chk("after Check again: TV back, VOD TV's card back", "2" in [d["key"] for d in keep4] and "8" in [c["detail"]["ref"]["section"] for c in cards4])
chk("quick tests see TV's file again", M + "/tv/Show/Season 1/Show S01E01.mkv" in L.quick_crawl_list())
chk("bad skip_libs data is ignored, not a crash", (L.kv_set("skip_libs", [None, "x", {"title": "no key"}]) or True) and L.skipped_libs() == [] and len(L.split_sections(ALL)[1]) == 2)

# Folder check: libraries you chose not to check don't count against Plex ("only 20 of 29 found")
SECS = [{"key": "1", "type": "movie", "title": "Movies"}, {"key": "8", "type": "show", "title": "VOD TV "}]
FILES = {"1": M + "/movies/Film (2000)/Film (2000).mkv", "8": "/data/tunerkit-vod/Series/Show/Season 01/Show S01E01.mkv"}
def fake_ms(method, path, params=None, timeout=0, server=None, **k):
    if path == "/library/sections": return {"MediaContainer": {"Directory": SECS}}
    key = path.split("/")[3]
    return {"MediaContainer": {"Metadata": [{"Media": [{"Part": [{"file": FILES[key]}]}]}]}}
L.ms_request = fake_ms
L.S["plex"] = {"kind": "plex", "url": "http://127.0.0.1:1", "token": "t"}
L.kv_set("skip_libs", [])
chk("folder check samples every library when none are skipped", sorted(L._samples("plex", L.S["plex"])) == sorted(FILES.values()))
L.kv_set("skip_libs", [{"key": "8", "title": "VOD TV", "paths": ["/data/tunerkit-vod/Series"]}])
chk("folder check leaves out a skipped library", L._samples("plex", L.S["plex"]) == [FILES["1"]])
other = {"kind": "jellyfin", "url": "http://127.0.0.1:2", "token": "t"}
chk("another media server's samples aren't filtered by this server's list", sorted(L._samples("plex", other)) == sorted(FILES.values()))

# Find copies Sonarr skipped / Grab anyway (releases turned down ONLY because the quality couldn't be read from the name)
chk("name read loosely: 1080pWEBRip -> '1080p WEBRip'", L.odd_quality("McLeods.Daughters.S07E25.Fanning.The.Flames.1080pWEBRip.10Bit.DDP2.0.H265-d3g") == "1080p WEBRip")
chk("name read loosely: 1080WEBRip -> '1080p WEBRip'", L.odd_quality("McLeods.Daughters.S01E21.Friends.Like.These.1080WEBRip.10Bit.DDP2.0.H265-d3g") == "1080p WEBRip")
chk("no resolution in the name -> None", L.odd_quality("Show.S01E01.WEBRip-GRP") is None and L.odd_quality("Show.S01E01.x265.10Bit") is None)
U = ["Unknown is not wanted in profile"]
def rel(t, rej, size=1.3e9, proto="usenet", seeds=None, g=None): return {"title": t, "rejections": rej, "size": size, "protocol": proto, "seeders": seeds, "guid": g or t, "indexerId": 4, "indexer": "altHUB"}
R = [rel("Show.S01E01.1080pWEBRip.H265-d3g", U),
     rel("Show.S01E01.1080pWEBRip.GERMAN-x", U + ["German is not wanted"]),             # another reason too -> hidden
     rel("Show.S01E01.1080p.WEB-DL-y", []),                                             # Sonarr would take it itself -> hidden
     rel("Show.S01E01.WEBRip-z", U),                                                    # no resolution -> hidden
     rel("Show.S01E01.720pHDTV-t", U, proto="torrent", seeds=0),                        # dead torrent -> hidden
     rel("Show.S01E01.1080pWEBRip-tiny", U, size=10 * 2**20),                           # 10 MB -> hidden
     rel("Show.S01E01.720pHDTV-t2", U, proto="torrent", seeds=12)]
picked = [r["title"] for r, q in L.odd_pick(R)]
chk("only releases rejected just for the unknown quality, usenet first: %r" % picked, picked == ["Show.S01E01.1080pWEBRip.H265-d3g", "Show.S01E01.720pHDTV-t2"])
SON = {"name": "Sonarr", "kind": "sonarr", "url": "http://x", "public": "http://x"}
L.arr_by_name = lambda n: SON if n == "Sonarr" else None
CALLS = []
L._arr_long = lambda a, path, timeout=300: (CALLS.append(path) or [rel("Show.S0%sE0%s.1080pWEBRip-d3g" % (1, path.split("=")[1][-1]), U, g="g" + path.split("=")[1]),
                                                                  rel("Show.S01E0x.1080pWEBRip-b", U, g="b" + path.split("=")[1]), rel("Show.S01E0x.1080pWEBRip-c", U, g="c" + path.split("=")[1])])
POSTS = []
L.arr = lambda a, path, body=None, method="GET", **k: POSTS.append((path, body, method)) or {}
seasons = [{"s": 1, "eps": [1, 2, 3, 4, 5, 6, 7, 8], "ids": [101, 102, 103, 104, 105, 106, 107, 108], "full": False}]
gid = L.iid("gaps", "Sonarr", 9)
with L.db() as c:
    c.execute("INSERT OR REPLACE INTO issues (id, scan_id, chk, sev, title, library, detail, links, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?)",
              (gid, 1, "missing", "att", "Show", "Sonarr", json.dumps({"kind": "gaps", "count": 8, "seasons": seasons, "ref": {"arr": "Sonarr", "series": 9}, "fixes": ["gapsearch"]}), "[]", L.now_iso(), L.now_iso()))
r = L.oddname_search(gid)
chk("search looks at the first 6 episodes only (%d asked)" % len(CALLS), len(CALLS) == 6 and r["ok"])
chk("at most 2 per episode -> 12 results", len(r["results"]) == 12 and r["results"][0]["se"].startswith("S01E0"))
chk("says how many episodes it left out", "6 episodes; 2 more" in r["msg"])
chk("result shows the quality read from the name", r["results"][0]["quality"] == "1080p WEBRip")
k = r["results"][0]["key"]; g = L.ODD_CACHE[gid]["rel"][k]["guid"]
r2 = L.oddname_grab(gid, k)
chk("Grab anyway posts that exact release to Sonarr", r2["ok"] and POSTS and POSTS[-1] == ("/release", {"guid": g, "indexerId": 4}, "POST"))
chk("the same one can't be grabbed twice", not L.oddname_grab(gid, k)["ok"])
chk("an unknown key is refused", not L.oddname_grab(gid, "nope")["ok"])
L.ODD_CACHE[gid]["t"] -= 3600
chk("results older than 30 minutes are refused", "too old" in L.oddname_grab(gid, r["results"][1]["key"]).get("error", ""))
with L.db() as c: c.execute("UPDATE issues SET detail=? WHERE id=?", (json.dumps({"kind": "msmissing", "ref": {}}), gid))
chk("only on never-downloaded cards", not L.oddname_search(gid)["ok"])
print("ALL PASS" if ok else "SOME FAILED")
