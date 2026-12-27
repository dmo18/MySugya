#!/usr/bin/env python3
"""Tests for triage.py: a place is kept only when a second witness supports the scan."""
import unittest

import triage

OURS, SCAN = "אמר רב חרם ומנה", "אמר רב חרס ומנה"


def flag(read=SCAN, text=OURS):
    return {"daf": "2a", "column": "r", "line": 3, "ours": "ם", "scan": "ס", "text": text, "read": read, "at": 0.6}


def judge(second=None, text=""):
    return triage.judge([{("2a", "r", 3): [flag()]}, {("2a", "r", 3): [second]} if second else {}], lambda *_: text)


class Triage(unittest.TestCase):
    def test_one_scan_alone_is_only_counted(self):
        kept, counts = judge()
        self.assertEqual((kept, dict(counts)), ([], {"one scan only": 1}))

    def test_same_reading_on_a_second_copy_is_kept(self):
        kept, _ = judge(flag())
        self.assertEqual(len(kept), 1)
        self.assertEqual((kept[0]["ours"], kept[0]["scan"], kept[0]["why"]), ("חרם", "חרס", ["both"]))

    def test_a_different_reading_on_the_second_copy_is_not_support(self):
        self.assertEqual(judge(flag(read="אמר רב חרכ ומנה"))[0], [])

    def test_sefaria_support_needs_the_same_setting(self):
        self.assertEqual(judge(text=" פתח רב חרס ומנה ")[0][0]["why"], ["sefaria"])
        self.assertEqual(judge(text=" שבור חרס ישן ")[0], [])
        self.assertEqual(judge(text=" רב חרס ומנה רב חרם ומנה ")[0], [])

    def test_vowels_and_quote_marks_are_not_differences(self):
        self.assertEqual(triage.changes('אָמַר רַב ע"ג', "אמר רב עג"), [])


if __name__ == "__main__":
    unittest.main()
