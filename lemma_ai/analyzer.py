"""
Analysis pipeline — aggregates impressions and generates insights.
"""

from __future__ import annotations

import logging
from collections import defaultdict

from lemma_ai.models import DayReport, Impression
from lemma_ai.ml_engine import creative_concentration

logger = logging.getLogger(__name__)


# ── Aggregation ───────────────────────────────────────────────

def _build_day_reports(impressions: list[Impression]) -> list[DayReport]:
    """Bucket impressions by date and compute per-day aggregates."""
    buckets: dict[str, list[Impression]] = defaultdict(list)
    for imp in impressions:
        buckets[imp.date].append(imp)

    reports: list[DayReport] = []
    for date in sorted(buckets):
        day_imps = buckets[date]

        dev: dict[str, int] = defaultdict(int)
        cre: dict[str, int] = defaultdict(int)
        slt: dict[str, int] = defaultdict(int)
        hrs: dict[int, int] = defaultdict(int)

        for imp in day_imps:
            dev[imp.device_id] += 1
            if imp.creative_id:
                cre[imp.creative_id] += 1
            if imp.slot:
                slt[imp.slot] += 1
            hrs[imp.hour] += 1

        peak = max(hrs, key=hrs.get)

        reports.append(
            DayReport(
                date=date,
                total=len(day_imps),
                by_device=dict(sorted(dev.items(), key=lambda x: -x[1])),
                by_creative=dict(sorted(cre.items(), key=lambda x: -x[1])),
                by_slot=dict(sorted(slt.items(), key=lambda x: -x[1])),
                hourly={f"{h:02d}:00": hrs[h] for h in sorted(hrs)},
                peak_hour=f"{peak:02d}:00",
            )
        )
    return reports


# ── Insight Generator ─────────────────────────────────────────

def _generate_insights(
    device_id: str,
    total: int,
    day_reports: list[DayReport],
    impressions: list[Impression],
) -> list[str]:
    """Produce human-readable insights from raw stats."""
    insights: list[str] = [
        f"This log belongs to device <b>{device_id}</b>.",
        f"Total <b>{total:,}</b> impressions tracked across <b>{len(day_reports)}</b> day(s).",
    ]

    if len(day_reports) > 1:
        avg = total / len(day_reports)
        insights.append(f"Daily average: <b>{avg:,.0f}</b> impressions/day.")

    # Creative performance
    creatives = sorted({imp.creative_id for imp in impressions if imp.creative_id})
    if creatives:
        cre_counts: dict[str, int] = defaultdict(int)
        for imp in impressions:
            if imp.creative_id:
                cre_counts[imp.creative_id] += 1
        top = max(cre_counts, key=cre_counts.get)
        insights.append(f"<b>{len(creatives)}</b> unique creative(s) were served.")
        insights.append(
            f"Top creative: <b>crid {top}</b> with <b>{cre_counts[top]:,}</b> impressions."
        )

    # Hourly pattern
    hr_counts: dict[int, int] = defaultdict(int)
    for imp in impressions:
        hr_counts[imp.hour] += 1
    if hr_counts:
        peak_h = max(hr_counts, key=hr_counts.get)
        low_h = min(hr_counts, key=hr_counts.get)
        insights.append(
            f"📈 Peak hour: <b>{peak_h:02d}:00</b> ({hr_counts[peak_h]:,} imp). "
            f"Quietest: <b>{low_h:02d}:00</b> ({hr_counts[low_h]:,} imp)."
        )

    # Slot balance
    slot_counts: dict[str, int] = defaultdict(int)
    for imp in impressions:
        if imp.slot:
            slot_counts[imp.slot] += 1
    if len(slot_counts) > 1:
        parts = ", ".join(
            f"slot {s}: {c:,}"
            for s, c in sorted(slot_counts.items(), key=lambda x: -x[1])
        )
        insights.append(f"Slot distribution — {parts}.")

    # HHI creative concentration
    dominance = creative_concentration(impressions)
    if dominance:
        insights.append(
            f"🎯 Creative concentration: <b>{dominance['concentration']}</b> "
            f"(HHI={dominance['hhi']:.3f})"
        )

    return insights


# ── Public API ────────────────────────────────────────────────

def analyze(impressions: list[Impression]) -> dict:
    """
    Full analysis pipeline: aggregation → insights → HHI.

    Returns a JSON-serialisable dict consumed by both the web UI and CLI.
    """
    if not impressions:
        return {
            "summary": "No impression events found in the uploaded log.",
            "device_id": None,
            "days": [],
            "insights": [
                "The file may not contain Lemma 'Tracking impression' lines, "
                "or its format differs from the expected Lemma SDK output."
            ],
            "hhi": None,
            "totals": {},
        }

    device_id = impressions[0].device_id
    day_reports = _build_day_reports(impressions)
    total = len(impressions)
    creatives = sorted(
        {imp.creative_id for imp in impressions if imp.creative_id}
    )

    insights = _generate_insights(device_id, total, day_reports, impressions)
    hhi = creative_concentration(impressions)

    return {
        "summary": f"Impression report for device <b>{device_id}</b>.",
        "device_id": device_id,
        "days": [d.to_dict() for d in day_reports],
        "insights": insights,
        "hhi": hhi,
        "totals": {
            "impressions": total,
            "days": len(day_reports),
            "device_id": device_id,
            "creatives": len(creatives),
            "creative_list": creatives,
        },
    }
