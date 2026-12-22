"""Synthetic regression probes, separate from the three case fixtures."""

import unittest

from checker import check


class MatchingTests(unittest.TestCase):
    def verdict(self, reference, answer):
        result, = check(reference, answer)
        return result["verdict"]

    def test_negation_and_changed_amount(self):
        source = "Members can reserve 20 seats."
        for answer in ("Members cannot reserve 20 seats.", "Members can reserve 21 seats."):
            with self.subTest(answer=answer):
                self.assertEqual(self.verdict(source, answer), "unsupported")

    def test_qualifier_and_word_order_are_significant(self):
        self.assertNotEqual(self.verdict("Guests may enter.", "Guests always enter."), "supported")
        self.assertNotEqual(self.verdict("Cats chase mice.", "Mice chase cats."), "supported")

    def test_shared_opening_alone_is_weak(self):
        self.assertEqual(self.verdict("Robots build circuit boards in factories.",
                                      "Robots build wooden houses near rivers."), "unsupported")

    def test_deadline_and_scope(self):
        source = "A penalty is imposed if during winter you fail to submit by the deadline."
        self.assertEqual(self.verdict(source, "Late submission during winter causes a penalty."),
                         "supported")
        self.assertNotEqual(self.verdict(source, "Late submission causes a penalty."), "supported")
        self.assertNotEqual(self.verdict(source, "Late delivery during winter causes a penalty."),
                            "supported")

    def test_mixed_statement_keeps_one_verdict(self):
        source = "The device records daily outdoor temperatures."
        answer = "The device records daily outdoor temperatures but also predicts rain."
        self.assertEqual(self.verdict(source, answer), "partial")
