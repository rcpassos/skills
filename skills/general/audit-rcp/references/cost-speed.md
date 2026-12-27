# Cost and speed focus

Asked for only one of the checks below, such as memory leaks → do that one, and keep the second look to it too.

Find what costs money or makes people wait: users first, then developers through slow builds and CI. A finding clears the bar when someone would notice the saving on a bill or in a wait, and it has a number: a measurement, a query count, a payload size, a bill, or a rate multiplied by known usage, with its source. Synthetic data counts when you state its size and why it is realistic. No number → verification gap, with the measurement that would settle it.

## Before the review

Find what the project pays for (hosting, database, storage, APIs, models, logs, CI) from its config, and which paths users wait on. Ask the user early for bills, usage, or production metrics you can't reach, unless they already said there are none, and carry on without them. Measure locally or read-only; never load-test or change a live service.

## Checks

- **Database**: repeated trips, queries that fetch more than is used, missing indexes, work that could be batched.
- **Network**: large payloads, calls in sequence that could run together, missing caching or compression.
- **App**: startup, rendering, bundle size.
- **Memory**: listeners, timers, caches, handles, and buffers kept after their work ends. Repeat the same work in rounds (open and close, start and stop) and record memory after each, forcing garbage collection first where the runtime allows. Compare from the second round on, since the first includes warm-up. Growth in every round is a leak, unless it is data the app must keep; growth that levels off is not, once you have ruled out buffers that are still filling. A leak is a bug, tagged under the normal rules and listed first, when documented or measured uptime, traffic, and memory limit show it would crash the process. Any of those unknown → it stays a recommendation, stating the numbers at which it would crash. Name the long-running paths no round reached.
- **Background**: jobs that run when nobody needs them, polling, retries that multiply calls.
- **Paid services**: noisy logs, oversized instances or models, data kept for no reason.

## Verify

The sub-agent tries to prove the finding wrong: the path is rare, a cache already covers it, the fix serves stale data or moves the cost elsewhere. Check the bad conditions too: large accounts, slow networks, dropped connections.

Then ask a fresh sub-agent, given everything raised so far including what was dropped, what else wastes money or time. Verify what it adds the same way, and repeat until a round adds nothing that survives.

## Report

Order by size of win (saving times how often it happens), then lowest risk. Each finding adds the number today, the expected number after, and how to measure it again. Mark fixes that touch billing, auth, migrations, or deleting data: they need the user's decision before anyone builds them.
