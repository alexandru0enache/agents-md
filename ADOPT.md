# ADOPT.md — prompt to install the template in another repo

This file is a **self-contained prompt**. Copy everything below the rule line, replace the two
`[PLACEHOLDER]` placeholders with the real paths, and paste it to an agent (Claude, Codex, Cursor,
OpenCode, …) that has write access to the target repo. It is intentionally verbose so the agent
doesn't have to guess.

This file itself is **not** part of the governance system and is **not** copied into target repos.

---

**Copy from here down:**

---

You are installing an LLM-agent governance system into a target repository.

- **Template source (read-only):** `[TEMPLATE_REPO_PATH]`
- **Target repo (write here):** `[TARGET_REPO_PATH]`

The system is a lean, repo-agnostic governance model: one root `AGENTS.md` (hard rules + the one
governance rule), two living docs (`docs/REPO_STATE.md`, `docs/LESSONS.md`), a `.skills/` folder of
plain-Markdown behavior skills, and a set of **mechanical gates** (a pre-commit hook + CI backstop)
that enforce three rules by blocking commits instead of relying on the model to remember.

## 1. Copy the files

From `[TEMPLATE_REPO_PATH]`, copy into the target repo root:

- `AGENTS.md`
- `.agents/extensions.yml`
- `README.md`
- `scripts/check_docs.sh`, `scripts/check-docs.py`, `scripts/check_file_size.sh`, `scripts/list-placeholders.py`
- `.githooks/pre-commit`
- `.github/workflows/docs-check.yml`
- `.skills/` (whole folder)
- `adr/TEMPLATE.md`
- `docs/` (whole folder)

These include **dotfiles / dot-dirs** (`.githooks`, `.github`, `.skills`, `.agents`). Copy the
dotted names explicitly (e.g. `cp -a` / `rsync -a`); a plain `cp src/* dst/` skips them. If
`.githooks/pre-commit` is missing, the local gate silently does not run — only the CI backstop
remains. **Do not copy `reference/`** (64 MB of borrowed clones).

Preserve the existing `.git`. Do not overwrite files that already exist with the same name unless
the user asks — place the template alongside, or ask first.

## 2. Fill in the template

Run `scripts/list-placeholders.py` from the target repo root — it prints a `file:line` list of every
fill-in. Then:

1. **Fill every listed placeholder** in `AGENTS.md` and `docs/` with a real project value, derived from
   the repo (source path, build command, milestone names, toolchain versions) — don't invent values.
2. **Delete the template-meta** (guidance, not fill-ins; it still contains the literal `[PLACEHOLDER]`):
   the top notice blockquote in `AGENTS.md`, the "Before first use" section, the "Setup verification"
   checklist, the "Template note" blockquotes in `docs/`, and the format scaffold at the bottom of
   `docs/LESSONS.md`.
3. Point `DOC_GATE_TRIGGER_DIRS` (in `scripts/check_docs.sh`) to THIS repo's real source dirs.
4. (Optional) Set `MAX_LINES_PER_FILE` in `scripts/check_file_size.sh` to this repo's line cap.
5. Fill `docs/REPO_STATE.md` with the current state; add the first real `docs/LESSONS.md` entry.
6. **Re-run `scripts/list-placeholders.py`** — it must print nothing (exit 0). If it lists something,
   fill it or delete it as template-meta, then re-run.

## 3. Install the hook

From the target repo root:

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
```

## 4. Verify (before telling the user it's done)

Run all three gates for real and show the output:

```bash
# syntax of every script
bash -n scripts/check_docs.sh && bash -n scripts/check_file_size.sh && bash -n .githooks/pre-commit
python3 -m py_compile scripts/check-docs.py

# size gate: a 401-line source file is blocked, a 400-line one passes
mkdir -p _adopt_check/src
seq 1 401 > _adopt_check/src/over.py
seq 1 400 > _adopt_check/src/ok.py
printf '%s\n' _adopt_check/src/over.py | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "exit=$? (expect 1)"
printf '%s\n' _adopt_check/src/ok.py  | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "exit=$? (expect 0)"
rm -rf _adopt_check
```

Then exercise the hook end-to-end in a throwaway clone of the target repo (or just confirm the
three scenarios behave): a code-only commit is **blocked**; a code+governance-doc commit **passes**;
a commit restating a fact in two governance docs is **blocked**; a 400-line file **passes** and a
401-line file is **blocked**.

Confirm:

- No `[PLACEHOLDER]` placeholders remain in `AGENTS.md` or `docs/`.
- No `<!-- ... -->` guidance comments remain.
- `git config core.hooksPath` points at `.githooks`.
- The gates actually fire (run a code-only commit and confirm it's blocked).

## 5. Report

Tell the user: what was installed, the paths you filled in, the `DOC_GATE_TRIGGER_DIRS` and
`MAX_LINES_PER_FILE` values you set, and the observed gate test output. Flag anything you couldn't
determine (e.g. the real source layout) and ask.

---

**Stop copying here.**
