# Working test-first

Turn the acceptance criteria into a list of behaviours, then take them one at a time through **red → green → refactor**. Each cycle informs the next, so write the next test only when the last one is green.

## The cycle

1. **Red**: write one test for one behaviour and run it. It must fail because the behaviour is missing; an import error, typo, or broken fixture is not red. A test that passes straight away proves nothing yet: either the behaviour already exists or the test can't fail. Find out which, and keep it only when it guards something this change could break.
2. **Green**: write the least code that passes it, then run the file's other tests.
3. **Refactor**: with everything green, clean up what this cycle added. Behaviour and tests stay the same.

For a bug, the first red is the reproduction: a test that fails the way the report describes. It stays as the regression test.

For a refactor, speed-up, or removal, start green: tests that pin down today's behaviour pass on the old code. Check that each can fail by breaking the code briefly, then move the code with them green throughout.

Run the single test during a cycle, the related files between cycles, and the full suite before committing.

## Where to test

Test at the level the project already tests this kind of code, following its nearest existing test for layout, naming, factories, and helpers. Enter through what real callers use (the route, command, component, or exported function) and assert on what they can observe.

A good test survives a rewrite of the internals. When renaming a private method would break it, move it up a level.

## What makes a test worth keeping

- **Independent expected values**: literals from the spec or a worked example. An expected value computed the way the code computes it can never disagree with the code.
- **Fakes at system boundaries only**: network, clock, randomness, third-party services. Use the real thing for the project's own classes and, where the project does so, its test database.
- **Named for the behaviour**: "rejects an expired coupon", so a failure reads as a broken promise.
- **The edges the criteria imply**: empty, limit, unauthorised, duplicate. Cover those a real caller can reach.

## When an existing test breaks

Either the spec changed that behaviour, so update the test and say so in the PR, or you caused a regression, so fix the code. Decide from the spec. Skipping, deleting, or loosening a test to get to green hides the answer.
