---
name: principle-explain-the-number
description: Explain a measured number before trusting, reporting or acting on it. Use before you run a benchmark, eval, experiment, staged rollout or metric pull, and before you report "faster", "better", "improved", "dropped", "went up", "is down", a pass rate, a latency or any before-and-after delta.
disable-model-invocation: true
---

# Explain the Number

- **Write the decision before you run.** Name the result that would change it (ship, hold, revert) and the noise floor. For a production metric, the noise floor is the week-to-week spread of the same metric with no change. Stop when the spread is larger than the effect.
- **Ask "why not double?"** Name what bounds the result: the share of traffic that reaches the changed path, the input mix, the rule that fires first, the sample size. A guess from reading the code is not a limiter. Show the count.
- **List what else the number could be measuring, and rule each one out with evidence.** Common suspects: blank or masked fields, a filter that moved, test traffic mixed with real traffic, a change that never reached the records counted, a date range that crosses another release, and a small sample that one bad day can swing.
- **Compare against the right baseline.** For a shipped change, compare against current production minus the change, not against an older baseline that other changes have since moved.
- **Keep the evidence with the number.** Report the denominator, the run count, the spread and the limiter next to it, with two or three sample records or links.

For an eval or test-run result, also ask: did every run do the task, does the gap hold across repeat runs, and does the scenario matter to real users.

Adapted from pstack `principle-explain-the-number` (MIT). See `THIRD_PARTY_NOTICES.md`.
