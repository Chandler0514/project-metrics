from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from project_metrics.analyzers.build_artifact_parser import parse_build_artifacts


MAP_SAMPLE = """
 .text          0x00000000       0x1200
 .rodata        0x00001200       0x0400
 .data          0x20000000       0x0100
 .bss           0x20000100       0x0200
"""


class BuildArtifactParserTests(unittest.TestCase):
    def test_parse_map_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            map_path = Path(temp_dir) / "firmware.map"
            map_path.write_text(MAP_SAMPLE, encoding="utf-8")

            metrics = parse_build_artifacts(str(map_path))
            self.assertTrue(metrics["available"])
            self.assertEqual(metrics["text_bytes"], 0x1200)
            self.assertEqual(metrics["data_bytes"], 0x0100)
            self.assertEqual(metrics["bss_bytes"], 0x0200)
            self.assertGreater(metrics["rom_bytes"], 0)
            self.assertGreater(metrics["ram_bytes"], 0)


if __name__ == "__main__":
    unittest.main()
