from unittest import TestCase
from classifier import score


class ClassifierTests(TestCase):
    def test_examples(self):
        self.assertIsNone(score("123!"))
        self.assertLess(score("Would you like to meet for lunch tomorrow?"), .5)
        self.assertGreater(score("Free prize! You have won cash. Claim your prize now!"), .5)
