# Skill: Systematic Debugging

## When to use
Before fixing any bug, and especially after a fix does not work.

**Scope.** Limited to diagnosing and fixing the root cause. Investigate, don't patch broadly;
after 3 failed fixes, STOP and question the architecture rather than drifting into a rewrite.

## The behavior (hard constraints)
1. **Root cause before fix.** Investigate before patching. State the hypothesis, then find the
   actual cause — do not guess and patch.
2. **One variable at a time.** Change one thing, re-test, observe. Isolate, don't reshuffle.
3. **Reproduce first.** Confirm you can reproduce the failure, then confirm the fix removes it.
4. **3-failures tripwire.** After 3 failed fixes, STOP. Do not patch again. Question the
   architecture / mental model — you are likely solving the wrong problem.

## Evidence
Log what enters and exits each component boundary before proposing a fix, so the cause is
localized, not assumed.
