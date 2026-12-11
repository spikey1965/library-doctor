# Run inside a throwaway Library Doctor container (no network):
#   docker exec -i -e LD_CONFIG=/tmp/c412 ld sh -c "mkdir -p /tmp/c412; python3 -" < tests/test_0412.py
# 0.4.12 (#6): TV episodes in an old video format make one card per show (not one per episode); films stay one card each;
# episodes ignored one by one before 0.4.12 stay hidden; the learn rule is called "Old video formats".
import sys; sys.path.insert(0, "/app"); import ldoctor as L, json
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
SEC_TV = {"title": "TV", "type": "show", "key": "2", "Location": [{"path": "/media/tv"}]}
SEC_MV = {"title": "Movies", "type": "movie", "key": "1", "Location": [{"path": "/media/movies"}]}
def ep(rk, s, e, codec="mpeg4", cont="avi", show="Old Show", grk="100", size=350 * 2**20):
    f = "/media/tv/%s/Season %d/%s S%02dE%02d.%s" % (show, s, show, s, e, cont)
    return {"ratingKey": rk, "type": "episode", "grandparentTitle": show, "grandparentRatingKey": grk, "parentIndex": s, "index": e,
            "Media": [{"videoCodec": codec, "container": cont, "duration": 2_400_000, "videoResolution": "sd", "Part": [{"file": f, "size": size}]}]}
