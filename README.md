<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="Library Doctor logo"></p>

# Library Doctor

[![Build image](https://github.com/spikey1965/library-doctor/actions/workflows/docker.yml/badge.svg?branch=main)](https://github.com/spikey1965/library-doctor/actions/workflows/docker.yml) [![Release](https://img.shields.io/github/v/release/spikey1965/library-doctor?include_prereleases)](https://github.com/spikey1965/library-doctor/releases) [![Docker image](https://img.shields.io/badge/ghcr.io-library--doctor-2496ED?logo=docker&logoColor=white)](https://github.com/spikey1965/library-doctor/pkgs/container/library-doctor) [![Licence: MIT](https://img.shields.io/github/license/spikey1965/library-doctor)](https://github.com/spikey1965/library-doctor/blob/main/LICENSE) [![Stars](https://img.shields.io/github/stars/spikey1965/library-doctor?style=flat)](https://github.com/spikey1965/library-doctor/stargazers) [![Website](https://img.shields.io/badge/website-librarydoctor.uk-2bc6b4)](https://librarydoctor.uk/) [![Phone app](https://img.shields.io/badge/phone%20app-how%20to-2bc6b4)](https://mymediabuild.uk/library-doctor-app/) [![Unraid](https://img.shields.io/badge/Unraid-Community%20Apps-F15A2C?logo=unraid&logoColor=white)](https://unraid.net/community/apps?q=library+doctor) [![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/bobgreggr)

A nightly health check for Plex, Jellyfin and Emby, with Radarr and Sonarr. Library Doctor compares what your media server shows with what's really on the disk and what Radarr and Sonarr think they have. Every morning you get one page with everything that needs fixing, and a button to fix most of it.

**[librarydoctor.uk](https://librarydoctor.uk)** · [Try the live demo](https://librarydoctor.uk/demo/) (made-up library, nothing real is changed) · [How it works](https://mymediabuild.uk/library-doctor-plex-library-health-check/) · 💬 [Discord](https://discord.gg/rmuKypgFgB) · ☕ [Buy me a coffee](https://buymeacoffee.com/bobgreggr)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="assets/screenshot-light.png">
    <img src="assets/screenshot-dark.png" width="880" alt="The Library Doctor main screen with a made-up library: a health score of 99.8%, space saved, jobs left, one tile per check, and the duplicates list showing which copy to keep and why">
  </picture>
</p>

> **New in 0.4:** several media servers at once ([#5](https://github.com/spikey1965/library-doctor/issues/5)), it learns what you ignore, a phone layout, and more in the [changelog](CHANGELOG.md).
>
> **Beta.** Built on the author's own home server and now being tested on others. Please [open an issue](../../issues) if something looks wrong. Plex is the most tested.

⭐ Featured under **New Software** in the [selfh.st weekly newsletter](https://selfh.st/weekly/) (20 November 2026). If it's useful to you, a star helps others find it.

<p align="center"><img src="assets/tour.gif" width="880" alt="A quick tour of Library Doctor with a made-up library: the main screen, a damaged film found by File Health, a problem someone reported in Seerr, duplicates with which copy to keep, the naming check with Rename, a stuck download with its reason, and Settings asking before it switches media server"></p>

## What it checks

| Check | What it finds | Needs |
|---|---|---|
| Missing files | Your media server, Radarr or Sonarr list a file that isn't on the disk, and **season gaps**: aired episodes Sonarr wants but never got (Search for these) | Media server + Radarr/Sonarr |
| Duplicates | Two copies of the same film or episode, with which one to keep and why, and who requested it if you use Seerr. Different Plex editions, like Theatrical and Director's Cut, are never counted as duplicates, and neither are different films with the same title, like The Fly 1958 and 1986: if Plex mixed them up you get Split in Plex instead | Media server |
| Metadata gaps | "Episode 5" titles Sonarr knows the name of, things not in Radarr/Sonarr, and **file names that no longer match your Radarr/Sonarr naming format** (a changed title or year, "Episode 1", a temporary Tdarr name), with **Rename** through Radarr/Sonarr; a season whose episode names have all moved along by one is flagged as possibly out of order instead of renamed | Media server + Radarr/Sonarr |
| File health | Broken files, files much shorter than they should be, and **the wrong audio language** (an English film with only Russian audio, a dubbed season), which is also checked within 10 minutes of each import. Replace asks Radarr/Sonarr for a new copy and checks it when it arrives. **Seerr reports:** problems people report in Seerr/Overseerr/Jellyseerr (won't play, wrong audio, subtitles) show on the card for that file, or on their own card when Library Doctor found nothing; Replace closes the report with a note, Mark resolved closes it as fine | Media server + Radarr/Sonarr |
| Music (optional) | Albums Lidarr wants but never got (Search), tracks it lists that aren't on the disk (Rescan), broken or cut-short tracks (Replace), albums with a few low-quality tracks, the same album in two folders, and music your media server can't match or has no cover art for | Lidarr, and/or a music library in Plex, Jellyfin or Emby |
| Quick test | Cut-off downloads, files that won't open and badly damaged parts: plays 6 seconds at the start, 25/50/75 % and near the end (a few seconds a file, 4K up to about 15). New downloads by default; optionally the whole library in the night window, each file once, then new and changed ones; or a file or folder on demand. It can't see damage between the samples; the Deep check finds that | Nothing extra (ffmpeg is built in) |
| Deep check (optional) | Damage in the middle of a file: plays the whole file through with ffmpeg (nothing is changed). On demand for a file or folder, for new downloads, or a bit each night through the whole library; waits while someone is watching. Damaged files get a File Health card with Replace. Tdarr's own health-check errors show up the same way | Nothing extra (ffmpeg is built in) |
| Quality & space | Files far bigger than usual, old .ts/.avi files (Convert to MKV, no re-encoding), episodes much worse than their season, Find a smaller copy, and release groups whose files keep having to be replaced (Block it) | Media server + Radarr/Sonarr |
| Subtitles | Subtitle files that are only adverts, names that no longer match the video, what Bazarr is still looking for | Bazarr |
| Unwatched | What nobody has played in a year, biggest first, with who requested it if you use Seerr. It never deletes anything. With Tracearr it works on Jellyfin and Emby too | Tautulli or Tracearr |
| Virus scan | Programs pretending to be films (film.mkv.exe), and ClamAV on every new file | ClamAV (optional) |
| App Health | Each app's own warnings (Radarr/Sonarr/Prowlarr health, Bazarr, Tdarr nodes), apps that stop answering, updates (with Update now, or the Docker commands to copy), indexers that keep failing and never find anything, Jackett indexers whose last search failed (Cloudflare blocks are grouped, with the FlareSolverr fix), and Radarr/Sonarr indexers that point at one you removed from Jackett (Turn off) | Radarr/Sonarr (Prowlarr and Jackett optional; Jackett's failing indexers need its admin password if you set one) |
| Downloads | Radarr/Sonarr queue problems: finished downloads they won't import (Import button), downloads that are stuck, with the reason from your download client (no seeds, tracker error, slow, usenet failure) and Re-announce / Remove & try another, and leftovers in the download clients' incomplete folder | Radarr/Sonarr (qBittorrent, Transmission, SABnzbd, NZBGet optional) |
| Disk space | Free space now and, after a week of daily readings, how fast it fills and roughly when it's full | — |

Tdarr (Convert with Tdarr) is optional too. For the nightly summary you can add any of Gotify, Discord, Telegram, ntfy, a webhook or email in Settings → Notifications.

### No Radarr or Sonarr?

Library Doctor works with just Plex, Jellyfin or Emby (new in 0.2.2). It then runs in **report-only mode**: it still finds missing files, duplicates, broken files, programs and fake videos, metadata problems (unmatched items, blank posters) and space hogs, and duplicate clean-ups still go to the trash. Without Radarr or Sonarr it can't replace a file or search for a new copy, and it doesn't check the audio language, cut-short files, subtitles, missing episodes or stuck downloads. Add them in Settings any time to switch those on.

## Nothing is deleted without asking

- Library Doctor **only reads** from your apps until you press a fix button.
- Every clean-up **moves** files into its own trash (`.library-doctor-trash` inside your media folder, same disk, so it's instant). You can put anything back for 7 days (3, 7, 14 or 30 in Settings), then the trash empties itself, but only after a closer look: a file is kept back if the copy that was kept is gone, a replacement hasn't arrived yet, or it would be the only copy.
- Suggestions are marked **Sure** (a tiny broken copy, a leftover temp file) or **Check** (two good copies, have a look first).

## Install (Docker Compose)

**Step-by-step guides with screenshots:** [Docker Compose](https://mymediabuild.uk/how-to-install-library-doctor-docker-compose/) (any Linux server, TrueNAS, Raspberry Pi) · [Synology](https://mymediabuild.uk/how-to-install-library-doctor-synology/) · [Windows (Docker Desktop)](https://mymediabuild.uk/how-to-install-library-doctor-windows/)

1. Make a folder, save this in it as `compose.yaml` and change the three lines marked `CHANGE` ([the full file](compose.yaml) also lists the optional settings):

   ```yaml
   services:
     library-doctor:
       image: ghcr.io/spikey1965/library-doctor:latest
       container_name: library-doctor
       restart: unless-stopped
       ports:
         - "8790:8790"
       environment:
         - PUID=1000                   # CHANGE: the user and group that own your media folders
         - PGID=1000                   #         (find them with: ls -ln /path/to/media)
         - TZ=Europe/London            # CHANGE: your time zone (the nightly scan runs at 03:00 local time)
         - LD_SCAN_HOUR=3              # hour of the nightly scan
         - LD_TRASH_DAYS=7             # how long cleaned-up files stay in the trash before they're deleted
       volumes:
         - ./config:/config            # settings, password and the database live here
         - /path/to/media:/media
       read_only: true
       tmpfs:
         - /tmp
       security_opt:
         - no-new-privileges:true
   ```

   - `PUID` and `PGID`: the user and group that own your media (run `ls -ln /path/to/media`; the two numbers after the permissions)
   - `TZ` your time zone
   - `/path/to/media` the folder that holds your films and shows
2. Start it:
   ```sh
   docker compose up -d
   ```
3. Open `http://<your-server>:8790` and **create a password**. You'll need the one-time **setup code** from the container log (`docker logs library-doctor`) or from `config/setup-code.txt`, so nobody else can create the password first. Then add your media server (Plex, Jellyfin or Emby) under **Settings**, plus Radarr and/or Sonarr if you have them (recommended, see *No Radarr or Sonarr?* above). Press **Test** on each one, then **Save** and **Scan now**.

After that it scans by itself every night at 3am.

### Unraid

Library Doctor is in **Community Applications**: open **Apps**, search **Library Doctor** and click Install. Set **Media** to the share that holds your films and shows (e.g. `/mnt/user/data/media`); PUID 99 / PGID 100 are Unraid's defaults. Then open the WebUI and set a password, using the setup code from the container's log (click the Library Doctor icon → **Logs**).

If it doesn't show up yet (new apps appear after the next Community Applications update), use **Docker → Add Container → Template repositories**, add `https://github.com/spikey1965/unraid-templates`, and pick **library-doctor**.

### Synology (DSM 7.2, Container Manager)

The [Synology guide](https://mymediabuild.uk/how-to-install-library-doctor-synology/) has these steps with screenshots and a video. Synology works, but two of its habits trip people up, so do these in order:

1. **Package Center:** install **Container Manager** (it creates a shared folder called `docker`).
2. **Give your user Read/Write on the shares.** Control Panel → Shared Folder → **docker** → Edit → **Permissions** → tick **Read/Write** for your own user. Do the same for the share with your films and shows (e.g. `media`). Being an administrator isn't enough: inside a container your user isn't in the administrators group, so without this Library Doctor can't write its own settings.
3. **File Station:** inside `docker`, make a folder `library-doctor`, and inside that a folder **`config`**. Synology's Docker doesn't create missing folders for you (otherwise it stops with *Bind mount failed: … does not exist*).
4. **Find your IDs:** your user is usually **1026** and the users group **100**. To be sure, enable SSH (Control Panel → Terminal & SNMP) and run `id`.
5. **Container Manager → Project → Create:** name `library-doctor`, path `/volume1/docker/library-doctor`, source **Create docker-compose.yml**, paste the compose file above with `PUID=1026`, `PGID=100` and your media share as `/volume1/media:/media`. Build, then open `http://your-nas:8790` and set a password, using the setup code from the container's **Log** tab.

Keep Library Doctor's port on your home network (don't forward it on your router).

### Mount your media as one folder

Library Doctor needs to see your films and shows inside **one** mount (for example `/mnt/media` with `movies/` and `tv/` inside it), mounted read-write. Clean-up moves files with a rename, which only works within one disk or dataset. If your films and shows are on different disks, mount their common parent folder.

### Folder mapping

Your apps may see the same files at different paths (Plex might say `/data/movies`, Radarr `/movies`, Library Doctor `/media/movies`). **Settings → Folder check** does this for every app at once: it asks each app for a few real files, applies that app's mapping and looks for them under `/media`, with ✓ or ✗ per app and a **Use suggested mapping** button when something's off. It runs by itself when you open Settings and after every save. You can also press **Detect folders** on one app's card, or add a mapping by hand.

Before every scan Library Doctor checks again: if it can't find Plex's or Radarr/Sonarr's files at all, the scan stops with a message instead of reporting your whole library as missing.

## Put it on your phone or computer

Library Doctor works as an app: it opens full screen in its own window, with its own icon. Press **Get the app** at the top of the page (the phone icon on a phone) for the steps on your device:

- **iPhone and iPad:** Safari → **Share** → **Add to Home Screen**.
- **Android:** Chrome menu **⋮** → **Install app** (or **Add to Home screen**).
- **Computer:** in Chrome or Edge, the **install icon** at the right of the address bar.

Browsers only install apps from an **https://** address (or `localhost`). Opened as plain `http://192.168.x.x:8790`, an iPhone can still add it to the home screen, and Chrome can make a shortcut that opens as a window. For the full app everywhere, put Library Doctor behind a reverse proxy with HTTPS. If you sign in through Authentik or Authelia, sign in once inside the app.

## Roadmap

No dates, just the order things are likely to happen. Ideas and offers to test are welcome in [Issues](https://github.com/spikey1965/library-doctor/issues). What's already been added is in the [changelog](CHANGELOG.md).

- **Coming:** a Library Doctor app in the App Store and Google Play. Until then, [put it on your phone](#put-it-on-your-phone-or-computer) from the browser.
- **Being considered:** Unmanic support (like Tdarr's); a Home Assistant card.

## Known limitations

It's a beta, so check these before you start:

- **The trash is a rename, never a copy.** Clean-up, Replace and Convert to MKV move files into a `.library-doctor-trash` folder on the same disk or share, so nothing is copied. If your films and shows are separate mounts (for example `/mnt/movies:/media/movies` and `/mnt/tv:/media/tv`), each one gets its own trash folder at its top (since 0.3.1), with a `.plexignore` and `.ignore` inside so Plex, Jellyfin and Emby don't pick up the trashed copies. A mount that's read-only can be scanned but not cleaned up.
- **Jellyfin and Emby.** Every check works on all three servers, but a few fixes only exist in Plex and are hidden on Jellyfin/Emby: Split (films Plex put together), Pick posters (Jellyfin/Emby get Use the show's poster and Copy poster from your main Plex instead), Use Sonarr's titles, Fix Plex's listing, Plex tidy-up and the Plex database backup reminder. Jellyfin and Emby take a minute or two to notice moved files, so the check after a clean-up waits longer there. Emby needs its libraries' metadata downloaders on (the default when you add a library in Emby), or every item shows as not matched.
- **Tested on TrueNAS, a Debian server, Synology DSM 7.2** (Container Manager) **and Windows 11** (Docker Desktop), the last two in a test setup. Unraid and Raspberry Pi (ARM) haven't been tried by the author yet. If you run one of those, or a real Synology, an issue saying how it went (good or bad) helps a lot.
- **Hardlinks.** A file that's also hardlinked elsewhere (typically a torrent that's still seeding) frees no space when it's moved. Library Doctor marks these as Hardlinked, never offers two links to the same file as duplicates, and doesn't count them in the space totals. Replacements made by Radarr itself (Find a smaller copy) can't be checked this way yet.
- **Deep check is slow on purpose.** It plays every file through, one at a time, at the lowest priority. A 2-hour 1080p film takes a few minutes with a few CPU cores, and 4K HEVC can take as long as the film itself on one core. With `cpus: 1` a whole big library would take months of nights, so give the container more cores if you switch on the nightly check, or just use it for new downloads and on demand. A 4K file needs about 330 MB of free memory to play through; with a lower `mem_limit` those files are skipped (and say so) instead of failing.
- **Sleeping disks.** The scan never reads your video files; it only checks they exist and their size (and reads small subtitle files). On a NAS whose disks spin down, that can still wake them, so pick fewer days under Settings → Automatic scan (once a week is fine).
- **Radarr/Sonarr v3 API.** It talks to the current Radarr and Sonarr (including Sonarr 5). Very old versions may not work.
- **English and the author's library.** The checks were tuned on one real library of about 7,500 films and episodes. If a check flags something that's actually fine, press Ignore and please open an issue.

## Behind a reverse proxy or SSO

Library Doctor has its own login. If Authentik, Authelia or your proxy already protects it, you can switch the built-in login off with `LD_AUTH=off`. Only do that when something else is in front: Library Doctor can move files.

Behind a reverse proxy, also set:

- `LD_TRUSTED_PROXIES` to your proxy's address (e.g. `172.18.0.5` for a proxy container, `127.0.0.1` for one on the same host). Use the exact address where you can: a whole range like `172.16.0.0/12` also covers Docker's own gateway addresses, which outside visitors can show up as on some setups. Only then are `X-Forwarded-For` / `X-Forwarded-Proto` believed, so the login lock-out sees each visitor's real address. With `LD_AUTH=off`, Library Doctor then answers **only** those addresses; without it, only local network addresses.
- `LD_ALLOWED_HOSTS` to the name you open it by (e.g. `ld.example.com`). Requests for any other name are refused, which stops a web page from making your browser talk to Library Doctor (DNS rebinding). Strongly recommended with `LD_AUTH=off`. IP addresses and `localhost` always work. Since 0.4.6, with `LD_AUTH=off` and this left empty, Library Doctor only answers IP addresses and local names (like `tower` or `nas.local`), so set it if you open Library Doctor by a real domain name.

Refused requests show a red warning on the main screen for a week.

## Settings (environment variables)

| Variable | Default | What it does |
|---|---|---|
| `TZ` | UTC | Time zone for the nightly scan |
| `LD_SCAN_HOUR` | `3` | Hour of the automatic scan until you set a time and days in Settings → Automatic scan (an out-of-range value like `99` turns it off) |
| `LD_TRASH_DAYS` | `7` | Days before the trash empties itself, until you pick 3, 7, 14 or 30 in Settings → Trash |
| `LD_KEEP_DAYS` | `182` | How long "Keep" hides an unwatched item |
| `LD_AUTH` | `on` | `off` = no built-in login (only behind another login) |
| `LD_TRUSTED_PROXIES` | (empty) | Your reverse proxy's address(es)/ranges, comma-separated. See Behind a reverse proxy |
| `LD_ALLOWED_HOSTS` | (empty) | The name(s) you open Library Doctor by, comma-separated; other names are refused |
| `LD_PORT` | `8790` | Port inside the container |
| `LD_CLAMD_HOST` / `LD_CLAMD_PORT` | `127.0.0.1` / `3310` | Your ClamAV (clamd), for the Virus Scan check |
| `LD_CLAM_ROOT` | `/scandir` | Where ClamAV sees the same media folder |
| `LD_SNOOZE_DAYS` | `30` | After "Search for better copies" finds nothing, hide the card this long, then search again |
| `LD_DOWNLOAD_WINDOW_END` | (unset) | If downloads only run at night, the hour the window ends (e.g. `7`); a torrent is "stuck" after a whole window at 0%. Unset = after 24 hours |
| `LD_QUEUE_NOTIFY_HOUR` | `8` | Hour the Downloads check sends new problems to your notifications (the window end, if set) |
| `LD_PROTECT_TAGS` | (empty) | qBittorrent tags never offered for removal, comma-separated (private torrents never are) |
| `LD_INCOMPLETE_DAYS` | `3` | Days an item in the incomplete folder must be untouched (and unknown to every download client) before it's offered for the trash |
| `LD_INCOMPLETE_DIRS` | (empty) | Extra incomplete folders to check, comma-separated, as Library Doctor sees them (the download clients' own folders are found by themselves) |

Everything else (apps, API keys, folder mapping) is set on the Settings page and saved in `/config/config.json`. API keys stay on your server and are never shown again after saving.

## Updating

```sh
docker compose pull && docker compose up -d
```

## Thank you

Library Doctor talks to Plex, Jellyfin, Emby, Radarr, Sonarr, Lidarr, Bazarr, Prowlarr, Jackett, FlareSolverr, Seerr (and Overseerr and Jellyseerr), Tautulli, Tracearr, Tdarr, ClamAV, qBittorrent, SABnzbd, NZBGet, Transmission, Gotify, Discord, Telegram, ntfy and Pushover, and uses ffmpeg. It isn't connected to any of those projects.

The app logos in Settings come from [dashboard-icons](https://github.com/homarr-labs/dashboard-icons) (Apache-2.0). Each logo is a trademark of its owner.

Library Doctor is free and always will be. If it saves you some time, a ⭐ helps other people find it, and you can [buy me a coffee](https://buymeacoffee.com/bobgreggr) ☕ (no pressure).

Made by [My Media Build](https://mymediabuild.uk). Licensed under AGPL-3.0-or-later, see [LICENSE](LICENSE). Up to and including v0.4.10 it was released under the MIT licence.
