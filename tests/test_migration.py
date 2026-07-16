from decimal import Decimal
from pathlib import Path

from htb_modernization.migration import load_legacy
from htb_modernization.reconcile import reconcile


SAMPLE = Path(__file__).parents[1] / "sample_data" / "legacy_activity.csv"


def test_duplicate_source_record_is_deduplicated():
    records, rejected = load_legacy(SAMPLE)
    assert len(records) == 4
    assert rejected == []
    assert {r.activity_id for r in records} == {"a-100", "a-101", "a-102", "a-103"}


def test_reconciliation_reports_duplicate_and_allows_clean_cutover():
    records, rejected = load_legacy(SAMPLE)
    report = reconcile(source_row_count=5, target=records, rejected_rows=len(rejected))

    assert report.duplicate_source_rows_removed == 1
    assert report.revenue_variance_usd == "0.00"
    assert report.cutover_ready is True


def test_reconciliation_blocks_cutover_when_rows_are_rejected():
    records, _ = load_legacy(SAMPLE)
    report = reconcile(source_row_count=6, target=records, rejected_rows=1)

    assert report.cutover_ready is False
    assert report.rejected_rows == 1
