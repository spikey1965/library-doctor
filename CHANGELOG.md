# Changelog

## 0.4.13 (beta)

- **A library Library Doctor can't see makes one card, not hundreds.** If your media server has a library whose folder isn't in Library Doctor's container (for example films and series streamed from somewhere else and mounted only in Plex), every file in it used to show up as "Plex lists a file that isn't on the disk". Now that library gets one card, "VOD TV: files not found", and is left out of the other checks.
- **Don't check this library:** that card has a button to leave the library out of every check for good (missing files, duplicates, file health, quality and the overnight playback tests). The libraries you left out are listed at the top of the page with **Check again** to switch them back on. Each media server keeps its own list. Settings → Folder check leaves them out too, so Plex no longer shows "only 20 of 29 found" because of them.
- **Find copies Sonarr skipped.** Some uploaders write the quality without a dot (`1080pWEBRip`, `1080WEBRip`). Sonarr can't read that, calls it "Unknown" and turns the release down, so those episodes sit on its wanted list for ever. Never-downloaded cards now have a **Find copies Sonarr skipped** button. It asks Sonarr to search (up to 6 episodes per card, only when you press it) and lists only the releases turned down for that one reason, with the quality read from the name. Each one has **Grab anyway**, with a confirm. Releases turned down for anything else (language, size, blocklist) never show.
- Tests: `tests/test_0413.py`.

## 0.4.12 (beta)

