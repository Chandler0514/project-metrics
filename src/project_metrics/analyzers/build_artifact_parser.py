from __future__ import annotations

from pathlib import Path
import re
from typing import Any

SECTION_LINE_PATTERN = re.compile(
    r"^\s*(\.[A-Za-z0-9_.$]+)\s+0x[0-9a-fA-F]+\s+0x([0-9a-fA-F]+)"
)
SIZE_TABLE_PATTERN = re.compile(
    r"^\s*(\d+)\s+(\d+)\s+(\d+)\s+\d+\s+[0-9a-fA-F]+\s+\S+"
)


def _parse_size(token: str) -> int:
    token = token.strip().upper()
    if not token:
        return 0
    if token.startswith("0X"):
        return int(token, 16)
    if token.endswith("KB"):
        return int(float(token[:-2]) * 1024)
    if token.endswith("MB"):
        return int(float(token[:-2]) * 1024 * 1024)
    if token.endswith("B"):
        return int(float(token[:-1]))
    return int(float(token))


def _parse_map_file(path: Path, sections: dict[str, int]) -> None:
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        section_match = SECTION_LINE_PATTERN.match(line)
        if section_match:
            section_name = section_match.group(1)
            section_size = int(section_match.group(2), 16)
            sections[section_name] = sections.get(section_name, 0) + section_size
            continue

        upper = line.upper()
        if "ROM" in upper and ":" in line:
            parts = line.split(":", 1)
            try:
                sections["ROM_TOTAL"] = sections.get("ROM_TOTAL", 0) + _parse_size(parts[1])
            except ValueError:
                pass
        if "RAM" in upper and ":" in line:
            parts = line.split(":", 1)
            try:
                sections["RAM_TOTAL"] = sections.get("RAM_TOTAL", 0) + _parse_size(parts[1])
            except ValueError:
                pass


def _parse_log_file(path: Path, sections: dict[str, int]) -> None:
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        table_match = SIZE_TABLE_PATTERN.match(line)
        if table_match:
            sections[".text"] = sections.get(".text", 0) + int(table_match.group(1))
            sections[".data"] = sections.get(".data", 0) + int(table_match.group(2))
            sections[".bss"] = sections.get(".bss", 0) + int(table_match.group(3))
            continue

        parsed = re.search(r"(ROM|FLASH)\s*[:=]\s*([0-9A-Za-z.]+(?:KB|MB|B)?)", line, re.I)
        if parsed:
            sections["ROM_TOTAL"] = sections.get("ROM_TOTAL", 0) + _parse_size(parsed.group(2))
        parsed = re.search(r"RAM\s*[:=]\s*([0-9A-Za-z.]+(?:KB|MB|B)?)", line, re.I)
        if parsed:
            sections["RAM_TOTAL"] = sections.get("RAM_TOTAL", 0) + _parse_size(parsed.group(1))


def parse_build_artifacts(path_value: str | None) -> dict[str, Any]:
    base = {
        "available": False,
        "source": path_value or "",
        "text_bytes": 0,
        "rodata_bytes": 0,
        "data_bytes": 0,
        "bss_bytes": 0,
        "rom_bytes": 0,
        "ram_bytes": 0,
        "sections": {},
        "artifacts_scanned": 0,
    }
    if not path_value:
        base["reason"] = "not_provided"
        return base

    path = Path(path_value)
    if not path.exists():
        base["reason"] = "path_not_found"
        return base

    sections: dict[str, int] = {}
    artifacts_scanned = 0

    def maybe_parse_file(file_path: Path) -> None:
        nonlocal artifacts_scanned
        suffix = file_path.suffix.lower()
        if suffix == ".map":
            _parse_map_file(file_path, sections)
            artifacts_scanned += 1
        elif suffix in {".log", ".txt"}:
            _parse_log_file(file_path, sections)
            artifacts_scanned += 1

    if path.is_file():
        maybe_parse_file(path)
    else:
        for item in path.rglob("*"):
            if item.is_file():
                maybe_parse_file(item)

    text_bytes = sections.get(".text", 0)
    rodata_bytes = sections.get(".rodata", 0)
    data_bytes = sections.get(".data", 0)
    bss_bytes = sections.get(".bss", 0)
    rom_total = sections.get("ROM_TOTAL", 0)
    ram_total = sections.get("RAM_TOTAL", 0)
    rom_bytes = rom_total or (text_bytes + rodata_bytes + data_bytes)
    ram_bytes = ram_total or (data_bytes + bss_bytes)

    base.update(
        {
            "available": artifacts_scanned > 0 and (rom_bytes > 0 or ram_bytes > 0),
            "text_bytes": text_bytes,
            "rodata_bytes": rodata_bytes,
            "data_bytes": data_bytes,
            "bss_bytes": bss_bytes,
            "rom_bytes": rom_bytes,
            "ram_bytes": ram_bytes,
            "sections": dict(sorted(sections.items())),
            "artifacts_scanned": artifacts_scanned,
        }
    )
    if not base["available"]:
        base["reason"] = "no_supported_metrics_detected"
    return base
