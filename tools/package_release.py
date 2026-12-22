#!/usr/bin/env python3
"""Cut the Disney's Tarzan Recompiled release artifacts.

Produces under --out-dir (default dist/):
  TarzanRecomp-<version>-windows-x64.zip  runnable Windows x64 package
                                          (no disc, no retail BIOS, no generated code)
  TarzanRecomp-<version>-linux-x86_64.tar.gz
                                          portable Linux x86_64 package (same payload
                                          rules, ELF executable)
  tarzan-recomp-v<version>-src.zip        portable source tree with submodule contents
  SHA256SUMS.txt                          SHA-256 of every archive
  RELEASE_MANIFEST.json                   provenance and artifact metadata

Run after committing the tree you want to ship.  Needs build/release with a
release TarzanRecomp.exe (title.py build --mode release ...) for Windows, the
release TarzanRecomp ELF plus its staged runtime files (assets/, mods/,
input.ini, keybinds.ini) in --linux-build-dir for Linux (-DPSX_RUNTIME_... on
Linux puts them in build/release there; copy them to build/linux-release on a
Windows host), and the portable toolchain DLLs for Windows (--toolchain-bin
or PSXRECOMP_TOOLCHAIN_DIR/bin).  --platform limits which packages are cut.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = "Disney's Tarzan Recompiled"
EXE_NAME = "TarzanRecomp.exe"
LINUX_EXE_NAME = "TarzanRecomp"
LINUX_BUILD = {
    "platform": "linux-x86_64",
    "build_distro": "Debian 12 (bookworm)",
    "glibc": "2.36",
    "compiler": "GCC 12.2.0",
    "runtime_verification": "Xvfb + Mesa 22.3 llvmpipe (OpenGL 4.5 core, software rendering), SDL_AUDIODRIVER=dummy",
}
FORBIDDEN_SUFFIXES = {
    ".exe", ".dll", ".chd", ".cue", ".iso", ".img", ".sub", ".pdb", ".obj", ".o", ".a", ".lib",
    ".mcr", ".mcd", ".sav", ".psxrpl", ".zip", ".7z", ".rar", ".tar", ".gz", ".appimage",
    ".wav", ".mp3", ".ogg", ".flac", ".str", ".xa", ".vb", ".vh", ".vab", ".spu", ".so",
}
GENERATED_SUFFIXES = {".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".inl", ".s", ".asm"}
WINDOWS_PACKAGE_ALLOWED = {
    EXE_NAME, "libc++.dll", "libunwind.dll", "libwinpthread-1.dll",
    "bios/openbios.bin",
}
LINUX_PACKAGE_ALLOWED = {
    LINUX_EXE_NAME, "bios/openbios.bin", "tarzan-recomp.desktop", "tarzan-recomp.png",
}
PACKAGE_BIOS_ALLOWED = {"bios/openbios.bin", "bios/OpenBIOS.LICENSE"}
RUNTIME_DLLS = ("libc++.dll", "libunwind.dll", "libwinpthread-1.dll")
FORBIDDEN_SOURCE_PREFIXES = ("build/", "disc/", "analysis/", "runs/", "saves/", ".cache/", "dist/", "release-stage/")
BIOS_NAME_RE = re.compile(r"(?i)scph[0-9]")
BIOS_IMAGE_SUFFIXES = {"", ".bin", ".rom", ".img", ".iso", ".hex"}
PAYLOAD_TEXT_FILES = ("README.md", "CHANGELOG.md", "LICENSE", "VERSION", "launcher.json", "game.toml", ".recomp.json")
MEDIA_SUFFIXES = (".webp", ".jpg", ".svg")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_output(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8").strip()


def git_files(repo: Path, recurse: bool = False) -> list[str]:
    args = ["ls-files", "-z"]
    if recurse:
        args.append("--recurse-submodules")
    raw = subprocess.check_output(["git", "-C", str(repo), *args])
    return [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]


def check_package_file(rel: str, suffix: str, allowed: set[str], label: str) -> None:
    """Hard gate: nothing copyrighted / generated may enter a player package."""
    if rel in allowed:
        return
    if rel.startswith("bios/"):
        if rel not in PACKAGE_BIOS_ALLOWED:
            raise SystemExit(f"refusing BIOS file in {label} package: {rel}")
        return
    if suffix in FORBIDDEN_SUFFIXES:
        raise SystemExit(f"refusing forbidden file in {label} package: {rel}")
    if suffix in GENERATED_SUFFIXES:
        raise SystemExit(f"refusing generated source in {label} package: {rel}")
    # Retail BIOS dumps are named scphXXXX.bin / SCPH*.BIN; docs images that
    # merely mention the BIOS model in their filename (docs/media/scph5501.webp) are fine.
    if suffix in BIOS_IMAGE_SUFFIXES and BIOS_NAME_RE.search(Path(rel).name):
        raise SystemExit(f"refusing retail BIOS image in {label} package: {rel}")


def check_windows_file(rel: str, suffix: str) -> None:
    check_package_file(rel, suffix, WINDOWS_PACKAGE_ALLOWED, "Windows")


def check_linux_file(rel: str, suffix: str) -> None:
    check_package_file(rel, suffix, LINUX_PACKAGE_ALLOWED, "Linux")


def stage_common_payload(out: Path, version: str, build: Path, start_here: Path, newline: str) -> None:
    """Files shared by the Windows zip and the Linux tar.gz."""
    for folder in ("assets", "mods"):
        src = build / folder
        if not src.is_dir():
            raise SystemExit(f"missing runtime folder: {src}")
        shutil.copytree(src, out / folder)
    state = out / "mods" / "state.toml"
    if not state.is_file():
        state.write_text("format_version = 2\n", encoding="ascii", newline="\n")
    for name in ("openbios.bin", "OpenBIOS.LICENSE"):
        shutil.copy2(ROOT / "psxrecomp" / "bios" / name, out / "bios" / name)
    media = ROOT / "docs" / "media"
    if media.is_dir():
        (out / "docs" / "media").mkdir(parents=True)
        for item in sorted(media.iterdir()):
            if item.is_file() and item.suffix.lower() in MEDIA_SUFFIXES:
                shutil.copy2(item, out / "docs" / "media" / item.name)
    for name in PAYLOAD_TEXT_FILES:
        src = ROOT / name
        if not src.is_file():
            raise SystemExit(f"missing package payload file: {src}")
        shutil.copy2(src, out / name)
    template = start_here.read_text(encoding="utf-8")
    if "@VERSION@" not in template:
        raise SystemExit(f"START_HERE template has no @VERSION@ token: {start_here}")
    (out / "START_HERE.txt").write_text(template.replace("@VERSION@", version), encoding="ascii", newline=newline)
    for name in ("input.ini", "keybinds.ini"):
        src = build / name if (build / name).is_file() else ROOT / name
        if src.is_file():
            shutil.copy2(src, out / name)


def stage_windows(version: str, toolchain_bin: Path, stage_root: Path) -> Path:
    zip_base = f"TarzanRecomp-{version}-windows-x64"
    out = stage_root / "win" / zip_base
    if out.exists():
        shutil.rmtree(out)
    (out / "bios").mkdir(parents=True)
    build = ROOT / "build" / "release"
    exe = build / EXE_NAME
    if not exe.is_file():
        raise SystemExit(f"missing release executable: {exe} (run title.py build --mode release first)")
    shutil.copy2(exe, out / EXE_NAME)
    for dll in RUNTIME_DLLS:
        src = toolchain_bin / dll
        if not src.is_file():
            raise SystemExit(f"missing runtime DLL: {src}")
        shutil.copy2(src, out / dll)
    stage_common_payload(out, version, build, ROOT / "packaging" / "release" / "START_HERE.txt", "\r\n")
    # Hard gate: nothing copyrighted / generated may enter the player package.
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        check_windows_file(rel, path.suffix.lower())
    # Every disc-shaped runtime file the launcher names must be present (or
    # deliberately omitted: only OpenBIOS is bundled, never a retail BIOS).
    if not (out / "launcher.json").is_file() or not (out / "bios" / "openbios.bin").is_file():
        raise SystemExit("Windows package is missing launcher.json or bios/openbios.bin")
    if not (out / "input.ini").is_file() or not (out / "keybinds.ini").is_file():
        raise SystemExit("Windows package is missing input.ini or keybinds.ini")
    return stage_root / "win"


def stage_linux(version: str, linux_build: Path, stage_root: Path) -> Path:
    tar_base = f"TarzanRecomp-{version}-linux-x86_64"
    out = stage_root / "linux" / tar_base
    if out.exists():
        shutil.rmtree(out)
    (out / "bios").mkdir(parents=True)
    build = linux_build
    exe = build / LINUX_EXE_NAME
    if not exe.is_file():
        raise SystemExit(f"missing Linux release executable: {exe} (pass --linux-build-dir)")
    with exe.open("rb") as handle:
        ident = handle.read(20)
    if ident[:4] != b"\x7fELF" or len(ident) < 20 or ident[4] != 2:
        raise SystemExit(f"Linux release executable is not an ELF64 binary: {exe}")
    shutil.copy2(exe, out / LINUX_EXE_NAME)
    os.chmod(out / LINUX_EXE_NAME, 0o755)
    stage_common_payload(out, version, build, ROOT / "packaging" / "release" / "START_HERE-linux.txt", "\n")
    if not (out / "input.ini").is_file() or not (out / "keybinds.ini").is_file():
        raise SystemExit(f"Linux build folder is missing input.ini or keybinds.ini: {build}")
    desktop = ROOT / "packaging" / "linux" / "TarzanRecomp.desktop"
    icon = build / "assets" / "psxrecomp.png"
    if not desktop.is_file() or not icon.is_file():
        raise SystemExit("Linux package is missing the desktop entry or icon source")
    shutil.copy2(desktop, out / "TarzanRecomp.desktop")
    shutil.copy2(icon, out / "tarzan-recomp.png")
    # Hard gate: no Windows binaries, game data, retail BIOS or generated code.
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        check_linux_file(rel, path.suffix.lower())
    data = (out / LINUX_EXE_NAME).read_bytes()
    if data[:4] != b"\x7fELF":
        raise SystemExit("staged Linux executable lost its ELF header")
    if not (out / "launcher.json").is_file() or not (out / "bios" / "openbios.bin").is_file():
        raise SystemExit("Linux package is missing launcher.json or bios/openbios.bin")
    return out


def create_tar_gz(source_dir: Path, output: Path, executables: set[str]) -> None:
    """Write a portable .tar.gz with one top-level folder and POSIX modes.

    source_dir is the top-level folder itself; executables holds archive paths
    (relative, with the top folder prefix) that get mode 0755 instead of 0644.
    """
    source_dir = source_dir.resolve()
    output = output.resolve()
    top = source_dir.name
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{output.name}.", suffix=".tmp", dir=output.parent)
    os.close(fd)
    tmp_tar = Path(tmp_name)
    epoch = int(time.time())
    try:
        with tarfile.open(tmp_tar, "w", format=tarfile.PAX_FORMAT) as archive:
            def add(rel: str, path: Path) -> None:
                info = tarfile.TarInfo(rel)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mtime = epoch
                if path.is_dir():
                    info.type = tarfile.DIRTYPE
                    info.mode = 0o755
                    archive.addfile(info)
                else:
                    info.type = tarfile.REGTYPE
                    info.mode = 0o755 if rel in executables else 0o644
                    info.size = path.stat().st_size
                    with path.open("rb") as handle:
                        archive.addfile(info, handle)
            add(top, source_dir)
            for dirpath, dirnames, filenames in os.walk(source_dir):
                dirnames.sort()
                filenames.sort()
                base = Path(dirpath)
                for name in dirnames:
                    add(f"{top}/{(base / name).relative_to(source_dir).as_posix()}", base / name)
                for name in filenames:
                    add(f"{top}/{(base / name).relative_to(source_dir).as_posix()}", base / name)
        with tmp_tar.open("rb") as src, output.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz:
                shutil.copyfileobj(src, gz, 1 << 20)
    finally:
        tmp_tar.unlink(missing_ok=True)


def stage_source(version: str, stage_root: Path) -> Path:
    top = f"tarzan-recomp-{version}"
    # stage_root/src/<top> contains the repo tree; zip stage_root/src so the
    # archive has one top-level folder.
    dest = stage_root / "src" / top
    dest.mkdir(parents=True, exist_ok=True)
    copied = 0
    for repo, prefix, recurse in ((ROOT, "", False), (ROOT / "psxrecomp", "psxrecomp/", True),
                                  (ROOT / "recomp-ui", "recomp-ui/", True)):
        for rel in git_files(repo, recurse):
            rel_posix = rel.replace("\\", "/")
            if prefix == "" and rel_posix in ("psxrecomp", "recomp-ui"):
                continue
            if "/.git/" in f"/{rel_posix}/" or rel_posix.startswith(".git/"):
                continue
            src = repo / rel
            if not src.is_file():
                raise SystemExit(f"tracked file missing on disk: {repo}/{rel}")
            target = dest / (prefix + rel_posix)
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            copied += 1
    # Hard gate: source tree must not contain binaries / game data / generated code.
    for path in dest.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(dest).as_posix()
        if rel.startswith(FORBIDDEN_SOURCE_PREFIXES):
            raise SystemExit(f"refusing generated/private path in source package: {rel}")
        if not rel.startswith(("psxrecomp/", "recomp-ui/")):
            suf = path.suffix.lower()
            if suf in FORBIDDEN_SUFFIXES:
                raise SystemExit(f"refusing forbidden file in source package: {rel}")
            if suf in BIOS_IMAGE_SUFFIXES and BIOS_NAME_RE.search(path.name):
                raise SystemExit(f"refusing retail BIOS image in source package: {rel}")
            if suf == ".json" and path.name.startswith("overlay_captures"):
                raise SystemExit(f"refusing runtime capture in source package: {rel}")
            if path.name.startswith("psx_freeze_") or path.name == "psx_last_run_report.json":
                raise SystemExit(f"refusing runtime capture in source package: {rel}")
    print(f"staged source tree: {copied} files")
    return stage_root / "src"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=(ROOT / "VERSION").read_text().strip())
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    parser.add_argument("--platform", choices=("windows", "linux", "all"), default="all",
                        help="which player packages to build (source archive is always built)")
    parser.add_argument("--toolchain-bin", type=Path,
                        default=Path(os.environ.get("PSXRECOMP_TOOLCHAIN_DIR", "")) / "bin")
    parser.add_argument("--linux-build-dir", type=Path, default=ROOT / "build" / "linux-release",
                        help="folder holding the Linux release ELF plus staged assets/, mods/, input.ini, keybinds.ini")
    args = parser.parse_args()
    version = args.version
    out_dir = args.out_dir.resolve()
    stage_root = out_dir / "stage"
    if stage_root.exists():
        shutil.rmtree(stage_root)
    stage_root.mkdir(parents=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_tool = ROOT / "psxrecomp" / "tools" / "create_release_zip.py"
    artifacts: list[tuple[Path, str, str]] = []

    if args.platform in ("windows", "all"):
        toolchain_bin = args.toolchain_bin
        if not (toolchain_bin / "libc++.dll").is_file():
            raise SystemExit(f"toolchain bin not found or missing DLLs: {toolchain_bin} (pass --toolchain-bin)")
        win_src = stage_windows(version, toolchain_bin, stage_root)
        target = out_dir / f"TarzanRecomp-{version}-windows-x64.zip"
        if target.exists():
            target.unlink()
        subprocess.run([sys.executable, str(zip_tool), "--source", str(win_src), "--output", str(target)], check=True)
        artifacts.append((target, "windows-x64", "zip"))
    if args.platform in ("linux", "all"):
        linux_src = stage_linux(version, args.linux_build_dir.resolve(), stage_root)
        target = out_dir / f"TarzanRecomp-{version}-linux-x86_64.tar.gz"
        if target.exists():
            target.unlink()
        create_tar_gz(linux_src, target, {f"{linux_src.name}/{LINUX_EXE_NAME}", f"{linux_src.name}/TarzanRecomp.desktop"})
        artifacts.append((target, "linux-x86_64", "tar.gz"))
    src_parent = stage_source(version, stage_root)
    target = out_dir / f"tarzan-recomp-v{version}-src.zip"
    if target.exists():
        target.unlink()
    subprocess.run([sys.executable, str(zip_tool), "--source", str(src_parent), "--output", str(target)], check=True)
    artifacts.append((target, "source", "zip"))

    sums = []
    manifest_files = []
    for target, platform, kind in artifacts:
        digest = sha256(target)
        sums.append(f"{digest}  {target.name}")
        manifest_files.append({"name": target.name, "platform": platform, "format": kind,
                               "sha256": digest, "size": target.stat().st_size})
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="ascii", newline="\n")
    manifest = {
        "product": PRODUCT,
        "version": version,
        "tag": f"v{version}",
        "commit": git_output(ROOT, "rev-parse", "HEAD"),
        "psxrecomp": git_output(ROOT / "psxrecomp", "rev-parse", "HEAD"),
        "recomp_ui": git_output(ROOT / "recomp-ui", "rev-parse", "HEAD"),
        "psxrecomp_origin": "https://github.com/nekiklokan/psxrecomp (branch chickenrun-cd-dma)",
        "linux_build": LINUX_BUILD,
        "artifacts": manifest_files,
    }
    (out_dir / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("wrote:")
    for target in [*(a[0] for a in artifacts), out_dir / "SHA256SUMS.txt", out_dir / "RELEASE_MANIFEST.json"]:
        print(f"  {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
