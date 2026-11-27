---
name: principle-test-behavior-not-implementation
description: Judge a test by whether it fails when behavior breaks and passes when only internals change. Use when writing, changing, reviewing or keeping a test, including eval criteria, LLM-judged cases and unit tests, and when a test "passes" but the bug is still there or "fails" after a harmless refactor.
disable-model-invocation: true
---

# Test Behavior, Not Implementation

A test is a claim about what its users can observe. For code, that is return values, errors, readable state and effects on outside systems. For a conversational agent, the user is the person talking to it: what it said, what it asked for, what action ran with which inputs, whether it escalated and with what context. Which internal step ran, which variable held a value and the order of internal calls are implementation.

Judge each test against two imagined edits:

- **Break the behavior.** The system returns the wrong amount, skips the confirmation or escalates twice. If the test still passes, it proves nothing. Usual causes: a loose criterion ("responds helpfully"), an expected value copied from the system's own output, or a check on data the test set up itself.
- **Change the internals.** Rename a variable, merge two steps, move a rule from one layer to another, and keep every user-visible result. If the test fails, it is pinned to the implementation.

Keep a test that catches the first edit and survives the second. Rewrite or delete the rest.

- Derive the expected result from the requirement or the approved design, not from a run.
- What an external system receives is behavior: the API payload, the escalation fields, the ticket created.
- Pair "the system never does X" with a case where X is correct, so the test shows it can see X.
- For an LLM-judged case, write criteria the judge can read literally: one observable outcome per criterion, no "may", and allow the first clarifying question.

Adapted from pstack `principle-test-behavior-not-implementation` (MIT). See `THIRD_PARTY_NOTICES.md`.
