from __future__ import annotations

from typing import Any


def _gate(
    metric: str,
    actual: float,
    threshold: float,
    comparator: str,
    weight: float,
    description: str,
) -> dict[str, Any]:
    if comparator == "<=":
        passed = actual <= threshold
    elif comparator == ">=":
        passed = actual >= threshold
    else:
        raise ValueError(f"Unsupported comparator: {comparator}")
    return {
        "metric": metric,
        "actual": round(actual, 4),
        "threshold": threshold,
        "comparator": comparator,
        "passed": passed,
        "weight": weight,
        "description": description,
    }


def score_risk(
    quality_metrics: dict[str, Any],
    resource_metrics: dict[str, Any],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    code_lines = float(quality_metrics.get("code_lines", 0) or 0)
    kloc = max(code_lines / 1000.0, 1.0)
    magic_per_kloc = float(quality_metrics.get("magic_number_count", 0)) / kloc

    gates = [
        _gate(
            "avg_cyclomatic_complexity",
            float(quality_metrics.get("avg_cyclomatic_complexity", 0)),
            float(thresholds["avg_cyclomatic_complexity"]),
            "<=",
            9.0,
            "Average cyclomatic complexity should stay under threshold.",
        ),
        _gate(
            "max_cyclomatic_complexity",
            float(quality_metrics.get("max_cyclomatic_complexity", 0)),
            float(thresholds["max_cyclomatic_complexity"]),
            "<=",
            7.0,
            "Maximum cyclomatic complexity indicates hotspot risk.",
        ),
        _gate(
            "max_function_length",
            float(quality_metrics.get("max_function_length", 0)),
            float(thresholds["max_function_length"]),
            "<=",
            7.0,
            "Large functions reduce reviewability and testability.",
        ),
        _gate(
            "duplication_ratio",
            float(quality_metrics.get("duplication_ratio", 0)),
            float(thresholds["duplication_ratio"]),
            "<=",
            7.0,
            "Duplicated logic increases defect propagation risk.",
        ),
        _gate(
            "goto_count",
            float(quality_metrics.get("goto_count", 0)),
            float(thresholds["goto_count"]),
            "<=",
            8.0,
            "goto usage is strongly constrained under MISRA guidance.",
        ),
        _gate(
            "magic_number_per_kloc",
            float(magic_per_kloc),
            float(thresholds["magic_number_per_kloc"]),
            "<=",
            6.0,
            "Too many magic numbers weakens maintainability.",
        ),
        _gate(
            "global_variable_count",
            float(quality_metrics.get("global_variable_count", 0)),
            float(thresholds["global_variable_count"]),
            "<=",
            6.0,
            "Excessive global state increases coupling and side effects.",
        ),
        _gate(
            "recursive_function_count",
            float(quality_metrics.get("recursive_function_count", 0)),
            float(thresholds["recursive_function_count"]),
            "<=",
            8.0,
            "Recursion in embedded systems can complicate timing/stack analysis.",
        ),
        _gate(
            "comment_ratio_min",
            float(quality_metrics.get("comment_ratio", 0)),
            float(thresholds["comment_ratio_min"]),
            ">=",
            4.0,
            "Low comment ratio can hurt maintainability for safety reviews.",
        ),
    ]

    if resource_metrics.get("available"):
        gates.extend(
            [
                _gate(
                    "rom_bytes",
                    float(resource_metrics.get("rom_bytes", 0)),
                    float(thresholds["rom_bytes_max"]),
                    "<=",
                    6.0,
                    "ROM usage should stay within platform budget.",
                ),
                _gate(
                    "ram_bytes",
                    float(resource_metrics.get("ram_bytes", 0)),
                    float(thresholds["ram_bytes_max"]),
                    "<=",
                    6.0,
                    "RAM usage should stay within platform budget.",
                ),
            ]
        )

    score = 100.0
    failed = [gate for gate in gates if not gate["passed"]]
    for gate in failed:
        score -= gate["weight"]
    score = max(score, 0.0)

    if score >= 85:
        level = "LOW"
    elif score >= 70:
        level = "MEDIUM"
    elif score >= 50:
        level = "HIGH"
    else:
        level = "CRITICAL"

    gate_result = {
        "pass": not failed,
        "failed_gates": [gate["metric"] for gate in failed],
        "details": gates,
    }

    return {
        "score": round(score, 2),
        "level": level,
        "failed_gate_count": len(failed),
        "magic_number_per_kloc": round(magic_per_kloc, 2),
        "gate_result": gate_result,
    }
