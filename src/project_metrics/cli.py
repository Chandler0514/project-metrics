from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys

from project_metrics.config import load_config
from project_metrics.diffing import build_diff
from project_metrics.report import write_html_report, write_json_report
from project_metrics.runner import run_analysis


def _existing_path(value: str) -> Path:
    path = Path(value)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"Path not found: {value}")
    return path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="metrics-tool",
        description="Offline code engineering metrics tool for embedded C/C++ projects.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze source and artifacts.")
    analyze_parser.add_argument("--src", required=True, type=_existing_path)
    analyze_parser.add_argument("--git", choices=["on", "off"], default="on")
    analyze_parser.add_argument("--build-artifacts", default=None)
    analyze_parser.add_argument("--config", default=None)
    analyze_parser.add_argument("--project-name", default=None)
    analyze_parser.add_argument("--output", default="analysis.json")

    report_parser = subparsers.add_parser("report", help="Render HTML/JSON report.")
    report_parser.add_argument("--input", required=True, type=_existing_path)
    report_parser.add_argument("--format", choices=["html", "json"], default="html")
    report_parser.add_argument("--out", required=True)

    diff_parser = subparsers.add_parser("diff", help="Compare two analysis snapshots.")
    diff_parser.add_argument("--base", required=True, type=_existing_path)
    diff_parser.add_argument("--target", required=True, type=_existing_path)
    diff_parser.add_argument("--out", default="diff.json")

    return parser


def _cmd_analyze(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    analysis = run_analysis(
        src=args.src,
        build_artifacts_path=args.build_artifacts,
        git_enabled=(args.git == "on"),
        config=config,
        project_name=args.project_name,
    )
    output_path = Path(args.output)
    write_json_report(analysis, output_path)
    print(f"[analyze] analysis result written to: {output_path.resolve()}")
    print(
        "[analyze] risk="
        f"{analysis['risk_summary']['score']} "
        f"({analysis['risk_summary']['level']})"
    )
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    data = json.loads(input_path.read_text(encoding="utf-8"))
    out_path = Path(args.out)

    if args.format == "json":
        if out_path.is_dir() or args.out.endswith(("/", "\\")):
            out_path.mkdir(parents=True, exist_ok=True)
            out_file = out_path / "report.json"
        else:
            out_file = out_path
            out_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(input_path, out_file)
        print(f"[report] json report written to: {out_file.resolve()}")
        return 0

    if out_path.is_dir() or args.out.endswith(("/", "\\")) or out_path.suffix == "":
        out_path.mkdir(parents=True, exist_ok=True)
        out_file = out_path / "report.html"
    else:
        out_file = out_path
    write_html_report(data, out_file)
    print(f"[report] html report written to: {out_file.resolve()}")
    return 0


def _cmd_diff(args: argparse.Namespace) -> int:
    base_data = json.loads(Path(args.base).read_text(encoding="utf-8"))
    target_data = json.loads(Path(args.target).read_text(encoding="utf-8"))
    result = build_diff(base_data, target_data)
    out_path = Path(args.out)
    write_json_report(result, out_path)
    summary = result["summary"]
    print(
        "[diff] compared="
        f"{summary['total_compared']} improved={summary['improved']} "
        f"worsened={summary['worsened']} unchanged={summary['unchanged']}"
    )
    print(f"[diff] diff report written to: {out_path.resolve()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "analyze":
        return _cmd_analyze(args)
    if args.command == "report":
        return _cmd_report(args)
    if args.command == "diff":
        return _cmd_diff(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
