---
name: claude-code-cost-audit
description: "Diagnose and cut Claude Code token and prompt-cache spend, including unused skills, plugins, and MCP servers. Use when the bill is high, cache reads or writes look like the driver, the cache seems cold, or someone shares a usage screenshot. Also triggers on symptoms like \"my bill tripled\" or \"sessions feel slow to start\"."
disable-model-invocation: true
---

# Claude Code Cost Audit

Diagnoses what's actually driving a Claude Code bill, using the user's own session transcripts as ground truth, and proposes concrete, ranked fixes. Built from a real audit that found a "cache write is the problem" hypothesis was backwards, reads were 65% of spend and the cache was healthy, and the real lever was reducing what gets reread every call.

## Why this skill re-checks its own facts every time

Claude Code's caching mechanics, TTL defaults, settings field names, and CLI flags change across versions. A skill that hardcodes "requires v2.1.251+" or a specific JSON field name will silently give wrong advice a few releases later. So **every run starts by re-fetching the current docs**, not by trusting what's written below. The numbers and field names in this file are the ones observed the last time this skill was authored/updated, kept only as a fallback and as a sanity check that the fetch is working, not as the source of truth.

**Step 0, before anything else:** WebFetch these four pages and treat them as authoritative for this run:

- `https://code.claude.com/docs/en/prompt-caching.md` - cache mechanics, TTL, what invalidates the cache, pricing multipliers
- `https://code.claude.com/docs/en/statusline.md` - the JSON schema piped to a statusline script, especially the `prompt_cache` object's field names
- `https://code.claude.com/docs/en/mcp.md` - MCP server scoping, `--mcp-config`/`--strict-mcp-config`, the `/mcp` toggle
- `https://code.claude.com/docs/en/settings-reference.md` - the exact current keys for tuning cache TTL (as of this writing, `promptCacheTtl` and `subagentPromptCacheTtl`, but confirm)

For current model pricing (not in these docs), use whatever pricing reference this Claude session already has access to (a bundled skill, a live lookup). Don't price anything from training-data memory, model prices change.

If a fetch fails (offline, blocked network), say so explicitly in the final report, fall back to `references/fallback-facts.md` in this skill, and label every number sourced from it as "unverified, may be stale."

**A fetch that returns content but not the specific fact you need is the same problem as a failed fetch.** A doc page can come back with real text that just doesn't happen to restate the number or field you're looking for (this has happened with the settings-reference page not surfacing a specific setting's detail section on a general fetch). If that happens, try a second fetch with a narrower prompt naming the exact field; if it still doesn't surface, treat it exactly like a failed fetch, fall back and flag it, don't quietly keep the fallback value while reporting the fetch as a success.

**If you delegate this audit to a subagent, expect it to return the report as text, not as a file it wrote to disk.** Subagents in some harnesses can't write arbitrary output files, only return findings in their result. Plan for the calling session to persist the report itself after receiving it back, don't build a step that depends on the subagent having saved a file at a path it named.

## The five-step flow

1. **Measure** the real spend from local transcripts. Don't trust a billing screenshot's category labels alone.
2. **Diagnose the shape** - is this a write problem or a read-volume problem? They need opposite fixes.
3. **If write-dominant / thrashing:** find what's invalidating the cache.
4. **If read-dominant / healthy but expensive:** find what's bloating the fixed prefix that gets reread every call.
5. **Report** a ranked, numeric list of fixes, tagged by effort and confidence, plus anything left unverified.

Full detail for each step, including exact commands, is in `references/methodology.md`. Read it before starting step 1, it has the jq/rg patterns for parsing transcripts correctly (dedup, timestamp filtering, the usage JSON shape) which are easy to get subtly wrong.

Report structure is in `references/output-template.md`. Use it as-is, the shape of the report is what makes this actionable instead of just interesting.

## Ground rules

- **Verify the transcript JSON shape against a real file before parsing at scale.** Claude Code's internal transcript format is not a public API and can change between versions. Inspect one small file first.
- **Scan every project directory under `~/.claude/projects/`, not just the current one.** Other worktrees and projects on the same machine bill against the same account.
- **A write-heavy bill is not automatically a broken cache.** Check the write:read ratio before diagnosing thrashing. A healthy, heavily-reused cache can still show a large absolute write dollar figure if volume is high, look at the ratio, not just the dollar sign.
- **Before recommending a plugin be disabled, check two things:** whether any skill inside it actually gets used (zero Skill-tool invocations across a real measurement window, not a guess), and whether it provides an MCP server whose tools might be called directly without ever going through the Skill tool (in which case keep it enabled even at zero skill invocations).
- **Before recommending a global (`~/.claude/skills/`) skill deletion, flag it for confirmation rather than deleting outright.** It's shared across every project on the machine, project-local skill deletions aren't.
- **Session-hygiene advice (`/clear` vs `/compact` vs one long session) should question the isolation boundary, not just the mechanics.** If a project's own rules mandate resetting between every task, check whether the actual safety requirement is per-task or per-customer/per-context. Most data-isolation requirements only need to guarantee two different contexts never coexist in one window, not that every new task gets a fresh one.
- **Don't propose a fix you can't attach a mechanism to.** "Set X, it might help" is weaker than "set X, because your subagents default to a shorter TTL than your main conversation and you lean on subagents heavily." Cite the specific invalidation trigger or cost driver each fix addresses.
