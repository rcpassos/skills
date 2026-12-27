---
name: audit-rcp
description: Audit a local codebase or GitHub repo for bugs, security, architecture, performance, reliability, and maintenance costs; or only for slop, cost and speed, or hidden rules. Carries findings and decisions into scoped follow-up checks of fixes. For a PR or diff, use code-review-rcp.
disable-model-invocation: true
---

Initial audits map the repo, review it, and report only verified findings that clear the bar. Follow-ups check earlier findings, fixes, and affected behavior. Leave implementation unchanged unless the user asks for fixes; the only file you write is the audit record. The user's instructions override this workflow.

## The bar

A finding has a concrete cost: a bug, a security or data-loss issue, a reliability or performance failure at realistic load, or a maintainability cost — code that makes future change harder or riskier (duplicated logic that will drift, coupling across layers, deprecated or EOL dependencies, a risky path without tests, a simplification with a concrete payoff). Style, nits, YAGNI, and taste fall below it; below-bar findings go unreported and uncounted.

## Process

### 1. Resolve the target and choose the mode

- **Local path**: confirm it resolves; that directory is the audit root.
- **GitHub reference** (URL, `owner/repo`): `git clone --depth 31 <url>` into a `mktemp -d` directory (31 commits feed the hotspot window; a hidden-rules audit needs the full history, so replace `--depth 31` with `--filter=blob:none`) and record `git rev-parse HEAD`. Never push or touch the remote.
- Ambiguous between local and remote: ask.

Find prior findings and decisions in the current conversation, a user-supplied record, or `.scratch/audit/`, matched by repository and audited scope. **Initial audit** covers the full project. **Focused audit** is an initial audit for one concern, when the user asks for only that: [references/slop.md](references/slop.md) for slop, junk, or bloat; [references/cost-speed.md](references/cost-speed.md) for running costs, slowness, or memory leaks; [references/hidden-rules.md](references/hidden-rules.md) for unwritten rules, invariants, or past fixes without tests. Read the focus file now; it replaces the five passes in step 3 and sets the bar and report order. **Follow-up** applies when the user asks whether earlier findings are fixed or continues that audit: read [references/follow-up.md](references/follow-up.md). An explicit fresh audit runs in full while keeping earlier decisions as context.

Pin the snapshot: the revision plus any uncommitted changes, or a content snapshot for a non-Git directory. Read and verify against it. A local checkout can move while you work: compare `git rev-parse HEAD` before verifying and before reporting, and if it changed, keep reading the pinned revision with `git show <rev>:<path>`. Done when target, snapshot, mode, and covered scope are established.

### 2. Build the map

For an initial audit, skim once; the map drives slicing and goes into every brief. A follow-up refreshes only what its checks need.

- Purpose and conventions: `README.md`, `CONTEXT.md`, `AGENTS.md` / `CLAUDE.md`, `docs/adr/`.
- Runtime and locked dependency versions.
- Layout: entry points, layer boundaries, where auth, input, and secrets are handled.
- Exclusions: generated, vendored, dependency, cache, and build output, unless the user includes them. Lockfiles and deploy config stay in.
- Hotspots: files recurring in `git log -30 --name-only --format=`. Churn prioritises reading; it is not evidence.
- Safety net and blockers: tests, lint/format config, CI; missing deps, credentials, network, or runtimes that block verification.

### 3. Review

Review inline when one reviewer can read the in-scope code thoroughly. Otherwise partition it into slices by subsystem, each a cohesive area one reviewer can read thoroughly, so each file is read by one reviewer, plus a **repo-wide** slice for manifests, lockfiles, CI and deploy config, and cross-cutting auth or middleware, and dispatch one sub-agent per slice in parallel. A follow-up slices only its scoped checks. Slice reviewers can run on a faster model where the harness allows.

Each brief carries the audit root, snapshot, map, its slice and exclusions, and prior decisions, plus this `SKILL.md`'s absolute path with an instruction to read **The bar**, the step 3 passes, and step 4's reachability rules there. In a focused audit, also give the focus file's absolute path. It asks the reviewer to read entry points, trust boundaries, and hotspots first, then surrounding code and callers, and to return `bug` and `recommendation` findings that clear the bar, classified with the validate-finding skill, each with a one-line claim, `file:line`, trigger, expected versus actual, the concrete failure or cost, evidence (reproduction with command and outcome, or a complete trace from a real entry point citing every hop), and confidence; plus coverage gaps, cross-slice leads, and any `possible issue` with the fact that would settle it.

Every reviewer applies all five passes, or the focus file's checks in a focused audit:

