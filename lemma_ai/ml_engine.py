"""
Analytics engine for the Lemma Impressions AI application.

Provides:
    - HHI Index — creative concentration measurement (lightweight math)
"""

from __future__ import annotations

from collections import defaultdict

from lemma_ai.models import Impression


def creative_concentration(impressions: list[Impression]) -> dict | None:
    """
    Compute the Herfindahl-Hirschman Index (HHI) for creative share.

    * HHI > 0.25 → High concentration (one creative dominates)
    * HHI 0.15–0.25 → Moderate
    * HHI < 0.15 → Low (evenly distributed)
    """
    counts: dict[str, int] = defaultdict(int)
    for imp in impressions:
        if imp.creative_id:
            counts[imp.creative_id] += 1
    if not counts:
        return None

    total = sum(counts.values())
    shares = {crid: cnt / total for crid, cnt in counts.items()}
    hhi = sum(s ** 2 for s in shares.values())

    if hhi > 0.25:
        concentration = "High"
    elif hhi > 0.15:
        concentration = "Moderate"
    else:
        concentration = "Low"

    return {
        "shares": {
            k: round(v * 100, 1)
            for k, v in sorted(shares.items(), key=lambda x: -x[1])
        },
        "hhi": round(hhi, 4),
        "concentration": concentration,
    }
