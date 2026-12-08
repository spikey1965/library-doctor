# Run inside the Library Doctor image: docker exec -i -e LD_CONFIG=/tmp/c410 ld sh -c "mkdir -p /tmp/c410; python3 -" < tests/test_0410.py
# v0.4.10: the unwatched card says when Tracearr isn't connected to this media server (J2); child page schedule wording (J1). No network.
import sys; sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
gap = getattr(L, "tracearr_gap", None)
chk("J2 tracearr_gap exists", gap)
if gap:
    L.S["tracearr"] = {"url": "http://192.0.2.7:3000", "key": "k"}
    plex_only = {"data": [{"server_type": "plex", "historical": False}]}
    L.tracearr_get = lambda p, **q: plex_only
    L.S["plex"] = {"kind": "jellyfin"}; g = gap()
    chk("J2 Jellyfin page, Tracearr only Plex: %r" % g, "only follows Plex" in g and "plays in Jellyfin don't count" in g)
    L.S["plex"] = {"kind": "plex"}
    chk("J2 Plex page: nothing added", gap() == "")
    L.tracearr_get = lambda p, **q: {"data": [{"server_type": "plex"}, {"server_type": "emby"}]}
    L.S["plex"] = {"kind": "emby"}
    chk("J2 Emby connected: nothing added", gap() == "")
    def boom(p, **q): raise RuntimeError("404")
    L.tracearr_get = boom; L.S["plex"] = {"kind": "jellyfin"}
    chk("J2 old Tracearr without /servers: nothing added", gap() == "")
page = open("/app/index.html", encoding="utf-8").read()
chk("J1 child schedule wording", "straight after Library Doctor's check of" in page and "'s nightly scan.\")" not in page)
print("ALL PASS" if ok else "SOME FAILED")
