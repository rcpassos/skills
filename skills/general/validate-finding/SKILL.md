---
name: validate-finding
description: Validate a suspected bug, review or audit finding, analyzer warning, or user report, classifying it as bug, possible issue, false-positive, or recommendation from evidence. Use before reporting, fixing, or filing a claim. Verification rubric for audit-rcp, code-review-rcp, and docs-review-rcp.
---

# Validate Finding

Restate the claim in one sentence, establish the expected behaviour (code, tests, docs, contracts, framework rules), trace the actual path, and hunt for disconfirming evidence — guards, validation, config, callers, tests, framework semantics — before labelling. Split a multi-part claim and classify each part.

## Labels and evidence

Exactly one label per claim:

- `bug` — implementation contradicts expected behaviour with a **reachable** failing path: a trigger that starts at a real entry point (route, CLI, job, event, public API, existing caller) and arrives at the failure. Needs a reproduction, or a complete trace citing every hop at `file:line`, or a violated documented rule. Concurrency claims name both actors, the shared state, and the evidence that they run concurrently.
- `false-positive` — contradicted by a guard, constraint, flag, caller contract, passing test, framework semantics, or intentional product behaviour, or the trigger needs input that types, validation, or every caller already excludes. Cite the neutralising evidence. Low impact alone never makes a claim a false positive.
- `recommendation` — a valid improvement with no broken behaviour (readability, perf without demonstrated harm, hardening against input no caller sends, taste). Say what improves and why it isn't a defect.
- `possible issue` — plausible but unproven: the trace has a gap, or a reproduction failed without explanation. Name the missing fact that would settle it.

## Reproduction

When a harness makes it cheap (existing tests, a REPL, a short script), run the reproduction and record the command and outcome. A failed reproduction is evidence against the claim: keep `bug` only when you can explain why it didn't reproduce (wrong setup, timing, data) and the trace still holds; otherwise downgrade to `possible issue`. Without a harness, the complete trace is the proof.

## Output

```text
Classification: bug | possible issue | false-positive | recommendation
Confidence: high | medium | low
Claim: <one sentence>
Trigger: <entry point → failure, or "none reachable">
Reproduction: <command and outcome, or "not attempted: <reason>">
Evidence: <code/test/doc/runtime facts, file:line>
Impact: <user, data, security, reliability, maintainability, or none proven>
Next action: <fix, test, investigate, ignore>
```
