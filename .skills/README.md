# .skills/ — behavior the agent reads before the task

Plain Markdown skills, committed to the repo root. **No install, no harness plugin.** Switch
between Codex, Claude, Cursor, OpenCode, etc. — they all read these the same way.

## How they work

- Each skill is one file: `.skills/[name].md`.
- They are **read on demand**, not auto-invoked: the Hard rules in `AGENTS.md` point at the
  relevant skill "before the task." Read it, then act.
- They hold the *detail* so `AGENTS.md` can stay short. If `AGENTS.md` says "read X," open
  `.skills/X.md`.

## When to add a skill

Add one when a behavior is important enough to name but too long to fit as a one-line Hard rule —
verification before claiming done, systematic debugging, TDD, design-before-code, and so on.

## Conventions

- Start with **When to use** — the trigger that says "read this now."
- Then **Scope & handoff** — what this skill's work is *limited* to, and the next step it hands off
  to when done.
- Then **The behavior** — the steps / gates, written as hard constraints.
- Keep it terse and self-contained. No project-specific paths unless the skill is about this repo.

## Existing skills

- `verification-before-completion.md` — no completion claim without fresh, observed verification.
- `systematic-debugging.md` — root cause before fix; 3 failed fixes → question the architecture.
- `test-driven-development.md` — red → green → refactor; verify against the whole suite.
- `brainstorming.md` — design before code; surface options for material trade-offs.
- `planning.md` — brief before build (problem, scope, risk, acceptance, verification); the review checklist that rejects weak plans; embeds the governing skill/rule inline at each step where it applies.
- `review-before-landing.md` — adversarial review for production-breaking bugs and blast radius; one branch per slice, land only when the slice is complete.
- `preserve-context.md` — capture state before a session ends; restore and verify before acting.
- `destructive-command-guardrails.md` — pause and confirm reversibility before `rm -rf`, force-push, `DROP TABLE`, or anything touching prod.
