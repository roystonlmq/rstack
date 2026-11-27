import json
import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


class PublishCapabilities(unittest.TestCase):
    def declared(self):
        blocks = re.findall(r"```json\n\s*(\{.*?\})\n\s*```", (SKILL / "SKILL.md").read_text(), re.S)
        self.assertEqual(len(blocks), 1)
        return json.loads(blocks[0])

    def test_every_capability_the_page_uses_is_declared_for_publish(self):
        used = set(re.findall(r"""\.use\('(\w+)'\)""", (SKILL / "assets" / "shell.html").read_text()))
        self.assertEqual(used, {"db", "user", "comments"})
        self.assertEqual(set(self.declared()), used)

    def test_comments_uses_the_full_grant_so_send_to_claude_is_allowed(self):
        self.assertEqual(self.declared()["comments"], {})


if __name__ == "__main__":
    unittest.main()