- **Old video formats: one card per TV show.** Episodes in an old format (MPEG-4, XviD, DivX and so on) used to get a card each, so a show with 200 old `.avi` episodes meant 200 Ignores. Now each show gets one card that lists its episodes: **Ignore** hides the whole show, **Search for better copies** asks Sonarr for every episode on it, and **Convert all with Tdarr** sends them all. Episodes you already ignored one by one stay hidden. Films still get a card each. Thanks to @Gitoffomalawn ([#6](https://github.com/spikey1965/library-doctor/issues/6)).
- After a few Ignores of these cards, Library Doctor's offer to hide the rest is now called "Old video formats" (it used to say "Quality cards").
- Tests: `tests/test_0412.py`.

## 0.4.11 (beta)

- **Licence:** from this release Library Doctor is licensed under AGPL-3.0-or-later. Up to and including 0.4.10 it was released under the MIT licence, and those versions stay MIT.
- **Re-announce works again:** pressing Re-announce on a stuck torrent sent the request but then showed an error. It now says it asked the trackers, and the card stays until the download moves or you press Remove & try another.
- **Stuck torrents you added by hand:** a torrent added straight to qBittorrent or Transmission in Radarr's or Sonarr's category never counted as stuck, because they don't record when it was added. Library Doctor now asks the torrent client.
- **Deep check on 4K with little memory:** when the container is short of memory, the deep check now plays the file on fewer threads (slower, but it gets checked) instead of skipping it, and waits up to 30 seconds for memory first. The memory it expects a 4K file to need is now measured again on ffmpeg 8 (about 250 MB on 1 thread, 340 MB on 4, was 290 and 410), so fewer 4K files are skipped.
- **Clearer stuck download cards:** a failed Usenet download no longer says the reason twice or shows SABnzbd's help link, and Radarr's "wasn't grabbed by Radarr, skipping automatic download handling" now reads "Radarr didn't grab this download itself, so it won't clean it up or look for another copy by itself."
- Tests: `tests/test_g8.py`, `tests/test_k3.py`.

## 0.4.10 (beta)

- **Unwatched with Tracearr on a Jellyfin or Emby server:** if Tracearr isn't connected to that server, the card now says so ("Tracearr only follows Plex, so plays in Jellyfin don't count here"), because anything watched there can't be seen.
- Jellyfin/Emby pages: the schedule line now says it scans "straight after Library Doctor's check of" your main server, instead of "after Plex's nightly scan", which read like Plex's own library scan.
- Tests: `tests/test_0410.py`.

## 0.4.9 (beta)

Small fixes found while testing each app connection:

- **The nightly message now says when a Replace couldn't ask Radarr/Sonarr for a new copy** ("Couldn't ask for a new copy: ..."). Before, those were left out.
- **Seerr reports:** "reported an audio problem" (not "a audio"), and "a problem" for Seerr's Other type. A subtitle report no longer offers Replace (a new copy of the video doesn't fix subtitles): it points you to Bazarr, then Mark resolved. On report cards Mark resolved is now the main button and Replace the second one, because the advice is to play a bit first. A report card without Replace (a whole season, say) said "seerrok" under Best fix; it now says what to do.
- **Tiles:** Downloads says "to tidy up" when the only card is leftovers in the incomplete folder (nothing is stuck), and File Health says "to look at" while it holds reports or unsure results, instead of "to replace".
- **Incomplete folder:** each leftover shows which download client it belongs to; after moving one to the trash the card's paragraph updates along with its title; lists read "A, B and C".
- SABnzbd's failure reason is shown without its help link.
- An indexer that's working again is titled "failed often this week" instead of "keeps failing".
- Missing posters that come and go with each media-server refresh no longer count as "problems that keep coming back" (the count in the messages drops, a lot after a Jellyfin or Emby rebuild).
- All servers page: says "files more than one server lists" with three or more servers, and Scan now no longer throws a script error there.
- Tests: `tests/test_049.py`.

## 0.4.8 (beta)

- **Fixed: Replace on TV episodes with the wrong audio language didn't ask for a new copy.** The files went to the trash, but blocking the old release failed ("couldn't ask Sonarr to search: 'id'"), so nothing was blocked and no search ran: the episode was just left missing. Films weren't affected. Blocking now works for one or several episodes, and if blocking ever fails the search still runs. If you saw that message, press Search in Sonarr for that episode (and blocklist the release in its History if it was the wrong language).
- Tests: `tests/test_lang_replace.py`.

## 0.4.7 (beta)

- **Fixed: good MKV files reported as damaged.** The 0.4.6 image picked up a newer ffmpeg (9.1) that prints a harmless notice ("Discarding stream metadata …") for most MKV files, and the quick test and deep check counted those notices as errors. So new File Health cards could say a good file was **damaged** or had **some errors**. Library Doctor now ignores that notice, and the first time 0.4.7 starts it forgets every result the notice spoiled and tests those files again. If you pressed Replace on one of those cards, Put back in the Trash still works until the trash empties.
- **The image is built on a fixed base again** (Python 3.12 on Alpine 3.24, the same ffmpeg 8.1 as 0.4.5), pinned so it can't change between testing and release. The Alpine security updates from 0.4.6 are still applied.

## 0.4.6 (beta)

- **Security checks on every build.** GitHub now runs CodeQL, Bandit and Trivy each time Library Doctor is built, plus Gitleaks, which checks every commit for leaked keys, tokens and passwords (none found). A build stops if Gitleaks finds one. Each build's page on the Actions tab shows what they found. See [SECURITY.md](SECURITY.md) for how to report a problem.
- **Image security updates.** The image now installs the latest Alpine security updates when it's built. This clears the 19 high-severity package warnings Trivy found in 0.4.5 (busybox and krb5). Library Doctor didn't use the affected parts, but they're fixed anyway.
- **Web addresses only.** App addresses in Settings must start with `http://` or `https://`. Library Doctor also refuses `file://` and other non-web addresses on every request it makes, so a wrong address can't read files inside the container.
- **A setup code for the first password.** Until a password is set, creating it now needs a one-time code that Library Doctor prints in its log (and saves in `/config/setup-code.txt`). Before, anyone who reached the page first could set the password. Existing passwords aren't affected.
- **Safer with the login off.** With `LD_AUTH=off` and no `LD_ALLOWED_HOSTS`, Library Doctor now only answers IP addresses and local names (`tower`, `nas.local`, `*.home.arpa`…). This stops a web page from pointing its own domain at your server to reach it. If you open it by a real domain name, put that name in `LD_ALLOWED_HOSTS`.
- **No false alarms from the server itself.** A refused request from `127.0.0.1` (for example a test with `curl` on the server) is still refused and logged, but no longer shows the "check your port isn't reachable from the internet" warning. Requests that came through a proxy on the same machine still warn.
- **The database is owner-only.** `ldoctor.db` is now readable only by the user Library Doctor runs as (left alone on NAS shares with permission lists).
- **Fixes from a security review of the code.** An independent review went through the risky parts (file moves, logins, the page). Fixed:
  - Empty Trash could delete a whole library if Radarr or Sonarr reported a library folder as its recycle bin. A recycle bin must now be a folder of its own, not a library or root folder, inside one, or above one.
  - Download clean-ups checked paths by their text only, so a path with `../` or a link from the download client could reach outside the downloads folder. They now use the real path and must stay inside `/media/downloads`.
  - Put Back now only moves files from Library Doctor's trash back into your media folder.
  - Two kinds of text from Radarr/Sonarr (seeders and age in Find a smaller copy, and "What does this mean?" links) could have put code on the page if Radarr/Sonarr sent something nasty. Both are now cleaned, and links on the page only open web addresses.
  - A saved API key or token is only reused when the address stays the same. Changing the address means typing the key again.
  - Lots of wrong passwords from other addresses no longer lock you out if you haven't typed a wrong one yourself.
  - The analysis CSV now quotes every cell, so a title can't act as a spreadsheet formula.
  - Badly formed requests are refused straight away, and a client that stops sending can't hold the server.
  - Fixed: **Move to trash** on Incomplete-folder cards always failed (two functions had the same name).
- **Switching your main media server.** If you change the main media server (say Emby to Plex) and add the old one under **More media servers** in the same save, with its address and key, Library Doctor no longer warns that your old settings will be lost. Without that, it still asks first.
- **Every log line and notification names your server.** 0.4.5 fixed some log lines; the rest now say Jellyfin or Emby too ("Jellyfin checked: all 13 season posters show now"), and so do notifications sent from an extra Jellyfin or Emby server.
- **Ignores across servers when two scans overlap.** If one server's scan was writing while another read its Ignores, the read failed with "database is locked" and the ignored cards could show up again until the next scan. Library Doctor now waits and tries again, and if the other server is still busy it keeps the list from its last good read.
- **Locked items aren't "unmatched".** In Jellyfin or Emby, an item with **Lock this item** on (for example one where you removed a wrong match on purpose) no longer gets the "couldn't match this" card. If the lock can't be checked, the card still shows.

## 0.4.5 (beta)

- **Clean-ups don't leave empty folders.** When a clean-up moves the last file out of a film or season folder, that empty folder is removed too (Put Back makes it again). Library top folders, Radarr/Sonarr root folders and mount points are never removed, and nothing is removed if the folder still holds anything.
- **Logs name your media server.** With Jellyfin or Emby, log lines such as "Jellyfin checked: 1 version left" no longer say "Plex".

## 0.4.4 (beta)

- **Phones with several media servers:** the top bar had no room for the name next to the server picker, so it was cut off ("Library Do…"). It now shows just the Library Doctor icon there.

## 0.4.3 (beta)

- **Get the app.** A new button at the top of the page (a phone icon on phones) shows how to put Library Doctor on your phone or computer, so it opens full screen with its own icon. Chrome, Edge and Android get a real **Install** button; iPhone and iPad get the Share → Add to Home Screen steps; Safari on a Mac, Firefox and plain-http addresses get steps that work there. The button hides once Library Doctor is opened as the app.

## 0.4.2 (beta)

- **Fixed: cards fixed during a scan came back.** If you pressed Replace (or any fix) while a scan was running, the scan finished with its older results, put the fixed cards back and counted them under "problems keep coming back". Cards fixed during a scan are now left out; the next scan checks them again.

## 0.4.1 (beta)

- **"To look at" counts match.** The scan list and Analysis no longer count cards you've ignored. The newest scan updates as soon as you press Ignore; scans from before this version show how many cards they **found**. The History chart says it includes ignored cards.
- The Metadata score now says when the file name tags card isn't counted, instead of just "0 cards".
- **The page opens on a tile with work to do** (missing files first, then damaged files and viruses), not an empty Duplicates tile.
- **The virus and fake file check counts up** ("3,000 of 14,720") instead of sitting at one point on the progress bar.
- It only opens videos that are **new or changed** since they were last found clean (size, dates and file number are compared). The first scan after updating still checks them all.

## 0.4.0 (beta)

This release also includes everything planned for 0.3.5 and 0.3.6.

### Several media servers

- **Several media servers at once** ([#5](https://github.com/spikey1965/library-doctor/issues/5)). Add more Plex, Jellyfin or Emby servers under **Settings → More media servers**. Each one gets its own cards, scan history, trash list and health score, and the libraries don't have to be the same.
  - **Server picker** at the top of the page: **All servers** shows each server side by side (health, cards to look at, items, last scan, Scan now / Scan all); pick one to see its usual pages.
  - Checks about your whole setup (App Health, downloads, viruses, subtitles, missing episodes, the quick test and deep check) run once, for your main server. A file both servers list is shown once, on the main server.
  - A copy that would go to the trash says **⚠ also in &lt;server&gt;** when another server lists it too.
  - Extra servers are scanned automatically right after the main nightly scan, one at a time. Works without Radarr or Sonarr.
  - Tautulli is only used for the main Plex server; Tracearr works for every server.
- **Jellyfin and Emby right after adding a library:** files the server hasn't measured yet (no length) were reported as broken. Library Doctor now measures them itself (up to 200 a scan) and only reports files that really are broken.
- **An Ignore counts on every server.** Ignore a card on one server and the same card is hidden on the others: matched by the file, or by the Radarr/Sonarr item for a whole show or film. Each server's own Ignores still work as before.
- **Jellyfin and Emby: widescreen films are measured properly.** The resolution used to come from the picture height only, so a 1920×800 film counted as 720p and got "far bigger than usual" quality cards. Width counts too now, the way Plex does it (1920×800 is 1080p, 1280×576 is 720p).
- **Jellyfin and Emby: two poster fixes.** Jellyfin and Emby have no poster picker like Plex, and for many seasons there are no posters online, so Refresh couldn't help.
  - Blank season posters: **Use the show's poster** puts the show's own poster on those seasons (what Plex shows anyway). With more than one show there's a button for all of them.
  - No poster at all: **Copy poster from &lt;main server&gt;** takes the poster your main Plex server has for it, matched by its TMDB, TVDB or IMDb id (or exact title and year).

### Learns what you ignore (planned as 0.3.5)

- **Learns what you ignore.** Each Ignore now remembers what kind of card it was. After you ignore 3 cards of the same kind in the same library (for example "Big files in TV"), Library Doctor asks: *Hide cards like these from now on?* Nothing is hidden unless you say yes. Rules are listed under **Learned from your Ignores** with Show them again / Hide them / Forget. "Show this one" brings a single card back. Damaged files, missing files, viruses, download and app warnings are never hidden by a rule. On first start it learns from the Ignores you already made. `LD_LEARN_AFTER` changes the count (default 3).

### Phones (planned as 0.3.6)

- **Phone layout.** On phones the four tabs sit along the bottom, the header is one line and buttons are finger-sized. Wider screens are unchanged.
- **Home screen app.** Add Library Doctor to your phone's home screen and it opens full screen with its own icon. Over HTTPS it also shows a clear page when your server can't be reached. Only that page and its icon are stored on the phone, never your library. Over plain http it's an icon only.
- **Open in Plex on phones** opens the film, show or episode in the Plex app (through Plex's public watch.plex.tv site, so Plex sees which title you opened). "Open in browser" beside it is the old link. Computers, Jellyfin, Emby and titles Plex hasn't matched are unchanged.
- **Notifications can open the right page.** Set **Settings → General → Library Doctor's address**. A link you already set for Gotify is kept.
- Links to Settings and Analysis no longer land on Scan, and a link opened while logged out still goes to its page after you log in.

### Replace and downloads

- **Quality fallback, per Radarr/Sonarr.** Each Radarr and Sonarr in Settings gets **Fallback when nothing is found** (Off, 4K → 1080p → 720p → 480p, 1080p → 720p → 480p, or 4K → 1080p). When a Replace has found nothing for 2 hours, Library Doctor looks once at what's on offer and tells you if copies exist but your quality profile turned them all down ("Only 480p copies exist"). **Allow lower quality as a last resort** then moves just that film or show to a "Library Doctor fallback" profile, copied from its own (custom formats kept, upgrades on), and searches. A show with other missing episodes asks first.
- **Replace keeps looking.** Replace makes sure the film or episode is monitored before it searches, so Radarr/Sonarr keep trying after the first search (a show that isn't monitored isn't switched on; the note says so). After the follow-up days with nothing found, the row says it's left monitored instead of showing a warning, and turns into ✓ when a copy arrives.
- **Replace answers straight away.** A pressed card shows "Replacing…" (kept across reloads for a few minutes), so it isn't pressed twice while the media server is busy.
- **"Turn it off" works for indexers that come from Prowlarr.** With Prowlarr's Full Sync, switching an indexer off in Radarr/Sonarr didn't last: Prowlarr put it back at the next sync. Library Doctor now does it in Prowlarr with a tag, so only that app stops getting that indexer. If the app already uses tags in a way it can't safely change, the card explains how to do it by hand.
- **Indexer cards:** an indexer that works again (no failure in the last 24 hours) no longer gets a "keeps failing" card; one that failed recently but works now says so.

### Media server

- **Refresh Plex** on "Plex lists a file that isn't on the disk" cards (for example after Tdarr renamed h264 to h265 while Plex was busy): rescans that one folder and clears the card when the old file is gone.
- **Safer Plex backups.** If Plex makes its own automatic backup, the backup reminder before bulk clean-ups doesn't appear. A Plex backup that's already running isn't started twice, and bulk clean-ups wait (with a clear message) while one runs or Plex isn't answering. A hung Plex backup once left Plex answering errors for hours.
- **Fix:** the hourly follow-up could run twice at once, logging every "New copy arrived" twice.

### Under the hood

- Groundwork for the coming Library Doctor phone app (pairing with a QR code, notifications on the phone). It stays hidden until the app is in the stores.

## 0.3.4 (beta)

- **Naming check (new, under Metadata gaps).** Finds file names that no longer match your Radarr/Sonarr naming format, using Radarr's and Sonarr's own rename preview: a title or year that changed, episodes still called "Episode 1" when Sonarr knows the real title, or a temporary name Tdarr left behind. **Rename** asks Radarr/Sonarr to rename them with your own format (subtitles and other side files move too), then refreshes that folder in Plex, so watch history is kept.
  - When a season's episode names have all moved along by one (the new name of each episode is the old name of the next), it says the episodes may be out of order (a different episode list, e.g. a special counted as an episode) and doesn't offer Rename: renaming would put the wrong titles on every file.
  - Names that only differ in tags (h264 after Tdarr made it h265, a streaming tag your format dropped) are summed up in **one** card you can rename in one go or ignore. They don't lower the health score.
  - A rename that would turn a real title into "Episode 5" or "TBA" is skipped.
- **Unwatched check with Tracearr** ([#3](https://github.com/spikey1965/library-doctor/issues/3)). [Tracearr](https://github.com/connorgallopo/Tracearr) (2.8 or newer) can now do the job Tautulli does: add it under **Settings → Optional apps** (address + API key from Tracearr → Settings → Data & API → API) and the Unwatched check reads who watched what from it. Because Tracearr follows Plex, Jellyfin and Emby, **the Unwatched check now works on Jellyfin and Emby too**, not just Plex. Films and shows are matched by their IMDb, TMDB or TVDB id, so plays on one server count for the same title on another. If you have Tautulli as well, Tracearr is used (it covers all three servers); remove Tracearr in Settings to go back to Tautulli.
  - The Test button tells a wrong key apart from an address that isn't Tracearr.
  - Jellyfin and Emby items now carry the date they were added, so "in the library for at least 90 days" works on those servers too.

- **Switching media server asks first** ([#4](https://github.com/spikey1965/library-doctor/issues/4)). Library Doctor checks one media server at a time. Clicking Plex, Jellyfin or Emby in Settings and pressing Save used to replace the saved one without a word. Now the Media server section says what will happen as soon as you switch ("Saving replaces your Plex settings"), and Save asks before replacing it. Cancel keeps everything as it was.

- **Fewer false "Some errors" cards from the quick test** (found on the first full nightly pass, 3,600 files, where all 13 cards were false alarms):
  - **Sound errors are double-checked.** Jumping into the middle of a sound track often gives one bad frame (EAC3 "exponent out-of-range / error decoding the audio block", MP3 "Header missing"). When the only errors in a quick test come from the sound, Library Doctor now plays the whole sound track (a few seconds for most files). Three tiny blips or fewer = fine, no card. A file whose sound really is damaged still gets its card, with the real count.
  - **Dolby Vision:** "Multiple Dolby Vision RPUs found in one AU" is a notice, not damage, and no longer counts (quick test and deep check).
  - **Tdarr health-check errors** become "check first" (Check, with Deep check) instead of "damaged" when Library Doctor's own quick test of the same file plays cleanly, or when the video is AV1: NVIDIA graphics cards before the RTX 30 series can't decode AV1, so Tdarr's GPU health check fails on good AV1 files.

- **No more "Plex says 2024, Radarr says 2026" cards for the same film.** When Plex and Radarr have matched the same film (same TMDB and IMDb id), a different year only means each shows a different date (festival premiere, a one-off screening, the cinema or streaming release), and Refresh can't change it. Those cards are gone; a year card now only appears if the IMDb ids disagree too.

- **Fix: "Open in Jellyfin" / "Open in Emby" buttons went to Plex's website** when the "address for the Open buttons" box was left empty: Library Doctor filled in Plex's web address for every media server. An empty box now means your Jellyfin/Emby server's own address, and a Plex address saved by mistake is cleared.

- **Replace no longer fetches the same bad release again.** Replace (broken, damaged, too short or reported in Seerr) now blocks the release the file came from in Radarr/Sonarr before it searches, like the wrong-language Replace already did, so they pick a different release instead of downloading the same faulty one. If the file was renamed since it was imported (a Tdarr conversion or a naming fix), the last release imported for that film or episode is blocked. The card says when it did.

- **Discord:** there's now a [Library Doctor Discord](https://discord.gg/rmuKypgFgB) for setup help, ideas and release news (linked in the footer of every page). Bugs are still best reported on GitHub.

## 0.3.3 (beta)

- Small footer at the bottom of every page: a GitHub ⭐ link, Buy me a coffee and Report a problem. Nothing else changes.
- **Quick test: fewer false "damaged" results, especially on 4K.**
  - **Memory:** when a file's sound track stops a few seconds before the picture (common near the end), ffmpeg held every decoded 4K frame while waiting for the sound: up to 2.7 GB for a 6-second sample. With a 1 GB container limit the system stopped it, and the quick test reported "won't start playing" or "the last few minutes won't play" for files that were fine. Picture and sound are now decoded separately (about 200 MB for a 4K sample), 4K uses one thread, the test waits up to 30 s for memory before a sample, and if the system still stops ffmpeg the result is "skipped", never "damaged".
  - **Short sound track:** the same files were also counted as "nothing played" even when memory was fine, because the picture time came from the combined output. The picture is now timed on its own (frames ÷ frame rate).
- **"Ends early" is measured and graded** (quick test and deep check). Instead of "the last few minutes won't play", Library Doctor reads where the video data really stops (no decoding) and says how much is missing. Up to 2 minutes (or 2 %) is fine and only noted ("normally just the end of the credits"), up to 5 minutes (or 5 %) is Minor, more is Damaged.
- **Checked against the real runtime:** before an "ends early" card is shown, the playable length is compared with the runtime Radarr/Sonarr have (TMDB/TVDB) and with your other copy of the same film (e.g. the 1080p one). Within 3 minutes of either = complete, no card.

## 0.3.2 (beta)

- **Quick test (new).** A light version of the deep check: ffprobe opens the file, then ffmpeg plays 6 seconds at the start, at 25, 50 and 75 % and near the end, seeking straight to each one. A few seconds a file (a 44-minute 1080p episode took 3 s, a 2-hour 4K HEVC film 14 s). It finds downloads that were cut off ("it stops playing somewhere between 1 h 5 min and 1 h 38 min"), files that won't open or won't start, and parts with lots of errors. It can't see damage between the samples, so the card offers Deep check to be sure. Damaged files get the same File Health card with Replace.
  - **Quick test** button on every File Health card (next to Deep check), and **Test a folder…** now offers Quick test or Deep check for a whole folder.
  - **Settings → Quick test & deep check → Quick-test new downloads when they're imported** (on by default; if the deep check for new downloads is on, that runs instead).
  - **Quick-test the whole library in the night window** (off by default): each file once, newest first, then only new and changed files, so after the first night or two it takes seconds. It uses the same window as the nightly deep check and goes first. Files a deep check already passed are skipped.
  - A deep check result for the same file always wins over a quick test.
- **Deep check fix:** 4K Blu-ray files with PGS subtitles print ffmpeg notes like "not enough frames to estimate rate; consider increasing probesize" when they open. They aren't damage, but the deep check counted them, so a good 4K file could get a "Some errors" card. They're ignored now.

## 0.3.1 (beta)

- **Plex, Jellyfin or Emby on Windows** ([#2](https://github.com/spikey1965/library-doctor/issues/2)). Folder mappings now work for Windows paths: `Q:\Plex` → `/media/Q` matches `Q:\Plex\Movies\…` whether you type the mapping with backslashes or forward slashes, and the drive letter and folder names ignore upper/lower case (as Windows does). Paths sent back to a Windows server are turned back into Windows paths. **Detect** in Settings → Folder check also finds the mapping for Windows paths now (it only understood `/` before, so it found 0 files).
- **Clean-up works with separate mounts** ([#1](https://github.com/spikey1965/library-doctor/issues/1)). The trash used to be one folder, `/media/.library-doctor-trash`, so with `/mnt/movies:/media/movies` and `/mnt/tv:/media/tv` (or several network shares) every clean-up failed with "Nothing was moved". Now each mount gets its own `.library-doctor-trash` at its top, worked out from the container's mount table, so files are still only ever renamed (never copied, so nothing can be half-moved). Put back, Delete, Empty Trash and the automatic clear-out after N days work across all of them. Each trash folder gets a `.plexignore` (`*`) and an `.ignore` so Plex, Jellyfin and Emby skip it. Setups with everything in one mount keep using `/media/.library-doctor-trash` exactly as before. The "Your media is on more than one disk" warning is now just a note.

## 0.3.0 (beta)

- **Lidarr (music), step 1.** Settings → Radarr, Sonarr, Lidarr & Sportarr → + Lidarr (address, API key, folder mapping; the Folder check includes it).
- **Missing Files: albums Lidarr wants but never got**, one card per artist, saying which albums are missing and which are incomplete ("8 of 10 tracks"), with **Search** (refused with a clear message when Lidarr has no download client or indexer).
- **Missing Files: tracks Lidarr lists that aren't on the disk**, with **Rescan** (Lidarr looks at the artist's folder again and marks them as wanted).
- **App Health and Downloads for Lidarr:** its own warnings and update notices, and downloads it won't import by itself or that failed (open its queue to deal with them).
- **Music step 2 (works with any media server, from Lidarr and the disk):**
  - **Broken or cut-short tracks** in File Health. Only tracks that look too small for their real length (from MusicBrainz) are played through to measure them, because a cut-off MP3's header often still claims the full length. Replace moves the track to the trash and asks Lidarr to search for the album again.
  - **Mixed quality** in Quality & Space: an album with a few lossy tracks among lossless ones, or a few low-bitrate MP3s among good ones, with Search for a better copy.
  - **The same album in two folders** in Duplicates (year and format tags like [FLAC] or (320) are ignored, editions like Deluxe stay apart). Clean up moves the extra folder to the trash, but only when Lidarr doesn't use any of its files; when it uses files from both, the card says to sort it out in Lidarr first.
- **Music libraries in your media server:** tracks it lists that aren't on the disk, albums Plex couldn't match, albums without cover art (Refresh). If most of a music library can't be found, one card says so instead of listing every track (usually a missing folder mapping).
- **Jellyfin and Emby music libraries too:** the same three checks (missing tracks, unmatched albums with Refresh, albums without cover art) on all three media servers.
- The Folder check now names your media server (it said "Plex" for Jellyfin and Emby too).
- **Downloads: "download not needed".** A finished download that Radarr/Sonarr won't import because you already have a copy that's as good or better (for example a second release grabbed as an upgrade, then a better one imported first) used to show as "waiting to import" with an Import button. Now it gets its own card that says what you have against what was downloaded (with custom format scores) and offers **Delete download**: the files go to the trash (Put back works), it leaves the download client and the queue, and it is **not** blocklisted, so no new search starts. Private or protected torrents are only taken out of the queue and keep seeding. Library Doctor checks again that your copy is still there before it deletes anything.

- **Deep check (new).** The nightly scan only sees a file's size and length; a deep check plays the whole file through with ffmpeg (nothing is written or changed) and finds damage in the middle. Files that stop early, won't play at all, or throw lots of decode errors get a **File Health card ("Damaged") with Replace**, which works like any other Replace (trash first, then Radarr/Sonarr search, and it counts towards "release groups to avoid"). A few errors give a softer "Some errors" card to check by eye. Three ways to use it:
  - **Deep check** button on every File Health card, and **Check a folder…** at the top of File Health (pick any folder inside your media folder).
  - **Settings → Deep check → Check new downloads when they're imported** (off by default).
  - **Settings → Deep check → Check the whole library, a bit each night**, inside a time window you pick (off by default). It carries on where it stopped the next night, newest files first, and shows how many are done and roughly how many nights are left. Files are checked again after 1, 3, 6 or 12 months (or never); changed files always are.
  - One file at a time, at the lowest priority, half the CPU cores at most (and never more than the container's `cpus:` limit). **Waits while someone is watching** on Plex, Jellyfin or Emby. A file that needs more memory than the container has free is skipped with a note instead of failing, and a check the system stops is never counted as damage.
- **Tdarr health-check errors in File Health.** If Tdarr is set up and its own health check (Library settings → Health check) finds an error, the file gets the same Damaged card with Replace. When Library Doctor's own deep check later finds the file fine, Tdarr's older error is dropped.

## 0.2.3 (beta)

- **Jackett support.** Settings → Indexers → Jackett: address, API key and (only if you set one in Jackett) its admin password. Test says how many indexers are set up.
- **App Health: Jackett indexers that failed on their last search.** Cloudflare blocks are grouped into one card that says whether Jackett has FlareSolverr set up and what to do; other errors (site down, timeouts) are listed in a second card with each indexer's own error. This needs the admin password if Jackett has one; with only the API key, Library Doctor can see which indexers are set up but not which ones fail.
- **App Health: Radarr/Sonarr indexers that point at a Jackett indexer you removed.** They fail on every search; the card has a Turn off button (the indexer stays set up in Radarr/Sonarr). Works with just the API key.
- **Seerr support (also Overseerr and Jellyseerr: same API).** Settings → Optional apps → Seerr (address + API key); Test says how many reports are open.
- **Problem reports from Seerr in File Health.** When someone reports a problem in Seerr (won't play, wrong audio, subtitles), it shows on Library Doctor's own card for that file ("Also reported in Seerr by…") when Library Doctor found the problem too, or on a card of its own when it didn't (Replace, or Mark resolved in Seerr if the file is fine). Replace comments on the report and resolves it in Seerr.
- **"Requested by" on Duplicates and Unwatched**, from the newest Seerr request, so you don't clean up something someone just asked for.
- **Replacing a requested film marks it "processing" in Seerr** until the new copy arrives (Seerr marks it available again by itself).
- The Replace confirmation no longer says the new copy "downloads in the night window" (that was the author's own download schedule).

## 0.2.2 (beta)

- **Works without Radarr or Sonarr (report-only mode).** Only a media server (Plex, Jellyfin or Emby) is needed to scan now. Without Radarr/Sonarr, Library Doctor still finds missing, duplicate, broken and virus files, metadata problems and space hogs, and a note on the main screen says what isn't checked (audio language, cut-short files, subtitles, missing episodes, stuck downloads) and that Replace/Search need Radarr or Sonarr. Broken-file cards say to get a new copy yourself, and the Downloads and Subtitles tiles say "Needs Radarr or Sonarr" instead of "All clear", and File Health counts "to look at" instead of "to replace".
- Folder check says "Your app lines up" when there's only one app (was "All 1 apps line up").

## 0.2.1 (beta)

- **Synology tested** (DSM 7.2.2, Container Manager): the README has step-by-step Synology instructions, including the two things that stop most installs (create the `config` folder first, and give your own user Read/Write on the shares).
- **Clearer message when Library Doctor can't write its settings folder:** if the folder already belongs to the right user, or a NAS permission list (ACL) is in the way, it now says exactly what to change on Synology or TrueNAS, instead of telling you to change PUID/PGID.
- **Put back restores a quarantined program file's permissions**, and on folders with a NAS permission list (Synology, TrueNAS) the Virus Scan no longer changes a file's permissions at all (that would wipe the permission list).
- **Settings has two more named sections:** **Indexers** (Prowlarr, with Jackett shown as coming soon) and **Download clients** (SABnzbd, NZBGet, qBittorrent, Transmission). **Optional apps** now holds Bazarr, Tautulli and Tdarr.

## 0.2.0 (beta)

- **Settings has clearer sections:** **Media server** (Plex, Jellyfin and Emby side by side: pick yours; each keeps its own address while you switch), **Radarr, Sonarr & Sportarr** (with Lidarr shown as coming soon: music isn't checked yet), then **Optional apps**.
- **Jellyfin and Emby support.** Settings → Media server: pick Plex, Jellyfin or Emby, paste the server's API key, press Test. Every check runs on all three. On a test library scanned side by side, Plex, Jellyfin and Emby gave the same findings (duplicates across folders, broken, too short and wrong-language files, app warnings), and a duplicate clean-up through Jellyfin was confirmed by Jellyfin afterwards. Open in Jellyfin/Emby buttons go to the item's page.
- Fixes that only exist in Plex are hidden on Jellyfin/Emby: Split, Pick posters, Use Sonarr's titles, Fix Plex's listing, Plex tidy-up and the backup reminder. Season-poster and episode-title cards offer Refresh instead.
- Messages name your server ("Jellyfin checked: 1 version left", "Open in Emby"); "Fix Match" is "Identify" there.
- Jellyfin and Emby take a minute or two to notice moved files, so the check after a clean-up waits up to about 4 minutes on them (1 minute on Plex).
- Under the hood: every request to the media server now goes through one place. Plex behaves exactly as before (checked request by request against 0.1.15).

## 0.1.15 (beta)

- **Fixed:** if Library Doctor restarted while a clean-up or replace was still being checked, that item stayed "Checking…" for ever and its card was hidden (the tile still counted it). Unfinished checks are now marked "Interrupted" at start-up and the card comes back.
- **Warning when you keep a copy Radarr/Sonarr can't see.** If you press "Keep this one instead" on a copy in a different folder from the file Radarr/Sonarr track, the card now warns that they'll think it's missing and may download it again, and the clean-up message says so too.
- **Restore now tells Radarr/Sonarr the file is back.** Before, a restored file stayed "missing" in Radarr/Sonarr, so they kept searching for (and could download) a replacement for a file you chose to keep, and checks that read their file info (like the audio language) skipped it. A Replace that was still waiting for a new copy now says "You put the file back" instead of waiting forever.
- The last two "overnight" / "tonight" messages now only mention a download window when `LD_DOWNLOAD_WINDOW_END` is set.

## 0.1.14 (beta)

- **Replace checks Radarr/Sonarr can download first.** If the app has no download client, or no indexer with searches on, Library Doctor now says so and moves nothing, instead of putting the file in the trash and waiting for a copy that can never come. Search for missing episodes and Find a smaller copy check the same.
- **No more "night window" unless you have one:** messages only mention a download window when `LD_DOWNLOAD_WINDOW_END` is set; otherwise they say a copy arrives as soon as your download client gets it.
- **Open in Plex keeps working after Plex renumbers an item.** Plex gives a film or episode a new ID when it merges two entries or adds a file again (after a restore, a clean-up or a replace), which broke the button until the next scan. It now finds the item by its file and opens the right one.
- **"Plex couldn't match this" cards follow the item too:** Refresh no longer fails with "HTTP Error 404" when Plex has merged the item in the meantime, and if Plex has already matched it, the card closes as fixed.
- **Show button on password boxes:** when you create or change the Library Doctor password (and on the login page, Backup passphrase and app keys), press **Show** to see what you typed. On the create/change screens it shows both boxes at once, so you can check they match.

## 0.1.13 (beta)

- **App logos in Settings:** each app row, card, "+ Add" button and the Folder check table now shows the app's logo next to its name.
- **Settings tests your apps when it opens,** so every status dot means something straight away. Notifications are never tested automatically, so nobody gets test messages.
- **Unsaved changes show on the Settings tab:** an orange dot while there's something not saved yet, so you can see it from the other tabs.
- A row whose test passed now shows the app's own reply (for example "Connected to Tautulli v2.19.1").
- **Fixed:** an app that connects but whose folders don't line up stayed green after Test all. It now stays orange ("Connected, folders don't line up").

## 0.1.12 (beta)

- **A new Settings page that uses the whole screen.** A menu on the left (a row of tabs on a phone) jumps to each part: Folder check, Plex & arrs, Optional apps, Notifications, General, Backup and Login. The menu shows how many apps each part has, and an orange count when something needs a look.
- **Apps that work fold down to one line** with a coloured dot (green = connected, orange = folders don't line up, red = test failed, grey = not tested yet), the address, and Test / Edit buttons. A new app, one that isn't set up yet or one whose test failed opens by itself; **Done** folds it back. App cards sit two to a row on wide screens.
- **Test all apps** button tests Plex, every Radarr/Sonarr and the optional apps in one go (not the notifications, so nobody gets test messages).
- **General** is one card: automatic scan time and days, when to send messages, how long the trash keeps files, and your audio language.
- **Folder check** shows one line when every app lines up (details behind "Show details") and the full table only when something is wrong.
- The Save bar says how many unsaved changes there are, and the browser asks before you close the tab with changes not saved.

## 0.1.11 (beta)

- **A cleaner main screen**: the check tiles are now rows, with the icon on the left and the count coloured by how serious it is, and tiles that are all clear are dimmed so the ones with work stand out. The Scans list is a compact timeline (date, items checked, how many to look at). Panels have clearer edges, the tabs are pills with hover and keyboard-focus outlines, and the score is shown once (in the ring). Movement is turned off if your device asks for reduced motion.
- **Fixed:** the count on the Trash tab was grey and squashed; "1 warnings" on App Health now says "1 warning".
- **New logo:** a shelf of books with a pulse running through it, the orange one being the book that needs fixing. In the app, the login page, the browser tab and the Unraid icon.
- README: new screenshots (light and dark) and the tagline "A nightly health check for Plex, Radarr and Sonarr".
- **Removed: Coming Soon check.** The Agregarr trailer picker (which downloaded trailers from YouTube with yt-dlp), the yt-dlp updater and the rest of the Coming Soon check are gone, along with the `/agregarr-bin` mount and the `deno` package in the image. Agregarr's placeholder files are still recognised and never reported as problems.
- **Removed: Sportarr support.** The Sportarr card in Settings and its checks are gone. An old Sportarr entry in your settings is ignored.

## 0.1.10 (beta)

- **The library score in your messages:** the nightly summary (when it has news) and the weekly digest now say the score, how it changed since yesterday or this week, the lowest areas and how many problems keep coming back.
- **Dismiss** button on the "refused a request" warning. It hides the warning until something else is refused; the request stays in the log and the History list.
- **Unraid template:** the 0.1.9 settings (Trusted proxies, Allowed host names, Incomplete folder days) are now in the template's advanced view, and the description mentions the Analysis tab.

## 0.1.9 (beta)

**New**
- **Incomplete folder clean-up (Downloads):** when a download fails or is removed, SABnzbd, qBittorrent, Transmission or NZBGet can leave its half-finished files in the "incomplete" folder, and nothing ever empties it. Library Doctor asks each download client where that folder is, lists what's in it that no client is working on and that nothing has touched for 3 days (`LD_INCOMPLETE_DAYS`), with the size really used on the disk, and offers **Move all to trash** (asks once more first) or **Trash** per item. Everything is checked again just before it's moved, and if any download client can't be reached nothing is offered, because Library Doctor can't tell what's still downloading. qBittorrent's per-category folders are looked inside. `LD_INCOMPLETE_DIRS` adds folders by hand.
- **"Don't have these yet?" in Settings:** under the optional apps, one line each on what Bazarr, Tautulli, Tdarr, Sportarr, Prowlarr, qBittorrent, Transmission, SABnzbd, NZBGet and Gotify add, with a Docker Compose snippet filled in with your user, group, time zone and the media folder Radarr/Sonarr use (Copy button), where to find it on Unraid and TrueNAS, and a step-by-step guide. Library Doctor still never installs anything itself.
- **Analysis tab:** a new page with:
  - **Library overview:** titles, files, total size, movies, episodes, free space.
  - **Library score** out of 100, split into File integrity, Quality, App sync, Metadata and Duplicates, each with what weighs on it most. Small problems are weighted up so they show (1% broken files costs about 25 points). The main ring now shows this score.
  - **Trends:** score over time (a point after every scan, at least daily) with the change over 7 and 30 days, problems found per scan, and storage recovered (freed for good, waiting in the trash, last 30 days).
  - **Problems that keep coming back:** back after a fix, seen again and again between scans, or the same title fixed more than once (ignored cards and running totals left out).
  - **Storage by library** and **Quality by library** (share in HD, resolution and video codec mix), plus **Download CSV**.
- **Best fix / Risk / Space saved** on every card: the recommended fix, how risky it is (No risk / Low risk / Check first, with the reason) and the space it frees (hardlinked copies excluded; Tdarr conversions as an estimate).

**Security**
- **Reverse proxies:** `X-Forwarded-For` and `X-Forwarded-Proto` are now only believed from addresses in the new `LD_TRUSTED_PROXIES`. Before, anyone could send a made-up `X-Forwarded-For` to get round the per-address login lock-out (the overall limit still applied).
- **Login switched off (`LD_AUTH=off`):** Library Doctor now only answers your proxy (`LD_TRUSTED_PROXIES`) or, if that isn't set, local network addresses, so a port opened to the internet by mistake isn't an open door. New `LD_ALLOWED_HOSTS` refuses requests for any other host name (stops DNS rebinding). Refused requests show a red warning on the main screen, and Settings → Login shows what's set.
- **Settings backup:** now either without API keys (restoring keeps the keys already saved) or with the keys encrypted by a passphrase you choose (AES-256, `openssl enc` format, so it can also be opened by hand). Older backup files still restore. The image now includes `openssl`.
- **Logs never show keys:** API keys, tokens, passwords, Discord webhook and Telegram bot URLs are masked in everything Library Doctor logs.

## 0.1.8 (beta)

**New**
- **A closer look before anything leaves the trash for good.** Before deleting a file, Library Doctor checks again and keeps it back (with the reason shown in the Trash screen, the warning banner and the nightly summary) when: the copy a duplicate clean-up kept is no longer on the disk (an upgraded copy in the same folder counts as fine), a replaced file's new copy hasn't arrived or has gone, an old .ts file's new .mkv is missing, or a Plex listing fix didn't finish (so the file in the trash is the only copy). Empty Trash leaves held files too; delete them one by one if you're sure.

**Security**
- The page can no longer be shown inside another website (`frame-ancestors 'none'`, `X-Frame-Options: DENY`), which blocks clickjacking, mainly relevant when the built-in login is switched off behind a proxy. Also `Referrer-Policy: same-origin`, `base-uri` and `form-action` limited to the app itself.
- **Review all fixes → Download CSV:** a file or title starting with `=`, `+`, `-` or `@` is written with a leading apostrophe, so a spreadsheet can't run it as a formula.
- README: create the password straight away after installing, before the port is reachable from elsewhere.
- README: Library Doctor is now in Unraid's Community Applications (search Library Doctor in Apps).

## 0.1.7 (beta)

- **Folder check (Settings):** every app's view of your media side by side with Library Doctor's, ✓/✗ per app with an example file, and **Use suggested mapping** (or **Remove the mapping**) when they don't line up. Runs by itself when you open Settings and after each save.
- **Scan guard:** before every scan the folders are checked again; if Plex's or Radarr/Sonarr's files can't be found at all, the scan stops with a banner pointing to Folder check, instead of filling Missing Files with your whole library. As a second safety net, a scan where most files look missing doesn't show them and says why.
- **Hardlink aware:** files with another link (usually a torrent still seeding) get a **Hardlinked** badge and a note that moving them frees nothing until the torrent goes; two "copies" that are links to the same file are never offered as duplicates; the space totals and the trash only count space that's really freed.
- **Your custom formats decide:** when Radarr/Sonarr have custom formats (TRaSH guides etc.), each duplicate copy is scored by them and the highest score is kept, ahead of resolution; the score is shown on every copy, and a pick against the higher resolution is marked Check, never Sure.
- **Keep both:** duplicate cards say Keep both (or Keep them all) instead of Ignore, for versions you want, like a 4K and a 1080p for phones.
- **Impact line:** Clean up all and Replace all now say what they'll do first: files to the trash, GB freed (hardlinked ones excluded), downloads started, and free space now and after the trash empties.
- **Weekly digest + Pushover:** Settings → Notifications can send messages after scans with news (as before), once a week on Sunday (library health, items to review, fixed this week, disk space, plus anything urgent at once), or both. Pushover added.
- **Trash days in Settings:** keep files in the trash for 3, 7, 14 or 30 days.
- **Download clients:** qBittorrent, Transmission, SABnzbd and NZBGet can be added in Settings. A stuck download now says why (nobody sharing it, the tracker no longer has it, every tracker failing, still fetching details, paused, or downloading slowly with time left; for usenet the client's own status or failure reason), with **Re-announce** for torrents before **Remove & try another**.
- **Checks on import:** every 10 minutes Library Doctor looks at what Radarr/Sonarr just imported; a file that's broken, far too short, the wrong audio language or a program pretending to be a video gets a message straight away and a scan, so the card is there within minutes instead of after the night's scan.
- **Release groups to avoid:** when one group keeps supplying files that had to be replaced (3+ files across 2+ titles in 180 days, and at least a quarter of that group's files in your library), Quality & Space offers **Block it in Radarr and Sonarr** (a "Library Doctor: groups to avoid" release profile).
- **Edition labels:** each copy on a duplicate card shows its edition (Director's Cut, Extended, IMAX…). Editions are normalised (Directors Cut = Director's Cut, Extended Cut = Extended Edition) and also read from plain file names after the year; Remastered isn't an edition.
- **Settings backup:** Settings → Backup downloads everything as a file (API keys included) and restores it, for moving to another server.
- **Unraid template** in `extras/unraid`.

**Fixed**
- Saving Settings also wrote two of Library Doctor's internal caches (the recycle-bin index and the root-folder list) into `config.json`, which could grow it to hundreds of KB. Only real settings are saved now, and the next save shrinks the file.
- qBittorrent 5's login answer (an empty reply instead of "Ok.") is accepted.

## 0.1.6 (beta)

- **App Health update cards:** an "update available" card now shows the installed and new version and:
  - **Update now** when the app can update itself (not in Docker): it runs the app's own update.
  - **How to update** for Docker installs: the exact `docker compose pull` / `up -d` commands with a Copy button, plus notes for pinned image tags, Unraid and Synology. Library Doctor never gets access to Docker itself.
  - **Skip this version:** hides the card until a newer version comes out.
  - Test versions are called out: an app on a develop/nightly branch says so, and how to switch to the stable branch.
- **Audio language (File Health):** flags a film or show made in your language whose only audio is another one (usually a dubbed copy, e.g. an English film with Russian audio only). Untagged audio and foreign-language originals are never flagged; TV is grouped per season. **Replace** moves the files to the trash, blocks that release in Radarr/Sonarr (when it's still in their history) and searches for another copy. Pick your language, or Off, under Settings → Audio language (default English).
- **Replacements are checked too:** when a file replaced for its audio language arrives, its audio is checked; another dubbed copy gives a warning ("its audio is Russian again — try Interactive Search") instead of a ✓. A season replaced at once only shows ✓ when every episode has arrived ("12 of 25 so far" until then).
- **Season gaps (Missing Files):** episodes Sonarr has on its wanted list but never got, one card per show with the seasons as ranges ("Season 2: episodes 6–10 · Season 3: 1, 7, 11, 12"). **Search for these** asks Sonarr to look again (whole seasons as season packs). Aired, monitored episodes only, no specials.
- **Indexer advice (App Health):** an indexer Radarr/Sonarr names as failing in 3+ hourly checks a week that hasn't found anything you downloaded in 90 days gets a card with **Turn it off in Sonarr/Radarr** (it stays set up there).
- **Disk space panel with a forecast:** free space now, and after a week of daily readings how fast the disk fills and roughly when it's full, plus what the open suggestions could free. The nightly summary warns when it's under 60 days. Several disks under the media folder are added up.
- **Same title, different film:** "The Fly (1958)" and "The Fly (1986)" were never grouped (different TMDB ids), but if Plex mismatched one so both sat in one item they'd have looked like two copies. Library Doctor now checks the {tmdb-…}/{imdb-…} tags or the (year) in the names first; different films get a "Plex has put different films together" card with **Split in Plex** instead of a clean-up.

**Fixed**
- A Replace whose film or show was then deleted from Radarr/Sonarr kept being checked every hour; it now says "Removed from Radarr, so there's no new copy to wait for".

## 0.1.5 (beta)

- **App Health (new tile):** every app's own warnings in one place: Radarr, Sonarr and Prowlarr health checks, Bazarr health, Tdarr nodes, and any app that stops answering. "Update available" shows as a quieter card you can ignore. New warnings go to your notifications once a day. Prowlarr can now be added in Settings.
- **Trash expiry warning:** a banner the day before files are deleted for good ("32 GB will be permanently deleted tomorrow — Review now"), counting Library Doctor's trash and the Radarr/Sonarr/qbit_manage recycle bins. The nightly summary includes the recycle bins too.
- **Plex backup reminder:** before a bulk clean-up (clean up all, replace all, Empty Trash, bulk titles/posters) a gentle reminder offers "Back up Plex now", which starts Plex's own database backup. "Don't ask again today" if you're on a roll.
- **Light mode:** follows your device, or pick light/dark with the ☀/☾ button in the top bar.
- **Review all fixes:** one page listing what every suggested fix would do (files to the trash and their size, downloads, conversions, Plex changes), with Download CSV and Print / save as PDF. Nothing runs from it: scans never change anything and every fix waits for your click.
- **Plex tidy-up:** a sidebar button that runs Plex's own housekeeping now: Clean Bundles (artwork and metadata nothing uses any more, such as old replaced posters) and Optimize Database. Plex's "Empty trash" is deliberately left out.

**Fixed**
- **Scan now could stay greyed out until you reloaded the page** when Library Doctor sits behind a login like Authentik and that login had expired. Now any button shows "Your login has expired — reload the page" with a Reload button, Scan now always comes back with a message, and a started scan shows "Scanning…" straight away.

## 0.1.4 (beta)

- Saving Settings keeps any setting the page doesn't show (for example a qBittorrent entry in an older `secrets.json`), instead of dropping it.
- History: the Space saved chart's scale now rounds to whole GB (it could top out at odd values like 465.7 GB).

## 0.1.3 (beta)

- **More notifications:** besides Gotify, the nightly summary (and new Downloads problems) can go to Discord, Telegram, ntfy, any webhook (JSON POST) and email. Add them in Settings → Notifications, each with a Test button; every one you add gets the message.
- **History panel:** space saved over the last 30 or 90 days, issues found and how long scans took, as three small charts with a tooltip per day. It's worked out from what Library Doctor already recorded, so it shows history straight away.
- **Plex editions:** a Theatrical and a Director's Cut (`{edition-...}` or Plex's edition field) are no longer flagged as duplicates. Only copies of the same edition are compared.
- **Automatic scan in Settings:** pick the time and the days of the week, or leave the time empty for no automatic scan. `LD_SCAN_HOUR` still works until you set one.

## 0.1.2 (beta)

- **Downloads check (new tile):** reads every Radarr/Sonarr queue. Finished downloads they won't import by themselves get an **Import** button (only files Radarr/Sonarr has no objection to); torrents still at 0% after a day (or your night window) get **Remove & try another** (blocklist + a fresh search, even for unmonitored episodes). Checked hourly; new problems go to Gotify once a day.
- **Search follow-up:** after "Search for better copies", the Done list shows what happened: downloading, imported (with quality), waiting to import, or nothing found. Only "nothing found" hides the card, for 30 days, then it searches again by itself.
- **Monitor button** on Quality & Space cards when Radarr/Sonarr isn't monitoring the flagged film or episodes (it never upgrades those on its own). Monitors just those episodes, never whole seasons. Card buttons now read Open in Plex, Open in Sonarr, Search, Monitor, Ignore.
- **Tdarr failures card:** files Tdarr couldn't convert, with the reason read from Tdarr's job report and a Retry button. A Tdarr plugin for the common "subtitle codec not supported" failure is in `extras/tdarr`.
- **All recycle bins in the Trash screen:** Radarr's and Sonarr's recycle bins (and qbit_manage's, if it's under your downloads folder) are listed with Put Back, plus one summary chip per bin with size and when it next empties.
- Clearing the Done list keeps jobs that are still running (their follow-up used to stop).
- The nightly Gotify summary no longer calls a problem "new" when a fix was already tried; it lists those as "Still there after a fix".

## 0.1.1 (beta)

- The Space saved and Jobs left rings update straight after a scan or a fix (they could lag by up to 30 seconds).
- If your media is spread over several disks or datasets, the main screen now says so, and clean-up explains why a file can't be moved instead of showing a raw "cross-device link" error.
- README: a Known limitations section.

## 0.1.0 (beta)

First public version.

- Nine checks: missing files, duplicates, metadata gaps, file health, quality & space, subtitles, unwatched, virus scan, Coming Soon.
- Settings page: add Plex, Radarr, Sonarr and the optional apps with a Test button for each.
- Folder mapping with Detect folders, for apps that see your media at a different path.
- Built-in login (create a password on first run), or `LD_AUTH=off` behind another login.
- Space saved and Jobs left rings, 7-day trash, 6-month Keep for unwatched items.
