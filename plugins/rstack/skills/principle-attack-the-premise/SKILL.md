---
name: principle-attack-the-premise
description: Stop and test the shared assumption when two fixes for the same failure have both failed. Use when the same test, check or gate stays red after a second fix, when a fix loop reaches its second round on one case, when a loop retries the same error, or when someone says "still failing", "same problem again" or "didn't work either".
disable-model-invocation: true
---

# Attack the Premise

When two or more fixes that share one premise have failed the same gate, suspect the premise, not the fixes. A third fix on the same premise spends effort where the evidence already says the cause is not.

1. **Write the premise down.** One sentence that every failed fix assumed. Example: "The request fails because the retry condition is wrong."
2. **Test it before the next fix.** Find one observation that would come out differently if the premise were false, and make it. Read the log for the failing step, run the case on the code without the change, or check which component actually produced the output. Look at how the failures are spread across cases and runs, not only at how many failed.
3. **Follow the evidence.** If it contradicts the premise, the cause is elsewhere: look for what the failures share that the premise did not predict, such as one platform, one locale, one input shape or one data source. If it confirms the premise, ask the next "why" and fix the first place the system went wrong.
4. **Remove the cause instead of compensating for it.** If one case always lands on the losing side, change what puts it there. A guard that cleans up after it leaves the cause in place.

Do not start the next fix before the premise is written down and tested. Record the premise, the observation and the result in the task notes or handoff, so the next session does not retry the dead end.

Adapted from pstack `principle-attack-the-premise` (MIT). See `THIRD_PARTY_NOTICES.md`.
