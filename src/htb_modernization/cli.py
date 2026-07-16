from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .migration import load_legacy, write_canonical
from .reconcile import reconcile


def count_source_rows(path: Path) -> int:
    with path.open(newline="", encoding="utf-8") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local warehouse migration demo")
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    records, rejected = load_legacy(args.legacy)
    write_canonical(args.target, records)

    report = reconcile(
        source_row_count=count_source_rows(args.legacy),
        target=records,
        rejected_rows=len(rejected),
    )

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(
            {
                **report.as_dict(),
                "rejections": rejected,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(json.dumps(report.as_dict(), indent=2))


if __name__ == "__main__":
    main()
