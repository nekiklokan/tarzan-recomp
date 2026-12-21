# Changelog

## v0.1.0 - 2026-12-21 (alpha)

First public alpha of **Disney's Tarzan Recompiled**: native Windows x64 static
recompilation of *Disney's Tarzan* (PS1, USA Original, `SCUS-94456`) built on
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork
[neck0l/psxrecomp](https://github.com/neck0l/psxrecomp), branch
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
