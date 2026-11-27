import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SHELL = SKILL_DIR / "assets" / "shell.html"

ASK_TYPES = ("promote", "delete", "merge", "message", "spend", "choice", "decide")
TYPE_PARTS = {
    "promote": ("tests", "customer", "example", "rollback"),
    "delete": ("goes", "restorable", "ifwrong"),
    "merge": ("behaviour", "tests", "still_open"),
    "message": ("to", "draft", "why_now"),
    "spend": ("cost", "delivers", "when"),
    "choice": ("options",),
    "decide": (),
}
PART_NAMES = {
    "tests": "tests X of Y", "customer": "customer change", "example": "sample chat", "rollback": "rollback",
    "goes": "what goes", "restorable": "restorable", "ifwrong": "if wrong", "behaviour": "behaviour change",
    "still_open": "still open", "to": "to", "draft": "draft", "why_now": "why now", "cost": "cost",
    "delivers": "delivers", "when": "when", "options": "options", "title": "title", "recommend": "recommendation",
    "yes": "yes means", "no": "no means",
}
CONFIDENCE = ("high", "medium", "low")
VAGUE = re.compile(r"^\s*(unknown|n/?a|tbd|none|-)\s*\.?\s*$", re.I)
DATED = re.compile(
    r"\b(\d{1,2}/\d{1,2}(/\d{2,4})?|today|tonight|tomorrow|yesterday|now|immediately|\d{1,2}:\d{2}|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|this week|next week|within \d+ \w+)\b", re.I)
CODE_NAME = re.compile(
    r"(`[^`]+`|\bPR\s*#?\d+|#\d{2,}\b|\b[A-Z][A-Z0-9]{1,9}-\d+\b|\bWP-?\d+\b|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b)")
ID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,60}$")
IMAGE_RE = re.compile(r"^[A-Za-z0-9_\-]+(/[A-Za-z0-9_\-]+)*\.(png|jpe?g|webp)$", re.I)


class Refused(Exception):
    def __init__(self, problems):
        super().__init__("\n".join(problems))
        self.problems = problems


def _filled(value):
    if isinstance(value, str):
        return bool(value.strip()) and not VAGUE.match(value)
    return bool(value)


