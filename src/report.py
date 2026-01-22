from typing import List, Dict, Optional
from datetime import timedelta

from src.model.events import Event


def _format_timedelta(td: Optional[timedelta]) -> str:
    if td is None:
        return "N/A"

    total_seconds = int(td.total_seconds())
    minutes = total_seconds // 60
    seconds = total_seconds % 60

    return f"{minutes}m {seconds}s"


def generate_timeline_section(events: List[Event]) -> str:
    lines = []
    lines.append("## Canonical Incident Timeline\n")

    for e in events:
        ts = e.timestamp.strftime("%H:%M UTC")
        line = (
            f"- {ts} | {e.category.upper():8} | "
            f"{e.description} "
            f"(source={e.source}, confidence={e.confidence})"
        )
        lines.append(line)

    lines.append("")  # trailing newline
    return "\n".join(lines)


def generate_metrics_section(metrics: Dict[str, Optional[timedelta]]) -> str:
    lines = []
    lines.append("## Response Latency Metrics\n")

    lines.append(f"- Time to Detect (TTD): {_format_timedelta(metrics.get('TTD'))}")
    lines.append(f"- Time to First Action (TTFA): {_format_timedelta(metrics.get('TTFA'))}")
    lines.append(f"- Time to Containment (TTC): {_format_timedelta(metrics.get('TTC'))}")

    lines.append("")
    return "\n".join(lines)


def generate_observations_section(
    events: List[Event],
    metrics: Dict[str, Optional[timedelta]]
) -> str:
    lines = []
    lines.append("## Observations\n")

    detect = next((e for e in events if e.category == "detect"), None)
    contain = next((e for e in events if e.category == "contain"), None)
    first_response = next(
        (e for e in events if e.category in ["decision", "action", "contain"]),
        None
    )

    if detect and first_response:
        delay = first_response.timestamp - detect.timestamp
        lines.append(
            f"- {delay.total_seconds()//60:.0f} minutes elapsed between detection and "
            f"first meaningful response."
        )

    if detect and contain:
        delay = contain.timestamp - detect.timestamp
        lines.append(
            f"- {delay.total_seconds()//60:.0f} minutes elapsed between detection and containment."
        )

    decision_events = [e for e in events if e.category == "decision"]
    if decision_events:
        lines.append(
            f"- {len(decision_events)} decision event(s) occurred before containment."
        )

    promoted_detects = [e for e in events if "[PROMOTED DETECT]" in e.description]
    if promoted_detects:
        lines.append(
            "- Detection time was inferred from first human triage event "
            "due to missing explicit detection timestamps."
        )

    if not lines or len(lines) == 1:
        lines.append("- No notable response delays detected.")

    lines.append("")
    return "\n".join(lines)


def generate_report(
    events: List[Event],
    metrics: Dict[str, Optional[timedelta]]
) -> str:
    lines = []

    lines.append("# Incident Response Analysis Report\n")

    lines.append(generate_timeline_section(events))
    lines.append(generate_metrics_section(metrics))
    lines.append(generate_observations_section(events, metrics))

    return "\n".join(lines)
