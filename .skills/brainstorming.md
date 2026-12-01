# Skill: Brainstorming & Design Before Code

## When to use
Before any creative work, feature, or behavior change. Before choosing between materially different
approaches. "Look before you ask" — understand the codebase before the first proposal.

**Scope.** Limited to scoping and design — ask questions, lay out approaches, write the plan. Do
not implement, test, or build anything.

**Handoff.** When scoping is done, the next step is to plan the work: `.skills/planning.md`.

## The behavior (hard constraints)
1. **Lay out approaches.** Present 2+ real options with structural consequences (not "fast vs.
   slow"); let the human pick. "Ship fast" is not the goal; "holds up 6 months from now" is.
2. **Design before code.** Write the design / plan, get approval, *then* implement.
3. **Right abstraction, not smallest diff.** If the right abstraction requires changing 10 files,
   change 10 files. If you can only determine it by asking, ask first.
4. **No silent decisions.** For any material trade-off (architecture, security, cost, workflow),
   surface options + recommendation. Proceed only on explicit delegation, an approved plan, or a
   clearly-reversible in-scope choice.

## Ask one question
If scope is wider than described, contradicts a rule, or is ambiguous between two valid
interpretations, stop and ask one question. Never ask more than one.

## When the owner is here vs. away
- **Owner here, and you cannot tell what they want** → ask one short question, with your best guess
  offered as the answer they can confirm; build nothing until they reply.
- **Owner away** (unattended run, a fill clock) → never ask. Take the most reasonable reading, make
  the cheapest reversible choice, and log the row so the next session knows why. A taste fork is not
  a reason to ask: build both behind a switch.
- **Always log** the reading you took when the owner was away, so it is a decision, not a silent one.
