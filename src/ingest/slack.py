import re
from datetime import datetime, timezone
from typing import List

from src.model.events import Event


SLACK_LINE_REGEX = re.compile(
    r"(\d{2}:\d{2})\s*UTC\s*\|\s*@?([\w\-]+)\s*\|\s*(.+)"
)


def parse_time_hhmm_utc(hhmm: str, incident_date: datetime) -> datetime:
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
        "alert",
        "impossible travel",
        "suspicious login",
        "unusual activity detected"
    ]):
        return "detect"

    # Decision signals
    if any(k in t for k in [
        "do we have approval",
        "should we",
        "waiting for",
        "need confirmation",
        "reached out to user",
        "approved",
        "go ahead"
    ]):
        return "decision"

    # Action signals (non-containment)
    if any(k in t for k in [
        "reviewing",
        "investigating",
        "notified",
        "email sent",
        "severity changed"
    ]):
        return "action"

    # Closure
    if any(k in t for k in [
        "closing incident",
        "incident closed",
        "case closed"
    ]):
        return "close"

    return "triage"


def infer_actor_from_username(username: str) -> str:
    if not username:
        return "unknown"

    if any(x in username.lower() for x in ["bot", "siem"]):
        return "system"

    return "human"


def ingest_slack_txt(path: str, incident_date: datetime) -> List[Event]:
    events: List[Event] = []

    with open(path, encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        match = SLACK_LINE_REGEX.match(line)
        if not match:
            continue

        hhmm, username, message = match.groups()

        timestamp = parse_time_hhmm_utc(hhmm, incident_date)
        category = classify_category_from_text(message)
        actor = infer_actor_from_username(username)

        event = Event(
            timestamp=timestamp,
            category=category,
            source="slack",
            actor=actor,
            description=message.strip(),
            confidence=0.6
        )

        events.append(event)

    events.sort(key=lambda e: e.timestamp)
    return events


if __name__ == "__main__":
    from pprint import pprint

    events = ingest_slack_txt(
        "examples/credential_compromise_slack.txt",
        incident_date=datetime(2026, 1, 12)
    )

    pprint(events)
