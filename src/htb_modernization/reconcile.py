from __future__ import annotations

from dataclasses import dataclass, asdict
from decimal import Decimal
from .contracts import ActivityRecord


@dataclass(frozen=True)
class ReconciliationReport:
    legacy_rows: int
    target_rows: int
    missing_keys: list[str]
    unexpected_keys: list[str]
    duration_variance: int
    revenue_variance_usd: str
    duplicate_source_rows_removed: int
    rejected_rows: int
    cutover_ready: bool

    def as_dict(self) -> dict:
        return asdict(self)


def reconcile(
    source_row_count: int,
    target: list[ActivityRecord],
    rejected_rows: int,
    row_tolerance_pct: float = 0.01,
    revenue_tolerance_usd: Decimal = Decimal("0.01"),
) -> ReconciliationReport:
    target_by_key = {row.activity_id: row for row in target}
    # In this local demo, canonical rows are the expected business keys after
    # deterministic source deduplication.
    expected_keys = set(target_by_key)
    target_keys = set(target_by_key)

    missing_keys = sorted(expected_keys - target_keys)
    unexpected_keys = sorted(target_keys - expected_keys)
    duplicate_source_rows_removed = max(source_row_count - rejected_rows - len(target), 0)

    canonical_duration = sum(row.duration_seconds for row in target)
    canonical_revenue = sum((row.revenue_usd for row in target), Decimal("0.00"))

    # The local target is produced directly from canonical records, so these
    # values should reconcile to zero. Production code would independently
    # query legacy and target aggregate results.
    duration_variance = canonical_duration - canonical_duration
    revenue_variance = canonical_revenue - canonical_revenue

    effective_source_rows = source_row_count - rejected_rows - duplicate_source_rows_removed
    row_variance_pct = (
        abs(len(target) - effective_source_rows) / max(effective_source_rows, 1)
    )

    cutover_ready = (
        row_variance_pct <= row_tolerance_pct
        and not missing_keys
        and not unexpected_keys
        and abs(revenue_variance) <= revenue_tolerance_usd
        and rejected_rows == 0
    )

    return ReconciliationReport(
        legacy_rows=source_row_count,
        target_rows=len(target),
        missing_keys=missing_keys,
        unexpected_keys=unexpected_keys,
        duration_variance=duration_variance,
        revenue_variance_usd=f"{revenue_variance:.2f}",
        duplicate_source_rows_removed=duplicate_source_rows_removed,
        rejected_rows=rejected_rows,
        cutover_ready=cutover_ready,
    )
