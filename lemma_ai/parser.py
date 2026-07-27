"""
Log file parser for Lemma SDK ad logs.

Extracts 'Tracking impression' events and returns a list of Impression objects.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

from lemma_ai.models import Impression

logger = logging.getLogger(__name__)

# Regex to match lines like:
#   Fri Apr 24 09:03:23 UTC 2026: Info: : Tracking impression - https://…
IMPRESSION_RE = re.compile(
    r"^(\w{3}\s+\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+\w+\s+\d{4})"
    r".*Tracking impression\s*-\s*(https?://\S+)",
    re.IGNORECASE,
)


def _parse_timestamp(raw: str) -> Optional[datetime]:
    """Parse a Lemma-style timestamp, tolerating unknown timezone tokens."""
    try:
        return datetime.strptime(raw, "%a %b %d %H:%M:%S %Z %Y")
    except ValueError:
        pass
    parts = raw.split()
    if len(parts) >= 6:
        no_tz = " ".join(parts[:3] + [parts[3]] + parts[5:])
        try:
            return datetime.strptime(no_tz, "%a %b %d %H:%M:%S %Y")
        except ValueError:
            pass
    return None


def _extract_param(params: dict, key: str, default: str = "") -> str:
    """Safely extract a single query-string parameter."""
    return params.get(key, [default])[0]


def parse_log(file_path: str | Path) -> list[Impression]:
    """
    Read a Lemma SDK log file and return every *Tracking impression* event.

    The ``sid`` query-parameter is used as the unique device identifier.
    """
    path = Path(file_path)
    if not path.is_file():
        logger.error("File not found: %s", path)
        return []

    logger.info("Parsing %s (%.1f MB) …", path.name, path.stat().st_size / 1e6)

    impressions: list[Impression] = []

    with path.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            match = IMPRESSION_RE.match(line.strip())
            if match is None:
                continue

            dt = _parse_timestamp(match.group(1))
            if dt is None:
                continue

            params = parse_qs(urlparse(match.group(2)).query)

            impressions.append(
                Impression(
                    date=dt.strftime("%Y-%m-%d"),
                    time=dt.strftime("%H:%M:%S"),
                    hour=dt.hour,
                    device_id=_extract_param(params, "sid", "unknown"),
                    creative_id=_extract_param(params, "crid"),
                    ad_id=_extract_param(params, "aid"),
                    ad_group_id=_extract_param(params, "agid"),
                    slot=_extract_param(params, "slot"),
                    duration=_extract_param(params, "dur"),
                    publisher_id=_extract_param(params, "pid"),
                )
            )

    logger.info("Parsed %d impression events.", len(impressions))
    return impressions
