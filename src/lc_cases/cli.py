"""Command line: lc-check demo | check FILE.json."""

from __future__ import annotations

import argparse
import json
from importlib import resources
from pathlib import Path
from typing import Any

from lc_cases import __version__
from lc_cases.check import check, from_dict


def scenarios() -> list[dict[str, Any]]:
    text = resources.files("lc_cases").joinpath("data/scenarios.json").read_text()
    data: list[dict[str, Any]] = json.loads(text)["scenarios"]
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lc-check")
    parser.add_argument("--version", action="version", version=f"lc-check {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="run the bundled MODEL scenarios")
    c = sub.add_parser("check", help="check one credit and presentation (JSON)")
    c.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "check":
        credit, pres = from_dict(json.loads(args.path.read_text()))
        found = check(credit, pres)
        for f in found:
            print(f"{f.rule} (UCP 600 art. {f.article}): {f.message}")
        if not found:
            print("No discrepancy found by these rules.")
        return 1 if found else 0
    print("MODEL data: 15 invented presentations under one invented credit.")
    for s in scenarios():
        found = check(*from_dict(s))
        rules = ", ".join(
            f"{f.rule} " + (f"art. {f.article}" if f.article[0].isdigit() else f.article)
            for f in found
        )
        rules = rules or "clean"
        print(f"{s['id']}  {s['title']:<52} {rules}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
