# Lessons Learned

> **Template note:** replace every `[PLACEHOLDER]` with a project value and delete every `<!-- ... -->`
> guidance comment — see the "Before first use" checklist in [`../AGENTS.md`](../AGENTS.md).

Chronological log of gotchas / API surprises / problems and their resolutions.
**Append dated entries** so the next session doesn't re-hit them. Promote a repeated
gotcha to a hard rule in `AGENTS.md`.

- **[2026-12-01] Governance prose does not measurably change a strong model's behavior — the gates do** — ran a real-agent A/B: the template vs a no-docs control vs superpowers vs gstack, on the local model polystrata/tiel-coder. Output quality and concrete bug-fix/verification behavior were identical (ceiling) across all four; the only thing that differed (ask-vs-proceed on an ambiguous task) was non-deterministic the same way with and without docs.
  - **Category:** behavior
  - **Fix/lesson:** For a strong model, the template's hard-rules prose is redundant — the model already behaves the way the rules describe (the star repos are in its training data). The template's real leverage is its **enforced gates** (pre-commit / CI blocking forgotten doc updates, fact-ownership, line caps), not the memory of the rules. Design and sell the template around enforcement, and treat any "docs changed behavior" claim as unproven until tested against a no-docs control on the *same* model.
  - **Verify:** Empirically, in `E:/tmp/pf_test/experiment/FINDINGS.md` — quality 100/100 for hybrid (n=6) and control (n=3); behavioral Part A 100% correct+verified for all four; Part B ask/proceed split present in control's 3 runs (ask / proceed / both), so it is not a stable doc effect.

- **[2026-12-01] Fold Spec Kit's structure into the governance layer — constitution + trigger chain + event-anchored gates; skip the generic checkpoint** — Pulled from github/spec-kit: the constitution (a versioned law file that supersedes all other practices), the clarify -> plan -> implement -> converge -> review trigger chain with per-step handoffs, and the .specify/extensions.yml before_*/after_* hook registry.
  - **Category:** process
  - **Fix:** Kept agents-md's skills as the structure (validated: this model respects explicit plans) and added (1) a constitution framing on AGENTS.md with version + amendment governance, (2) a top-level Trigger chain so the sequence and handoffs are explicit instead of a flat rule list, and (3) an opt-in `.agents/extensions.yml` where a project registers event-scoped enforcement gates (pre-populated with zero hooks). Deliberately did NOT add a generic scope-checkpoint / drift-detector skill: the drift spike showed 0/9 drift, so a generic checkpoint adds nothing for this model.
  - **Verify:** git diff on AGENTS.md/.skills; the registry parses as empty YAML; gates remain the only enforcement.

