from __future__ import annotations

import csv
from pathlib import Path
from .contracts import ActivityRecord


def load_legacy(path: Path) -> tuple[list[ActivityRecord], list[dict[str, str]]]:
    accepted: dict[str, ActivityRecord] = {}
    rejected: list[dict[str, str]] = []

    with path.open(newline="", encoding="utf-8") as handle:
        for line_number, row in enumerate(csv.DictReader(handle), start=2):
            try:
                record = ActivityRecord.from_legacy(row)
            except (KeyError, ValueError) as exc:
                rejected.append(
                    {
                        "line_number": str(line_number),
                        "reason": str(exc),
                        "raw": repr(row),
                    }
                )
                continue

            # Deterministic last-write-wins behavior for this demo.
            # In production, source version or ingestion sequence would be explicit.
            accepted[record.activity_id] = record

    return sorted(accepted.values(), key=lambda x: x.activity_id), rejected


def write_canonical(path: Path, records: list[ActivityRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "activity_id",
        "user_id",
        "event_type",
        "event_time",
        "duration_seconds",
        "revenue_usd",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(record.as_row() for record in records)
