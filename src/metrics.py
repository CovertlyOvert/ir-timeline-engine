from datetime import timedelta
from typing import List, Optional, Dict

from src.model.events import Event


def _first_event_by_category(
    events: List[Event],
    categories: List[str]
) -> Optional[Event]:
    for e in events:
        if e.category in categories:
            return e
    return None


def compute_ttd(events: List[Event]) -> Optional[timedelta]:
    """
    Time to Detect (TTD)

    Defined as:
    first detect event timestamp
    minus
    first event timestamp in the timeline.
    """
    if not events:
        return None

    first_event = events[0]
    detect_event = _first_event_by_category(events, ["detect"])

    if not detect_event:
        return None

    return detect_event.timestamp - first_event.timestamp


def compute_ttfa(events: List[Event]) -> Optional[timedelta]:
    """
    Time to First Action (TTFA)

    Defined as:
    first meaningful response event
    minus
    first detect event timestamp.

    Meaningful response = decision, action, or contain.
    """
    detect_event = _first_event_by_category(events, ["detect"])
    if not detect_event:
        return None

    first_response = _first_event_by_category(
        events,
        ["decision", "action", "contain"]
    )

    if not first_response:
        return None

    return first_response.timestamp - detect_event.timestamp


def compute_ttc(events: List[Event]) -> Optional[timedelta]:
    """
    Time to Containment (TTC)

    Defined as:
    first contain event timestamp
    minus
    first detect event timestamp.
    """
    detect_event = _first_event_by_category(events, ["detect"])
    if not detect_event:
        return None

    contain_event = _first_event_by_category(events, ["contain"])
    if not contain_event:
        return None

    return contain_event.timestamp - detect_event.timestamp


def compute_all_metrics(events: List[Event]) -> Dict[str, Optional[timedelta]]:
    """
    Compute all canonical IR latency metrics.
    """
    return {
        "TTD": compute_ttd(events),
        "TTFA": compute_ttfa(events),
        "TTC": compute_ttc(events),
    }
