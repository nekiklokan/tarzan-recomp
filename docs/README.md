# docs/ — Disney's Tarzan Recompiled static site (GitHub Pages root)

Static, self-contained site for the **Disney's Tarzan Recompiled** project (PS1, USA Original, `SCUS-94456`).
No build step, no external fonts, no CDNs, no analytics, no cookies. Target URL: <https://neck0l.github.io/tarzan-recomp/>.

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
| `release` data | Release info (`tag v0.1.0`, assets, archive SHA-256) and checksums live in `data/tracker.json` and are rendered by `app.js`. |

## Preview locally

```powershell
# Option A: static server (live tracker.json fetch)
python -m http.server 8765 --bind 127.0.0.1 --directory E:\tarzan_recomp\docs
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

## After the release is packaged

1. Put the real SHA-256 values of `TarzanRecomp-0.1.0-windows-x64.zip` and `tarzan-recomp-v0.1.0-src.zip` into the two pending rows of `checksums[]` in `tracker.json` (replace `"value": null` with the hex digest, remove `"pending": true`, set `"copy": true`) and into `release.sha256`. Update the `Release metadata` row note if the manifest adds anything.
2. If the final verification numbers (native %, frames, run folder names) changed after the last verification run, update `runs[]`, `stats[]`, `milestones[]`, `tracks[]`, `overall.percent`, and the static hero facts + Download card copy in `index.html` (see the project's internal site report for the exact places; it is kept outside the published `docs/` tree).
3. Run `node docs\tools\sync_fallback.mjs`.
4. Confirm the release asset filenames in `index.html` (Download buttons) still match the GitHub release:
   `TarzanRecomp-0.1.0-windows-x64.zip`, `tarzan-recomp-v0.1.0-src.zip`, `SHA256SUMS.txt`, `RELEASE_MANIFEST.json`.

## Notes

- External links point at `github.com/neck0l/tarzan-recomp` (repo, releases, release assets), `neck0l.github.io/tarzan-recomp/`
  (Pages tracker), `github.com/RetroPortingToolKit/psxrecomp`, `github.com/neck0l/psxrecomp` and `recomp.fyi`.
- Only `.webp` and `.svg` images are used; no PNGs are added to `docs/`.
- `docs/media/*.webp` are real game captures and remain the property of their respective owners; the project is an unofficial fan project.
- Captures come from `runs/menu_probe`, `runs/title_probe`, `runs/gameplay_moves`, `runs/gameplay_probe1`, `runs/menu_full` and `runs/scph5501_play` (via `analysis/site_captures/`), with input scripts under `analysis/inputs/`; exact provenance (run, frame, SHA-1) is recorded in the project's internal site report.
