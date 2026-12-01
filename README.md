# [PROJECT NAME] — agent governance template

A repo-agnostic **AGENTS.md governance system** collapsed to a single source of truth:

- **`AGENTS.md`** — the one file agents read first. Hard rules + the one governance rule.
- **`docs/REPO_STATE.md`** — living state: where we are, conventions, milestones, toolchain.
- **`docs/LESSONS.md`** — chronological gotcha log.
- **`.skills/`** — behavior skills (plain Markdown, read-before-act, portable across harnesses).
- **`adr/`** — Architecture Decision Records for hard-to-reverse choices (language, tooling, architecture): decide early at repo start, record the why, and gate any new language/framework behind one.
- **`scripts/check_docs.sh`** + **`scripts/check-docs.py`** + **`scripts/check_file_size.sh`** +
  **`.githooks/pre-commit`** + **`.github/workflows/docs-check.yml`** — the gate (pre-commit + CI backstop).
- **`scripts/list-placeholders.py`** — setup tool: lists every unfilled `[PLACEHOLDER]` with
  `file:line` so adopting a repo can fill them deterministically (re-run until it prints nothing).
- **`eval/`** — empirical check that the docs actually change agent behavior (promptfoo A/B: with
  vs. without the rules). A dev/meta tool for this template, not part of the copied system — adapt
  it in a target repo to test that repo's own governance.

Three gates, all enforced: a code change must also update a governance doc (`check_docs.sh`), no
fact may be restated in more than one governance doc (`check-docs.py`), and no source file may
exceed a line cap (`check_file_size.sh`). It keeps docs and code tidy **by enforcement, not by
memory**: the hook blocks the commit when a rule is broken, so the agent doesn't have to remember.

> This repo is a **generic template**. The mechanism is reusable; the values are placeholders
> (`[PLACEHOLDER]`) to fill in. A backed-up copy of the original filled-in project template lives in
> [`reference/_backup-original/`](reference/_backup-original/).

## To adopt this in a new repo

1. Copy `AGENTS.md`, `.agents/extensions.yml`, `scripts/check_docs.sh`, `scripts/check-docs.py`,
   `scripts/check_file_size.sh`, `.githooks/pre-commit`, `.github/workflows/docs-check.yml`,
   `.skills/`, `adr/TEMPLATE.md`, and `docs/` into the repo.
2. Replace every `[PLACEHOLDER]` in `AGENTS.md` and the docs with project-specific values; delete every
   `<!-- ... -->` guidance comment.
3. Point `DOC_GATE_TRIGGER_DIRS` (in `scripts/check_docs.sh`) at this repo's real source dirs.
4. (Optional) Set `MAX_LINES_PER_FILE` in `scripts/check_file_size.sh` to this repo's line cap.
5. Install the docs gate hook, from the repo root: `git config core.hooksPath .githooks`.
6. Fill in `docs/REPO_STATE.md` with the current state.

> **Gotchas when copying by hand:**
> - These are **dotfiles / dot-dirs** (`.githooks`, `.github`, `.skills`, `.agents`) — a naive
>   `cp src/* dst/` or a file-manager copy **skips them**. Copy the dotted names explicitly, or use
>   `cp -a` / `rsync -a`. If `.githooks/pre-commit` is missing, the local gate silently does not run
>   (only the CI backstop remains).
> - **Do not copy `reference/`** — it is a ~64 MB library of borrowed clones, not part of the system.
> - It is **not zero-config**: steps 2–6 are required, or the gate blocks commits (e.g. a stale
>   `DOC_GATE_TRIGGER_DIRS`) or the hooks do not run.

## Reference library

> **⚠️ `reference/` is NOT the template — do not copy it or fill in its `<...>` placeholders.**
> Those are borrowed copies of other projects (read them, borrow the pattern, don't merge them).
> **Your template is at the repo root** (`AGENTS.md`, `docs/`, `.skills/`, `adr/`, `scripts/`),
> and its placeholders use `[PLACEHOLDER]` — deliberately different from the `<...>` in `reference/`.
