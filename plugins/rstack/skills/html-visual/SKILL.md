---
name: html-visual
description: Turn whatever the user is looking at (test results, an audit, a process, a system, a change, a decision, a history) into one HTML page that helps them understand it fast, using whichever visuals fit the material - flow or sequence diagrams, timelines, before/after, charts, system maps, annotated screenshots, side-by-side comparisons, a glossary, folded detail. Use whenever they say "visualize", "make this a html", "show it as HTML", "help me understand this", "preview it as a page", "make it visual", or asks to see results, findings, a comparison, a plan, an architecture or an investigation laid out, even if they don't say HTML. Not for slide decks or multi-ask decision boards (review-board).
disable-model-invocation: true
---

# HTML visual

The user asks for this when they want to *understand* something: what they are looking at, the context around it, and what matters. The page is a tool for that. There is no template. Read the material, work out what they need to grasp, and pick the forms that get them there fastest.

## Read the material before choosing a form

Ask yourself three things first:

1. **What is this?** A test run, a cost audit, a process, an architecture, a change to config or code, a history of events, a decision, a comparison of options. Most material is a mix. Name the main thing.
2. **What do they need to walk away knowing?** Usually one or two points: "it is not ready, and these four things break it", "a quarter of spend is start-up text", "this is how a skill edit reaches the plugin". That is the lead.
3. **What would they otherwise have to reconstruct in their head?** That is where a visual earns its place. A sequence they would have to trace step by step, numbers they would have to compare in their head, a before and after they would have to diff, a screenshot they would have to squint at to find the one line that matters.

## Open with the point and the context

The top of the page answers, in plain words: what this is, why it matters, and what to look at or decide. A few lines are enough. Key numbers can sit in a small row of figures where that is quicker to scan than a sentence. If something needs their decision, say so near the top with a recommendation and why, so they do not dig for it.

Use plain names over internal IDs. Explain jargon the first time it appears, or in a short glossary when there is a lot of it. Keep caveats honest and visible (sample size, what was not measured, what is ASSUMED).

## Pick visuals that show the real thing

Some shapes that often help. Use these as ideas, combine them, invent others, and skip any that does not help:

| When the material is... | Forms that tend to help |
|---|---|
| A process, a request path, a pipeline | Flow or sequence diagram with the real steps, actors and hand-offs. Mark where it breaks. |
| Systems and how they connect | A map of components with labelled arrows for what flows between them. |
| History, an incident, a rollout | Timeline with dates and what changed at each point. |
| A change (config, prompt, code, copy) | Before and after side by side, with the difference highlighted. |
| Numbers, rates, spend, counts | A chart chosen for the question: bars to compare, a line for change over time, a stacked bar for parts of a whole. Label values directly. |
| Test results across cases and runs | A grid of pass and fail per case, a summary bar, and the failures pulled out with their evidence. |
| Screens, chats, UI | The real screenshot, cropped or annotated to point at what matters. |
| Options or trade-offs | Side-by-side comparison with the recommendation marked. |
| Lots of detail they may need later | Collapsed sections (`<details>`) below the main story, one click away. |

A table is still right for lookup data. More than three tables on one page is a sign to reach for a visual instead.

Every diagram and chart must show the actual mechanism or the actual data. Boxes in a diagram are real components with their real names; arrows are real calls or hand-offs; chart values come from the source and are not rounded into a different story. No decoration: no stock icons, hero banners or filler graphics. A one-line caption under each visual says what to look at.

Inline SVG and plain HTML and CSS are usually enough. Load `artifact-diagramming` for diagram craft and `dataviz` for chart craft when the page leans on either.

## Build it from the source

Numbers, quotes and screenshots come from the real files, not retyped from memory. When the page draws on data files or will be rebuilt later, write a small `build.py` beside it that reads the sources and writes the HTML. A one-off explainer can be written by hand, but name where each number comes from on the page.

Show non-English user-visible text unchanged, next to a faithful English translation labelled as such, both visible. A translation is a review aid, never a repaired answer.

## Real constraints

These hold for every page. Everything else is judgement.

- **Where it lives.** Next to the work it explains, with the build script beside the page. The page stays a local file and is opened from disk. Publish it only when a named person must open it.
- **One self-contained file.** CSS, JS and SVG inline; images embedded as base64. External scripts only when the page cannot work without them.
- **Readable on a phone and a laptop.** At 390px and at 1280px there is no sideways page scroll. Wide diagrams or tables scroll inside their own box or reflow; text wraps rather than being cut with `...`.
- **Light mode.** Explicit light `body` background and `color-scheme: light`, so a machine in dark mode still shows the page as designed. Add a dark theme only when the user asks.
- **No personal data.** No real customer or user PII or private transcripts on a page that leaves the machine.
- **Nothing secret.** No API keys, tokens, passwords or session cookies, even in folded sections or HTML comments.

## Check it

```bash
bash <skill dir>/scripts/render_check.sh <page.html> [out-dir]
```

It renders the page in Chrome at 390px and 1280px, saves screenshots (`check-390.png`, `check-full.png`, `check-top.png`, and `check-dark-os-top.png` for a machine in dark mode), prints a JSON line, and exits non-zero on sideways overflow at either width, a broken image, a script error, a missing explicit background or a string that looks like a secret. Then look at the screenshots yourself and ask: does the top tell the reader what this is and why it matters? Does each visual show something they would otherwise have to work out? Fix and rebuild until both answers are yes.

## Hand it over

`open` the page locally. End with the local path and the rebuild command, plus the live URL only when you published.

When the page asks the user to decide or comment, give them a way to answer on the page: comment boxes and a "Copy for Claude" bar (`scripts/review_kit.py` `render` provides both), or use `review-board` when there are many asks. Existing builders import `scripts/review_kit.py` and `scripts/teammate_kit.py`; they still work, and you may use their pieces when they fit, but nothing here requires them.
