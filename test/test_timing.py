# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the signoff check using the two measured builds."""

from pathlib import Path
import unittest

from check_timing import CORNERS, failures, read_metrics


EVIDENCE = Path(__file__).resolve().parents[1] / "docs" / "evidence"


class TimingCheckTest(unittest.TestCase):
    def setUp(self):
        self.values = read_metrics(EVIDENCE / "timing-after.csv")

    def test_repaired_build_passes(self):
        self.assertEqual(list(failures(self.values)), [])

    def test_previous_build_fails_at_both_slow_corners(self):
        before = read_metrics(EVIDENCE / "timing-before.csv")
        errors = list(failures(before))
        key = "design__max_slew_violation__count"
        self.assertCountEqual(errors, [
            f"{key} = 11",
            f"{key}__corner:nom_ss_100C_1v60 = 11",
            f"{key}__corner:max_ss_100C_1v60 = 11",
        ])

    def test_missing_corner_fails(self):
        suffix = "__corner:" + CORNERS[0]
        partial = {k: v for k, v in self.values.items() if not k.endswith(suffix)}
        self.assertIn("Missing timing__setup__ws" + suffix, failures(partial))

    def test_bad_metrics_fail_even_when_totals_pass(self):
        for key, value in [
            ("timing__hold__ws", "-0.001"),
            ("timing__setup__ws", "NaN"),
            ("timing__setup__ws", "Infinity"),
            ("timing__setup__ws", "N/A"),
            ("design__max_slew_violation__count", "1"),
            ("timing__setup_vio__count", "1"),
        ]:
            with self.subTest(metric=key, value=value):
                full_key = key + "__corner:" + CORNERS[-1]
                errors = list(failures({**self.values, full_key: value}))
                self.assertEqual(len(errors), 1)
                self.assertIn(full_key, errors[0])


if __name__ == "__main__":
    unittest.main()
