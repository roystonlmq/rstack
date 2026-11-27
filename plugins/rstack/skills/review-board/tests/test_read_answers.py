import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import read_answers as ra


class ReadAnswers(unittest.TestCase):
    def export(self, files):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(root, ignore_errors=True))
        for rel, body in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(body))
        return root

    def test_sent_round_leads_with_the_full_text(self):
        root = self.export({
            "rounds/sent.json": {"data": {"full": "Answers to the X review: 1 no: too early.\nComments:\n- 1 (no): too early", "time": "2026-11-25T09:00:00Z", "labeler": "u_1"}},
            "answers/1.json": {"data": {"n": 1, "answer": "no", "note": "too early"}},
        })
        text = ra.summarise(ra.read_export(root))
        self.assertTrue(text.startswith("Round sent at 2026-11-25T09:00:00Z by u_1.\nAnswers to the X review: 1 no: too early."))
        self.assertIn("Answers from the store: 1 no: too early.", text)

    def test_unsent_labels_list_changes_and_notes(self):
        root = self.export({
            "labels/p1__q1.json": {"data": {"pair_id": "p1", "line": "q1", "verdict": "Other", "draft": "Yes", "note": "half right"}},
            "labels/p1__q2.json": {"data": {"pair_id": "p1", "line": "q2", "verdict": "No", "draft": "No", "note": ""}},
        })
        text = ra.summarise(ra.read_export(root))
        self.assertIn("Round not sent yet.", text)
        self.assertIn("2 verdicts saved, 1 not the draft: p1 q1 Yes to Other.", text)
        self.assertIn("- p1 q1 (Other): half right", text)

    def test_list_export_in_one_file(self):
        root = self.export({"dump.json": [{"collection": "answers", "doc_id": "2", "data": {"n": 2, "answer": "yes", "note": ""}}]})
        self.assertIn("Answers from the store: 2 yes.", ra.summarise(ra.read_export(root / "dump.json")))

    def test_empty_export(self):
        self.assertEqual(ra.summarise({}), "Nothing saved yet.")


if __name__ == "__main__":
    unittest.main()
