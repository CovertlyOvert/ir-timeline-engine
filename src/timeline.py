from typing import List
from datetime import timedelta

from src.model.events import Event


DUPLICATE_TIME_WINDOW = timedelta(minutes=10)


CATEGORY_PRIORITY = {
    "detect": 1,
    "triage": 2,
    "decision": 3,
    "action": 4,
    "contain": 5,
    "recover": 6,
    "close": 7
}


def are_duplicates(e1: Event, e2: Event) -> bool:
    """
    Determine whether two events represent the same underlying occurrence.
    """
    if e1.category != e2.category:
        return False

    time_diff = abs(e1.timestamp - e2.timestamp)
    if time_diff > DUPLICATE_TIME_WINDOW:
        return False

    # Simple text similarity heuristic
    d1 = e1.description.lower()
    d2 = e2.description.lower()

    shared_tokens = set(d1.split()) & set(d2.split())
    similarity = len(shared_tokens) / max(len(d1.split()), 1)

    return similarity >= 0.5


def choose_preferred_event(e1: Event, e2: Event) -> Event:
    """
    Choose which event to keep when duplicates are found.
    """
    # Containment is sacred
    if e1.category == "contain" or e2.category == "contain":
        if e1.category == "contain" and e2.category != "contain":
            return e1
        if e2.category == "contain" and e1.category != "contain":
            return e2

        # Both containment: earlier + higher confidence
        if e1.timestamp != e2.timestamp:
            return e1 if e1.timestamp < e2.timestamp else e2
        return e1 if e1.confidence >= e2.confidence else e2

    # Decisions are never dropped
    if e1.category == "decision" or e2.category == "decision":
        # Keep both later
        return None  # signal: do not dedupe

    # Higher confidence wins
    if e1.confidence != e2.confidence:
        return e1 if e1.confidence > e2.confidence else e2

    # Earlier timestamp wins
    return e1 if e1.timestamp <= e2.timestamp else e2


def merge_timelines(
    jira_events: List[Event],
    ir_report_events: List[Event]
) -> List[Event]:
    """
    Merge Jira and IR report timelines into a single canonical timeline.
    """
    all_events = jira_events + ir_report_events
    all_events.sort(key=lambda e: e.timestamp)

    merged: List[Event] = []

    for event in all_events:
        duplicate_found = False

        for i, existing in enumerate(merged):
            if are_duplicates(event, existing):
                preferred = choose_preferred_event(event, existing)

                if preferred is None:
                    # decision case → keep both
                    continue

                merged[i] = preferred
                duplicate_found = True
                break

        if not duplicate_found:
            merged.append(event)

    # Final stable sort
    merged.sort(
        key=lambda e: (
            e.timestamp,
            e.confidence * -1,
            CATEGORY_PRIORITY.get(e.category, 99)
        )
    )

    return merged
