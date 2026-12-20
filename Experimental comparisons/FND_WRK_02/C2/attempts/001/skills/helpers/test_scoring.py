import math
import unittest
from scoring import scale_minmax, weighted_composite

class ScoringTests(unittest.TestCase):
    def test_benefit_cost_and_missing(self):
        self.assertEqual(scale_minmax([0, 5, 10, None, float("nan")], 0, 10), [0.0, .5, 1.0, None, None])
        self.assertEqual(scale_minmax([0, 5, 10], 0, 10, "cost"), [1.0, .5, 0.0])
    def test_bounds_clip_and_reject(self):
        self.assertEqual(scale_minmax([-1, 11], 0, 10, clip=True), [0.0, 1.0])
        with self.assertRaises(ValueError): scale_minmax([11], 0, 10)
        with self.assertRaises(ValueError): scale_minmax([1], 2, 2)
    def test_wlc_hand_calculation_and_masks(self):
        got = weighted_composite({"a": [1, 0, 1, None], "b": [0, 1, 1, 1]}, {"a": 2, "b": 1}, [True, True, False, True])
        self.assertEqual(got, [2/3, 1/3, None, None])
    def test_invalid_weights_and_alignment(self):
        with self.assertRaises(ValueError): weighted_composite({"a": [1]}, {"a": 0})
        with self.assertRaises(ValueError): weighted_composite({"a": [1], "b": [1]}, {"a": 1})
        with self.assertRaises(ValueError): weighted_composite({"a": [1, 2], "b": [1]}, {"a": 1, "b": 1})

if __name__ == "__main__":
    unittest.main()
