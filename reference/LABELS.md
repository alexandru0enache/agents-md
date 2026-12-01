# Reference Library — what each folder is

Shallow clones (`--depth 1`) of the repos discussed. **64 MB total.**
They are *copies to read and borrow from* — not installed. GitHub is the source you copied from; nothing here is fetched live.

> **⚠️ BORROWED COPIES — DO NOT FILL THESE IN.** These are shallow clones of other projects,
> kept to read and borrow patterns from. They are **not** this template and must **not** be
> copied into your project or have their placeholders filled in. Their placeholders use `<...>`
> (deliberately different from this template's `[PLACEHOLDER]`), so if you see `<...>` you are
> looking at a borrowed copy, not your template. **Your template is at the repo root**
> (`AGENTS.md`, `docs/`, `.skills/`, `adr/`, `scripts/`). What each folder below is:

Organized by **layer** (the reason they look different):

- `01-format/` — a **file convention** (plain Markdown, no required fields). *Where* instructions live + *which tools read them*.
- `02-templates/` — **docs/scaffolds** you copy into a project. The *content*: rules, structure, governance.
- `03-skills/` — **installable skills** (`SKILL.md` + session hook). *Behavior* the agent auto-invokes.
- `04-synthesis/` — **software + hardware** combined into one framework.
- `05-hardware-tooling/` — **packages** that connect an agent to physical hardware.

---

## 01-format — the file standard

- **`agents.md-standard/`** → `github.com/agentsmd/agents.md`
  The open **AGENTS.md standard** itself (a repo/site, MIT). Not something you install — it's the convention: a short Markdown file at repo root that agents read. Copy its *idea* (lean root file, detail in `docs/`), not its Next.js website files.

## 02-templates — docs/scaffolds (copy these in)

- **`sukitly-agentic-docs-templates/`** → `github.com/Sukitly/agentic-docs-templates`
  Language/framework-agnostic docs-driven template. Best match to "keep docs current": read-docs-first, single-fact ownership, admission/budget/freeze rules so STATE/decision logs don't decay.
- **`kwen-agentic-os/`** → `github.com/KbWen/agentic-os`
  Evidence-gated plan→build→review→test→ship workflow. Has a **git-hook + CI validator** that fails a skipped phase / missing evidence. Closest to "mechanical enforcement" — see your own `check_docs.sh`.
- **`diew-living-docs/`** → `github.com/Diew/living-docs`
  Three layers (session context / project knowledge / a **governance registry** that says which file owns which rule) + `STUBBORN_FACT` flagging for intentional quirks.
- **`ssheld-agent-vault/`** → `github.com/ssheld/agent-vault`
  Per-project `agent-vault/` folder: shared rules, handoffs, open questions, plan, coding standards, sync scripts. Good for "preserve context between sessions."
- **`robertsolves-agent-project-template/`** → `github.com/robertsolves/agent-project-template`
  Agents log **bugs / TODOs / changelog** in dedicated files; write-only changelog via a script; per-folder AGENTS.md. Practical, minimal.

## 03-skills — installable behavior

- **`obra-superpowers/`** → `github.com/obra/superpowers`  ⭐ the main one
  Composable skills + a session-start hook: brainstorming, TDD, systematic debugging, writing/executing plans, subagent-driven dev, verification-before-completion. Installs per-host (Claude Code plugin, Cursor, Codex, OpenCode…). This is *behavior*, not docs.
- **`brunofbloq-embedded-agent-skills/`** → `github.com/brunofbloq/embedded-agent-skills`
  Embedded-specific skills (architect / developer / qa) with on-device verification + HIL. The hardware counterpart to superpowers.
- **`100x-engineer-skill/`** → `github.com/DeadInternetStudios/100x-engineer-skill`
  A feature-verification workflow ("solve the last 10%"): split work into small blocks, state six properties per block, bounded-check each, second-model review, evidence-based "done", and a git-tracked `verify/ledger.tsv` that goes stale when the covered code changes. Governance-*adjacent* — the enforceable ideas (evidence-based done, separate-model review, planted-defect checks, data-vs-orders authority, command-chain guardrails) were folded into this template's `AGENTS.md`/`.skills/`; the CLI, six-question spec and polish/visuals were left out. Read-only borrow, not copied.

## 04-synthesis — software + hardware combined

- **`agile-v-agentic-agile-v/`** → `github.com/Agile-V/agentic_agile_v` (+ paper `arxiv.org/abs/2605.20456`)
  The closest thing to "combine software + hardware." Risk-adaptive gates **R0–R3** (R3 = firmware/hardware/safety → independent verification, simulation/formal/HIL, sign-off + release gate) and a **Minimum Input Artifact Model** split software-vs-firmware. It's a framework/scaffold; its enforcement is still early (OpenHands integration, MVP).

## 05-hardware-tooling — packages (install, don't copy)

- **`agentic-hil-agentic-hil/`** → `github.com/agentic-hil/agentic-hil`  ⭐
  "Hardware as the gate." MCP tools + pytest plugin: build → flash → stimulate → observe → fix on a real board, with safety policy. Install via PyPI, not a copy.
- **`hp-8472-hardci/`** → `github.com/hp-8472/hardci`
  Same idea, different angle: policy-gated MCP tools + pytest for probing/flashing/stimulating real hardware. Install via PyPI.

---

## How to use this library

- **Read first.** Skim `02-templates/` + `03-skills/obra-superpowers/` to see the finished versions of what you were reinventing.
- **Borrow, don't merge.** Copy the *pattern* you like (e.g. superpowers' workflow, kwen's validator, agile-v's risk ladder) into your own template — don't try to stitch all 11 together.
- **Update a clone:** `git -C reference/02-templates/kwen-agentic-os pull --ff-only`
- **Strip to a static copy** (remove version control inside a folder): `rm -rf reference/<dir>/.git`
- **Your own original piece** (the pre-commit + CI docs gate that actually blocks) stays in the repo root — it's stronger than anything here.

## Not copied (installed instead, when you need them)

- `agents.md` standard → just add the file to your repo (see `01-format`).
- `superpowers` → install as a plugin into your agent's config.
- `agentic-hil` / `hardci` → `pip install` / `npx` as dependencies.
