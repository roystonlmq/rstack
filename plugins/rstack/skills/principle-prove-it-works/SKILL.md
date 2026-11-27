---
name: principle-prove-it-works
description: Check the real thing before saying done. Use before any completion report, "done", "fixed", "it works", "ready to ship" or "all tests pass", and before a handoff marks a step complete. Verify against the real artifact (the output, the live config read back, the test run result, the rendered page), not a proxy such as a status flag, an exit code, a self-report or "it compiles".
disable-model-invocation: true
---

# Prove It Works

Verify every output by checking the real thing directly. Proxies do not count: a change marked "tested", a green exit code with no output read, a subagent's summary, a cached screenshot, a file timestamp. When a check fails, suspect how you looked before you suspect the system.

The real thing is usually one of these:

- **A behavior fix.** Open the test run's output or log and quote the part that shows the fixed behavior. A passing grade is a proxy until you read why it passed.
- **A config change.** Read the value back from the live or staged config after the write. The write call returning 200 is a proxy.
- **A page or document.** Open the rendered file or live URL and use the thing a viewer acts on.
- **A number.** Use principle-explain-the-number.

Script the check when you can. A rerunnable script beats a one-time look, because a reviewer can run it instead of trusting your word. Put its output in the reply or the task notes, and commit the script when the work will be audited later.

Say what you did not check. "Verified in staging, not in production" is a complete report. "Done" with no evidence is not.

Adapted from pstack `principle-prove-it-works` (MIT). See `THIRD_PARTY_NOTICES.md`.
