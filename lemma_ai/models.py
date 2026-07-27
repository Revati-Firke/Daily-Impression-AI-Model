"""
Data models for the Lemma Impressions AI application.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Impression:
    """A single parsed ad-impression event from a Lemma SDK log line."""

    date: str           # YYYY-MM-DD
    time: str           # HH:MM:SS
    hour: int           # 0-23
    device_id: str      # sid — unique per physical device
    creative_id: str    # crid
    ad_id: str          # aid
    ad_group_id: str    # agid
    slot: str           # ad slot number
    duration: str       # ad duration in seconds
    publisher_id: str   # pid


@dataclass
class DayReport:
    """Aggregated impression statistics for a single calendar day."""

    date: str
    total: int = 0
    by_device: dict = field(default_factory=dict)
    by_creative: dict = field(default_factory=dict)
    by_slot: dict = field(default_factory=dict)
    hourly: dict = field(default_factory=dict)
    peak_hour: str = ""

    def to_dict(self) -> dict:
        """Serialise to a plain dict for JSON responses."""
        return {
            "date": self.date,
            "total": self.total,
            "devices": self.by_device,
            "creatives": self.by_creative,
            "slots": self.by_slot,
            "hourly": self.hourly,
            "peak_hour": self.peak_hour,
        }
