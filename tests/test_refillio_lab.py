import math, unittest
from fractions import Fraction
from refillio_lab import *

class TestCensus(unittest.TestCase):
    def test_target_is_95pct(self):
        self.assertEqual(TARGET_GBS, MEDIA_GBS * Fraction(95, 100))
    def test_headline_ratio(self):
        self.assertEqual(REFILL_GBS / RAW_GBS, Fraction(49621, 19907))
        self.assertAlmostEqual(float(REFILL_GBS / RAW_GBS), 2.4926, places=4)
    def test_media_fractions(self):
        self.assertAlmostEqual(float(REFILL_GBS / MEDIA_GBS), 0.96916, places=5)
        self.assertAlmostEqual(float(RAW_GBS / MEDIA_GBS), 0.38881, places=5)
    def test_excess_over_target(self):
        self.assertEqual(REFILL_GBS - TARGET_GBS, Fraction(981, 100))
        self.assertAlmostEqual(float((REFILL_GBS - TARGET_GBS) / TARGET_GBS), 0.02017, places=5)
    def test_iops(self):
        self.assertEqual(iops(MEDIA_GBS), 125_000_000)
        self.assertEqual(iops(TARGET_GBS), 118_750_000)
    def test_concurrency_target(self):
        self.assertEqual(concurrency_needed(TARGET_GBS, Fraction(5, 2)), Fraction(2375, 8))
        self.assertEqual(concurrency_needed(TARGET_GBS, 20), 2375)
    def test_concurrency_8x_latency(self):
        self.assertEqual(concurrency_needed(REFILL_GBS, 20),
                         8 * concurrency_needed(REFILL_GBS, Fraction(5, 2)))
    def test_cpu_budget(self):
        self.assertEqual(cpu_budget_ns_per_page(MEDIA_GBS), 32)
        self.assertAlmostEqual(float(cpu_budget_ns_per_page(REFILL_GBS)), 33.02, places=2)
        self.assertAlmostEqual(float(cpu_budget_ns_per_page(RAW_GBS)), 82.30, places=2)
    def test_conc_ratio(self):
        self.assertEqual(Fraction(CONC_HIGH, CONC_LOW), Fraction(473, 191))
    def test_residence_ratio(self):
        r = residence_ratio(Fraction(CONC_HIGH, CONC_LOW), BW_GAIN)
        self.assertAlmostEqual(float(r), 1.7638, places=4)
    def test_elasticity(self):
        self.assertAlmostEqual(elasticity(Fraction(473, 191), BW_GAIN), 0.3742, places=4)
    def test_hold_model_delta(self):
        d = hold_model_concurrency(1000, 8) - hold_model_concurrency(1000, 128)
        self.assertEqual(d, 60)
        self.assertEqual(CONC_HIGH - CONC_LOW, 564)
        self.assertAlmostEqual(564 / 60, 9.4)
    def test_scaled_scenario(self):
        self.assertAlmostEqual(float(REFILL_SCALED_GBS / RAW_SCALED_GBS), 2.0807, places=4)
        self.assertAlmostEqual(float((REFILL_GBS - REFILL_SCALED_GBS) / REFILL_GBS), 0.15554, places=5)
        self.assertAlmostEqual(float((RAW_SCALED_GBS - RAW_GBS) / RAW_GBS), 0.01165, places=5)
    def test_scaled_below_target(self):
        self.assertLess(REFILL_SCALED_GBS, TARGET_GBS)
        self.assertAlmostEqual(float(REFILL_SCALED_GBS / TARGET_GBS), 0.86149, places=5)
    def test_cap128_not_concurrency_cap(self):
        # If cap=128 capped outstanding 4 KiB reads at 20 us, BW could not
        # reach 419.03 GB/s; the cap must be something else (batch/notify).
        self.assertLess(latency_bound_bw_gbs(128, 20), REFILL_SCALED_GBS)
        self.assertAlmostEqual(float(latency_bound_bw_gbs(128, 20)), 26.21, places=2)
    def test_batch_sizes(self):
        self.assertEqual(128 * 4, 512)  # KiB per 128-page batch
        self.assertEqual(8 * 4, 32)
    def test_gain_base_ceiling(self):
        # +40.4% cannot exceed the 512 GB/s media budget.
        self.assertAlmostEqual(float(MEDIA_GBS / BW_GAIN), 364.67, places=2)

if __name__ == "__main__":
    unittest.main()