- **Correctness**: edge cases reachable from a real entry point, assumptions the system doesn't guarantee, invariants enforced at only some call sites.
- **Security**: untrusted input reaching a sink; missing authn/authz, especially object-level; secrets or PII, reported by location, type, and redacted fingerprint, never the value. A dependency CVE counts only after confirming the locked version and dependency path against an audit tool or current advisory.
- **Architecture**: layer leaks, coupling or cycles, drifting duplicated state, an invented pattern where one exists, compat breaks for callers or stored data.
- **Performance & reliability**, only where realistic volume makes it concrete: N+1, missing indexes, unbounded queries, heavy request-path work, memory growth; external calls without timeouts, unsafe retries, silent failures, overlapping or silently-stopped jobs, prod-only config breaks, non-atomic multi-store writes.
- **Maintenance**: EOL runtimes, deprecated APIs, confirmed-unmaintained deps, dead flags and unreachable code (check time-sensitive claims against current docs); behaviour-preserving simplifications with a concrete payoff. A documented repo convention suppresses the finding.

Done when every slice returns findings or an explicit none, plus coverage gaps.

### 4. Verify

Merge duplicates by root cause and chase cross-slice leads. Every finding is classified with [validate-finding](../validate-finding/SKILL.md) as it is found. Re-check slice reviewers' low-confidence findings, claims spanning slices, and, when reviewers ran on a faster model, **Fix now** candidates against the snapshot.

Where safe, confirm with a targeted test, build, static analysis, or minimal repro; run anything that writes, builds and caches included, in a `mktemp -d` copy; record the command and result, and separate pre-existing failures from the suspected defect. Never run write-mode formatters. A security finding can instead rest on a complete source-to-sink trace when running the exploit is unsafe.

In a focused audit, every candidate also goes to a sub-agent that did not find it, even after an inline review; one sub-agent can take the whole batch. The focus file says what it must try to prove. Without sub-agents, make that attempt yourself in a separate pass and say so in the report. A candidate it leaves unsettled is a verification gap.

Reachability across a whole repo:

- A real entry point is production surface: a route, CLI command, job, event, or public API. A path reached only from tests, fixtures, seeders, or dev scripts is a dev-only trigger.
- Before claiming code is dead, unreachable, or uncalled, search for indirect callers: convention-based routing, container bindings, hooks and event listeners, reflection, build scripts, names held in config or strings, and exports that other projects install.
- Check framework and library behaviour a claim relies on against the locked version.

`bug` and `recommendation` findings that clear the bar survive. Drop false positives and anything tooling already enforces; an unsettled `possible issue` is a verification gap naming the missing fact, not a finding.

### 5. Report

One list, worst first. Tag each **Fix now** (bugs, security and data-loss issues, reliability failures) or **Should fix** (maintainability cost). A bug whose trigger needs a rare state, a specific interleaving, non-default config, or a dev-only path is **Should fix**, with the condition in its claim, unless evidence (an incident, logs, a shipped config) shows it occurs in practice. Each: stable ID (`A1`, `A2`, …), one-line claim, `file:line`, the failure or cost it causes, evidence, fix. Follow-ups report status changes and new findings only, stating whether each earlier finding is resolved, still open, deferred, rejected, or unverified.

In a focused audit, unless the focus file says otherwise, findings are `recommendation` and **Should fix**, in the focus file's order, each with the risk of the fix: high, medium, or low, by what it could break and whether the project's checks would catch it. A real bug found on the way goes in a second list (`B1`, `B2`, …) under the normal bar and tags; don't go looking for bugs the focus file doesn't ask for.

End with counts of open findings per tag and false positives dropped, plus any material coverage or verification limits. An empty list is a fine outcome; state it plainly. Stop after this scoped pass; another broad search needs an explicit fresh audit or concrete evidence for a recorded scope expansion.

### 6. Save the audit record

Update the matching record or create `.scratch/audit/<target>.md` (filesystem-safe repository or scope id), link it in the report, and keep it out of commits. If the user forbids writes, give it inline. Keep it compact and current:

- Repository and scope identity, snapshot (including uncommitted changes), mode and focus, exclusions, contracts, and relevant standards.
- Findings with stable IDs (new IDs only for new root causes): root cause, classification, tag, location, evidence, status (open, resolved, rejected, deferred), and who decided and why for any acceptance or deferral.
- Checks and reproduction attempts run, with outcomes; scope expansions, verification gaps, and the snapshot each resolution was verified against. An unverified claim stays open with the missing evidence named.

Keep enough resolved and rejected evidence that settled claims aren't reopened without cause; omit nits.
