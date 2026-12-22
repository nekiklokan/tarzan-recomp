#!/usr/bin/env bash
# Reproduce the Linux x86_64 verification runs from an extracted release
# package (or from build/release after a source build).
#
# Usage: tools/verify_linux.sh <package-dir> <path/to/Tarzan.cue> <inputs-dir> <out-dir>
#   <package-dir>  extracted TarzanRecomp-<version>-linux-x86_64 folder
#   <inputs-dir>   folder with title_probe.txt and gameplay_final.txt
#   <out-dir>      folder for captures and logs (created if missing)
#   BIOS=<path>    optional BIOS image (default: <package-dir>/bios/openbios.bin)
#
# Runs both routes under Xvfb with Mesa llvmpipe software OpenGL and a dummy
# SDL audio driver; captured WAVs are still written from the SPU output.
# The package folder must be writable (saves/ and settings are written there).
set -euo pipefail

if [[ $# -ne 4 ]]; then
  sed -n '2,14p' "$0" >&2
  exit 2
fi

PKG="$(cd "$1" && pwd)"
CUE_DIR="$(cd "$(dirname "$2")" && pwd)"
CUE="$CUE_DIR/$(basename "$2")"
INPUTS="$(cd "$3" && pwd)"
mkdir -p "$4"
OUT="$(cd "$4" && pwd)"
BIOS="${BIOS:-$PKG/bios/openbios.bin}"

for name in title_probe.txt gameplay_final.txt; do
  [[ -f "$INPUTS/$name" ]] || { echo "missing input script: $INPUTS/$name" >&2; exit 2; }
done
[[ -f "$CUE" ]] || { echo "missing disc cue: $CUE" >&2; exit 2; }
[[ -f "$BIOS" ]] || { echo "missing BIOS image: $BIOS" >&2; exit 2; }
[[ -x "$PKG/TarzanRecomp" ]] || { echo "missing executable: $PKG/TarzanRecomp" >&2; exit 2; }

run_route() {
  local name="$1" exit_frame="$2" from_frame="$3" script="$4"
  local dir="$OUT/$name"
  rm -rf "$dir"
  mkdir -p "$dir"
  echo "== $name: exit-at-frame=$exit_frame capture-from=$from_frame script=$script"
  (
    cd "$PKG"
    LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy \
      xvfb-run -a -s "-screen 0 1280x800x24" \
      ./TarzanRecomp --no-launcher --game game.toml --disc "$CUE" --bios "$BIOS" \
        --exit-at-frame "$exit_frame" --capture-out "$dir" \
        --capture-from "$from_frame" --capture-every 300 \
        --input-script "$INPUTS/$script" --capture-wav "$dir/audio.wav" \
        > "$OUT/$name.stdout.log" 2> "$OUT/$name.stderr.log"
  )
  local code=$?
  echo "$name exit=$code"
  grep -hE "OpenGL context created|bios_backend=|guest instructions|VBlank rows|capture: done" \
    "$OUT/$name.stdout.log" "$OUT/$name.stderr.log" || true
  ls "$dir" | grep -c '^frame_.*\.png$' | sed "s/^/$name frames=/"
  return $code
}

run_route verify_title_linux 13000 9900 title_probe.txt
run_route verify_gameplay_linux 14450 12050 gameplay_final.txt
