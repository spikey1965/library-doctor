# Tests

Run these inside a throwaway Library Doctor container. Never run them against your real one.
Set `-e TP=<port>` on every `docker exec` to the throwaway container's port: with host networking, port 8790 may be your real Library Doctor.

- `test_security.py`: web addresses only (file://, ftp://, data: refused) and Settings address checks.
  `docker cp tests/test_security.py ld:/tmp/t.py && docker exec -e LD_CONFIG=/tmp/cfgt -e TP=8790 ld sh -c "mkdir -p /tmp/cfgt; python3 /tmp/t.py"`
- `test_review_fixes.py`: the security review fixes (download paths, recycle bins, Put Back, links, lock-out, saved keys, bad requests).
  `docker cp tests/test_review_fixes.py ld:/tmp/t.py && docker exec -e LD_CONFIG=/tmp/rcfg -e LD_MEDIA_ROOT=/tmp/media ld python3 /tmp/t.py`
- `test_login_hosts.py`: setup code and host-name checks.
  Login on (fresh /config): `docker exec ld python3 /tmp/t.py A <setup code from the log>`
  Login off (`-e LD_AUTH=off`): `docker exec ld python3 /tmp/t.py B`
- `test_pre5.py`: busy databases (wait and retry, last good Ignores kept), Jellyfin/Emby names in log lines and notifications, locked Jellyfin/Emby items not flagged as unmatched (uses a small fake Jellyfin on 127.0.0.1:18096).
  `docker cp tests/test_pre5.py ld:/tmp/t.py && docker exec -e LD_CONFIG=/tmp/p5cfg ld python3 /tmp/t.py`
- `test_loopback_alert.py`: a refused request from the server itself (127.0.0.1) shows no page warning; one through a proxy still does.
  Start with `-e LD_AUTH=off -e LD_ALLOWED_HOSTS=ld.test`, then `docker cp tests/test_loopback_alert.py ld:/tmp/t.py && docker exec ld python3 /tmp/t.py`
- `test_ffmpeg9.py`: ffmpeg 9's "Discarding stream metadata" notice isn't counted as damage (real errors still are), and the one-time 0.4.7 recheck forgets only the results it spoiled.
  `docker exec -i -e LD_CONFIG=/tmp/cfg9 ld sh -c "mkdir -p /tmp/cfg9; python3 -" < tests/test_ffmpeg9.py`
- `test_g8.py`: the deep check drops to fewer ffmpeg threads when memory is short and skips only below the 1-thread need (no ffmpeg run, no network).
  `docker exec -i -e LD_CONFIG=/tmp/g8 ld sh -c "mkdir -p /tmp/g8; python3 -" < tests/test_g8.py`
- `test_k3.py`: a stuck download card doesn't repeat its reason, show help links or Radarr's raw "wasn't grabbed" line (no network).
  `docker exec -i -e LD_CONFIG=/tmp/k3 ld sh -c "mkdir -p /tmp/k3; python3 -" < tests/test_k3.py`
- `test_lang_replace.py`: wrong-language Replace on TV episodes blocks the right release(s) and always searches (fake Sonarr, no network).
  `docker exec -i -e LD_CONFIG=/tmp/lcfg ld sh -c "mkdir -p /tmp/lcfg; python3 -" < tests/test_lang_replace.py`
- `test_049.py`: 0.4.9 fixes (Seerr report grammar + subtitle reports, failed searches in the nightly message, poster gaps not recurring, indexer title, lists, SAB link). No network.
  `docker exec -i -e LD_CONFIG=/tmp/c49 ld sh -c "mkdir -p /tmp/c49; python3 -" < tests/test_049.py`
- `test_0410.py`: unwatched card notes when Tracearr isn't connected to this media server; child schedule wording. No network.
  `docker exec -i -e LD_CONFIG=/tmp/c410 ld sh -c "mkdir -p /tmp/c410; python3 -" < tests/test_0410.py`
- `test_0412.py`: TV episodes in an old video format make one card per show (films stay one each), earlier per-episode Ignores still hide them, Search asks for every episode, learn label "Old video formats" (no network).
  `docker exec -i -e LD_CONFIG=/tmp/c412 ld sh -c "mkdir -p /tmp/c412; python3 -" < tests/test_0412.py`
- `test_0413.py`: a library whose folders Library Doctor can't see makes one card (not one per file) and is left out of the other checks; Don't check this library / Check again; skipped libraries' files are left out of the overnight playback tests; Find copies Sonarr skipped / Grab anyway: only releases rejected just for an unreadable quality, 6-episode limit, grab once, stale results refused (no network).
  `docker exec -i -e LD_CONFIG=/tmp/c413 -e LD_MEDIA_ROOT=/tmp/m413 ld sh -c "mkdir -p /tmp/c413 /tmp/m413; python3 -" < tests/test_0413.py`
