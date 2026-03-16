from __future__ import annotations

import unittest

from project_metrics.config import DEFAULT_CONFIG
from project_metrics.scoring import score_risk


class ScoringTests(unittest.TestCase):
    def test_score_risk_with_failures(self) -> None:
        quality = {
            "code_lines": 1000,
            "avg_cyclomatic_complexity": 12.0,
            "max_cyclomatic_complexity": 25.0,
            "max_function_length": 100.0,
            "duplication_ratio": 0.2,
            "goto_count": 1,
            "magic_number_count": 100,
            "global_variable_count": 80,
            "recursive_function_count": 2,
            "comment_ratio": 0.05,
        }
        resource = {"available": True, "rom_bytes": 3_000_000, "ram_bytes": 1_000_000}
        thresholds = DEFAULT_CONFIG["thresholds"]

        risk = score_risk(quality, resource, thresholds)
        self.assertLess(risk["score"], 70)
        self.assertGreater(risk["failed_gate_count"], 0)
        self.assertFalse(risk["gate_result"]["pass"])


if __name__ == "__main__":
    unittest.main()
