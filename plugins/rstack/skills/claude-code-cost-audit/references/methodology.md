# Methodology

## Step 1: Measure

Claude Code session transcripts live at `~/.claude/projects/<project-dir-name>/*.jsonl`, one directory per project path the user has opened Claude Code in (the directory name is the project path with `/` replaced by `-`). List `~/.claude/projects/` first to see every directory that exists, don't assume only the current one matters.

**Verify the shape first.** Pick one small-to-medium jsonl file and inspect a few lines to confirm where the usage data actually lives before writing an extraction command for hundreds of files. As of the last time this skill was checked, assistant-turn lines carry a `message.usage` object with `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, and the model is in `message.model`. Confirm this against a real file, it's an internal log format and could differ.

**Filter by event timestamp, not file mtime.** A single session file can span multiple days if it stayed open, mtime alone will misattribute those days. Each line should carry its own `timestamp` field, filter on that for the target date range.

**Dedup on `message.id`.** Claude Code has been observed to log the same API response multiple times per turn (once per content block in the response), all carrying identical usage numbers. Summing without deduping inflates every count. Confirm the values are truly identical across duplicate ids before assuming this is safe to dedup (it was, when last checked) rather than a sign of something else going on.

**Use `jq`/`rg`, not a script that loads whole files into memory.** Individual transcript files can run 10-50MB+. A `jq -c` streaming pass or `rg` extraction is fast and won't crash on the largest files.

**Aggregate:**
- Total `cache_creation_input_tokens` (write), `cache_read_input_tokens` (read), `input_tokens` (uncached), `output_tokens`, grouped by `model`.
- Convert to dollars using the write/read multipliers and cache-lifetime rules from the freshly-fetched `prompt-caching.md` (as of last check: write ≈1.25x the model's base input rate for a 5-minute-TTL write, read ≈0.1x; a 1-hour-TTL write may bill differently, check the doc for the current multiplier and don't assume it's the same as the 5-minute one) and current per-model list pricing (get this from the pricing reference available in this Claude session, not from memory).
- Do this across **every** directory found in step 1, not just the one the user is currently in, then combine into one grand total. Report both the per-directory breakdown and the combined total, a single big number without the breakdown hides which project is actually driving the bill.

## Step 2: Diagnose the shape

Compute the write:read token ratio and the % of total cost each bucket represents (including output and uncached input, so the cache-related share of the bill is clear against the whole).

- **Read-dominant, high write:read ratio (each written token gets read back many times):** this is a healthy, well-reused cache. The cost driver is the sheer size of what gets reread on every call, go to Step 4.
- **Write and read close to parity, or write dominant in dollars with a low ratio:** the cache is expiring or getting invalidated before it's reused. Go to Step 3.
- Don't skip straight to "writes are high, therefore thrashing" without checking the ratio, a high write dollar figure can coexist with a perfectly healthy cache if read volume is even higher.

## Step 3: If write-dominant / thrashing, find the cause

Re-derive this list from the freshly-fetched `prompt-caching.md`'s section on what invalidates the cache, since Anthropic adds/changes these over time. As a starting checklist (confirm each against the current doc, don't assume this list is exhaustive or still accurate):

- **TTL expiring from idle gaps.** Check what TTL each request bucket actually gets by default for this user's billing method (subscription vs API key vs cloud provider), and whether the main conversation and subagents/forks/workflows get different defaults. This asymmetry (main conversation getting a longer default than subagent-type calls) has been a real, non-obvious cause, worth checking explicitly rather than assuming one TTL applies everywhere.
- **Mid-session model, effort, or fast-mode changes.** Each of these can force a full cache rebuild on the next request depending on the model.
- **MCP server churn** - a server connecting, disconnecting, or reconnecting mid-session (especially remote/OAuth connectors whose sessions can expire), if that server's tools are loaded into the prompt prefix rather than deferred.
- **Plugin enable/disable mid-session**, if the plugin provides an MCP server whose tools load into the prefix.
- **A permission rule denying an entire tool by bare name** (not a scoped rule), this removes the tool from context and can invalidate the prefix.
- **A custom `ANTHROPIC_BASE_URL` or LLM gateway that strips the cache_control marker** while still returning success, silently billing everything as uncached. Check for this env var if the user isn't going direct to Anthropic.
- **A disable-caching environment variable set by accident** (as of last check, something like `DISABLE_PROMPT_CACHING` or a per-model variant existed, confirm the current name).
- **Sequential sessions in the same directory not sharing a warm cache** because something session-scoped (like a git-status snapshot taken at session start) differs between them.

If the statusline or `/usage` output is available for the live session, check whatever field currently reports the "likely cause of the last miss" (confirmed to exist as of last check, under a name like `last_miss_cause`), it's faster than working through the checklist manually.

**Split main vs subagent traffic by path, not by field.** As of 10/10/2026, subagent transcripts live in `<project>/<session-id>/subagents/agent-*.jsonl`, so `"/subagents/" in path` separates them cleanly, and those lines carry `isSidechain: true`. `message.usage.cache_creation` also splits writes into `ephemeral_1h_input_tokens` and `ephemeral_5m_input_tokens`, so price 1h writes at 2x and 5m writes at 1.25x. To test whether a 1h subagent TTL pays off, bucket gaps between consecutive subagent calls (<5m, 5-60m, >60m). Cache-read multipliers vary by model (0.05x on Opus 5.5, 0.025x on Fable 5.1), so take them from the pricing reference.

**Older note: an `isSidechain`-style field has read `false` everywhere in some transcript sets.** A field that sounds like it should do this (e.g. something like `isSidechain`) has been observed to read `false` on every single line in a real transcript set, including directories with heavy subagent use, so don't build a diagnosis on a field like that without first confirming on a small sample that it actually varies. If the TTL-bucket question specifically needs a main-vs-subagent split, get it from a *live* session's `/usage` or statusline output instead of mining historical transcripts for it, and say so in the report rather than presenting a guessed split as measured.

**Scripts.** `scripts/measure_spend.py <since YYYY-MM-DD>` does Step 1 in one streaming pass (dedup, timestamp filter, per-model pricing, main vs subagent, 1h/5m split, skill and MCP tallies, first-call prefix size, subagent gap bands) and writes `AUDIT_OUT` (default `audit.json`). `scripts/context_and_gaps.py` adds context-size bands, main-conversation gap bands and rebuilds (non-first calls writing >20k) by gap. Check the price table in `measure_spend.py` against the pricing reference before trusting the dollars.

**Price the 1h TTL against its counterfactual, per bucket.** A 1h main-conversation TTL can look like a large share of the bill while still saving money: when many calls follow a 5-60 minute gap at a large context, a 5m TTL costs more in rebuilds than it saves in premium. Multiply 5-60m gaps by average context and the write-minus-read price before recommending a TTL change. Subagents have been seen writing at 1h with `subagentPromptCacheTtl` unset and no env var, while 99% of their gaps were under 5m, so set the bucket explicitly rather than trusting the default.

**Count >60m rebuilds separately.** Resumes after an idle hour rebuild the whole context at the write rate whatever the TTL. They can be a material share of spend. No setting fixes this. A hook that warns on a cold resume and points to `/clear` plus a handoff is the usual mitigation.

**Re-check the price table against the live pricing page every run.** A stale price table has overstated a 30-day total by about 10% before. Fetch `platform.claude.com/docs/en/about-claude/pricing.md` and compare each model's read rate before trusting any dollar figure.

**Slice the window before and after a model or config shift.** A 30-day total can hide a step change in daily spend after a model or config shift. Print daily cost by model family first, then run the fix analysis on the post-shift window only, so fixes target what the user pays now.

**Classify short sessions (10 calls or fewer) by first user message.** Automated `claude -p` runs (scheduled comparisons, test runs, reviews) can be most of the session count, each paying the full startup prefix. Check their launch scripts for `--strict-mcp-config`, `--disable-slash-commands` and `--bare` (skips CLAUDE.md, skills, hooks, plugins, MCP, auto memory).

**Check the statusline before offering Step 6.** If the statusline already draws cache health, say so and skip the offer.

## Step 4: If read-dominant / healthy but expensive, shrink the prefix

**Audit skill usage.** Confirm the exact JSON shape of a Skill-tool invocation against a real transcript line first (a tool_use block naming the invoked skill, verify the key). Then tally invocations per skill across the measurement window, across all project directories, and cross-reference against:
- The project's own `.claude/skills/` directory - zero-invocation skills here are safe to delete outright, no side effects on anything else.
- The global `~/.claude/skills/` directory - same audit, but these affect every project on the machine. Flag for confirmation, don't delete unprompted.
- The `enabledPlugins` block in settings.json - a plugin bundles multiple skills, and disabling it removes all of them, not just the unused one. Before recommending this, check whether any skill in that plugin was actually invoked, and separately check whether the plugin also provides an MCP server whose tools might be used directly (not through the Skill tool), in which case the plugin should stay enabled even at zero skill invocations.

**Where trims are applied (confirmed 01/11/2026).** Skills: `skillOverrides: {"<name>": "user-invocable-only"}` in the project's `.claude/settings.local.json` (hides from the model, keeps `/name`). `.mcp.json` servers: add the name to `disabledMcpjsonServers` in the same file. Plugin or claude.ai servers: add `plugin:<plugin>:<server>` to the project's `disabledMcpServers` in `~/.claude.json`. All three take effect on the next session.

**Move big, rarely used MCP servers into agents (11/11/2026).** A user-level agent in `~/.claude/agents/<name>.md` with an inline `mcpServers` entry connects the server only while the agent runs, so its tool names and server instructions leave the main session. Disable the server for the project (`disabledMcpjsonServers` or `disabledMcpServers`) and point skills that called its tools at the agent. It works for `.mcp.json` and plugin servers whose URL you can copy. claude.ai connectors have no confirmed agent route, so disable them and turn them on in `/mcp` when needed. A new agent file can take until the next session to register.

**Headless runs on a subscription: use `--disable-slash-commands`, not `--bare`.** `--bare` reads only `ANTHROPIC_API_KEY`, never OAuth, so it moves billing off the plan. `--disable-slash-commands` dropped a `--strict-mcp-config` run's prefix from 33.3k to 28.2k tokens (11/11/2026). Use it when the run's allowed tools exclude Skill.

**Audit MCP server count.** A flat root-level `.mcp.json` (or equivalent) loads every configured server into every session regardless of that session's actual task. Check the freshly-fetched `mcp.md` for the current mechanism to scope this down (as of last check: `claude --mcp-config <file> --strict-mcp-config` loads only an explicit list, ignoring the default config; `/mcp` can toggle individual servers per-project). Recommend building small task- or account-specific config files (a shared "core" set of general-purpose servers plus only the one connector actually needed) instead of one file with everything, and flag any server that's been failing to connect repeatedly as dead weight to remove outright.

## Step 5: Session hygiene

- `/clear` discards conversation history entirely and forces a full rebuild, including re-reading any state/handoff files needed to reconstruct context.
- `/compact` summarizes history in place. It invalidates the conversation-history cache layer once, but is usually cheap relative to the context size because generating the summary itself reads from the still-warm prefix, and it reuses the system-prompt layer if that hasn't changed.
- A single long session that never resets gets the best cache reuse of the three, each new turn just appends to an already-cached prefix.
- If the user's own project rules mandate clearing between every task (often written as a data-isolation safety rule), check what the rule is actually protecting. Most isolation requirements only need to guarantee two different contexts (e.g. two different customers) never coexist in one window, they don't require resetting on every new task within the *same* context. If that's the case, suggest scoping the rule to the actual boundary (context/customer) rather than the task, so same-context work can batch into one session and use `/compact` instead of `/clear` as it grows.

## Step 6: Make it visible going forward

Offer to add a cache-health segment to the user's statusline script. Confirm the exact current field path in the freshly-fetched `statusline.md` before writing it, field names can change between versions, don't assume last session's names still apply. If the user already has a statusline script, read it first and match its existing style (colors, separators) rather than replacing it wholesale.

## Step 7: Free settings worth checking

Whatever the freshly-fetched `settings-reference.md` currently documents for tuning cache TTL per request bucket. As of last check this was two separate settings, one for the main conversation and one for subagents/forks/workflows, confirm the current key names before writing either into the user's settings.json. Note explicitly if the two buckets have different defaults depending on billing method, that asymmetry is easy to miss and has been a real, meaningful lever.
