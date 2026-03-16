from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from project_metrics.cli import main


SAMPLE_C = """
int sum(int a, int b) {
    if (a > 10) {
        return a + b;
    }
    return a - b;
}
"""


class CliIntegrationTests(unittest.TestCase):
    def test_analyze_report_diff_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            src = root / "src"
            src.mkdir()
            (src / "main.c").write_text(SAMPLE_C, encoding="utf-8")
            analysis = root / "analysis.json"
            html_out = root / "report"
            diff_out = root / "diff.json"

            analyze_code = main(
                [
                    "analyze",
                    "--src",
                    str(src),
                    "--git",
                    "off",
                    "--output",
                    str(analysis),
                ]
            )
            self.assertEqual(analyze_code, 0)
            self.assertTrue(analysis.exists())

            report_code = main(
                [
                    "report",
                    "--input",
                    str(analysis),
                    "--format",
                    "html",
                    "--out",
                    str(html_out),
                ]
            )
            self.assertEqual(report_code, 0)
            self.assertTrue((html_out / "report.html").exists())

            diff_code = main(
                [
                    "diff",
                    "--base",
                    str(analysis),
                    "--target",
                    str(analysis),
                    "--out",
                    str(diff_out),
                ]
            )
            self.assertEqual(diff_code, 0)
            self.assertTrue(diff_out.exists())


if __name__ == "__main__":
    unittest.main()