def _whole(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k not in ("ref", "url", "src"):
                yield from _texts(v)
    elif isinstance(value, list):
        for v in value:
            yield from _texts(v)


def _code_names(label, value):
    found = sorted({m.group(0) for text in _texts(value) for m in CODE_NAME.finditer(text)})
    return [f"{label}: code name {', '.join(found)} outside Details (move it to ref)"] if found else []


def pick_kind(material):
    declared = material.get("kind")
    if declared in ("decisions", "labels"):
        return declared, f"declared as {declared}"
    decisions = material.get("decisions")
    if isinstance(decisions, list) and decisions and all(isinstance(d, dict) and d.get("type") for d in decisions):
        return "decisions", f"{len(decisions)} asks, each with a decision type"
    items = material.get("items")
    if isinstance(items, list) and items and all(isinstance(i, dict) and i.get("questions") for i in items):
        total = sum(len(i["questions"]) for i in items)
        return "labels", f"{len(items)} items with questions and {total} draft verdicts"
    return None, "no typed decisions and no item list with questions"


def check_decisions(material):
    problems = []
    context_ids = {c.get("id") for c in material.get("context", [])}
    for c in material.get("context", []):
        if not ID_RE.match(str(c.get("id", ""))) or not c.get("heading") or not c.get("body"):
            problems.append(f"context {c.get('id', '?')}: needs id, heading and body")
        problems += _code_names(f"context {c.get('id', '?')}", c)
    seen = set()
    for i, d in enumerate(material["decisions"], 1):
        n = d.get("n", i)
        label = f"decision {n}"
        if not _whole(n) or n < 1:
            problems.append(f"{label}: n must be a positive whole number")
        if n in seen:
            problems.append(f"{label}: number used twice")
        seen.add(n)
        kind = d.get("type")
        if kind not in ASK_TYPES:
            problems.append(f"{label}: type must be one of {', '.join(ASK_TYPES)}")
            continue
        required = ["title", "recommend"] + ([] if kind == "choice" else ["yes", "no"]) + list(TYPE_PARTS[kind])
        missing = [PART_NAMES[p] for p in required if not _filled(d.get(p))]
        if missing:
            problems.append(f"{label} ({kind}): missing {', '.join(missing)}")
        for side in ("yes", "no"):
            if kind != "choice" and _filled(d.get(side)) and not DATED.search(d[side]):
                problems.append(f"{label}: {PART_NAMES[side]} needs a date or time")
        tests = d.get("tests")
        if tests:
            if not (isinstance(tests, dict) and _whole(tests.get("passed")) and _whole(tests.get("of"))
                    and 0 <= tests["passed"] <= tests["of"]):
                problems.append(f"{label}: tests needs whole numbers passed and of")
            elif kind == "promote":
                failed = tests["of"] - tests["passed"]
                failures = d.get("failures", [])
                explained = sum(int(f.get("count", 1)) for f in failures)
                if explained != failed:
                    problems.append(f"{label}: {failed} failed tests but {explained} explained")
                for f in failures:
                    gaps = [k for k, name in (("what", "what failed"), ("why", "why"), ("safe", "safe because"))
                            if not _filled(f.get(k))]
                    if gaps:
                        problems.append(f"{label}: a failure is missing {', '.join(gaps)}")
        example = d.get("example")
        if kind == "promote" and example and not (isinstance(example, dict) and example.get("label") and example.get("url")):
            problems.append(f"{label}: sample chat needs label and url")
        elif isinstance(example, dict) and example.get("url") and not str(example["url"]).startswith("https://"):
            problems.append(f"{label}: sample chat url must start with https://")
        if kind == "choice":
            options = d.get("options") or []
            if len(options) < 2:
                problems.append(f"{label}: a choice needs two or more options")
            for o in options:
                gaps = [k for k in ("label", "outcome", "example") if not _filled(o.get(k))]
                if gaps:
                    problems.append(f"{label}: option {o.get('label', '?')} is missing {', '.join(gaps)}")
                for img in o.get("images", []):
                    if not (isinstance(img, dict) and IMAGE_RE.match(str(img.get("src", ""))) and _filled(img.get("alt"))):
                        problems.append(f"{label}: option {o.get('label', '?')} image needs a relative png, jpg or webp src and alt text")
            keys = [str(o.get("key", "")) for o in options]
            if len(set(keys)) != len(keys) or not all(keys):
                problems.append(f"{label}: each option needs its own key, such as A and B")
            rec = str(d.get("recommend", ""))
            if rec and rec.lower() != "your call" and rec not in keys:
                problems.append(f"{label}: recommendation must be an option key or \"your call\"")
        elif _filled(d.get("recommend")) and str(d["recommend"]).lower() not in ("yes", "no", "your call"):
            problems.append(f"{label}: recommendation must be yes, no or \"your call\"")
        problems += [f"{label}: unknown context {c}" for c in d.get("context", []) if c not in context_ids]
        problems += _code_names(label, {k: v for k, v in d.items() if k not in ("ref", "example")})
    return problems


def check_labels(material):
    problems = []
    seen = set()
    for item in material["items"]:
        iid = str(item.get("id", ""))
        label = f"item {iid or '?'}"
        if not ID_RE.match(iid) or iid in seen:
            problems.append(f"{label}: needs a unique id of letters, digits, - or _")
        seen.add(iid)
        if not _filled(item.get("title")):
            problems.append(f"{label}: missing title")
        for p in item.get("panels", []):
            if not p.get("name") or not p.get("body"):
                problems.append(f"{label}: a panel needs name and body")
            if p.get("format", "text") not in ("text", "code"):
                problems.append(f"{label}: panel {p.get('name')} format must be text or code")
        qids = set()
        for q in item.get("questions", []):
            qid = str(q.get("id", ""))
            qlabel = f"{label} question {qid or '?'}"
            if not ID_RE.match(qid) or qid in qids:
                problems.append(f"{qlabel}: needs a unique id")
            qids.add(qid)
            options = q.get("options") or []
            if not _filled(q.get("text")) or len(options) < 2:
                problems.append(f"{qlabel}: needs text and two or more options")
            if q.get("draft") not in options:
                problems.append(f"{qlabel}: draft must be one of its options")
            if q.get("confidence") not in CONFIDENCE:
                problems.append(f"{qlabel}: confidence must be high, medium or low")
            if not _filled(q.get("why")):
                problems.append(f"{qlabel}: missing the judge's why")
    return problems


def decision_panels(d, context):
    panels = []
    if d.get("failures"):
        panels.append({"panel": "Test failures", "open": True, "because": "failed tests need their why and safe-because on screen"})
    if d.get("before_after"):
        panels.append({"panel": "Before and after", "open": True, "because": "the customer change has a before and an after"})
    if d.get("context"):
        names = ", ".join(context[c]["heading"] for c in d["context"])
        panels.append({"panel": "Background", "open": True, "because": f"rests on shared context: {names}"})
    panels.append({"panel": "Details", "open": False, "because": "code names stay out of the main text"})
    return panels


def label_panels(item):
    area = item.get("area")
    panels = []
    for p in item.get("panels", []):
        opened = bool(area) and p.get("about") == area
        because = f"the item is about the {area}" if opened else "available, opened on tap"
        panels.append({"panel": p["name"], "open": opened, "because": because})
    low = [q["id"] for q in item["questions"] if q["confidence"] == "low"]
    if low:
        panels.append({"panel": "Judge unsure", "open": True, "because": f"low-confidence drafts marked: {', '.join(low)}"})
    return panels


def prepare(material):
    if not isinstance(material, dict):
        raise Refused(["material must be a JSON object"])
    kind, why = pick_kind(material)
    if kind is None:
        raise Refused([f"unknown shape: {why}. Name the kind (decisions or labels) or reshape the material."])
    problems = [] if _filled(material.get("title")) else ["missing title"]
    problems += _code_names("title", material.get("title", ""))
    if kind == "decisions":
        if not material.get("decisions"):
            raise Refused(["decisions kind needs a decisions list"])
        problems += check_decisions(material)
    else:
        if not material.get("items"):
            raise Refused(["labels kind needs an items list"])
        problems += check_labels(material)
    if problems:
        raise Refused(problems)
    out = dict(material, kind=kind)
    if kind == "decisions":
        for i, d in enumerate(out["decisions"], 1):
            d.setdefault("n", i)
            d.setdefault("context", [])
            d.setdefault("failures", [])
        context = {c["id"]: c for c in out.get("context", [])}
        out["manifest"] = {"kind": kind, "why": why,
                           "items": {str(d["n"]): decision_panels(d, context) for d in out["decisions"]}}
    else:
        unsure = sum(1 for i in out["items"] for q in i["questions"] if q["confidence"] == "low")
        out["manifest"] = {"kind": kind, "why": why,
                           "items": {i["id"]: label_panels(i) for i in out["items"]},
                           "verdicts": sum(len(i["questions"]) for i in out["items"]),
                           "taps": len(out["items"]) + unsure}
    return out


def render(prepared):
    payload = json.dumps(prepared, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    shell = SHELL.read_text()
    if shell.count("__REVIEW_DATA__") != 1:
        raise RuntimeError("shell must hold exactly one __REVIEW_DATA__ slot")
    title = prepared["title"].replace("&", "&amp;").replace("<", "&lt;")
    return shell.replace("__REVIEW_TITLE__", title).replace("__REVIEW_DATA__", payload)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="review_board")
    parser.add_argument("material", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--manifest", action="store_true")
    args = parser.parse_args(argv)
    try:
        prepared = prepare(json.loads(args.material.read_text()))
    except json.JSONDecodeError as e:
        print(f"refused:\n- material is not valid JSON: {e}", file=sys.stderr)
        return 2
    except Refused as e:
        print("refused:\n" + "\n".join(f"- {p}" for p in e.problems), file=sys.stderr)
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(prepared))
    if args.manifest:
        print(json.dumps(prepared["manifest"], indent=1, ensure_ascii=False))
    print(f"built {prepared['kind']} page: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
