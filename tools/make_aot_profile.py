#!/usr/bin/env python3
"""Regenerate aot/overlays.json for Disney's Tarzan (USA, SCUS-94456).

The extracted directory must contain SCUS_944.56, A/AE. and A/AF. at their
original ISO9660 paths (on Windows the extractor strips the trailing dot, so
A/AE and A/AF are accepted as well).  Everything here is re-derived from
those three original disc files; no captured RAM or generated code is an
input.

Loader facts encoded (verified from the retail main EXE, analysis/disc_analysis.md
section 5):
  - The two-letter resource table at 0x80059DC8 holds 572 (u32 lba, u32 size)
    entries (AA. .. VZ.).  Entry 4 is A/AE. (LBA 296, 111,044 bytes) and
    entry 5 is A/AF. (LBA 351, 369,860 bytes).
  - The 4-slot overlay table at 0x8005AFA8 is
    [&table[4] (A/AE.), &table[5] (A/AF.), &table[5], NULL].
  - Overlay runner 0x800291B4(index) looks the entry up in 0x8005AFA8, loads
    it synchronously with 0x8001124C(entry_ptr, 0x800898D0), then calls the
    header callbacks at [image+4] (init), [image+8] (update, looped until it
    returns 0) and [image+0xC] (exit) through jalr.
  - Both overlays are copied verbatim to the shared slot 0x800898D0:
      A/AE. 0x1B1C4 bytes: +0 0x0001B1C4, +4 0x8008A018 (init),
            +8 0x80089B28 (update), +0xC 0x800898E4 (exit), +0x10 0x800A4A94
      A/AF. 0x5A4C4 bytes: +0 0x0004A55C, +4 0x8009FE2C (init),
            +8 0x8009FD84 (update), +0xC 0x8009FD38 (exit),
            +0x10/+0x18 0x800D3E2C (code entry), +0x14 0x800C2A80 (data)
    Only one overlay occupies the slot at a time; the runtime CRC guard picks
    the variant matching the live bytes.
"""
import argparse
import hashlib
import json
import os
import struct

EXE_BASE = 0x80010000
EXE_TEXT_OFFSET = 0x800
EXE_FILE = "SCUS_944.56"
EXE_SHA256 = "ccb2974f1648af7e41bf8bf9de46194e119e05b8843e130f6731f30d75099b5f"
DISC_SHA1 = "88745d36c18399ef3a7607486342ef42fbbb6321"

OVERLAY_BASE = 0x800898D0
FILE_TABLE = 0x80059DC8
OVERLAY_TABLE = 0x8005AFA8
RUNNER = 0x800291B4
LOADER = 0x8001124C

# (ISO name, extracted-name candidates, table index, lba, size, header, entries)
OVERLAYS = [
    {
        "file": "A/AE.",
        "candidates": ("A/AE.", "A/AE"),
        "index": 4,
        "lba": 296,
        "size": 0x1B1C4,
        # +0 size, +4 init, +8 update, +C exit, +10 end pointer
        "header": [0x0001B1C4, 0x8008A018, 0x80089B28, 0x800898E4, 0x800A4A94],
        "entries": [0x800898E4, 0x80089B28, 0x8008A018],
    },
    {
        "file": "A/AF.",
        "candidates": ("A/AF.", "A/AF"),
        "index": 5,
        "lba": 351,
        "size": 0x5A4C4,
        # +0 code-end offset, +4 init, +8 update, +C exit, +10/+18 code, +14 data
        "header": [0x0004A55C, 0x8009FE2C, 0x8009FD84, 0x8009FD38,
                   0x800D3E2C, 0x800C2A80, 0x800D3E2C],
        "entries": [0x8009FD38, 0x8009FD84, 0x8009FE2C, 0x800D3E2C],
        # Non-code data inside A/AF. is interleaved with code: the generic
        # static discoverer otherwise turns JAL-shaped data words in these
        # regions into bogus functions whose data words fail the generated-C
        # audit as unsupported instructions.  Excluding them keeps the
        # producer ranges on verified code only (strict bounds).
        "excluded_ranges": [
            (0x800C2454, 0x800CFBE8,
             "A/AF. data block: schema/string tables and pointer tables into the "
             "second data block; JAL-shaped data words misread as code roots"),
            (0x800D5FE8, 0x800E3D94,
             "A/AF. tail data block (16-bit tables, schema/strings after the final "
             "jr ra at 0x800D5FE0); no code"),
        ],
    },
]

