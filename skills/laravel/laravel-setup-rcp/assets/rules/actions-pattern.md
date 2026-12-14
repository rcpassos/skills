---
paths:
  - 'app/Actions/**'
  - 'app/Http/Controllers/**'
  - 'app/Livewire/**'
  - 'app/Jobs/**'
  - 'app/Console/**'
  - 'app/Filament/**'
---

# Actions

Business logic lives in Actions in `app/Actions/`, so controllers, commands, jobs, Livewire components, and Filament resources stay thin entry points and the same operation behaves the same from every one of them.

## When to create one

Extract an Action for an operation with business rules, one used from more than one entry point, or one that coordinates several models or side effects. Keep a one-off query, a model accessor, or plain CRUD a Filament resource already handles where it is.

## Shape

- Name it verb-noun for what it does: `CreateUserAccount`, `RunSingleCheck`, `CalculateInvoiceTotal`.
- One public `handle()` method; private helpers as needed. Inject dependencies, including other Actions, through the constructor rather than calling facades, so an Action's collaborators show in its constructor (Cache and Log facades are fine).
- Callers get it from the container (constructor or method injection, `app()` where neither is available), which keeps it swappable in tests.
- Validation happens at the entry point (Form Request, Livewire rules); the Action receives validated data.
- Wrap multi-write operations in a database transaction inside the Action.

```php
final class CreateUserAccount
{
    public function __construct(
        private readonly AssignDefaultPermissions $assignDefaultPermissions,
        private readonly SendWelcomeEmail $sendWelcomeEmail,
    ) {}

    public function handle(array $data): User
    {
        $user = User::create($data);

        $this->assignDefaultPermissions->handle($user);
        $this->sendWelcomeEmail->handle($user);

        return $user;
    }
}
```

## Tests

Each Action gets a Pest test in `tests/Feature/Actions/` covering its success path and each branch or failure it handles. Resolve it with `app(...)` and fake the side effects it triggers (`Mail::fake()`, `Queue::fake()`).
