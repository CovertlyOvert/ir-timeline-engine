from datetime import datetime
from pprint import pprint

from src.ingest.jira import ingest_jira_csv
from src.ingest.ir_report import ingest_ir_report_md
from src.timeline import merge_timelines
from src.metrics import compute_all_metrics


jira_events = ingest_jira_csv(
    "examples/credential_compromise_jira.csv"
)

ir_events = ingest_ir_report_md(
    "examples/credential_compromise_ir_report.md",
    incident_date=datetime(2026, 1, 12)
)

merged = merge_timelines(jira_events, ir_events)

metrics = compute_all_metrics(merged)

pprint(metrics)
