---
name: handoff
description: Write a session handoff file for the current session. Use when the user says "write a handoff", "handoff this session", or is wrapping up a work session and wants state saved for next time.
---

Write a session handoff file for the current session, inline on the current model. A subagent's cold start costs more than the few output tokens it would save.

Steps:
1. If the project has a handoff template (look for `templates/` or a "handoff" section in `CLAUDE.md` or `AGENTS.md`), use it. Otherwise use the shape below.
2. Fill in every field from what this session did. Be specific: exact file paths for every output, exact numbers found, and any conditional logic agreed.
   - Write each "Next action" dispatch-ready: specific enough (file paths, IDs, the exact ask) that a fresh agent with no context could run it directly. Don't write "continue the investigation". Write what to investigate, with which ID, against which system.
   - Name the model or effort level each next action needs, if the project routes work by model.
3. Write the handoff to `./handoffs/handoff-<YYYY-MM-DD>-<topic>.md`. Keep it under 50 lines.
4. If an earlier handoff exists in `./handoffs/`, name it under "What not to re-read".
5. Tell the user the new file's path and summarise what it holds.

Default shape:

```markdown
# Handoff: <topic> (<date>)

## Goal
## Done this session
## State now (with paths, commits, PRs)
## Open questions (OPEN) and guesses (ASSUMED)
## Next actions
## Files to load next session
## What not to re-read
```
