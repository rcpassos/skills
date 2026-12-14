---
paths:
  - 'app/Policies/**'
  - 'app/Http/Controllers/**'
  - 'app/Livewire/**'
  - 'app/Filament/**'
---

# Authorization

Define who may do what in Policies (per model) and Gates (actions with no model), and check them from controllers, Livewire, and Filament through `authorize()`, `can`, or the resource's policy. Role checks inline in entry points drift apart; one Policy keeps every entry point agreeing.
