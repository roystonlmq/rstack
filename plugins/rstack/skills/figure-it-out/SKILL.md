---
name: figure-it-out
description: Research a vague problem or question read-only, then recommend the next step. Use for /figure-it-out, "why is X happening", "what's going on with Y", "work out how Z behaves", or any open question where the cause or answer is unknown.
disable-model-invocation: true
---

Research without changing anything. Memory is a lead, never the source.

1. Restate the problem in one line.
2. Search in this order, stopping when the evidence is enough:
   - Memory: the project's notes and memory files, for prior findings.
   - Source: the code, official docs and project docs. If the source is a local clone, run `git fetch && git rev-list --count HEAD..@{u}` first and pull if behind.
   - Records: tickets, logs, meeting notes and any connected tools that hold the history.
   - Numbers: the project's data or analytics source, queried directly.
3. Send any search past about 3 tool calls to one subagent with a self-contained brief and structured output.
4. Report:
   - **Answer:** one or two lines.
   - **Evidence:** file paths with line numbers, or links. For a claim about records, give 2 to 3 sample links marked opened or ASSUMED.
   - **OPEN / ASSUMED:** each unresolved item.
   - **Next step:** the single best action, why, and the skill or command that runs it. Ask before running it.
5. If memory and source disagree, say so and correct the memory note.

Adapted from pstack `figure-it-out` (MIT). See `THIRD_PARTY_NOTICES.md`.
