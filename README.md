# Disney's Tarzan Recompiled

Native Windows x64 and Linux x86_64 static recompilation of *Disney's Tarzan* for the original PlayStation (USA Original, `SCUS-94456`), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork [nekiklokan/psxrecomp](https://github.com/nekiklokan/psxrecomp), branch `chickenrun-cd-dma`, commit `80b80138`) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) (`6b3e908`). The game's MIPS R3000A code is translated to C and run natively on psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

Current release: v0.1.1 alpha. No game files, retail BIOS images, generated code or compiled binaries are committed here, and the release packages contain no disc or retail BIOS. You need your own legal disc dump.

![Title screen from the Windows x64 build](docs/media/title.webp)

## Status

The tracker stands at 70%: 5 of 8 workstreams verified, 3 untested. Detailed runs, checksums and notes are in [docs/data/tracker.json](docs/data/tracker.json) and on the [progress tracker](https://nekiklokan.github.io/tarzan-recomp/).

Release v0.1.1 is on [GitHub](https://github.com/nekiklokan/tarzan-recomp/releases/tag/v0.1.1): `TarzanRecomp-0.1.1-windows-x64.zip`, `TarzanRecomp-0.1.1-linux-x86_64.tar.gz`, `tarzan-recomp-v0.1.1-src.zip`, `SHA256SUMS.txt`, `RELEASE_MANIFEST.json`; metadata in `.recomp.json` and `launcher.json`.

## Requirements

- Disc: your own legal dump of *Disney's Tarzan* (USA Original, `SCUS-94456`, also Greatest Hits) as CUE/BIN, both tracks in one `.bin`: Track 01 Mode 2/2352 data (224,341 sectors) and Track 02 CD-DA audio (13,650 sectors, including its 150-frame pregap); 559,754,832 bytes. Convert `.chd` dumps first (MAME `chdman extractcd`, or `psxrecomp\tools\psx_chd.py` with `libchdr`). The 2002 USA Rerelease (`SLUS-01537` / `SLUS-01537CE`) and PAL/Japanese discs are not supported.
- BIOS: bundled OpenBIOS (MIT, from PCSX-Redux, recompiled by psxrecomp) runs the verified route. Optional: your own SCPH-5501 (USA v3.0) dump, `scph5501.bin` (MD5 `490f666e1afb15b7362b406ed1cea246`), verified on Windows x64.
- Windows x64: OpenGL 3.3. Source builds need Python 3.11+, Git (or the source archive) and the portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x).
- Linux x86_64: glibc 2.36+ (Debian 12 or newer; expected to work on Ubuntu 23.04+, SteamOS 3 and newer), OpenGL 3.3 driver (libOpenGL/libGLX), X11 or Wayland and SDL3 audio. SDL3 3.4.10 is built in; the ELF links distribution libraries only (glibc, libstdc++ 12, libOpenGL/libGLX, libfreetype, libharfbuzz, libz, libpng, libbrotlidec, libglib-2.0, libgraphite2, libpcre2-8). Source builds need GCC 12+, CMake 3.20+, Ninja and the SDL3 build dependencies.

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

## Run

Windows x64:

1. Unzip `TarzanRecomp-0.1.1-windows-x64.zip` and run `TarzanRecomp.exe`.
2. Choose your CUE/BIN dump in the launcher. Keep the bundled OpenBIOS or select your own `scph5501.bin`.
3. Or run without the launcher, from the package folder:

```powershell
TarzanRecomp.exe --no-launcher --game game.toml --disc <Tarzan.cue> --bios bios\openbios.bin
```

Linux x86_64:

1. Extract `TarzanRecomp-0.1.1-linux-x86_64.tar.gz` (`tar -xzf TarzanRecomp-0.1.1-linux-x86_64.tar.gz`) and run `./TarzanRecomp` from the extracted folder.
2. Choose your disc in the launcher. Keep the bundled OpenBIOS unless you want to pass your own `scph5501.bin`.
3. Or run without the launcher:

```sh
./TarzanRecomp --no-launcher --game game.toml --disc /path/to/Tarzan.cue --bios bios/openbios.bin
```

The folder must be writable: `settings.toml`, `saves/` and memory cards are written next to the executable. Both launcher and command line need a display (X11 or Wayland); on a headless machine run under `xvfb-run` with `LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy`. Each package includes `START_HERE.txt`; `tools/verify_linux.sh` reproduces the two Linux runs.

Controls are set in the launcher. Verified inputs used only the digital pad and Start (L1/R1/L2/R2, analog and a second controller were not tested): D-pad moves the menu highlight, runs left and right, climbs with Up and crouches with Down; Cross confirms, starts, skips the story FMV and jumps; Square strikes an action pose; Triangle goes back in menus; Circle crouches; Start pauses or unpauses gameplay (`PAUSED` / `CONTINUE` / `QUIT`). Exact Square/Triangle/Circle move names are unconfirmed.

## Verified scope

Tested on the USA Original disc with OpenBIOS on Windows x64 and Linux x86_64 unless noted.

- Boot and menus: cold boot through the SCEA, Disney Interactive and Eurocom logos and opening cinematic to the title menu (`START GAME` / `OPTIONS` / `LOAD GAME`); idle, the intro FMV auto-starts near frame 11,700. Options (Difficulty, Controller, Sound, Movies) and Load Game (empty) screens open; values were not changed.
- New game: `START GAME`, story FMV (skippable with Cross), "Welcome to the Jungle" card, then Level 1 with HUD, running, token and "I" pickups, standing and running jumps, Square pose, Circle crouch, Up climbing and pause/unpause (`PAUSED` / `CONTINUE` / `QUIT`).
- Static recompilation: `SCUS_944.56` and both overlays, `A/AE.` (front end, 111,044 bytes) and `A/AF.` (gameplay engine, 369,860 bytes), are recompiled from disc files. Output: 643 seeds, 2,006 functions, 78 generated C shards (2,753,322 lines), 1,393 dispatch entries; overlays at shared slot `0x800898D0`: 2/2 images, 8,526 guarded variants (AE. 2,750, AF. 5,776) in 3 C files.
- Native instructions (AOT-static build): 99.980% on the 13,000-frame title route (13,001 VBlank rows; 5,406,724,684 native, 1,071,989 interpreted) and 99.972% on the 14,450-frame gameplay showcase (14,451 VBlank rows; 5,948,804,274 native, 1,646,727 interpreted). Linux x86_64 gives identical counts.
- Linux frames: 3 of 11 title-route frames are byte-identical to Windows; the rest differ only by OpenGL rounding (at most 1 LSB in 2D, up to 21 LSB in 3D; showcase up to 28 LSB, under 0.01% of pixels by more than 8) and show the same scenes, HUD and pause menu. Both WAVs are byte-identical to Windows and non-silent (SHA-256 `060b051ba5be29c946e16a9551ef3c0b7da9dd24c829c361e0ec7644ac5ebe11` title, `812d9e4f10605248df159c52d004ffe6794157a4fb3f86594c1b9f3e6da28da6` showcase), but were not checked by ear.
- SCPH-5501 image (Windows x64): loaded, identified (`image=SCPH-5501`) and run through the same route; Linux used OpenBIOS.

More runs, including the boot probe, pre-AOT baselines and both SCPH-5501 runs, are in the [tracker](https://nekiklokan.github.io/tarzan-recomp/).

## Known limits

- Levels 2-13, boss fights, bonus levels, endings and full playthroughs are untested. Combat, damage, healing, vine swinging, ground-pound, projectiles, swimming and NPC interaction were not exercised; pause -> `QUIT` was not selected. Menu fades drop inputs, so scripted routes need about 4-6 seconds (250-400 frames) between presses.
- Memory-card save/load is untested: Load Game opens empty on a fresh run, but saving after a level tally and loading a real save were not exercised. Options values, key remapping and Movies playback were not exercised.
- Audio has not been checked by ear. Captured WAVs on Windows and Linux are non-silent (RMS/peak statistics only); music, voice, XA mixing and CD-DA Track 02 playback are unverified.
- Overlay coverage is bounded: these variants are compiled from disc bytes and CRC-guarded against live RAM (`full_static_coverage_proven: false` in `AOT_STATIC_AUDIT.json`). Runtime-patched bytes (26 bytes were seen modified at `0x800930B8` in `AE.`) and undiscovered entry points fall back to the interpreter at lower speed. The split pre-pass did not converge (256-pass cap, 833 new entry points), so 1.07M interpreted instructions remain on the title route and 1.65M on the showcase route. 100% native coverage is not claimed.
- The SCPH-5501 image runs HLE: the optional dump is loaded and identified on Windows x64, but the runtime uses its HLE BIOS path with the shell skipped (`bios_backend=HLE (LLE fallback)`, `bios_boot=HLE (shell skipped)`); LLE execution of retail BIOS code was not tested. Linux runs used OpenBIOS.
- Linux verification used software OpenGL: Debian 12 under Xvfb with Mesa llvmpipe (OpenGL 4.5 core), not a hardware GPU. Wayland, other distributions and clicking through the launcher beyond opening it were not tested; the package is a portable `.tar.gz`, not an AppImage.

## Build from source

Check out the submodules at their pinned commits (`psxrecomp` `80b80138` on `chickenrun-cd-dma`, `recomp-ui` `6b3e908`).

Windows x64:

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

`title.py build` regenerates the game C from `game.toml` and `seeds/ghidra_funcs.txt`, checks the disc digest, track count and TOC fingerprint, runs the overlay AOT pipeline (`static_overlays = true`, profile `aot/overlays.json`) and builds the OpenBIOS + SCPH-5501 backends. Output: `build\release\TarzanRecomp.exe` (about 30 MB). Convert `.chd` files to CUE/BIN first.

Linux x86_64: do not set `PSXRECOMP_TOOLCHAIN_DIR`. The build uses system GCC 12.2, CMake 3.25 and Ninja 1.11 on Debian 12 and fetches SDL3 3.4.10 through CMake (network needed on first configure).

```sh
# Debian 12 / Ubuntu build dependencies used for the release build
sudo apt-get install -y build-essential cmake ninja-build python3 git \
  libxtst-dev libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxi-dev \
  libxfixes-dev libxss-dev libxrender-dev libxkbcommon-dev libwayland-dev \
  libegl1-mesa-dev libgl1-mesa-dev libgl-dev libasound2-dev libpulse-dev \
  libudev-dev libdbus-1-dev libibus-1.0-dev

python3 psxrecomp/tools/title.py build --project-root . --manifest title.toml --mode release \
  --disc /path/to/Tarzan.cue --jobs 16 \
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=/path/to/scph5501.bin \
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

Output: `build/release/TarzanRecomp` (ELF 64-bit PIE, 27,704,976 bytes) with `assets/`, `mods/`, `input.ini`, `keybinds.ini` and `game.toml` beside it. Use GCC 12+: `psxrecomp_cli.py` prefers `clang`, and Clang 14 rejects a lambda capture of a structured binding in `recompiler/src/code_generator.cpp`; Clang 16+ is expected to work, and the release build kept `clang`/`clang++` off `PATH`. The generated C matches the Windows Clang 22 build byte for byte (78 boot-EXE shards, dispatch table, `SCUS_944.56_decls.h`, `overlays_static.c`), apart from an em dash encoding in two overlay comments.

To rebuild `aot/overlays.json` from extracted USA Original files (`analysis\disc_extracted`):

```powershell
python tools\make_aot_profile.py --extracted analysis\disc_extracted --out aot\overlays.json
```

To cut the release archives after committing, copy the Linux ELF with `assets/`, `mods/`, `input.ini` and `keybinds.ini` into `build\linux-release\` and run (needs `build\release\TarzanRecomp.exe` and the toolchain DLLs):

```powershell
python tools\package_release.py --platform all --toolchain-bin "$env:PSXRECOMP_TOOLCHAIN_DIR\bin"
# or --platform windows / --platform linux to cut one player package (the source zip is always built)
```

The packager refuses disc images, retail BIOS files, generated C or binaries outside the allow-lists and writes one top-level folder per archive (mode `0755` for `TarzanRecomp`, `0644` for other files). `packaging/release.toml` matches `title.toml`; the shared `package_title_release.py` is unused because it pins OpenBIOS + SCPH-1001.

## Technical notes

- The `psxrecomp` pin `80b80138` on `chickenrun-cd-dma` (same as Chicken Run Recompiled) latches the in-flight CD-DMA destination and step at kick, so a pending multi-frame transfer is not redirected when the guest rewrites `MADR`/`BCR`/`CHCR`. `A/AE.` (LBA 296) and `A/AF.` (LBA 351) load at slot `0x800898D0` via runner `0x800291B4`; overlay AOT uses `aot/overlays.json` (2 recipes, required entries 3/3 and 4/4, `full_static_coverage_proven: false`). Before overlay AOT the verified scripts ran at 99.890% (5,957,892 interpreted) and 99.807% (11,442,796 interpreted).

## Credits and license

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) (fork [nekiklokan/psxrecomp](https://github.com/nekiklokan/psxrecomp)) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). OpenBIOS is from PCSX-Redux (MIT). *Disney's Tarzan* was developed by Eurocom and published by Sony Computer Entertainment America (North America, 1999); the later USA Rerelease was published by Take-Two Interactive. Tarzan and Disney's Tarzan are trademarks of their respective owners; this is an unofficial fan project, not affiliated with or endorsed by Disney, Eurocom, Sony Computer Entertainment or Take-Two Interactive. No game assets are distributed. Project code is licensed under the PolyForm Noncommercial License 1.0.0 (see `LICENSE`); the submodules keep their own licenses.
