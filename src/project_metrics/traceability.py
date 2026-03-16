from __future__ import annotations

from typing import Any


CORE_TRACEABILITY = [
    {
        "indicator": "avg_cyclomatic_complexity",
        "aspice": "SWE.4.BP4",
        "misra_category": "Advisory",
        "description": "Control structural complexity at module design and implementation level.",
        "evidence_path": "quality_metrics.avg_cyclomatic_complexity",
    },
    {
        "indicator": "max_cyclomatic_complexity",
        "aspice": "SWE.4.BP4",
        "misra_category": "Advisory",
        "description": "Detect local hotspots that can reduce testability and analyzability.",
        "evidence_path": "quality_metrics.max_cyclomatic_complexity",
    },
    {
        "indicator": "max_function_length",
        "aspice": "SWE.3.BP3",
        "misra_category": "Advisory",
        "description": "Function granularity supports design consistency and code reviews.",
        "evidence_path": "quality_metrics.max_function_length",
    },
    {
        "indicator": "duplication_ratio",
        "aspice": "SWE.4.BP3",
        "misra_category": "Required",
        "description": "Reduce duplicated implementation and repeated defect patterns.",
        "evidence_path": "quality_metrics.duplication_ratio",
    },
    {
        "indicator": "goto_count",
        "aspice": "SWE.4.BP5",
        "misra_category": "Required",
        "description": "Constrain control flow constructs that degrade readability and safety.",
        "evidence_path": "quality_metrics.goto_count",
    },
    {
        "indicator": "global_variable_count",
        "aspice": "SWE.4.BP5",
        "misra_category": "Required",
        "description": "Control global state and hidden coupling across units.",
        "evidence_path": "quality_metrics.global_variable_count",
    },
    {
        "indicator": "recursive_function_count",
        "aspice": "SWE.5.BP1",
        "misra_category": "Required",
        "description": "Limit recursion risks for deterministic timing and stack analysis.",
        "evidence_path": "quality_metrics.recursive_function_count",
    },
    {
        "indicator": "rom_bytes",
        "aspice": "SWE.3.BP7",
        "misra_category": "N/A",
        "description": "Validate implementation against platform resource constraints.",
        "evidence_path": "resource_metrics.rom_bytes",
    },
    {
        "indicator": "ram_bytes",
        "aspice": "SWE.3.BP7",
        "misra_category": "N/A",
        "description": "Validate runtime memory usage against architecture budgets.",
        "evidence_path": "resource_metrics.ram_bytes",
    },
]


def _get_nested(data: dict[str, Any], path: str) -> Any:
    current: Any = data
    for token in path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(token)
    return current


def build_traceability_matrix(analysis: dict[str, Any]) -> list[dict[str, Any]]:
    gate_details = analysis.get("gate_result", {}).get("details", [])
    gate_map = {item.get("metric"): item for item in gate_details}

    matrix: list[dict[str, Any]] = []
    for entry in CORE_TRACEABILITY:
        indicator = entry["indicator"]
        gate = gate_map.get(indicator)
        matrix.append(
            {
                "indicator": indicator,
                "aspice": entry["aspice"],
                "misra_category": entry["misra_category"],
                "description": entry["description"],
                "evidence_path": entry["evidence_path"],
                "value": _get_nested(analysis, entry["evidence_path"]),
                "status": "N/A" if gate is None else ("PASS" if gate["passed"] else "FAIL"),
            }
        )
    return matrix
