---
name: software-factory-mvp-rcp
description: Turn a PRD into a working MVP (v1.0) — question rounds until the plan is settled, the simplest stack that fits, the cheapest suitable hosting, then build, verify, and release.
disable-model-invocation: true
---

Take a PRD to a **v1.0**: the smallest product that lets a real user finish the PRD's **core journey** end to end, polished enough to show people and cheap enough to leave running. Two halves with one gate between them: question the user until `docs/plan.md` is settled and approved, then build it in **slices**.

A **slice** is one user-visible capability working through every layer it needs (screen, logic, storage), with acceptance criteria someone can check by using the app.

## Process

### 1. Load the PRD

Take the PRD from the path the user gives; ask for it if there is none. Read all of it, including linked mockups and attachments. The PRD stays unedited: where an answer later overrides it, the plan records the change.

Then look at the working directory:

- `docs/plan.md` from an earlier run → resume: an unapproved plan goes to step 3, an approved one with unfinished slices to step 5, one with every slice `done` to step 6.
- Empty, or only the PRD → build here.
- An existing codebase → ask whether v1.0 extends it or gets its own directory. Extending keeps its stack.

Done when you know the PRD, the target directory, and whether this is a new run or a resumed one.

### 2. Map the PRD

Give every requirement an ID (`R1`, `R2`, …), including the ones the PRD implies but never states, such as sign-in, importing existing data, or deleting personal data. Needs that surface later get the next free ID. Write down, for yourself:

- **Core journey** — who the primary user is, what they arrive with, and what they leave with.
- **Proposed cut** — each requirement as `v1.0`, `later`, or `dropped`. It is `v1.0` when the core journey breaks without it, or when launching without it would be illegal or unsafe. A manual workaround the owner can live with at launch volume moves a requirement to `later`.
- **Gaps** — contradictions, undefined terms, missing rules, unhappy paths the PRD skips, and claims about outside services that need checking.
- **Cost drivers** — whatever forces a server, a paid API, or a paid tier: realtime, background jobs, file storage, email or SMS, AI calls, heavy traffic, data residency.

Look facts up yourself (does that API exist, what does it cost, does it allow this use); hosting prices wait for the stack choice in step 3. Done when every requirement has an ID and a proposed cut, and every gap is either a looked-up fact or a question.

### 3. Question rounds

Open with the core journey in two or three sentences, so the user can correct your reading before anything rests on it. Then work the decisions as a **design tree**: each round asks from the **frontier**, the questions whose prerequisites are already settled. Hold a question that depends on an open one for a later round.

Number the questions. For a decision, give your recommended answer, the reason, and what the alternative costs in build effort or monthly money, worded so that "yes" accepts it. For a fact only the user has (a name, a budget, what they already pay for), ask it openly and say what you will assume if they skip it. Keep a round to about eight questions, the ones that reshape the plan most first; settle small details by listing them as assumptions the user can veto. Wait for the answers before the next round.

Branches to settle:

- **Purpose** — what v1.0 has to prove, and how the user will know it worked.
- **Cut** — the proposed `v1.0` / `later` / `dropped` lists as one question, with the reason beside each requirement that leaves v1.0. It goes in the first round, since the rules worth asking about depend on it.
- **Rules** — the behavior behind each gap: limits, permissions, states, what happens on failure.
- **Users and access** — who signs in, how, and whether accounts are needed at all for v1.0.
- **Data** — what is stored, what is sensitive, how long it is kept, what must survive a crash.
- **Load** — realistic users and traffic for the first months, not the aspiration.
- **Money** — monthly ceiling, whether the product is commercial (many free tiers forbid it), services and domains already paid for.
- **Look** — brand, references, languages, main device.
- **Upkeep** — who maintains it and which technologies they know.

Then read [references/stack-and-hosting.md](references/stack-and-hosting.md), choose stack and hosting from the answers, and put that choice to the user as the last round.

Done when the frontier is empty: every gap is answered or is an assumption the user accepted explicitly.

### 4. Plan and approve

Write `docs/plan.md` from [references/plan-template.md](references/plan-template.md), with `Approved: no` and `Release: undecided`. Order the slices so the first is a **walking skeleton**: the thinnest path through the core journey, running on the chosen stack with its production configuration in place. Each later slice leaves the app working.

Show the user the cut, the stack, the monthly cost, and the slice list, and ask for approval. In the same message ask how to release: deploy at the end, or stop at deploy-ready. Say that you will commit after each slice. Record both answers in the plan's header; a resumed run relies on them.

Done when every `v1.0` requirement belongs to a slice, no placeholder text remains, and the header holds the user's approval and release choice. Building starts only after that approval.

### 5. Build

Run `git init` if the target has no repository. For a new Laravel project, create it, then ask the user to run `/laravel-setup-rcp` before slice 1.

For each slice in order:

1. Build it with the stack in the plan. A new dependency or service has to beat writing the few lines yourself, and one that changes the monthly cost goes back to the user.
2. Write tests for its business rules, permissions, and money or data-loss paths, and one for the core journey once it exists.
3. Run the app and use the slice as its user would, checking every acceptance criterion.
4. Tick the criteria, set the slice's status, and commit.

Quality bar for every screen: one consistent visual direction taken from the **Look** answers, real copy, usable on a phone and by keyboard, with empty, loading, error, and success states designed.

New ideas go to **Later** in the plan. When the plan turns out to be wrong — a requirement is impossible, a service does not do what was assumed, the cost moves — stop, ask, and record the answer under **Decisions**. Done when every slice is `done`.

### 6. Verify v1.0

Write the README: what the app does, running it locally, environment variables, deploying, backing up and restoring, and the monthly cost. Then start from a fresh clone, following only that README, with an empty database:

- Walk the core journey end to end in a browser, on desktop and phone widths, then its unhappy paths: bad input, a repeated submit, an expired session, an outside service failing.
- Check each `v1.0` requirement against the running app, not against the code.
- Check access as a signed-out user and as a different user; confirm secrets are absent from git and from the client bundle.
- Run the full test suite and the production build.

Fix what fails and check it again. Done when every `v1.0` requirement is observed working, or is reported to the user as not working with the reason.

### 7. Release

- **Deploy chosen** — the user creates the accounts, enters payment details, and supplies the secrets; give exact steps for each. Deploy, then walk the core journey on the live URL.
- **Deploy-ready chosen** — the production build runs locally and the README's deploy steps are complete.

Tag `v1.0.0` once the matching check passes. Done when the tag exists.

### 8. Report

The URL or run command, what v1.0 does, anything not working or not verified, the monthly cost and what would raise it first, and the **Later** list with your pick for v1.1.
