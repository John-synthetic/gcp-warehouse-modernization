from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class ActivityRecord:
    activity_id: str
    user_id: str
    event_type: str
    event_time: datetime
    duration_seconds: int
    revenue_usd: Decimal

    @classmethod
    def from_legacy(cls, row: dict[str, str]) -> "ActivityRecord":
        activity_id = row["activity_id"].strip()
        user_id = row["user_id"].strip()
        event_type = row["event_type"].strip().lower()

        if not activity_id or not user_id:
            raise ValueError("activity_id and user_id are required")

        try:
            event_time = datetime.fromisoformat(row["event_time"].replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"invalid event_time: {row['event_time']}") from exc

        if event_time.tzinfo is None:
            event_time = event_time.replace(tzinfo=timezone.utc)

        try:
            duration_seconds = int(row["duration_seconds"])
            revenue_usd = Decimal(row["revenue_usd"]).quantize(Decimal("0.01"))
        except (ValueError, InvalidOperation) as exc:
            raise ValueError("duration_seconds and revenue_usd must be numeric") from exc

        if duration_seconds < 0 or revenue_usd < 0:
            raise ValueError("duration_seconds and revenue_usd cannot be negative")

        return cls(
            activity_id=activity_id,
            user_id=user_id,
            event_type=event_type,
            event_time=event_time.astimezone(timezone.utc),
            duration_seconds=duration_seconds,
            revenue_usd=revenue_usd,
        )

    def as_row(self) -> dict[str, str]:
        return {
            "activity_id": self.activity_id,
            "user_id": self.user_id,
            "event_type": self.event_type,
            "event_time": self.event_time.isoformat().replace("+00:00", "Z"),
            "duration_seconds": str(self.duration_seconds),
            "revenue_usd": f"{self.revenue_usd:.2f}",
        }
