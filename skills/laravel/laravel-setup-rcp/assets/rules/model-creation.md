---
paths:
  - 'app/Models/**'
---

# Models

Larastan infers model properties from migrations and `casts()`, so add `@property` annotations only for what it cannot infer (a column created outside migrations, a virtual attribute). An annotation overrides the inferred type and goes stale silently when the schema changes.
