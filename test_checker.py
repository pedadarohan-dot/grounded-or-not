"""Structural tests and applicant-owned case fixtures.

Replace [] in cases.json with three objects. Each object has a reference string,
an answer string, and an expected array of verdict strings in claim order.
Use supported, partial, or unsupported. Across the three cases, cover all three
verdicts. Write the reference, answer, and expected verdicts yourself.
"""

import json
from pathlib import Path
import unittest

from checker import check


CASES = Path(__file__).with_name("cases.json")
VERDICTS = {"supported", "partial", "unsupported"}


class StructureTests(unittest.TestCase):
    def test_empty_answer_has_no_claims(self):
        self.assertEqual(check("TOKEN_A", ""), [])

    def test_repeatable_result_and_shape(self):
        result = check("X; Y", "Y; X")
        self.assertEqual(result, check("X; Y", "Y; X"))
        self.assertEqual([item["claim"] for item in result], ["Y", "X"])
        for item in result:
            self.assertEqual(item["verdict"], "supported")
            self.assertEqual(item["evidence"], item["claim"])


class ApplicantCases(unittest.TestCase):
    def test_cases(self):
        cases = json.loads(CASES.read_text(encoding="utf-8"))
        self.assertIsInstance(cases, list, "cases.json must contain a list")
        if not cases:
            self.skipTest("Applicant must supply three original cases in cases.json")
        self.assertEqual(len(cases), 3, "Provide exactly three cases")
        covered = set()
        for index, case in enumerate(cases, 1):
            with self.subTest(case=index):
                self.assertIsInstance(case, dict)
                for field in ("reference", "answer"):
                    self.assertIsInstance(case.get(field), str, f"Missing {field}")
                    self.assertTrue(case[field].strip(), f"Empty {field}")
                expected = case.get("expected")
                self.assertIsInstance(expected, list, "expected must be a list")
                self.assertTrue(expected, "expected must contain verdicts")
                self.assertTrue(all(isinstance(v, str) and v in VERDICTS for v in expected),
                                "Invalid verdict in expected")
                covered.update(expected)
                actual = [item["verdict"] for item in check(case["reference"], case["answer"])]
                self.assertEqual(actual, expected)
        self.assertEqual(covered, VERDICTS, "Cases must cover all three verdicts")


if __name__ == "__main__":
    unittest.main()
