---
name: handoff-rcp
description: Write a handoff so a fresh session can continue this work; say what the next session should focus on.
argument-hint: "What should the next session focus on?"
disable-model-invocation: true
---

Write a handoff that lets an agent with none of this conversation take the next step without asking what happened. The user's arguments are the next session's focus: they decide what goes in and what stays out. Without arguments, the focus is the unfinished work.

Write the handoff and its prompt in the language of the user's latest messages.

## Process

1. **Check the state** with commands, not memory: branch, worktree, uncommitted and unpushed changes, ignored files the next session needs (`.scratch/`), PRs and their checks, issues, anything still running. Tell the user about uncommitted or unpushed work, since another machine or a removed worktree won't have it; commit only if they ask.
2. **Write** `~/.agents/handoffs/<repo>-<YYYY-MM-DD>-<slug>.md` (create the folder). It sits outside the repo so it survives a removed worktree and stays out of commits. Folder not writable → the OS temp directory.
3. **Read it as the next agent.** Every name, ID, and path is explained or linked, and the first action can start right away.
4. **Report** the absolute path and a prompt to paste into the next session, meaning "Read <path> and continue with <focus>".

## Contents

Skip a section that would be empty.

- **Focus**: what the next session should achieve, and how it knows it's done.
- **State**, headed with the date and time and the note "check before relying on it": repo path, branch, commit, PRs, environments, each with the command that checks it.
- **Done**: results that matter to the focus, with the evidence.
- **Next**: ordered steps, the first one concrete enough to run.
- **Decisions**: what was settled and why, including the user's preferences from this conversation. Mark what you only proposed as not agreed yet.
- **Dead ends**: what was tried, how it failed, and why not to retry it.
- **Waiting on**: who or what, for which step, and how to tell it has arrived.
- **Skills**: which to use. Mark user-invoked ones as commands for the user to type.

Link to specs, issues, commits, review records, and decision logs, and add only what they don't say. Leave out secrets and personal data: name where a credential lives.
