---
name: reflect
description: Mine this session for durable learnings and route each one to a concrete edit on an existing skill, hook or memory file. Use for /reflect or "reflect". Skip trivial sessions and one-offs.
disable-model-invocation: true
---

Turn this session's corrections and surprises into edits that stop the next session repeating them. Nothing is applied until the user approves.

1. Find the transcript: the newest `.jsonl` under `~/.claude/projects/<this project's folder>/` whose first user line matches this session's opening prompt. Stay in that folder. If none matches, pass a tight digest instead.
2. Send one subagent with a self-contained brief and the transcript path. It reads the transcript through three lenses and returns structured output (a JSON list of findings):
   - **Judgment:** where the user corrected, redirected or re-asked, and what rule would have prevented it.
   - **Tooling:** commands, MCP calls or hooks that failed, were retried, or took the long way round.
   - **Divergent:** what a fresh agent would have done differently from the start, and whether that was better.
   Each finding carries: a quote or turn reference, the lesson in one line, and a proposed route.
3. Reject a finding that is a one-off, already covered by a skill the session followed correctly, or unsupported by a quote. Route what remains:
   - Small fix to an existing skill: edit `.claude/skills/<name>/SKILL.md`.
   - Skill did not trigger when it should have: tune its `description`.
   - Needs enforcing, not remembering (a hook, script check or flag): hand it to `correct`.
   - A fact about the project or the user: one memory file per fact, in the project's memory folder, linked from its index.
   - New skill: only when two or more findings share a method. Use skill-creator.
4. Show Accepted, Rejected and Backlog, each row with destination path, one-line change and the evidence quote. Ask which subset to apply with AskUserQuestion, and give `recommend` and `why`.
5. After approval, apply the rows. If a changed skill lives in a plugin, bump the plugin version and commit there. Never push without being asked.
6. Report: edits applied (path, one line each), backlog items, dropped items with the reason.

Adapted from pstack `reflect` (MIT). See `THIRD_PARTY_NOTICES.md`.
