---
name: open-pr
description: Open or update a GitHub PR whose body shows the change, before/after evidence, and merge risk. Use when creating a PR or writing its body.
---

# Open PR

Write for the reviewer deciding whether to merge: what changed, proof it works, what could go wrong. Asked only for a body → write the body and stop.

## Process

1. **Check the branch.** Every intended change is committed, the branch is not the default one, and `git diff <base>...HEAD` contains only this work. Base is the repo's default branch unless the caller names another.
2. **Write the body** from that diff and the evidence at hand. A repo PR template (`.github/pull_request_template.md` and variants) wins: fill it, and fit evidence and merge risk into its sections. Otherwise use the one below.
3. **Push and open.** Push without force. `gh pr list --head <branch>` first: an open PR gets its body updated (`gh pr edit`), otherwise `gh pr create`, as a draft when the caller asks. Pass the body with `--body-file` so backticks survive the shell. Title follows the convention of recent merged PRs.
4. **Report** the PR link.

## Body

```markdown
## Summary

<why and what, 1–3 sentences>

<one visual, when it explains the change faster than prose>

## Evidence

- **Before:** <failing test, output, or screenshot>
  **After:** <passing test, output, or screenshot>

## Merge risk

**Reversible:** <yes | no, and what can't be undone>
**Blast radius:** <who or what is affected if this is wrong>

Closes #<issue>
```

- **Visual**: the smallest one that carries the point: a `diff` sketch for a changed behaviour, a call tree for control flow, a file tree for a broad refactor, Mermaid for interaction between components.
- **Evidence**: one before/after pair per changed behaviour, from commands actually run: the command and the lines that matter. Screenshots for visual changes. New behaviour has no "before"; omit it. State what was not verified and why.
- **Reversible** is "no" for destructive migrations, deleted data, published APIs or packages, and messages sent.
- `Closes` only when the PR meets the whole issue, otherwise `Refs`. Neither without an issue.
- Add **Assumptions** or **Follow-ups** sections when the caller supplies them.
- Keep secrets, tokens, and personal data out of the title, body, and pasted output.
