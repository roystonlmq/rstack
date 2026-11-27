---
name: explain-to-me
description: Explain a concept, config, code path or platform mechanism, checked against the source. Use for /explain-to-me, "how does X work", "explain Y", "walk me through Z", or "why does it behave like that".
disable-model-invocation: true
---

Teach the mechanism, not a summary. Check the source before teaching, because memory can be stale.

1. Verify first: read the code, the official docs or the project's own docs for the topic. Use memory notes only as leads. If the source is a local clone, check it is current (`git fetch && git rev-list --count HEAD..@{u}`) and pull if behind.
2. Name the moving parts, then show how they connect in order. Use one worked example with real values.
3. Write plain prose in short sentences, with concrete nouns and active verbs. Define any term the user has not used. Use a table only for parallel comparisons.
4. Cite the source as `path:line` or a doc link. Mark anything unverified OPEN or ASSUMED.
5. End when the explanation ends. Offer `figure-it-out` only if the question turned out to be a live problem.
