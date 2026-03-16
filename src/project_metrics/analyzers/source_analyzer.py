from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from pathlib import Path
import re
from typing import Any

FUNCTION_PATTERN = re.compile(
    r"^\s*(?:[A-Za-z_]\w*[\s\*]+)+(?P<name>[A-Za-z_]\w*)\s*\([^;]*\)\s*\{"
)
CONTROL_KEYWORDS = {"if", "for", "while", "switch", "catch"}
COMPLEXITY_PATTERN = re.compile(r"\b(if|for|while|case|catch)\b|&&|\|\||\?")
GOTO_PATTERN = re.compile(r"\bgoto\b")
INTEGER_LITERAL_PATTERN = re.compile(r"(?<![\w.])-?\d+(?![\w.])")


def _iter_source_files(
    src: Path, extensions: list[str], exclude_dirs: list[str]
) -> list[Path]:
    files: list[Path] = []
    exclude_set = set(exclude_dirs)
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in extensions:
            continue
        if any(part in exclude_set for part in path.parts):
            continue
        files.append(path)
    return files


def _classify_lines(content: str) -> tuple[int, int, int, list[str]]:
    total_non_empty = 0
    comment_lines = 0
    code_lines = 0
    code_only_lines: list[str] = []
    in_block_comment = False

    for line in content.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        total_non_empty += 1
        if in_block_comment:
            comment_lines += 1
            if "*/" in stripped:
                in_block_comment = False
            continue
        if stripped.startswith("//"):
            comment_lines += 1
            continue
        if stripped.startswith("/*"):
            comment_lines += 1
            if "*/" not in stripped:
                in_block_comment = True
            continue
        if "/*" in stripped:
            comment_lines += 1
        code_lines += 1
        code_only_lines.append(line)
    return total_non_empty, code_lines, comment_lines, code_only_lines


def _find_function_end(lines: list[str], start_idx: int) -> int:
    depth = 0
    for idx in range(start_idx, len(lines)):
        line = lines[idx]
        depth += line.count("{")
        depth -= line.count("}")
        if depth == 0:
            return idx
    return len(lines) - 1


def _nesting_depth(text: str) -> int:
    depth = 0
    max_depth = 0
    for char in text:
        if char == "{":
            depth += 1
            max_depth = max(max_depth, depth)
        elif char == "}":
            depth = max(depth - 1, 0)
    return max_depth


def _count_magic_numbers(code_lines: list[str]) -> int:
    total = 0
    for line in code_lines:
        if line.lstrip().startswith("#"):
            continue
        for literal in INTEGER_LITERAL_PATTERN.findall(line):
            if literal in {"0", "1", "-1"}:
                continue
            total += 1
    return total


def _count_global_variables(lines: list[str]) -> int:
    depth = 0
    global_count = 0
    variable_pattern = re.compile(
        r"^\s*(?:static\s+)?(?:volatile\s+)?(?:unsigned\s+|signed\s+)?"
        r"(?:char|short|int|long|float|double|bool|uint\d+_t|int\d+_t|[A-Za-z_]\w*)"
        r"(?:\s+|\s*\*+\s*)([A-Za-z_]\w*)\s*(?:=.*)?;$"
    )
    for line in lines:
        stripped = line.strip()
        if depth == 0:
            if (
                stripped
                and not stripped.startswith("#")
                and "(" not in stripped
                and "typedef" not in stripped
                and "extern " not in stripped
                and not stripped.startswith("//")
                and "const " not in stripped
            ):
                if variable_pattern.match(stripped):
                    global_count += 1
        depth += line.count("{")
        depth -= line.count("}")
        depth = max(depth, 0)
    return global_count


