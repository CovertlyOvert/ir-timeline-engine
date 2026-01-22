## EVENT MODEL AND CATEGORIES

- This document defines the canonical Event model used by the Incident Response Timeline Engine and explains the semantics of each event category.

- The purpose of this model is to convert messy incident artifacts into a deterministic, analyzable timeline that reflects how incidents actually unfold in real organizations.

- This is not a logging schema.
- This is a state-change model.

## CORE PRINCIPLE

- An Event represents something that changed the state of the incident.

- If an activity did not change the state of the incident, it does not qualify as an Event.

# Examples of things that are NOT Events:

- Awareness without action

- Commentary or discussion

- Repetition of known information

- Status updates that do not affect response

This constraint is intentional. It prevents timelines from becoming narratives instead of evidence.

## CANONICAL EVENT STRUCTURE

Each event emitted by the engine conforms to the following structure:

# Event:

- timestamp (datetime)

- category (EventCategory)

- source (EventSource)

- actor (ActorType)

- description (string)

- confidence (float between 0.0 and 1.0)

# Field semantics:

# timestamp
The moment the state change occurred, not when it was later documented.

# category
The semantic class of the event.

# source
Where the event was derived from:

- jira

- ir_report

- slack (future)

- system

- actor

# Who caused the state change:

- human

- system

- unknown

# description
A concise, factual description of what occurred.

# confidence
A numeric representation of certainty in the event’s accuracy.
This explicitly acknowledges uncertainty instead of hiding it.

## EVENT CATEGORIES

Event categories are deliberately limited.
Each category has clear semantics and measurement implications.

## DETECT

Definition
The moment the organization becomes aware that something may be wrong.

# Examples

- Impossible travel alert generated

- Suspicious login detected

- User reports unusual account activity

- Not included

- Analyst reviewing the alert

- Ticket creation

- Severity assignment

# Why it matters
This marks the start of Time to Detect (TTD).
Anything earlier is invisible to incident response.

## TRIAGE

# Definition
Initial human interaction intended to determine whether the signal is real or benign.

# Examples

- Analyst reviewed authentication alert

- Initial enrichment performed

- Checked historical login behavior

# Not included
- Decisions

- Escalations

- Containment actions

# Why it matters
Triage absorbs significant, unmeasured time.
Most organizations underestimate this phase.

## DECISION

# Definition
A conscious choice that alters the response path.

# Examples

- Decided to contact user for confirmation

- Decided not to disable account yet

- Escalated incident to IAM team

# Not included

- Performing the action itself

- Informal discussion without a choice

# Why it matters
Decisions introduce latency.
Authority and risk tolerance surface here.

## ACTION

# Definition
A response activity that does NOT remove attacker capability.

# Examples

- Password reset initiated

- Manager notified

- Ticket severity updated

- Incident bridge created

# Not included

- Actions that actually stop the attacker

# Why it matters
Action is often mistaken for progress.
Incidents appear busy while exposure persists.

## CONTAIN

# Definition
An action that removes or materially limits attacker access.

# Credential compromise examples

- User account disabled

- Active sessions revoked

- OAuth grants revoked

- API keys rotated

# Hard rule
If attacker access is still possible, the event is NOT containment.

# Why it matters
Time to Containment (TTC) is the most important IR metric.
This category separates protection from theater.

## RECOVER

# Definition
Actions taken to restore normal operations after containment.

# Examples

- User access restored

- New credentials issued

- Temporary controls removed

# Why it matters
Recovery is often confused with containment.
Recovery follows risk reduction; it does not reduce risk.

## CLOSE

# Definition
Formal termination of the incident.

# Examples

- Incident closed

- Case marked resolved

# Not included

- Proof that risk is gone

- Evidence of successful response

# Why it matters
Useful for completeness.
Not used for effectiveness analysis.

## ACTOR SEMANTICS

- human
Analysts, engineers, managers, legal, or users.

- system
Automated detections, IAM systems, SOAR actions.

- unknown
Actor not explicitly identifiable from the source.

This enables later analysis of human vs system-driven latency.

## CONFIDENCE SEMANTICS

Confidence exists to prevent false precision.

# Examples:

- Jira state change: 0.9

- IR report narrative timestamp: 0.7

- System-generated alert: 1.0

Confidence contextualizes conclusions; it does not invalidate events.

## HARD RULES (NON-NEGOTIABLE)

- Every Event must represent a state change

- Every Event must have a timestamp

- Containment must not be diluted

- If uncertain between categories, choose the weaker one

- Human hesitation belongs in decision, not action

## DESIGN RATIONALE

This model intentionally:

- Avoids over-modeling

- Encodes judgment explicitly

- Forces clarity around containment

- Enables quantitative analysis without pretending to be exact

The goal is not perfect reconstruction.
The goal is honest reconstruction.