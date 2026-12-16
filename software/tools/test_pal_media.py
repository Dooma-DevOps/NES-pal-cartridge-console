import tempfile
import unittest
from pathlib import Path

from pal_media import atomic_json, parse, scan


def rom(*, modern=False, pal=False, subtype=0, chr_banks=1, extra=b""):
    h = bytearray(b"NES\x1a" + bytes(12))
    h[4], h[5] = 1, chr_banks
    if modern:
        h[7], h[8], h[12] = 8, subtype << 4, int(pal)
        if not chr_banks:
            h[11] = 7
    else:
        h[9] = int(pal)
    return bytes(h) + bytes(16384 + chr_banks * 8192) + extra


class MediaTests(unittest.TestCase):
    def test_pal_mapper_0(self):
        game = parse(rom(modern=True, pal=True), "games/Lab.nes")
        self.assertEqual((game.timing, game.mapper, game.chr_bytes), ("pal", 0, 8192))
        self.assertTrue(game.starter_mapper_candidate)

    def test_submapper_and_region(self):
        self.assertFalse(parse(rom(modern=True, pal=True, subtype=1), "x.nes").starter_mapper_candidate)
        self.assertFalse(parse(rom(modern=True), "x.nes").starter_mapper_candidate)
        self.assertEqual(parse(rom(), "x.nes").timing, "unknown")

    def test_ram_and_malformed(self):
        self.assertEqual(parse(rom(modern=True, chr_banks=0), "x.nes").chr_ram_bytes, 8192)
        for data in (b"", rom()[:-3], rom(extra=b"x")):
            with self.assertRaises(ValueError):
                parse(data, "x.nes")

    def test_scan_is_deterministic(self):
        with tempfile.TemporaryDirectory() as mount:
            card = Path(mount)
            (card/"games").mkdir()
            (card/"games/b.nes").write_bytes(rom())
            (card/"games/A.NES").write_bytes(rom())
            (card/"games/invalid.nes").write_bytes(b"bad")
            index = scan(card)
            self.assertEqual([game["title"] for game in index["games"]], ["A", "b"])
            self.assertEqual(len(index["skipped"]), 1)
            atomic_json(card/"system/library.json", index)
            self.assertTrue((card/"system/library.json").exists())


if __name__ == "__main__":
    unittest.main()
