# Skill: Must Not Break

## When to use
Before building the slice that carries the logic — money, prices, scores, permissions, a state
machine, a parser, a protocol, a migration, anything whose wrong output is hard or expensive to
undo. Not every change needs it; the trivial, reversible stuff does not. If you are unsure whether a
slice carries the logic, it does — run the skill.

**Scope.** Limited to naming and checking the one thing that must not break. Not a general test plan,
not a review, not a write-up of the whole feature.

**Handoff.** Stated in planning: `.skills/planning.md` Part 1b. Checked in verification:
`.skills/verification-before-completion.md`.

## The discipline (hard constraints)
1. **Name the one thing.** Pick the single slice that, if it breaks, breaks the feature. State it in
   one sentence: "X must not break." One per task — not a wishlist. If you can't pick one, you haven't
   found the riskiest part yet.
2. **Say what it promises.** Write the six that make it checkable (from planning Part 1b):
   - **State** — what can exist, what values each field may take.
   - **Transitions** — each step that changes state, and the values it is tried with.
   - **Preconditions** — when each step is allowed.
   - **Postconditions** — what the step guarantees, and what it leaves alone.
   - **Invariants** — what always holds in every reachable state.
   - **Liveness** — what must eventually happen, and under which assumptions.
3. **Pull the logic into a pure function.** The thing that must not break should be a small, isolated
   function with no I/O — input in, output out. If it can't be isolated, it can't be checked in
   isolation, so split it until it can.
4. **Write the check against the promises.** One assertion per promise, in the language above. A
   promise you can't assert is not a promise — it's a hope.
5. **Show it can go red *before* it can go green.** Seed one real defect in a throwaway copy and watch
   the check catch it — the check must fail on the seeded defect. If the check passes with the defect
   in, the check is wrong, not the defect. Then undo the seed. A green run that has never gone red
   checks nothing.
6. **Fix the cause, not the check.** When the check fails in real work, change the code so the promise
   holds — never weaken the assertion to make it pass.
7. **Record it with numbers.** Note what you checked, how many states/cases it covers, and the cost of
   getting it wrong. A property with no cost attached is not one you care about.

## What does NOT count
- "It should be fine." — the riskiest slice is named and its promises are asserted.
- A check that passes but has never been shown to fail on a seeded defect.
- Weakening an assertion to make a failing check pass.
- Listing every possible failure instead of naming the one thing.

## The seam
Put the riskiest slice behind the earliest seam you can — a small pure function, a thin boundary — so
it can be cut, replaced, or re-checked cheaply without touching everything else.
