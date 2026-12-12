"""Regression checks in metres, seconds and cubic metres."""

import unittest
from itertools import pairwise
from math import hypot, pi

from pour import BASE, DT, RADIUS, RIM, START, STOP, flux, jet, levels, pose


class PourTests(unittest.TestCase):
    def test_arrival_and_release(self):
        heights = list(levels())
        self.assertEqual(len(heights), 144)
        self.assertEqual(heights[20], BASE)
        self.assertGreater(heights[23], BASE)
        self.assertTrue(all(b >= a for a, b in pairwise(heights)))
        self.assertLess(heights[-1], RIM)
        self.assertEqual(heights[120], heights[-1])
        self.assertGreater(heights[120], heights[115])
        volume = sum(flux(i * DT) * DT for i in range(int(6 / DT)))
        self.assertAlmostEqual((heights[-1] - BASE) * pi * RADIUS**2, volume, places=10)

    def test_jet_inside_lip_and_glass(self):
        for frame, h in enumerate(levels()):
            t = frame / 24
            pts = jet(t, h)
            if t <= START or t >= STOP + 0.25:
                self.assertFalse(pts)
            elif t < STOP:
                x, y, z, r = pts[0]
                cx, cz, _ = pose(t)
                self.assertLess(hypot(x - cx, y, z - cz) + r, 0.014)
            for x, y, z, r in pts:
                if z <= RIM:
                    self.assertLess(hypot(x, y) + r, RADIUS)
                self.assertGreaterEqual(z, h - 0.00001)

    def test_start_and_end_in_flight(self):
        h = list(levels())
        self.assertGreater(jet(19 / 24, h[19])[-1][2], h[19])
        self.assertLess(jet(117 / 24, h[117])[0][2], pose(117 / 24)[1] - 0.02)
