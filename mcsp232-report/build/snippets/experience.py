"""resumes/experience.py - total professional experience from date ranges (Sec. 3.5.1)."""
from __future__ import annotations

import re
from datetime import date

MAX_YEARS = 50.0
_MONTH_NAMES = ["january", "february", "march", "april", "may", "june", "july", "august",
                "september", "october", "november", "december"]
_MONTHS = {name: i for i, name in enumerate(_MONTH_NAMES, start=1)}
_MONTHS.update({name[:3]: i for i, name in enumerate(_MONTH_NAMES, start=1)})
_MONTHS["sept"] = 9
_DATE = r"(?:[A-Za-z]{3,9}\.?\s+)?(?:19|20)\d{2}|\d{1,2}/(?:19|20)\d{2}"
_RANGE = re.compile(
    rf"(?P<start>{_DATE})\s*(?:-|\u2013|\u2014|to)\s*"
    rf"(?P<end>{_DATE}|present|current|till date|now)",
    re.IGNORECASE,
)


def _month_index(token: str, is_end: bool, today: date) -> int | None:
    """Return months since year 0 for a date token, or None if unreadable."""
    token = token.strip().lower().rstrip(".")
    if token in {"present", "current", "till date", "now"}:
        return today.year * 12 + today.month
    if "/" in token:
        month, year = token.split("/")
        return int(year) * 12 + int(month)
    parts = token.split()
    year = int(parts[-1])
    if len(parts) == 2 and parts[0] in _MONTHS:      # whole word only: "Marketing 2018" is not March
        return year * 12 + _MONTHS[parts[0]]
    return year * 12 + (12 if is_end else 1)       # year only: whole calendar year


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent month intervals (input need not be sorted)."""
    merged: list[tuple[int, int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def compute_experience(text: str, today: date) -> float:
    """Years of experience (one decimal) as the union of all date ranges in text."""
    intervals = []
    for m in _RANGE.finditer(text):
        start = _month_index(m.group("start"), False, today)
        end = _month_index(m.group("end"), True, today)
        if start is not None and end is not None and end >= start:
            intervals.append((start, end))
    months = sum(e - s + 1 for s, e in merge_intervals(intervals))
    return round(min(months / 12.0, MAX_YEARS), 1)
