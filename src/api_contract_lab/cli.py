"""Command line interface for API Contract Lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .contract import ContractError, load_contract
from .reporter import render_json, render_markdown, write_report
from .runner import run_contract
from .sample_server import serve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="api-contract-lab",
        description="Local-first HTTP API contract testing CLI.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor = subparsers.add_parser("doctor", help="Check local runtime and feature support.")
    doctor.add_argument("--json", action="store_true", help="Print machine-readable diagnostics.")

    run = subparsers.add_parser("run", help="Run a JSON contract.")
    run.add_argument("contract", help="Path to contract JSON file.")
    run.add_argument("--format", choices=["json", "markdown"], default="markdown", help="Report format.")
    run.add_argument("--output", "-o", help="Write report to file instead of stdout.")
    run.add_argument("--fail-fast", action="store_true", help="Stop after the first failed case.")
    run.add_argument("--json", action="store_true", help="Shortcut for --format json.")

    sample = subparsers.add_parser("sample-server", help="Run the sample local HTTP server.")
    sample.add_argument("--host", default="127.0.0.1")
    sample.add_argument("--port", type=int, default=18080)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        return _doctor(args.json)
    if args.command == "run":
        return _run(args)
    if args.command == "sample-server":
        serve(args.host, args.port)
        return 0
    parser.error("unknown command")
    return 2


def _doctor(as_json: bool) -> int:
    payload = {
        "ok": True,
        "version": __version__,
        "python": sys.version.split()[0],
        "contract_formats": ["json"],
        "yaml_support": False,
        "network_required": "only when running contracts against HTTP endpoints",
        "auth_required": False,
    }
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"API Contract Lab {__version__}")
        print(f"Python: {payload['python']}")
        print("Contract formats: JSON")
        print("YAML support: not bundled; planned extension point")
        print("Auth: not required by the tool")
    return 0


def _run(args: argparse.Namespace) -> int:
    report_format = "json" if args.json else args.format
    try:
        contract = load_contract(args.contract)
        result = run_contract(contract, fail_fast=args.fail_fast)
    except ContractError as exc:
        return _error(f"Contract error: {exc}", as_json=args.json)

    if args.output:
        path = write_report(result, report_format, Path(args.output))
        print(f"Report written: {path}")
    else:
        if report_format == "json":
            print(render_json(result))
        else:
            print(render_markdown(result), end="")
    return 0 if result.ok else 1


def _error(message: str, as_json: bool) -> int:
    if as_json:
        print(json.dumps({"ok": False, "error": message}, ensure_ascii=False), file=sys.stderr)
    else:
        print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
