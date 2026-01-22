import csv
from datetime import datetime
from typing import List

from src.model.events import Event


# --- Helpers -------------------------------------------------

def parse_timestamp(ts: str) -> datetime:
    """
    Parse ISO-8601 timestamps from Jira exports.
    Example: 2026-01-12T03:47Z
    """
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def classify_category(comment: str, status: str) -> str:
    """
    Heuristic classification of Jira events into Event categories.

    This is intentionally conservative.
    """
    text = (comment or "").lower()

    # Containment signals (highest priority)
    if any(keyword in text for keyword in [
        "access disabled",
        "account disabled",
        "session revoked",
        "sessions revoked",
        "oauth revoked",
        "oauth token revoked",
        "oauth tokens revoked",
        "api key rotated",
        "credentials revoked"
    ]):
        return "contain"

    # Detection signals
    if any(keyword in text for keyword in [
        "alert generated",
        "suspicious login",
        "impossible travel",
        "unusual activity detected"
    ]):
        return "detect"

    # Decision signals
    if any(keyword in text for keyword in [
        "decided",
        "decision",
        "approved",
        "waiting for confirmation",
        "contacted user"
    ]):
        return "decision"

    # Action signals (non-containment)
    if any(keyword in text for keyword in [
        "password reset",
        "notified",
        "ticket updated",
        "severity changed",
        "assigned to"
    ]):
        return "action"

    # Closure
    if status.lower() in ["done", "closed", "resolved"]:
        return "close"

    # Default fallback
    return "triage"


def infer_actor(author: str) -> str:
    """
    Infer actor type from author field.
    """
    if not author:
        return "unknown"

    system_indicators = ["automation", "system", "bot"]
    if any(x in author.lower() for x in system_indicators):
        return "system"

    return "human"


# --- Post-Processing ----------------------------------------

def ensure_detect_event(events: List[Event]) -> List[Event]:
    """
    If no explicit detect event exists, promote the first triage
    event to detect to represent effective detection time.
    """
    has_detect = any(e.category == "detect" for e in events)
    if has_detect or not events:
        return events

    first_event = events[0]

    if first_event.category == "triage":
        promoted = Event(
            timestamp=first_event.timestamp,
            category="detect",
            source=first_event.source,
            actor=first_event.actor,
            description=f"[PROMOTED DETECT] {first_event.description}",
            confidence=0.7
        )
        return [promoted] + events[1:]

    return events


# --- Main Ingest Function -----------------------------------

def ingest_jira_csv(path: str) -> List[Event]:
    """
    Read a Jira CSV export and emit Event objects.
    """
    events: List[Event] = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                timestamp = parse_timestamp(row["updated"])
            except Exception:
                # Skip rows without valid timestamps
                continue

            comment = row.get("comment", "")
            status = row.get("status", "")
            author = row.get("author", "")

            category = classify_category(comment, status)
            actor = infer_actor(author)

            event = Event(
                timestamp=timestamp,
                category=category,
                source="jira",
                actor=actor,
                description=comment or f"Jira status changed to {status}",
                confidence=0.9
            )

            events.append(event)

    # Sort chronologically
    events.sort(key=lambda e: e.timestamp)

    # Ensure detect exists
    events = ensure_detect_event(events)

    return events


# --- Local Execution Hook -----------------------------------

if __name__ == "__main__":
    from pprint import pprint

    events = ingest_jira_csv(
        "examples/credential_compromise_jira.csv"
    )

    pprint(events)
