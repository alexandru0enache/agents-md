# ADOPT-MIGRATE.md — prompt to replace stale agentic docs in a target repo

This file is a **self-contained prompt**. Copy everything below the rule line, replace the two
`[PLACEHOLDER]` placeholders with the real paths, and paste it to an agent (Claude, Codex, Cursor,
OpenCode, …) that has write access to the target repo. It is intentionally verbose because migrating
over existing docs is where content gets silently lost.

This file itself is **not** part of the governance system and is **not** copied into target repos.

---

**Copy from here down:**

---

You are replacing the **stale / outdated agentic-doc governance** in a target repository with a lean,
mechanically-enforced system. The target repo already has some agent instructions (e.g. `AGENTS.md`,
`CLAUDE.md`, `.cursor/rules.md`, `.cursorrules`, `CONTRIBUTING.md`, `CONVENTIONS.md`, a
`.github/CLAUDE.md`, …) that are out of date. Do **not** append to them or leave duplicates —
**supersede** them.

- **Template source (read-only):** `[TEMPLATE_REPO_PATH]`
- **Target repo (write here):** `[TARGET_REPO_PATH]`

## 0. Discover what's there (read-only)

Inventory every existing agent / governance doc in the target repo **before** touching anything:

- Common names: `AGENTS.md`, `AGENT.md`, `CLAUDE.md`, `.cursor/rules.md`, `.cursorrules`,
  `CONTRIBUTING.md`, `CONVENTIONS.md`, `DOCS.md`, and any `*.md` under `.github/` or `docs/` that
  instructs an agent.
- For each, note (a) which rules / conventions are still **valid** for this repo (build command,
  source layout, naming conventions, toolchain), and (b) which are **stale** (outdated, contradictory,
  or generic boilerplate).
- **Report this inventory back to the user before you change anything.**

## 1. Install the new system

From `[TEMPLATE_REPO_PATH]`, copy into the target repo root:

- `AGENTS.md`
- `.agents/extensions.yml`
- `README.md`
- `scripts/check_docs.sh`, `scripts/check-docs.py`, `scripts/check_file_size.sh`,
  `scripts/list-placeholders.py`
- `.githooks/pre-commit`
- `.github/workflows/docs-check.yml`
- `.skills/` (whole folder)
- `adr/TEMPLATE.md`
- `docs/` (whole folder)

These include **dotfiles / dot-dirs** (`.githooks`, `.github`, `.skills`, `.agents`). Copy the
dotted names explicitly (e.g. `cp -a` / `rsync -a`); a plain `cp src/* dst/` skips them. Preserve the
existing `.git`. Do not overwrite files that already exist with the same name unless asked — place the
template alongside, or ask first.

## 2. Supersede the stale docs

- The new `AGENTS.md` is now the single source of truth. **Replace** the stale `AGENTS.md` (and any
  other doc that duplicates governance — e.g. a stale `CLAUDE.md` / `.cursorrules` / a governance
  section of `CONTRIBUTING.md`) — don't leave both.
- If the team or a tool still reads a specific file (e.g. `CLAUDE.md` for Cursor/Claude), either
  replace its contents with the new system or add a one-line pointer to `AGENTS.md`. **Ask the user
  which they prefer** — don't silently drop it.
- Keep repo-specific **non-governance** content that is still valid (getting-started, API notes,
  non-agent contribution rules) — relocate it somewhere sensible, don't delete it.

## 3. Migrate the still-valid repo facts

Pull the valid facts you found in step 0 into the new template's slots:

- `AGENTS.md` → "Where things live": set the real source path(s). Fill in the `## Build` command.
- `scripts/check_docs.sh` → set `DOC_GATE_TRIGGER_DIRS` to **this repo's** real source dirs. The gate
  is useless if it still points at the template's dirs.
- `scripts/check_file_size.sh` → optionally set `MAX_LINES_PER_FILE` to this repo's line cap.
- `docs/REPO_STATE.md` → replace the skeleton with the current state (derive from the repo + the
  stale docs' still-valid parts).
- `docs/LESSONS.md` → add the first real entry capturing what was stale and why it was replaced.
- Fill every other `[PLACEHOLDER]` — run `scripts/list-placeholders.py` for the complete
  `file:line` list; **derive values from the repo, don't invent them.**

## 4. Delete the template-meta

Delete the template's setup meta — it is guidance, not project content, and it still contains the
literal word `[PLACEHOLDER]`: the top notice blockquote in `AGENTS.md`, the "Before first use"
section, the "Setup verification" checklist, the "Template note" blockquotes in `docs/`, and the
format scaffold at the bottom of `docs/LESSONS.md`.

## 5. Install the hook

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
```

## 6. Verify

```bash
bash -n scripts/check_docs.sh && bash -n scripts/check_file_size.sh && bash -n .githooks/pre-commit
python3 -m py_compile scripts/check-docs.py scripts/list-placeholders.py

# size gate: a 401-line source file is blocked, a 400-line one passes
mkdir -p _adopt_check/src
seq 1 401 > _adopt_check/src/over.py
seq 1 400 > _adopt_check/src/ok.py
printf '%s\n' _adopt_check/src/over.py | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "exit=$? (expect 1)"
printf '%s\n' _adopt_check/src/ok.py  | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "exit=$? (expect 0)"
rm -rf _adopt_check
```

Then confirm: `scripts/list-placeholders.py` prints nothing (exit 0); `DOC_GATE_TRIGGER_DIRS` matches
the repo's source layout; the hook fires on a code-only commit.

## 7. Report

Tell the user: what was installed; the stale docs you superseded and what you did with each (replaced /
pointed to `AGENTS.md` / kept and where); the repo facts you migrated (source path, build command,
`DOC_GATE_TRIGGER_DIRS`, `MAX_LINES_PER_FILE`); **what you discarded** from the stale docs (so nothing
important is silently lost); and the gate test output. Flag anything you couldn't determine and ask.

---

**Stop copying here.**
