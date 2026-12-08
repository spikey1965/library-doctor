# Run inside a fresh Library Doctor container: mode A = login on (pass the setup code), mode B = LD_AUTH=off. See tests/README.
import json, urllib.request, sys
import os
B = "http://127.0.0.1:%s" % os.environ.get("TP", "8790")   # TP: the throwaway container's port
def post(path, body, host=None):
    h = {"Content-Type": "application/json", "X-LD": "1"}
    if host: h["Host"] = host
    r = urllib.request.Request(B + path, json.dumps(body).encode(), h, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=10) as x: return x.status, json.loads(x.read() or b"{}"), x.headers.get("Set-Cookie")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}"), None
def get(path, host=None):
    r = urllib.request.Request(B + path, headers={"Host": host} if host else {})
    try:
        with urllib.request.urlopen(r, timeout=10) as x: return x.status
    except urllib.error.HTTPError as e: return e.code
mode, code = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
if mode == "A":
    chk("auth says setup", json.loads(urllib.request.urlopen(B + "/api/auth").read())["has_password"] is False)
    s, j, _ = post("/api/auth/setup", {"password": "longpassword1"}); chk("setup without code refused: " + j.get("msg", "")[:40], not j.get("ok"))
    s, j, _ = post("/api/auth/setup", {"password": "longpassword1", "code": "AAAA-BBBB"}); chk("setup wrong code refused", not j.get("ok"))
    s, j, ck = post("/api/auth/setup", {"password": "longpassword1", "code": code.lower().replace("-", " ")}); chk("setup right code (lowercase, space) ok", j.get("ok") and ck and "ld_session" in ck)
    s, j, _ = post("/api/auth/setup", {"password": "otherpassword", "code": code}); chk("second setup refused 409", s == 409)
    s, j, ck = post("/api/login", {"password": "longpassword1"}); chk("login works", j.get("ok"))
    chk("auth on: odd host name still answered", get("/healthz", "evil.example.com") == 200)
else:
    for h, want in (("evil.example.com", 403), ("ld.mydomain.uk", 403), ("tower", 200), ("nas.local", 200), ("tower.home.arpa", 200), ("192.168.0.5", 200), ("localhost", 200)):
        st = get("/api/auth", h); chk("auth off Host %s -> %s" % (h, st), (st == 200) == (want == 200))
print("ALL PASS" if ok else "SOME FAILED")
