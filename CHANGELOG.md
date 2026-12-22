# Changelog

## v0.1.1 - 2026-12-22 (alpha)

Linux x86_64 support, and the Windows x64 build rebuilt and re-verified at
the same version.

### Added

- Native Linux x86_64 release build of the same static recompilation: GCC
  12.2, CMake 3.25, Ninja 1.11, glibc 2.36, SDL3 3.4.10 linked in. Built on
  Debian 12 from the existing pins (`psxrecomp` `80b80138`, `recomp-ui`
  `6b3e908`); no submodule changes and no source changes to the generated
  game code.
- Portable Linux package `TarzanRecomp-0.1.1-linux-x86_64.tar.gz` (ELF
  `TarzanRecomp`, assets, bundled OpenBIOS, input maps, mod catalog, docs,
  desktop entry), cut by `tools/package_release.py --platform windows|linux|all`
  together with the Windows zip and source zip.
- Linux build-from-source and run instructions in `README.md`,
  `packaging/release/START_HERE-linux.txt`, and `tools/verify_linux.sh` to
  reproduce both Linux verification runs from an extracted package.
- `launcher.json` now records both platform packages; `.recomp.json` lists
  `Windows` and `Linux` targets and points at the v0.1.1 release.

### Verified on Linux x86_64

Test setup: release tar.gz extracted to a clean folder, Debian 12 container,
Xvfb 1280x800x24 with Mesa 22.3.6 llvmpipe software OpenGL 4.5 core,
`LIBGL_ALWAYS_SOFTWARE=1`, `SDL_AUDIODRIVER=dummy`, OpenBIOS, 960x720
captures.

- Title route (`title_probe.txt`, `runs/verify_title_linux`): exit 0, 13,001
  VBlank rows, 5,406,724,684 native (99.980%), 1,071,989 interpreted - the
  same counts as the Windows `verify_overlays` run.
- Gameplay showcase route (`gameplay_final.txt`, `runs/verify_gameplay_linux`):
  exit 0, 14,451 VBlank rows, 5,948,804,274 native (99.972%),
  1,646,727 interpreted - the same counts as the Windows
  `verify_overlays_gameplay` run.
- Captured frames show the title menu, story FMV, "Welcome to the Jungle"
  card and Level 1 gameplay (run, jump, pickups, climb, pause/unpause);
  3 of 11 title-route frames are byte-identical PNGs to the Windows baseline and the rest differ only by OpenGL rounding (llvmpipe vs AMD driver, at most 21 LSB in a channel); the 9 showcase frames show the same scenes, HUD, positions and pause menu with rounding differences of at most 28 LSB. Both captured WAVs are byte-identical to the Windows baseline.
- Captured WAVs are non-silent on both routes (see the release report for
  RMS/peak figures); audio was not checked by ear.
- Not tested on Linux: hardware GPU rendering, Wayland, non-Debian
  distributions, SCPH-5501 image (OpenBIOS only), clicking through the
  launcher.

### Verified on Windows x64

- Release executable rebuilt at 0.1.1 with the existing `cmake-clang-v1`
  toolchain and the same flags (`SCPH-5501` image, `PSX_SHELLWIN_INTERP=ON`,
  static overlays: 8,526 variants in 3 files).
- Re-ran both AOT-static capture routes on the rebuilt executable: title route 13,001 VBlank rows, 5,406,724,684 native (99.980%), 1,071,989 interpreted; showcase route 14,451 VBlank rows, 5,948,804,274 native (99.972%), 1,646,727 interpreted. All 20 captured 960x720 frames and both captured WAVs are byte-identical to the v0.1.0 baseline runs.
- The Windows zip was extracted to a clean folder and smoke-tested with a
  clean PATH on both routes; see the release report.

### Other changes since v0.1.0

- Release recipe comments, `game.toml` digest comments and the unused
  desktop entry were cleaned up in `edbad7d`; a Linux desktop entry now ships
  in the Linux tar.gz.
- Site and tracker wording fixes for CHD input and frame counts (`55ef292`),
  stylesheet cleanup (`c361134`) and a CRLF-safe `sync_fallback.mjs`
  (`53d6491`).
- The Windows package is cut by the same `tools/package_release.py` as
  before, extended for the Linux archive; `SHA256SUMS.txt` now lists three
  archives. The shared `psxrecomp/tools/package_title_release.py` AppImage
  packager is not used because it pins OpenBIOS + SCPH-1001 and needs an
  SCPH-1001 dump, which this project does not ship or use.

## v0.1.0 - 2026-12-21 (alpha)

First public alpha of **Disney's Tarzan Recompiled**: native Windows x64 static
recompilation of *Disney's Tarzan* (PS1, USA Original, `SCUS-94456`) built on
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork
[nekiklokan/psxrecomp](https://github.com/nekiklokan/psxrecomp), branch
`chickenrun-cd-dma`, commit `80b80138`) and
[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) (`6b3e908`).

### Verified in this alpha