- **[2026-12-01] Fold 100x-engineer-skill's enforceable ideas into the governance layer — evidence-based done, separate-model review, planted-defect checks, data-vs-orders authority, command-chain guardrails; keep it harness-agnostic** — Cloned github/DeadInternetStudios/100x-engineer-skill into `reference/03-skills/` (read-only, not copied). 100x is a feature-verification workflow (bounded model checking, second-model review, evidence-based "done"), not governance — so only the enforceable structure was pulled; the machinery (CLI, six-question spec, polish/visuals) was left out. Folded into AGENTS.md hard rules + `.skills/`: evidence-based completion (each ask closed by *where the evidence is*), a separate review pass (different model when available, else a human) in rounds, "a check that never failed proves nothing", data-vs-orders authority (prompt-injection resistance), and guardrails that live in the command chain not the model's memory. The second-model idea degrades to a subagent review pass on a local-only box — it buys process independence (fresh context, builder can't self-attest) more than model independence.
  - **Category:** behavior
  - **Fix:** Added 4 hard rules ("a check that never failed proves nothing", data-vs-orders authority, encode-lessons-in-structure, stale-coverage backstop) and extended 3 (evidence-based done, separate-model review, command-chain guardrails); operationalized them in the verification / review / brainstorming / destructive-command-guardrails skills.
  - **Verify:** check-docs.py PASS (exit 0); list-placeholders.py prints nothing; the reference clone is present in `reference/03-skills/100x-engineer-skill`.

- **[2026-12-01] Fold the "how to verify" gap from 100x in too — six-question spec as a discipline, not a checker** — re-examined the 100x fold-in and caught a line I'd drawn too cleanly. I had left 100x's six-question spec (state / transitions / preconditions / postconditions / invariants / liveness) out as "machinery", but it is not machinery: it is a harness-agnostic *how* for the rule agents-md already states ("verify the riskiest part") but never fills in — how you pick and state what to verify. The one thing that genuinely stays out is the deterministic bounded-model checker (`property-checker.mjs`): it exhaustively enumerates every reachable state, which a subagent cannot do (it can only sample/review) and which needs the logic pulled into pure functions with a small state space. Everything else is foldable. The second-model review I'd separately called "not available locally" is a subagent — a subagent can run a different model, so it buys both process and model independence; retracted. Folded: (1) hard rule "state the riskiest part before you build it" on AGENTS.md, (2) Part 1b in `.skills/planning.md` with the six properties, (3) new `.skills/must-not-break.md` operationalizing it (name the one thing, pull to a pure function, assert each promise, show the check can go red by seeding one defect, fix the cause not the check, record with numbers), (4) `review-before-landing.md` constraint 6 now names the subagent as the separate pass.
  - **Category:** process
  - **Fix:** The governance layer says *what* to enforce (verify the riskiest part, prove the check can fail) but not *how* — the six-question spec closes that gap without importing any tooling. Keep the line at "harness-locked / not-subagent-replaceable machinery", not at "governance vs not".
  - **Verify:** check-docs.py PASS (exit 0); no `<...>` leakage; `must-not-break.md` referenced from AGENTS.md + planning.md; the six questions present in planning Part 1b.

- **[2026-12-10] Zero-friction adoption: prompts locate themselves, and BOOTSTRAP.md embeds every file** — the two adopt prompts required a human to fill `[TEMPLATE_REPO_PATH]`/`[TARGET_REPO_PATH]` and to already have a clone, so "just paste it" never actually worked. Every adopt prompt now fixes the template source to the public URL, derives the target from `git rev-parse --show-toplevel`, discovers source dirs and the build command from the repo, and installs + exercises the hook without asking anything. Added `BOOTSTRAP.md` (generated by `scripts/build-bootstrap.py` from ADOPT.md + the live files) for LLMs with no network or no `git`, with `.github/workflows/bootstrap-check.yml` failing CI if it drifts.
  - **Category:** process
  - **Fix:** Also generalised the fact-ownership gate: any bolded span ending in `:` is a structural label, not a fact. Migrating content-indexer hit the old gap (a `**Problem:**` sub-bullet repeated across LESSONS entries read as one fact with two owners), and the adopter's workaround was to patch the gate instead of the docs — exactly the failure the gate exists to prevent. `tests/test_check_docs.py` locks both behaviours in (a restated fact still fails; repeated labels pass).
  - **Verify:** `python3 -m unittest discover -s tests` → 3 passed; `check-docs.py` PASS on the template docs; `build-bootstrap.py --check` OK; BOOTSTRAP.md embeds all 21 files with fences longer than any fence in their content.

- **[2026-12-19] Plans embed the governing skill/rule at each step, not rely on recall** — an executor starting cold forgets which hard rules and `.skills/` files apply to a step, so the plan itself has to carry them. Added Part 1 item 11 to `.skills/planning.md` (quote the governing rule/skill inline in every step where it applies, not just a link), a Part 3 rejection criterion for omitting one, and named the requirement in the `AGENTS.md` "Plan before you build" hard rule; regenerated `BOOTSTRAP.md`.
  - **Category:** process
  - **Fix:** The plan contract (`.skills/planning.md`) owns the detail; `AGENTS.md` and `.skills/README.md` point to it without restating it.
  - **Verify:** `python3 scripts/build-bootstrap.py --check` OK; `python3 scripts/check-docs.py` PASS; `python3 -m unittest discover -s tests` passed.

- **[2026-12-20] A mid-slice "continue" is not landing acceptance; one branch per slice** — treated an earlier "continue" as approval to land instead of waiting for the slice to be complete. Correct workflow: branch per slice/feature from `main`, finish and review on that branch, merge to `main` once the slice is done, then branch fresh from `main` for the next slice.
  - **Category:** process
  - **Fix:** Added constraint 7 to `.skills/review-before-landing.md` and updated the `.skills/README.md` index line; `AGENTS.md` already points at that skill for landing.
  - **Verify:** `python3 scripts/build-bootstrap.py --check` OK; `python3 scripts/check-docs.py` PASS; `python3 -m unittest discover -s tests` passed.

- **[YYYY-MM-DD] [title]** — [the problem, the discovery, and the resolution].
  - **Category:** [toolchain | API | behavior | geometry | process]
  - **Fix:** [what actually worked]
  - **Verify:** [how you confirmed it]

<!-- Keep entries terse but self-contained: the reader shouldn't need the chat to understand them. -->
