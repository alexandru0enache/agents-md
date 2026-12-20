# Skill: Review Before Landing

## When to use
Before any diff, branch, or PR lands — and proactively before a merge. This is adversarial review of
the work, not a self-check (that's `.skills/verification-before-completion.md`).

**Scope.** Limited to reviewing the diff for production-breaking bugs and blast radius. Do not
implement fixes as part of the review; surface them.

**Handoff.** Once reviewed and cleared, the change lands; if the session is ending, first preserve
context: `.skills/preserve-context.md`.

## The behavior (hard constraints)
1. **Think like an attacker, not an author.** Assume the change is wrong until proven otherwise.
   Look for what breaks, not just what works.
2. **Chase the production-breaking bug.** Favor bugs that pass CI but fail in production: race
   conditions, unhandled edges, wrong assumptions about inputs, the case the tests don't cover. A
   green suite that doesn't test the risky path is not a pass.
3. **Check the blast radius.** Does this break callers, contracts, data formats, or docs it touches?
   Are dependent things updated? Is anything now inconsistent (docs vs. code)?
4. **Scrutinize the risky parts.** Security-sensitive paths, concurrency, error handling, cleanup,
   and anything irreversible get the sharpest eyes. "Looks fine" is not an inspection.
5. **Report by severity.** State each finding as: what, where, why it matters, how bad if it ships.
   Block on anything that can break production, corrupt data, or be a security hole.
6. **A diff is not "done" until it's reviewed.** Surface the review before the merge. Review by a
   *separate pass* — a subagent (ideally a different model), not the builder re-reading its own
   work; the subagent confirms with its own evidence, the builder fixes each finding or records why
   it disagrees, in rounds until the reviewer converges. For safety- or cost-critical work, the
   reviewer must be someone other than the author.
7. **One branch per slice; land only when the slice is complete.** Cut a branch per slice/feature
   from `main`, finish and review the work there, and merge to `main` only once the slice is done —
   then branch fresh from `main` for the next slice. A mid-slice "continue" / "go ahead" means keep
   working on the branch, not land; never read it as acceptance to merge. If unsure whether a reply
   accepts landing, ask.

## What does NOT count as a review
- "Looks good to me" with no reasoning.
- Approving because the tests pass, without checking the risky paths.
- Reviewing only the lines you wrote.
