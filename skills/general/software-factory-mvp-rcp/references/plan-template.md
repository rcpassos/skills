# Plan template

Fill every `<...>` and drop a section that does not apply. Resumed runs read this file, so keep the headings and status values as shown.

```markdown
# <Product> v1.0 plan

PRD: <relative path> · Approved: <no | YYYY-MM-DD> · Release: <undecided | deploy | deploy-ready>

## Goal

<The core journey in two or three sentences: who, from what, to what.>

**v1.0 worked if:** <the signal the user named>

## Scope

| ID | Requirement | Cut | Slice / reason |
| --- | --- | --- | --- |
| R1 | <requirement> | <v1.0 / later / dropped> | <slice number, or why it is not in v1.0> |

## Decisions

- **<Decision>** — <what was chosen and why; the rejected option; "overrides R<n>" where it changes the PRD>

## Assumptions

- <Assumption the user accepted, and what changes if it is wrong>

## Stack

<Rung, language, framework, storage, and the requirement that ruled out the rung below.>

## Hosting and cost

| Item | Provider and plan | Launch load / month | Growth load / month |
| --- | --- | --- | --- |
| <compute> | <...> | <...> | <...> |
| **Total** | | <...> | <...> |

Growth load: <the busiest load this product could plausibly reach>. Commitment: <monthly, or what is paid up front>.

Prices checked <YYYY-MM-DD>: <source links>. First limit reached: <which, and what happens then>.

## Data model

<Entities, key fields, relations, and who can read and write each.>

## Slices

Status values: `todo`, `in progress`, `done`, `blocked`.

### Slice 1 — <walking skeleton title>

- **Status:** todo
- **Covers:** <R1, R3>
- **Builds:** <what the user can do when it is finished>

- [ ] <Check made by using the app, including the unhappy path>

## Later

- <R-ID or new idea> — <why it waits, and what would bring it forward>
```
