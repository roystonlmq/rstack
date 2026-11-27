import re
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "plugins/rstack/skills/html-visual"
sys.path.insert(0, str(SKILL / "scripts"))
import review_kit  # noqa: E402
import teammate_kit as k  # noqa: E402

SHORT = "<b>Three short words.</b>"


def opening(verdict=SHORT, why=SHORT, needs=SHORT):
    return k.opening(verdict, why, needs, [("1 / 2", "pass", "ok")], ["A caveat."])


class OpeningTest(unittest.TestCase):
    def test_three_lines_chips_and_caveats(self):
        page = opening()
        self.assertEqual(page.count('class="ln'), 3)
        self.assertIn('class="chip ok"', page)
        self.assertIn("Caveats", page)

    def test_rejects_a_long_line(self):
        with self.assertRaises(SystemExit):
            opening(verdict=" ".join(["word"] * 40))

    def test_no_caveats_list_when_empty(self):
        page = k.opening(SHORT, SHORT, SHORT, [], [])
        self.assertNotIn("Caveats", page)


class AskTest(unittest.TestCase):
    def test_one_reply_control_set_per_ask(self):
        page = k.ask("fix", 1, "Fix it", "<p>Body</p>", "Do it", "Because")
        self.assertEqual(len(re.findall(r'type="radio"', page)), 3)
        self.assertIn('data-rec="Do it"', page)

    def test_recommendation_is_escaped(self):
        page = k.ask("fix", 1, "Fix it", "", "<script>x</script>", "Because")
        self.assertNotIn("<script>x", page)


class RenderTest(unittest.TestCase):
    def test_fold_is_collapsed_and_has_a_comment_box(self):
        page = k.fold("cases", "Cases", "<p>x</p>", "2 cases")
        self.assertIn('<details class="fold">', page)
        self.assertIn('data-key="cases"', page)

    def test_visual_has_a_caption(self):
        self.assertIn("Look at:", k.visual("<p>x</p>", "the red bar"))

    def test_render_rejects_cut_text(self):
        with self.assertRaises(SystemExit):
            k.render("T", "kicker", "<p>Refund after the thir...</p>", "s", "p.html")

    def test_render_has_copy_bar_and_title(self):
        page = k.render("My title", "kicker", opening(), "store-key", "p.html")
        self.assertIn('id="copy"', page)
        self.assertIn("<title>My title</title>", page)

    def test_review_kit_render_still_works(self):
        page = review_kit.render("T", "sub", "<p>body</p>", "store")
        self.assertIn('id="copy"', page)


if __name__ == "__main__":
    unittest.main()
