# docs/

Static site for Disney's Tarzan Recompiled, served by GitHub Pages at <https://nekiklokan.github.io/tarzan-recomp/>. There is no build step, external fonts, CDN, analytics or cookies.

## Files

| Path | Purpose |
|---|---|
| `index.html` | Single-page site with hero, About, Milestones, Tracker, Screenshots, Download and Links sections. Contains the inline tracker snapshot used when `data/tracker.json` cannot be fetched. |
| `styles.css` | Site styling. |
| `app.js` | Fetches `data/tracker.json` and renders the tracker blocks; handles copy buttons and nav scroll-spy. Uses the inline snapshot when `fetch` fails (for example on `file://`). |
| `data/tracker.json` | Source of truth for tracker values, labels, workstreams, milestones, overlays, runs and checksums. |
| `assets/favicon.svg` | Pixel-leaf favicon. |
| `tools/sync_fallback.mjs` | Refreshes the inline fallback blocks in `index.html` from `data/tracker.json` using the renderers in `app.js`. Keeps the checkout's line endings and writes only when a block changes. |
| `technical-notes.md` | Toolchain pins, disc and overlay addresses, build/capture flags, per-run instruction totals and Linux WAV/frame comparison data. Linked from the root `README.md`. |
| `media/*.webp` | 960×720 captures from the Windows x64 build, converted from PNG at quality 84 with no cropping, scaling or compositing. |

Release information (`v0.1.1`, assets and archive SHA-256 values) is in `tracker.json`. The Download buttons and asset filenames in `index.html` are static and must match the release and `tracker.json`.

## Preview locally

```powershell
# Live data from tracker.json
python -m http.server 8765 --bind 127.0.0.1 --directory docs

# Or open docs\index.html directly (file://): the page uses the inline snapshot.
```

## Updating the tracker

Edit `docs/data/tracker.json`:

- `overall.percent`: headline percentage. Keep it equal to the weighted result of `tracks[]`; the page computes the value and warns if the declared value differs by more than 0.05.
- `tracks[]`: weighted workstreams (`weight` sums to 100, `value` 0-100, `state`: `verified` / `wip` / `untested`, `state_label`). Verified workstreams count at full weight and untested ones at 0%.
- `stats[]`: snapshot cards (label, value, detail, state, state_label).
- `milestones[]`: checklist items with `state: "verified" | "untested"` and an evidence `note`, rendered in Milestones and in the milestone table.
- `overlays[]`: slot, member, role, LBA, size, callbacks, SHA-256, variants and state.
- `runs[]`: verification runs table (run, dir, BIOS, frames, native percentage, interpreted/missed, note, state).
- `checksums[]`: checksum rows. A row with `"value": null` and `"pending": true` renders as a pending note without a copy button.
- `meta.snapshot`: snapshot date shown next to the data pill; `meta.version` and `meta.stage` feed the pill and footer.

Over HTTP and GitHub Pages the page reads `tracker.json` on load. After editing it, refresh the `file://` fallback and no-JS copy:

```powershell
node docs\tools\sync_fallback.mjs
```

Always run `sync_fallback.mjs` after changing `tracker.json` and check `git diff docs/index.html`.

## Release metadata

When a release asset changes or a new release is cut:

1. Update `release.tag`, `release.assets`, `release.sha256`, the archive rows in `checksums[]` and `meta.snapshot` in `tracker.json`.
2. Update the static HTML in `index.html`: version badges and facts (`#home`), the `og:description` meta tag, and the Download buttons and filenames (`#download`).
3. If verification numbers changed, update `runs[]`, `stats[]`, `milestones[]`, `tracks[]` and `overall.percent` in `tracker.json`, plus the static verification copy in `index.html`.
4. Run `node docs\tools\sync_fallback.mjs`.
5. Check the Download filenames against the GitHub release: `TarzanRecomp-0.1.1-windows-x64.zip`, `TarzanRecomp-0.1.1-linux-x86_64.tar.gz`, `tarzan-recomp-v0.1.1-src.zip`, `SHA256SUMS.txt`, `RELEASE_MANIFEST.json`.
6. For a release with Linux verification runs, add the rows to `runs[]` (directories `runs/verify_title_linux` and `runs/verify_gameplay_linux`, noting the Xvfb + Mesa llvmpipe setup), add or update the `linux_build` milestone, and keep the note that hardware GPU rendering is untested.

## Notes

- External links point to `github.com/nekiklokan/tarzan-recomp`, `nekiklokan.github.io/tarzan-recomp/`, `github.com/RetroPortingToolKit/psxrecomp`, `github.com/nekiklokan/psxrecomp` and `recomp.fyi`.
- Only `.webp` and `.svg` images are used; no PNGs are added to `docs/`.
- `docs/media/*.webp` are captures from the Windows x64 build and remain the property of their respective owners. Linux captures live outside the repository.
- Captures come from runs `menu_probe`, `title_probe`, `gameplay_moves`, `gameplay_probe1`, `menu_full` and `scph5501_play` via `analysis/site_captures/`. Those run folders, input scripts and source PNGs are local verification artifacts and are not in the repository.
