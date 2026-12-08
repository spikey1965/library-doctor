# Security

## Reporting a problem

If you find a security problem, please report it privately: open the **Security** tab of this repository and press **Report a vulnerability**. Please don't open a public issue for it. I'll reply as soon as I can and say when a fix is out in the changelog.

For anything that isn't a security problem, a normal issue is fine.

## What gets checked

Every build on GitHub runs:

- **CodeQL**, GitHub's code scanner, on the Python and the page's JavaScript
- **Bandit**, a scanner for common Python security mistakes
- **Trivy** on the finished Docker image, for known holes in the packages inside it

Each build's page on the **Actions** tab shows a short summary of what Bandit and Trivy found. The image is rebuilt with the latest Alpine security updates each release.

In December 2026 (0.4.6), the code that moves files, the login and the page were also reviewed line by line for security problems, and every problem found was fixed with a test in `tests/`.

No scanner can prove an app is safe. They catch known kinds of mistakes, so please still report anything that looks wrong.

## How Library Doctor is built to limit damage

- It runs on your own server. There's no Library Doctor account or cloud service.
- It doesn't use the Docker socket, so it can't start, stop or change other containers.
- It talks to the apps you add in Settings, using their API keys, and only to `http://` and `https://` addresses. The only other places it contacts are the notification services you set up (Discord, Telegram, Pushover, ntfy, email, Gotify, webhooks, or Expo for the phone app's alerts). The page itself loads its fonts from Google Fonts.
- It has its own login, with a lock-out after repeated wrong passwords. Set the password as soon as it starts, and don't open the port to the internet. Use a VPN, or a reverse proxy with a login in front.
- Clean-ups move files into a trash folder on the same disk. Nothing is deleted straight away, and anything moved can be put back until the trash empties (7 days by default).
- API keys and settings are kept in files in `/config` that only the container's user can read. Logins and phone app keys are stored as hashes, not as the keys themselves.
- The container starts as root only to give `/config` to your PUID:PGID, then runs as that user.

## Supported versions

Only the latest release gets fixes. Library Doctor is in beta.
