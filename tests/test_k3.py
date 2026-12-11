# Run inside a throwaway Library Doctor container (dev app mounted over /app/ldoctor.py):
#   docker exec -i -e LD_CONFIG=/tmp/k3 ld sh -c "mkdir -p /tmp/k3; python3 -" < tests/test_k3.py
# K3: a stuck card doesn't repeat its reason, show help links or Radarr's raw "wasn't grabbed" line.
import sys; sys.path.insert(0, "/app"); import ldoctor as L
ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
sab = "Download failed - Not on your server(s) - https://sabnzbd.org/not-complete"
why = "SABnzbd couldn't finish it: %s." % L._sab_msg(sab)
chk("SAB reason has no 'Download failed -' and no link: %r" % why, why == "SABnzbd couldn't finish it: Not on your server(s).")
ex = L._stuck_extra(sab + "; Download has failed wasn't grabbed by Radarr, skipping automatic download handling", why, "Radarr")
chk("extra drops the repeat and the link: %r" % ex, "Not on your server" not in ex and "http" not in ex and "skipping" not in ex)
chk("extra explains 'wasn't grabbed' in plain words", ex == "Radarr didn't grab this download itself, so it won't clean it up or look for another copy by itself.")
chk("other arr messages kept", L._stuck_extra("The download is stalled with no connections", "", "Sonarr") == "The download is stalled with no connections.")
chk("duplicates dropped", L._stuck_extra("Stalled; stalled", "", "Sonarr") == "Stalled.")
chk("empty stays empty", L._stuck_extra("", "x", "Radarr") == "" and L._stuck_extra(None, "", "Radarr") == "")
chk("SAB help link alone still cleaned", L._sab_msg("Aborted, cannot be completed - https://sabnzbd.org/not-complete") == "Aborted, cannot be completed")
print("ALL PASS" if ok else "SOME FAILED")
