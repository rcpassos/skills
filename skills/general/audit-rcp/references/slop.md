# Slop focus

Slop is code that can go without anyone losing behaviour, protection, or information they need. Here removable code clears the bar on its own; style and naming still don't.

## Checks

Reviewers read every source, test, config, manifest, and CI file in their slice in full; list any not read as a coverage gap. Look for:

- **Tests** that can't fail, repeat what the types prove, test the framework, or check that a removed feature is still gone.
- **Wrappers** and abstractions that only pass through, or have one caller and hide nothing.
- **Impossible cases**: guards, fallbacks, and catches for states the types or callers rule out.
- **Compatibility** paths, flags, and options nobody uses.
- **Repeated logic**: the same rule written in several places.
- **Comments** that restate the code.
- **Dead code**: unused files, assets, exports, and dependencies.
- **Scaffold leftovers**: template config, compiler options, package features, and platform branches the project doesn't use.

A documented convention or a comment giving a real reason protects the code.

## Verify

The sub-agent tries to prove the code is needed: callers under step 4's reachability rules, `git log` and `git blame` for the bug that introduced it, and the input that would reach it. Input crossing a trust boundary is never an impossible case.

## Report

One finding per kind of slop and area, with its locations and the lines that can go. Count deleted lines only, each once even when two kinds match; give binary files as a count and size. Order by risk, low first, then by lines removed. End with total removable lines per risk level.
