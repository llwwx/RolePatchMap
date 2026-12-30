"""Regression cases for crossings."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory

import rolepatchmap as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="crossings"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class CrossingsTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("crossings.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "crossings.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_invisible_middle(self):
        result = check()
        self.assertEqual(result["details"]["review_ids"], ["p", "s"])
        self.assertEqual(check(review_protected_additions=False)["details"]["review_ids"], ["s"])
        self.assertTrue(all(e["relative_position_changed"] for e in result["details"]["edits"]))

    def test_exhaustive_pair_oracle(self):
        before = list("abcde")
        for after in permutations(before):
            expected = {
                k
                for a, b in combinations(before, 2)
                if after.index(a) > after.index(b)
                for k in [a, b]
            }
            self.assertEqual(tool._crossed(before, after), expected)

    def test_insertion_only_and_custom_roles(self):
        blocks = load()["before"]
        added = load()["after"][-1]
        result = check(after=[added, *blocks])
        self.assertEqual(result["details"]["edits"], [])
        self.assertEqual(result["details"]["review_ids"], ["p"])
        self.assertTrue(check(after=[added, *blocks], protected_roles=["system"])["ok"])

    def test_strict_policy(self):
        with self.assertRaises(ValueError):
            check(review_protected_additions=1)
