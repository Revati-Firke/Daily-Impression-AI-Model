"""
CLI reporter — prints a human-readable impression report to the terminal.
"""

from __future__ import annotations

from lemma_ai.models import Impression
from lemma_ai.analyzer import analyze


def print_report(impressions: list[Impression]) -> None:
    """Render the analysis result as a formatted plain-text report."""
    result = analyze(impressions)

    if not result["totals"]:
        print("\n⚠️  No impressions found.")
        return

    t = result["totals"]

    print("\n" + "=" * 65)
    print("🧠 LEMMA IMPRESSIONS AI — DAILY REPORT")
    print(f"🖥️  Device: {t['device_id']}")
    print("=" * 65)

    for day in result["days"]:
        total = day["total"]
        print(
            f"\n📅 {day['date']}  —  {total:,} impressions  "
            f"(peak {day['peak_hour']})"
        )
        print("-" * 55)

        if day["creatives"]:
            print("  Creatives (crid):")
            for crid, cnt in day["creatives"].items():
                print(f"    🎨 {crid:<45} {cnt:>5}")

        if day["slots"]:
            print("  Slots:")
            for slot, cnt in day["slots"].items():
                print(f"    📌 slot {slot:<42} {cnt:>5}")

        if day["hourly"]:
            print("  Hourly:")
            max_h = max(day["hourly"].values())
            for hour, cnt in day["hourly"].items():
                bar = "█" * int(cnt / max_h * 40)
                print(f"    {hour}  {bar} {cnt}")

    print("\n" + "=" * 65)
    print(f"📈 Total Impressions : {t['impressions']:,}")
    print(f"📆 Days Tracked      : {t['days']}")
    print(f"🎨 Creatives (crid)  : {', '.join(t['creative_list'])}")
    print("=" * 65)
