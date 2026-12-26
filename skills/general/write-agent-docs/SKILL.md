---
name: write-agent-docs
description: Write instructions agents follow. Use when creating or editing a skill, AGENTS.md, CLAUDE.md, or a doc one of them points to.
---

# Write agent docs

A line earns its place when removing it would change what the agent does. Everything below serves that test.

## Before writing

Name the behaviour you want and what happens without the instruction. Read the existing docs around it: often the fix is correcting or deleting a line.

Then pick the home, first match wins:

1. A tool can enforce it → a lint rule, test, type, or hook.
2. It matters in nearly every session → `AGENTS.md` / `CLAUDE.md`.
3. It matters for one kind of work → a doc, with a line in `AGENTS.md` saying when to open it.
4. It is a repeatable procedure → a skill.
5. It is judged on finished code → the coding standards the reviewer reads.

**Tightening existing docs** keeps their meaning. A vague rule with a real intent becomes a checkable one, and you tell the user how you read it. A rule that wants a tool the project lacks stays, with the tool as a suggestion. Report broken paths and rules whose reason you can't find instead of guessing.

## Writing

- **Procedures are ordered steps**, each ending in a condition the agent can check: "Done when every changed route has a test", rather than "test thoroughly".
- **Say what to do.** Keep prohibitions for hard limits, and pair each with the alternative.
- **Give the reason** when the rule looks odd or has edges. An agent that knows why handles the case you didn't foresee.
- **Be concrete**: the command, the path, the number.
- **Cover the dead ends**: missing input, failed command, no permission, nothing found. Say whether to ask, stop, or carry on.
- **One name per thing**, used everywhere. Define it once, where it first matters.
- **One home per rule.** Elsewhere, link to it.
- **Leave out** what a capable agent does anyway and what one look at the repo shows. Keep what it can't see: unwritten conventions, reasons, traps.
- **Move aside what only some runs need**: into `references/`, behind a line that says when to read it.

Text that loads every session (`AGENTS.md`, skill descriptions) costs tokens in all of them, so hold it to the strictest version of the test. A pointer starts with what the thing is and names the situations that call for it, one phrase per situation.

## Skills

- **Model-invocable** when an agent or another skill must reach it unprompted. The description is its trigger: what it does, then "Use when…".
- **User-invoked** (`disable-model-invocation: true`) when a person starts it. The description is a one-line summary for the menu.
- An agent can't load a user-invoked skill by name. A skill that builds on one links its `SKILL.md` and reads it by path; a sub-agent's brief carries the absolute path.
- Put exact, repeated mechanics (parsing, API calls, state files) in `scripts/`, called from the step that needs them.

## Check

1. Read it as an agent with none of this conversation: every term is defined, every path resolves, no step relies on something only you know.
2. Go line by line with the opening test and delete what fails.
3. Run it: a fresh sub-agent on a realistic case, told to report what was unclear, contradictory, or skipped, without hints about the result you expect. Fix, then rerun the parts that changed. Say what was not run.
