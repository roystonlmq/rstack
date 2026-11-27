import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import review_board as rb

DECISIONS = json.loads((SKILL / "examples" / "decisions.json").read_text())
LABELS = json.loads((SKILL / "examples" / "labels.json").read_text())


def problems(material):
    try:
        rb.prepare(copy.deepcopy(material))
    except rb.Refused as e:
        return e.problems
    return []


def with_decision(index, **changes):
    m = copy.deepcopy(DECISIONS)
    for k, v in changes.items():
        if v is None:
            m["decisions"][index].pop(k, None)
        else:
            m["decisions"][index][k] = v
    return m


class Examples(unittest.TestCase):
    def test_examples_pass(self):
        self.assertEqual(problems(DECISIONS), [])
        self.assertEqual(problems(LABELS), [])

    def test_kinds_are_picked_from_shape(self):
        self.assertEqual(rb.prepare(copy.deepcopy(DECISIONS))["kind"], "decisions")
        self.assertEqual(rb.prepare(copy.deepcopy(LABELS))["kind"], "labels")

    def test_unknown_shape_is_refused(self):
        found = problems({"title": "Status", "notes": ["plain update"]})
        self.assertTrue(found and found[0].startswith("unknown shape"))


class DecisionRefusals(unittest.TestCase):
    def test_missing_rollback_is_named(self):
        self.assertIn("decision 1 (promote): missing rollback", problems(with_decision(0, rollback=None)))

    def test_unexplained_failures(self):
        self.assertIn("decision 1: 1 failed tests but 0 explained", problems(with_decision(0, failures=[])))

    def test_unknown_is_not_an_explanation(self):
        bad = [{"what": "Run X failed.", "why": "unknown", "safe": "It is fine."}]
        self.assertIn("decision 1: a failure is missing why", problems(with_decision(0, failures=bad)))

    def test_grouped_failures_count(self):
        group = [{"what": "Four test chats missed.", "why": "Test users get a test-only flow.", "safe": "Customers never get it.", "count": 1}]
        m = with_decision(0, tests={"passed": 4, "of": 8}, failures=group)
        self.assertIn("decision 1: 4 failed tests but 1 explained", problems(m))
        group[0]["count"] = 4
        self.assertEqual(problems(with_decision(0, tests={"passed": 4, "of": 8}, failures=group)), [])

    def test_yes_and_no_need_dates(self):
        self.assertIn("decision 1: no means needs a date or time", problems(with_decision(0, no="Stays staged. Nothing changes.")))

    def test_delete_parts(self):
        self.assertIn("decision 2 (delete): missing restorable, if wrong", problems(with_decision(1, restorable=None, ifwrong="")))

    def test_message_parts(self):
        self.assertIn("decision 3 (message): missing draft, why now", problems(with_decision(2, draft=None, why_now=None)))

    def test_spend_and_merge_parts(self):
        spend = with_decision(3, type="spend", options=None, recommend="yes", yes="Starts today, 25/11.", no="Not started before 02/12.")
        self.assertIn("decision 4 (spend): missing cost, delivers, when", problems(spend))
        merge = with_decision(3, type="merge", options=None, recommend="yes", yes="Merged today.", no="Held until 02/12.")
        self.assertIn("decision 4 (merge): missing behaviour change, tests X of Y, still open", problems(merge))

    def test_choice_needs_two_options_and_a_valid_recommendation(self):
        one = DECISIONS["decisions"][3]["options"][:1]
        self.assertIn("decision 4: a choice needs two or more options", problems(with_decision(3, options=one)))
        self.assertIn("decision 4: recommendation must be an option key or \"your call\"", problems(with_decision(3, recommend="C")))

    def test_choice_option_images_need_relative_src_and_alt(self):
        options = copy.deepcopy(DECISIONS["decisions"][3]["options"])
        options[0]["images"] = [{"src": "mockups/option-a-phone.png", "alt": "Option A on a phone"}]
        self.assertEqual(problems(with_decision(3, options=options)), [])
        for bad in ({"src": "https://example.com/a.png", "alt": "x"}, {"src": "../a.png", "alt": "x"},
                    {"src": "a.svg", "alt": "x"}, {"src": "a.png"}):
            options[0]["images"] = [bad]
            self.assertTrue(any("image needs" in p for p in problems(with_decision(3, options=options))), bad)

    def test_code_names_outside_ref(self):
        found = problems(with_decision(0, title="Promote release 0a1b2c3d4e5f60718293a4b5 for PROJ-45"))
        self.assertTrue(any("code name" in p and "PROJ-45" in p and "0a1b2c3d4e5f60718293a4b5" in p for p in found), found)

    def test_ref_may_hold_code_names(self):
        self.assertEqual(problems(with_decision(0, ref="PR #123, PROJ-45, abc1234def")), [])

    def test_bad_type_and_unknown_context(self):
        self.assertIn("decision 1: type must be one of promote, delete, merge, message, spend, choice, decide", problems(with_decision(0, type="ship")))
        self.assertIn("decision 1: unknown context nope", problems(with_decision(0, context=["nope"])))


