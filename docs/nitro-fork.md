# nitro fork notes

This repo is the `nitro`-branded fork of upstream
[`keven1024/015`](https://github.com/keven1024/015), pinned to **v0.17.0**
(upstream commit `db1caa7b2cdfcc9673e0793ec60326601eaf754c`).

- Branch: `nitro-brand`
- Base tag: `0.17.0`
- Deployed image tag: `015-app:0.17.0-nitro.<rev>` (see
  `~/opencode-work/homelab/stacks/015/compose.yaml`)
- A patch against upstream is kept at
  `~/opencode-work/homelab/stacks/015/nitro-brand.patch` for AGPL source
  availability / recovery. Do not lose the local branch; publish the fork or
  share the patch if this instance is ever exposed beyond the tailnet.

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
`git diff --binary db1caa7..HEAD > ...` (replace base commit as appropriate),
and run:

```bash
sudo ~/opencode-work/homelab/scripts/verify-015-cleanup.py
sudo ~/opencode-work/homelab/scripts/health-check.sh
```

Check upstream releases/security notes before bumping; keep the fork diff
small and consider upstreaming a config option for brand/title/logo/theme
colors so the fork can eventually disappear.

## PWA / phone note

The web app is installable via the manifest. Phone share-target/file upload
directly from the OS share sheet still needs a service worker (or an iOS
Shortcut hitting the upload API); use `scripts/nitro-share.py` as the CLI/API
reference in the meantime.
