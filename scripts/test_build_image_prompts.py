#!/usr/bin/env python3
"""Tests for scripts/build_image_prompts.py."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_image_prompts as bip  # noqa: E402

REPO = Path(__file__).resolve().parent.parent

SUGYA = {
    "id": "demo-002a-s01",
    "display": {"title": "A demo title"},
    "learning": {
        "coreTension": "Tension sentence.",
        "coreMove": "Move sentence.",
        "resolution": "",
        "takeaway": {"type": "conceptual", "text": "Takeaway sentence."},
        "memoryAnchor": "Anchor sentence.",
        "ahaMoment": "Aha sentence.",
    },
    "argumentFlow": [
        {"id": "step-01", "type": "question", "label": "Why?", "speaker": "Gemara", "text": "Step one text."},
        {"id": "step-02", "type": "answer", "label": "Because", "text": "Step two text."},
    ],
    "visualizableElements": [
        {"item": "Third thing", "type": "object"},
        {"item": "Second thing", "role": "contrast", "priority": 2},
        {"item": "First thing", "label": "First label", "role": "anchor", "priority": 1},
    ],
}
DOC = {"canonicalRef": "Demo 2a"}


class BuildPromptTest(unittest.TestCase):
    def test_orders_elements_by_authored_priority_then_position(self):
        items = [e["item"] for e in bip.visual_elements(SUGYA)]
        self.assertEqual(items, ["First thing", "Second thing", "Third thing"])

    def test_prompt_carries_every_field_and_no_empty_section(self):
        r = bip.build_prompt("demo", "2a", DOC, SUGYA, "CERTIFIED")
        p = r["prompt"]
        for needle in ["A demo title (Demo 2a)", "Tension sentence.", "Move sentence.", "Takeaway sentence.",
                       "Anchor sentence.", "Aha sentence.", "1. First thing [label: First label]",
                       "1. [question] Why? Gemara: Step one text.", "2. [answer] Because. Step two text.",
                       "- First label"]:
            self.assertIn(needle, p)
        self.assertNotIn("How it ends", p)  # resolution is empty, so no line for it
        self.assertEqual(r["warnings"], [])
        self.assertEqual(r["suggestedFilename"], "demo-002a-s01.webp")

    def test_deterministic(self):
        a = bip.build_prompt("demo", "2a", DOC, SUGYA, "CERTIFIED")
        b = bip.build_prompt("demo", "2a", DOC, json.loads(json.dumps(SUGYA)), "CERTIFIED")
        self.assertEqual(a, b)

    def test_warns_on_uncertified_and_missing_elements(self):
        bare = dict(SUGYA, visualizableElements=[])
        r = bip.build_prompt("demo", "2a", DOC, bare, "UNCERTIFIED")
        self.assertTrue(any("no visualizableElements" in w for w in r["warnings"]))
        self.assertTrue(any("UNCERTIFIED" in w for w in r["warnings"]))
        self.assertNotIn("What to draw", r["prompt"])

    def test_step_limit(self):
        many = dict(SUGYA, argumentFlow=[
            {"id": f"step-{i:02d}", "type": "case", "label": f"L{i}", "text": f"T{i}."} for i in range(1, 10)])
        r = bip.build_prompt("demo", "2a", DOC, many, "CERTIFIED")
        self.assertIn(f"{bip.MAX_STEPS}. [case] L{bip.MAX_STEPS}.", r["prompt"])
        self.assertNotIn(f"L{bip.MAX_STEPS + 1}", r["prompt"])
        self.assertTrue(any("only the first" in w for w in r["warnings"]))


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = bip.build_prompts("yoma")
        cls.corpus = bip.load_corpus("yoma")

    def test_every_sugya_gets_a_prompt(self):
        self.assertEqual(len(self.records), len(self.corpus))
        self.assertEqual(len({r["sugyaId"] for r in self.records}), len(self.records))
        for r in self.records:
            self.assertTrue(r["prompt"].startswith(bip.STYLE_FRAME))
            self.assertTrue(r["title"], r["sugyaId"])

    def test_every_authored_element_reaches_its_prompt(self):
        total = 0
        for r in self.records:
            _, _, sugya = self.corpus[r["sugyaId"]]
            for e in bip.visual_elements(sugya):
                total += 1
                self.assertIn(e["item"], r["prompt"], r["sugyaId"])
        self.assertEqual(total, sum(r["elementCount"] for r in self.records))

    def test_content_lines_come_from_schema_fields(self):
        # Outside the fixed frame, section labels and rules, every line of a
        # prompt must be built from that sugya's own field values.
        fixed = {bip.STYLE_FRAME, "", "What to draw, most important first:",
                 "The argument, in order, one panel or stage per step:",
                 "Text allowed in the image (copy exactly, nothing else):", "Rules:"} | {f"- {x}" for x in bip.RULES}
        for r in self.records:
            _, _, sugya = self.corpus[r["sugyaId"]]
            blob = re.sub(r"\s+", " ", json.dumps(sugya, ensure_ascii=False).replace('\\"', '"'))
            for line in r["prompt"].split("\n"):
                if line in fixed:
                    continue
                if line.startswith("Subject: "):
                    self.assertIn(r["title"], line)
                    continue
                m = re.match(r"^(?:[A-Z][^:]{3,60}: |- )(.+)$", line)
                if m and not re.match(r"^\d+\. ", line):
                    self.assertIn(m.group(1), blob, (r["sugyaId"], line))

    def test_prompts_are_never_stored_in_module_data(self):
        data = (REPO / "modules" / "yoma" / "learning_data.js").read_text(encoding="utf-8")
        self.assertNotIn(bip.STYLE_FRAME[:40], data)
        self.assertNotIn("imagePrompt", data)

    def test_refuses_to_write_inside_modules(self):
        target = REPO / "modules" / "yoma" / "assets" / "prompts-should-not-exist.json"
        code = bip.main(["--module", "yoma", "--sugya", self.records[0]["sugyaId"], "--out", str(target)])
        self.assertEqual(code, 2)
        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
