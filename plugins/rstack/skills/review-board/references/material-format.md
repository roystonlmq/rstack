# Material format

One JSON object per page. `title` is required. `kind` is optional: the builder picks `decisions` when there is a `decisions` list whose entries have a `type`, and `labels` when there is an `items` list whose entries have `questions`. Anything else is refused.

## decisions

```json
{
  "title": "Plain name of the work",
  "round": "25/11 17:00",
  "context": [{"id": "what", "heading": "What this work does", "body": ["Paragraph.", "Paragraph."]}],
  "decisions": [{ "type": "promote", "title": "...", "recommend": "yes", "yes": "... 25/11 ...", "no": "... 02/12 ...", "context": ["what"], "ref": "code names here only" }]
}
```

Every decision needs `type`, `title` and `recommend`. Every type except choice also needs `yes` and `no`, each with a date or time (25/11, today, 16:00, Friday). `n` defaults to the position in the list. `context` lists the ids of shared sections it rests on. `ref` holds every code name.

| type | extra fields |
|---|---|
| promote | `tests` {`passed`, `of`, `note`}; `failures` [{`what`, `why`, `safe`, `count`}] explaining every failed test (`count` covers a group); `customer`; `example` {`label`, `url` starting https://}; `rollback`; optional `before_after` {`before`, `after`} |
| delete | `goes`, `restorable`, `ifwrong` |
| merge | `behaviour`, `tests` {`passed`, `of`}, `still_open` ("nothing" if none) |
| message | `to`, `draft`, `why_now` |
| spend | `cost`, `delivers`, `when` |
| choice | `options` [{`key`, `label`, `outcome`, `example`, optional `images` [{`src`, `alt`}]}], two or more; `recommend` is a key or "your call". An image `src` is a relative png, jpg or webp path published beside the page |
| decide | nothing extra |

`recommend` is "yes", "no" or "your call", or an option key for a choice. "unknown", "n/a", "tbd" and "-" do not count as filled.

## labels

```json
{
  "title": "...",
  "total_items": 12,
  "instruction": "optional hint line",
  "items": [{
    "id": "p1", "title": "...", "tags": ["Pair 1 of 12", "messaging"], "area": "messaging", "line": "one-line summary",
    "panels": [{"name": "Messaging steps", "about": "messaging", "format": "code", "body": "..."}],
    "questions": [{"id": "q1", "text": "...", "options": ["Yes", "No"], "draft": "Yes", "confidence": "low", "why": "judge's reason"}],
    "ref": "optional code names"
  }]
}
```

- `draft` must be one of `options`. The page adds **Other** to every question.
- `confidence` is high, medium or low. Low drafts are marked "judge unsure" and add one expected tap.
- A panel opens by itself when its `about` equals the item's `area`. `format` is `text` (paragraphs split on blank lines) or `code`.
- Ids use letters, digits, `-` and `_`, unique per page (items) and per item (questions).

## Store records

| Record | Fields |
|---|---|
| `answers/<n>` | `n, type, title, answer, note, time, labeler` |
| `labels/<item>__<question>` | `pair_id, line, verdict, draft, agreed, note, how, time, labeler` |
| `rounds/sent` | `kind, title, line, comments, full, time, labeler` |
