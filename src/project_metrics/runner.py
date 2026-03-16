from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from project_metrics.analyzers.build_artifact_parser import parse_build_artifacts
from project_metrics.analyzers.git_analyzer import analyze_git
from project_metrics.analyzers.source_analyzer import analyze_source_tree
from project_metrics.scoring import score_risk
from project_metrics.traceability import build_traceability_matrix


def run_analysis(
    src: Path,
    build_artifacts_path: str | None,
    git_enabled: bool,
    config: dict[str, Any],
    project_name: str | None = None,
) -> dict[str, Any]:
    source_cfg = config.get("source", {})
    git_cfg = config.get("git", {})
    thresholds = config.get("thresholds", {})

    quality_metrics = analyze_source_tree(
        src=src,
        extensions=source_cfg.get("extensions", []),
        exclude_dirs=source_cfg.get("exclude_dirs", []),
    )
    resource_metrics = parse_build_artifacts(build_artifacts_path)
    git_metrics = analyze_git(
        src=src,
        enabled=git_enabled and bool(git_cfg.get("enabled", True)),
        since_days=int(git_cfg.get("since_days", 90)),
    )
    risk_summary = score_risk(
        quality_metrics=quality_metrics,
        resource_metrics=resource_metrics,
        thresholds=thresholds,
    )

    project_info = {
        "name": project_name or config.get("project", {}).get("name") or src.name,
        "src_path": str(src.resolve()),
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "git_enabled": git_enabled,
        "build_artifacts_path": build_artifacts_path or "",
    }

    analysis = {
        "project_info": project_info,
        "quality_metrics": quality_metrics,
        "resource_metrics": resource_metrics,
        "git_metrics": git_metrics,
        "risk_summary": risk_summary,
        "gate_result": risk_summary["gate_result"],
    }
    analysis["traceability_matrix"] = build_traceability_matrix(analysis)
    return analysis
