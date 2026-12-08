# Run inside the Library Doctor image: docker cp tests/test_security.py <container>:/tmp/t.py; docker exec -e LD_CONFIG=/tmp/cfgt -e TP=8790 <container> sh -c "mkdir -p /tmp/cfgt; python3 /tmp/t.py"
import sys, os, urllib.request, urllib.error, ssl
sys.path.insert(0, "/app"); import ldoctor as L
L.init_db(); ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
for u in ("file:///etc/passwd", "ftp://example.com/x", "data:text/plain,hi"):
    try: urllib.request.urlopen(u, timeout=3); chk("urlopen refuses " + u[:8], False)
    except urllib.error.URLError as e: chk("urlopen refuses " + u[:8], "only http" in str(e.reason))
try: urllib.request.urlopen("file:///etc/passwd", context=ssl.create_default_context()); chk("urlopen(context) refuses file", False)
except urllib.error.URLError as e: chk("urlopen(context) refuses file", "only http" in str(e.reason))
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
try: op.open("file:///etc/passwd"); chk("build_opener refuses file", False)
except urllib.error.URLError as e: chk("build_opener refuses file", "only http" in str(e.reason))
try: L.http("file:///etc/passwd", {}); chk("http() refuses file", False)
except Exception as e: chk("http() refuses file", "only http" in str(e))
st, _ = (lambda r: (r.status, r.read()))(urllib.request.urlopen("http://127.0.0.1:%s/healthz" % os.environ.get("TP", "1"), timeout=5)) if os.environ.get("TP") else (200, b"")
chk("http still works (healthz)", st == 200)
base = {"arrs": [{"kind": "radarr", "name": "Radarr", "url": "http://192.0.2.1:7878", "key": "k"}]}
r = L.settings_save(base); chk("save http arr ok", r.get("ok"))
r = L.settings_save({"arrs": [{"kind": "radarr", "name": "Radarr", "url": "file:///etc/passwd", "key": "k"}]}); chk("save file:// arr refused: " + r.get("msg", "")[:70], not r.get("ok"))
r = L.settings_save({"arrs": [{"kind": "radarr", "name": "Radarr", "url": "http://192.0.2.1:7878", "public": "javascript:alert(1)", "key": "k"}]}); chk("save javascript: public refused", not r.get("ok"))
r = L.settings_save(dict(base, gotify={"url": "gopher://x", "token": "t"})); chk("save gopher gotify refused", not r.get("ok"))
r = L.settings_save(dict(base, email={"url": "smtp.example.com:587", "to": "a@b.c"})); chk("save email host still ok", r.get("ok"))
r = L.settings_save(dict(base, gotify={"url": "HTTPS://gotify.example.com", "token": "t"})); chk("save HTTPS uppercase ok", r.get("ok"))
print("ALL PASS" if ok else "SOME FAILED")
