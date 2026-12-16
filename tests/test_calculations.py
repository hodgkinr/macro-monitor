import unittest
from datetime import date

from macromonitor.calculations import (
    absolute_change,
    basis_point_change,
    is_stale,
    normalize_to_100,
    percentage_change,
    session_lookback,
    synchronized_ratio,
)


class CalculationTests(unittest.TestCase):
    def test_absolute_change_and_missing_values(self):
        self.assertAlmostEqual(absolute_change(4.3, 4.25), 0.05)
        self.assertIsNone(absolute_change(None, 4.25))

    def test_basis_points(self):
        self.assertAlmostEqual(basis_point_change(4.30, 4.25), 5.0)
        self.assertAlmostEqual(basis_point_change(4.20, 4.25), -5.0)

    def test_percentage_change_zero_baseline_is_undefined(self):
        self.assertEqual(percentage_change(110, 100), 10)
        self.assertIsNone(percentage_change(1, 0))

    def test_session_lookback_counts_observations(self):
        self.assertEqual(session_lookback([1, 2, 3, 4, 5, 6], 5), 1)
        self.assertEqual(session_lookback([1, 2, 3], 0), 3)
        self.assertIsNone(session_lookback([1, 2], 5))

    def test_ratio_requires_matching_dates(self):
        a = [(date(2026, 1, 2), 4000), (date(2026, 1, 5), 4100)]
        b = [(date(2026, 1, 2), 40), (date(2026, 1, 6), 41)]
        self.assertEqual(synchronized_ratio(a, b), [(date(2026, 1, 2), 100.0)])

    def test_ratio_rejects_duplicate_or_nonpositive_quotes(self):
        day = date(2026, 1, 2)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            synchronized_ratio([(day, 4000), (day, 4050)], [(day, 40)])
        self.assertEqual(synchronized_ratio([(day, 4000)], [(day, 0)]), [])

    def test_source_specific_staleness_threshold(self):
        self.assertFalse(is_stale(date(2026, 12, 11), date(2026, 12, 14), 4))
        self.assertTrue(is_stale(date(2026, 12, 9), date(2026, 12, 14), 4))

    def test_normalize_to_100(self):
        self.assertEqual(normalize_to_100([10, None, 12]), [100, None, 120])
        self.assertEqual(normalize_to_100([None, 0]), [None, None])


if __name__ == "__main__":
    unittest.main()
