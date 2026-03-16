from __future__ import annotations

import unittest

from project_metrics.traceability import build_traceability_matrix


class TraceabilityTests(unittest.TestCase):
    def test_build_traceability_matrix(self) -> None:
        analysis = {
            "quality_metrics": {
                "avg_cyclomatic_complexity": 8.0,
                "max_cyclomatic_complexity": 15.0,
                "max_function_length": 60.0,
                "duplication_ratio": 0.05,
                "goto_count": 0,
                "global_variable_count": 5,
                "recursive_function_count": 0,
            },
            "resource_metrics": {"rom_bytes": 100_000, "ram_bytes": 20_000},
            "gate_result": {
                "details": [
                    {"metric": "avg_cyclomatic_complexity", "passed": True},
                    {"metric": "goto_count", "passed": True},
                    {"metric": "rom_bytes", "passed": True},
                ]
            },
        }
        rows = build_traceability_matrix(analysis)
        self.assertTrue(rows)
        aspice_codes = {row["aspice"] for row in rows}
        self.assertIn("SWE.3.BP7", aspice_codes)
        self.assertIn("SWE.4.BP4", aspice_codes)


if __name__ == "__main__":
    unittest.main()
