from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


DEFAULT_CONFIG: dict[str, Any] = {
    "project": {"name": ""},
    "source": {
        "extensions": [".c", ".h", ".cc", ".cpp", ".hpp", ".cxx", ".hxx"],
        "exclude_dirs": [
            ".git",
            ".idea",
            ".vscode",
            "build",
            "out",
            "dist",
            "third_party",
        ],
    },
    "git": {"enabled": True, "since_days": 90},
    "metrics": {"quality": True, "resource": True, "traceability": True},
    "thresholds": {
        "avg_cyclomatic_complexity": 10.0,
        "max_cyclomatic_complexity": 20.0,
        "max_function_length": 80.0,
        "duplication_ratio": 0.12,
        "goto_count": 0.0,
        "magic_number_per_kloc": 30.0,
        "global_variable_count": 30.0,
        "recursive_function_count": 0.0,
        "comment_ratio_min": 0.15,
        "rom_bytes_max": 2_097_152.0,
        "ram_bytes_max": 524_288.0,
    },
    "output": {"html_theme": "default", "include_file_metrics": True},
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _load_yaml_text(raw: str, path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError(
            "YAML parsing requires PyYAML. Install with: "
            "pip install -i https://pypi.tuna.tsinghua.edu.cn/simple PyYAML"
        )
    parsed = yaml.safe_load(raw)
    if parsed is None:
        return {}
    if not isinstance(parsed, dict):
        raise ValueError(f"Unsupported config format in {path}")
    return parsed


def load_config(config_path: str | None) -> dict[str, Any]:
    config = copy.deepcopy(DEFAULT_CONFIG)
    if not config_path:
        return config

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        parsed = json.loads(raw)
    else:
        parsed = _load_yaml_text(raw, path)
    if not isinstance(parsed, dict):
        raise ValueError("Config root must be an object.")
    return _deep_merge(config, parsed)
