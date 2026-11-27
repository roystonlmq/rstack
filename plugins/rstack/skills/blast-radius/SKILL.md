---
name: blast-radius
description: Find what a change could break somewhere else before it ships, and prove the one fact it is safe because of by running real code. Use for "blast radius of X", "what could this break", reviewing a small diff or config change you do not trust, or before release.
disable-model-invocation: true
---

A write-up that sounds right proves nothing. Find the one or two facts the change's safety rests on and prove them by running something. Grep lists callers. This skill finds the breakage grep will not show.

**How sure are you.** For each safety fact, get as far down as is cheap and say where you stopped:
1. You said so (worthless alone).
2. You pointed at a real line (`path:line`, or the library's own source).
3. You walked the failure step by step and it cannot reach.
4. You ran it: a script or test calling the real code, failing loud if you are wrong.
5. You reproduced it in the running system, for example a replay of a past request or a staging run.

Steps:
1. **Read the change,** including what the diff does not spell out, such as a branch that now skips a step or a value now left unset.
2. **Find the one fact it is safe because of.** Most risky-looking changes are safe for one reason. Find it, and spend time there, not on a list of maybes.
3. **Look where grep stops:** other modules sharing the same state, config or tool; overrides and defaults applied elsewhere; data sources; channel or platform differences; triggers and fallbacks; metrics, dashboards and alerts that read the changed output; the library or platform source behind the feature used.
4. **Rate each risk** with a real chance and a real cost. Keep confirmed risks. List cleared ones separately. Cite real `path:line` or log links. A search that finds nothing is an answer. Never invent a caller.
5. **Prove the fact.** Run a test, replay or script against the change. Paste what happened. Send long runs to a subagent.

Hand back:
- **What it does,** including the non-obvious part.
- **The one safety fact,** the step you reached, and the proof. If you could not prove it, write unproven.
- **Risks:** how it breaks, where, how likely and how bad, how to check.
- **Cleared:** what you checked and why it is fine.
- **Before you ship:** the cheapest test that catches the real bug.

Adapted from pstack `blast-radius` (MIT). See `THIRD_PARTY_NOTICES.md`.
