---
paths:
  - 'app/Http/Controllers/**'
  - 'app/Http/Requests/**'
---

# Validation

Validate request input in a Form Request (`php artisan make:request`) type-hinted on the controller method, and read it with `$request->validated()`. This keeps controllers thin and gives each endpoint one place for its rules and messages.

Each Form Request defines `rules()` and `messages()`, with messages as translation keys. Match the rule style (array or pipe string) of sibling Form Requests.

```php
public function store(StoreDealRequest $request): RedirectResponse
{
    $deal = Deal::create($request->validated());

    return redirect()->route('deals.show', $deal);
}
```
