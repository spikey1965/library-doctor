# Run inside a throwaway container started with -e LD_AUTH=off -e LD_ALLOWED_HOSTS=ld.test. See tests/README.
# A refused host name from 127.0.0.1 is refused and logged but sets no page warning; through a proxy (X-Forwarded-For) it still warns.
import urllib.request, json
import os
B = "http://127.0.0.1:%s" % os.environ.get("TP", "8790")   # TP: the throwaway container's port
def get(p, h):
    try: return urllib.request.urlopen(urllib.request.Request(B + p, headers=h), timeout=10).status
    except urllib.error.HTTPError as e: return e.code
def blocked():
    r = urllib.request.Request(B + "/api/auth", headers={"Host": "ld.test"})
    return json.loads(urllib.request.urlopen(r, timeout=10).read())["security"]["blocked"]
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
chk("loopback evil host 403", get("/api/auth", {"Host": "evil.example.com"}) == 403)
chk("no page warning after loopback refusal", blocked() is None)
chk("proxied evil host 403", get("/api/auth", {"Host": "evil.example.com", "X-Forwarded-For": "203.0.113.9"}) == 403)
b = blocked(); chk("proxied refusal warns", b and b["ip"] == "127.0.0.1")
chk("allowed host 200", get("/api/auth", {"Host": "ld.test"}) == 200)
print("ALL PASS" if ok else "SOME FAILED")
