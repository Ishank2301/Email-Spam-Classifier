from unittest import TestCase
from classifier import score


class ClassifierTests(TestCase):
    def test_examples(self):
        self.assertIsNone(score("123!"))
        self.assertLess(score("Would you like to meet for lunch tomorrow?"), .5)
        self.assertGreater(score("Free prize! You have won cash. Claim your prize now!"), .5)

    def test_empty_vocabulary(self):
        for text in ("?!", "123", "中文", "qzxvqqzv"):
            self.assertIsNone(score(text))
        self.assertEqual(score("HOME later"), score("home LATER"))
