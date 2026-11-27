---
name: automate-me
description: Turn repeated manual work into a skill, hook or script. Use for /automate-me, "automate this", "I keep doing X by hand", "make this a skill", or "what should I automate". With no task named, scan for repeats; with a task named, build that one.
disable-model-invocation: true
---

## No task named: find repeats

1. Read the last 10 session handoffs, task notes or recent transcripts the project keeps, and find steps done by hand in 3 or more sessions. Send the scan to one subagent with structured output.
2. Rank candidates by hours saved per month. For each, give the proposed form (skill, hook or script), the trigger, and the risk if it misfires.
3. Ask which to build with `AskUserQuestion`, with one recommendation and why. Build nothing before the answer.

## Task named: build it

1. Write the steps as the user does them today. Replace any step that needs judgment with a stated rule, or leave it manual.
2. Pick the form: a script for fixed steps, a hook for "whenever X", a skill for a multi-step workflow with judgment.
3. Build it through `skill-creator` into `.claude/skills/<name>/SKILL.md`. Author files with Write, not heredocs.
4. Run it once on a real case and report what happened. Fix what failed before reporting done.
5. If the skill belongs in a shared plugin, add it there and bump the plugin version.

Adapted from pstack `automate-me` (MIT). See `THIRD_PARTY_NOTICES.md`.
