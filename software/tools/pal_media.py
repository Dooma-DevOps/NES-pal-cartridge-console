#!/usr/bin/env python3
"""Build a deterministic PAL console game index from ROM files you supply."""
import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import tempfile


MAX_FILE = 64 * 1024 * 1024
REGIONS = ("ntsc", "pal", "multi", "dendy")


def nes2_size(low, high, unit):
    if high == 15:
        return (1 << (low >> 2)) * (2 * (low & 3) + 1)
    return ((high << 8) | low) * unit


@dataclass(frozen=True)
class Game:
    path: str
    title: str
    sha256: str
    format: str
    mapper: int
    submapper: int
    timing: str
    battery: bool
    mirroring: str
    trainer: bool
    prg_bytes: int
    chr_bytes: int
    prg_ram_bytes: int
    prg_nvram_bytes: int
    chr_ram_bytes: int
    chr_nvram_bytes: int
    starter_mapper_candidate: bool


def parse(data, path):
    if len(data) < 16 or data[:4] != b"NES\x1a":
        raise ValueError("invalid NES header")
    h = data[:16]
    fmt = h[7] & 0x0C
    if fmt not in (0, 8):
        raise ValueError("unsupported header version")
    if h[7] & 3:
        raise ValueError("nonstandard console type")
    if fmt == 0 and any(h[12:16]):
        raise ValueError("legacy header contains conflicting metadata")
    if fmt == 0 and h[9] & 0xFE:
        raise ValueError("legacy header uses reserved timing bits")

    mapper = (h[6] >> 4) | (h[7] & 0xF0)
    battery = bool(h[6] & 2)
    trainer = bool(h[6] & 4)
    mirroring = "four-screen" if h[6] & 8 else "vertical" if h[6] & 1 else "horizontal"
    submapper = 0
    prg_ram = prg_nvram = chr_ram = chr_nvram = 0
    if fmt == 8:
        mapper |= (h[8] & 15) << 8
        submapper = h[8] >> 4
        prg = nes2_size(h[4], h[9] & 15, 16384)
        chr_size = nes2_size(h[5], h[9] >> 4, 8192)
        timing = REGIONS[h[12] & 3]

        def ram_bytes(nibble):
            return 64 << nibble if nibble else 0

        prg_ram = ram_bytes(h[10] & 15)
        prg_nvram = ram_bytes(h[10] >> 4)
        chr_ram = ram_bytes(h[11] & 15)
        chr_nvram = ram_bytes(h[11] >> 4)
    else:
        prg, chr_size = h[4] * 16384, h[5] * 8192
        timing = "pal" if h[9] & 1 else "unknown"
        if not chr_size:
            chr_ram = 8192
        # iNES often uses zero as an unspecified or legacy default. Use explicit
        # metadata where present and never infer a save from an all-zero field.
        if battery:
            prg_nvram = (h[8] or 1) * 8192
        elif h[8]:
            prg_ram = h[8] * 8192

    expected = 16 + (512 if trainer else 0) + prg + chr_size
    if not prg or expected != len(data):
        raise ValueError(f"header describes {expected} bytes, file has {len(data)}")
    candidate = (
        mapper == 0 and submapper == 0 and not trainer and not battery
        and not prg_ram and not prg_nvram and not chr_nvram
        and mirroring != "four-screen" and prg in (16384, 32768)
        and ((chr_size == 8192 and chr_ram == 0) or (chr_size == 0 and chr_ram == 8192))
        and timing in ("pal", "multi", "unknown")
    )
    return Game(str(path), Path(path).stem, hashlib.sha256(data).hexdigest(),
                "NES 2.0" if fmt == 8 else "iNES", mapper, submapper, timing, battery,
                mirroring, trainer, prg, chr_size, prg_ram, prg_nvram, chr_ram, chr_nvram, candidate)


def atomic_json(destination, content):
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent,
                                         prefix=".library-", delete=False) as stream:
            temp_path = Path(stream.name)
            json.dump(content, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
        temp_path.replace(destination)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def scan(card):
    index = {"schema": 1, "games": [], "skipped": []}
    games = card / "games"
    if not games.is_dir():
        raise ValueError(f"{games} is missing. Run init for your card directory.")
    for source in sorted(games.rglob("*"), key=lambda p: (p.as_posix().casefold(),p.as_posix())):
        if source.suffix.lower() != ".nes" or not source.is_file():
            continue
        rel = source.relative_to(card).as_posix()
        try:
            if source.is_symlink() or not source.resolve().is_relative_to(games.resolve()):
                raise ValueError("external or linked file")
            with source.open("rb") as stream:
                data = stream.read(MAX_FILE + 1)
            if len(data) > MAX_FILE:
                raise ValueError("larger than 64 MiB")
            index["games"].append(asdict(parse(data, rel)))
        except (ValueError, OSError) as error:
            index["skipped"].append({"path": rel, "reason": str(error)})
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create the console folders without formatting the disk").add_argument("card", type=Path)
    list_parser = sub.add_parser("scan", help="Read the games folder and validate iNES and NES 2.0 headers")
    list_parser.add_argument("card", type=Path)
    list_parser.add_argument("--write", action="store_true", help="Replace system/library.json atomically")
    args = parser.parse_args()
    if not args.card.is_dir():
        parser.error("the card directory must exist")
    if args.command == "init":
        for folder in ("games","saves","system","updates"):
            target=args.card/folder
            if target.is_symlink():
                parser.error(f"{folder} must be a normal directory")
            target.mkdir(exist_ok=True)
        return
    if (args.card/"games").is_symlink() or (args.card/"system").is_symlink():
        parser.error("games and system must be normal directories")
    try:
        index=scan(args.card)
        if args.write:
            atomic_json(args.card/"system/library.json", index)
        print(json.dumps(index,ensure_ascii=False,indent=2))
    except (OSError,ValueError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
