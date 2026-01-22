import re
from datetime import datetime, timezone
from typing import List

from src.model.events import Event


# --- Helpers -------------------------------------------------

TIMELINE_LINE_REGEX = re.compile(
    r"-\s*(\d{2}:\d{2})\s*UTC\s*–\s*(.+)"
)


def parse_time_hhmm_utc(hhmm: str, incident_date: datetime) -> datetime:
    """
    Combine HH:MM UTC with the incident date.
    """
    hour, minute = map(int, hhmm.split(":"))
    return datetime(
        year=incident_date.year,
        month=incident_date.month,
        day=incident_date.day,
        hour=hour,
        minute=minute,
        tzinfo=timezone.utc
    )


def classify_category_from_text(text: str) -> str:
    """
    Conservative classification of IR report lines into Event categories.
    """
    t = text.lower()

    # Containment signals (highest priority)
    if any(k in t for k in [
        "access disabled",
        "account disabled",
        "sessions revoked",
        "oauth revoked",
        "oauth tokens revoked",
        "api key rotated",
        "credentials revoked"
    ]):
        return "contain"

    # Detection signals
    if any(k in t for k in [
        "alert generated",
        "suspicious login",
        "impossible travel",
        "unusual activity detected"
    ]):
        return "detect"

    # Decision signals
    if any(k in t for k in [
        "decided",
        "decision",
        "approved",
        "contacted user",
        "waiting for confirmation"
    ]):
        return "decision"

    # Closure
    if any(k in t for k in [
        "incident closed",
        "case closed",
        "incident resolved"
    ]):
        return "close"

    # Default fallback
    return "triage"


# --- Main Ingest Function -----------------------------------

def ingest_ir_report_md(path: str, incident_date: datetime) -> List[Event]:
    """
    Read a Markdown IR report and emit Event objects
    from the Timeline section.
    """
    events: List[Event] = []

    with open(path, encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()

        match = TIMELINE_LINE_REGEX.match(line)
        if not match:
            continue

        hhmm, description = match.groups()

        timestamp = parse_time_hhmm_utc(hhmm, incident_date)
        category = classify_category_from_text(description)

        event = Event(
            timestamp=timestamp,
            category=category,
            source="ir_report",
            actor="human",
            description=description.strip(),
            confidence=0.7
        )

        events.append(event)

    events.sort(key=lambda e: e.timestamp)
    return events


# --- Local Execution Hook -----------------------------------

if __name__ == "__main__":
    from pprint import pprint

    events = ingest_ir_report_md(
        "examples/credential_compromise_ir_report.md",
        incident_date=datetime(2026, 1, 12)
    )

    pprint(events)