# Main-EXE loader evidence: overlay table, file-table entries 4/5, runner code.
LOADER_WORDS = {
    0x8005AFA8: 0x80059DE8,
    0x8005AFAC: 0x80059DF0,
    0x8005AFB0: 0x80059DF0,
    0x8005AFB4: 0x00000000,
    0x80059DC8: 0x0000010D,  # table[0] AA. LBA 269
    0x80059DCC: 0x000029B8,  # table[0] size 10680
    0x80059DD0: 0x00000113,  # table[1] AB. LBA 275
    0x80059DD4: 0x00000054,  # table[1] size 84
    0x80059DE8: 0x00000128,  # table[4] A/AE. LBA 296
    0x80059DEC: 0x0001B1C4,  # table[4] size
    0x80059DF0: 0x0000015F,  # table[5] A/AF. LBA 351
    0x80059DF4: 0x0005A4C4,  # table[5] size
    0x800291D0: 0x244298D0,  # lui v0,0x8009 + addiu v0 -> 0x800898D0
    0x8002920C: 0x3C038006,  # lui v1,0x8006
    0x80029210: 0x2463AFA8,  # addiu v1,v1 -> 0x8005AFA8 (overlay table)
    0x80029214: 0x00111080,  # sll v0,s1,2
    0x80029218: 0x00431021,  # addu v0,v0,v1
    0x8002921C: 0x8C440000,  # lw a0,0(v0) -> entry pointer
    0x80029220: 0x3C058009,  # lui a1,0x8009
    0x80029224: 0x0C004493,  # jal 0x8001124C (load)
    0x80029228: 0x24A598D0,  # addiu a1,a1 -> 0x800898D0 (destination)
    0x80029248: 0x3C028008,  # lui v0,0x8008
    0x8002924C: 0x8C428D14,  # lw v0,-0x72EC(v0) -> state
    0x80029250: 0x3C038006,  # lui v1,0x8006
    0x80029254: 0x8C420004,  # lw v0,4(v0) -> init
    0x8002925C: 0x0040F809,  # jalr v0
    0x8002926C: 0x8C420008,  # lw v0,8(v0) -> update
    0x80029274: 0x0040F809,  # jalr v0
    0x800292AC: 0x8C42000C,  # lw v0,0xC(v0) -> exit
}


