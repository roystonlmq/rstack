---
name: ketchup
description: Catch the user up on what changed in this chat since their last message, in plain words, and list every call waiting on them with enough detail to decide from the reply alone. Use for /ketchup, "catch me up", "where are we".
disable-model-invocation: true
---

Read-only turn. Assume the user remembers their last message and nothing after it. Subagent results and notifications are not their messages.

1. **Gather.** Collect your own work, subagent reports and other messages since that last message. Check the current state of each PR, deploy, test run or background job this chat touched. Re-check every number against its source, and say so if you correct one.
2. **Open** with one sentence naming what waits on the user, or saying nothing does. If nothing happened and nothing waits, say so and stop.
3. **What happened:** under 100 words, plain words, what changed for the work or its users, not how. One bullet per thing asked: done, running, failed or not checked. Each line stays true read alone. Never mark done what still waits on the user. No hashes, build numbers or paths unless needed to act. Name things as the user would, not by labels invented in the session. Describe each PR or branch in words, with the link after.
4. **Pictures** only when a screenshot or diagram explains better than a sentence: at most six boxes, eight words each. Never draw a status list. Never invent a number or picture a screen you did not capture.
5. **Calls waiting:** only decisions the user owns (approval, irreversible step, access you lack). Work you can do yourself is not a call. For each: the call, your pick (`recommend` and `why`), what it changes, the evidence, and its risk (write "unknown" where unknown). Give every option's gain and cost when options differ. Ask each decision with AskUserQuestion.
6. Name any work you can still do yourself in one line.

Adapted from pstack `ketchup` (MIT). See `THIRD_PARTY_NOTICES.md`.
