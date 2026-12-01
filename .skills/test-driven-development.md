# Skill: Test-Driven Development

## When to use
Any task that touches core business logic: data processing, routing, rendering, business rules.
Skip for docs, copy, rename, formatting, cosmetic edits.

**Scope.** Limited to writing the failing test, making it pass, and refactoring that change. Do
not expand the feature or fix unrelated failures beyond what the suite reports.

**Handoff.** When the change is green, the next step is to verify it independently:
`.skills/verification-before-completion.md`.

## The behavior (hard constraints)
1. **Red first.** Write or update the test BEFORE the implementation. Confirm it fails for the
   intended reason.
2. **Green.** Write the minimal code that makes it pass.
3. **Refactor** once it is green.
4. **No production code without a failing test first.** If code exists that a test should cover,
   write the test first — then delete any code written before its test.

## Verify against the whole suite
A green run of the one test you wrote is NOT a green suite. Before calling the change done, run
the project's full test command (bare `pytest` / `npm test` / `cargo test`). Any failure that run
shows — including one you did not cause — goes in your report by name.
