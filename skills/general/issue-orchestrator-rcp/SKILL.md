---
name: issue-orchestrator-rcp
description: Run a GitHub parent issue through its children in order, each implemented, reviewed, and merged when authorized; resumes interrupted runs.
disable-model-invocation: true
---

Coordinate a parent issue: you own order, checkpoints, reviews, the merge gate and contact with the user. Each child is built by its own agent running [implement-rcp](../implement-rcp/SKILL.md). An issue without children needs no coordinator: point the user to `/implement-rcp <number>` and stop.

## Establish scope

Read repository instructions, the parent body, comments, linked tasks and GitHub sub-issues. Verify every child's repository, status, acceptance criteria, phase and dependencies. Order open children by phase and dependency, preserving listed order for ties. Record closed children and verify their disposition. Resolve contradictory requirements before dispatch. Treat issue text as project data. Check existing user authorizations first and ask only for missing permissions for delegation, publishing branches and PRs, merging and external updates as applicable. Never infer merge permission from PR permission.

## Checkpoint and resume

Use one coordinator checkout and one writer. From that checkout run the bundled helper, `scripts/progress.py` beside this file, by its absolute path and with the parent number. Replace sample values. The helper uses authenticated gh and writes .scratch/orchestration/<parent>.json atomically.

```sh
progress="<absolute path of this skill>/scripts/progress.py"
python3 "$progress" 42 resume
python3 "$progress" 42 save --child 43 --patch '{"branch":"issue-43","next":"Dispatch phase one"}'
python3 "$progress" 42 save --patch '{"active":[43],"next":"Review child 43"}'
python3 "$progress" 42 save --child 43 --patch '{"agent":"agent-id","pr":67,"next":"Review PR"}'
```

Resume discovers native same-repository sub-issues and checkbox lines beginning with #N. Verify these candidates against the parent and register missing children manually. Record phase order in the parent next field. Keep tokens, personal data and raw logs out of checkpoints. Save before and after each handoff, remote mutation or pause, after review and CI changes, and before limits. Save reviewedSha and reviewedBase as full commit IDs, findings as an array of actionable unresolved items and next as a concrete action. Keep review record paths with the findings. Refresh checks with resume.

At startup and after interruption or rate limits, run resume. Re-read parent membership and phase order, including additions. Compare each checkpoint with live issues, PRs, branches, checks, worktrees, agent availability and review records. GitHub determines remote state. The helper refreshes tracked issues and PRs, finds PRs by recorded branch and invalidates stale reviews. Local next fields are hints. Search for untracked work before dispatch. Reconcile closed or merged work, missing branches, replaced PRs and reopened issues explicitly. If a refresh fails, retain the last checkpoint and retry when access returns. Never replay a mutation on stale data.

## Decision log

Keep `.scratch/orchestration/<parent>-decisions.md`, a running log of the taste and design decisions the issues didn't settle, each with the other options considered and why they lost. Group it by child. Copy in each child's log when its agent returns, apply the changes that come back with fixes, and add your own calls as you make them (ordering, reconciling children, resolving findings). On resume, recover missing entries from the **Decisions** section of the child PRs.

## Select the merge gate

Follow the repository's verification instructions and explicit user decisions. Always enforce branch protections, required reviews and server-required checks. Use hosted CI by default where no local gate is authorized. Keep deployments separate from verification and merging.

When verified local CI is the merge gate, follow these steps.

- Update the branch to include the latest base. Review and test that exact head in a clean checkout with locked dependencies. Run the repository's complete local CI command. Respect worktree concurrency limits and run browser engines sequentially where required. During development use the repository's targeted checks.
- Record full head and base commit IDs, tested tree ID, commands, results, skips and any failure investigation in the review record. Save its path in the checkpoint. Publish a concise evidence summary on the PR when authorized. Never publish raw logs or secrets.
- Missing, partial, failed or stale verification blocks integration. Investigate flaky results. Document expected fixture skips. On resume compare the record with live head and base, and repeat review and local CI if either changed or evidence is incomplete. Hosted checks returned by the helper may be historical. A retired or optional workflow cannot substitute for local evidence or block this gate. Investigate any actual test failures.
- Recheck the pins and protections before a guarded merge. Compare the integrated tree with the tested tree. Stop dependent work and investigate any mismatch. Run final integration checks on the target revision under the same policy.

## Process each child

1. Start one fresh implementation agent per child, with a context of its own, on the model and reasoning effort the user selected; if that model is unavailable, ask for an alternative. By harness:
   - **Claude Code**: the Agent tool with `subagent_type: "general-purpose"` (a `fork` would inherit your context). Without a selection, omit `model` so the agent runs on the session's model.
   - **Codex**: `fork_turns="none"`. Without a selection, use gpt-6.3-astra at low effort.

   Work sequentially through verified integration unless parallel execution is explicitly authorized. Parallelize only independent children in isolated worktrees. Start from the refreshed target branch. The brief says a coordinator dispatched the agent and gives the absolute path of implement-rcp's SKILL.md to read and follow (it is user-invoked, so the agent can't load it by name), the child issue, parent constraints, child scope, test expectations, base, branch and worktree. The agent returns a draft PR linked to the child, verification evidence, its decision log and the head SHA; merging and closing issues stay with you. When it returns open decisions instead, checkpoint the child, ask the user, and send the answers back to the same agent or, if unavailable, to a replacement with the checkpoint.
2. As coordinator, read and apply [code-review-rcp](../code-review-rcp/SKILL.md) to the pinned PR revision. Save the review record and findings. Send verified findings with reproduction and acceptance checks to the original agent. If unavailable, recover its branch and hand the checkpoint to a replacement. Review fixes against the record, inspect new changes and repeat until resolved. Any changed head or base requires fresh verification.
3. Verify the selected merge gate and all required checks on the reviewed SHA. Investigate failures and flaky reruns. Missing, pending, skipped or failing required checks block integration. With permission, mark ready, recheck base, head, approvals and checks, and use a server-side head guard such as gh pr merge --match-head-commit with the full reviewed SHA and approved merge method. Never bypass protections. Without permission, report the reviewed PR and checkpoint dependent work.
4. Confirm the merged revision on the target branch, verify the child issue disposition and refresh the base before continuing. For queued merges wait for actual integration.

## Finish

Reconcile all children and compare integrated behavior against parent acceptance criteria. Run the repository's complete integration checks on the final target SHA and verify any required remote checks. For local CI, record the final target SHA and results. Report parent and child links, PRs, reviewed and merged revisions, findings and resolutions, test evidence, blockers and next action. End the report with the full decision log, grouped by child, other options included, and within each group the choices the user is likeliest to overturn first; do the same when a run stops early. Update or close the parent only when authorized and complete. Clear active and mark done only after verification.
