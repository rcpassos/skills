# Stack and hosting

Choose both together: the hosting bill follows from the shape of the app. Start on the first rung and climb only when a named `v1.0` requirement cannot be met there. Record that requirement in the plan as the reason for the climb.

## The ladder

1. **Static files** — content, calculators, tools whose data can live in the browser. No server to run or pay for.
2. **Static plus a hosted service** — one server-side need, such as a form, payments link, or newsletter, covered by an existing service.
3. **Static plus functions and a small managed database** — shared data or sign-in with light, bursty traffic and short requests.
4. **One full-stack app, one process, SQLite on a persistent disk** — server-rendered pages, background jobs, scheduled tasks, longer requests. A framework with auth, forms, and migrations built in beats assembling them.
5. **The same app with a managed database** — several app instances, heavy concurrent writes, or a recovery requirement that disk backups cannot meet.

Rungs 3 and 4 often both fit. Prefer 4 when the app is mostly forms over data or needs jobs, 3 when it is mostly client-side or idle most of the time.

A native app, a separate API and frontend, microservices, queues, containers, or a search or vector database each need their own named requirement. A responsive web app covers "mobile" unless the PRD needs something only a native app can do.

Between options on the same rung, take the one the maintainer already knows, then the one with fewer moving parts.

## Hosting

Compare two or three candidates for the chosen rung, including anything the user already pays for. Read each provider's current pricing and limits page during this run and note the date; remembered prices and free tiers go stale. When a page cannot be read or leaves a term out, mark that figure `unconfirmed` in the plan and ask the user to check it before paying.

Price the whole product per month, at launch load and at the busiest load it could plausibly reach: compute, database, storage and bandwidth, email or SMS, paid APIs, backups, and the domain spread over twelve months. Use the price the user will actually pay: tax included, renewal rate rather than introductory rate, and any up-front commitment stated beside the monthly figure.

Free or cheap tiers fail in ways the price does not show. A candidate fails when one of these breaks a `v1.0` requirement, the provider's terms, or the user's monthly ceiling; otherwise it is a risk to state beside the price:

- **Commercial use** forbidden on the free plan.
- **Sleeping** — idle apps with slow first loads, or idle databases paused or deleted.
- **Ephemeral disk** — SQLite and uploads lost on redeploy.
- **Time limits** on requests, and missing support for cron, workers, or open connections the app needs.
- **Overage** — billing past the limit with no hard stop or spending cap, which breaks any monthly ceiling.
- **Backups** absent from the tier.
- **Region** — data residency, and distance from users.
- **Exit** — how much code changes to move elsewhere.

Recommend the cheapest candidate that passes. When a few more per month removes a real risk or a lot of upkeep, show both and let the user choose.
