from __future__ import annotations

from typing import Any


TRACKED_METRICS: dict[str, tuple[str, int]] = {
    "quality_metrics.avg_cyclomatic_complexity": ("lower_is_better", 1),
    "quality_metrics.max_cyclomatic_complexity": ("lower_is_better", 1),
    "quality_metrics.max_function_length": ("lower_is_better", 1),
    "quality_metrics.duplication_ratio": ("lower_is_better", 1),
    "quality_metrics.comment_ratio": ("higher_is_better", 1),
    "quality_metrics.goto_count": ("lower_is_better", 2),
    "quality_metrics.global_variable_count": ("lower_is_better", 2),
    "quality_metrics.recursive_function_count": ("lower_is_better", 2),
    "resource_metrics.rom_bytes": ("lower_is_better", 3),
    "resource_metrics.ram_bytes": ("lower_is_better", 3),
    "risk_summary.score": ("higher_is_better", 0),
}


def _get_nested(data: dict[str, Any], path: str) -> Any:
    current: Any = data
    for token in path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(token)
    return current


def build_diff(base: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    changes: list[dict[str, Any]] = []
    improved = 0
    worsened = 0
    unchanged = 0

    for path, (direction, priority) in TRACKED_METRICS.items():
        base_value = _get_nested(base, path)
        target_value = _get_nested(target, path)
        if not isinstance(base_value, (int, float)) or not isinstance(
            target_value, (int, float)
        ):
            continue

        delta = float(target_value) - float(base_value)
        if delta == 0:
            status = "UNCHANGED"
            unchanged += 1
        elif direction == "lower_is_better":
            status = "IMPROVED" if delta < 0 else "WORSENED"
        else:
            status = "IMPROVED" if delta > 0 else "WORSENED"

        if status == "IMPROVED":
            improved += 1
        elif status == "WORSENED":
            worsened += 1

        changes.append(
            {
                "metric_path": path,
                "base": round(float(base_value), 4),
                "target": round(float(target_value), 4),
                "delta": round(delta, 4),
                "status": status,
                "priority": priority,
            }
        )

    changes.sort(
        key=lambda item: (item["priority"], 0 if item["status"] == "WORSENED" else 1)
    )
    return {
        "summary": {
            "improved": improved,
            "worsened": worsened,
            "unchanged": unchanged,
            "total_compared": len(changes),
        },
        "changes": changes,
    }
