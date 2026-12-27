# skills

Agent skills for Claude Code, Codex, and other [skills](https://skills.sh)-compatible agents. The `-rcp` skills are user-invoked — run them by name (e.g. `/audit-rcp`); the agent won't trigger them on its own.

## From idea to PR

Start wherever you are; each skill leads to the next.

```mermaid
flowchart TD
    idea([💡 Idea]) --> grill["/grill-rcp"]
    issue([📋 Existing issue]) --> check["/issue-check-rcp"]
    bug([🐛 Bug]) --> diagnose["/diagnose-rcp"]

    grill -->|several PRs| plan["/plan-issues-rcp"]
    plan --> orchestrator["/issue-orchestrator-rcp"]
    grill -->|one PR| implement["/implement-rcp"]
    orchestrator -->|each issue| implement
    check --> implement
    diagnose --> implement

    implement --> pr([✅ Reviewed PR])
```

## On their own

| You have | Run | You get |
| --- | --- | --- |
| 📄 A PRD | `/software-factory-mvp-rcp` | A working MVP |
| 📦 A codebase | `/audit-rcp` | Verified findings |
| 🔀 A PR or branch | `/code-review-rcp` | A verified review |
| 🔍 Docs to check | `/docs-review-rcp` | A review report |
| ✍️ Docs to write | `/technical-docs-rcp` | Clear technical docs |
| ⏸️ Unfinished work | `/handoff-rcp` | A handoff for a fresh session |
| 🔁 Past sessions | `/retro-rcp` | Proposed improvements |
| 🧩 Skills | `/skill-audit-rcp` | Verified findings and proposed fixes |

## What uses what

Arrows show what loads automatically. Blue: you run it. Grey: a helper.

```mermaid
flowchart LR
    orchestrator[issue-orchestrator-rcp] --> implement[implement-rcp]
    orchestrator --> review[code-review-rcp]
    implement --> diagnose[diagnose-rcp]
    implement --> review
    implement --> openpr[open-pr]
    implement --> validate[validate-finding]
    review --> validate
    audit[audit-rcp] --> validate
    docsreview[docs-review-rcp] --> validate
    techdocs[technical-docs-rcp] --> validate
    retro[retro-rcp] --> agentdocs[write-agent-docs]
    skillaudit[skill-audit-rcp] --> agentdocs

    classDef run fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef helper fill:#6e7781,stroke:#6e7781,color:#fff
    class orchestrator,implement,review,diagnose,audit,docsreview,techdocs,retro,skillaudit run
    class openpr,validate,agentdocs helper
```

## All skills

Skills are grouped by category under `skills/<category>/<name>/`.

### General

| Skill | What it does |
| --- | --- |
| [`audit-rcp`](skills/general/audit-rcp/SKILL.md) | Full-project audit of a local path or GitHub repo: verified findings, saved decisions, and scoped follow-up checks of fixes. Can focus on slop, cost and speed, or hidden rules. Implementation stays unchanged. |
| [`code-review-rcp`](skills/general/code-review-rcp/SKILL.md) | Verified review of a PR, branch, or diff across Standards, Spec, and Risk, with severity, saved decisions, and follow-up checks of fixes. |
| [`diagnose-rcp`](skills/general/diagnose-rcp/SKILL.md) | Find and prove the root cause of a bug, flaky test, or slowdown, without fixing it. Also used by `implement-rcp` when a bug is hard to reproduce. |
| [`docs-review-rcp`](skills/general/docs-review-rcp/SKILL.md) | Read-only documentation review: requirements, architecture, decisions, technical claims, Word fidelity, and diagrams. |
| [`grill-rcp`](skills/general/grill-rcp/SKILL.md) | Stress-test an idea, plan, or issue through rounds of questions, then record the decisions in the issue, glossary, or an ADR. |
| [`handoff-rcp`](skills/general/handoff-rcp/SKILL.md) | Write a handoff so a fresh session can continue the work. |
| [`implement-rcp`](skills/general/implement-rcp/SKILL.md) | Take one GitHub issue, file, or description (feature, bug, refactor, speed-up, removal, or change) to a reviewed PR: clarify, build (test-first where the project has tests), independent `code-review-rcp` review on a different model where possible, fixes, PR. |
| [`issue-check-rcp`](skills/general/issue-check-rcp/SKILL.md) | Validate a GitHub issue before work starts: is it valid, is it useful, what's the risk, how big is it. |
| [`issue-orchestrator-rcp`](skills/general/issue-orchestrator-rcp/SKILL.md) | Run a GitHub parent issue or a list of issues to completion: designs approved first when you ask, each issue built with `implement-rcp`, reviewed, and merged when authorized, with checkpoints to resume from. |
| [`open-pr`](skills/general/open-pr/SKILL.md) | Open or update a PR with a summary, before/after evidence, and merge risk. Used by `implement-rcp`; also usable on its own. |
| [`plan-issues-rcp`](skills/general/plan-issues-rcp/SKILL.md) | Turn settled work into GitHub issues ready to implement: one issue, or a parent with ordered children for `issue-orchestrator-rcp`. |
| [`retro-rcp`](skills/general/retro-rcp/SKILL.md) | Look back at Claude Code and Codex sessions and propose changes to checks, docs, and skills that would make the next ones go better, including slow or heavy commands. |
| [`skill-audit-rcp`](skills/general/skill-audit-rcp/SKILL.md) | Audit one skill, or every installed skill, against current Anthropic and OpenAI guidance: loading, triggering, content, scripts, overlaps, and unused skills. Proposes edits; changes nothing until you pick. |
| [`software-factory-mvp-rcp`](skills/general/software-factory-mvp-rcp/SKILL.md) | Turn a PRD into a working MVP (v1.0): question rounds until the plan is settled, the simplest stack and cheapest hosting that fit, then build, verify, and release. |
| [`technical-docs-rcp`](skills/general/technical-docs-rcp/SKILL.md) | Write, revise, or validate technical documentation against the reader's goal and available sources. |
| [`validate-finding`](skills/general/validate-finding/SKILL.md) | Classify a suspected issue as bug, possible issue, false-positive, or recommendation, backed by evidence. Used by `audit-rcp`, `code-review-rcp`, `docs-review-rcp`, `implement-rcp`, and `technical-docs-rcp` to verify findings; also usable on its own. |
| [`write-agent-docs`](skills/general/write-agent-docs/SKILL.md) | Write skills, `AGENTS.md`, and other instructions agents follow. Used by `retro-rcp` and `skill-audit-rcp`; also usable on its own. |

## Install

```bash
npx skills add rcpassos/skills
```

Use `--list` to see available skills, `--skill <name>` to select a skill, and `-g` to install for your user. When selecting `audit-rcp`, `code-review-rcp`, `docs-review-rcp`, or `technical-docs-rcp`, also include `--skill validate-finding`. `implement-rcp` needs `code-review-rcp`, `diagnose-rcp`, `open-pr`, and `validate-finding`; `issue-orchestrator-rcp` needs those plus `implement-rcp`; `retro-rcp` and `skill-audit-rcp` need `write-agent-docs`.

## License

[MIT](LICENSE)
