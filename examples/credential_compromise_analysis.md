# Incident Response Analysis Report

## Canonical Incident Timeline

- 02:13 UTC | DETECT   | Impossible travel alert generated (source=ir_report, confidence=0.7)
- 02:41 UTC | DETECT   | [PROMOTED DETECT] Analyst reviewing alert (source=jira, confidence=0.7)
- 02:41 UTC | TRIAGE   | SOC analyst reviewed the alert (source=ir_report, confidence=0.7)
- 03:05 UTC | TRIAGE   | User contacted for confirmation (source=jira, confidence=0.9)
- 03:47 UTC | CONTAIN  | User access disabled (source=jira, confidence=0.9)
- 04:12 UTC | CONTAIN  | OAuth tokens revoked (source=jira, confidence=0.9)
- 05:30 UTC | CLOSE    | Incident closed (source=jira, confidence=0.9)

## Response Latency Metrics

- Time to Detect (TTD): 0m 0s
- Time to First Action (TTFA): 94m 0s
- Time to Containment (TTC): 94m 0s

## Observations

- 94 minutes elapsed between detection and first meaningful response.
- 94 minutes elapsed between detection and containment.
- Detection time was inferred from first human triage event due to missing explicit detection timestamps.
