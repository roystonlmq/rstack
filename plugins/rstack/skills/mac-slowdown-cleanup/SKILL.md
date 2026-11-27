---
name: mac-slowdown-cleanup
description: Find out why a Mac is slow and clear the safe causes (stale Claude Code spares, leftover browser and MCP processes, caches, old session data). Use whenever the user says "my computer is slow", "check what's slowing my Mac", "clear things up", "free memory", "fans are loud", or "clean up processes", even if they name no process.
disable-model-invocation: true
---

# Mac slowdown: diagnose, then clear what is safe

Heavy Claude Code users often run many sessions, a browser, a container runtime and an editor at once. The same few causes come up again and again, so start with those.

## 1. Diagnose (read-only)

Run `bash "${CLAUDE_PLUGIN_ROOT}/skills/mac-slowdown-cleanup/scripts/diagnose.sh"`. State the top three causes in plain words before touching anything.

## 2. Usual causes and the fix for each

| Cause | How to spot it | Action |
|---|---|---|
| Orphaned `claude bg-spare` and `bg-pty-host` | Dozens listed, 200+ MB each, hours or days old | Kill only those with an elapsed time over 1 day and no live session. Never kill this session's own tree. |
| Stale `chrome-devtools-mcp` (via npx) | Many node processes from `~/.npm/_npx/*/chrome-devtools-mcp`, days old | Kill ones older than 1 day. |
| Leftover headless browsers ("Chrome for Testing") | Running with no task active | Close them through their tool, else kill. |
| A browser renderer at 50%+ CPU | One or two tabs pinning a core for hours | Name the process and ask before killing, since it may hold open work. |
| Container runtime or editor helper, large and old | Over 700 MB, days old | Report only. Restarting is the user's call. |
| Caches | `~/Library/Caches` and `~/.claude` in the tens of GB | Clear in step 3. |

## 3. Clear (safe tier, no ask needed)

- `~/.Trash` contents.
- `$TMPDIR` files older than 3 days.
- `~/Library/Caches` subfolders for Homebrew, pip, uv, npm `_npx` and `_cacache`, and Playwright. Leave browser profile caches alone.
- Python `__pycache__` outside git-tracked paths.

Ask first, because these are hard to undo: anything in `~/Downloads`, `~/.claude/projects` transcripts, `~/.claude/jobs` of running jobs, and any process that is a live session or a browser with open tabs.

## 4. Report

Give before and after: load average, free memory, disk freed, and a list of what was killed or deleted (name and age). List what was left alone and why. Run the diagnose script again after clearing and say what changed. If memory is still tight, name the apps to quit.

## Rules

- Read the process command line before every kill. Use `kill` (SIGTERM) first, because `kill -9` skips cleanup.
- Leave git repos, project folders and `.env` files alone.
- Inspect running command lines before clearing package caches. Live `uvx` tools can run straight from `~/.cache/uv/archive-v0`, and MCP servers can run from `~/.npm/_npx`. Keep those environments, and don't force a locked uv prune.
- Check open handles before removing Playwright downloads or old temporary files. Keep sockets, symlinks and files still open. Age alone does not prove a file or process is unused.
- Use `df -k /System/Volumes/Data` for the free-space comparison. Root-volume percentages can hide a nearly full shared APFS data volume.
- For a whole-drive question, read `diskutil apfs list` to account for Data, System, VM, Preboot and Recovery. The VM volume can hold tens of GB even when `/private/var/vm` looks small.
- Treat `du` sizes as allocation reports, not reclaimable bytes. APFS clones share blocks, so folder sizes can add up to more than the drive. Measure the real free-space change after cleanup.
- Avoid overlapping recursive disk scans. Use one full scan or disjoint scopes, and report partial results as partial.
- If the same cause recurs, say so. It needs a fix, not another cleanup.
