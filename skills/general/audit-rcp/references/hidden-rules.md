# Hidden rules focus

A hidden rule is something the code relies on that nothing enforces: a list that is always sorted, two constants that must match, a call that must come first. A rule stated only in a comment or a doc is still hidden. It clears the bar when breaking it would give a wrong result, lost data, a security hole, or a crash, and no type, constraint, assertion, or test would catch that. A test that fails for another reason, such as a hard-coded amount, is not a guard. A plain coding mistake that no other code relies on is an ordinary bug, not a rule.

## Before the review

Past fixes show which rules people break. List them from `git log --oneline -i -E --grep='fix|bug|revert|regression'` and, when reachable, closed bug issues. For each, note the rule it restored and the test that guards it now, if any. Too many to read → the newest 50 plus those touching hotspots, and say where you cut. A shallow clone hides older fixes: report that as a coverage gap.

## Checks

Write each rule as one sentence that is either true or false, with the places that rely on it and the places that must uphold it. Look for:

- **Agreement**: values, lists, or formats kept in step by hand across files, languages, or services.
- **Order**: what must run first, last, or only once.
- **Shape**: sorted, unique, never empty, in one unit, time zone, or encoding.
- **Ownership**: one writer, thread, or process at a time.
- **Handover**: what a function assumes its callers checked, and what new code assumes about data older versions stored.
- **Environment**: locale, clock, file order, or a setting that happens to be right today.
- **Past fixes** with no test that would fail if the fix were undone.

## Verify

The sub-agent tries to break each rule by running something in a `mktemp -d` copy: hostile input through a real entry point, a loop over generated input, or a comparison of the two sides that must agree. Reading alone settles nothing here. Each rule ends as one of:

- **Broken**: the smallest input that breaks it, with the output. Under step 4's reachability rules, an input no entry point can produce doesn't count.
- **Holds**: the check passed over a stated range of input, and failed when the sub-agent broke the rule in the copy on purpose.
- **Unknown**: it couldn't be run, or it ran but only the user can say what is intended. This is a verification gap naming what is missing.

For a past fix without a test, write the test in the copy, undo the fix there, and show the test fails without it and passes with it.

## Report

Broken rules are what this focus looks for: they are bugs with the normal tags, so they go in the `B` list, and that list comes first. The `A` list has the rules that hold unguarded and the past fixes without a test, ordered by the cost of breaking them, then by how easily an ordinary change would.

Each `A` finding gives the rule, who relies on it, what breaks without it, and the guard to add: a type or constraint where one can express the rule, otherwise the test. Put the working check's code in the audit record, so whoever builds the guard starts from it.

End with the number of rules broken, holding, and unknown.
