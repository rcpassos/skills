# Cost and speed focus

Find what costs money or makes people wait: users first, then developers through slow builds and CI. A finding clears the bar when someone would notice the saving on a bill or in a wait, and it has a number: a measurement, a query count, a payload size, a bill, or a rate multiplied by known usage, with its source. Synthetic data counts when you state its size and why it is realistic. No number → verification gap, with the measurement that would settle it.

## Before the review

Find what the project pays for (hosting, database, storage, APIs, models, logs, CI) from its config, and which paths users wait on. Ask the user early for bills, usage, or production metrics you can't reach, unless they already said there are none, and carry on without them. Measure locally or read-only; never load-test or change a live service.

## Checks

- **Database**: repeated trips, queries that fetch more than is used, missing indexes, work that could be batched.
- **Network**: large payloads, calls in sequence that could run together, missing caching or compression.
- **App**: startup, rendering, bundle size, memory growth.
- **Background**: jobs that run when nobody needs them, polling, retries that multiply calls.
- **Paid services**: noisy logs, oversized instances or models, data kept for no reason.

## Verify

The sub-agent tries to prove the finding wrong: the path is rare, a cache already covers it, the fix serves stale data or moves the cost elsewhere. Check the bad conditions too: large accounts, slow networks, dropped connections.

Then ask a fresh sub-agent, given everything raised so far including what was dropped, what else wastes money or time. Verify what it adds the same way, and repeat until a round adds nothing that survives.

## Report

Order by size of win (saving times how often it happens), then lowest risk. Each finding adds the number today, the expected number after, and how to measure it again. Mark fixes that touch billing, auth, migrations, or deleting data: they need the user's decision before anyone builds them.
