from __future__ import annotations

import argparse

from . import __version__
from .knowledge_base import analyze_system_for_gaming
from .probes import get_demo_profile, scan_local_hardware
from .reporter import render_json_report, render_terminal_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ghostrig",
        description="Deep PC hardware telemetry scanner, gaming bottleneck detector, and upgrade advisor.",
    )
    parser.add_argument(
        "--target-res",
        choices=["1080p", "1440p", "4k", "competitive"],
        default="1440p",
        help="Target gaming resolution/profile (default: 1440p)",
    )
    parser.add_argument(
        "--budget",
        choices=["value", "no-limit"],
        default="value",
        help="Upgrade recommendation strategy: best FPS-per-euro ('value') or max performance ('no-limit')",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output hardware inventory and upgrade recommendations as structured JSON",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run using a realistic sample gaming PC profile instead of scanning host hardware",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    profile = get_demo_profile() if args.demo else scan_local_hardware()
    report = analyze_system_for_gaming(
        profile=profile,
        target_res=args.target_res,
        budget_mode=args.budget,
    )

    if args.json:
        render_json_report(report)
    else:
        render_terminal_report(report)


if __name__ == "__main__":
    main()
