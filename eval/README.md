# eval/ — does the governance template actually change agent behavior?

`promptfooconfig.yaml` runs an empirical check on the one claim that matters:

> Adding these docs changes the agent's output in the way the rules intend.

This is the method that validated the design in *"Lessons Outlive Their Failures"*
(arXiv:2610.32578) — replay a task **with** the rule and **without** it, and measure
whether the rule changes the outcome. We are not building that harness ourselves;
[promptfoo](https://promptfoo.dev) (27k+ stars, actively maintained) already is one.

## What it measures

- **GATED test** — the task *with* the governance rules. The plan must contain every
  section the rules demand. If this fails, the rules aren't changing behavior.
- **CONTROL** — the same task *without* the rules (informational: its assertion always
  passes, so it never gates). Its output is the baseline.
- **The delta** between them is the proof. Compare the two outputs: the treatment should be
  a richer, rule-following plan while the control is thinner. If they look the same, the
  rules aren't changing behavior.

## Prerequisites

- Node 18+ and promptfoo: `npm install -g promptfoo` (or `npx promptfoo`).
- A provider and its API key. Edit the `id:` line at the top of `promptfooconfig.yaml` to
  your provider/model (e.g. `anthropic:claude-sonnet-5-1`, `openai:gpt-4o-mini`,
  `opencode:sdk`). Authenticate with your provider's normal key env var — `ANTHROPIC_API_KEY`,
  `OPENAI_API_KEY`, etc. — or a CI secret. promptfoo does not substitute env vars into the
  provider id, so the id lives in the config, not the environment.

## Run it

```bash
cd eval
promptfoo eval -c promptfooconfig.yaml --no-cache --repeat 3
```

- `--no-cache` — a cached response would hide a regression.
- `--repeat 3` — measure non-determinism. A rule that only helps ~50% of the time means
  the rule or the task is ambiguous; fix the instruction rather than adding retries.

Read the summary: the gated test should pass, and the two outputs should differ — the
treatment a rule-following plan, the control thinner. Seeing the treatment actually produce
the sections the control skips is the evidence.

## The rules are inline on purpose

The gated test injects the rules into the prompt (the portable, provider-agnostic way to
A/B test instruction content). They mirror `AGENTS.md`'s hard rules — **keep them in sync
when you change the rules.**

## Faithful variant (agent reads AGENTS.md from disk)

Injecting the prompt tests whether the *content* changes behavior. To test the real
file-reading path, use a coding-agent provider pointed at this repo, so the agent loads
`AGENTS.md` and `.skills/` itself:

```yaml
providers:
  - id: opencode:sdk
    config:
      working_dir: ..          # this template repo
      copy_working_dir: true   # fresh clone per run
      append_allowed_tools: ['Read', 'Grep', 'Glob']
```

Give it the same task and the same assertions. This is closer to production; it costs more
and needs a real agent SDK. The injection version above is the cheap, portable default.

## Adapt this for a target repo

In a repo that has adopted the template, point `working_dir` at that repo and change the
task + assertions to that repo's governance expectations. The shape — gated treatment vs.
informational control, run with `--repeat` — is the reusable part.

## CI

`.github/workflows/eval-governance.yml` runs this on demand (and weekly), gated on a
provider secret so it does not cost credits on every push. Wire your provider's key in as
the `PROVIDER_API_KEY` repo secret. The model lives in `promptfooconfig.yaml` — change the
`id:` line there to match the provider whose key you set.
