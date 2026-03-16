from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import subprocess
from typing import Any


def _run_git(src: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(src), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def _parse_numstat(stdout: str) -> tuple[int, int, int, list[dict[str, Any]]]:
    added = 0
    deleted = 0
    touched: defaultdict[str, int] = defaultdict(int)
    for line in stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        add_str, del_str, path = parts
        if add_str == "-" or del_str == "-":
            continue
        try:
            add_val = int(add_str)
            del_val = int(del_str)
        except ValueError:
            continue
        added += add_val
        deleted += del_val
        touched[path] += add_val + del_val
    hotspots = sorted(
        (
            {"file": path, "churn": churn}
            for path, churn in touched.items()
        ),
        key=lambda item: item["churn"],
        reverse=True,
    )[:10]
    return added, deleted, len(touched), hotspots


def analyze_git(src: Path, enabled: bool, since_days: int = 90) -> dict[str, Any]:
    result: dict[str, Any] = {
        "enabled": enabled,
        "available": False,
        "since_days": since_days,
    }
    if not enabled:
        result["reason"] = "disabled_by_cli_or_config"
        return result

    probe = _run_git(src, ["rev-parse", "--is-inside-work-tree"])
    if probe.returncode != 0 or "true" not in probe.stdout.lower():
        result["reason"] = "not_a_git_worktree"
        return result

    commit_count_proc = _run_git(
        src, ["rev-list", "--count", f"--since={since_days}.days", "HEAD"]
    )
    author_proc = _run_git(
        src, ["shortlog", "-sn", f"--since={since_days}.days", "HEAD"]
    )
    numstat_proc = _run_git(
        src, ["log", f"--since={since_days}.days", "--numstat", "--pretty=tformat:"]
    )

    commit_count = 0
    if commit_count_proc.returncode == 0 and commit_count_proc.stdout.strip():
        try:
            commit_count = int(commit_count_proc.stdout.strip())
        except ValueError:
            commit_count = 0

    authors = 0
    if author_proc.returncode == 0 and author_proc.stdout.strip():
        authors = len([line for line in author_proc.stdout.splitlines() if line.strip()])

    added, deleted, files_touched, hotspots = _parse_numstat(numstat_proc.stdout)

    result.update(
        {
            "available": True,
            "commit_count": commit_count,
            "author_count": authors,
            "lines_added": added,
            "lines_deleted": deleted,
            "code_churn": added + deleted,
            "files_touched": files_touched,
            "hotspots": hotspots,
        }
    )
    return result
