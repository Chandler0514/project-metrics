from __future__ import annotations

import json
from pathlib import Path
from html import escape
from typing import Any


def write_json_report(data: dict[str, Any], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return output_path


def _render_gate_rows(gates: list[dict[str, Any]]) -> str:
    rows = []
    for gate in gates:
        rows.append(
            "<tr>"
            f"<td>{escape(str(gate['metric']))}</td>"
            f"<td>{escape(str(gate['actual']))}</td>"
            f"<td>{escape(str(gate['comparator']))} {escape(str(gate['threshold']))}</td>"
            f"<td>{'PASS' if gate['passed'] else 'FAIL'}</td>"
            f"<td>{escape(gate.get('description', ''))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _render_hotspots(hotspots: list[dict[str, Any]]) -> str:
    rows = []
    for item in hotspots:
        rows.append(
            "<tr>"
            f"<td>{escape(str(item.get('file', '')))}</td>"
            f"<td>{escape(str(item.get('risk_index', '')))}</td>"
            f"<td>{escape(str(item.get('max_cyclomatic_complexity', '')))}</td>"
            f"<td>{escape(str(item.get('long_functions', '')))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _render_traceability_rows(rows: list[dict[str, Any]]) -> str:
    body = []
    for row in rows:
        body.append(
            "<tr>"
            f"<td>{escape(str(row.get('indicator', '')))}</td>"
            f"<td>{escape(str(row.get('aspice', '')))}</td>"
            f"<td>{escape(str(row.get('misra_category', '')))}</td>"
            f"<td>{escape(str(row.get('value', '')))}</td>"
            f"<td>{escape(str(row.get('status', '')))}</td>"
            f"<td>{escape(str(row.get('description', '')))}</td>"
            "</tr>"
        )
    return "\n".join(body)


def write_html_report(data: dict[str, Any], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    project = data.get("project_info", {})
    quality = data.get("quality_metrics", {})
    resource = data.get("resource_metrics", {})
    risk = data.get("risk_summary", {})
    gates = data.get("gate_result", {}).get("details", [])
    hotspots = quality.get("hotspots", [])
    traceability = data.get("traceability_matrix", [])

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Project Metrics Report</title>
  <style>
    body {{ font-family: "Segoe UI", "Microsoft YaHei", sans-serif; margin: 24px; color: #1f2937; }}
    h1, h2 {{ color: #0f172a; }}
    .card {{ border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px; margin-bottom: 16px; }}
    .kpi {{ display: inline-block; margin-right: 24px; margin-bottom: 8px; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 8px; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 8px; font-size: 13px; text-align: left; vertical-align: top; }}
    th {{ background: #f8fafc; }}
    .risk {{ font-weight: 600; }}
  </style>
</head>
<body>
  <h1>Project Metrics Report</h1>

  <div class="card">
    <h2>Project</h2>
    <div class="kpi"><strong>Name:</strong> {escape(str(project.get("name", "")))}</div>
    <div class="kpi"><strong>Analyzed At:</strong> {escape(str(project.get("analyzed_at", "")))}</div>
    <div class="kpi"><strong>Source:</strong> {escape(str(project.get("src_path", "")))}</div>
  </div>

  <div class="card">
    <h2>Risk Summary</h2>
    <div class="kpi risk"><strong>Score:</strong> {escape(str(risk.get("score", "")))}</div>
    <div class="kpi risk"><strong>Level:</strong> {escape(str(risk.get("level", "")))}</div>
    <div class="kpi"><strong>Failed Gates:</strong> {escape(str(risk.get("failed_gate_count", "")))}</div>
  </div>

  <div class="card">
    <h2>Quality Metrics</h2>
    <div class="kpi"><strong>Files:</strong> {escape(str(quality.get("files_scanned", "")))}</div>
    <div class="kpi"><strong>LOC:</strong> {escape(str(quality.get("loc", "")))}</div>
    <div class="kpi"><strong>Functions:</strong> {escape(str(quality.get("total_functions", "")))}</div>
    <div class="kpi"><strong>Avg Complexity:</strong> {escape(str(quality.get("avg_cyclomatic_complexity", "")))}</div>
    <div class="kpi"><strong>Max Complexity:</strong> {escape(str(quality.get("max_cyclomatic_complexity", "")))}</div>
    <div class="kpi"><strong>Duplication Ratio:</strong> {escape(str(quality.get("duplication_ratio", "")))}</div>
  </div>

  <div class="card">
    <h2>Resource Metrics</h2>
    <div class="kpi"><strong>ROM(bytes):</strong> {escape(str(resource.get("rom_bytes", 0)))}</div>
    <div class="kpi"><strong>RAM(bytes):</strong> {escape(str(resource.get("ram_bytes", 0)))}</div>
    <div class="kpi"><strong>TEXT:</strong> {escape(str(resource.get("text_bytes", 0)))}</div>
    <div class="kpi"><strong>DATA:</strong> {escape(str(resource.get("data_bytes", 0)))}</div>
    <div class="kpi"><strong>BSS:</strong> {escape(str(resource.get("bss_bytes", 0)))}</div>
  </div>

  <div class="card">
    <h2>Gate Result</h2>
    <table>
      <thead>
        <tr><th>Metric</th><th>Actual</th><th>Threshold</th><th>Status</th><th>Description</th></tr>
      </thead>
      <tbody>
        {_render_gate_rows(gates)}
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>Hotspots</h2>
    <table>
      <thead>
        <tr><th>File</th><th>Risk Index</th><th>Max Complexity</th><th>Long Functions</th></tr>
      </thead>
      <tbody>
        {_render_hotspots(hotspots)}
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>ASPICE + MISRA Traceability (Core)</h2>
    <table>
      <thead>
        <tr><th>Indicator</th><th>ASPICE</th><th>MISRA</th><th>Value</th><th>Status</th><th>Description</th></tr>
      </thead>
      <tbody>
        {_render_traceability_rows(traceability)}
      </tbody>
    </table>
  </div>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
    return output_path
