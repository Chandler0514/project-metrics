from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from project_metrics.analyzers.source_analyzer import analyze_source_tree


SAMPLE_C = """
#include <stdint.h>

int global_counter = 0;

static int compute(int value) {
    int local = value + 7;
    if (local > 10) {
        local = local + 3;
    }
    return local;
}

int process(int input) {
    int value = compute(input);
    if (value > 20) {
        goto END;
    }
    value = value + 100;
END:
    return value;
}
"""


class SourceAnalyzerTests(unittest.TestCase):
    def test_analyze_source_tree_basic_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            src_dir = Path(temp_dir)
            (src_dir / "main.c").write_text(SAMPLE_C, encoding="utf-8")
            metrics = analyze_source_tree(
                src=src_dir,
                extensions=[".c", ".h", ".cpp", ".hpp"],
                exclude_dirs=[],
            )

            self.assertEqual(metrics["files_scanned"], 1)
            self.assertGreaterEqual(metrics["total_functions"], 2)
            self.assertGreater(metrics["avg_cyclomatic_complexity"], 1)
            self.assertGreater(metrics["goto_count"], 0)
            self.assertGreater(metrics["magic_number_count"], 0)


if __name__ == "__main__":
    unittest.main()
