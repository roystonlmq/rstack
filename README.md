# rstack

rstack is a small Claude Code plugin of skills I use every day: writing handoffs, turning work into review pages I can answer on my phone, explaining things as HTML pages, auditing Claude Code spend, and a few habits that keep agents honest about what they verified.

## Install

```text
/plugin marketplace add roystonlmq/rstack
/plugin install rstack@rstack
```

Skills are then available as `/rstack:<skill>`. Most skills are slash-only (`disable-model-invocation: true`), so they run when you call them. `handoff`, `review-board` and `ghostwriter` can also be picked up automatically.

## Skills

| Skill | What it does |
|---|---|
| `handoff` | Writes a dispatch-ready session handoff file so the next session starts where this one stopped. |
| `review-board` | Builds a phone-first review page from JSON, one decision or label per screen, with answers saved and sent back to Claude. |
| `html-visual` | Turns test results, audits, processes or changes into one self-contained HTML page with the visuals that fit, plus a render check. |
| `ghostwriter` | Drafts messages in a consistent personal voice, by audience and message type. Override with your own style file. |
| `claude-code-cost-audit` | Measures Claude Code token and prompt-cache spend from local transcripts and ranks fixes. |
| `mac-slowdown-cleanup` | Diagnoses a slow Mac and clears the safe causes, such as stale Claude Code spares and caches. |
| `ketchup` | Catches you up on what changed since your last message and lists the calls waiting on you. |
| `reflect` | Mines the session for durable lessons and routes each to a concrete skill, hook or memory edit. |
| `correct` | Finds mistakes agents keep repeating and makes each one structurally impossible. |
| `automate-me` | Finds repeated manual work and turns it into a skill, hook or script. |
| `blast-radius` | Finds what a change could break elsewhere and proves the one fact it is safe because of. |
| `figure-it-out` | Researches a vague problem read-only, then recommends the next step. |
| `explain-to-me` | Explains a mechanism checked against the source, with one worked example. |
| `principle-attack-the-premise` | After two failed fixes, tests the shared assumption before trying a third. |
| `principle-explain-the-number` | Explains a measured number (noise floor, limiter, baseline) before trusting it. |
| `principle-prove-it-works` | Checks the real artifact, not a proxy, before saying done. |
| `principle-test-behavior-not-implementation` | Keeps tests that fail when behavior breaks and survive refactors. |

## Requirements

- Python 3 for the review-board, html-visual and cost-audit scripts.
- Node and Google Chrome for the render checks (`playwright-core` is installed into a cache folder on first run).
- macOS for `mac-slowdown-cleanup`.

## Tests

```bash
python3 -m unittest discover -s tests
python3 -m unittest discover -s plugins/rstack/skills/review-board/tests
bash plugins/rstack/skills/review-board/scripts/check.sh
```

## Credits

Several skills are rewritten from [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT). See `THIRD_PARTY_NOTICES.md`.

## License

MIT. See `LICENSE`.