class LabelRefusals(unittest.TestCase):
    def labels_with(self, **q):
        m = copy.deepcopy(LABELS)
        m["items"][0]["questions"][0].update(q)
        return m

    def test_draft_must_be_an_option(self):
        self.assertIn("item p1 question q1: draft must be one of its options", problems(self.labels_with(draft="Maybe")))

    def test_confidence_and_why(self):
        found = problems(self.labels_with(confidence="sure", why=""))
        self.assertIn("item p1 question q1: confidence must be high, medium or low", found)
        self.assertIn("item p1 question q1: missing the judge's why", found)

    def test_duplicate_item_id(self):
        m = copy.deepcopy(LABELS)
        m["items"][1]["id"] = "p1"
        self.assertIn("item p1: needs a unique id of letters, digits, - or _", problems(m))


class Manifest(unittest.TestCase):
    def test_panels_open_by_area_and_mark_unsure(self):
        man = rb.prepare(copy.deepcopy(LABELS))["manifest"]
        p1 = {p["panel"]: p["open"] for p in man["items"]["p1"]}
        p2 = {p["panel"]: p["open"] for p in man["items"]["p2"]}
        self.assertEqual(p1, {"Text the translator saw": False, "Messaging steps (this pair)": True, "Judge unsure": True})
        self.assertEqual(p2, {"Text the translator saw": True})
        self.assertEqual(man["items"]["p3"], [])
        self.assertEqual((man["verdicts"], man["taps"]), (5, 4))

    def test_decision_panels(self):
        man = rb.prepare(copy.deepcopy(DECISIONS))["manifest"]
        names = [p["panel"] for p in man["items"]["1"]]
        self.assertEqual(names, ["Test failures", "Before and after", "Background", "Details"])


class HostileValues(unittest.TestCase):
    def test_tests_counts_must_be_whole_numbers_on_every_type(self):
        self.assertIn("decision 1: tests needs whole numbers passed and of",
                      problems(with_decision(0, tests={"passed": "<script>alert(1)</script>", "of": 3})))
        merge = next(i for i, d in enumerate(DECISIONS["decisions"]) if d["type"] != "promote")
        n = DECISIONS["decisions"][merge].get("n", merge + 1)
        self.assertIn(f"decision {n}: tests needs whole numbers passed and of",
                      problems(with_decision(merge, tests={"passed": True, "of": "<script>"})))

    def test_decision_number_must_be_a_positive_whole_number(self):
        hostile = "<script>alert(1)</script>"
        self.assertIn(f"decision {hostile}: n must be a positive whole number", problems(with_decision(0, n=hostile)))
        self.assertIn("decision 0: n must be a positive whole number", problems(with_decision(0, n=0)))

    def test_sample_chat_url_must_be_https(self):
        for url in ("javascript:alert(1)", "JaVaScRiPt:alert(1)", "data:text/html,<script>alert(1)</script>", "http://example.com"):
            example = {"label": "chat", "url": url}
            self.assertIn("decision 1: sample chat url must start with https://", problems(with_decision(0, example=example)), url)


class Render(unittest.TestCase):
    def test_script_breakout_is_escaped(self):
        m = copy.deepcopy(DECISIONS)
        m["context"][0]["body"].append("</script><script>alert(1)</script>")
        html = rb.render(rb.prepare(m))
        self.assertNotIn("</script><script>alert", html)
        self.assertNotIn("__REVIEW_DATA__", html)
        self.assertEqual(html.count("</script>"), 1)

    def test_cli_refuses_with_exit_2(self):
        bad = Path(self._tmp()) / "bad.json"
        bad.write_text(json.dumps(with_decision(0, rollback=None)))
        run = subprocess.run([sys.executable, "-I", str(SKILL / "scripts" / "review_board.py"), str(bad), str(bad.with_suffix(".html"))],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("- decision 1 (promote): missing rollback", run.stderr)
        self.assertFalse(bad.with_suffix(".html").exists())

    def _tmp(self):
        import tempfile
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        return d


if __name__ == "__main__":
    unittest.main()
