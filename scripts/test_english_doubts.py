#!/usr/bin/env python3
"""Tests for scripts/english_doubts.py: a doubt is closed only by a correction or a valid ruling."""
import unittest

import english_doubts as ed

EN = {"a-001a-l01": "one", "a-001a-l02": "two"}
RULING = {"lineId": "a-001a-l01", "en": ed.digest("one"), "evidence": "docs/certification-standard.md"}


def run(settled, corrected=(), flagged=("a-001a-l01", "a-001a-l02"), english=EN):
    return ed.open_doubts(set(flagged), set(corrected), settled, english)


class Doubts(unittest.TestCase):
    def test_flagged_line_is_open_until_settled(self):
        self.assertEqual(run([]), (["a-001a-l01", "a-001a-l02"], []))
        self.assertEqual(run([RULING]), (["a-001a-l02"], []))
        self.assertEqual(run([], corrected=["a-001a-l02"]), (["a-001a-l01"], []))

    def test_bad_rulings_settle_nothing_and_are_reported(self):
        for bad in ({"en": "0" * 16}, {"evidence": "docs/no-such-file.md"}, {"evidence": ""}, {"lineId": "a-001a-l09"}):
            doubts, problems = run([{**RULING, **bad}])
            self.assertIn("a-001a-l01", doubts)
            self.assertEqual(len(problems), 1, bad)
        self.assertEqual(len(run([RULING, RULING])[1]), 1)

    def test_changed_english_reopens_the_line(self):
        doubts, problems = run([RULING], english={**EN, "a-001a-l01": "one, changed"})
        self.assertIn("a-001a-l01", doubts)
        self.assertTrue(problems)

    def test_flagged_line_that_does_not_exist_is_reported(self):
        self.assertTrue(run([], flagged=["a-001a-l77"])[1])


if __name__ == "__main__":
    unittest.main()
