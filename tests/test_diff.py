import json
import unittest
from pathlib import Path

from rolepatchmap import analyze


class DiffTest(unittest.TestCase):
    def test_text_diff_is_opt_in(self):
        p = Path(__file__).resolve().parents[1] / "examples" / "clean.json"
        x = json.loads(p.read_text(encoding="utf8"))
        self.assertNotIn("line_diff", analyze(x, p.parent)["details"]["edits"][0])
        x["include_diff"] = True
        diff = analyze(x, p.parent)["details"]["edits"][0]["line_diff"]
        self.assertIn("-Question", diff)
        self.assertIn("+New question", diff)
