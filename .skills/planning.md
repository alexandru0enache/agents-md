# Skill: Planning & Plan Review

## When to use
Before implementing anything non-trivial — a feature, a refactor, an architecture change, or any
change with a real blast radius. And before reviewing someone else's plan. A plan is a contract, not
a chat summary: never implement from an ambiguous conversation.

**Scope.** Limited to the plan (the brief). A plan is a contract, not a build — do not implement
from it, and reject a weak plan before any code is written.

**Handoff.** When the plan is approved, the next step is to implement it with TDD:
`.skills/test-driven-development.md`.

## The bar
A weak plan is the cheapest way to write wrong code fast. Two traditions set the bar:

- **Senior SWE (Linus Torvalds):** "Talk is cheap — show me the diff." Root cause, not symptoms. If
  you can't state the fix in one sentence, you don't understand the problem. Simplest thing that
  works, not the cleverest. Small, atomic, coherent diff. Handle real edge cases, not hypothetical
  ones. "Shouldn't affect anything" is not an analysis.
- **Hardware engineering:** verify before you trust. Worst-case, not typical. Fail-closed. Every
  requirement traceable to a test. Document assumptions — you can't `git revert` a silicon bug.
  Independent verification for anything safety- or cost-critical.

A plan that survives both is bulletproof.

## Part 0 — No self-started slices
A slice (feature/change) starts only when the owner picks it or explicitly approves a proposed
slate. "Continue" / "go ahead" means continue the current approved plan or finish the current
landing — it never authorizes selecting a new feature. If unsure which slice is next, ask; do not
self-start one.

Before code, the full brief lives at `docs/plans/<slice>/00_brief.md`, passes the planning gate
(`python3 scripts/check_plan_brief.py docs/plans/<slice>/00_brief.md`), and carries an explicit
approval line — `Owner plan approval: <date/name>` or `Delegated reviewer plan approval:
<date/name>` — from the owner or a delegated independent plan reviewer. A brief without that line
is not approved.

## Part 1 — Write the plan (the brief)
Fill this in before writing code. Keep it short; push detail into the linked docs.

1. **Problem (one sentence).** The root cause, not the symptom.
2. **Approach + why.** The simplest change that satisfies the criteria, and why not a simpler one.
3. **Scope + non-goals.** What's IN. What's explicitly OUT — open scope is a red flag.
4. **Blast radius.** What breaks, what depends on this, the real edge cases.
5. **Risk level** (Part 2) and the ceremony that level demands.
6. **Acceptance criteria.** Testable pass/fail statements. Not "performant" / "robust" / "clean".
7. **Verification plan.** Written BEFORE the code. For each criterion: the command/evidence that
   proves it, and whether that evidence is simulation/model or real — and which is which.
8. **Assumptions & constraints.** Named explicitly. What breaks if one is wrong?
9. **Rollback / recovery.** For prod-facing changes: how you undo it, and proof it works.
10. **The diff.** The smallest coherent change that satisfies the criteria. One focus per plan.
11. **Governing docs, inline where they apply.** For every step the plan prescribes, the planner (LLM or
    person) quotes the skill or hard rule that governs it (`AGENTS.md`, `.skills/<name>.md`) directly in
    that step — the rule itself, not only a link — so the executor sees it at the point of action instead
    of having to remember it. A relevant skill or rule left out makes the plan weak.
12. **Approval line.** End the brief with `Owner plan approval: <date/name>` (or
    `Delegated reviewer plan approval: <date/name>` when the owner delegated plan review). The plan
    gate rejects a brief without it; a placeholder value does not count.

The gate (`scripts/check_plan_brief.py`) mechanically checks that every required section is present
and non-empty, the risk level is `L0`–`L4`, acceptance criteria state pass/fail, the verification
plan contains an exact command, governing docs are referenced inline, and the approval line is
explicit. It checks structure, not quality — Part 3 is still the judgment pass.

## Part 1b — State the riskiest slice
For the part that carries the logic — money, prices, scores, permissions, a state machine, a parser,
a protocol — write down what it promises so it is checkable, not just "verify it":

- **State.** What can exist; what values each field may take.
- **Transitions.** Each step that changes state, and the values it is tried with.
- **Preconditions.** When each step is allowed.
- **Postconditions.** What the step guarantees, and what it leaves alone.
- **Invariants.** What always holds in every reachable state.
- **Liveness.** What must eventually happen, and under which assumptions.

Put the riskiest slice behind the earliest seam so it can be cut cheap, and say how each is checked.
See `.skills/must-not-break.md`.

## Part 2 — Classify risk (proportionate ceremony)
- **L0 trivial** (cosmetic, copy, rename, docs): one sentence. Low scrutiny.
- **L1 small feature / bugfix** (one module, easy to revert): the brief above. Review before merge.
- **L2 blast radius** (cross-module, new dependency, breaking API): + impact analysis, full-suite
  verification, human review, rollback plan.
- **L3 safety / cost / data / external** (payments, auth, prod deploy, irrevocable): + L2, plus
  independent review, explicit approval, verified rollback, security/privacy check.
- **L4 hardware / safety-critical** (silicon, physical, high-availability): + independent
  verification, simulation/formal/HIL evidence, traceability (requirement → test), release sign-off.

Unclassifiable or unsure → escalate to the higher level. "Everything is L1" is a red flag.

## Part 3 — Review the plan (reject weak plans)
Even for small slices, run one adversarial pass over the brief before implementation — the owner or
a subagent. Only after it clears: TDD → diff review → owner landing gate.

Reject and send it back if ANY of these are true:

- The slice was self-started — the owner never picked it or approved a proposed slate.
- The brief is missing a required section, or has no explicit owner/delegated-reviewer approval line
  (or the approval is a placeholder).
- The parameter/edge matrix isn't enumerated where the slice has one.
- The problem is a symptom or can't be stated in one clear sentence.
- Non-goals are missing or the scope is open-ended.
- Blast radius is asserted, not analyzed.
- Acceptance criteria aren't testable (no pass/fail condition).
- The verification plan is written after the code, or "I think it works" stands in for evidence.
- A step's governing skill or hard rule is missing where it applies — the executor would have to
  remember it.
- Risk is unclassified, or ceremony doesn't match the blast radius.
- Assumptions are unstated, or their failure mode isn't considered.
- Prod changes have no verified rollback.
- The diff is sprawling or bundles multiple unrelated focuses.
- The review gate is absent, or safety/critical work is reviewed only by its author.

## Tie it together
The plan is the authority. Once approved, execute to it; any off-plan decision is a visible ruling
(what I decided, why, what it costs if wrong). Verify against the whole project, not one test — see
`.skills/test-driven-development.md`.
