---
name: correct
description: Find the mistakes agents keep repeating in this project and make each one structurally impossible, rather than adding another note. Use for /correct, or whenever the user corrects a mistake that a rule already covered.
disable-model-invocation: true
---

Assume every future session is an agent that sees only the files it opens, copies the nearest example, and takes the shortest path. Change the project so a plausible-looking move is the right one.

1. **Find the classes.** Read recent commits and reverts, memory or feedback notes, handoffs, and `CLAUDE.md` or `AGENTS.md` rules. Group mistakes by cause. A class counts once it has happened twice. Cite each occurrence.
2. **Fix each class at the highest level that works.** Stop at the first level that holds:
   1. Remove it: one owner per piece of state, one supported way per task, a source of truth instead of hand-synced copies, delete old paths an agent would copy.
   2. Block it: a hook, script check or lint whose error names the file or command to use instead. If the bad pattern is already common, fail only when a change adds more.
   3. Test it: a test or verification step that fails when the behavior breaks. Delete tests that pass regardless.
   4. Write it down last, and only for judgment calls. Nothing fails when an agent skips a note.
3. **Prove it.** Each new check must fail on a real past mistake. Show the failing run, then the passing run after the fix. One commit per class. Exceptions go on the offending line with a reason and the user's approval.
4. **Keep a rule table** (for example `.claude/rules/repeat-mistakes.md`): rule, what enforces it, the past mistake it catches. If a rule is already listed and nothing enforces it, this was a repeat, so fix it one level higher in the same change. Drop a rule once its mistake cannot happen.
5. Edit with Write or Edit, never a Bash heredoc. Send execution past about 3 tool calls to a subagent.

Report each class with its evidence, the level picked, and why a higher level did not work.

Adapted from pstack `correct` (MIT). See `THIRD_PARTY_NOTICES.md`.
