# Disney's Tarzan Recompiled (v0.1.0 alpha)

Native Windows x64 static recompilation of *Disney's Tarzan* for the original PlayStation (USA Original, `SCUS-94456`), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork: [neck0l/psxrecomp](https://github.com/neck0l/psxrecomp), branch `chickenrun-cd-dma`, commit `80b80138`). The game's MIPS R3000A code is translated to C, compiled natively, and run against psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

No game files, BIOS images, generated code or compiled binaries are committed to this repository. Release packages also contain no disc image and no retail BIOS.

![Disney's Tarzan Recompiled: title menu](docs/media/title.webp)

## Status at a Glance

**Tracker: ~70% complete, first-level verification only.** Numbers, runs and milestone checks live in [docs/data/tracker.json](docs/data/tracker.json) and on the [Coverage & Progress Tracker](https://neck0l.github.io/tarzan-recomp/).

**Works now (verified in this alpha, USA Original `SCUS-94456`):**

- Cold boot through the bundled OpenBIOS backend past the SCEA, Disney Interactive and Eurocom logos and the opening cinematic to the **title menu** (`START GAME` / `OPTIONS` / `LOAD GAME`). Left idle, the title auto-starts the intro FMV at ~frame 11,700.
- **Menus**: Options (Professor Porter: Difficulty, Controller with Vibration On / Configure, Sound with Music / Sfx, Movies listing "Jungle welcome"), and the Load Game screen (empty card grid, "Empty", no saves present).
- **New-game route**: `START GAME` -> **story FMV** (skippable with Cross) -> **"Welcome to the Jungle"** story card -> **Level 1 gameplay** with HUD (portrait, health vine, banana counter, fruit bag, sketch square, TARZAN letters).
- **Gameplay inputs**: running left and right, token and "I" letter pickups registering in the HUD, standing jump and running jump, the Square action pose (fruit raised at the shoulder; exact move name unconfirmed), Circle low crouch, climbing up the foreground tree trunk with Up, and the **pause menu** (`PAUSED` / `CONTINUE` / `QUIT`) with working unpause.
- **Both code overlays statically recompiled**: `A/AE.` (front-end/menu, 111,044 bytes) and `A/AF.` (gameplay engine, 369,860 bytes), loaded at `0x800898D0`, recompiled from disc via `aot/overlays.json`: **2/2 images, 8,526 guarded static variants** (AE. 2,750, AF. 5,776) linked into the release executable.
- **Native guest instructions (static overlays on)**: 99.972% on the 14,450-frame showcase route `runs\verify_overlays_gameplay` (5,948,804,274 native vs 1,646,727 interpreted, OpenBIOS; 99.807% before overlay AOT); 99.980% on the 13,000-frame title route `runs\verify_overlays` (5,406,724,684 native vs 1,071,989 interpreted; 99.890% before); 99.856% on the 13,500-frame `runs\scph5501_play` run (pre-AOT build); 100.000% on the 3,000-frame boot probe (40 interpreted).
- **Boot EXE `SCUS_944.56` statically recompiled**: 643 seeds, 2,006 functions, 78 generated C shards (2,753,322 lines), 1,393 dispatch entries.
- **BIOS options**: bundled OpenBIOS runs the verified route; the optional SCPH-5501 image (own `scph5501.bin`) is loaded and identified by the runtime (`image=SCPH-5501`) and runs the same route. The runtime log reports `bios_backend=HLE (LLE fallback)` / `bios_boot=HLE (shell skipped)` for that image, so the real SCPH-5501 BIOS code and shell are not executed in this configuration.

**Not yet tested / known limits:**

- Levels after Level 1 ("Welcome to the Jungle"), boss fights, bonus levels, endings and full playthroughs are untested. Combat, damage and healing were not exercised.
- Rope/vine swinging, ground-pound, projectile throws, swimming and NPC interaction are untested. The exact in-game names of the Square, Triangle and Circle moves are unconfirmed (Triangle showed no visible effect in the tested spot).
- In-game memory-card save/load is untested: the Load Game screen shows empty slots, but saving after a level tally and loading a real save were not exercised. Options values, key remapping and playing a movie were not changed/exercised.
- Audio output is present and non-silent in captured WAVs, but music, voice and XA/CD-DA mixing have not been checked by ear.
- Overlay coverage is bounded: the 8,526 static variants are compiled from disc bytes and CRC-guarded against live RAM (`full_static_coverage_proven: false` in `AOT_STATIC_AUDIT.json`). Runtime-patched bytes (26 bytes were seen modified at `0x800930B8` in `AE.`) and statically undiscovered entry points fall back to the interpreter at lower speed.
- The emitter's mid-function split pre-pass did not converge (256-pass cap, 833 new entry points); unresolved split targets dispatch-miss at runtime and appear as interpreted instructions. Even with static overlays, 1.07M interpreted instructions remain on the 13,000-frame title route and 1.65M on the 14,450-frame showcase route (40 in the 3,000-frame boot probe).
- Only the USA Original (`SCUS-94456`, also Greatest Hits) is supported. The 2002 USA Rerelease (`SLUS-01537` / `SLUS-01537CE`) and PAL/Japanese discs are not supported.

## Captures

Real 960x720 frames from the Windows x64 build on the USA Original disc (no mockups):

| | |
|---|---|
| ![Title menu](docs/media/title.webp) Title menu: `START GAME` highlighted, `OPTIONS`, `LOAD GAME` | ![Options](docs/media/options.webp) Options: Difficulty, Controller, Sound, Movies (Professor Porter) |
| ![Load Game](docs/media/load-game.webp) Load Game screen (Jane): empty card grid, `Empty` | ![Story card](docs/media/story.webp) Story card: "Welcome to the Jungle" |
| ![Gameplay](docs/media/gameplay.webp) Level 1 gameplay: running through the rock clearing with HUD and pickup popups | ![Jump](docs/media/gameplay-jump.webp) Standing jump (Cross): young Tarzan airborne above his shadow, HUD visible |
| ![Pause](docs/media/pause.webp) Pause menu: `PAUSED` / `CONTINUE` / `QUIT` over frozen gameplay | ![SCPH-5501 run](docs/media/scph5501.webp) Level 1 jump with the SCPH-5501 image selected (`--bios scph5501.bin`) |

## Coverage & Progress Tracker

| Milestone | State | Notes |
|---|---|---|
| Disc identity, hashes, ISO9660, `SYSTEM.CNF`, boot EXE | Verified | USA Original, Redump 2393; `SCUS_944.56` |
| Boot EXE static recompilation (`SCUS_944.56`) | Verified | 643 seeds, 2,006 functions, 78 C shards, 1,393 dispatch entries |
| Static recompilation pre-pass | Warning | Mid-function split pre-pass did not converge after 256 passes; runtime misses remain |
| `A/AE.` and `A/AF.` overlay loader, extents and AOT profile | Verified | `aot/overlays.json` (2 images), runner `0x800291B4`, shared slot `0x800898D0` |
| `A/AE.` and `A/AF.` statically recompiled and verified | Verified | 2/2 images, 8,526 guarded variants (AE. 2,750, AF. 5,776); `runs\verify_overlays`, `runs\verify_overlays_gameplay` |
| Cold boot, SCEA / Disney Interactive / Eurocom logos, opening cinematic | Verified | OpenBIOS; the intro FMV also runs with the SCPH-5501 image selected |
| Title screen and title idle timeout | Verified | Title visible from ~frame 9,650-9,900; auto-starts intro FMV at ~frame 11,700 |
| Options: Sound, Controller and Movies submenus | Verified | Opened/listed only; values not changed |
| Load Game screen (empty state) | Verified | Empty card grid; no save present, loading a real save untested |
| START GAME -> story FMV -> "Welcome to the Jungle" card | Verified | Story FMV skippable with Cross |
| Level 1 gameplay: run, jump, pickups, climb, pause/unpause | Verified | `runs\gameplay_moves` (all moves), `runs\gameplay_final` (showcase), `runs\scph5501_play` |
| SCPH-5501 image selected (`--bios scph5501.bin`) | Verified (HLE BIOS) | Same route verified; `bios_backend=HLE (LLE fallback)`, shell skipped |
| Levels 2-13, bosses, bonus levels, endings | Untested | Pending |
| Combat, damage, vine swinging, projectiles, NPC interaction | Untested | Pending |
| In-game memory-card save/load | Untested | Load Game screen shows empty slots; save/load flow pending |
| Audio/music/voice checked by ear | Untested | Captured SPU output is non-silent; RMS/peak statistics only |

## What You Need

- Your own legal **Disney's Tarzan (USA Original, `SCUS-94456`)** disc dump as `.cue` + `.bin`:
  - Two tracks in one `.bin`: Track 01 Mode 2/2352 data (224,341 sectors, INDEX 01 00:00:00), then Track 02 CD-DA audio (13,650 sectors; INDEX 00 49:51:16 marks its 150-frame pregap, INDEX 01 49:53:16); 237,991 sectors, 559,754,832 bytes.
  - Convert `.chd` dumps to CUE/BIN first (MAME `chdman extractcd`, or `psxrecomp\tools\psx_chd.py` with `libchdr`). The runtime requires CUE/BIN.
- **BIOS:**
  - **OpenBIOS** is bundled (MIT, from PCSX-Redux, recompiled by psxrecomp) and runs the whole verified route.
  - Optional: your own **SCPH-5501 (USA v3.0)** dump (`scph5501.bin`) for the linked SCPH-5501 image path (`--bios scph5501.bin`).
- **Windows x64** with OpenGL 3.3 for the packaged build. Building from source additionally needs Python 3.11+, Git (or the source zip) and the portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x).

<details>
<summary>Expected disc and BIOS checksums</summary>

| Check | USA Original (`SCUS-94456`) |
|---|---|
| Region / release | NTSC-U (SCEA), 1999-06-30; Redump 2393 (Original, Greatest Hits) |
| CUE/BIN file size | 559,754,832 bytes (237,991 sectors: 224,341 data + 13,650 audio incl. its 150-frame pregap) |
| Whole-file SHA-1 | `88745d36c18399ef3a7607486342ef42fbbb6321` |
| Whole-file MD5 | `3e45942404e1f2db4b95ca719bc696c7` |
| Whole-file SHA-256 | `b0f1b15b3cb816bf1db303a9946c1843582a118edae22bf4faa1a78316889498` |
| Whole-file CRC32 | `d3443502` |
| Track 01 data size | 527,650,032 bytes (224,341 x 2352, Mode 2/2352) |
| Track 01 SHA-1 | `148e142b75349cf6b10c4973272c7491bc8ff0a3` |
| Track 01 MD5 | `388937cdfd6fde8b67470b7387dfd3b5` |
| Track 01 CRC32 | `f3b327ac` |
| Track 02 audio | 13,650 sectors, 32,104,800 bytes (INDEX 00 49:51:16 = 150-frame pregap, INDEX 01 49:53:16); MD5 `65aea234c174ee35fb574d981fe3fc4f`, SHA-1 `bd1fde88c2b79e3cf8821c969373460d51f3155a` |
| TOC fingerprint (`psxrecomp-toc-v1`) | `6f15e2db36d26012b49f539842c3988fb290f04c6e378cf2ff7fa19587ee1075` |
| Boot EXE | `SCUS_944.56`, 501,760 bytes, SHA-256 `ccb2974f1648af7e41bf8bf9de46194e119e05b8843e130f6731f30d75099b5f` |
| Retail BIOS (optional) | SCPH-5501: MD5 `490f666e1afb15b7362b406ed1cea246`, SHA-256 `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |

</details>

## Download

Release packages are attached to the [v0.1.0 release](https://github.com/neck0l/tarzan-recomp/releases/tag/v0.1.0):

- `TarzanRecomp-0.1.0-windows-x64.zip` - runnable Windows build (executable, runtime libraries, OpenBIOS, mod catalog, input maps, docs). No disc, no retail BIOS, no generated code.
- `tarzan-recomp-v0.1.0-src.zip` - source tree with `psxrecomp` and `recomp-ui` submodule contents for building locally (no `.git`, no binaries, no disc/BIOS).
- `SHA256SUMS.txt` - checksums for both archives.
- `RELEASE_MANIFEST.json` - provenance (commit, submodule pins) and artifact metadata.

Machine-readable metadata lives in `.recomp.json` (recomp.board / recomp.fyi) and `launcher.json` (launcher front-end manifest, also included in the Windows package).

## Quick Start (from the release package)

1. Download and unzip `TarzanRecomp-0.1.0-windows-x64.zip`.
2. Run `TarzanRecomp.exe`.
3. In the launcher choose your own `Disney's Tarzan (USA)` disc (`.cue` + `.bin`; convert `.chd` first). Optionally select your own `scph5501.bin`; otherwise keep the bundled OpenBIOS.
4. Play. `START_HERE.txt` in the package has the short version and `CHANGELOG.md` lists what changed.

Controls: keyboard and gamepad mappings are configured in the launcher; the game uses the standard PlayStation pad. Inputs exercised on the verified routes (digital pad + Start only; L1/R1/L2/R2, analog and a second controller were not tested):

| Input | Verified effect |
|---|---|
| D-pad | Move the menu highlight / run left and right; Up climbs the foreground tree trunk when standing at it; Down crouches at the trunk base |
| Cross (X) | Confirm in menus; `START GAME` confirm prompt; skip the story FMV; standing jump and running jump in gameplay |
| Square | Action pose (raised a yellow fruit at the shoulder once; no visible effect in another spot; exact move name unconfirmed) |
| Triangle | Go back / exit in menus; no visible gameplay effect where tested |
| Circle | Low crouch / duck pose in gameplay (exact move name unconfirmed) |
| Start | Confirm shortcut on the title screen; pause and unpause in gameplay (`PAUSED` / `CONTINUE` / `QUIT`) |

## Building from Source

With submodules checked out at their pinned commits (`psxrecomp` points to the `neck0l/psxrecomp` fork, branch `chickenrun-cd-dma`, commit `80b80138`; `recomp-ui` `6b3e908`):

```powershell
# One-time: make the portable Clang/CMake/Ninja pack available
$env:PSXRECOMP_TOOLCHAIN_DIR = 'C:\path\to\cmake-clang-v1'
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# Build the release executable from your own CUE/BIN (disc is prepared into disc\)
python psxrecomp\tools\title.py build --project-root . --manifest title.toml --mode release `
  --disc "C:\path\to\Tarzan.cue" --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/scph5501.bin `
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

`title.py build` regenerates the game C from `game.toml` + `seeds/ghidra_funcs.txt`, runs the overlay AOT pipeline (`title.toml` has `static_overlays = true`; profile `aot/overlays.json`, 8,526 static variants), and compiles the result with the OpenBIOS and SCPH-5501 image backends. Output: `build\release\TarzanRecomp.exe` (about 30 MB with static overlays). `game.toml` verifies the whole-image digest, track count and TOC fingerprint of your disc before doing any work. A `.chd` can be converted to CUE/BIN with MAME `chdman extractcd` (or `psxrecomp\tools\psx_chd.py` with `libchdr`) first.

To regenerate the disc-derived overlay profile from the extracted USA Original files (`analysis\disc_extracted` with `SCUS_944.56`, `A\AE`, `A\AF`):

```powershell
python tools\make_aot_profile.py --extracted analysis\disc_extracted --out aot\overlays.json
```

To cut the release archives after committing (requires `build\release\` from the command above and the toolchain DLLs):

```powershell
python tools\package_release.py --toolchain-bin "$env:PSXRECOMP_TOOLCHAIN_DIR\bin"
```

This writes `dist\TarzanRecomp-0.1.0-windows-x64.zip`, `dist\tarzan-recomp-v0.1.0-src.zip`, `dist\SHA256SUMS.txt` and `dist\RELEASE_MANIFEST.json`, and refuses to package disc images, retail BIOS files, generated C or binaries outside the allow-list.

## Technical Notes

### Disc and boot executable

- USA Original (Redump 2393, editions Original and Greatest Hits), serial `SCUS-94456`, EXE date 1999-06-07; no LibCrypt, no anti-modchip check. The 2002 Take-Two Rerelease uses a different serial (`SLUS-01537` / `SLUS-01537CE`), a different EXE (`SLUS_015.37`, entry `0x800300D4`) and a different overlay build, and is not supported by this alpha.
- ISO9660 volume: 574 files in 10 directories (`A`..`J`), 458,447,233 bytes, root entries including `SCUS_944.56`, `SYSTEM.CNF`, `A/AE.`, `A/AF.`, `AA.`..`VZ.`. There is no container archive: the boot EXE embeds a 572-entry `(lba, size)` table at `0x80059DC8` that drives raw-sector CD reads; 46 entries are streaming assets (35 STR movies + 11 `0C` streams).
- `SYSTEM.CNF`: `BOOT = cdrom:\SCUS_944.56;1`, `TCB = 4`, `EVENT = 16`, `STACK = 801FFF00`.
- `SCUS_944.56`: PS-X EXE, 501,760 bytes, load `0x80010000`, entry `0x8002FF0C`, text `0x0007A000` (499,712 bytes, ends `0x8008A000`), stack `0x801FFF00` (the PS-X header `s_addr` is `0x801FFFF0`; `game.toml` follows `SYSTEM.CNF`). Compiler marker `Compiler version 2.8.1 SN32 BUILD 4.0.0009`.

### Static recompilation

- `psxrecomp-game` parsed the EXE: 124,928 instructions scanned, 911 `jr $ra` returns and 580 prologues found, 643 seed addresses from `seeds/ghidra_funcs.txt`, 936 functions after call discovery, then 256 passes of the mid-function split pre-pass creating 833 new entry points: **2,006 functions** in **78 shards** (`2,753,322` lines of C) and **1,393 dispatch entries** in `SCUS_944.56_dispatch.c`.
- The pre-pass ended with `WARNING: mid-function split pre-pass did NOT converge after 256 passes; remaining targets will dispatch-miss at runtime` (one target per pass persisted from pass ~32 to 256). This is upstream psxrecomp behaviour, not a config error; the missed targets show up as the interpreted instructions reported below.

### `AE.` and `AF.` overlays

- `A/AE.` (`/A/AE.`, LBA 296, 111,044 bytes) is the front-end/menu overlay; `A/AF.` (`/A/AF.`, LBA 351, 369,860 bytes) is the gameplay engine overlay. Both are loaded raw into the same slot at `0x800898D0` by the runner at `0x800291B4` (4-slot overlay table at `0x8005AFA8`: `AE.`, `AF.`, `AF.`, null), which then calls the init, per-frame update and exit pointers from the overlay header. `AF.` calls back into the runner at `0x800938C0` to reload `AE.` when returning to the front-end.
- Loader path: `0x8001124C` (synchronous load, `(size + 0x7FF) >> 11` sectors) -> `0x800290AC` (CD read via `CdControl`/`CdRead`-style calls); invocation chain `0x8001016C` (load `AE.`) -> `AE.` `0x80089AB4` (load `AF.`).
- `aot/overlays.json` (schema `psxrecomp AOT methods v1`, generated by `tools/make_aot_profile.py` from disc files only) pins the overlay table, resource-table entries, runner code and header words, excludes the `C/KN.` pointer-table false positive from generic discovery, and defines two `fixed_address_extents` images with loader-established entry points (`AE.`: `0x800898E4`, `0x80089B28`, `0x8008A018`; `AF.`: `0x8009FD38`, `0x8009FD84`, `0x8009FE2C`, `0x800D3E2C`).
- Static compilation: `title.toml` sets `[build] static_overlays = true`. `title.py build --mode release` runs `aot_overlay_pipeline.py static`, which verifies the profile words against the original cue, extracts both images, compiles page-aligned records at `0x80089000` with `compile_overlays.py --static --cps`, audits the dispatcher in `build/generated/game/AOT_STATIC_AUDIT.json`, and links `build/generated/game/overlays_static.c`, `overlays_static_0000.c` and `overlays_static_0001.c` (about 33 MB of generated C). Audit result: 2 recipes (`000-A/AE.@00000000+1B1C4`, `001-A/AF.@00000000+5A4C4`), required entries verified 3/3 and 4/4, 2,750 + 5,776 = **8,526 published guarded variants**, `all_pairs_valid: true`, `all_guards_match_known_input_bytes: true`, `full_static_coverage_proven: false`.
- Runtime guard: compiled variants are CRC-guarded against live RAM, so runtime-patched bytes (26 bytes were observed modified at `0x800930B8` in `AE.` during earlier title-probe runs) or statically undiscovered entry points fall back to the runtime dirty-RAM interpreter rather than executing stale native code.
- Effect on the verified route (OpenBIOS, same input scripts): `runs\verify_overlays` (13,000-frame title route) reaches 99.980% native with 1,071,989 interpreted instructions versus 99.890% / 5,957,892 before overlay AOT; `runs\verify_overlays_gameplay` (14,450-frame showcase route) reaches 99.972% native with 1,646,727 interpreted versus 99.807% / 11,442,796 before. Full analysis in `analysis/overlay_analysis.md`.

### CD-ROM DMA fix (`neck0l/psxrecomp` `80b80138`)

- The `psxrecomp` submodule points to commit `80b80138` on branch `chickenrun-cd-dma` of the `neck0l/psxrecomp` fork (the same pin as Chicken Run Recompiled). It latches the in-flight CD-DMA destination and step at kick instead of following the live `channels[3]` registers, so a pending multi-frame CD-DMA transfer is not redirected when the guest rewrites `MADR`/`BCR`/`CHCR` for a later request. The rest of the engine is the upstream psxrecomp tree at that fork point.

### Verification evidence

| Run | BIOS | Frames | Guest instructions | Native | Interpreted / missed | Route |
|---|---|---:|---:|---:|---:|---|
| `runs\boot_probe` | OpenBIOS | 3,000 | 1,223,460,851 | 100.000% | 40 | SCEA -> Disney Interactive -> Eurocom logos, opening cinematic start |
| `runs\menu_tour` | OpenBIOS | 12,100 | 5,047,247,654 | 99.976% | 1,193,440 | Title -> Options -> Sound, Movies -> back (some inputs dropped in fades) |
| `runs\title_probe` | OpenBIOS | 13,000 | 5,401,444,925 | 99.890% | 5,957,892 | Title -> START -> story FMV -> Cross skip -> card -> Level 1 gameplay start |
| `runs\menu_full` | OpenBIOS | 13,200 | 5,497,200,688 | 99.958% | 2,304,611 | Title -> Options -> Controller -> back -> LOAD GAME (empty) -> back -> START GAME -> story FMV |
| `runs\gameplay_moves` | OpenBIOS | 14,200 | 5,847,374,082 | 99.802% | 11,597,666 | Title -> skip FMV -> Level 1: run R/L, jump, Square, Triangle, Circle, Up climb, Down, running jump |
| `runs\gameplay_final` | OpenBIOS | 14,450 | 5,938,304,762 | 99.807% | 11,442,796 | Showcase: title -> skip FMV -> Level 1 run right, jump, Square, pause/unpause, run right |
| `runs\gameplay_probe1` | OpenBIOS | 14,600 | 6,134,142,782 | 99.940% | 3,657,371 | Full unskipped story FMV -> card -> Level 1 -> pause -> unpause -> run |
| `runs\scph5501_play` | SCPH-5501 image (HLE) | 13,500 | 5,580,495,949 | 99.856% | 8,046,617 | Title -> START -> skip FMV -> Level 1: run, jump, pause/unpause, run |
| `runs\scph5501_probe` | SCPH-5501 image (HLE) | 15,200 | 6,446,829,903 | 99.973% | 1,737,943 | Idle: title -> auto-started intro FMV |
| `runs\release_probe_15000` | OpenBIOS | 15,000 | 6,363,853,285 | 99.978% | 1,390,062 | Unattended boot through logos and intro FMV |
| `runs\verify_smoke` | OpenBIOS | 400 | 98,373,485 | 100.000% | 40 | Static-overlay release build, boot smoke test |
| `runs\verify_overlays` | OpenBIOS | 13,000 | 5,407,796,673 | 99.980% | 1,071,989 | Static-overlay release build, same script as `title_probe` |
| `runs\verify_overlays_gameplay` | OpenBIOS | 14,450 | 5,950,451,001 | 99.972% | 1,646,727 | Static-overlay release build, same script as `gameplay_final` |

- Frames = VBlank rows minus one. Totals equal native + interpreted (`missed` is included in `interpreted`); native percentages are rounded to three decimals from the runtime logs. Runs above `verify_smoke` were made before overlay AOT (interpreter fallback); runs from `verify_smoke` down use the static-overlay release executable (`build\release\TarzanRecomp.exe`, 30,224,384 bytes). The interpreter count tracks how much overlay/missed-target code the route executes, not the BIOS option: before overlay AOT, gameplay-heavy routes landed around 99.80-99.86% native and menu-only routes around 99.96-99.98%; with static overlays the same title and showcase scripts reach 99.98% and 99.97% with 5-7x fewer interpreted instructions.
- SCPH-5501 caveat: with `--bios scph5501.bin` the log reports `loading BIOS from ...scph5501.bin`, `image=SCPH-5501`, `bios phase: end=game_entry frame=172` (OpenBIOS: frame 154), and `bios_backend=HLE (LLE fallback)  bios_boot=HLE (shell skipped)`. The retail BIOS shell/logo is not executed; both options run the same game code with zero missed-handler crashes (longest run 15,200 frames, game-thread cost mean ~12 us, max <=67 us, 0 frames over 1 ms).
- Captured audio (stereo 16-bit 44.1 kHz WAV per run): `gameplay_moves` 35.02 s with 71/71 half-second windows above -46 dBFS (RMS min/median/max 0.0076/0.0214/0.0694, peak 0.344, no silent gap); `gameplay_probe1` has loud FMV audio, digital silence during the black/story-card stretch and a gameplay mix (peak 0.649); the boot probe is silent for the first ~8 s then active. Statistics only; not reviewed by ear.
- Frames were checked visually: `runs\menu_probe`, `runs\menu_tour`, `runs\menu_full`, `runs\title_probe`, `runs\gameplay_probe1`, `runs\gameplay_moves`, `runs\gameplay_final`, `runs\scph5501_probe`, `runs\scph5501_play`. `docs\media\*.webp` are converted from those frames.

## Known Limitations

- **First level only.** Everything beyond reaching and playing the start of Level 1 "Welcome to the Jungle" is unverified: levels 2-13, bosses, bonus levels, endings and full playthroughs.
- **Core mechanics untested.** Combat/attacks, damage and healing, vine/rope swinging, ground-pound, projectiles, swimming and NPC interaction were not exercised. Square/Triangle/Circle move names are unconfirmed, and pause -> `QUIT` was not selected.
- **Interpreter misses.** The mid-function split pre-pass warning means some code targets fall to the interpreter; interpreted instruction counts grow with route length.
- **Overlay static coverage is bounded.** Static overlay variants are compiled from disc bytes and guarded against live RAM; runtime-patched or statically undiscovered entry points stay interpreted, so 100% native coverage is not claimed.
- **SCPH-5501 image runs HLE.** The optional SCPH-5501 dump is loaded and identified, but the runtime selects its HLE BIOS path with the shell skipped; LLE execution of retail SCPH-5501 BIOS code was not part of this test.
- **Audio not verified by ear.** SPU output was measured (RMS/peak), not listened to; music, voice and CD-DA Track 02 playback are unchecked.
- **Save/load untested.** Memory-card files exist, and the Load Game screen opens with its empty state, but saving and loading inside the game have not been exercised. Options changes, key remapping and the Movies viewer were only opened/listed.
- **Menu timing.** Inputs pressed during menu fade transitions are dropped; scripted routes need ~4-6 s (250-400 frames) spacing.
- **One disc revision.** Only the USA Original (`SCUS-94456`, including Greatest Hits) is supported; the USA Rerelease (`SLUS-01537`) and PAL/JP discs are not.

## Credits and Legal

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork [neck0l/psxrecomp](https://github.com/neck0l/psxrecomp)) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). OpenBIOS is from PCSX-Redux (MIT). *Disney's Tarzan* was developed by Eurocom and published by Sony Computer Entertainment America (North America, 1999); the later USA Rerelease was published by Take-Two Interactive. Tarzan and Disney's Tarzan are trademarks of their respective owners; this is an unofficial fan project, not affiliated with or endorsed by Disney, Eurocom, Sony Computer Entertainment or Take-Two Interactive. No game assets are distributed. Project code is licensed under the PolyForm Noncommercial License 1.0.0 (see `LICENSE`); the submodules keep their own licenses.
