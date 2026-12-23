# Changelog

## v0.1.1 - 2026-12-22 (alpha)

Linux x86_64 support, plus the Windows x64 build rebuilt and re-verified at the same version.

### Added

- Native Linux x86_64 release build of the same static recompilation: GCC 12.2, CMake 3.25, Ninja 1.11, glibc 2.36, SDL3 3.4.10 linked in. Built on Debian 12 from the existing pins (`psxrecomp` `80b80138`, `recomp-ui` `6b3e908`); no submodule or generated game code changes.
- Portable `TarzanRecomp-0.1.1-linux-x86_64.tar.gz` (ELF `TarzanRecomp`, assets, bundled OpenBIOS, input maps, mod catalog, docs, desktop entry), cut by `tools/package_release.py --platform windows|linux|all` with the Windows zip and source zip.
- Linux build, run and verification instructions in `README.md`, `packaging/release/START_HERE-linux.txt` and `tools/verify_linux.sh`.
- `launcher.json` records both platform packages; `.recomp.json` lists `Windows` and `Linux` targets and links to the v0.1.1 release.

### Verified on Linux x86_64

Release tar.gz extracted to a clean folder; Debian 12 container, Xvfb 1280x800x24 with Mesa 22.3.6 llvmpipe (software OpenGL 4.5 core), `LIBGL_ALWAYS_SOFTWARE=1`, `SDL_AUDIODRIVER=dummy`, OpenBIOS, 960x720 captures.

- Title route (`title_probe.txt`, `runs/verify_title_linux`): exit 0, 13,001 VBlank rows, 5,406,724,684 native (99.980%), 1,071,989 interpreted; same counts as Windows `verify_overlays`.
- Gameplay showcase (`gameplay_final.txt`, `runs/verify_gameplay_linux`): exit 0, 14,451 VBlank rows, 5,948,804,274 native (99.972%), 1,646,727 interpreted; same counts as Windows `verify_overlays_gameplay`.
- Captures show the title menu, story FMV, "Welcome to the Jungle" card and Level 1 gameplay (run, jump, pickups, climb, pause/unpause). 3 of 11 title frames are byte-identical PNGs to the Windows baseline; the rest differ only by OpenGL rounding between llvmpipe and the AMD driver (at most 1 LSB on 2D frames and 21 LSB on 3D frames). The 9 showcase frames show the same scenes, HUD, positions and pause menu, with rounding differences up to 28 LSB.
- Both captured WAVs are byte-identical to Windows and non-silent; audio was not checked by ear.
- Not tested on Linux: hardware GPU rendering, Wayland, other distributions, SCPH-5501 (OpenBIOS only) and clicking through the launcher.

### Verified on Windows x64

- Release executable rebuilt at 0.1.1 with `cmake-clang-v1` and the same flags (SCPH-5501 image, `PSX_SHELLWIN_INTERP=ON`, static overlays: 8,526 variants in 3 files).
- Both AOT-static routes: title 13,000 frames, 13,001 VBlank rows, 5,406,724,684 native (99.980%), 1,071,989 interpreted; showcase 14,450 frames, 14,451 VBlank rows, 5,948,804,274 native (99.972%), 1,646,727 interpreted. All 20 captured 960x720 frames and both WAVs are byte-identical to the v0.1.0 baselines.
- Zip extracted to a clean folder and run with a clean PATH on both routes.

### Other changes since v0.1.0

- Cleaned up release recipe comments, `game.toml` digest comments and the unused desktop entry in `edbad7d`; the Linux tar.gz now ships a desktop entry.
- Site and tracker wording fixes for CHD input and frame counts (`55ef292`), stylesheet cleanup (`c361134`) and a CRLF-safe `sync_fallback.mjs` (`53d6491`).
- `tools/package_release.py` now cuts both player packages; `SHA256SUMS.txt` lists three archives. The shared `package_title_release.py` AppImage packager is not used because it pins OpenBIOS + SCPH-1001 and needs an SCPH-1001 dump.

## v0.1.0 - 2026-12-21 (alpha)

