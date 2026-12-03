import unittest
from tune import proposal


class TuneTest(unittest.TestCase):
    def test_large_context_cap(self):
        result, threshold = proposal(1050000, 400000)
        self.assertEqual(threshold, 400000)
        self.assertEqual(result["reserveTokens"], 650000)

    def test_small_model_retains_headroom(self):
        result, threshold = proposal(128000, 400000)
        self.assertEqual(threshold, 111616)
        self.assertEqual(result["reserveTokens"], 16384)

    def test_reject_invalid_window(self):
        with self.assertRaises(ValueError):
            proposal(1000, 400000)
