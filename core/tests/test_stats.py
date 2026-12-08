import unittest
from unittest import mock

import numpy as np

from noise_floor.stats import bss, cluster_bootstrap_bss, cluster_bootstrap_diff


class BssTests(unittest.TestCase):
    def test_pooled_bss_and_negative_result(self):
        self.assertAlmostEqual(bss([1, 2], [2, 4]), 0.5)
        self.assertAlmostEqual(bss([2, 4], [1, 2]), -1.0)
        self.assertAlmostEqual(bss([1, 2], [-2, -4]), 1.5)

    def test_undefined_bss(self):
        self.assertIsNone(bss([], []))
        self.assertIsNone(bss([1, 2], [0, 0]))
        self.assertIsNone(bss([1, 2], [-1, 1]))


class BootstrapTests(unittest.TestCase):
    def assert_interval(self, actual, values):
        np.testing.assert_allclose(actual, np.quantile(values, [0.025, 0.975]))

    def test_bss_exact_seeded_draws_and_order(self):
        # Seed 7 draws: 212, 212, 200, 002, 201, 202, 012, 010.
        values = [1 - 14 / 6, 1 - 14 / 6, 1 - 8 / 7, 1 - 8 / 7,
                  1 - 9 / 8, 1 - 13 / 5, 1 - 9 / 8, 1 - 4 / 10]
        result = cluster_bootstrap_bss([1, 2, 6], [3, 4, 1], reps=8, seed=7, floor=8)
        self.assertAlmostEqual(result[0], 1 - 9 / 8)
        self.assert_interval(result[1], values)
        self.assertEqual(result[2], 8)
        self.assertEqual(result, cluster_bootstrap_bss([1, 2, 6], [3, 4, 1], reps=8, seed=7, floor=8))
        reordered = cluster_bootstrap_bss([6, 2, 1], [1, 4, 3], reps=8, seed=7, floor=8)
        self.assertAlmostEqual(reordered[0], result[0])
        self.assertNotEqual(reordered[1], result[1])

    def test_diff_exact_seeded_draws_and_negative_result(self):
        # The same eight index draws give these unpooled count ratios.
        values = [-5 / 7, -5 / 7, -1 / 7, -1 / 7,
                  -1 / 9, -5 / 5, -1 / 9, 3 / 11]
        result = cluster_bootstrap_diff([3, 5, 1], [2, 3, 0], [1, 2, 3], reps=8, seed=7, floor=8)
        self.assertAlmostEqual(result[0], -1 / 9)
        self.assert_interval(result[1], values)
        self.assertEqual(result[2], 8)
        self.assertEqual(result, cluster_bootstrap_diff([3, 5, 1], [2, 3, 0], [1, 2, 3], reps=8, seed=7, floor=8))

    def test_diff_with_unsigned_counts_can_be_negative(self):
        n = np.array([3], dtype=np.uint64)
        a = np.array([0], dtype=np.uint64)
        b = np.array([2], dtype=np.uint64)
        point, interval, valid = cluster_bootstrap_diff(n, a, b, reps=2, floor=2)
        self.assertAlmostEqual(point, -2 / 3)
        self.assert_interval(interval, [-2 / 3, -2 / 3])
        self.assertEqual(valid, 2)

    def test_zero_contribution_series_changes_population_and_draws(self):
        # With one live series and one zero series, seed 7 draws the zero
        # series twice on each of its first three repetitions.
        bss_two = cluster_bootstrap_bss([1, 0], [2, 0], reps=8, seed=7, floor=5)
        diff_two = cluster_bootstrap_diff([2, 0], [1, 0], [0, 0], reps=8, seed=7, floor=5)
        self.assertEqual(bss_two, (0.5, (0.5, 0.5), 5))
        self.assertEqual(diff_two, (0.5, (0.5, 0.5), 5))
        self.assertEqual(cluster_bootstrap_bss([1], [2], reps=8, seed=7, floor=8), (0.5, (0.5, 0.5), 8))
        self.assertEqual(cluster_bootstrap_diff([2], [1], [0], reps=8, seed=7, floor=8), (0.5, (0.5, 0.5), 8))

        for fn, arrays, padded in [
            (cluster_bootstrap_bss, ([1, 6], [3, 1]), ([1, 6, 0], [3, 1, 0])),
            (cluster_bootstrap_diff, ([3, 1], [2, 0], [1, 1]), ([3, 1, 0], [2, 0, 0], [1, 1, 0])),
        ]:
            with self.subTest(fn=fn.__name__):
                original = fn(*arrays, reps=8, seed=7, floor=8)
                with_zero = fn(*padded, reps=8, seed=7, floor=8)
                self.assertEqual(original[0], with_zero[0])
                self.assertNotEqual(original[1], with_zero[1])

    def test_exact_rng_calls_and_seeded_indices(self):
        expected = [[2, 1, 2], [2, 1, 2], [2, 0, 0], [0, 0, 2],
                    [2, 0, 1], [2, 0, 2], [0, 1, 2], [0, 1, 0]]
        for fn, arrays in [(cluster_bootstrap_bss, ([1, 2, 6], [3, 4, 1])),
                           (cluster_bootstrap_diff, ([3, 5, 1], [2, 3, 0], [1, 2, 3]))]:
            with self.subTest(fn=fn.__name__):
                real_rng = np.random.default_rng(7)
                draws = []

                def draw(*args):
                    indices = real_rng.integers(*args)
                    draws.append(indices.tolist())
                    return indices

                rng = mock.Mock()
                rng.integers.side_effect = draw
                with mock.patch("noise_floor.stats.np.random.default_rng", return_value=rng) as factory:
                    fn(*arrays, reps=8, seed=7, floor=8)
                factory.assert_called_once_with(7)
                self.assertEqual(rng.integers.call_args_list, [mock.call(0, 3, 3)] * 8)
                self.assertEqual(draws, expected)

    def test_default_seeds_and_repetition_count(self):
        for fn, arrays, seed in [
            (cluster_bootstrap_bss, ([1], [2]), 20261202),
            (cluster_bootstrap_diff, ([2], [1], [0]), 20261203),
        ]:
            with self.subTest(fn=fn.__name__):
                rng = mock.Mock()
                rng.integers.return_value = np.array([0])
                with mock.patch("noise_floor.stats.np.random.default_rng", return_value=rng) as factory:
                    self.assertEqual(fn(*arrays), (0.5, (0.5, 0.5), 2000))
                factory.assert_called_once_with(seed)
                self.assertEqual(rng.integers.call_args_list, [mock.call(0, 1, 1)] * 2000)

    def test_floor_and_no_valid_repetitions(self):
        for fn, arrays in [(cluster_bootstrap_bss, ([1, 0], [2, 0])),
                           (cluster_bootstrap_diff, ([2, 0], [1, 0], [0, 0]))]:
            with self.subTest(fn=fn.__name__):
                self.assertEqual(fn(*arrays, reps=8, seed=7, floor=6), (0.5, None, 5))
                self.assertEqual(fn(*arrays, reps=0, floor=0), (0.5, None, 0))

    def test_empty_and_zero_denominators(self):
        self.assertEqual(cluster_bootstrap_bss([], [], reps=8, floor=0), (None, None, 0))
        self.assertEqual(cluster_bootstrap_diff([], [], [], reps=8, floor=0), (None, None, 0))
        self.assertEqual(cluster_bootstrap_bss([1, 2], [0, 0], reps=8, floor=0), (None, None, 0))
        self.assertEqual(cluster_bootstrap_diff([0, 0], [1, 2], [0, 0], reps=8, floor=0), (None, None, 0))

    def test_zero_overall_total_and_negative_resample_denominators(self):
        # Seed 7 gives three negative and one positive nonzero denominators.
        bss_result = cluster_bootstrap_bss([1, 2], [1, -1], reps=8, seed=7, floor=4)
        self.assertIsNone(bss_result[0])
        self.assert_interval(bss_result[1], [3, 3, 3, 0])
        self.assertEqual(bss_result[2], 4)
        diff_result = cluster_bootstrap_diff([1, -1], [1, 2], [0, 0], reps=8, seed=7, floor=4)
        self.assertIsNone(diff_result[0])
        self.assert_interval(diff_result[1], [-2, -2, -2, 1])
        self.assertEqual(diff_result[2], 4)

    def test_reject_invalid_array_shapes_and_parameters(self):
        for fn, arrays in [(cluster_bootstrap_bss, ([1, 2], [1])),
                           (cluster_bootstrap_diff, ([1, 2], [1, 2], [1]))]:
            with self.subTest(fn=fn.__name__):
                with self.assertRaises(ValueError):
                    fn(*arrays)
        with self.assertRaises(ValueError):
            cluster_bootstrap_bss([[1]], [[1]])
        with self.assertRaises(ValueError):
            cluster_bootstrap_diff([1], [1], [1], reps=-1)
        with self.assertRaises(ValueError):
            cluster_bootstrap_bss([1], [1], floor=-1)


if __name__ == "__main__":
    unittest.main()