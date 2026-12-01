# Skill: Destructive Command Guardrails

## When to use
Before running any destructive or hard-to-undo command: `rm -rf`, `DROP TABLE`, `git push --force`
(or `--hard`), `git reset --hard`, `kubectl delete`, wiping a shared machine, deleting/formatting
files, or anything touching production. Triggered by "be careful", "careful mode", "prod mode", or
"safety mode".

## The behavior (hard constraints)
1. **Pause and enumerate.** Before running it, state what the command will destroy and whether the
   effect is reversible. If you cannot confirm it is safe and reversible, stop and ask.
2. **Warn before acting.** For destructive commands, confirm the target and the blast radius.
   Prefer the narrowest command that does the job (path-scoped, not a wildcard over everything).
3. **Never widen permissions.** Do not loosen a sandbox, grant broader access, or bypass a guard to
   make the command run. Escalation is a human decision, not something you grant yourself.
4. **Override is the human's call.** If the user explicitly authorizes a destructive command,
   restate exactly what you are about to run, then execute it.
5. **For sensitive operations, the guardrail is the command, not the memory.** Anything that reaches
   outside the project — install, deploy, credentials, a global/package install — starts only on
   explicit owner order. Tell the owner the exact command and let a self-checking command chain
   enforce it (e.g. a pinned release that stops itself before it runs when the checksum differs);
   never pipe a download into a shell or run the check for the owner.

## What does NOT count as safe
- A command that "probably" only touches one thing.
- Deleting without a backup or a restore path.
- Force-pushing without confirming the remote state you are about to overwrite.