def analyze_source_tree(
    src: Path,
    extensions: list[str],
    exclude_dirs: list[str],
) -> dict[str, Any]:
    files = _iter_source_files(src, extensions, exclude_dirs)
    total_loc = 0
    total_code = 0
    total_comment = 0
    function_lengths: list[int] = []
    function_complexities: list[int] = []
    function_nesting: list[int] = []
    recursive_functions = 0
    goto_count = 0
    magic_number_count = 0
    global_variable_count = 0
    all_code_lines: list[str] = []
    per_file_metrics: list[dict[str, Any]] = []

    for file_path in files:
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        lines = content.splitlines()
        loc, code_lines, comment_lines, code_only_lines = _classify_lines(content)
        total_loc += loc
        total_code += code_lines
        total_comment += comment_lines
        all_code_lines.extend(
            line.strip() for line in code_only_lines if len(line.strip()) >= 8
        )
        goto_count += len(GOTO_PATTERN.findall(content))
        magic_number_count += _count_magic_numbers(code_only_lines)
        global_variable_count += _count_global_variables(lines)

        idx = 0
        local_function_count = 0
        local_max_complexity = 0
        local_long_functions = 0
        local_risk_index = 0.0
        while idx < len(lines):
            line = lines[idx]
            matched = FUNCTION_PATTERN.match(line)
            if not matched:
                idx += 1
                continue

            name = matched.group("name")
            if name in CONTROL_KEYWORDS:
                idx += 1
                continue

            end_idx = _find_function_end(lines, idx)
            body_lines = lines[idx : end_idx + 1]
            body = "\n".join(body_lines)
            complexity = 1 + len(COMPLEXITY_PATTERN.findall(body))
            length = max(end_idx - idx + 1, 1)
            nesting = _nesting_depth(body)
            recursive = bool(
                re.search(rf"\b{re.escape(name)}\s*\(", "\n".join(body_lines[1:]))
            )

            function_lengths.append(length)
            function_complexities.append(complexity)
            function_nesting.append(nesting)
            recursive_functions += 1 if recursive else 0

            local_function_count += 1
            local_max_complexity = max(local_max_complexity, complexity)
            local_long_functions += 1 if length > 80 else 0
            local_risk_index += complexity * 0.6 + length * 0.2 + nesting * 3.0

            idx = end_idx + 1

        if local_function_count > 0:
            per_file_metrics.append(
                {
                    "file": file_path.as_posix(),
                    "function_count": local_function_count,
                    "max_cyclomatic_complexity": local_max_complexity,
                    "long_functions": local_long_functions,
                    "risk_index": round(local_risk_index, 2),
                }
            )

    line_counter = Counter(all_code_lines)
    duplicate_lines = sum(count for _, count in line_counter.items() if count > 1)
    duplication_ratio = duplicate_lines / total_code if total_code else 0.0

    hotspots = sorted(per_file_metrics, key=lambda item: item["risk_index"], reverse=True)[
        :10
    ]
    comment_ratio = total_comment / total_code if total_code else 0.0
    avg_length = statistics.mean(function_lengths) if function_lengths else 0.0
    avg_complexity = (
        statistics.mean(function_complexities) if function_complexities else 0.0
    )
    max_length = max(function_lengths, default=0)
    max_complexity = max(function_complexities, default=0)
    max_nesting = max(function_nesting, default=0)

    extension_counter = defaultdict(int)
    for item in files:
        extension_counter[item.suffix.lower()] += 1

    return {
        "files_scanned": len(files),
        "loc": total_loc,
        "code_lines": total_code,
        "comment_lines": total_comment,
        "comment_ratio": round(comment_ratio, 4),
        "language_breakdown": dict(extension_counter),
        "total_functions": len(function_lengths),
        "avg_function_length": round(avg_length, 2),
        "max_function_length": max_length,
        "avg_cyclomatic_complexity": round(avg_complexity, 2),
        "max_cyclomatic_complexity": max_complexity,
        "max_nesting_depth": max_nesting,
        "duplication_ratio": round(duplication_ratio, 4),
        "goto_count": goto_count,
        "magic_number_count": magic_number_count,
        "global_variable_count": global_variable_count,
        "recursive_function_count": recursive_functions,
        "misra_proxy_violations": {
            "goto_usage": goto_count,
            "magic_numbers": magic_number_count,
            "global_non_const_variables": global_variable_count,
            "recursive_calls": recursive_functions,
        },
        "hotspots": hotspots,
    }