- Disc identity: USA Original `SCUS-94456` (Redump 2393, also Greatest Hits),
  two tracks in one CUE/BIN: Track 01 Mode 2/2352 data (224,341 sectors) and
  Track 02 CD-DA audio (13,650 sectors including its 150-frame pregap);
  559,754,832 bytes, whole-file SHA-1 `88745d36c18399ef3a7607486342ef42fbbb6321`, MD5
  `3e45942404e1f2db4b95ca719bc696c7`; Track 01 SHA-1
  `148e142b75349cf6b10c4973272c7491bc8ff0a3`.
- Boot executable `SCUS_944.56` (501,760 bytes, SHA-256
  `ccb2974f1648af7e41bf8bf9de46194e119e05b8843e130f6731f30d75099b5f`):
  load `0x80010000`, entry `0x8002FF0C`, text `0x0007A000`, stack
  `0x801FFF00` (from `SYSTEM.CNF`).
- Static recompilation output: 643 seeds, 2,006 functions, 78 generated C
  shards (2,753,322 lines), 1,393 dispatch entries.
- Cold boot through the bundled OpenBIOS backend past the SCEA, Disney
  Interactive and Eurocom logos and the opening cinematic to the title menu
  (`START GAME` / `OPTIONS` / `LOAD GAME`).
- Options screen and submenus (Sound: Music/Sfx; Controller: Vibration On /
  Configure; Movies: "Jungle welcome"), and the Load Game screen in its empty
  state (no save present).
- `START GAME` -> story FMV (skippable with Cross) -> "Welcome to the Jungle"
  story card -> Level 1 gameplay: HUD, running left and right, token and "I"
  letter pickups registering in the HUD, standing and running jumps, Square
  action pose, Circle crouch, climbing the foreground tree trunk with Up,
  and the pause menu (`PAUSED` / `CONTINUE` / `QUIT`) with unpause.
- Both disc code overlays statically recompiled and linked: `A/AE.`
  (front-end/menu, 111,044 bytes, 2,750 variants) and `A/AF.` (gameplay
  engine, 369,860 bytes, 5,776 variants) at the shared load slot `0x800898D0`
  via `aot/overlays.json` (2/2 images, 8,526 guarded static variants;
  `all_pairs_valid: true`, `all_guards_match_known_input_bytes: true`,
  `full_static_coverage_proven: false`).
- Native guest instructions on the static-overlay release build (OpenBIOS,
  99.972% showcase route `runs\verify_overlays_gameplay`, 14,450 frames:
  5,948,804,274 native / 1,646,727 interpreted; 99.980% title route
  `runs\verify_overlays`, 13,000 frames: 5,406,724,684 native / 1,071,989
  interpreted). Before overlay AOT the same scripts gave 99.807% (11,442,796
  interpreted) and 99.890% (5,957,892 interpreted).
- Pre-AOT baseline runs: 99.802% on the 14,200-frame move test
  `runs\gameplay_moves`; 99.856% on the 13,500-frame `runs\scph5501_play`
  run; 100.000% on the 3,000-frame boot probe (40 interpreted). No crashes or
  hangs: every scripted run exited 0.
- Optional SCPH-5501 image (`--bios scph5501.bin`, own dump): loaded and
  identified by the runtime (`image=SCPH-5501`) and verified through the same
  route (boot -> intro FMV -> title -> story -> Level 1 gameplay -> pause).
  The log reports `bios_backend=HLE (LLE fallback)` / `bios_boot=HLE (shell
  skipped)`, so the retail SCPH-5501 shell/BIOS code is not executed.
- Overlay AOT profile `aot/overlays.json` generated from disc files only by
  `tools/make_aot_profile.py`; runner `0x800291B4`, overlay table at
  `0x8005AFA8`, load slot `0x800898D0`. `title.toml` has
  `static_overlays = true`; the release executable links
  `overlays_static.c`, `overlays_static_0000.c` and `overlays_static_0001.c`
  (audited in `build/generated/game/AOT_STATIC_AUDIT.json`).

### Known limits

- Untested: levels 2-13, bosses, bonus levels, endings, full playthroughs,
  combat/damage/healing, vine swinging, projectiles, swimming, NPC
  interaction, in-game memory-card save/load, Options value changes and the
  Movies playback.
- Audio is present and non-silent in captured WAVs (RMS/peak statistics), but
  music, voice and XA/CD-DA mixing have not been checked by ear.
- The emitter's mid-function split pre-pass reported non-convergence after
  256 passes; unresolved split targets dispatch-miss at runtime and show up
  as interpreted instructions.
- Overlay static coverage is bounded by disc-derived discovery and live-RAM
  CRC guards (`full_static_coverage_proven: false`); runtime-patched bytes
  (26 bytes were observed modified at `0x800930B8` in `AE.`) or uncovered
  overlay code falls back to the runtime interpreter at lower speed. Even
  with static overlays, about 1.1-1.6M interpreted instructions remain on the
  verified title and showcase routes.
- The SCPH-5501 image runs through the runtime's HLE BIOS path with the shell
  skipped; LLE execution of retail SCPH-5501 BIOS code was not tested.
- Only the USA Original (`SCUS-94456`) is supported. The USA Rerelease
  (`SLUS-01537` / `SLUS-01537CE`) and PAL/JP discs are not supported.
- Release packages contain no game disc, no retail BIOS image and no
  generated code. You need your own USA Original disc dump as CUE/BIN and,
  optionally, your own SCPH-5501 dump; OpenBIOS is bundled.
