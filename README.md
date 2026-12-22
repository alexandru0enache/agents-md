# [PROJECT NAME] — agent governance template

A repo-agnostic **AGENTS.md governance system** collapsed to a single source of truth:

- **`AGENTS.md`** — the one file agents read first. Hard rules + the one governance rule.
- **`docs/REPO_STATE.md`** — living state: where we are, conventions, milestones, toolchain.
- **`docs/LESSONS.md`** — chronological gotcha log.
- **`.skills/`** — behavior skills (plain Markdown, read-before-act, portable across harnesses).
- **`adr/`** — Architecture Decision Records for hard-to-reverse choices (language, tooling, architecture): decide early at repo start, record the why, and gate any new language/framework behind one.
- **`scripts/check_docs.sh`** + **`scripts/check-docs.py`** + **`scripts/check_file_size.sh`** +
  **`scripts/check_plan_brief.py`** + **`.githooks/pre-commit`** + **`.github/workflows/docs-check.yml`** — the gates (pre-commit + CI backstop).
- **`scripts/list-placeholders.py`** — setup tool: lists every unfilled `[PLACEHOLDER]` with
  `file:line` so adopting a repo can fill them deterministically (re-run until it prints nothing).
- **`eval/`** — empirical check that the docs actually change agent behavior (promptfoo A/B: with
  vs. without the rules). A dev/meta tool for this template, not part of the copied system — adapt
  it in a target repo to test that repo's own governance.

Four gates, all enforced: a code change must also update a governance doc (`check_docs.sh`), no
fact may be restated in more than one governance doc (`check-docs.py`), no source file may
exceed a line cap (`check_file_size.sh`), and a source change on a feature branch needs an
owner-approved slice brief (`check_plan_brief.py`). It keeps docs and code tidy **by enforcement, not by
memory**: the hook blocks the commit when a rule is broken, so the agent doesn't have to remember.

> This repo is a **generic template**. The mechanism is reusable; the values are placeholders
> (`[PLACEHOLDER]`) to fill in. A backed-up copy of the original filled-in project template lives in
> [`reference/_backup-original/`](reference/_backup-original/).

## To adopt this in a new repo

Paste one file into an LLM that can write files, opened in the target repo. There is nothing to edit
and nothing to fill in — the prompt fetches the template itself, derives the project values from the
repo, installs the hook, and runs the gates.

| Situation | Paste |
|---|---|
| Repo has no agent docs yet | [`ADOPT.md`](ADOPT.md) |
| Repo has stale agent docs to replace | [`ADOPT-MIGRATE.md`](ADOPT-MIGRATE.md) |
| LLM has no network / no `git` | [`BOOTSTRAP.md`](BOOTSTRAP.md) — same prompt, every file embedded |

`BOOTSTRAP.md` is generated (`python3 scripts/build-bootstrap.py`) from `ADOPT.md` plus the system
files; CI fails if it drifts. All three prompts are strict about two things: **do not copy
`reference/`** (a ~64 MB library of borrowed clones), and **do not edit `scripts/check-docs.py` to
make the gate pass** — fix the docs instead.

## Reference library

> **⚠️ `reference/` is NOT the template — do not copy it or fill in its `<...>` placeholders.**
> Those are borrowed copies of other projects (read them, borrow the pattern, don't merge them).
> **Your template is at the repo root** (`AGENTS.md`, `docs/`, `.skills/`, `adr/`, `scripts/`),
> and its placeholders use `[PLACEHOLDER]` — deliberately different from the `<...>` in `reference/`.