First public alpha of Disney's Tarzan Recompiled: native Windows x64 static recompilation of *Disney's Tarzan* (PS1, USA Original, `SCUS-94456`), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork [nekiklokan/psxrecomp](https://github.com/nekiklokan/psxrecomp), branch `chickenrun-cd-dma`, commit `80b80138`) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) (`6b3e908`).

### Verified in this alpha

- Disc identity: USA Original `SCUS-94456` (Redump 2393, also Greatest Hits), two tracks in one CUE/BIN: Track 01 Mode 2/2352 data (224,341 sectors) and Track 02 CD-DA audio (13,650 sectors including its 150-frame pregap); 559,754,832 bytes, whole-file SHA-1 `88745d36c18399ef3a7607486342ef42fbbb6321`, MD5 `3e45942404e1f2db4b95ca719bc696c7`; Track 01 SHA-1 `148e142b75349cf6b10c4973272c7491bc8ff0a3`.
- Boot executable `SCUS_944.56` (501,760 bytes, SHA-256 `ccb2974f1648af7e41bf8bf9de46194e119e05b8843e130f6731f30d75099b5f`): load `0x80010000`, entry `0x8002FF0C`, text `0x0007A000`, stack `0x801FFF00` (from `SYSTEM.CNF`).
- Static recompilation output: 643 seeds, 2,006 functions, 78 generated C shards (2,753,322 lines), 1,393 dispatch entries.
- Cold boot through the bundled OpenBIOS past the SCEA, Disney Interactive and Eurocom logos and opening cinematic to the title menu (`START GAME` / `OPTIONS` / `LOAD GAME`).
- Options submenus (Sound: Music/Sfx; Controller: Vibration On / Configure; Movies: "Jungle welcome") and the Load Game screen in its empty state.
- `START GAME` -> story FMV (Cross skips) -> "Welcome to the Jungle" card -> Level 1 gameplay: HUD, running left/right, token and "I" pickups, standing and running jumps, Square action pose, Circle crouch, Up climbing the foreground trunk, and pause (`PAUSED` / `CONTINUE` / `QUIT`) with unpause.
- Both disc overlays statically recompiled: `A/AE.` (111,044 bytes, 2,750 variants) and `A/AF.` (369,860 bytes, 5,776 variants) via `aot/overlays.json` at shared slot `0x800898D0` (2/2 images, 8,526 guarded static variants; `all_pairs_valid: true`, `all_guards_match_known_input_bytes: true`, `full_static_coverage_proven: false`).
- Native guest instructions on the static-overlay release build (OpenBIOS): 99.972% showcase `runs\verify_overlays_gameplay` (14,450 frames; 5,948,804,274 native / 1,646,727 interpreted) and 99.980% title `runs\verify_overlays` (13,000 frames; 5,406,724,684 native / 1,071,989 interpreted). Before overlay AOT the same scripts gave 99.807% (11,442,796 interpreted) and 99.890% (5,957,892 interpreted).
- Pre-AOT baselines: 99.802% on 14,200-frame `runs\gameplay_moves`; 99.856% on 13,500-frame `runs\scph5501_play`; 100.000% on the 3,000-frame boot probe (40 interpreted). Every scripted run exited 0.
- Optional SCPH-5501 image (`--bios scph5501.bin`): loaded and identified (`image=SCPH-5501`) and verified on the same route (boot, intro FMV, title, story, Level 1 gameplay, pause). The log reports `bios_backend=HLE (LLE fallback)` and `bios_boot=HLE (shell skipped)`, so the retail BIOS code and shell are not executed.
- Overlay AOT profile `aot/overlays.json` generated from disc files only by `tools/make_aot_profile.py`; runner `0x800291B4`, overlay table `0x8005AFA8`, slot `0x800898D0`. `title.toml` sets `static_overlays = true`; the release links `overlays_static.c`, `overlays_static_0000.c` and `overlays_static_0001.c` (audited in `build/generated/game/AOT_STATIC_AUDIT.json`).

### Known limits

- Untested: levels 2-13, bosses, bonus levels, endings, full playthroughs, combat/damage/healing, vine swinging, projectiles, swimming, NPC interaction, in-game memory-card save/load, Options value changes and Movies playback.
- Audio is present and non-silent in captured WAVs (RMS/peak statistics), but music, voice and XA/CD-DA mixing have not been checked by ear.
- The mid-function split pre-pass did not converge after 256 passes; unresolved targets dispatch-miss and appear as interpreted instructions.
- Overlay coverage is bounded by disc-only discovery and live-RAM CRC guards (`full_static_coverage_proven: false`); runtime-patched bytes (26 bytes observed modified at `0x800930B8` in `AE.`) or uncovered code fall back to the interpreter. About 1.1-1.6M interpreted instructions remain on the verified title and showcase routes.
- SCPH-5501 runs through the HLE BIOS path with the shell skipped; LLE execution of retail SCPH-5501 BIOS code was not tested.
- Only the USA Original (`SCUS-94456`) is supported; the USA Rerelease (`SLUS-01537` / `SLUS-01537CE`) and PAL/JP discs are not supported.
- Release packages contain no game disc, retail BIOS or generated code; you need your own USA Original CUE/BIN and optionally your own SCPH-5501 dump. OpenBIOS is bundled.