SHOWS = [{"ratingKey": "100", "title": "Old Show", "Guid": [{"id": "tvdb://555"}]}, {"ratingKey": "200", "title": "One Ep", "Guid": [{"id": "tvdb://666"}]}]
EPS = [ep(str(10 + i), 1 + i // 4, 1 + i % 4) for i in range(8)] + [ep("50", 1, 1, show="One Ep", grk="200")] + \
      [ep("60", 1, 1, codec="h264", cont="mkv", show="Old Show", grk="100")]                       # a modern episode: no card
MOVIES = [{"ratingKey": "900", "type": "movie", "title": "Old Film", "year": 1999, "Guid": [{"id": "tmdb://77"}],
           "Media": [{"videoCodec": "xvid", "container": "avi", "duration": 6_000_000, "videoResolution": "sd", "Part": [{"file": "/media/movies/Old Film (1999)/f.avi", "size": 700 * 2**20}]}]}]
def fake_paged(path, **p):
    if "/sections/2/" in path: return SHOWS if p.get("type") == 2 else EPS
    if "/sections/1/" in path: return MOVIES
    return []
L.plex_paged = fake_paged; L.plex_link = lambda rk: {"label": "Open in Plex", "url": "http://plex/" + str(rk)}
L.tdarr_lib_for = lambda p: ("lib", "L1", "TV") if p.startswith("/media/tv/Old Show") else None
L.smaller_waiting_paths = lambda: set()
SON = {"name": "Sonarr", "roots": ["/media/tv"], "url": "http://x", "public": "http://x"}; RAD = {"name": "Radarr", "roots": ["/media/movies"], "url": "http://y", "public": "http://y"}
series = {"555": [(SON, {"id": 5, "titleSlug": "old-show"})], "666": [(SON, {"id": 6, "titleSlug": "one-ep"})]}
movies = {"77": [(RAD, {"id": 7, "titleSlug": "old-film", "tmdbId": 77})]}
def run():
    out, _ = L.quality_scan([SEC_TV, SEC_MV], movies, series, set())
    return [x for x in out if x["detail"].get("kind") == "oldcodec"]
cards = run()
tv = [c for c in cards if c["library"] == "TV"]; mv = [c for c in cards if c["library"] == "Movies"]
big = [c for c in tv if c["title"] == "Old Show"]
chk("8 old episodes of one show -> ONE card (got %d TV cards: %s)" % (len(tv), [c["title"] for c in tv]), len(big) == 1 and len(tv) == 2)
d = big[0]["detail"] if big else {}
chk("card lists 8 episodes in order", [e["se"] for e in d.get("eps") or []] == ["S01E01", "S01E02", "S01E03", "S01E04", "S02E01", "S02E02", "S02E03", "S02E04"])
chk("search covers all 8 episodes", d.get("ref", {}).get("eps") == [[1, 1], [1, 2], [1, 3], [1, 4], [2, 1], [2, 2], [2, 3], [2, 4]] and "search" in d.get("fixes", []))
chk("Tdarr gets all 8 files", len(d.get("tdarr_paths", [])) == 8 and "tdarr" in d.get("fixes", []))
chk("text: '8 episodes (2.7 GB) are old MPEG4 video in .avi files' -> %r" % d.get("text"), d.get("text", "").startswith("8 episodes (") and "MPEG4" in d.get("text", "") and ".avi" in d.get("text", ""))
chk("note says Ignore hides all of them", "Ignore hides all of them at once" in d.get("note", ""))
one = [c for c in tv if c["title"].startswith("One Ep")]
chk("a show with 1 old episode: titled 'One Ep S01E01', no list, has path", one and one[0]["title"] == "One Ep S01E01" and not one[0]["detail"].get("eps") and one[0]["detail"]["path"].endswith(".avi"))
chk("film stays one card of its own", len(mv) == 1 and mv[0]["title"] == "Old Film (1999)" and mv[0]["detail"]["path"].endswith("f.avi"))
chk("learn label = 'Old video formats in TV'", L.card_sig("quality", "att", d, "TV") == ("quality|oldcodec||TV", "Old video formats in TV"))
# episodes ignored one by one before 0.4.12 stay hidden
old_ids = [L.iid("quality", "old", "TV", "/media/tv/Old Show/Season 1/Old Show S01E0%d.avi" % n) for n in (1, 2, 3)]
with L.db() as c:
    for i in old_ids: c.execute("INSERT OR REPLACE INTO ignored (id, title, at) VALUES (?,?,?)", (i, "x", L.now_iso()))
big2 = [c for c in run() if c["title"] == "Old Show"]
chk("3 already-ignored episodes left out: 5 remain", big2 and len(big2[0]["detail"]["eps"]) == 5 and big2[0]["detail"]["eps"][0]["se"] == "S01E04")
with L.db() as c:
    for n in (4,): c.execute("INSERT OR REPLACE INTO ignored (id, title, at) VALUES (?,?,?)", (L.iid("quality", "old", "TV", "/media/tv/Old Show/Season 1/Old Show S01E04.avi"), "x", L.now_iso()))
    for s_, e_ in ((2, 1), (2, 2), (2, 3), (2, 4)): c.execute("INSERT OR REPLACE INTO ignored (id, title, at) VALUES (?,?,?)", (L.iid("quality", "old", "TV", "/media/tv/Old Show/Season %d/Old Show S%02dE%02d.avi" % (s_, s_, e_)), "x", L.now_iso()))
chk("all episodes ignored before -> no card for that show", not [c for c in run() if c["title"].startswith("Old Show")])
ids = {c["id"] for c in tv}
chk("card id is stable per show", L.iid("quality", "oldshow", "TV", "100") in ids)
# Search on the grouped card asks Sonarr for every episode on it
card = [c for c in tv if c["title"] == "Old Show"][0]
with L.db() as c:
    c.execute("DELETE FROM ignored")
    c.execute("INSERT OR REPLACE INTO issues (id, chk, sev, title, library, detail, links, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?)",
              (card["id"], "quality", "att", card["title"], "TV", json.dumps(card["detail"]), json.dumps(card["links"]), L.now_iso(), L.now_iso()))
sent = {}
def fake_arr(a, path, body=None, method="GET"):
    if path.startswith("/episode?seriesId=5"): return [{"seasonNumber": s_, "episodeNumber": e_, "id": s_ * 100 + e_} for s_ in (1, 2) for e_ in (1, 2, 3, 4)]
    if path == "/command": sent.update(body); return {"id": 1}
    return {}
L.arr = fake_arr; L.arr_by_name = lambda n: SON if n == "Sonarr" else None
r = L.quality_fix(card["id"], "search")
chk("Search -> EpisodeSearch for all 8 episodes (%r)" % (sent.get("episodeIds"),), r.get("ok") and sent.get("name") == "EpisodeSearch" and sorted(sent.get("episodeIds", [])) == [101, 102, 103, 104, 201, 202, 203, 204])
print("ALL PASS" if ok else "SOME FAILED")
