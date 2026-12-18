# nitro fork notes

This repo is the `nitro`-branded fork of upstream
[`keven1024/015`](https://github.com/keven1024/015), pinned to **v0.17.0**
(upstream commit `db1caa7b2cdfcc9673e0793ec60326601eaf754c`).

- Branch: `nitro-brand`
- Public fork branch: <https://github.com/kashcmdd/015/tree/nitro-brand>
  (`fork` remote in the local checkout; `origin` stays upstream `keven1024/015`)
- Base tag: `0.17.0`
- Deployed image tag: `015-app:0.17.0-nitro.<rev>` (see
  `~/opencode-work/homelab/stacks/015/compose.yaml`)
- Public deployment: <https://015.nitrocmd.app> (Cloudflare Tunnel to
  `127.0.0.1:8101`, no Cloudflare Access; share links use this origin via
  `site.url`). The tailnet URL `https://nitro.taild1c05c.ts.net:8472` remains
  reachable. The fork branch above is public for AGPL source availability;
  `~/opencode-work/homelab/stacks/015/nitro-brand.patch` remains a patch backup.
- Public-exposure guardrails: 10 GiB upload cap (8 GiB Prometheus/health-check
  alert), 30-day max share expiry, image conversion disabled, tailnet-verified
  client IP via `X-Forwarded-For` from the tunnel/Docker bridge.

## Fork delta (keep small)

- Original layout/typography retained; only Lattice Night Chart colors and
  Lattice logo/favicon/apple-touch icons (`front/assets/css/main.css`,
  `front/public/*`, `front/composables/useSeo.ts`).
- Backend caps share expiry at 30 days (`backend/internal/controllers/share.go`).
- Share expiry presets include 7 days (5m / 1h / 1d / 3d / 7d).
- Basic PWA manifest (`front/public/manifest.webmanifest`, linked in `useSeo.ts`).
- Operator helpers: `scripts/nitro-share.py` (upload CLI) and
  `scripts/nitro-admin.py` (list/revoke shares via Redis + uploads).

## Rebase / upstream update

```bash
cd ~/opencode-work/015
git fetch origin
git branch backup-nitro-brand
git rebase --onto origin/main 0.17.0 nitro-brand   # resolve conflicts if any
# rebuild image from homelab:
sudo ~/opencode-work/homelab/scripts/rebuild-015.sh 015-app:<new-version>-nitro.1
```

Then update the pinned version/tag in `~/opencode-work/homelab/stacks/015/`
(`compose.yaml`, `README.md`, `docs/host.md`), refresh
`stacks/015/nitro-brand.patch` with
`git diff db1caa7..HEAD > ...` (replace base commit as appropriate; keep
the patch text-only — binary assets live in the fork),
and run:

```bash
sudo ~/opencode-work/homelab/scripts/verify-015-cleanup.py
sudo ~/opencode-work/homelab/scripts/health-check.sh
```

Check upstream releases/security notes before bumping; keep the fork diff
small and consider upstreaming a config option for brand/title/logo/theme
colors so the fork can eventually disappear.

## PWA / phone note

The web app is installable via the manifest (`front/public/manifest.webmanifest`)
and registers a small service worker (`front/public/sw.js`) that implements the
Android/Chrome Web Share Target: sharing files or text to the installed `nitro`
PWA stores the payload in Cache Storage, redirects to the upload/text page, and
the page consumes it into the existing form. iOS does not support Web Share
Target; use the installed PWA's upload sheet or add an iOS Shortcut against the
API (use `scripts/nitro-share.py` as the request reference).