def word(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def read_first(root, candidates):
    for name in candidates:
        path = os.path.join(root, *name.split("/"))
        if os.path.isfile(path):
            with open(path, "rb") as f:
                return name, f.read()
    raise FileNotFoundError(f"none of {candidates} under {root}")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--extracted", default=os.path.join("analysis", "disc_extracted"),
                        help="directory containing SCUS_944.56, A/AE and A/AF")
    parser.add_argument("--out", default=os.path.join("aot", "overlays.json"))
    args = parser.parse_args()
    root = args.extracted

    exe = open(os.path.join(root, EXE_FILE), "rb").read()
    assert hashlib.sha256(exe).hexdigest() == EXE_SHA256, "boot EXE changed"
    assert len(exe) == 0x800 + 0x7A000, "unexpected boot EXE size"

    def exe_word(va):
        assert EXE_BASE <= va < EXE_BASE + 0x7A000
        return word(exe, EXE_TEXT_OFFSET + (va - EXE_BASE))

    main_values = {}
    for va, expected in LOADER_WORDS.items():
        actual = exe_word(va)
        assert actual == expected, f"loader word changed at 0x{va:08X}: 0x{actual:08X} != 0x{expected:08X}"
        main_values[f"0x{va:08X}"] = f"0x{actual:08X}"

    checks = [{
        "method": "words", "file": EXE_FILE, "base": "0x80010000",
        "file_offset": "0x800", "values": main_values,
    }]

    images = []
    for spec in OVERLAYS:
        iso_name, body = read_first(root, spec["candidates"])
        assert len(body) == spec["size"], f"size changed for {iso_name}: {len(body):#x}"
        # File table entry matches the file extent.
        lba = exe_word(FILE_TABLE + 8 * spec["index"])
        size = exe_word(FILE_TABLE + 8 * spec["index"] + 4)
        assert (lba, size) == (spec["lba"], spec["size"]), f"file table entry changed for {iso_name}"
        # Overlay table slot points at that entry (slots 0..2 are non-null).
        for slot in range(3):
            ptr = exe_word(OVERLAY_TABLE + 4 * slot)
            assert ptr in (FILE_TABLE + 8 * 4, FILE_TABLE + 8 * 5), "overlay table changed"
        assert exe_word(OVERLAY_TABLE) == FILE_TABLE + 8 * 4
        assert exe_word(OVERLAY_TABLE + 4) == FILE_TABLE + 8 * 5
        assert exe_word(OVERLAY_TABLE + 8) == FILE_TABLE + 8 * 5
        assert exe_word(OVERLAY_TABLE + 12) == 0
        # Header fields are absolute pointers into the loaded slot.
        for i, expected in enumerate(spec["header"]):
            actual = word(body, 4 * i)
            assert actual == expected, f"{iso_name} header +{4 * i:#x} changed: {actual:#x}"
        words = {f"0x{0:08X}": word(body, 0)}
        for entry in spec["entries"]:
            rel = entry - OVERLAY_BASE
            assert 0 <= rel <= len(body) - 4, f"entry outside {iso_name}"
            assert word(body, rel) != 0, f"entry word is zero in {iso_name}"
            words[f"0x{rel:08X}"] = word(body, rel)
        for i in range(len(spec["header"])):
            words[f"0x{4 * i:08X}"] = word(body, 4 * i)
        checks.append({
            "method": "words", "file": iso_name, "base": "0x0",
            "file_offset": "0x0",
            "values": {k: f"0x{v:08X}" for k, v in sorted(words.items())},
        })
        image = {
            "method": "fixed_address_extents",
            "allow_missing": True,
            "supplemental_entries": False,
            "extents": [{
                "file": iso_name,
                "file_offset": "0x0",
                "base": "0x0",
                "address": "0x0",
                "size": f"0x{len(body):X}",
                "sha256": hashlib.sha256(body).hexdigest(),
                "load_addr": f"0x{OVERLAY_BASE:08X}",
                "entries": [f"0x{x:08X}" for x in spec["entries"]],
            }],
        }
        excluded = []
        for start, end, reason in spec.get("excluded_ranges", []):
            rel_lo, rel_hi = start - OVERLAY_BASE, end - OVERLAY_BASE
            assert 0 <= rel_lo < rel_hi <= len(body) and start % 4 == 0 and end % 4 == 0
            excluded.append({
                "start": f"0x{start:08X}",
                "end": f"0x{end:08X}",
                "sha256": hashlib.sha256(body[rel_lo:rel_hi]).hexdigest(),
                "reason": reason,
            })
        if excluded:
            image["excluded_ranges"] = excluded
        images.append(image)

    # C/KN. is a pointer-table data resource whose entries point into A/AF.;
    # the generic raw-code heuristic misreads it as an overlay at 0x800D3E2C.
    # Exclude it from generic discovery (with its hash pinned in the reason).
    kn_name, kn_body = read_first(root, ("C/KN.", "C/KN"))
    kn_sha256 = hashlib.sha256(kn_body).hexdigest()

    profile = {
        "schema": "psxrecomp AOT methods v1",
        "game_id": "SCUS-94456",
        "disc_hashes": {"sha1": DISC_SHA1},
        "expected_records": len(images),
        "strict_bounds": True,
        "bios_resident": False,
        "static_output": "build/generated/game/overlays_static.c",
        "generic_exclude_files": [{
            "files": ["C/KN."],
            "reason": ("pointer-table data resource into A/AF. (sha256 " + kn_sha256 +
                       "), not executable code; generic raw-code heuristic misreads it at 0x800D3E2C"),
        }],
        "checks": checks,
        "images": images,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(profile, f, indent=2)
        f.write("\n")
    print(f"wrote {args.out}: {len(images)} images, {profile['expected_records']} records")
    for spec, image in zip(OVERLAYS, images):
        ext = image["extents"][0]
        print(f"  {spec['file']:8s} idx={spec['index']} off=0x0 size={ext['size']} "
              f"load={ext['load_addr']} entries={len(ext['entries'])}")


if __name__ == "__main__":
    main()
