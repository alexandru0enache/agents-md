# ADOPT-MIGRATE.md — zero-setup prompt to replace stale agent docs in a repo

**How to use:** open the repo whose agent docs are stale, paste this entire file into an LLM that can
read and write files. Nothing to edit, no path to fill in. It replaces the old agent/governance docs
with this system and folds in whatever is still true.

If the LLM has no network access, use [`BOOTSTRAP.md`](BOOTSTRAP.md) with the migration notes below.

This file itself is **not** part of the governance system and is **not** copied into target repos.

---

You are replacing a repository's existing agent-instruction / governance docs with a lean,
mechanically-enforced system. Migration is where content gets silently lost, so inventory before you
delete and report what you discarded.

**Template source (public, read-only):** `https://github.com/alexandru0enache/agents-md`

## 1. Locate the target and fetch the template (never ask)

- Target repo root = `git rev-parse --show-toplevel`. If that fails, stop — a migration needs history
  to be reversible.
- Clone the template to a scratch dir outside the target:

```bash
gh repo clone alexandru0enache/agents-md "$TMPDIR/agents-md-bootstrap" -- --depth 1 \
  || git clone --depth 1 https://github.com/alexandru0enache/agents-md "$TMPDIR/agents-md-bootstrap" \
  || ( mkdir -p "$TMPDIR/agents-md-bootstrap" && \
       curl -fsSL https://codeload.github.com/alexandru0enache/agents-md/tar.gz/refs/heads/main \
       | tar -xz -C "$TMPDIR/agents-md-bootstrap" --strip-components=1 )
```

Never copy the template's `reference/` directory.

## 2. Inventory the old docs (read-only first)

Find every agent/governance doc: `AGENTS.md`, `AGENT.md`, `CLAUDE.md`, `GEMINI.md`,
`.cursor/rules*`, `.cursorrules`, `.github/copilot-instructions.md`, `CONTRIBUTING.md`,
`CONVENTIONS.md`, and any whole directories that exist only to drive an agent (e.g. `.agent/`,
`.agentcortex/`, `.claude/`, `.codex/`, `.antigravity/`, `.agents/skills/`).

For each file record: (a) facts that are still true (build command, source layout, naming,
toolchain, milestones, open decisions) and (b) content that is stale. You will need this list for
step 6.

## 3. Install the system

Copy into the target repo root (dotted names explicitly — `cp -a` / `rsync -a` skips nothing):

- `AGENTS.md`, `.agents/extensions.yml`, `.skills/` (whole folder), `adr/TEMPLATE.md`, `docs/` (whole folder)
- `scripts/check_docs.sh`, `scripts/check-docs.py`, `scripts/check_file_size.sh`, `scripts/check_plan_brief.py`, `scripts/list-placeholders.py`
- `.githooks/pre-commit`, `.github/workflows/docs-check.yml`
- `README.md` — only if the target has none

## 4. Supersede the old docs (decide, don't ask)

- `AGENTS.md` becomes the single source of truth — **replace** the old one outright.
- Other tool-specific files that must keep existing (`CLAUDE.md`, `GEMINI.md`,
  `.github/copilot-instructions.md`, `.cursorrules`) — replace their contents with a one-line pointer
  to `AGENTS.md`. Don't delete them (tools read them); don't leave duplicated rules in them.
- Delete directories that exist only for the old agent system, once step 2 shows their content is
  either stale or already captured. Git history is the backup — **do not create a backup directory**.
- Keep non-governance project docs (`docs/plans/`, `docs/specs/`, `docs/BACKLOG.md`, `docs/HISTORY.md`,
  design notes) exactly where they are.

## 5. Migrate what is still true, then clean the template

Run `python3 scripts/list-placeholders.py` and fill each hit from the step-2 inventory and the repo
itself (source dirs via `git ls-files | cut -d/ -f1 | sort | uniq -c`, build command from
`pyproject.toml` / `package.json` / `Makefile`). Fold the old docs' still-valid sections into
`docs/REPO_STATE.md` (conventions, toolchain, milestones, open decisions) rather than losing them.

Set `DOC_GATE_TRIGGER_DIRS` in `scripts/check_docs.sh` to the repo's real source dirs. Leave
`MAX_LINES_PER_FILE` at `400`; list any existing files above it in `docs/REPO_STATE.md` as known
exceptions — do not raise the cap to make them pass.

Delete the template-meta (top notice blockquote in `AGENTS.md`, "Before first use", "Setup
verification", the "Template note" blockquotes, and the `docs/LESSONS.md` scaffold), then add a first
real `docs/LESSONS.md` entry describing what was superseded and why.

## 6. Install the hook and verify for real

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
bash -n scripts/check_docs.sh && bash -n scripts/check_file_size.sh && bash -n .githooks/pre-commit
python3 -m py_compile scripts/check-docs.py scripts/check_plan_brief.py scripts/list-placeholders.py
python3 scripts/list-placeholders.py; echo "expect: nothing, exit 0"
python3 scripts/check-docs.py; echo "expect: PASS, exit 0"
git diff --name-only | bash scripts/check_docs.sh; echo "expect: PASS (governance docs are in the set)"
```

Do **not** edit `scripts/check-docs.py` to make the gate pass — it already ignores bolded labels
ending in `:` (`**Problem:**`, `**Fix:**`), which is the usual false positive on migrated
`docs/LESSONS.md` entries. A reported violation means two docs really restate a fact: fix the docs.

## 7. Report

State: what was installed; each old doc and what you did with it (replaced / pointed to `AGENTS.md` /
deleted / kept); the repo facts you migrated (source path, build command, `DOC_GATE_TRIGGER_DIRS`);
**what you discarded** from the old docs (so nothing important is silently lost); and the observed
gate output. Leave the changes uncommitted for review unless the user asked you to commit.
