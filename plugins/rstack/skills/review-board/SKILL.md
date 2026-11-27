---
name: review-board
description: >
  Turn a piece of work into a private, phone-first review page that the user answers
  item by item, with each answer saved to the page's shared store. It covers decisions
  (go live, delete, code change, message, spend, choice, decide) with their required
  evidence, and labelling rounds where a judge's draft verdicts are pre-selected. Use it
  whenever an agent has several asks or verdicts for the user to review, or they say
  "review page", "make me a board", "let me answer these on my phone", "label these",
  or "step me through the decisions", even if they never name the skill. Not for
  explainer pages (html-visual).
---

# review-board

Build one review page from the work's material: one item per screen, its context on the same screen, and the answer at the thumb. The page is made to be read on a phone in the Claude app. The reader wants enough context to decide without scrolling back, and one place to answer.

The builder script owns the page. Supply the material as JSON. Do not write or restyle HTML. A refusal names every missing part. Fix the material and run again, and never edit the page to get past a check.

## 1. Write the material

Pick the kind from what the work is:

- **decisions**: asks with a type. Each needs a plain title, a recommendation ("yes", "no", "your call", or an option key for a choice), and "Yes means" / "No means" with a date or time. Each type also carries its own evidence.
- **labels**: three or more items share a question set, and each question has a judge's draft, a confidence and a one-line why. The draft starts selected, so the reviewer taps only where they disagree.

Field names, per-type parts and two worked examples are in `references/material-format.md` and `examples/`. Read the reference before writing the first material file of a session.

Writing rules, because they are what make the page answerable on a phone:

- Use plain words. Change numbers, ticket keys, PR numbers and hashes go in `ref` only. The builder refuses them anywhere else.
- Give context per item. Put shared background in `context` sections and list the ones each decision rests on. For labels, give each item the panels that help judge it, such as the source text or the steps, and set `area` so the panel that matters opens by itself.
- Write a real explanation for every failed test. "unknown" is refused, because nobody can judge a go-live on it.
- Keep end-user personal data off the page. Link sample records with `https://` URLs.

## 2. Build

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/review-board/scripts/review_board.py" <material.json> <page.html> --manifest
```

`--manifest` prints the kind, why it was picked, and which panels each item shows and why. Exit 2 means refused, with the problems on stderr.

Write the material and page next to the work, in a `review/` folder.

## 3. Check

```bash
bash "${CLAUDE_PLUGIN_ROOT}/skills/review-board/scripts/check.sh"
```

This runs the builder tests and builds both examples. Chrome then opens them at 390px and 1280px, checking for script errors, sideways scroll and tap targets under 44px. It also clicks through answers against a stand-in store and reads the exported answers back. Run it after any change to the skill. For a new page, open it locally once at phone width before handing it over.

## 4. Hand over, publish, read back

- **Subagent or background worker:** stop at the built page. Report its path and the manifest. Workers never publish.
- **Main session:** publish the page as a private artifact for the user only. Load the `artifact-capabilities` skill first, then publish with exactly these capabilities:

  ```json
  {"comments": {}, "db": {}, "user": {}}
  ```

  `comments` must be the full form, not `composer_only`, because Send calls `sendToClaude`. `db` and `user` save each tap with the reviewer's id. Confirm the publish result says this session watches the artifact. If it does not, watch it with ArtifactComments before telling the user the page is ready, because Send reaches only a watching session.
- **What Send does:** it saves every answer and a `rounds/sent` record to the store, then posts the answers line and every note as one comment sent to Claude, anchored at the Send area. A round over 4 KiB continues as replies in the same thread. The comment arrives in the watching session as a turn. Reply in that thread with what you applied. The Send button reads "Send to Claude" only while the page reports Claude can take it. Otherwise it reads "Save answers" and the page says why Claude will not get it. Copy all stays on screen, and any failure tells the reviewer to paste it.
- **Reading answers:** the comment text is the round. To check it against the store, export with ArtifactData (`list` on `answers`, `labels` and `rounds`, with `out_dir`), then run:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/review-board/scripts/read_answers.py" <out_dir>
```

  It prints the sent round's answers line and comments, or "Round not sent yet" with what is saved so far. Apply each answer to the ask with that number. Apply a label change to that item and question.
- Delete the artifact once the round is applied. Keep the local page and material.

## What the page does

- Shows a top bar with progress, a segment bar, the item, its context panels, and a fixed answer bar.
- Decisions: Yes / No / Change (a choice shows its option keys). Nothing is pre-selected. The note field is on every item, and Change cannot move on without a note. Skip, Previous and Next move freely.
- Labels: the judge's draft is pre-selected and low-confidence drafts are marked "judge unsure". Each question offers its options plus **Other**, with a note field on every question. Other needs a note. **Agree with the rest** saves the remaining drafts and moves on.
- Each tap saves straight away (records in `references/material-format.md`).
- The end screen lists every answer and comment, with **Send to Claude** (or **Save answers** when Claude cannot take it, with the reason) and **Copy all**. After Send it says plainly whether Claude got the round and whether the store saved it. On any failure it points to Copy all.

## Known limits

- Send and the store are tested against stand-ins built from the artifact runtime contract (`comments.sendToClaude`, `canSendToClaude`, `reply`, `db.doc(path).set`), not on a published page. On a first live round, confirm that the Send comment arrives as a turn and that one tap lands in an ArtifactData export.
- Send to Claude works only for editors of the artifact on a page a Claude session watches. When the watching session has ended, the page shows "no Claude session is watching" and Copy all is the path.
