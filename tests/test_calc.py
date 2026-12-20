# -*- coding: utf-8 -*-
"""Tests for the calculations. Run from wot-camo-mod:

    python -m unittest discover -s tests          (Python 3)
    tools\\python27\\python.exe -m unittest discover -s tests
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'res', 'scripts', 'client'))

from wot_camo_panel import calc  # noqa: E402


class CalcTest(unittest.TestCase):

    # Leopard 1 from the garage screenshot: 33.21 / 26.38 % camo, 508 m view.

    def test_stationary_open_ground(self):
        # 508 - 0.3321 * 458 = 355.9
        self.assertAlmostEqual(calc.spot_range_stationary(508, 33.21), 355.898, places=3)

    def test_stationary_one_bush(self):
        # 508 - (0.3321 + 0.5 * 0.8) * 458 = 172.70
        self.assertAlmostEqual(calc.spot_range_stationary(508, 33.21, 0.5), 172.698, places=3)

    def test_moving_open_ground(self):
        # 508 - (0.2638 * 0.875) * 458 = 402.28215
        self.assertAlmostEqual(calc.spot_range_moving(508, 26.38), 402.28215, places=4)

    def test_moving_one_bush(self):
        # 508 - (0.2638 * 0.875 + 0.4) * 458 = 219.08215
        self.assertAlmostEqual(calc.spot_range_moving(508, 26.38, 0.5), 219.08215, places=4)

    def test_minimum_view_range_applies(self):
        self.assertEqual(calc.enemy_view_range(420), 470)
        self.assertEqual(calc.enemy_view_range(508), 508)
        self.assertEqual(calc.enemy_view_range(420, 445), 445)

    def test_never_above_445_m(self):
        # 600 m view, 2% camo: 600 - 0.02 * 550 = 589 -> capped at 445
        self.assertEqual(calc.spot_range_stationary(600, 2), 445)
        self.assertEqual(calc.spot_range_moving(600, 2), 445)

    def test_matches_spotting_calculator_v5(self):
        # iyouxin's Spotting Calculator V5, sheet "Spotting (short)", CVS 20%
        # column, Leopard 1 camo 33.21 / 26.38 at view range 470.
        values = calc.spotting_values(470, 33.21, 26.38)
        self.assertEqual(values['spotStill'], [331, 247, 163, 62])
        self.assertEqual(values['spotMoving'], [373, 289, 205, 104])

    def test_never_below_50_m(self):
        self.assertEqual(calc.spot_range_stationary(470, 90, 0.5), 50)

    def test_unspotted_kill_range(self):
        # 1470 / 6 - 5 = 240.0
        self.assertAlmostEqual(calc.unspotted_kill_range(1470), 240.0)

    def test_spotting_values(self):
        values = calc.spotting_values(508, 33.21, 26.38)
        self.assertEqual(values['enemyViewRange'], 508)
        # 25% bush: 508 - (0.3321 + 0.2) * 458 = 264.3; moving 508 - (0.2308 + 0.2) * 458 = 310.7
        # 80% bush: 508 - (0.3321 + 0.64) * 458 = 62.8; moving 508 - (0.2308 + 0.64) * 458 = 109.2
        self.assertEqual(values['spotStill'], [356, 264, 173, 63])
        self.assertEqual(values['spotMoving'], [402, 311, 219, 109])

    def test_spotting_values_use_minimum_view_range(self):
        # 420 m own view range -> 470 m used: 470 - 0.3321 * 420 = 330.5
        self.assertEqual(calc.spotting_values(420, 33.21, 26.38)['spotStill'][0], 331)

    def test_kill_ranges(self):
        self.assertEqual(calc.kill_ranges([1470, 1838, 1100]), [240, 301, 178])


if __name__ == '__main__':
    unittest.main()
