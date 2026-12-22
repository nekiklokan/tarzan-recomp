# docs/ — Disney's Tarzan Recompiled static site (GitHub Pages root)

Static, self-contained site for the **Disney's Tarzan Recompiled** project (PS1, USA Original, `SCUS-94456`).
No build step, no external fonts, no CDNs, no analytics, no cookies. Target URL: <https://nekiklokan.github.io/tarzan-recomp/>.

## Files

| Path | What it is |
|---|---|
| `index.html` | Single-page site: hero, What is this?, The Plan (field checklist), Tracker, Screenshots, Download, Links, footer. Contains a baked-in fallback snapshot of the tracker. |
| `styles.css` | All styling (canopy jungle greens / sun gold / bark frames / field-journal paper theme). |
| `app.js` | Fetches `data/tracker.json` and re-renders the tracker blocks; handles copy buttons and nav scroll-spy. Falls back to the inline snapshot when `fetch` fails (e.g. `file://`). |
| `data/tracker.json` | **Single source of truth** for tracker numbers, labels, workstreams, milestones, overlay table, verification runs and checksums. |
| `assets/favicon.svg` | Original pixel-leaf favicon (SVG). |
| `tools/sync_fallback.mjs` | Optional Node helper that refreshes the inline fallback blocks in `index.html` from `data/tracker.json` using the renderers in `app.js`. |
| `media/*.webp` | Real 960×720 captures from our Windows x64 static recompilation build, converted lossy WebP (quality 84) from `analysis/site_captures/*.png` with no cropping, scaling or compositing. Do not replace with mockups. |
| `release` data | Release info (`tag v0.1.1`, assets, archive SHA-256) lives in `data/tracker.json`; `checksums[]` is rendered by `app.js`, while the Download buttons and archive hashes in `index.html` are static HTML and must match it. |

## Preview locally

```powershell
# Option A: static server (live tracker.json fetch)
python -m http.server 8765 --bind 127.0.0.1 --directory docs
# open http://127.0.0.1:8765/

# Option B: just open docs\index.html in a browser (file://)
# The page shows the inline fallback snapshot and a "Built-in snapshot (inline fallback)" pill.
```

## Updating the tracker

Edit `docs/data/tracker.json`:

- `overall.percent` — headline percentage. Keep it equal to the weighted result of `tracks[]`; the page computes the weighted result and shows a warning if the declared value drifts by more than 0.05.
- `tracks[]` — the weighted workstreams (`weight` sums to 100, `value` 0–100, `state`: `verified` / `wip` / `untested`, `state_label`).
  Verified workstreams count at full weight, untested ones count as 0% until a verification run covers them. No partial credit is guessed.
- `stats[]` — the snapshot cards (label, value, detail, state, state_label).
- `milestones[]` — checklist items with `state: "verified" | "untested"` and an evidence `note`.
  Rendered twice: as tick boxes in **The Plan** and as rows in the **Milestone ledger** table.
- `overlays[]` — slot, member, role, LBA, size, callbacks (init / update / exit), SHA-256, state.
- `runs[]` — verification runs table (run, dir, BIOS, frames, native %, interpreted/missed, note, state).
- `checksums[]` — rows in the Download checksum table. A row with `"value": null` and `"pending": true` renders as a clearly marked pending note without a copy button; fill `value` and remove `pending` once the release archives are cut.
- `meta.snapshot` — snapshot date shown next to the data source pill; `meta.version` / `meta.stage` feed the pill and footer chips.

After editing `tracker.json`, the live site (over HTTP / GitHub Pages) picks the changes up on reload.
To also refresh the `file://` fallback baked into `index.html` (and keep no-JS visitors in sync):

```powershell
node docs\tools\sync_fallback.mjs
```

Always run `sync_fallback.mjs` after any `tracker.json` change before committing, and check `git diff docs/index.html`.

## Release metadata

`release` and `checksums[]` in `tracker.json` hold the v0.1.1 asset names (Windows x64 zip, Linux x86_64 tar.gz, source zip), archive SHA-256 values and checksum rows. When a release asset changes or a new release is cut:

1. Update `release.tag`, `release.assets`, `release.sha256`, the archive rows in `checksums[]` and `meta.snapshot` in `tracker.json`.
2. Update the matching static HTML in `index.html`: the hero badge and facts (`#home`), the `og:description` meta tag, and the Download buttons and filenames (`#download`).
3. If verification numbers changed, update `runs[]`, `stats[]`, `milestones[]`, `tracks[]` and `overall.percent` in `tracker.json`, plus the static verification copy in `index.html`.
4. Run `node docs\tools\sync_fallback.mjs`.
5. Confirm the release asset filenames in `index.html` match the GitHub release:
   `TarzanRecomp-0.1.1-windows-x64.zip`, `TarzanRecomp-0.1.1-linux-x86_64.tar.gz`, `tarzan-recomp-v0.1.1-src.zip`, `SHA256SUMS.txt`, `RELEASE_MANIFEST.json`.
6. For a release with Linux verification runs, add the Linux rows to `runs[]` (dir `runs/verify_title_linux` / `runs/verify_gameplay_linux`, note the Xvfb + Mesa llvmpipe software OpenGL setup) and a `linux_build` milestone; the site copy should state that hardware GPU rendering is untested.

## Notes

- External links point at `github.com/nekiklokan/tarzan-recomp` (repo, releases, release assets), `nekiklokan.github.io/tarzan-recomp/`
  (Pages tracker), `github.com/RetroPortingToolKit/psxrecomp`, `github.com/nekiklokan/psxrecomp` and `recomp.fyi`.
- Only `.webp` and `.svg` images are used; no PNGs are added to `docs/`.
- `docs/media/*.webp` are real game captures from the Windows x64 build and remain the property of their respective owners; the project is an unofficial fan project. The Linux x86_64 verification captures live outside the repo (release report) and are not embedded on the page.
- Captures come from `runs/menu_probe`, `runs/title_probe`, `runs/gameplay_moves`, `runs/gameplay_probe1`, `runs/menu_full` and `runs/scph5501_play` (via `analysis/site_captures/`), with input scripts under `analysis/inputs/`; those run folders, scripts and source PNGs are local verification artifacts and are not part of the repository.
