import unittest
from grounded_checker import check
from examples import CASES, REFERENCE


class CheckerExamples(unittest.TestCase):
    def test_three_examples(self):
        for name, (answer, expected) in CASES.items():
            with self.subTest(name=name):
                self.assertEqual(check(REFERENCE, answer)[0].verdict, expected)

    def test_negation_conflict_is_contradicted(self):
        result = check("Digital gift cards are not refundable.", "Digital gift cards are refundable.")
        self.assertEqual(result[0].verdict, "contradicted")


if __name__ == "__main__":
    unittest.main()
