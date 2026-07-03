import unittest

import numpy as np

import compute
from read_data import parse_serial_mass


class LinearFittingTest(unittest.TestCase):
    def test_maximum_likelihood_estimation_fits_line(self):
        theta, x_test, y_test = compute.maximum_likelihood_estimation([1, 2, 3], [3, 5, 7])

        self.assertEqual(theta.shape, (2, 1))
        self.assertAlmostEqual(float(theta[0, 0]), 2.0)
        self.assertAlmostEqual(float(theta[1, 0]), 1.0)
        self.assertEqual(x_test.shape, (100,))
        self.assertEqual(y_test.shape, (100, 1))

    def test_maximum_likelihood_estimation_rejects_bad_lengths(self):
        with self.assertRaisesRegex(ValueError, "same number"):
            compute.maximum_likelihood_estimation([1, 2], [1])

    def test_maximum_likelihood_estimation_rejects_too_few_points(self):
        with self.assertRaisesRegex(ValueError, "At least two"):
            compute.maximum_likelihood_estimation([1], [2])


class SerialParserTest(unittest.TestCase):
    def test_parse_serial_mass_handles_signed_bytes(self):
        self.assertEqual(parse_serial_mass(b"+ 12.34 kg"), 12.34)
        self.assertEqual(parse_serial_mass(b"-0.50"), -0.50)

    def test_parse_serial_mass_returns_zero_for_empty_or_unmatched_data(self):
        self.assertEqual(parse_serial_mass(b""), 0.0)
        self.assertEqual(parse_serial_mass("stable"), 0.0)


if __name__ == "__main__":
    unittest.main()
