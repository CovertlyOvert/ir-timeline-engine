# Incident Report: Credential Compromise – Finance User

## Summary
On 12 Jan 2026, suspicious login activity was detected for a finance user.
The account was later found to have been accessed by an unauthorized party.

## Timeline
- 02:13 UTC – Impossible travel alert generated
- 02:41 UTC – SOC analyst reviewed the alert
- 03:05 UTC – User contacted for confirmation
- 03:47 UTC – User access disabled
- 04:12 UTC – OAuth tokens revoked
- 05:30 UTC – Incident closed

## Impact
No confirmed data exfiltration. Mailbox access observed.

## Root Cause
Password reuse on third-party service.
