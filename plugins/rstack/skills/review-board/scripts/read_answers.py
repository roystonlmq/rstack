import argparse
import json
import sys
from pathlib import Path


def read_export(export):
    files = sorted(export.rglob("*.json")) if export.is_dir() else [export]
    docs = {}
    for path in files:
        body = json.loads(path.read_text())
        rows = body if isinstance(body, list) else [body]
        for n, row in enumerate(rows):
            data = row.get("data", row) if isinstance(row, dict) else {}
            collection = row.get("collection") or (path.parent.name if export.is_dir() else "")
            doc_id = row.get("doc_id") or row.get("id") or (path.stem if len(rows) == 1 else f"{path.stem}-{n}")
            docs.setdefault(collection, {})[str(doc_id)] = data
    return docs


def from_documents(docs):
    answers = sorted(docs.get("answers", {}).values(), key=lambda d: d.get("n", 0))
    labels = sorted(docs.get("labels", {}).values(), key=lambda d: (str(d.get("pair_id")), str(d.get("line"))))
    lines = []
    if answers:
        given = [a for a in answers if a.get("answer")]
        parts = [f'{a["n"]} {a["answer"]}' + (f': {a["note"].strip()}' if a.get("note", "").strip() else "") for a in given]
        lines.append("Answers from the store: " + (". ".join(parts) + "." if parts else "none yet."))
        notes = [f'- {a["n"]} ({a.get("answer") or "no answer"}): {a["note"].strip()}' for a in answers if a.get("note", "").strip()]
        lines.append("Comments:\n" + "\n".join(notes) if notes else "Comments: none")
    if labels:
        changed = [l for l in labels if l.get("verdict") != l.get("draft")]
        lines.append(f"Labels from the store: {len(labels)} verdicts saved, {len(changed)} not the draft"
                     + (": " + ", ".join(f'{l["pair_id"]} {l["line"]} {l.get("draft")} to {l["verdict"]}' for l in changed) if changed else "") + ".")
        notes = [f'- {l["pair_id"]} {l["line"]} ({l["verdict"]}): {l["note"].strip()}' for l in labels if l.get("note", "").strip()]
        lines.append("Comments:\n" + "\n".join(notes) if notes else "Comments: none")
    return "\n".join(lines)


def summarise(docs):
    sent = docs.get("rounds", {}).get("sent")
    stored = from_documents(docs)
    if sent:
        head = f'Round sent at {sent.get("time", "an unknown time")} by {sent.get("labeler", "unknown")}.'
        return "\n".join([head, sent.get("full") or sent.get("line", ""), "", "Saved item by item:", stored]).rstrip()
    if stored:
        return "\n".join(["Round not sent yet. Answers saved so far:", stored])
    return "Nothing saved yet."


def main(argv=None):
    parser = argparse.ArgumentParser(prog="read_answers")
    parser.add_argument("export", type=Path)
    args = parser.parse_args(argv)
    if not args.export.exists():
        print(f"no export at {args.export}", file=sys.stderr)
        return 2
    print(summarise(read_export(args.export)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
